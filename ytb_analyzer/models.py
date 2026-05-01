# -*- coding: utf-8 -*-
"""Dataclasses cho YouTube Analyzer V2 — Định nghĩa cấu trúc dữ liệu."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class VideoInfo:
    """Thông tin cơ bản của video."""

    title: str = "N/A"
    uploader: str = "N/A"
    channel_id: str = "N/A"
    video_id: str = "N/A"
    view_count: int = 0
    like_count: int = 0
    dislike_count: int = 0
    comment_count: int = 0
    duration_seconds: int = 0
    upload_date: str = ""
    thumbnail_url: str = "N/A"
    categories: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    description: str = ""

    @property
    def duration_minutes(self) -> float:
        """Thời lượng tính bằng phút."""
        return round(self.duration_seconds / 60, 2) if self.duration_seconds else 0.0

    @property
    def formatted_upload_date(self) -> str:
        """Ngày đăng đã format (YYYY-MM-DD)."""
        if self.upload_date and len(self.upload_date) == 8:
            return f"{self.upload_date[:4]}-{self.upload_date[4:6]}-{self.upload_date[6:]}"
        return self.upload_date

    @property
    def tags_display(self) -> str:
        """Tags rút gọn để hiển thị."""
        if not self.tags:
            return "N/A"
        joined = ", ".join(self.tags)
        return joined[:100] + "..." if len(joined) > 100 else joined

    def to_dict(self) -> dict[str, Any]:
        """Chuyển thành dictionary để hiển thị."""
        return {
            "Tiêu đề": self.title,
            "Tác giả": self.uploader,
            "ID Kênh": self.channel_id,
            "Số lượt xem": f"{self.view_count:,}",
            "Thời lượng (giây)": self.duration_seconds,
            "Thời lượng (phút)": self.duration_minutes,
            "Ngày đăng": self.formatted_upload_date,
            "URL Thumbnail": self.thumbnail_url,
            "Lượt thích": f"{self.like_count:,}",
            "Lượt không thích": f"{self.dislike_count:,}",
            "Số bình luận": f"{self.comment_count:,}",
            "Thể loại": self.categories[0] if self.categories else "N/A",
            "Tags": self.tags_display,
        }

    @classmethod
    def from_yt_dlp(cls, info: dict[str, Any]) -> "VideoInfo":
        """Tạo VideoInfo từ dict yt-dlp trả về."""
        return cls(
            title=info.get("title", "N/A"),
            uploader=info.get("uploader", "N/A"),
            channel_id=info.get("channel_id", "N/A"),
            video_id=info.get("id", "N/A"),
            view_count=info.get("view_count", 0) or 0,
            like_count=info.get("like_count", 0) or 0,
            dislike_count=info.get("dislike_count", 0) or 0,
            comment_count=info.get("comment_count", 0) or 0,
            duration_seconds=info.get("duration", 0) or 0,
            upload_date=info.get("upload_date", ""),
            thumbnail_url=info.get("thumbnail", "N/A"),
            categories=info.get("categories", []) or [],
            tags=info.get("tags", []) or [],
            description=info.get("description", ""),
        )


@dataclass
class FormatInfo:
    """Thông tin một định dạng video/audio có sẵn."""

    format_id: str = "N/A"
    resolution: str = "N/A"
    extension: str = "N/A"
    filesize_bytes: int | None = None
    fps: float | None = None
    bitrate: float | None = None
    vcodec: str = "none"
    acodec: str = "none"
    url: str = "N/A"

    @property
    def filesize_mb(self) -> float | str:
        """Kích thước file tính bằng MB."""
        if self.filesize_bytes and isinstance(self.filesize_bytes, (int, float)):
            return round(self.filesize_bytes / (1024 * 1024), 2)
        return "N/A"

    @property
    def format_type(self) -> str:
        """Loại định dạng: Video + Audio, Video only, Audio only."""
        has_video = self.vcodec != "none"
        has_audio = self.acodec != "none"
        if has_video and has_audio:
            return "Video + Audio"
        elif has_video:
            return "Video only"
        elif has_audio:
            return "Audio only"
        return "Unknown"

    @property
    def resolution_value(self) -> int:
        """Trích xuất giá trị số từ resolution để sắp xếp đúng.

        Ví dụ: '1080p' -> 1080, '720p' -> 720, '4320p' -> 4320
        """
        import re
        match = re.search(r"(\d+)", self.resolution)
        return int(match.group(1)) if match else 0

    @property
    def bitrate_display(self) -> str:
        """Bitrate hiển thị."""
        if self.bitrate:
            return f"{round(self.bitrate, 1)} kbps"
        return "N/A"

    def to_dict(self) -> dict[str, Any]:
        return {
            "format_id": self.format_id,
            "Độ phân giải": self.resolution,
            "Định dạng": self.extension,
            "Kích thước (MB)": self.filesize_mb,
            "FPS": self.fps or "N/A",
            "Bitrate": self.bitrate_display,
            "Loại": self.format_type,
            "Download URL": self.url,
        }

    @classmethod
    def from_yt_dlp(cls, fmt: dict[str, Any]) -> "FormatInfo":
        """Tạo FormatInfo từ dict yt-dlp."""
        return cls(
            format_id=fmt.get("format_id", "N/A"),
            resolution=fmt.get("resolution", "N/A"),
            extension=fmt.get("ext", "N/A"),
            filesize_bytes=fmt.get("filesize"),
            fps=fmt.get("fps"),
            bitrate=fmt.get("tbr"),
            vcodec=fmt.get("vcodec", "none"),
            acodec=fmt.get("acodec", "none"),
            url=fmt.get("url", "N/A"),
        )


@dataclass
class TranscriptEntry:
    """Một đoạn trong transcript."""

    text: str
    start: float
    duration: float

    @property
    def end(self) -> float:
        return self.start + self.duration

    @property
    def word_count(self) -> int:
        return len(self.text.split())

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "start": self.start,
            "duration": self.duration,
            "end": self.end,
        }


@dataclass
class TranscriptStats:
    """Thống kê transcript."""

    total_words: int = 0
    total_duration: float = 0.0
    segment_count: int = 0
    language_code: str = ""
    transcript_type: str = ""  # "Thủ công" hoặc "Tự động sinh"
    available_translation_count: int = 0

    @property
    def speaking_rate(self) -> float:
        """Tốc độ nói (từ/phút)."""
        if self.total_duration > 0:
            return round((self.total_words / self.total_duration) * 60, 2)
        return 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "Tổng số từ": self.total_words,
            "Thời lượng tổng (giây)": round(self.total_duration, 2),
            "Tốc độ nói (từ/phút)": self.speaking_rate,
            "Số đoạn": self.segment_count,
            "Ngôn ngữ gốc": self.language_code,
            "Loại transcript": self.transcript_type,
            "Các ngôn ngữ có thể dịch": self.available_translation_count,
        }


@dataclass
class TranscriptResult:
    """Kết quả lấy transcript."""

    entries: list[TranscriptEntry] = field(default_factory=list)
    stats: TranscriptStats | None = None
    available_languages: dict[str, list[str] | str] = field(default_factory=dict)

    @property
    def has_data(self) -> bool:
        return len(self.entries) > 0

    @property
    def full_text(self) -> str:
        """Toàn bộ nội dung transcript ghép lại."""
        return " ".join(entry.text for entry in self.entries)


@dataclass
class DescriptionAnalysis:
    """Kết quả phân tích mô tả video."""

    length: int = 0
    line_count: int = 0
    links: list[str] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        links_display = "\n".join(self.links[:5])
        if len(self.links) > 5:
            links_display += "..."
        return {
            "Độ dài mô tả": self.length,
            "Số dòng": self.line_count,
            "Số links": len(self.links),
            "Links": links_display,
            "Số hashtags": len(self.hashtags),
            "Hashtags": ", ".join(self.hashtags),
        }


@dataclass
class DownloadLink:
    """Thông tin link tải video."""

    resolution: str
    extension: str
    filesize_mb: float | str
    url: str
    resolution_value: int = 0  # Giá trị số để sắp xếp

    def to_dict(self) -> dict[str, Any]:
        return {
            "resolution": self.resolution,
            "format": self.extension,
            "size": self.filesize_mb,
            "url": self.url,
        }


@dataclass
class AnalysisResult:
    """Kết quả phân tích tổng hợp."""

    video_info: VideoInfo | None = None
    description_analysis: DescriptionAnalysis | None = None
    formats: list[FormatInfo] = field(default_factory=list)
    download_links: list[DownloadLink] = field(default_factory=list)
    transcript: TranscriptResult | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {}
        if self.video_info:
            result["Thông tin cơ bản"] = self.video_info.to_dict()
        if self.description_analysis:
            result["Phân tích mô tả"] = self.description_analysis.to_dict()
        if self.formats:
            result["Thông tin định dạng"] = [f.to_dict() for f in self.formats]
        if self.download_links:
            result["Download Links"] = [dl.to_dict() for dl in self.download_links]
        if self.transcript:
            result["Transcript"] = {
                "Dữ liệu": [e.to_dict() for e in self.transcript.entries] if self.transcript.entries else None,
                "Thống kê": self.transcript.stats.to_dict() if self.transcript.stats else None,
                "Ngôn ngữ có sẵn": self.transcript.available_languages,
            }
        return result
