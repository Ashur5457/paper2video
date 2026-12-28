"""Mechanical checks. FAIL stops the render; REVIEW lists what a person or a second agent must judge."""
import re, unicodedata
import picture
from job import clock, say

LONGEST = 5 * 60 + 20
NUM = re.compile(r"(?<![A-Za-z\d.])(\d+(?:\.\d+)?)(?:\s*(萬|億|million|billion))?")
TIMES = {"": 1, "萬": 10**4, "億": 10**8, "million": 10**6, "billion": 10**9}
POINTER = re.compile(r"(?:Figs?\.?|Tables?|Eqs?\.?|圖|(?<!代)表)\s*S?\d+|^\d+\. ")  # figure references and list numbers claim nothing
ZH = {c: i for i, c in enumerate("零一二三四五六七八九")} | {"兩": 2, "两": 2, "〇": 0}
ZH_UNIT = {"十": 10, "百": 100, "千": 1000}


def numbers(s):
    s = re.sub(r"(?<=\d),(?=\d{3})", "", POINTER.sub("", s))
    return {str(float(n) * TIMES[u]) for n, u in NUM.findall(s)}


def zh_numbers(s):
    out = set()
    for w in re.findall(r"[零〇一二兩两三四五六七八九十百千萬万]+(?:[點点][零〇一二三四五六七八九]+)?", s):
        whole, _, frac = w.replace("点", "點").partition("點")
        total = unit = 0
        for c in whole:
            if c in ZH:
                unit = ZH[c]
            elif c in "萬万":  # multiplies everything before it
                total, unit = (total + unit or 1) * 10000, 0
            else:
                total += (unit or 1) * ZH_UNIT[c]
                unit = 0
        digits = "".join(str(ZH[c]) for c in frac)
        out.add(str(float(f"{total + unit}.{digits or 0}")))
    return out


def squash(s):
    s = unicodedata.normalize("NFKC", s).replace("\u00ad", "").replace("◦", "°")
    s = re.sub(r"[‐‑‒–—−]", "-", s)
    s = re.sub(r"[\ufffe\u0002]\s*|-\s*\n", "", s)
    return re.sub(r"[\s-]+", "", s).lower()


def contrast(a, b):
    def lum(h):
        v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def check_claims(job):
    texts, bad, look = {}, [], []
    for cid, c in job.claims.items():
        if "quote" not in c:
            look.append(f"claim {cid}: " + (f"derived, {c['derived']}" if "derived" in c else f"not from the paper, {c.get('note', 'NO REASON GIVEN')}"))
            continue
        src = c["src"]
        if src not in texts:
            f = job.dir / "paper" / f"{src}.txt"
            texts[src] = [squash(p) for p in f.read_text(encoding="utf-8").split("\f")] if f.exists() else []
        q = squash(c["quote"])
        page = next((i for i, p in enumerate(texts[src], 1) if q in p), 0)
        page = page or next((i for i, (a, b) in enumerate(zip(texts[src], texts[src][1:]), 1) if q in a + b), 0)
        if not page:
            bad.append(f"claim {cid}: quote not found in paper/{src}.txt")
        extra = numbers(" ".join(c.get("values", []))) - numbers(c["quote"])
        if extra:
            look.append(f"claim {cid}: {sorted(extra)} not in its quote ({src} p.{page})")
    return bad, look


def covered(job, ids):
    out = set()
    for i in ids:
        c = job.claims[i]
        out |= numbers(c.get("quote", "")) | numbers(" ".join(c.get("values", [])))
    return out


def check_words(job, lang, drawn):
    bad = []
    for sc in job.scenes:
        allow = numbers(" ".join(sc.get("allow", {})))
        in_scene = set(allow)
        for n, ln in enumerate(sc["lines"], 1):
            at, cap, spoken = f"{sc['id']} line {n}", ln[lang]["cap"], say(ln, lang)
            unknown = [i for i in ln.get("claims", []) if i not in job.claims]
            if unknown:
                bad.append(f"{at}: unknown claims {unknown}")
                continue
            ok = covered(job, ln.get("claims", []))
            in_scene |= ok
            for x in sorted(numbers(cap) - ok - allow):
                bad.append(f"{at}: {x} in the caption has no claim")
            if lang == "zh" and re.search(r"\d", spoken):
                bad.append(f"{at}: write the numbers in 'say' as Chinese words")
            elif lang == "zh":
                for x in sorted(numbers(cap) - zh_numbers(spoken)):
                    bad.append(f"{at}: caption says {x}, narration does not")
        for s in drawn.get(sc["id"], []):
            for x in sorted(numbers(s) - in_scene):
                bad.append(f"{sc['id']} on screen: {x} in \"{s}\" has no claim")
    return bad


def check_colours(job):
    p = job.v["palette"]
    return [f"palette: {a} on {b} has contrast {contrast(p[a], p[b]):.1f}, needs 4.5"
            for a in ("ink", "muted", "accent", "warn") for b in ("bg", "panel") if contrast(p[a], p[b]) < 4.5]


def run(job, lang):
    bad, look = check_claims(job)
    drawn, layout = picture.audit(job, lang)
    bare = [f"{sc['id']} line {n}" for sc in job.scenes for n, ln in enumerate(sc["lines"], 1) if not ln.get("claims")]
    if bare:
        look.append("lines without a source, fine only if they state no fact: " + ", ".join(bare))
    length = job.cues(lang)["end"]
    if length > LONGEST:
        look.append(f"{clock(length)} long, meant to stay near 5:00: cut what this viewer needs least, or make a second video")
    bad += check_colours(job) + check_words(job, lang, drawn) + layout
    for s in look:
        print("REVIEW", s)
    for s in bad:
        print("FAIL  ", s)
    print(f"{lang}: {len(bad)} fail, {len(look)} to review, {len(job.claims)} claims, {clock(length)} long")
    return not bad
