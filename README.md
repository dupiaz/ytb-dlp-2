# 🎬 YouTube Analyzer V2

> Công cụ phân tích video YouTube mạnh mẽ — lấy thông tin, transcript, và link tải qua CLI hoặc Python API.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![yt-dlp](https://img.shields.io/badge/yt--dlp-2024%2B-red)](https://github.com/yt-dlp/yt-dlp)

---

## ✨ Tính Năng

- 📋 **Thông tin video** — tiêu đề, views, likes, duration, tags, categories
- 📝 **Transcript** — lấy phụ đề thủ công hoặc tự động, hỗ trợ đa ngôn ngữ
- 💾 **Xuất đa định dạng** — TXT, SRT, JSON, CSV, Markdown
- 📦 **Download links** — liệt kê URL tải theo chất lượng
- 🔍 **Phân tích mô tả** — trích xuất links, hashtags từ description
- 🖥️ **CLI đầy đủ** — 4 subcommands: `analyze`, `transcript`, `info`, `formats`
- 🐍 **Python API** — dùng trực tiếp trong code

---

## ⚡ Cài Đặt Nhanh

```bash
# 1. Clone hoặc download project
cd ytb-dlp-2

# 2. Cài dependencies
pip install -r requirements.txt

# 3. Kiểm tra hoạt động
python cli.py --help
```

**Yêu cầu:** Python 3.10+ | Internet connection

---

## 🚀 Sử Dụng Nhanh

```bash
# Phân tích video
python cli.py analyze "https://youtube.com/watch?v=dQw4w9WgXcQ"

# Chỉ lấy transcript tiếng Việt
python cli.py transcript "https://youtu.be/dQw4w9WgXcQ" -l vi

# Xem thông tin cơ bản
python cli.py info "https://youtu.be/dQw4w9WgXcQ"

# Liệt kê định dạng tải
python cli.py formats "https://youtu.be/dQw4w9WgXcQ"
```

---

## 📖 Tài Liệu Đầy Đủ

Xem [USERGUIDE.md](USERGUIDE.md) để biết toàn bộ hướng dẫn sử dụng.

---

## 🛠️ Cấu Trúc Dự Án

```
ytb-dlp-2/
├── cli.py              # CLI entry point
├── config.py           # Cấu hình mặc định
├── requirements.txt    # Dependencies
├── ytb_analyzer/       # Package chính
│   ├── core.py         # YouTubeAnalyzer class
│   ├── models.py       # Dataclasses
│   ├── transcript.py   # Quản lý transcript
│   ├── formatters.py   # Xuất TXT/SRT/JSON/CSV/MD
│   ├── validators.py   # Validate URL
│   ├── exceptions.py   # Custom exceptions
│   └── utils.py        # Utilities
└── tests/              # Unit tests
```

---

## 📦 Dependencies

| Package | Phiên Bản | Chức Năng |
|---------|-----------|-----------|
| `yt-dlp` | ≥2024.0.0 | Lấy thông tin & download video |
| `youtube-transcript-api` | ≥0.6.0 | Lấy transcript/phụ đề |

---

## 🤝 Góp Ý & Báo Lỗi

Tạo Issue hoặc Pull Request trên GitHub.

---

*YouTube Analyzer V2 — Phiên bản 2.0.0*
