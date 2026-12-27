"""Narration: one take per scene, checked and timed by speech recognition."""
import difflib, hashlib, json, re
import numpy as np, soundfile as sf
from job import asr_model, lay_out, say

MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice"
VOICE = {
    "zh": dict(speaker="Serena", language="Chinese", instruct="像老师面对面跟学生讲解一样，语气自然亲切，语速适中，有正常的停顿。"),
    "en": dict(speaker="Aiden", language="English", instruct="Speak like a researcher explaining an experiment to a colleague: natural, clear, at a moderate pace, with normal pauses."),
}
MAX_DIFF = 0.12
_tts = _asr = None


def tts():
    global _tts
    if _tts is None:
        import os, torch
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


def record(job, lang, sc):
    v = {**VOICE[lang], **({"speaker": job.v["voice"][lang]} if lang in job.v.get("voice", {}) else {})}
    text = ("" if lang == "zh" else " ").join(say(ln, lang) for ln in sc["lines"])
    take = sc.get("take", {}).get(lang, 7)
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


def spelled(s):
    """English number words -> digits, because the recogniser writes either form"""
    out, num = [], None
    for w in re.findall(r"[a-z]+|\d+|[^\sa-z\d]+", s.lower().replace("-", " ").replace("percent", " ")):
        if w in EN:
            num = (num or 0) + EN[w]
        elif w in ("hundred", "thousand") and num is not None:
            num *= 100 if w == "hundred" else 1000
        elif not (w == "and" and num is not None and num % 100 == 0):
            if num is not None:
                out.append(str(num))
                num = None
            out.append(w)
    return letters("".join(out + ([str(num)] if num is not None else []))).replace("O", "0")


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


def split(a, sr, texts):
    """(start, end) of every line inside one take, plus what was heard and how far it is from the script"""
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
    a, b = spelled(" ".join(texts)), spelled(text)
    return list(zip(starts, ends)), text, 1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()



def make(job, lang):
    timed, clips, ok, sr = [], [], True, 24000
    for sc in job.scenes:
        f = record(job, lang, sc)
        a, sr = sf.read(f, dtype="float32")
        spans, text, diff = split(a, sr, [say(ln, lang) for ln in sc["lines"]])
        good = diff <= MAX_DIFF and all(e - s > 0.3 for s, e in spans)
        ok &= good
        print("ok   " if good else "CHECK", f"{lang} {sc['id']} {len(a) / sr:.1f}s diff {diff:.2f}", "" if diff < 0.005 else text)
        i, j = max(0, int((spans[0][0] - 0.05) * sr)), min(len(a), int((spans[-1][1] + 0.15) * sr))
        a = a[i:j]
        a = a * 0.1 / np.sqrt((a[abs(a) > 0.01] ** 2).mean())
        fade = np.linspace(0, 1, int(0.01 * sr), dtype="float32")
        a[:len(fade)] *= fade
        a[-len(fade):] *= fade[::-1]
        clips.append(a)
        timed.append((sc, [(s - i / sr, e - i / sr) for s, e in spans], len(a) / sr))
    cues = lay_out(timed)
    track = np.zeros(int(cues["end"] * sr) + 1, dtype="float32")
    t = 0.5
    for a in clips:
        k = int(t * sr)
        track[k:k + len(a)] = a
        t += len(a) / sr + 0.8
    sf.write(job.build / f"voice.{lang}.wav", track, sr)
    (job.build / f"cues.{lang}.json").write_text(json.dumps(cues, indent=1), encoding="utf-8")
    print(f"{lang}: {cues['end']:.0f} s")
    return ok
