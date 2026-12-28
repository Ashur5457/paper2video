---
name: paper2video
description: Turn a paper, or part of one, into a short narrated explainer video in Traditional Chinese or English, with drawn, 3D (three.js) and physics (MuJoCo) animations, burned-in captions, and every number checked against the paper. Use for paper to video, explainer video of a paper or experiment, 論文解說影片, 把論文做成影片, 實驗步驟影片, or to redo the narration, captions or language of such a video. Not for slide decks (use academic-slide-style).
---

# paper2video

論文變成有旁白、字幕和動畫的解說影片。一支影片是一個資料夾：文字、出處、配色都在 `video.json`，畫面在 `scenes.js`，物理模擬在 `sim/`，其餘自動產生。

`P2V` below means `python <this skill>/scripts/p2v.py`. Install once: `pip install -r requirements.txt`, then `playwright install chromium` unless a Chromium is already there. The voice model (about 4.3 GB), the speech recogniser (about 1 GB unpacked) and the font download on first use.

## Settle first

State these in one line each and go on with sensible defaults; ask only if a wrong guess would waste the whole video:

- **Viewer and use.** Who watches, and what must they be able to do or say afterwards? This decides what is left out.
- **Scope.** The whole paper, or only the part that concerns the viewer. Default: that part.
- **Language.** `zh`, `en` or both. Pictures are shared, so a second language only adds words and one more recording.
- **Length.** 3 to 5 minutes, about 5 at the most. Spend extra time on what the viewer would otherwise miss: how it works, what it was compared with, where it fails. Longer material becomes a second video.

## Work order

Each step uses the result of the one before. Do not record before the words are final, and do not draw in detail before the check passes.

1. **Read.** `P2V new <job>`, then `P2V paper <job> P1 <file>` for every paper and its supporting information (`.pdf` or `.docx`). Read the text in full. Look at the page images for figures and tables; text extraction loses them.
2. **Write.** Fill `video.json`: scenes, lines, claims. Follow "Writing" below and `references/rigor.md`.
3. **Draw.** Write one function per scene in `scenes.js`. Follow `references/picture.md`. Choose a palette that suits the subject. Where depth or real motion explains more than a flat drawing, use three.js or a MuJoCo simulation (see "3D and physics" there).
4. **Check.** `P2V check <job>`. Fix every FAIL. Judge every REVIEW line yourself against the paper.
5. **Look.** `P2V stills <job>`, then open every contact sheet. The check finds collisions and missing sources, not a confusing drawing. Then show the sheets to a fresh viewer (see "A viewer who has not read the paper").
6. **Record.** `P2V voice <job>`. It takes 4 to 6 times the length of the audio on a CPU, more when a scene has to be read again. It tries up to three readings of a scene with misheard words and keeps the best. Fix every CHECK line and judge every LISTEN line as `references/voice.md` says.
7. **Render.** `P2V stills` again, because the timings are now real, then `P2V render <job>`. Output: `out/<name>.<lang>.mp4` and `.srt`. It ends with `P2V verify`, which looks for flashes, frozen pictures, long pauses and wrong loudness in the finished file. Fix every FAIL; look at every REVIEW time yourself.
8. **Hand over.** Say what was left out of the video that the viewer should still know, which numbers are derived, and that you cannot hear the voice yourself. Give the times of the LISTEN lines you left in.

A change of words means steps 2, 4, 6, 7. Only scenes whose words changed are recorded again.

## video.json

```json
{
  "name": "file-name", "langs": ["zh", "en"],
  "palette": {"bg": "#dfe6ea", "accent": "#1b6b7a", "sampleA": "#e9a22d"},
  "voice": {"en": "Ryan"},
  "claims": {
    "gel":  {"src": "P1", "quote": "heated at 65 ◦C for 2 days"},
    "time": {"derived": "(400 - 25) / 2 = 187.5 min, about 3 h", "values": ["3"]},
    "al":   {"note": "general knowledge: aluminium melts at 660 °C", "values": ["660"]}
  },
  "scenes": [{
    "id": "gel", "step": true,
    "title": {"zh": "先讓溶液變成凝膠", "en": "First, turn the solution into a gel"},
    "allow": {"3": "why this number needs no source"},
    "take": {"zh": 11}, "think": 4,
    "lines": [{"claims": ["gel"],
      "zh": {"cap": "在 65 °C 放 2 天，就變成凝膠。", "say": "在六十五度放两天，就变成凝胶。"},
      "en": {"cap": "After 2 days at 65 °C it is a gel.", "say": "After two days at sixty-five degrees it is a gel."}}]
  }]
}
```

`palette`, `voice`, `step` (numbers the scene), `allow`, `take` (one fixed reading instead of the best of three) and `think` (quiet seconds after the scene's last line, for a question) are optional. `example/` is a complete small job.

## Writing

- **One line, one idea, one number to remember.** A line is one spoken sentence or two short ones, at most 45 Chinese characters or 25 words.
- **Titles state the conclusion**, not the topic: "O3 needs oxygen", not "Sintering".
- **Plain words.** On first use give the term and what it is: "煙囪，一塊有 64 個直洞的罩子". Cut what the viewer does not need.
- **Spoken, not read.** Say it the way you would tell a colleague at the bench. No lists of more than three items in the narration; put them on screen.
- **Order.** What is this about and why should I care, then the steps or the evidence, then what to do or remember.
- **Ask, then answer.** Open with one question the viewer can guess at, put it on screen and give 3 to 4 seconds of `think`. Answer it in the middle or near the end and say that this is the answer. The question must have an answer in the paper and must not need knowledge the viewer lacks.
- **Ending.** Up to three points worth learning, one line each. A point is something this viewer can use in other work, and rests on a scene they have just watched. Two strong ones beat three. If the paper does not draw the lesson itself, say on screen that it is the maker's view.

Ask of every scene, while writing and again before recording:

1. **Will this viewer follow it?**
2. **How does it connect to the scene before?** If one sentence cannot say so, move it, rewrite it or drop it.

## A viewer who has not read the paper

If you can start a second agent and the user allows it, give it only the contact sheets: not the paper, not `video.json`, not your intentions. Ask it to:

1. say in three sentences what the video is about, what was done and what came out;
2. answer three or four questions you wrote beforehand, each on something the viewer must take away;
3. name every word, picture or jump it could not follow.

A wrong or empty answer is a fault of the video, not of the viewer. Fix the words or the drawing before recording. Without a second agent, say at hand-over that nobody else has watched it.

## Rules that do not bend

- Every number a viewer hears or sees traces to a quote, a shown calculation, or an honest note that it is not from the paper. `allow` is for things like dates and list positions, never for a result.
- A schematic says it is one, and so does a simulation. A value read off a plot is marked as approximate.
- Say "the paper did not say" when it did not. Advice that is yours is labelled as a suggestion.
- Unpublished data and other people's names stay out of any job that will be shared. The narration is made on the machine that runs the skill; no speech service receives the text.
