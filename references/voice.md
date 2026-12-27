# Narration / 旁白

Voices: `zh` Serena, `en` Aiden (Qwen3-TTS, Apache 2.0). Change one with `"voice": {"en": "Ryan"}`. Each scene is one take, so sentences flow into each other. Mixing speakers inside one video is not supported on purpose.

## Writing `say`

- **zh:** Simplified characters, numbers as words (六十五度, 零点三), units as spoken (微升). `cap` stays Traditional with digits. The check compares the two.
- **en:** numbers as words when the reading is not obvious: "P two", "sixty-five degrees". Without `say` the caption is read as written.
- A comma is a breath. If a reading runs words together, add one before the part that matters.
- Near-homophones get lost in speech: 鋰 and 鋁 sound almost the same. Put the symbol on screen, or say 鋰電池的鋰.
- Foreign names: write how they sound in the narration language (麦吉尔).

## Reading the result

`voice` prints one row per scene with `diff`, the share of the script the recogniser did not hear. `CHECK` means more than 12%, or a line whose timing could not be found.

1. Read what was heard. Homophones (分注 as 分住) are the recogniser's problem; leave them.
2. A number, a negation or a term that is really wrong or slurred: set `"take": {"zh": 11}` and record again. Try two or three takes.
3. Still wrong: change the wording. The voice stumbles over the same phrase each time.

You cannot hear the result. Say so when handing over, and ask for the second at which something sounds off.

## Practical

- Set `P2V_TTS` to a local model folder to skip the download, `P2V_CACHE` to move the cache.
- One process needs about 6 GB of memory. Do not start several `voice` runs at once on a small machine.
- Finished scenes are kept in `build/voice/`, named after their words, so an interrupted run continues.
