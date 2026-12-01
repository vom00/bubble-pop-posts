"""Publish videos to the repo's `media` branch and print their public URLs.

The media branch is rebuilt as a single commit holding only the last KEEP_DAYS days of
videos, so the repo never grows. Main keeps the kit and the log.
Usage: python3 publish_media.py DATE(YYYY-MM-DD) FILE.mp4 [FILE.mp4 ...]
"""
import datetime as dt
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

REPO = "https://github.com/vom00/bubble-pop-posts"
RAW = "https://raw.githubusercontent.com/vom00/bubble-pop-posts/media"
KEEP_DAYS = 7


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def main():
    day, files = sys.argv[1], [Path(f) for f in sys.argv[2:]]
    work = Path(tempfile.mkdtemp())
    old = work / "old"
    try:
        git("clone", "-q", "--depth", "1", "--branch", "media", REPO, str(old), cwd=work)
    except subprocess.CalledProcessError:
        old.mkdir()
    new = work / "new"
    new.mkdir()
    cutoff = dt.date.fromisoformat(day) - dt.timedelta(days=KEEP_DAYS)
    for d in old.glob("20??-??-??"):
        if dt.date.fromisoformat(d.name) >= cutoff:
            shutil.copytree(d, new / d.name)
    (new / day).mkdir(exist_ok=True)
    for f in files:
        shutil.copy(f, new / day / f.name)
    git("init", "-q", "-b", "media", cwd=new)
    git("add", "-A", cwd=new)
    git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
        f"Media through {day}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", cwd=new)
    git("remote", "add", "origin", REPO, cwd=new)
    git("push", "-q", "-f", "origin", "media", cwd=new)
    for f in files:
        url = f"{RAW}/{day}/{f.name}"
        for _ in range(10):  # raw links can take a few seconds to appear
            try:
                urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20)
                break
            except Exception:
                time.sleep(6)
        else:
            sys.exit(f"Not reachable: {url}")
        print(url)


if __name__ == "__main__":
    main()
