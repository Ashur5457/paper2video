"""paper2video: paper -> narrated explainer video.

  p2v.py new    <job>                 empty job folder
  p2v.py paper  <job> <id> <file>     text + page images of a .pdf or .docx, for quotes and figures
  p2v.py check  <job> [lang ...]      claims, numbers, colours, text layout
  p2v.py voice  <job> [lang ...]      narration, checked by speech recognition, and line timings
  p2v.py stills <job> [lang ...]      contact sheets to look at
  p2v.py render <job> [lang ...]      out/<name>.<lang>.mp4 and .srt, then verify
  p2v.py verify <job> [lang ...]      flashes, frozen pictures, pauses and loudness of the finished mp4

A job is video.json (words, sources, colours) + scenes.js (drawings). build/ is generated.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import checks, picture, speech, verify
from job import Job, new_job, add_paper


def main(argv):
    if len(argv) < 2 or argv[0] not in ("new", "paper", "check", "voice", "stills", "render", "verify"):
        sys.exit(__doc__)
    cmd, folder, *rest = argv
    if cmd == "new":
        return new_job(folder)
    if cmd == "paper":
        return add_paper(folder, *rest)
    job = Job(folder)
    ok = True
    for lang in rest or job.langs:
        if cmd == "voice":
            ok &= speech.make(job, lang)
        elif cmd == "stills":
            picture.stills(job, lang)
        elif cmd == "check":
            ok &= checks.run(job, lang)
        elif cmd == "verify":
            ok &= verify.run(job, lang)
        else:
            if not checks.run(job, lang):
                sys.exit("render stopped: fix the FAIL lines above")
            picture.render(job, lang)
            ok &= verify.run(job, lang)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
