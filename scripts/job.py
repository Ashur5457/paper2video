"""Job folder, video.json and shared downloads."""
import json, os, shutil, tarfile, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("P2V_CACHE", Path.home() / ".cache" / "paper2video"))
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf"
ASR = "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17"
ASR_URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{ASR}.tar.bz2"
THREE_URL = "https://registry.npmjs.org/three/-/three-0.159.0.tgz"  # last release with a plain script build
PALETTE = dict(bg="#e9edf0", panel="#ffffff", ink="#15191c", muted="#505a62", line="#aeb8c0", accent="#1f5f8b", warn="#c02a1d")


class Job:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        self.v = json.loads((self.dir / "video.json").read_text(encoding="utf-8"))
        self.v["palette"] = {**PALETTE, **self.v.get("palette", {})}
        self.scenes, self.claims = self.v["scenes"], self.v.get("claims", {})
        self.langs = self.v["langs"]
        self.build = self.dir / "build"
        self.build.mkdir(exist_ok=True)

    def cues(self, lang):
        f = self.build / f"cues.{lang}.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else estimate(self, lang)


def say(line, lang):
    return line[lang].get("say") or line[lang]["cap"]


def clock(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def lay_out(timed):
    """timed: [(scene, [(start, end) per line], length)] -> cues with absolute times"""
    t, lines, scenes = 0.5, [], []
    for i, (sc, spans, length) in enumerate(timed):
        scenes.append(dict(id=sc["id"], start=round(t - 0.45 if i else 0, 3)))
        lines += [dict(scene=sc["id"], start=round(t + a, 3), end=round(t + b, 3)) for a, b in spans]
        t += length + 0.8 + sc.get("think", 0)
    return dict(lines=lines, scenes=scenes, end=round(t + 1.2, 2))


def estimate(job, lang):
    """timings from text length, so drawings can start before the narration exists"""
    rate, timed = (0.21 if lang == "zh" else 0.065), []
    for sc in job.scenes:
        t, spans = 0, []
        for ln in sc["lines"]:
            d = len(say(ln, lang)) * rate
            spans.append((t, t + d))
            t += d + 0.6
        timed.append((sc, spans, t - 0.6))
    return lay_out(timed)


def fetch(url, dest):
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        print("download", url)
        part = dest.with_suffix(".part")
        with urllib.request.urlopen(url) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f)
        part.replace(dest)
    return dest


def font():
    return fetch(FONT_URL, CACHE / "NotoSansTC.ttf")


def three():
    js = CACHE / "three-0.159.0.min.js"
    if not js.exists():
        with tarfile.open(fetch(THREE_URL, CACHE / "three.tgz")) as t:
            js.write_bytes(t.extractfile("package/build/three.min.js").read())
    return js


def asr_model():
    d = CACHE / ASR
    if not (d / "tokens.txt").exists():
        with tarfile.open(fetch(ASR_URL, CACHE / "asr.tar.bz2")) as t:
            t.extractall(CACHE, filter="data")
    return d


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if not exe:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
    return exe


def new_job(folder):
    d = Path(folder)
    if (d / "video.json").exists():
        raise SystemExit(f"{d} already holds a job")
    shutil.copytree(ROOT / "example", d, dirs_exist_ok=True, ignore=shutil.ignore_patterns("build", "out"))
    print(f"{d}: copied the example; replace video.json, scenes.js, paper/ and sim/")


def add_paper(folder, pid, file):
    d = Path(folder) / "paper"
    d.mkdir(parents=True, exist_ok=True)
    if Path(file).suffix.lower() == ".docx":
        import word
        return word.add(d, pid, file)
    import pypdfium2
    doc = pypdfium2.PdfDocument(file)
    (d / f"{pid}.txt").write_text("\f".join(p.get_textpage().get_text_range() for p in doc), encoding="utf-8")
    pages = d / "pages"
    pages.mkdir(exist_ok=True)
    for i, p in enumerate(doc, 1):
        p.render(scale=3).to_pil().convert("RGB").save(pages / f"{pid}-{i:02d}.jpg", quality=92)
    print(f"{pid}: {len(doc)} pages -> {d}")
