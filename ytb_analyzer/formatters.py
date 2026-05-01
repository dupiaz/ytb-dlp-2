# -*- coding: utf-8 -*-
"""Formatters cho xuất transcript — SRT, TXT, JSON, CSV, Markdown."""

from __future__ import annotations

import csv
import json
import io
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from .models import TranscriptEntry, VideoInfo
from .utils import format_srt_time, format_timestamp
from .exceptions import ExportError

logger = logging.getLogger(__name__)


class BaseFormatter(ABC):
    """Base class cho tất cả formatter."""

    extension: str = ""

    @abstractmethod
    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        """Format transcript entries thành chuỗi."""
        ...

    def save(
        self,
        entries: list[TranscriptEntry],
        filepath: Path,
        video_info: VideoInfo | None = None,
    ) -> Path:
        """Format và lưu vào file."""
        try:
            filepath = Path(filepath)
            filepath.parent.mkdir(parents=True, exist_ok=True)
            content = self.format(entries, video_info)
            filepath.write_text(content, encoding="utf-8")
            logger.info(f"Đã lưu: {filepath}")
            return filepath
        except OSError as e:
            raise ExportError(str(filepath), str(e))


class SRTFormatter(BaseFormatter):
    """Xuất định dạng SRT (SubRip Subtitle)."""

    extension = ".srt"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        lines = []
        for i, entry in enumerate(entries, 1):
            start = format_srt_time(entry.start)
            end = format_srt_time(entry.end)
            lines.append(f"{i}\n{start} --> {end}\n{entry.text}\n")
        return "\n".join(lines)


class TXTFormatter(BaseFormatter):
    """Xuất định dạng TXT với timestamp."""

    extension = ".txt"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        lines = []
        if video_info:
            lines.append(f"Transcript for video: {video_info.title}")
            lines.append(f"Channel: {video_info.uploader}")
            lines.append("-" * 50)
            lines.append("")

        for entry in entries:
            ts = format_timestamp(entry.start)
            dur = round(entry.duration, 2)
            lines.append(f"[{ts}] ({dur}s) {entry.text}")

        return "\n".join(lines)


class JSONFormatter(BaseFormatter):
    """Xuất định dạng JSON."""

    extension = ".json"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        data: dict[str, Any] = {}
        if video_info:
            data["video"] = {"title": video_info.title, "channel": video_info.uploader}
        data["segments"] = [e.to_dict() for e in entries]
        data["total_segments"] = len(entries)
        return json.dumps(data, ensure_ascii=False, indent=2)


class CSVFormatter(BaseFormatter):
    """Xuất định dạng CSV."""

    extension = ".csv"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["start", "end", "duration", "text", "word_count"])
        for entry in entries:
            writer.writerow([
                round(entry.start, 2),
                round(entry.end, 2),
                round(entry.duration, 2),
                entry.text,
                entry.word_count,
            ])
        return output.getvalue()


class MarkdownFormatter(BaseFormatter):
    """Xuất định dạng Markdown."""

    extension = ".md"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        lines = []
        if video_info:
            lines.append(f"# Transcript: {video_info.title}")
            lines.append(f"**Channel:** {video_info.uploader}")
            lines.append("")
            lines.append("---")
            lines.append("")

        lines.append("| Thời gian | Nội dung |")
        lines.append("|-----------|----------|")
        for entry in entries:
            ts = format_timestamp(entry.start)
            text = entry.text.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {ts} | {text} |")

        return "\n".join(lines)


class PlainTextFormatter(BaseFormatter):
    """Xuất plain text (chỉ nội dung, không timestamp)."""

    extension = ".txt"

    def format(self, entries: list[TranscriptEntry], video_info: VideoInfo | None = None) -> str:
        return " ".join(entry.text for entry in entries)


# Registry để dễ truy cập
FORMATTERS: dict[str, type[BaseFormatter]] = {
    "srt": SRTFormatter,
    "txt": TXTFormatter,
    "json": JSONFormatter,
    "csv": CSVFormatter,
    "md": MarkdownFormatter,
    "plain": PlainTextFormatter,
}


def get_formatter(format_name: str) -> BaseFormatter:
    """Lấy formatter theo tên."""
    fmt_cls = FORMATTERS.get(format_name.lower())
    if not fmt_cls:
        available = ", ".join(FORMATTERS.keys())
        raise ValueError(f"Format '{format_name}' không hỗ trợ. Có: {available}")
    return fmt_cls()
