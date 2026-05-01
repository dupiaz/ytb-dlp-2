# -*- coding: utf-8 -*-
"""Validators cho YouTube Analyzer V2 — Kiểm tra và chuẩn hóa input."""

from __future__ import annotations

import re
from urllib.parse import urlparse, parse_qs

from .exceptions import InvalidURLError

# Danh sách các domain YouTube hợp lệ
_YOUTUBE_DOMAINS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtu.be",
    "www.youtu.be",
}

# Regex patterns cho video ID
_VIDEO_ID_PATTERN = re.compile(r"^[0-9A-Za-z_-]{11}$")

# Patterns để trích xuất video ID từ nhiều dạng URL
_URL_PATTERNS = [
    # Standard: youtube.com/watch?v=VIDEO_ID
    re.compile(r"(?:youtube\.com/watch\?.*v=)([0-9A-Za-z_-]{11})"),
    # Short: youtu.be/VIDEO_ID
    re.compile(r"(?:youtu\.be/)([0-9A-Za-z_-]{11})"),
    # Embed: youtube.com/embed/VIDEO_ID
    re.compile(r"(?:youtube\.com/embed/)([0-9A-Za-z_-]{11})"),
    # Shorts: youtube.com/shorts/VIDEO_ID
    re.compile(r"(?:youtube\.com/shorts/)([0-9A-Za-z_-]{11})"),
    # Live: youtube.com/live/VIDEO_ID
    re.compile(r"(?:youtube\.com/live/)([0-9A-Za-z_-]{11})"),
    # V format: youtube.com/v/VIDEO_ID
    re.compile(r"(?:youtube\.com/v/)([0-9A-Za-z_-]{11})"),
]


def extract_video_id(url: str) -> str:
    """Trích xuất video ID từ URL YouTube.

    Hỗ trợ các định dạng:
    - https://www.youtube.com/watch?v=dQw4w9WgXcQ
    - https://youtu.be/dQw4w9WgXcQ
    - https://youtube.com/embed/dQw4w9WgXcQ
    - https://youtube.com/shorts/dQw4w9WgXcQ
    - https://youtube.com/live/dQw4w9WgXcQ
    - dQw4w9WgXcQ (video ID trực tiếp)

    Args:
        url: URL hoặc video ID

    Returns:
        Video ID (11 ký tự)

    Raises:
        InvalidURLError: Nếu không thể trích xuất video ID
    """
    url = url.strip()

    # Kiểm tra nếu input đã là video ID
    if _VIDEO_ID_PATTERN.match(url):
        return url

    # Thử từng pattern
    for pattern in _URL_PATTERNS:
        match = pattern.search(url)
        if match:
            return match.group(1)

    # Fallback: thử parse URL parameters
    try:
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        if "v" in params and params["v"]:
            video_id = params["v"][0]
            if _VIDEO_ID_PATTERN.match(video_id):
                return video_id
    except Exception:
        pass

    raise InvalidURLError(url)


def validate_youtube_url(url: str) -> str:
    """Validate và chuẩn hóa URL YouTube.

    Args:
        url: URL cần validate

    Returns:
        URL chuẩn hóa (https://www.youtube.com/watch?v=VIDEO_ID)

    Raises:
        InvalidURLError: Nếu URL không hợp lệ
    """
    if not url or not isinstance(url, str):
        raise InvalidURLError(str(url))

    url = url.strip()

    # Trích xuất video ID (sẽ raise InvalidURLError nếu không hợp lệ)
    video_id = extract_video_id(url)

    # Trả về URL chuẩn hóa
    return f"https://www.youtube.com/watch?v={video_id}"


def is_valid_youtube_url(url: str) -> bool:
    """Kiểm tra URL có phải YouTube hợp lệ không (không raise exception).

    Args:
        url: URL cần kiểm tra

    Returns:
        True nếu URL hợp lệ
    """
    try:
        validate_youtube_url(url)
        return True
    except InvalidURLError:
        return False
