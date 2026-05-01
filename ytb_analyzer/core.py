# -*- coding: utf-8 -*-
"""Core analyzer cho YouTube Analyzer V2."""

from __future__ import annotations

import json
import logging
import re
import time
from pathlib import Path
from typing import Any

import yt_dlp

from .exceptions import VideoNotFoundError, NetworkError, ExportError
from .models import (
    VideoInfo, FormatInfo, DescriptionAnalysis,
    DownloadLink, AnalysisResult,
)
from .transcript import TranscriptManager
from .formatters import get_formatter, FORMATTERS
from .validators import validate_youtube_url, extract_video_id
from .utils import parse_resolution_value, sanitize_filename

logger = logging.getLogger(__name__)


class YouTubeAnalyzer:
    """Phân tích video YouTube — V2.

    Cải tiến so với V1:
    - Lazy loading (chỉ gọi API khi cần)
    - Caching (không gọi lặp)
    - Structured data (dataclasses thay vì raw dict)
    - Logging thay vì print()
    - Specific exceptions thay vì bare except
    - Configurable output directory
    """

    def __init__(
        self,
        url: str,
        output_dir: str | Path = ".",
        max_retries: int = 3,
        retry_delay: float = 1.0,
        timeout: int = 30,
    ):
        self._url = validate_youtube_url(url)
        self._video_id = extract_video_id(url)
        self._output_dir = Path(output_dir)
        self._max_retries = max_retries
        self._retry_delay = retry_delay
        self._timeout = timeout

        # Lazy-loaded & cached
        self._raw_info: dict[str, Any] | None = None
        self._video_info: VideoInfo | None = None
        self._transcript_mgr: TranscriptManager | None = None

        self._ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": False,
            "socket_timeout": timeout,
        }

    # ── Properties ──────────────────────────────────────────

    @property
    def video_id(self) -> str:
        return self._video_id

    @property
    def url(self) -> str:
        return self._url

    @property
    def raw_info(self) -> dict[str, Any]:
        """Raw info dict từ yt-dlp (lazy load + cache)."""
        if self._raw_info is None:
            self._raw_info = self._fetch_raw_info()
        return self._raw_info

    @property
    def video_info(self) -> VideoInfo:
        """Thông tin video dạng structured (lazy load + cache)."""
        if self._video_info is None:
            self._video_info = VideoInfo.from_yt_dlp(self.raw_info)
        return self._video_info

    @property
    def transcript_manager(self) -> TranscriptManager:
        """Transcript manager (lazy init)."""
        if self._transcript_mgr is None:
            self._transcript_mgr = TranscriptManager(
                self._video_id, self._max_retries, self._retry_delay
            )
        return self._transcript_mgr

    # ── Private methods ─────────────────────────────────────

    def _fetch_raw_info(self) -> dict[str, Any]:
        """Lấy thông tin video từ yt-dlp với retry."""
        for attempt in range(self._max_retries):
            try:
                with yt_dlp.YoutubeDL(self._ydl_opts) as ydl:
                    info = ydl.extract_info(self._url, download=False)
                    if info is None:
                        raise VideoNotFoundError(self._video_id)
                    return info
            except yt_dlp.utils.DownloadError as e:
                error_msg = str(e)
                if "private" in error_msg.lower() or "unavailable" in error_msg.lower():
                    raise VideoNotFoundError(self._video_id, error_msg)
                if attempt < self._max_retries - 1:
                    wait = self._retry_delay * (2 ** attempt)
                    logger.warning(f"Retry {attempt+1}/{self._max_retries} sau {wait}s")
                    time.sleep(wait)
                else:
                    raise NetworkError("lấy thông tin video", e)
            except VideoNotFoundError:
                raise
            except Exception as e:
                if attempt < self._max_retries - 1:
                    wait = self._retry_delay * (2 ** attempt)
                    time.sleep(wait)
                else:
                    raise NetworkError("lấy thông tin video", e)
        raise NetworkError("lấy thông tin video")  # fallback

    # ── Public API ──────────────────────────────────────────

    def get_basic_info(self) -> dict[str, Any]:
        """Lấy thông tin cơ bản (dict để hiển thị)."""
        return self.video_info.to_dict()

    def get_formats(self) -> list[FormatInfo]:
        """Lấy danh sách định dạng có sẵn."""
        raw_formats = self.raw_info.get("formats", [])
        return [FormatInfo.from_yt_dlp(f) for f in raw_formats]

    def get_download_links(self) -> list[DownloadLink]:
        """Lấy danh sách link tải, sắp xếp theo chất lượng giảm dần."""
        formats = self.get_formats()
        links = []
        for fmt in formats:
            if fmt.format_type == "Video + Audio" and fmt.resolution != "N/A":
                links.append(DownloadLink(
                    resolution=fmt.resolution,
                    extension=fmt.extension,
                    filesize_mb=fmt.filesize_mb,
                    url=fmt.url,
                    resolution_value=fmt.resolution_value,
                ))
        # Sắp xếp theo resolution_value (số) — fix lỗi V1
        return sorted(links, key=lambda x: x.resolution_value, reverse=True)

    def get_description_analysis(self) -> DescriptionAnalysis:
        """Phân tích mô tả video."""
        desc = self.video_info.description or ""
        links = re.findall(
            r'https?://(?:[a-zA-Z]|[0-9]|[$\-_@.&+]|[!*(),]|%[0-9a-fA-F]{2})+',
            desc
        )
        hashtags = re.findall(r'#\w+', desc)
        return DescriptionAnalysis(
            length=len(desc),
            line_count=len(desc.split("\n")),
            links=links,
            hashtags=hashtags,
        )

    def get_transcript(self, languages: list[str] | None = None):
        """Lấy transcript."""
        return self.transcript_manager.get_transcript(languages=languages)

    def analyze(self, languages: list[str] | None = None) -> AnalysisResult:
        """Phân tích toàn bộ video — một lệnh gọi duy nhất."""
        logger.info(f"Đang phân tích video: {self._video_id}")

        transcript_result = self.get_transcript(languages=languages)

        return AnalysisResult(
            video_info=self.video_info,
            description_analysis=self.get_description_analysis(),
            formats=self.get_formats(),
            download_links=self.get_download_links(),
            transcript=transcript_result,
        )

    # ── Export methods ──────────────────────────────────────

    def save_analysis_json(self, result: AnalysisResult, filename: str | None = None) -> Path:
        """Lưu kết quả phân tích dạng JSON."""
        if filename is None:
            safe_title = sanitize_filename(self.video_info.title)
            filename = f"analysis_{safe_title}.json"

        filepath = self._output_dir / filename
        try:
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(result.to_dict(), f, ensure_ascii=False, indent=2, default=str)
            logger.info(f"Đã lưu phân tích: {filepath}")
            return filepath
        except OSError as e:
            raise ExportError(str(filepath), str(e))

    def save_transcript(
        self,
        result: AnalysisResult,
        formats: list[str] | None = None,
    ) -> list[Path]:
        """Lưu transcript theo các định dạng chỉ định.

        Args:
            result: Kết quả phân tích
            formats: Danh sách format (mặc định: ["txt", "srt"])

        Returns:
            Danh sách đường dẫn file đã lưu
        """
        if not result.transcript or not result.transcript.has_data:
            logger.warning("Không có transcript để lưu")
            return []

        if formats is None:
            formats = ["txt", "srt"]

        saved_files: list[Path] = []
        lang = result.transcript.stats.language_code if result.transcript.stats else "unknown"
        safe_title = sanitize_filename(self.video_info.title)

        for fmt_name in formats:
            formatter = get_formatter(fmt_name)
            filename = f"transcript_{safe_title}_{lang}{formatter.extension}"
            filepath = self._output_dir / filename
            formatter.save(result.transcript.entries, filepath, self.video_info)
            saved_files.append(filepath)

        return saved_files
