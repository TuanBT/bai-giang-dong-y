"""Vẽ biểu tượng app (con dấu "古醫") ra docs/assets/icons/. Chạy một lần khi muốn đổi hình; PNG đã vẽ được lưu cùng mã nguồn.

Cần Pillow (không nằm trong build.py) và một phông có chữ Hán; mặc định dùng Songti của macOS.
    python3 scripts/make_icons.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets" / "icons"
FONT, FACE = "/System/Library/Fonts/Songti.ttc", 2   # Songti TC Bold (mặt 0 của tệp này thiếu chữ 醫)
INK, PAPER = (154, 59, 43), (247, 242, 231)   # --accent và --bg của style.css
SCALE = 4                                      # vẽ to gấp 4 rồi thu nhỏ cho mép mịn


def seal(size, *, round_corners, glyph):
    """Hình vuông màu chu sa, hai chữ xếp dọc như con dấu. `glyph`: cỡ chữ theo tỉ lệ cạnh ảnh."""
    big = size * SCALE
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    if round_corners:
        draw.rounded_rectangle((0, 0, big - 1, big - 1), radius=big * 0.2, fill=INK)
    else:
        draw.rectangle((0, 0, big, big), fill=INK)   # maskable: hệ điều hành tự cắt hình
    font = ImageFont.truetype(FONT, int(big * glyph), index=FACE)
    for i, ch in enumerate("古醫"):
        # Căn từng chữ theo khung chữ thật, để hai chữ thẳng hàng dù nét khác bề rộng.
        left, top, right, bottom = draw.textbbox((0, 0), ch, font=font)
        w, h = right - left, bottom - top
        if not w or not h:
            raise SystemExit(f"Phông không có chữ {ch}")
        cx = big / 2
        cy = big * (0.31 if i == 0 else 0.69)
        draw.text((cx - w / 2 - left, cy - h / 2 - top), ch, font=font, fill=PAPER)
    return img.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # "any": góc bo, chữ to. "maskable": tràn viền, chữ nằm trong vùng an toàn (vòng tròn 80%).
    seal(512, round_corners=True, glyph=0.36).save(OUT / "icon-512.png")
    seal(192, round_corners=True, glyph=0.36).save(OUT / "icon-192.png")
    seal(512, round_corners=False, glyph=0.30).save(OUT / "maskable-512.png")
    seal(180, round_corners=False, glyph=0.32).convert("RGB").save(OUT / "apple-touch-icon.png")  # iOS tự bo góc
    seal(48, round_corners=True, glyph=0.40).save(OUT / "favicon.png")
    print("Đã vẽ:", ", ".join(sorted(p.name for p in OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
