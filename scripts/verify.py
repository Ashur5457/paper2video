"""Watches and listens to the finished mp4: what the audit of single moments cannot see."""
import re, subprocess
import numpy as np
from job import clock, ffmpeg
from picture import FPS
from speech import silences

W, H, RATE = 192, 108, 16000
STILL, PAUSE = 8, 1.5  # seconds


def decode(mp4, *args):
    return subprocess.run([ffmpeg(), "-v", "error", "-i", str(mp4), *args, "-"], capture_output=True, check=True).stdout


def runs(flags):
    """[first, last] of every stretch of True"""
    edge = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(flags, dtype=np.int8), [0]])))
    return list(zip(edge[::2], edge[1::2] - 1))


def motion(mp4):
    """for every frame: mean and largest change from the frame before, and mean change over two frames; drawing area only"""
    a = np.frombuffer(decode(mp4, "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo"), np.uint8).reshape(-1, H, W)[:, 20:92]
    gap = lambda i, n: np.abs(a[i].astype(np.int16) - a[i - n]) if i >= n else np.zeros((1, 1))
    one = [gap(i, 1) for i in range(len(a))]
    return np.array([x.mean() for x in one]), np.array([x.max() for x in one]), np.array([gap(i, 2).mean() for i in range(len(a))])


def flashes(mean, two):
    """single frames unlike both neighbours, while the neighbours agree. Several in a row are something that spins."""
    odd = np.minimum(mean[1:-1], mean[2:]) - two[2:] > 1.5
    return [a + 1 for a, b in runs(odd) if b - a < 2]


def loudness(mp4):
    log = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-i", str(mp4), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    end = log[log.rindex("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf)", end)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", end)[1])


def run(job, lang):
    mp4 = job.dir / "out" / f"{job.v['name']}.{lang}.mp4"
    if not mp4.exists():
        raise SystemExit(f"no video yet: run p2v.py render {job.dir} {lang}")
    bad, look = [], []
    mean, most, two = motion(mp4)
    sound = np.frombuffer(decode(mp4, "-vn", "-ac", "1", "-ar", str(RATE), "-f", "f32le"), np.float32)
    length = len(mean) / FPS
    for i in flashes(mean, two):
        strip = job.build / f"flash.{lang}.{i}.jpg"
        decode(mp4, "-vf", f"select=between(n\\,{i - 1}\\,{i + 1}),scale=640:-2,tile=3x1", "-frames:v", "1", "-y", str(strip), "-f", "null")
        look.append(f"{clock(i / FPS)} one frame flashes: open {strip}")
    for a, b in runs(most[1:] < 12):
        if (b - a) / FPS > STILL and b < len(most) - 2:
            look.append(f"{clock(a / FPS)} the picture stands still for {(b - a) / FPS:.0f} s")
    meant = {sc["id"]: sc.get("think", 0) for sc in job.scenes}
    ends = [(ln["end"], meant[ln["scene"]]) for ln in job.cues(lang)["lines"]]
    for a, b in silences(sound, RATE, shortest=PAUSE):
        asked = max((s for t, s in ends if abs(t - a) < 1), default=0)  # quiet left on purpose after a question
        if a > 1 and b < length - 2 and b - a > PAUSE + asked:
            look.append(f"{clock(a)} silence of {b - a:.1f} s")
    level, peak = loudness(mp4)
    if abs(level + 16) > 2 or peak > -0.3:
        bad.append(f"loudness {level:.1f} LUFS, peak {peak:.1f} dB; expected about -16 and below -0.3")
    if abs(len(sound) / RATE - length) > 0.5:
        bad.append(f"picture lasts {length:.1f} s, sound {len(sound) / RATE:.1f} s")
    for s in look:
        print("REVIEW", s)
    for s in bad:
        print("FAIL  ", s)
    print(f"{lang}: {mp4.name} {clock(length)}, {mp4.stat().st_size / 1e6:.0f} MB, {level:.1f} LUFS, {len(bad)} fail, {len(look)} to review")
    return not bad
