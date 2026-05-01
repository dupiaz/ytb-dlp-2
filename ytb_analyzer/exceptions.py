# -*- coding: utf-8 -*-
"""Custom exceptions cho YouTube Analyzer V2."""


class YouTubeAnalyzerError(Exception):
    """Base exception cho toàn bộ package."""

    def __init__(self, message: str = "", details: str = ""):
        self.message = message
        self.details = details
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Chi tiết: {self.details}"
        return self.message


class InvalidURLError(YouTubeAnalyzerError):
    """URL YouTube không hợp lệ."""

    def __init__(self, url: str = ""):
        super().__init__(
            message=f"URL không hợp lệ: '{url}'",
            details="URL phải là link YouTube hợp lệ (youtube.com/watch?v=..., youtu.be/..., youtube.com/shorts/...)"
        )
        self.url = url


class VideoNotFoundError(YouTubeAnalyzerError):
    """Video không tồn tại hoặc không truy cập được."""

    def __init__(self, video_id: str = "", reason: str = ""):
        super().__init__(
            message=f"Không tìm thấy video: '{video_id}'",
            details=reason or "Video có thể bị xóa, riêng tư, hoặc bị giới hạn vùng"
        )
        self.video_id = video_id


class TranscriptNotAvailableError(YouTubeAnalyzerError):
    """Video không có transcript/phụ đề."""

    def __init__(self, video_id: str = "", languages: list[str] | None = None):
        langs_str = ", ".join(languages) if languages else "bất kỳ"
        super().__init__(
            message=f"Không có transcript cho video '{video_id}'",
            details=f"Đã tìm với ngôn ngữ: {langs_str}"
        )
        self.video_id = video_id
        self.requested_languages = languages


class NetworkError(YouTubeAnalyzerError):
    """Lỗi kết nối mạng."""

    def __init__(self, operation: str = "", original_error: Exception | None = None):
        super().__init__(
            message=f"Lỗi mạng khi: {operation}",
            details=str(original_error) if original_error else "Kiểm tra kết nối internet"
        )
        self.original_error = original_error


class ExportError(YouTubeAnalyzerError):
    """Lỗi khi xuất/lưu file."""

    def __init__(self, filepath: str = "", reason: str = ""):
        super().__init__(
            message=f"Không thể lưu file: '{filepath}'",
            details=reason or "Kiểm tra quyền ghi và dung lượng đĩa"
        )
        self.filepath = filepath
