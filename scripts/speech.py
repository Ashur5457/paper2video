"""Narration: one take per scene, checked and timed by speech recognition."""
import difflib, functools, hashlib, json, os, re
import numpy as np, soundfile as sf
from job import asr_model, clock, lay_out, say

MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"
VOICE = {
    "zh": dict(speaker="Serena", language="Chinese", instruct="像老师面对面跟学生讲解一样，语气自然亲切，语速适中，有正常的停顿。"),
    "en": dict(speaker="Aiden", language="English", instruct="Speak like a researcher explaining an experiment to a colleague: natural, clear, at a moderate pace, with normal pauses."),
}
MAX_DIFF = 0.12
SLOWEST = {"zh": 0.4, "en": 0.12}  # seconds per letter: the voice now and then drags a whole scene at half speed, with every word right
TAKES = (7, 11, 23)  # other readings of the same words, tried in this order
_tts = _asr = None


def tts():
    global _tts
    if _tts is None:
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")  # its big downloads break off behind some proxies; plain HTTP resumes
        import torch
        from qwen_tts import Qwen3TTSModel
        gpu = torch.cuda.is_available()
        _tts = Qwen3TTSModel.from_pretrained(os.environ.get("P2V_TTS", MODEL), device_map="cuda" if gpu else "cpu",
                                             dtype=torch.bfloat16, attn_implementation="sdpa")
    return _tts


def asr():
    global _asr
    if _asr is None:
        import sherpa_onnx
        d = asr_model()
        _asr = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(d / "model.int8.onnx"), tokens=str(d / "tokens.txt"), use_itn=False, num_threads=4)
    return _asr


def record(job, lang, sc, take):
    v = {**VOICE[lang], **({"speaker": job.v["voice"][lang]} if lang in job.v.get("voice", {}) else {})}
    text = ("" if lang == "zh" else " ").join(say(ln, lang) for ln in sc["lines"])
    key = hashlib.sha1(json.dumps([MODEL, v, text, take], ensure_ascii=False).encode()).hexdigest()[:10]
    f = job.build / "voice" / lang / f"{sc['id']}-{key}.wav"
    if not f.exists():
        import torch
        f.parent.mkdir(parents=True, exist_ok=True)
        torch.manual_seed(take)
        wav, sr = tts().generate_custom_voice(text=text, **v)
        sf.write(f, wav[0], sr)
    return f


def letters(s):
    return re.sub(r"[\W_]", "", s).upper()


EN = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
EN |= {w: 20 + 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}


def words(s):
    """English text -> [word, its place among the letters]; number words become digits, because the recogniser writes either form"""
    out, num, place = [], None, 0
    for w in re.findall(r"[a-z]+|\d+|[^\sa-z\d]+", s.lower().replace("-", " ")) + [""]:
        here, place = place, place + len(letters(w))
        if w == "percent" or (w == "and" and num and num[0] % 100 == 0):
            continue
        if w in EN:
            num = [num[0] + EN[w], num[1]] if num else [EN[w], here]
        elif w in ("hundred", "thousand") and num:
            num[0] *= 100 if w == "hundred" else 1000
        else:
            out += [[str(num[0]), num[1]]] if num else []
            num = None
            out += [[letters(w), here]] if letters(w) else []
    return out


def spelled(s):
    return "".join(w for w, _ in words(s)).replace("O", "0")


@functools.cache
def readings(c):
    """every way to say one character, without the tone; a letter or digit reads as itself"""
    from pypinyin import Style, pinyin
    return frozenset(pinyin(c, style=Style.NORMAL, heteronym=True, errors=lambda x: [x])[0])


def misheard(script, heard, when, lang):
    """places where the recording does not sound like the script: [second in the take, script, heard]"""
    a, b = [words(s) if lang == "en" else [[c, i] for i, c in enumerate(letters(s))] for s in (script, heard)]
    sound = lambda w: w if lang == "en" else min(readings(w))
    flat = lambda t: "".join(w for w, _ in t).replace("O", "0")
    alike = lambda x, y: flat(x) == flat(y) or (
        lang == "zh" and len(x) == len(y) and all(readings(p[0]) & readings(q[0]) for p, q in zip(x, y)))
    show = lambda t, i, j: (" " if lang == "en" else "").join(w for w, _ in t[max(0, i - 1):j + 1])  # with one neighbour, to find it
    out = []
    for op, i, j, k, n in difflib.SequenceMatcher(None, [sound(w) for w, _ in a], [sound(w) for w, _ in b], autojunk=False).get_opcodes():
        if op != "equal" and not alike(a[i:j], b[k:n]):
            out.append((when[min(b[min(k, len(b) - 1)][1], len(when) - 1)], show(a, i, j), show(b, k, n)))
    return out


