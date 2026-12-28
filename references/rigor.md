# Claims and checking / 出處與查核

## Three kinds of claim

| Kind | Write | The tool does |
|---|---|---|
| From a paper | `src` + `quote`, copied word for word from `paper/<src>.txt` | Finds the quote and its page. Numbers inside it count as sourced. |
| Worked out | `derived` with the arithmetic + `values` | Lists it as REVIEW. Redo the sum. |
| Not from the paper | `note` with the reason + `values` | Lists it as REVIEW. Say so on screen or in the narration. |

`values` on a quote adds a number the quote does not print, such as 64 for "8 × 8" or 50 for 50.3. It is also listed as REVIEW.

Quote only as much as proves the point, and copy it from the text file, not from memory. Line breaks, hyphenation and spaces do not matter. A `.docx` has no fixed pages, so its page numbers are approximate; its pictures are in `paper/pages/` (`.emf` ones need converting before you can open them). If a value only exists in a figure, use `note`: "read from Fig. 2c, about 75%", and write 約 or "about" in the caption.

## What the check looks at

- Numbers in digits in captions, line by line, against that line's claims.
- Numbers in every string drawn in a scene, against all claims of the scene. Axis ticks (`free: 1`) are exempt, so check those yourself. Do not draw invented readings, such as a weight on a balance display; the check will stop them.
- Digits stuck to letters are names, not numbers: P2, O3, H2O. Figure and table numbers and leading list numbers ("Fig. 2c", "圖 3", "1. ") are skipped too.
- Lines without any claim are listed in one REVIEW line. That is fine for an introduction or your own advice; a line that states a fact needs a quote, also when it has no number.
- In Chinese, whether the narration says the numbers the caption shows.
- Text that collides, leaves the frame, runs past the card it stands on or is too small, and palette contrast.
- The length: more than about 5 minutes is a REVIEW line.

It cannot see a wrong claim made without a number, or a true number attached to the wrong thing. So read each caption next to its quote and ask:

- Is the verb as strong as in the paper, and no stronger? ("reduces" is not "prevents")
- Are the conditions there: which sample, how long, at what humidity, half cell or full cell?
- Is one best result shown as if it were typical?
- Do two numbers in one sentence come from the same experiment?
- If two papers disagree, does the video say which one it follows?

For a video that goes to other people, have a second agent, which did not write it, do this reading with only the paper, `video.json` and the contact sheets.
