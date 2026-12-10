"""Dựng một bộ giảng chưa có phần biên soạn (mục lục, ý chính, chuyên đề).

Mỗi tập có trang riêng (video và lời giảng có mốc thời gian), có trang danh sách và trang tìm
kiếm lời giảng, và có bản chép dạng Markdown. Dùng cho mọi bộ có "bien_soan": false trong data/courses.json.
"""
import json
import shutil
import unicodedata

from layout import COURSES, DISCLAIMER, SITE, SOURCE_LABEL, esc, hours, page, watch_url, write
from transcript import ROOT, clock, load_videos, paragraphs

NOTE = ("Chữ chép tự động từ video, chưa hiệu đính, có thể sai tên vị thuốc, liều lượng hoặc thuật ngữ. "
        "Bộ này chưa có phần ý chính, chuyên đề và định nghĩa thuật ngữ.")


def ascii_unit(course):
    """Đơn vị của bộ ("Tập", "Bài") viết không dấu, dùng làm tên tệp."""
    text = unicodedata.normalize("NFD", COURSES[course]["don_vi"].lower().replace("đ", "d"))
    return "".join(ch for ch in text if not unicodedata.combining(ch))


def load_lessons(course):
    lessons = []
    for video in load_videos(course):
        paras = paragraphs(video)
        seen = set()
        for p in paras:
            anchor = p["t"]
            while anchor in seen:
                anchor += 1
            seen.add(anchor)
            p["anchor"] = f"t-{anchor}"
        lessons.append({**video, "paras": paras, "slug": f"{video['so']:02d}",
                        "so_tu": sum(len(p["text"].split()) for p in paras)})
    return lessons


def build_lesson(course, lesson, prev, nxt, count):
    name = COURSES[course]["ten"]
    unit = COURSES[course]["don_vi"]
    n, vid = lesson["so"], lesson["id"]
    body = "\n".join(
        f'<p id="{p["anchor"]}"><a class="ts" href="{watch_url(vid, p["t"])}" data-seek="{p["t"]}" '
        f'title="Phát video từ đây">{clock(p["t"])}</a>{esc(p["text"])}</p>'
        for p in lesson["paras"]
    )

    def step(other, label, cls):
        if not other:
            return "<span></span>"
        return f'<a class="{cls}" href="{other["slug"]}.html"><small>{label}</small>{unit} {other["so"]}</a>'

    pager = f'<nav class="pager">{step(prev, f"← {unit} trước", "prev")}{step(nxt, f"{unit} sau →", "next")}</nav>'
    content = f"""
<div class="lesson">
<aside>
<div class="player"><iframe id="player" src="https://www.youtube-nocookie.com/embed/{vid}?rel=0"
 data-video="{vid}" title="Video {unit.lower()} {n}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen"
 referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
</aside>
<article>
<p class="eyebrow">{unit} {n} / {count} · {hours(lesson['thoi_luong'])}</p>
<h1>{esc(name)}, {unit.lower()} {n}</h1>
<p class="note-box">{NOTE}</p>
<div class="transcript">
{body}
</div>
{pager}
</article>
</div>
"""
    write(SITE / COURSES[course]["thu_muc"] / "bai" / f"{lesson['slug']}.html",
          page(f"{unit} {n} · {name}", content, depth=1, active="lessons", scripts=("lesson.js",), course=course))


def transcript_markdown(course, lesson):
    link = watch_url(lesson["id"], 0).removesuffix("&t=0s")
    out = [f"# {COURSES[course]['ten']}, {COURSES[course]['don_vi'].lower()} {lesson['so']}", "", f"Video: {link}",
           f"Nguồn chữ: {SOURCE_LABEL[lesson['nguon_loi']]}", "", f"> {DISCLAIMER}", ""]
    out += [f"[`{clock(p['t'])}`]({watch_url(lesson['id'], p['t'])}) {p['text']}\n" for p in lesson["paras"]]
    return "\n".join(out)


def build_index(course, lessons):
    info = COURSES[course]
    name = info["ten"]
    total = sum(l["thoi_luong"] for l in lessons)
    tiles = "".join(
        f'<a class="card" href="bai/{l["slug"]}.html"><span class="num">{l["so"]}</span>'
        f'<p class="eyebrow">{hours(l["thoi_luong"])}</p></a>'
        for l in lessons
    )
    content = f"""
<section class="hero">
<h1>{esc(name)}</h1>
<p class="lead">{esc(info["mo_ta"])}: {len(lessons)} {info["don_vi"].lower()}, {round(total / 3600)} giờ.</p>
<form class="searchbar" action="tra-cuu.html">
<input type="search" name="q" placeholder="Tìm: {esc(info["vi_du"])}…" aria-label="Từ cần tìm">
<button>Tìm</button>
</form>
</section>
<p class="note-box">{NOTE}</p>
<div class="cards tiles">{tiles}</div>
"""
    write(SITE / COURSES[course]["thu_muc"] / "index.html",
          page(f"{name} · {info['mo_ta']}", content, depth=0, active="lessons", course=course))


def build_search(course, lessons):
    name = COURSES[course]["ten"]
    data = {
        "unit": COURSES[course]["don_vi"], "terms": [], "topics": [], "notes": [],
        "lessons": [{"n": l["so"], "s": l["slug"], "p": [[p["anchor"], p["t"], p["text"]] for p in l["paras"]]}
                    for l in lessons],
    }
    write(SITE / "assets" / f"search-{course}.js",
          "window.SEARCH_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
    content = f"""
<h1>Tra cứu</h1>
<form class="searchbar" id="form" action="tra-cuu.html">
<input type="search" id="q" name="q" placeholder="Gõ có dấu hoặc không dấu" aria-label="Từ cần tìm">
<button>Tìm</button>
</form>
<p class="note-box">{NOTE}</p>
<noscript><p>Tìm kiếm cần bật JavaScript.</p></noscript>
<p id="status" aria-live="polite"></p>
<div id="results"></div>
<div id="glossary"></div>
"""
    write(SITE / COURSES[course]["thu_muc"] / "tra-cuu.html",
          page(f"Tra cứu · {name}", content, depth=0, active="lookup",
               scripts=(f"search-{course}.js", "search.js"), course=course))


def build(course):
    """Dựng toàn bộ một bộ giảng; trả về danh sách bài (tập)."""
    lessons = load_lessons(course)
    for folder in (SITE / COURSES[course]["thu_muc"], ROOT / "transcripts" / course):
        shutil.rmtree(folder, ignore_errors=True)
    for i, lesson in enumerate(lessons):
        build_lesson(course, lesson, lessons[i - 1] if i else None,
                     lessons[i + 1] if i + 1 < len(lessons) else None, len(lessons))
        write(ROOT / "transcripts" / course / f"{ascii_unit(course)}-{lesson['slug']}.md",
              transcript_markdown(course, lesson))
    build_index(course, lessons)
    build_search(course, lessons)
    return lessons
