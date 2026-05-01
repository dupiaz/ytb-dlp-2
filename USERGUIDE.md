# 📖 User Guide — YouTube Analyzer V2

> Hướng dẫn sử dụng đầy đủ cho YouTube Analyzer V2

---

## Mục Lục

1. [Cài Đặt](#1-cài-đặt)
2. [CLI — Giao Diện Dòng Lệnh](#2-cli--giao-diện-dòng-lệnh)
   - [analyze](#21-lệnh-analyze)
   - [transcript](#22-lệnh-transcript)
   - [info](#23-lệnh-info)
   - [formats](#24-lệnh-formats)
3. [Tham Số Chung](#3-tham-số-chung)
4. [Định Dạng Xuất Transcript](#4-định-dạng-xuất-transcript)
5. [Python API](#5-python-api)
6. [Ví Dụ Thực Tế](#6-ví-dụ-thực-tế)
7. [Xử Lý Lỗi Thường Gặp](#7-xử-lý-lỗi-thường-gặp)
8. [Cấu Hình Nâng Cao](#8-cấu-hình-nâng-cao)

---

## 1. Cài Đặt

### Yêu Cầu Hệ Thống
- Python **3.10** trở lên
- Kết nối internet
- Windows / macOS / Linux

### Cài Đặt Dependencies

```bash
pip install -r requirements.txt
```

**Hoặc cài thủ công:**

```bash
pip install "yt-dlp>=2024.0.0" "youtube-transcript-api>=0.6.0"
```

### Kiểm Tra Cài Đặt

```bash
python cli.py --help
```

Nếu hiện ra help text là cài thành công ✅

---

## 2. CLI — Giao Diện Dòng Lệnh

Tất cả lệnh đều có cú pháp:

```
python cli.py [TÙY_CHỌN_CHUNG] <LỆNH> [THAM_SỐ]
```

### 2.1 Lệnh `analyze`

**Phân tích toàn bộ video** — thông tin cơ bản, mô tả, transcript, download links.

```bash
python cli.py analyze <URL> [TÙY_CHỌN]
```

**Tùy chọn:**

| Tùy Chọn | Viết Tắt | Mặc Định | Mô Tả |
|-----------|----------|----------|-------|
| `--output DIR` | `-o` | `.` (thư mục hiện tại) | Thư mục lưu file xuất |
| `--lang CODE` | `-l` | Tự động | Ngôn ngữ transcript ưu tiên (ví dụ: `vi`, `en`, `vi,en`) |
| `--format FMT` | `-f` | `txt,srt` | Định dạng xuất transcript |
| `--retries N` | `-r` | `3` | Số lần thử lại khi lỗi mạng |

**Ví dụ:**

```bash
# Phân tích cơ bản
python cli.py analyze "https://youtube.com/watch?v=dQw4w9WgXcQ"

# Lưu vào thư mục "output", lấy transcript tiếng Việt, xuất SRT
python cli.py analyze "https://youtu.be/abc123" -o ./output -l vi -f srt

# Lấy transcript tiếng Việt, nếu không có thì thử tiếng Anh
python cli.py analyze "https://youtu.be/abc123" -l vi,en

# Xuất nhiều định dạng cùng lúc
python cli.py analyze "https://youtu.be/abc123" -f txt,srt,json,csv
```

**Output:**
- In ra màn hình: thông tin cơ bản, phân tích mô tả, thống kê transcript, download links
- Lưu file: `analysis_<tên-video>.json` + các file transcript theo format chọn

---

### 2.2 Lệnh `transcript`

**Chỉ lấy và lưu transcript** — nhanh hơn `analyze` vì không gọi API yt-dlp.

```bash
python cli.py transcript <URL> [TÙY_CHỌN]
```

**Tùy chọn:**

| Tùy Chọn | Viết Tắt | Mặc Định | Mô Tả |
|-----------|----------|----------|-------|
| `--output DIR` | `-o` | `.` | Thư mục lưu file |
| `--lang CODE` | `-l` | Tự động | Ngôn ngữ ưu tiên |
| `--format FMT` | `-f` | `txt,srt` | Định dạng xuất |
| `--show` | _(không có)_ | False | In nội dung transcript ra màn hình |

**Ví dụ:**

```bash
# Lấy transcript, lưu TXT và SRT
python cli.py transcript "https://youtu.be/abc123"

# Lấy transcript tiếng Việt, xuất Markdown, in ra màn hình
python cli.py transcript "https://youtu.be/abc123" -l vi -f md --show

# Xuất JSON để xử lý thêm bằng code
python cli.py transcript "https://youtu.be/abc123" -f json -o ./data
```

---

### 2.3 Lệnh `info`

**Xem thông tin cơ bản của video** — nhanh nhất trong các lệnh.

```bash
python cli.py info <URL>
```

**Không có tùy chọn thêm.** Output là bảng thông tin gồm:
- Tiêu đề, Tác giả, ID Kênh
- Số lượt xem, Lượt thích, Số bình luận
- Thời lượng, Ngày đăng, Thể loại, Tags

**Ví dụ:**

```bash
python cli.py info "https://youtu.be/dQw4w9WgXcQ"
python cli.py info "dQw4w9WgXcQ"  # Dùng Video ID trực tiếp
```

---

### 2.4 Lệnh `formats`

**Liệt kê tất cả định dạng tải video/audio có sẵn.**

```bash
python cli.py formats <URL>
```

Output dạng bảng gồm: Format ID, Độ phân giải, Extension, Loại (Video+Audio / Video only / Audio only), Bitrate.

**Ví dụ:**

```bash
python cli.py formats "https://youtu.be/abc123"
```

---

## 3. Tham Số Chung

Các tùy chọn áp dụng cho **tất cả lệnh**, đặt trước tên lệnh:

```bash
python cli.py [--verbose | --quiet] <LỆNH> <URL>
```

| Tùy Chọn | Viết Tắt | Mô Tả |
|-----------|----------|-------|
| `--verbose` | `-v` | Hiển thị log chi tiết (DEBUG level) |
| `--quiet` | `-q` | Chỉ hiển thị lỗi (WARNING level) |

**Ví dụ:**

```bash
# Xem log chi tiết để debug
python cli.py -v analyze "https://youtu.be/abc123"

# Chạy im lặng, chỉ hiện lỗi
python cli.py -q transcript "https://youtu.be/abc123" -f srt
```

---

## 4. Định Dạng Xuất Transcript

Dùng với `-f` (có thể kết hợp nhiều format bằng dấu phẩy: `-f txt,srt,json`):

| Format | Extension | Mô Tả | Dùng Khi |
|--------|-----------|-------|---------|
| `txt` | `.txt` | Timestamp + nội dung | Đọc thông thường |
| `srt` | `.srt` | SubRip Subtitle chuẩn | Import vào phần mềm video |
| `json` | `.json` | Dữ liệu cấu trúc đầy đủ | Xử lý bằng code |
| `csv` | `.csv` | Bảng start/end/duration/text | Excel, pandas |
| `md` | `.md` | Markdown table | Tài liệu, Wiki |
| `plain` | `.plain.txt` | Chỉ text thuần, không timestamp | NLP, AI processing |

**Ví dụ file TXT:**
```
Transcript for video: Rick Astley - Never Gonna Give You Up
Channel: Rick Astley
--------------------------------------------------

[00:04] (3.52s) We're no strangers to love
[00:08] (2.96s) You know the rules and so do I
```

**Ví dụ file SRT:**
```
1
00:00:04,000 --> 00:00:07,520
We're no strangers to love

2
00:00:08,000 --> 00:00:10,960
You know the rules and so do I
```

---

## 5. Python API

Dùng `YouTubeAnalyzer` trực tiếp trong code Python:

### Import

```python
from ytb_analyzer import YouTubeAnalyzer, YouTubeAnalyzerError
```

### Khởi Tạo

```python
analyzer = YouTubeAnalyzer(
    url="https://youtube.com/watch?v=dQw4w9WgXcQ",
    output_dir="./output",   # Thư mục lưu file (mặc định: ".")
    max_retries=3,            # Số lần retry khi lỗi mạng
    retry_delay=1.0,          # Thời gian chờ giữa các retry (giây)
    timeout=30,               # Timeout kết nối (giây)
)
```

### Lấy Thông Tin

```python
# Thông tin cơ bản
info = analyzer.video_info          # VideoInfo dataclass
print(info.title)
print(info.view_count)
print(info.duration_minutes)

# Dạng dict để hiển thị
info_dict = analyzer.get_basic_info()
```

### Phân Tích Mô Tả

```python
desc = analyzer.get_description_analysis()
print(desc.length)      # Số ký tự
print(desc.links)       # List URLs
print(desc.hashtags)    # List hashtags
```

### Lấy Transcript

```python
# Lấy transcript (tiếng Việt ưu tiên, fallback tiếng Anh)
transcript = analyzer.get_transcript(languages=["vi", "en"])

if transcript.has_data:
    print(transcript.full_text)            # Toàn bộ text
    print(transcript.stats.total_words)   # Số từ
    print(transcript.stats.speaking_rate) # Tốc độ nói (từ/phút)
    
    for entry in transcript.entries:
        print(f"[{entry.start:.1f}s] {entry.text}")
```

### Phân Tích Toàn Bộ

```python
result = analyzer.analyze(languages=["vi", "en"])

# Lưu JSON
json_path = analyzer.save_analysis_json(result)

# Lưu transcript nhiều format
saved_files = analyzer.save_transcript(
    result,
    formats=["txt", "srt", "json"]
)
for f in saved_files:
    print(f"Đã lưu: {f}")
```

### Định Dạng Video

```python
formats = analyzer.get_formats()       # List[FormatInfo]
links = analyzer.get_download_links()  # List[DownloadLink], sắp xếp theo chất lượng

best = links[0]
print(f"Chất lượng cao nhất: {best.resolution} ({best.extension})")
print(f"URL tải: {best.url}")
```

### Xử Lý Lỗi

```python
from ytb_analyzer import (
    YouTubeAnalyzerError,
    InvalidURLError,
    VideoNotFoundError,
    TranscriptNotAvailableError,
    NetworkError,
)

try:
    analyzer = YouTubeAnalyzer(url="...")
    result = analyzer.analyze()
except InvalidURLError as e:
    print(f"URL không hợp lệ: {e}")
except VideoNotFoundError as e:
    print(f"Không tìm thấy video: {e}")
except NetworkError as e:
    print(f"Lỗi mạng: {e}")
except YouTubeAnalyzerError as e:
    print(f"Lỗi chung: {e}")
```

### Xuất Format Tùy Chỉnh

```python
from ytb_analyzer import get_formatter

formatter = get_formatter("srt")
content = formatter.format(transcript.entries, analyzer.video_info)
print(content)

# Lưu vào file tùy chỉnh
from pathlib import Path
formatter.save(transcript.entries, Path("my_subtitle.srt"), analyzer.video_info)
```

---

## 6. Ví Dụ Thực Tế

### Ví Dụ 1: Tải phụ đề tiếng Việt để học

```bash
python cli.py transcript "https://youtu.be/VIDEO_ID" -l vi -f srt,txt -o ./subtitles
```

### Ví Dụ 2: Phân tích video và lưu tất cả dữ liệu

```bash
python cli.py analyze "https://youtu.be/VIDEO_ID" \
    -o ./analysis_output \
    -l vi,en \
    -f txt,srt,json,csv \
    -v
```

### Ví Dụ 3: Script Python batch nhiều video

```python
from ytb_analyzer import YouTubeAnalyzer, YouTubeAnalyzerError
from pathlib import Path

urls = [
    "https://youtu.be/video1",
    "https://youtu.be/video2",
    "https://youtu.be/video3",
]

output_dir = Path("./batch_output")

for url in urls:
    try:
        analyzer = YouTubeAnalyzer(url, output_dir=output_dir)
        result = analyzer.analyze(languages=["vi", "en"])
        
        analyzer.save_analysis_json(result)
        analyzer.save_transcript(result, formats=["txt", "srt"])
        
        print(f"✓ Xong: {result.video_info.title}")
    except YouTubeAnalyzerError as e:
        print(f"✗ Lỗi {url}: {e}")
```

### Ví Dụ 4: Kiểm tra URL hợp lệ

```python
from ytb_analyzer import is_valid_youtube_url, extract_video_id

urls = [
    "https://youtu.be/abc123",
    "https://youtube.com/shorts/xyz789",
    "abc123XYZ_-a",  # Video ID trực tiếp
    "https://google.com",  # Không hợp lệ
]

for url in urls:
    if is_valid_youtube_url(url):
        vid_id = extract_video_id(url)
        print(f"✓ Hợp lệ | ID: {vid_id}")
    else:
        print(f"✗ Không hợp lệ: {url}")
```

---

## 7. Xử Lý Lỗi Thường Gặp

### ❌ `InvalidURLError: URL không hợp lệ`

**Nguyên nhân:** URL không phải YouTube hợp lệ.

**URL hỗ trợ:**
```
https://www.youtube.com/watch?v=VIDEO_ID
https://youtu.be/VIDEO_ID
https://youtube.com/embed/VIDEO_ID
https://youtube.com/shorts/VIDEO_ID
https://youtube.com/live/VIDEO_ID
VIDEO_ID   ← Video ID 11 ký tự trực tiếp
```

---

### ❌ `VideoNotFoundError: Không tìm thấy video`

**Nguyên nhân có thể:**
- Video bị xóa hoặc riêng tư
- Video bị giới hạn theo vùng địa lý
- URL đúng nhưng video không tồn tại

**Kiểm tra:**
1. Mở URL trong trình duyệt xem có xem được không
2. Thử VPN nếu nghi bị geo-restrict

---

### ❌ `Video không có transcript`

**Nguyên nhân:**
- Video chưa có phụ đề thủ công
- YouTube chưa tạo phụ đề tự động
- Video quá ngắn hoặc âm thanh không rõ

**Giải pháp:**
- Dùng lệnh `formats` để kiểm tra video có tải được không
- Thử `--lang en` vì tiếng Anh thường có auto-generated captions

---

### ❌ `NetworkError: Lỗi mạng`

**Giải pháp:**
1. Kiểm tra kết nối internet
2. Thử tăng số retry: `-r 5`
3. YouTube có thể đang rate-limit, chờ vài phút rồi thử lại

---

### ❌ Lỗi encoding trên Windows console

Nếu gặp lỗi `UnicodeEncodeError` khi in tiếng Việt:

```bash
# Chạy với encoding UTF-8
chcp 65001
python cli.py analyze "URL"
```

---

### ❌ `ModuleNotFoundError: No module named 'ytb_analyzer'`

**Nguyên nhân:** Chạy `cli.py` từ thư mục khác.

**Giải pháp:** Luôn chạy lệnh từ thư mục gốc của dự án (`ytb-dlp-2/`):

```bash
cd path/to/ytb-dlp-2
python cli.py ...
```

---

## 8. Cấu Hình Nâng Cao

File `config.py` chứa các giá trị mặc định:

```python
from config import Config

config = Config(
    request_timeout=30,          # Timeout HTTP (giây)
    max_retries=3,               # Số lần retry
    retry_delay=1.0,             # Thời gian chờ giữa retry (giây)
    output_dir="./output",       # Thư mục xuất mặc định
    default_languages=["vi", "en"],  # Ngôn ngữ ưu tiên
    log_level="INFO",            # DEBUG, INFO, WARNING, ERROR
    max_translation_languages=5, # Số ngôn ngữ dịch tối đa
)
```

> **Lưu ý:** Hiện tại `Config` phải được truyền thủ công vào code. Phiên bản tương lai sẽ hỗ trợ file `.env` hoặc `config.yaml`.

---

## 📞 Hỗ Trợ

- **Gặp lỗi?** Chạy với `-v` để xem log chi tiết rồi báo lỗi
- **Tính năng mới?** Tạo Issue trên GitHub

---

*YouTube Analyzer V2.0.0 — Tài liệu cập nhật 2026-05-01*
