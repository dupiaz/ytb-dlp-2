# -*- coding: utf-8 -*-
"""YouTube Analyzer V2 — Package chính."""

__version__ = "2.0.0"
__author__ = "YouTube Analyzer Team"

from .core import YouTubeAnalyzer
from .models import (
    VideoInfo, FormatInfo, TranscriptEntry,
    TranscriptStats, TranscriptResult,
    DescriptionAnalysis, DownloadLink, AnalysisResult,
)
from .exceptions import (
    YouTubeAnalyzerError, InvalidURLError,
    VideoNotFoundError, TranscriptNotAvailableError,
    NetworkError, ExportError,
)
from .validators import validate_youtube_url, extract_video_id, is_valid_youtube_url
from .formatters import get_formatter, FORMATTERS

__all__ = [
    "YouTubeAnalyzer",
    "VideoInfo", "FormatInfo", "TranscriptEntry",
    "TranscriptStats", "TranscriptResult",
    "DescriptionAnalysis", "DownloadLink", "AnalysisResult",
    "YouTubeAnalyzerError", "InvalidURLError",
    "VideoNotFoundError", "TranscriptNotAvailableError",
    "NetworkError", "ExportError",
    "validate_youtube_url", "extract_video_id", "is_valid_youtube_url",
    "get_formatter", "FORMATTERS",
]
