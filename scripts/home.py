"""Trang chủ chung của các bộ giảng, và các trang chuyển hướng giữ đường dẫn cũ."""
import shutil

from layout import COURSES, DOCS, SITE, SITE_NAME, SITE_SUB, esc, page, write, write_redirect

# Địa chỉ cũ từng có trước khi Nội Kinh nằm trong noi-kinh/, và nơi chúng chuyển tới.
LEGACY = {"tong-hop.html": "chuyen-de.html", "tim-kiem.html": "tra-cuu.html", "thuat-ngu.html": "tra-cuu.html"}


def build(built):
    """`built`: {mã bộ: danh sách bài} của mọi bộ đã dựng."""
    cards = []
    for c in COURSES.values():
        lessons = built[c["id"]]
        hours = round(sum(l["thoi_luong"] for l in lessons) / 3600)
        kind = "Có chuyên đề, ý chính và thuật ngữ" if c["bien_soan"] else "Lời giảng kèm video, có tìm kiếm"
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
