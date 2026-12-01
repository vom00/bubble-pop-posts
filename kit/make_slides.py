"""Text in TikTok's own style (TikTok Sans, white, thin black outline, color emoji) on a 1080x1920 frame.

Usage: python3 make_slides.py IMAGE OUT_DIR "slide 1 text" "slide 2 text"
Use \n for a line break and \n\n for the wider gaps the pop-menu slide uses.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONT = HERE / "fonts" / "TikTokSans.ttf"
EMOJI = HERE / "fonts" / "NotoColorEmoji.ttf"
W, H = 1080, 1920


def text_font(size, weight=660):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([36, 100, weight, 0])  # optical size, width, weight, slant
    return f


def is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF


def runs(line):
    """Split a line into ('text'|'emoji', string) runs; drop variation selectors."""
    out = []
    for ch in line.replace("️", ""):
        kind = "emoji" if is_emoji(ch) else "text"
        if out and out[-1][0] == kind and kind == "text":
            out[-1] = (kind, out[-1][1] + ch)
        else:
            out.append((kind, ch))
    return out


def emoji_img(ch, px):
    f = ImageFont.truetype(str(EMOJI), 109)  # Noto Color Emoji is a fixed 109px bitmap font
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox() or (0, 0, 1, 1))
    return im.resize((round(im.width * px / im.height), px), Image.LANCZOS)


def line_width(d, line, font):
    w = 0
    for kind, s in runs(line):
        w += font.size * 1.0 + font.size * 0.08 if kind == "emoji" else d.textlength(s, font=font)
    return w


def fit(img):
    """Scale and pad onto a white 1080x1920 canvas without cropping the subject."""
    img = img.convert("RGB")
    scale = min(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), "white")
    canvas.paste(img, ((W - img.width) // 2, (H - img.height) // 2))
    return canvas


def draw_text(img, text, size=78, center_y=0.47):
    out = img.copy().convert("RGBA")
    d = ImageDraw.Draw(out)
    lines = text.replace("\\n", "\n").split("\n")
    font = text_font(size)
    while max(line_width(d, l, font) for l in lines) > W * 0.84 and font.size > 40:
        font = text_font(font.size - 3)
    line_h = int(font.size * 1.12)
    total = line_h * len(lines)
    y = int(H * center_y) - total // 2
    stroke = max(3, round(font.size / 16))
    for line in lines:
        x = (W - line_width(d, line, font)) / 2
        for kind, s in runs(line):
            if kind == "text":
                d.text((x, y), s, font=font, fill="white", stroke_width=stroke, stroke_fill="black")
                x += d.textlength(s, font=font)
            else:
                e = emoji_img(s, int(font.size * 0.95))
                out.alpha_composite(e, (int(x + font.size * 0.04), int(y + font.size * 0.12)))
                x += font.size * 1.08
        y += line_h
    return out


def main():
    src, out_dir, text1, text2 = sys.argv[1:5]
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    base = fit(Image.open(src))
    # Slide 2 is a closer crop of the same image, like the examples.
    z = 1.18
    cw, ch = int(W / z), int(H / z)
    close = base.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.LANCZOS)
    draw_text(base, text1).convert("RGB").save(out / "slide1.jpg", quality=90)
    draw_text(close, text2).convert("RGB").save(out / "slide2.jpg", quality=90)
    print(out / "slide1.jpg", out / "slide2.jpg")


if __name__ == "__main__":
    main()
