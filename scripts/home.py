"""Trang chủ chung của các bộ giảng, và các trang chuyển hướng giữ đường dẫn cũ."""
import json
import shutil

from layout import COURSES, DOCS, SITE, SITE_NAME, SITE_SUB, esc, page, write, write_redirect

THEME = {"light": "#f7f2e7", "dark": "#17140f"}   # nền của style.css, dùng cho thanh tiêu đề của app
ICONS = "assets/icons/"

# Địa chỉ cũ từng có trước khi Nội Kinh nằm trong noi-kinh/, và nơi chúng chuyển tới.
LEGACY = {"tong-hop.html": "chuyen-de.html", "tim-kiem.html": "tra-cuu.html", "thuat-ngu.html": "tra-cuu.html"}


def build(built):
    """`built`: {mã bộ: danh sách bài} của mọi bộ đã dựng."""
    cards = []
    for c in COURSES.values():
        lessons = built[c["id"]]
        hours = round(sum(l["thoi_luong"] for l in lessons) / 3600)
        kind = c["the_trang_chu"] if c["bien_soan"] else "Lời giảng kèm video, có tìm kiếm"
        cards.append(
            f'<a class="course" href="{c["thu_muc"]}index.html"><span class="seal" aria-hidden="true">{c["an"]}</span>'
            f'<div><h2>{esc(c["ten"])}</h2><p>{esc(c["mo_ta"])}.</p>'
            f'<p class="meta">{len(lessons)} {c["don_vi"].lower()} · {hours} giờ</p>'
            f'<span class="chip">{kind}</span></div></a>'
        )
    content = f"""
<section class="hero">
<h1>{SITE_NAME}</h1>
<p class="lead">{SITE_SUB}</p>
</section>
<h2 class="sr-only">Các bộ giảng</h2>
<div class="courses">{''.join(cards)}</div>
<p class="note-box">Phần chuyên đề, ý chính và thuật ngữ (ở bộ nào có) do AI biên soạn từ lời giảng,
chưa được người có chuyên môn rà soát.</p>
"""
    write(SITE / "index.html", page(f"{SITE_NAME} · {SITE_SUB}", content, course=None))
    write(SITE / "offline.html", page(f"Chưa có mạng · {SITE_NAME}", """
<section class="hero">
<h1>Chưa có mạng</h1>
<p class="lead">Trang này chưa được lưu trên máy. Các trang đã mở trước đó vẫn đọc được. Video cần có mạng mới xem.</p>
<p><a class="chip" href="index.html">Về trang chủ</a></p>
</section>
""", course=None))
    manifest()


def manifest():
    """Khai báo để trình duyệt cho cài trang như một app. Đường dẫn tính từ docs/, nên chạy được ở mọi tên miền."""
    write(SITE / "manifest.webmanifest", json.dumps({
        "id": "./",
        "name": SITE_NAME,
        "short_name": "Bài giảng Đông y",
        "description": SITE_SUB,
        "lang": "vi",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "background_color": THEME["light"],
        "theme_color": THEME["light"],
        "icons": [
            {"src": ICONS + "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": ICONS + "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": ICONS + "maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        "shortcuts": [
            {"name": c["ten"], "url": c["thu_muc"] + "index.html", "icons": [
                {"src": ICONS + "icon-192.png", "sizes": "192x192", "type": "image/png"}]}
            for c in COURSES.values()
        ],
    }, ensure_ascii=False, indent=2) + "\n")


def redirects():
    """Mỗi trang của Nội Kinh từng ở docs/ (docs/bai/05.html, docs/chuyen-de.html...): để lại một trang chuyển
    sang địa chỉ mới, giữ nguyên "?..." và "#...", để đường dẫn đã chia sẻ vẫn mở được."""
    for folder in ("bai", "he-thong", "text"):
        shutil.rmtree(SITE / folder, ignore_errors=True)
    for page_path in DOCS.rglob("*.html"):
        rel = page_path.relative_to(DOCS)
        if str(rel) != "index.html":  # docs/index.html giờ là trang chủ chung
            write_redirect(SITE / rel, "../" * (len(rel.parts) - 1) + f"{DOCS.name}/{rel}")
    for old, new in LEGACY.items():
        write_redirect(SITE / old, f"{DOCS.name}/{new}")
