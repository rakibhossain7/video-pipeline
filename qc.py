"""Delivery gate for a finished video. Needs ffmpeg and ffprobe, no Python packages.
  python3 qc.py out/final.mp4 [--silent]    exit 0 = PASS
  python3 qc.py --selftest"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SIZES = {(720, 1280), (1080, 1920), (1280, 720), (1920, 1080), (1080, 1080), (720, 1080)}


def run(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def check(path, silent=False):
    """Return a list of problems; empty means the file can be delivered."""
    bad = []
    streams = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", path).stdout)["streams"]
    video = [s for s in streams if s["codec_type"] == "video"]
    audio = [s for s in streams if s["codec_type"] == "audio"]
    if not video:
        return ["no video stream"]
    v = video[0]
    if (v["width"], v["height"]) not in SIZES:
        bad.append(f"size {v['width']}x{v['height']} is not a delivery size")
    if (v["codec_name"], v["pix_fmt"]) != ("h264", "yuv420p"):
        bad.append(f"need h264/yuv420p, got {v['codec_name']}/{v['pix_fmt']}")

    # Clips joined without re-encoding keep their own settings; players and filters then misbehave.
    frames = run("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "frame=width,height,pix_fmt,color_range,color_space", "-of", "csv=p=0", path).stdout
    kinds = {line.strip(",") for line in frames.split()}
    if len(kinds) > 1:
        bad.append(f"video settings change mid-file: {sorted(kinds)}")

    log = run("ffmpeg", "-hide_banner", "-i", path, "-an", "-vf",
              "blackdetect=d=0.3,freezedetect=d=2.5", "-f", "null", "-").stderr
    bad += [f"black at {t}s" for t in re.findall(r"black_start:([\d.]+)", log)]
    bad += [f"picture frozen from {t}s" for t in re.findall(r"freeze_start: ([\d.]+)", log)]

    if silent:
        return bad
    if not audio:
        return bad + ["no audio (pass --silent if intended)"]
    log = run("ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr
    summary = log[log.rindex("Summary:"):]
    lufs = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary)[1])
    peak = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary)[1])
    if not -15.5 <= lufs <= -12.5:
        bad.append(f"loudness {lufs} LUFS, want -14")
    if peak > -1.0:
        bad.append(f"peak {peak} dBTP, want -1 or lower")
    return bad


def selftest():
    with tempfile.TemporaryDirectory() as tmp:
        good, bad = str(Path(tmp) / "good.mp4"), str(Path(tmp) / "bad.mp4")
        for out, size, colour in ((good, "720x1280", "testsrc2"), (bad, "640x480", "color=black")):
            sep = ":" if "=" in colour else "="
            run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"{colour}{sep}s={size}:d=3:r=30",
                "-pix_fmt", "yuv420p", "-c:v", "libx264", out)
        assert check(good, silent=True) == [], check(good, silent=True)
        found = " ".join(check(bad))
        assert all(word in found for word in ("size", "black", "no audio")), found
    print("selftest PASS")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        problems = check(sys.argv[1], "--silent" in sys.argv)
        print("\n".join(f"FAIL: {p}" for p in problems) or "PASS")
        sys.exit(1 if problems else 0)
