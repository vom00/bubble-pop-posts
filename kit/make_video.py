"""Build a 1080x1920 TikTok video: slow zoom on the food image, text in two beats, popping audio.

Usage: python3 make_video.py IMAGE AUDIO.wav OUT.mp4 "beat 1 text" "beat 2 text" [seconds]
Use \n inside a text argument for a line break.
"""
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from make_slides import fit, draw_text, W, H  # noqa: E402


def text_layer(text, size):
    """Transparent 1080x1920 PNG holding only the outlined text."""
    blank = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return draw_text(blank, text, size=size)


def main():
    img, audio, out, text1, text2 = sys.argv[1:6]
    seconds = float(sys.argv[6]) if len(sys.argv) > 6 else 10
    split = round(seconds * 0.4, 2)
    tmp = Path(tempfile.mkdtemp())
    fit(Image.open(img)).save(tmp / "base.png")
    text_layer(text1, 92).save(tmp / "t1.png")
    text_layer(text2, 84).save(tmp / "t2.png")
    frames = int(seconds * 30)
    zoom = f"zoompan=z='1+0.08*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps=30"
    graph = (f"[0:v]scale={W*2}:{H*2},{zoom}[bg];"
             f"[bg][1:v]overlay=0:0:enable='lt(t,{split})'[a];"
             f"[a][2:v]overlay=0:0:enable='gte(t,{split})',format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-loop", "1", "-t", str(seconds), "-i", str(tmp / "base.png"),
           "-loop", "1", "-t", str(seconds), "-i", str(tmp / "t1.png"),
           "-loop", "1", "-t", str(seconds), "-i", str(tmp / "t2.png"),
           "-i", audio,
           "-filter_complex", graph, "-map", "[v]", "-map", "3:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-r", "30",
           "-c:a", "aac", "-b:a", "160k", "-t", str(seconds),
           "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    main()
