# -*- coding: utf-8 -*-
"""Transcript manager cho YouTube Analyzer V2.

Cải tiến so với V1:
- Cache transcript list (chỉ gọi API 1 lần)
- Chọn ngôn ngữ cụ thể thay vì tải TẤT CẢ
- Retry logic với exponential backoff
- Structured data với dataclasses
"""

from __future__ import annotations

import logging
import time
from typing import Any

from youtube_transcript_api import YouTubeTranscriptApi

from .exceptions import TranscriptNotAvailableError, NetworkError
from .models import TranscriptEntry, TranscriptStats, TranscriptResult

logger = logging.getLogger(__name__)


class TranscriptManager:
    """Quản lý transcript cho một video YouTube."""

    def __init__(self, video_id: str, max_retries: int = 3, retry_delay: float = 1.0):
        self._video_id = video_id
        self._max_retries = max_retries
        self._retry_delay = retry_delay
        self._transcript_list = None  # Cache

    def _get_transcript_list(self):
        """Lấy và cache danh sách transcript (chỉ gọi API 1 lần)."""
        if self._transcript_list is not None:
            return self._transcript_list

        for attempt in range(self._max_retries):
            try:
                self._transcript_list = YouTubeTranscriptApi.list_transcripts(self._video_id)
                return self._transcript_list
            except Exception as e:
                if attempt < self._max_retries - 1:
                    wait = self._retry_delay * (2 ** attempt)
                    logger.warning(f"Retry {attempt + 1}/{self._max_retries} sau {wait}s: {e}")
                    time.sleep(wait)
                else:
                    raise NetworkError("lấy danh sách transcript", e)

    def get_available_languages(self) -> dict[str, list[str]]:
        """Liệt kê ngôn ngữ có sẵn mà KHÔNG fetch nội dung."""
        result: dict[str, list[str]] = {"manual": [], "generated": [], "translatable": []}

        try:
            transcript_list = self._get_transcript_list()

            for t in transcript_list:
                if t.is_generated:
                    result["generated"].append(t.language_code)
                else:
                    result["manual"].append(t.language_code)

            try:
                result["translatable"] = [
                    lang.language_code
                    for lang in transcript_list._translation_languages
                ]
            except Exception:
                pass

        except NetworkError:
            raise
        except Exception as e:
            logger.warning(f"Không thể lấy danh sách ngôn ngữ: {e}")

        return result

    def get_transcript(
        self,
        languages: list[str] | None = None,
        include_translations: bool = False,
        max_translations: int = 5,
    ) -> TranscriptResult:
        """Lấy transcript với ngôn ngữ ưu tiên.

        Args:
            languages: Danh sách ngôn ngữ ưu tiên (ví dụ: ["vi", "en"]).
                       None = lấy transcript gốc bất kỳ.
            include_translations: Có lấy bản dịch không.
            max_translations: Số lượng bản dịch tối đa.

        Returns:
            TranscriptResult chứa entries, stats, và available_languages.
        """
        available = self.get_available_languages()
        result = TranscriptResult(available_languages=available)

        try:
            transcript_list = self._get_transcript_list()
            transcript = None
            is_manual = False

            # Ưu tiên 1: Transcript thủ công theo ngôn ngữ
            if languages:
                try:
                    transcript = transcript_list.find_manually_created_transcript(languages)
                    is_manual = True
                except Exception:
                    pass

            # Ưu tiên 2: Transcript tự động theo ngôn ngữ
            if transcript is None and languages:
                try:
                    transcript = transcript_list.find_generated_transcript(languages)
                except Exception:
                    pass

            # Ưu tiên 3: Bất kỳ transcript thủ công nào
            if transcript is None:
                try:
                    for t in transcript_list:
                        if not t.is_generated:
                            transcript = t
                            is_manual = True
                            break
                except Exception:
                    pass

            # Ưu tiên 4: Bất kỳ transcript tự động nào
            if transcript is None:
                try:
                    for t in transcript_list:
                        if t.is_generated:
                            transcript = t
                            break
                except Exception:
                    pass

            if transcript is None:
                logger.info(f"Không tìm thấy transcript cho video {self._video_id}")
                return result

            # Fetch nội dung
            raw_data = transcript.fetch()
            entries = [
                TranscriptEntry(
                    text=entry["text"],
                    start=entry["start"],
                    duration=entry["duration"],
                )
                for entry in raw_data
            ]

            # Tính thống kê
            total_words = sum(e.word_count for e in entries)
            total_duration = sum(e.duration for e in entries)

            stats = TranscriptStats(
                total_words=total_words,
                total_duration=total_duration,
                segment_count=len(entries),
                language_code=transcript.language_code,
                transcript_type="Thủ công" if is_manual else "Tự động sinh",
                available_translation_count=len(available.get("translatable", [])),
            )

            result.entries = entries
            result.stats = stats

        except NetworkError:
            raise
        except Exception as e:
            logger.error(f"Lỗi khi lấy transcript: {e}")

        return result

    def fetch_translation(self, source_lang: str, target_lang: str) -> list[TranscriptEntry]:
        """Lấy bản dịch transcript cho MỘT ngôn ngữ cụ thể."""
        try:
            transcript_list = self._get_transcript_list()

            # Tìm transcript nguồn
            for t in transcript_list:
                if t.language_code == source_lang:
                    translated = t.translate(target_lang)
                    raw = translated.fetch()
                    return [
                        TranscriptEntry(text=e["text"], start=e["start"], duration=e["duration"])
                        for e in raw
                    ]

            raise TranscriptNotAvailableError(self._video_id, [target_lang])

        except (TranscriptNotAvailableError, NetworkError):
            raise
        except Exception as e:
            raise NetworkError(f"dịch transcript sang {target_lang}", e)
