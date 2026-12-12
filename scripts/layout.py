"""Khung trang và hàm tiện ích dùng chung cho các trang web."""
import html
import json
import unicodedata

from transcript import ROOT, load_courses

SITE = ROOT / "docs"            # gốc của trang web: trang chủ, assets, các bộ giảng
DOCS = SITE / "noi-kinh"        # nơi Nội Kinh từng nằm ở docs/ gốc; home.redirects() để lại trang chuyển hướng
CHANNEL_URL = "https://www.youtube.com/@Coyky"
SITE_NAME = "Chép lời bài giảng Đông y"
SITE_SUB = "Bài giảng Đông y từ kênh Cổ Y Ký, chép thành chữ có mốc thời gian, kèm video và tìm kiếm."
SITE_SEAL = "古醫"
_MENU_FULL = (("start", "index.html", "Bắt đầu"), ("topics", "chuyen-de.html", "Chuyên đề"),
              ("lessons", "bai-giang.html", "Bài giảng"), ("lookup", "tra-cuu.html", "Tra cứu"))
_MENU_BASIC = (("lessons", "index.html", "Các tập"), ("lookup", "tra-cuu.html", "Tra cứu"))
# Các bộ giảng: khai báo trong data/courses.json, mỗi bộ ở một thư mục con của docs/.
COURSES = {
    c["id"]: {**c, "thu_muc": c["id"] + "/", "menu": _MENU_FULL if c["bien_soan"] else _MENU_BASIC}
    for c in load_courses()
}
DISCLAIMER = (
    "Chữ chép tự động từ video nên có thể sai. Nội dung để tham khảo, "
    "không thay thế việc khám và chữa bệnh."
)
SOURCE_LABEL = {"youtube": "phụ đề tự động của YouTube", "whisper": "Whisper large-v3-turbo"}
# Nút đổi giao diện: hiện mặt trăng khi đang sáng, mặt trời khi đang tối.
THEME_BUTTON = (
    '<button type="button" class="theme" id="theme" aria-label="Đổi giao diện sáng, tối">'
    '<svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'
    '<svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
    '<path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4m0-14.2-1.4 1.4M6.3 17.7l-1.4 1.4"/>'
    '</svg></button>'
)


def esc(text):
    return html.escape(str(text), quote=True)


def read(name):
    return json.loads((ROOT / "data" / name).read_text())


def nfc(text):
    return unicodedata.normalize("NFC", text)


def hours(seconds):
    h, m = divmod(round(seconds / 60), 60)
    return f"{h} giờ {m:02d} phút" if h else f"{m} phút"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)


def course_dir(course):
    """Thư mục docs/ của một bộ giảng."""
    return SITE / COURSES[course]["thu_muc"]


def page(title, body, depth=0, active="", scripts=(), *, course):
    """`depth`: số thư mục từ trang tới gốc của bộ giảng (hoặc tới docs/ nếu `course` là None: trang chung)."""
    here = COURSES[course] if course else None
    base = "../" * depth                 # tới gốc của bộ giảng
    root = base + ("../" if here else "")  # tới docs/
    if here:
        brand = (f'<a class="brand" href="{base}index.html"><span class="seal" aria-hidden="true">{here["an"]}</span>'
                 f'{here["ten"]}</a>')
        nav = "".join(
            f'<a href="{base}{href}"{" aria-current=page" if key == active else ""}>{label}</a>'
            for key, href, label in here["menu"]
        )
        menu = (f'<a class="switch" href="{root}index.html" title="Xem các bộ giảng khác">'
                f'<span class="long">Tất cả bộ giảng</span><span class="short">Các bộ</span></a>'
                f'<nav style="--n:{len(here["menu"])}">{nav}</nav>')
    else:
        brand = (f'<a class="brand" href="{root}index.html"><span class="seal" aria-hidden="true">{SITE_SEAL}</span>'
                 f'{SITE_NAME}</a>')
        menu = ""
    body_tag = "<body>" if here else '<body class="home">'
    tags = "".join(f'<script src="{root}assets/{s}" defer></script>' for s in (*scripts, "pwa.js"))
    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="theme-color" content="#f7f2e7">
<link rel="manifest" href="{root}manifest.webmanifest">
<link rel="icon" type="image/png" href="{root}assets/icons/favicon.png">
<link rel="apple-touch-icon" href="{root}assets/icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="Bài giảng Đông y">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<script src="{root}assets/theme.js"></script>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,400;0,600;0,700;1,400&family=Lora:wght@600;700&display=swap">
<link rel="stylesheet" href="{root}assets/style.css">
{tags}
</head>
{body_tag}
<header class="top">
{brand}
<div class="actions">{menu}{THEME_BUTTON}</div>
</header>
<main>
{body}
</main>
<footer>
<p>{DISCLAIMER} Nguồn video: <a href="{CHANNEL_URL}">kênh Cổ Y Ký</a>.</p>
</footer>
</body>
</html>
"""


def write_redirect(path, target):
    """Trang giữ đường dẫn cũ: chuyển ngay sang trang mới, giữ nguyên "?..." và "#..."."""
    write(path, f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex">
<title>{SITE_NAME}</title>
<script>location.replace("{target}" + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0; url={target}">
</head>
<body>
<p><a href="{target}">Chuyển sang trang mới</a></p>
</body>
</html>
""")


def watch_url(video_id, seconds):
    return f"https://www.youtube.com/watch?v={video_id}&t={seconds}s"
