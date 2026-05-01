# Cài đặt thư viện cần thiết
!pip install yt-dlp pandas youtube-transcript-api

# Import thư viện
import yt_dlp
import pandas as pd
import json
from datetime import datetime
import time
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import JSONFormatter
import re

class YouTubeAnalyzer:
    def __init__(self, url):
        self.url = url
        self.video_id = self._extract_video_id(url)
        self.ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False
        }
        self.video_info = self._get_video_info()

    def _extract_video_id(self, url):
        """Trích xuất video ID từ URL"""
        pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
        match = re.search(pattern, url)
        if match:
            return match.group(1)
        return None

    def _get_video_info(self):
        """Lấy thông tin video từ yt-dlp"""
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                return ydl.extract_info(self.url, download=False)
        except Exception as e:
            print(f"Lỗi khi lấy thông tin video: {str(e)}")
            return None

    def get_transcript(self):
        """Lấy và phân tích transcript của video"""
        if not self.video_id:
            return None, None, None

        try:
            # Lấy danh sách các transcript có sẵn
            transcript_list = YouTubeTranscriptApi.list_transcripts(self.video_id)

            # Thông tin về các transcript có sẵn
            available_transcripts = {
                "manual": [],
                "generated": [],
                "translated": []
            }

            # Lấy transcript gốc
            try:
                original = transcript_list.find_manually_created_transcript()
                available_transcripts["manual"] = original.language_code
            except:
                try:
                    original = transcript_list.find_generated_transcript()
                    available_transcripts["generated"] = original.language_code
                except:
                    original = None

            # Lấy danh sách ngôn ngữ có thể dịch
            try:
                available_transcripts["translated"] = [
                    trans.language_code
                    for trans in transcript_list.translation_languages
                ]
            except:
                pass

            # Lấy nội dung transcript
            transcript_data = None
            if original:
                transcript_data = original.fetch()

                # Tính toán thêm thống kê
                total_words = sum(len(entry['text'].split()) for entry in transcript_data)
                total_duration = sum(entry['duration'] for entry in transcript_data)

                # Thêm thống kê vào kết quả
                transcript_stats = {
                    "Tổng số từ": total_words,
                    "Thời lượng tổng (giây)": round(total_duration, 2),
                    "Tốc độ nói (từ/phút)": round((total_words / total_duration) * 60, 2),
                    "Số đoạn": len(transcript_data),
                    "Ngôn ngữ gốc": original.language_code,
                    "Loại transcript": "Thủ công" if isinstance(available_transcripts["manual"], str) else "Tự động sinh",
                    "Các ngôn ngữ có thể dịch": len(available_transcripts["translated"])
                }

                return transcript_data, transcript_stats, available_transcripts

            return None, None, available_transcripts

        except Exception as e:
            print(f"Lỗi khi lấy transcript: {str(e)}")
            return None, None, None

    def get_transcript_download_url(self):
        """Tạo URL để tải transcript"""
        if not self.video_id:
            return None

        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(self.video_id)
            transcript_data = None
            download_urls = []

            # Thử lấy transcript thủ công trước
            try:
                transcript = transcript_list.find_manually_created_transcript()
                transcript_data = transcript.fetch()
                download_urls.append({
                    'language': transcript.language_code,
                    'type': 'Manual',
                    'data': transcript_data
                })
            except:
                pass

            # Thử lấy transcript tự động
            try:
                transcript = transcript_list.find_generated_transcript()
                transcript_data = transcript.fetch()
                download_urls.append({
                    'language': transcript.language_code,
                    'type': 'Auto-generated',
                    'data': transcript_data
                })
            except:
                pass

            # Lấy các bản dịch có sẵn
            try:
                for lang in transcript_list.translation_languages:
                    translated = transcript_list.translate(lang.language_code)
                    download_urls.append({
                        'language': lang.language_code,
                        'type': 'Translated',
                        'data': translated.fetch()
                    })
            except:
                pass

            return download_urls

        except Exception as e:
            print(f"Lỗi khi lấy URL transcript: {str(e)}")
            return None

    def save_all_transcripts(self, transcript_urls):
        """Lưu tất cả các transcript có sẵn"""
        if not transcript_urls:
            return False

        try:
            for trans in transcript_urls:
                language = trans['language']
                type_str = trans['type']
                data = trans['data']

                # Tạo tên file
                filename = f"transcript_{language}_{type_str}.txt"

                # Lưu file
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"Transcript for video: {self.video_info.get('title', 'Unknown')}\n")
                    f.write(f"Language: {language}\n")
                    f.write(f"Type: {type_str}\n")
                    f.write("-" * 50 + "\n\n")

                    for entry in data:
                        start_time = int(entry['start'])
                        minutes = start_time // 60
                        seconds = start_time % 60
                        duration = round(entry['duration'], 2)
                        f.write(f"[{minutes:02d}:{seconds:02d}] ({duration}s) {entry['text']}\n")

                print(f"Đã lưu transcript {language} ({type_str}) vào file '{filename}'")

                # Tạo thêm file SRT cho subtitle
                srt_filename = f"subtitle_{language}_{type_str}.srt"
                with open(srt_filename, 'w', encoding='utf-8') as f:
                    for i, entry in enumerate(data, 1):
                        start = self._format_time(entry['start'])
                        end = self._format_time(entry['start'] + entry['duration'])
                        f.write(f"{i}\n{start} --> {end}\n{entry['text']}\n\n")

                print(f"Đã lưu subtitle {language} ({type_str}) vào file '{srt_filename}'")

            return True
        except Exception as e:
            print(f"Lỗi khi lưu transcript: {str(e)}")
            return False

    def _format_time(self, seconds):
        """Format thời gian cho định dạng SRT"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = seconds % 60
        milliseconds = int((seconds - int(seconds)) * 1000)
        seconds = int(seconds)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

    def get_basic_info(self):
        """Lấy thông tin cơ bản của video"""
        if not self.video_info:
            return {}

        try:
            # Chuyển đổi thời gian tải lên
            upload_date = self.video_info.get('upload_date', '')
            if upload_date:
                upload_date = f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}"

            return {
                "Tiêu đề": self.video_info.get('title', 'N/A'),
                "Tác giả": self.video_info.get('uploader', 'N/A'),
                "ID Kênh": self.video_info.get('channel_id', 'N/A'),
                "Số lượt xem": f"{self.video_info.get('view_count', 0):,}",
                "Thời lượng (giây)": self.video_info.get('duration', 0),
                "Thời lượng (phút)": round(self.video_info.get('duration', 0) / 60, 2),
                "Ngày đăng": upload_date,
                "URL Thumbnail": self.video_info.get('thumbnail', 'N/A'),
                "Lượt thích": f"{self.video_info.get('like_count', 0):,}",
                "Lượt không thích": f"{self.video_info.get('dislike_count', 0):,}",
                "Số bình luận": f"{self.video_info.get('comment_count', 0):,}",
                "Thể loại": self.video_info.get('categories', ['N/A'])[0],
                "Tags": ', '.join(self.video_info.get('tags', ['N/A']))[:100] + '...' if self.video_info.get('tags') else 'N/A'
            }
        except Exception as e:
            print(f"Lỗi khi xử lý thông tin cơ bản: {str(e)}")
            return {}

    def get_format_info(self):
        """Lấy thông tin về các định dạng có sẵn"""
        if not self.video_info or 'formats' not in self.video_info:
            return []

        try:
            formats_data = []
            for f in self.video_info['formats']:
                # Chuyển đổi filesize thành MB nếu có
                filesize = f.get('filesize', 0)
                if isinstance(filesize, (int, float)):
                    filesize_mb = round(filesize / (1024 * 1024), 2)
                else:
                    filesize_mb = 'N/A'

                format_info = {
                    "format_id": f.get('format_id', 'N/A'),
                    "Độ phân giải": f.get('resolution', 'N/A'),
                    "Định dạng": f.get('ext', 'N/A'),
                    "Kích thước (MB)": filesize_mb,
                    "FPS": f.get('fps', 'N/A'),
                    "Bitrate": f"{round(f.get('tbr', 0), 1)} kbps" if f.get('tbr') else 'N/A',
                    "Loại": self._get_format_type(f),
                    "Download URL": f.get('url', 'N/A')
                }
                formats_data.append(format_info)
            return formats_data
        except Exception as e:
            print(f"Lỗi khi xử lý thông tin định dạng: {str(e)}")
            return []

    def _get_format_type(self, format_dict):
        """Xác định loại định dạng"""
        has_video = format_dict.get('vcodec', 'none') != 'none'
        has_audio = format_dict.get('acodec', 'none') != 'none'

        if has_video and has_audio:
            return "Video + Audio"
        elif has_video:
            return "Video only"
        elif has_audio:
            return "Audio only"
        return "Unknown"

    def get_description_analysis(self):
        """Phân tích mô tả video"""
        if not self.video_info:
            return {}

        try:
            desc = self.video_info.get('description', '')
            import re

            links = re.findall(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', desc)
            hashtags = re.findall(r'#\w+', desc)

            return {
                "Độ dài mô tả": len(desc),
                "Số dòng": len(desc.split('\n')),
                "Số links": len(links),
                "Links": '\n'.join(links[:5]) + '...' if len(links) > 5 else '\n'.join(links),
                "Số hashtags": len(hashtags),
                "Hashtags": ', '.join(hashtags)
            }
        except Exception as e:
            print(f"Lỗi khi phân tích mô tả: {str(e)}")
            return {}

    def get_download_links(self):
        """Lấy các link tải video"""
        formats = self.get_format_info()
        download_links = []

        for fmt in formats:
            if fmt['Loại'] == "Video + Audio" and fmt['Độ phân giải'] != 'N/A':
                download_links.append({
                    'resolution': fmt['Độ phân giải'],
                    'format': fmt['Định dạng'],
                    'size': fmt['Kích thước (MB)'],
                    'url': fmt['Download URL']
                })

        return sorted(download_links, key=lambda x: x['resolution'], reverse=True)

    def analyze_video(self):
        """Phân tích toàn bộ thông tin video"""
        if not self.video_info:
            return None

        # Lấy transcript và thống kê
        transcript_data, transcript_stats, available_transcripts = self.get_transcript()

        return {
            "Thông tin cơ bản": self.get_basic_info(),
            "Phân tích mô tả": self.get_description_analysis(),
            "Thông tin định dạng": self.get_format_info(),
            "Download Links": self.get_download_links(),
            "Transcript": {
                "Dữ liệu": transcript_data,
                "Thống kê": transcript_stats,
                "Ngôn ngữ có sẵn": available_transcripts
            }
        }

def display_analysis(analysis, analyzer):
    """Hiển thị kết quả phân tích"""
    if not analysis:
        print("Không có dữ liệu để hiển thị")
        return

    # Hiển thị thông tin cơ bản
    if analysis.get("Thông tin cơ bản"):
        print("\n=== THÔNG TIN CƠ BẢN ===")
        basic_info_df = pd.DataFrame.from_dict(analysis["Thông tin cơ bản"], orient='index', columns=['Giá trị'])
        display(basic_info_df)

    # Hiển thị phân tích mô tả
    if analysis.get("Phân tích mô tả"):
        print("\n=== PHÂN TÍCH MÔ TẢ ===")
        desc_analysis_df = pd.DataFrame.from_dict(analysis["Phân tích mô tả"], orient='index', columns=['Giá trị'])
        display(desc_analysis_df)

    # Hiển thị thông tin transcript
    if analysis.get("Transcript"):
        print("\n=== THÔNG TIN TRANSCRIPT ===")
        transcript_info = analysis["Transcript"]

        if transcript_info["Thống kê"]:
            print("Thống kê transcript:")
            transcript_stats_df = pd.DataFrame.from_dict(transcript_info["Thống kê"],
                                                       orient='index', columns=['Giá trị'])
            display(transcript_stats_df)

            # Lấy và lưu tất cả transcript có sẵn
            transcript_urls = analyzer.get_transcript_download_url()
            if transcript_urls:
                print("\nĐang tải và lưu các transcript có sẵn...")
                analyzer.save_all_transcripts(transcript_urls)

        if transcript_info["Ngôn ngữ có sẵn"]:
            print("\nNgôn ngữ transcript có sẵn:")
            for type_, langs in transcript_info["Ngôn ngữ có sẵn"].items():
                if langs:
                    print(f"- {type_}: {langs if isinstance(langs, str) else ', '.join(langs)}")

    # Hiển thị link tải video
    if analysis.get("Download Links"):
        print("\n=== LINK TẢI VIDEO ===")
        print("Link tải video chất lượng cao nhất:")
        best_quality = analysis["Download Links"][0]
        print(f"- Độ phân giải: {best_quality['resolution']}")
        print(f"- Định dạng: {best_quality['format']}")
        print(f"- Kích thước: {best_quality['size']} MB")
        print(f"- URL: {best_quality['url']}\n")

        print("Các chất lượng khác:")
        for link in analysis["Download Links"][1:]:
            print(f"- {link['resolution']} ({link['format']}, {link['size']} MB)")

def main():
    print("CHƯƠNG TRÌNH PHÂN TÍCH VIDEO YOUTUBE")
    print("-" * 40)

    url = input("Nhập URL video YouTube: ")

    try:
        analyzer = YouTubeAnalyzer(url)
        analysis = analyzer.analyze_video()

        if analysis:
            display_analysis(analysis, analyzer)

            # Lưu kết quả
            with open('video_analysis.json', 'w', encoding='utf-8') as f:
                json.dump(analysis, f, ensure_ascii=False, indent=2, default=str)
            print("\nĐã lưu kết quả phân tích vào file 'video_analysis.json'")
        else:
            print("Không thể phân tích video. Vui lòng kiểm tra URL và thử lại.")

    except Exception as e:
        print(f"Có lỗi xảy ra: {str(e)}")
        print("\nGợi ý khắc phục:")
        print("1. Kiểm tra kết nối internet")
        print("2. Kiểm tra URL video có chính xác không")
        print("3. Video có thể bị giới hạn hoặc riêng tư")
        print("4. Video có thể không có transcript")

if __name__ == "__main__":
    main()