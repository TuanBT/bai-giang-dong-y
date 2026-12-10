"""Tạo danh sách bài giảng của từng bộ (tệp "tep_video" trong data/courses.json)
từ metadata yt-dlp trong data/meta/.

Chỉ giữ các trường cần dùng: file .info.json gốc chứa URL tải có địa chỉ IP
nên không được đưa lên git.
"""
import json
import re
from pathlib import Path

from transcript import load_courses

ROOT = Path(__file__).resolve().parent.parent

COURSES = load_courses()


def course_of(title):
    """Bộ nào thì tên bộ ("tieu_de" trong data/courses.json) nằm trong tiêu đề video."""
    found = [c["id"] for c in COURSES if c["tieu_de"] in title]
    if len(found) != 1:
        raise SystemExit(f"Không biết video thuộc bộ nào: {title}")
    return found[0]


by_course = {c["id"]: [] for c in COURSES}
for path in sorted((ROOT / "data" / "meta").glob("*.info.json")):
    info = json.loads(path.read_text())
    if info.get("_type") == "playlist":
        continue
    number = re.search(r"(?:Bài|Lesson|Tập)\s*0*(\d+)", info["title"])
    if not number:
        raise SystemExit(f"Không đọc được số bài: {info['title']}")
    vid = info["id"]
    by_course[course_of(info["title"])].append(
        {
            "so": int(number.group(1)),
            "id": vid,
            "tieu_de_goc": info["title"],
            "thoi_luong": info["duration"],
            "ngay_dang": info["upload_date"],
            "nguon_loi": "youtube" if (ROOT / "data" / "subs" / f"{vid}.vi-orig.json3").exists() else "whisper",
        }
    )

for course, videos in by_course.items():
    videos.sort(key=lambda v: v["so"])
    numbers = [v["so"] for v in videos]
    if len(set(numbers)) != len(numbers):
        raise SystemExit(f"{course}: trùng số bài: {numbers}")
    out = ROOT / "data" / next(c["tep_video"] for c in COURSES if c["id"] == course)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(videos, ensure_ascii=False, indent=1) + "\n")
    print(f"{course}: {len(videos)} bài:", numbers)
    print("  whisper:", [v["so"] for v in videos if v["nguon_loi"] == "whisper"])
