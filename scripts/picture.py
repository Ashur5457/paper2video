"""Drives engine/player.html: audit, contact sheets, frames, encoding."""
import io, json, os, shutil, subprocess
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from PIL import Image, ImageDraw
import physics
from job import ROOT, ffmpeg, font, three

FPS = 24


def player(job, lang):
    data = dict(V=job.v, LANG=lang, CUES=job.cues(lang), JOB=job.dir.as_uri() + "/")
    page = (ROOT / "engine" / "player.html").read_text(encoding="utf-8")
    page = page.replace("@@FONT@@", font().as_uri())
    page = page.replace("/*@@DATA@@*/", "Object.assign(window," + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + ");")
    page = page.replace("/*@@KIT@@*/", (ROOT / "engine" / "kit.js").read_text(encoding="utf-8"))
    scenes = (job.dir / "scenes.js").read_text(encoding="utf-8")
    page = page.replace("/*@@SCENES@@*/", scenes)
    if "view(" in scenes:  # 3D only where a job uses it
        files = [three(), ROOT / "engine" / "space.js", *physics.scripts(job)]
        page = page.replace("<!--@@SPACE@@-->", "".join(f'<script src="{p.as_uri()}"></script>' for p in files))
    f = job.build / f"player.{lang}.html"
    f.write_text(page, encoding="utf-8")
    return f


@contextmanager
def browser(html):
    from playwright.sync_api import sync_playwright
    errors = []
    with sync_playwright() as p:
        exe = "/opt/pw-browsers/chromium"
        b = p.chromium.launch(executable_path=exe if os.path.exists(exe) else None,
                              args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--allow-file-access-from-files"])
        page = b.new_page(viewport=dict(width=1920, height=1080))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(html.as_uri())
        if errors:  # a syntax error leaves no scenes at all; report the cause, not the symptom
            raise SystemExit("scenes.js: " + errors[0])
        page.evaluate("ready()")
        yield page
        b.close()
    if errors:
        raise SystemExit("scenes.js: " + errors[0])


def moments(cues):
    """middle and end of every line"""
    return [(i, a["start"] + (a["end"] - a["start"]) * f) for i, a in enumerate(cues["lines"]) for f in (0.55, 0.98)]


def audit(job, lang):
    """every string drawn per scene, and text that collides or leaves the frame"""
    drawn, bad, seen = {}, [], set()
    with browser(player(job, lang)) as page:
        for i, t in moments(job.cues(lang)):
            scene, strings, issues = page.evaluate("t => audit(t)", t)
            drawn.setdefault(scene, set()).update(strings)
            for s in issues:
                if (scene, s) not in seen:
                    seen.add((scene, s))
                    bad.append(f"{scene} at {t:.1f}s: {s}")
    return drawn, bad


def stills(job, lang):
    shots = []
    with browser(player(job, lang)) as page:
        for i, t in moments(job.cues(lang)):
            page.evaluate("t => render(t)", t)
            im = Image.open(io.BytesIO(page.screenshot(type="jpeg", quality=90))).resize((640, 360), Image.LANCZOS)
            ImageDraw.Draw(im).text((560, 6), f"{t:.1f}s", fill="#888")
            shots.append(im)
    for old in job.build.glob(f"sheet.{lang}.*.jpg"):
        old.unlink()
    for n in range(0, len(shots), 12):
        part = shots[n:n + 12]
        sheet = Image.new("RGB", (3 * 646, (len(part) + 2) // 3 * 366), "#777")
        for k, im in enumerate(part):
            sheet.paste(im, (k % 3 * 646 + 3, k // 3 * 366 + 3))
        f = job.build / f"sheet.{lang}.{n // 12 + 1}.jpg"
        sheet.save(f, quality=90)
        print(f)


def shoot(args):
    html, out, a, b = args
    last = None
    with browser(Path(html)) as page:
        for i in range(a, b):
            f = Path(out) / f"{i:05d}.jpg"
            changed = page.evaluate("t => render(t)", i / FPS)
            if changed or last is None:
                page.screenshot(path=str(f), type="jpeg", quality=92)
            else:
                shutil.copyfile(last, f)
            last = f


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def render(job, lang):
    voice = job.build / f"voice.{lang}.wav"
    if not voice.exists():
        raise SystemExit(f"no narration yet: run p2v.py voice {job.dir} {lang}")
    cues, frames = job.cues(lang), job.build / "frames" / lang
    shutil.rmtree(frames, ignore_errors=True)
    frames.mkdir(parents=True)
    n, k = round(cues["end"] * FPS), min(4, os.cpu_count() or 1)
    html = player(job, lang)
    with ProcessPoolExecutor(k) as pool:
        list(pool.map(shoot, [(str(html), str(frames), n * i // k, n * (i + 1) // k) for i in range(k)]))
    out = job.dir / "out"
    out.mkdir(exist_ok=True)
    mp4 = out / f"{job.v['name']}.{lang}.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames / "%05d.jpg"), "-i", str(voice),
                    "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(mp4)], check=True)
    lines = [ln[lang]["cap"] for sc in job.scenes for ln in sc["lines"]]
    mp4.with_suffix(".srt").write_text("\n".join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{s}\n"
                                       for i, (c, s) in enumerate(zip(cues["lines"], lines), 1)), encoding="utf-8")
    shutil.rmtree(frames)
    print(mp4)
