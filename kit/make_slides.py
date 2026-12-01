"""Turn one 1080x1920 food image into two TikTok slides with outlined text.

Usage: python3 make_slides.py IMAGE OUT_DIR "slide 1 text" "slide 2 text"
Use \n inside a text argument for a line break.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
W, H = 1080, 1920


def fit(img):
    """Scale and pad onto a white 1080x1920 canvas without cropping the food."""
    img = img.convert("RGB")
    scale = min(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(img, ((W - img.width) // 2, (H - img.height) // 2))
    return canvas


def draw_text(img, text, size=92, center_y=0.30):
    """White text with a thick black outline, centered, kept clear of TikTok's buttons."""
    out = img.copy()
    d = ImageDraw.Draw(out)
    lines = text.replace("\\n", "\n").split("\n")
    # One size for every line, shrunk until the widest line clears the right-side buttons.
    font = ImageFont.truetype(FONT, size)
    while max(d.textlength(l, font=font) for l in lines) > W * 0.80 and font.size > 40:
        font = ImageFont.truetype(FONT, font.size - 4)
    line_h = int(font.size * 1.18)
    y = int(H * center_y) - line_h * len(lines) // 2
    for line in lines:
        w = d.textlength(line, font=font)
        d.text(((W - w) / 2, y), line, font=font, fill="white",
               stroke_width=max(6, font.size // 11), stroke_fill="black")
        y += line_h
    return out


def main():
    src, out_dir, text1, text2 = sys.argv[1:5]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base = fit(Image.open(src))
    draw_text(base, text1).save(out / "slide1.jpg", quality=90)
    draw_text(base, text2, size=84).save(out / "slide2.jpg", quality=90)
    print(out / "slide1.jpg", out / "slide2.jpg")


if __name__ == "__main__":
    main()