def silences(a, sr, floor=0.012, shortest=0.12):
    w = int(sr * 0.02)
    quiet = [np.sqrt((a[i:i + w] ** 2).mean()) < floor for i in range(0, len(a) - w, w)] + [False]
    out, start = [], None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.02 >= shortest:
                out.append((start * 0.02, i * 0.02))
            start = None
    return out


def listen(a, sr):
    s = asr().create_stream()
    s.accept_waveform(sr, a)
    asr().decode_stream(s)
    heard, when = "", []
    for tok, t in zip(s.result.tokens, s.result.timestamps):
        for c in letters(tok):
            heard += c
            when.append(t)
    return s.result.text, heard, when


def split(a, sr, texts, lang):
    """(start, end) of every line inside one take, how far the whole take is from the script, and where"""
    text, heard, when = listen(a, sr)
    ref, first = "", []
    for x in texts:
        first.append(len(ref))
        ref += letters(x)
    sm = difflib.SequenceMatcher(None, ref, heard, autojunk=False)
    at = {i + k: when[j + k] for i, j, n in sm.get_matching_blocks() for k in range(n)}
    gaps = silences(a, sr)
    head = gaps[0][1] if gaps and gaps[0][0] < 0.05 else 0
    tail = gaps[-1][0] if gaps and gaps[-1][1] > len(a) / sr - 0.1 else len(a) / sr
    starts, ends = [head], []
    for x in first[1:]:
        k = min(at, key=lambda i: abs(i - x))
        near = [g for g in gaps if abs(g[1] - at[k]) < 1.5 and g[0] > starts[-1]] or [(at[k], at[k])]
        # the pause between two lines is long and close to where the next line is heard
        g = max(near, key=lambda g: 3 * (g[1] - g[0]) - abs(g[1] - at[k]))
        ends.append(g[0])
        starts.append(g[1])
    ends.append(tail)
    script = " ".join(texts)
    return list(zip(starts, ends)), 1 - difflib.SequenceMatcher(None, spelled(script), spelled(text), autojunk=False).ratio(), misheard(script, text, when, lang) if when else []


def best(job, lang, sc):
    """the reading that sounds most like the script; a `take` set by hand is kept as it is"""
    fixed, tried = sc.get("take", {}).get(lang), []
    for take in (fixed,) if fixed else TAKES:
        f = record(job, lang, sc, take)
        a, sr = sf.read(f, dtype="float32")
        spans, diff, off = split(a, sr, [say(ln, lang) for ln in sc["lines"]], lang)
        pace = len(a) / sr / len(letters("".join(say(ln, lang) for ln in sc["lines"])))
        good = diff <= MAX_DIFF and pace <= SLOWEST[lang] and all(e - s > 0.3 for s, e in spans)
        places = {x for _, x, _ in off}
        stuck = any(places and places == p[-2] for p in tried)  # wrong at the same words again: a new reading will not help
        tried.append((not good, len(off), len(tried), take, a, sr, spans, diff, off, places, pace))
        if stuck or (good and not off):
            break
    bad, _, _, take, a, sr, spans, diff, off, _, pace = min(tried, key=lambda t: t[:3])
    print("CHECK" if bad else "ok   ", f"{lang} {sc['id']} {len(a) / sr:.1f}s diff {diff:.2f}, {pace:.2f} s a letter, take {take} of {len(tried)} tried", flush=True)
    return a, sr, spans, off, not bad


def make(job, lang):
    timed, clips, doubts, ok, sr = [], [], [], True, 24000
    for sc in job.scenes:
        a, sr, spans, off, good = best(job, lang, sc)
        ok &= good
        i, j = max(0, int((spans[0][0] - 0.05) * sr)), min(len(a), int((spans[-1][1] + 0.15) * sr))
        a = a[i:j]
        a = a * 0.1 / np.sqrt((a[abs(a) > 0.01] ** 2).mean())
        fade = np.linspace(0, 1, int(0.01 * sr), dtype="float32")
        a[:len(fade)] *= fade
        a[-len(fade):] *= fade[::-1]
        clips.append(a)
        doubts.append([(s - i / sr, x, y) for s, x, y in off])
        timed.append((sc, [(s - i / sr, e - i / sr) for s, e in spans], len(a) / sr))
    cues = lay_out(timed)
    track = np.zeros(int(cues["end"] * sr) + 1, dtype="float32")
    t = 0.5
    for a, sc, off in zip(clips, job.scenes, doubts):
        k = int(t * sr)
        track[k:k + len(a)] = a
        for s, x, y in off:
            print(f"LISTEN {clock(t + s)} {sc['id']}: script {x} | heard {y}")
        t += len(a) / sr + 0.8 + sc.get("think", 0)
    sf.write(job.build / f"voice.{lang}.wav", track, sr)
    (job.build / f"cues.{lang}.json").write_text(json.dumps(cues, indent=1), encoding="utf-8")
    print(f"{lang}: {clock(cues['end'])}, {sum(map(len, doubts))} places to listen to")
    return ok
