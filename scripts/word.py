"""Text and pictures of a .docx, such as supporting information, with the standard library only."""
import re, zipfile
from pathlib import Path
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
ENDS = {W + "p": "\n", W + "tab": "\t", W + "br": "\n", W + "cr": "\n", W + "tr": "\n", W + "tc": "\t", W + "noBreakHyphen": "-"}
SKIP = {"{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback", W + "pPr", W + "rPr", W + "del", W + "instrText"}


def text(e):
    """words in reading order; a table row is one line with tabs, a page break is a form feed"""
    if e.tag in SKIP:
        return ""
    if e.tag in (W + "t", M + "t"):
        return e.text or ""
    if e.tag == W + "lastRenderedPageBreak" or (e.tag == W + "br" and e.get(W + "type") == "page"):
        return "\f"
    s = "".join(map(text, e))
    if e.tag == W + "tc":
        s = s.strip().replace("\n", " ")
    return s + ENDS.get(e.tag, "")


def add(d, pid, file):
    pages = d / "pages"
    pages.mkdir(exist_ok=True)
    with zipfile.ZipFile(file) as z:
        s = text(ElementTree.fromstring(z.read("word/document.xml")))
        s = re.sub(r"\f(\s*\f)+", "\f", s)  # a page break and Word's own mark after it are one page
        pictures = [n for n in z.namelist() if n.startswith("word/media/")]
        for n in pictures:
            (pages / f"{pid}-{Path(n).name}").write_bytes(z.read(n))
    (d / f"{pid}.txt").write_text(s, encoding="utf-8")
    print(f"{pid}: {len(s)} characters, {len(pictures)} pictures -> {d}")
