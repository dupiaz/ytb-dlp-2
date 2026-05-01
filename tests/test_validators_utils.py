# -*- coding: utf-8 -*-
"""Tests cho validators và utils."""

import pytest
from ytb_analyzer.validators import extract_video_id, validate_youtube_url, is_valid_youtube_url
from ytb_analyzer.exceptions import InvalidURLError
from ytb_analyzer.utils import (
    format_srt_time, format_timestamp, parse_resolution_value,
    format_file_size, sanitize_filename,
)


# ── Validator Tests ─────────────────────────────────────────

class TestExtractVideoId:
    def test_standard_url(self):
        assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_short_url(self):
        assert extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_embed_url(self):
        assert extract_video_id("https://youtube.com/embed/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_shorts_url(self):
        assert extract_video_id("https://youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_live_url(self):
        assert extract_video_id("https://youtube.com/live/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_raw_video_id(self):
        assert extract_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_url_with_extra_params(self):
        assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=120") == "dQw4w9WgXcQ"

    def test_invalid_url(self):
        with pytest.raises(InvalidURLError):
            extract_video_id("https://google.com")

    def test_empty_string(self):
        with pytest.raises(InvalidURLError):
            extract_video_id("")


class TestValidateUrl:
    def test_normalizes_url(self):
        result = validate_youtube_url("https://youtu.be/dQw4w9WgXcQ")
        assert result == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    def test_is_valid(self):
        assert is_valid_youtube_url("https://youtu.be/dQw4w9WgXcQ") is True
        assert is_valid_youtube_url("not_a_url") is False


# ── Utils Tests ─────────────────────────────────────────────

class TestFormatSrtTime:
    def test_zero(self):
        assert format_srt_time(0) == "00:00:00,000"

    def test_with_milliseconds(self):
        assert format_srt_time(61.5) == "00:01:01,500"

    def test_over_hour(self):
        assert format_srt_time(3661.0) == "01:01:01,000"


class TestFormatTimestamp:
    def test_under_hour(self):
        assert format_timestamp(125) == "02:05"

    def test_over_hour(self):
        assert format_timestamp(3725) == "1:02:05"


class TestParseResolution:
    def test_standard(self):
        assert parse_resolution_value("1080p") == 1080
        assert parse_resolution_value("720p") == 720

    def test_sorting_fix(self):
        """V1 bug: string sort '720p' > '1080p'. V2 fix: numeric sort."""
        resolutions = ["720p", "1080p", "480p", "1440p"]
        sorted_res = sorted(resolutions, key=parse_resolution_value, reverse=True)
        assert sorted_res == ["1440p", "1080p", "720p", "480p"]

    def test_special_cases(self):
        assert parse_resolution_value("4K") == 2160
        assert parse_resolution_value("N/A") == 0


class TestFormatFileSize:
    def test_mb(self):
        assert format_file_size(15_728_640) == "15.00 MB"

    def test_gb(self):
        assert format_file_size(1_073_741_824) == "1.00 GB"

    def test_none(self):
        assert format_file_size(None) == "N/A"


class TestSanitizeFilename:
    def test_removes_invalid_chars(self):
        assert sanitize_filename('video: "test" <1>') == "video_ _test_ _1_"

    def test_max_length(self):
        long_name = "a" * 300
        assert len(sanitize_filename(long_name)) == 200
