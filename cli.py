# -*- coding: utf-8 -*-
"""CLI cho YouTube Analyzer V2."""

import argparse
import json
import logging
import sys
from pathlib import Path

# Fix Windows console encoding cho tiếng Việt
if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from ytb_analyzer import YouTubeAnalyzer, YouTubeAnalyzerError, FORMATTERS


def setup_logging(verbose: bool = False, quiet: bool = False):
    """Cấu hình logging."""
    if quiet:
        level = logging.WARNING
    elif verbose:
        level = logging.DEBUG
    else:
        level = logging.INFO

    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )


def print_header(text: str):
    """In header đẹp."""
    print(f"\n{'=' * 50}")
    print(f"  {text}")
    print(f"{'=' * 50}")


def print_dict(data: dict, indent: int = 0):
    """In dictionary dạng bảng."""
    max_key = max(len(str(k)) for k in data.keys()) if data else 0
    for key, value in data.items():
        prefix = " " * indent
        print(f"{prefix}  {str(key):<{max_key + 2}} : {value}")


def cmd_analyze(args):
    """Lệnh analyze — phân tích toàn bộ video."""
    analyzer = YouTubeAnalyzer(
        url=args.url,
        output_dir=args.output,
        max_retries=args.retries,
    )

    langs = args.lang.split(",") if args.lang else None
    result = analyzer.analyze(languages=langs)

    # Hiển thị thông tin cơ bản
    print_header("THÔNG TIN CƠ BẢN")
    print_dict(result.video_info.to_dict())

    # Hiển thị phân tích mô tả
    if result.description_analysis:
        print_header("PHÂN TÍCH MÔ TẢ")
        print_dict(result.description_analysis.to_dict())

    # Hiển thị transcript
    if result.transcript and result.transcript.has_data:
        print_header("THÔNG TIN TRANSCRIPT")
        print_dict(result.transcript.stats.to_dict())

        # Lưu transcript
        fmt_list = args.format.split(",") if args.format else ["txt", "srt"]
        saved = analyzer.save_transcript(result, formats=fmt_list)
        for f in saved:
            print(f"  ✓ Đã lưu: {f}")
    else:
        print("\n  ⚠ Video không có transcript")

    # Hiển thị download links
    if result.download_links:
        print_header("LINK TẢI VIDEO")
        best = result.download_links[0]
        print(f"  Chất lượng cao nhất: {best.resolution} ({best.extension}, {best.filesize_mb} MB)")
        if len(result.download_links) > 1:
            print(f"\n  Các chất lượng khác:")
            for dl in result.download_links[1:6]:
                print(f"    - {dl.resolution} ({dl.extension}, {dl.filesize_mb} MB)")

    # Lưu JSON
    json_path = analyzer.save_analysis_json(result)
    print(f"\n  ✓ Đã lưu phân tích JSON: {json_path}")


def cmd_transcript(args):
    """Lệnh transcript — chỉ lấy transcript."""
    analyzer = YouTubeAnalyzer(url=args.url, output_dir=args.output)
    langs = args.lang.split(",") if args.lang else None
    result = analyzer.analyze(languages=langs)

    if result.transcript and result.transcript.has_data:
        fmt_list = args.format.split(",") if args.format else ["txt", "srt"]
        saved = analyzer.save_transcript(result, formats=fmt_list)
        for f in saved:
            print(f"  ✓ Đã lưu: {f}")

        if args.show:
            print_header("NỘI DUNG TRANSCRIPT")
            print(result.transcript.full_text[:2000])
            if len(result.transcript.full_text) > 2000:
                print("\n  ... (đã cắt ngắn)")
    else:
        print("  ⚠ Video không có transcript")
        sys.exit(1)


def cmd_info(args):
    """Lệnh info — chỉ hiển thị thông tin cơ bản."""
    analyzer = YouTubeAnalyzer(url=args.url)
    print_header("THÔNG TIN CƠ BẢN")
    print_dict(analyzer.get_basic_info())


def cmd_formats(args):
    """Lệnh formats — liệt kê định dạng có sẵn."""
    analyzer = YouTubeAnalyzer(url=args.url)
    formats = analyzer.get_formats()
    print_header(f"ĐỊNH DẠNG CÓ SẴN ({len(formats)} formats)")
    for fmt in formats:
        t = fmt.format_type
        print(f"  [{fmt.format_id:>5}] {fmt.resolution:<12} {fmt.extension:<6} {t:<14} {fmt.bitrate_display}")


def main():
    parser = argparse.ArgumentParser(
        prog="ytb-analyzer",
        description="YouTube Analyzer V2 — Phân tích video YouTube",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Hiển thị log chi tiết")
    parser.add_argument("-q", "--quiet", action="store_true", help="Chỉ hiển thị lỗi")

    subparsers = parser.add_subparsers(dest="command", help="Lệnh")

    # analyze
    p_analyze = subparsers.add_parser("analyze", help="Phân tích toàn bộ video")
    p_analyze.add_argument("url", help="URL video YouTube")
    p_analyze.add_argument("-o", "--output", default=".", help="Thư mục xuất (mặc định: .)")
    p_analyze.add_argument("-l", "--lang", default=None, help="Ngôn ngữ transcript (ví dụ: vi,en)")
    p_analyze.add_argument("-f", "--format", default=None, help="Định dạng transcript (ví dụ: txt,srt,json)")
    p_analyze.add_argument("-r", "--retries", type=int, default=3, help="Số lần retry")
    p_analyze.set_defaults(func=cmd_analyze)

    # transcript
    p_trans = subparsers.add_parser("transcript", help="Chỉ lấy transcript")
    p_trans.add_argument("url", help="URL video YouTube")
    p_trans.add_argument("-o", "--output", default=".", help="Thư mục xuất")
    p_trans.add_argument("-l", "--lang", default=None, help="Ngôn ngữ (ví dụ: vi,en)")
    p_trans.add_argument("-f", "--format", default=None, help="Định dạng (ví dụ: txt,srt,json,csv,md)")
    p_trans.add_argument("--show", action="store_true", help="Hiển thị nội dung transcript")
    p_trans.set_defaults(func=cmd_transcript)

    # info
    p_info = subparsers.add_parser("info", help="Thông tin cơ bản")
    p_info.add_argument("url", help="URL video YouTube")
    p_info.set_defaults(func=cmd_info)

    # formats
    p_fmt = subparsers.add_parser("formats", help="Liệt kê định dạng có sẵn")
    p_fmt.add_argument("url", help="URL video YouTube")
    p_fmt.set_defaults(func=cmd_formats)

    args = parser.parse_args()

    if not args.command:
        # Fallback: interactive mode tương thích V1
        print("YOUTUBE ANALYZER V2")
        print("-" * 40)
        url = input("Nhập URL video YouTube: ")
        args.url = url
        args.output = "."
        args.lang = None
        args.format = None
        args.retries = 3
        args.verbose = False
        args.quiet = False
        setup_logging()
        try:
            cmd_analyze(args)
        except YouTubeAnalyzerError as e:
            print(f"\n  ✗ Lỗi: {e}")
            sys.exit(1)
        return

    setup_logging(verbose=args.verbose, quiet=args.quiet)

    try:
        args.func(args)
    except YouTubeAnalyzerError as e:
        logging.error(str(e))
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n  Đã hủy.")
        sys.exit(130)


if __name__ == "__main__":
    main()
