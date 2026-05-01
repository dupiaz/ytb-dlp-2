# -*- coding: utf-8 -*-
"""Utility functions cho YouTube Analyzer V2."""

from __future__ import annotations
import re


def format_srt_time(seconds: float) -> str:
    """Format thời gian cho định dạng SRT."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = seconds % 60
    ms = int((secs - int(secs)) * 1000)
    secs = int(secs)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def format_timestamp(seconds: float) -> str:
    """Format thời gian thành MM:SS hoặc HH:MM:SS."""
    total = int(seconds)
    h, m, s = total // 3600, (total % 3600) // 60, total % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def parse_resolution_value(resolution: str) -> int:
    """Trích xuất giá trị số từ resolution để sắp xếp đúng.
    Fix lỗi V1: '720p' > '1080p' (string sort sai).
    """
    if not resolution or resolution == "N/A":
        return 0
    special = {"4k": 2160, "2k": 1440, "8k": 4320, "hd": 720, "fhd": 1080}
    for key, val in special.items():
        if key in resolution.lower():
            return val
    match = re.search(r"(\d+)", resolution)
    return int(match.group(1)) if match else 0


def format_file_size(size_bytes: int | float | None) -> str:
    """Format kích thước file thành chuỗi dễ đọc."""
    if not size_bytes or not isinstance(size_bytes, (int, float)):
        return "N/A"
    size = float(size_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"


def sanitize_filename(name: str, max_length: int = 200) -> str:
    """Chuẩn hóa tên file, loại bỏ ký tự không hợp lệ."""
    for char in '<>:"/\\|?*':
        name = name.replace(char, "_")
    name = "".join(c for c in name if c.isprintable())
    name = name[:max_length].strip().strip(".")
    return name if name else "untitled"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Cắt ngắn text với suffix."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
