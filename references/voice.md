# Narration / 旁白

Voices: `zh` Serena, `en` Aiden (Qwen3-TTS, Apache 2.0). Change one with `"voice": {"en": "Ryan"}`. Each scene is one take, so sentences flow into each other. Mixing speakers inside one video is not supported on purpose.

## Writing `say`

- **zh:** Simplified characters, numbers as words (六十五度, 零点三), units as spoken (微升). `cap` stays Traditional with digits. The check compares the two.
- **en:** numbers as words when the reading is not obvious: "P two", "sixty-five degrees". Without `say` the caption is read as written.
- A comma is a breath. If a reading runs words together, add one before the part that matters.
- Near-homophones get lost in speech: 鋰 and 鋁 sound almost the same. Put the symbol on screen, or say 鋰電池的鋰.
- Foreign names: write how they sound in the narration language (麦吉尔).

## Reading the result

`voice` prints one row per scene with `diff`, the share of the script the recogniser did not hear. `CHECK` means more than 12%, or a line whose timing could not be found. A scene can be `ok` and still have one wrong word, so read the rows after it:

```
LISTEN 0:07 hook: script 剂离心 | heard 剂比芯
```

That is the time in the video, the script and what was heard, each with one neighbour. Characters that sound the same (分注 as 分住) are already left out.

A reading slower than 0.4 seconds a letter (0.12 in English) also counts as bad: the voice now and then drags a whole scene, with every word right, and the scene comes out twice as long.

The tool has already tried other readings (takes 7, 11, 23) and kept the one with the fewest doubts. It stops early when two readings go wrong at the same words.

1. A number, a negation, a term, or a word too many: change the wording. The voice stumbles over the same phrase each time.
2. A rare name the recogniser may simply not know (铱钌 as 衣鸟): put the name on screen, leave it, and give its time when handing over.

You cannot hear the result. Say so when handing over, and ask for the second at which something sounds off.

## Practical

- Set `P2V_TTS` to a local model folder to skip the download, `P2V_CACHE` to move the cache. If the model download breaks off, run it again; it continues. `HF_HUB_OFFLINE=1` makes the voice fail to load: use `P2V_TTS` instead.
- One process needs about 6 GB of memory. Do not start several `voice` runs at once on a small machine.
- Finished scenes are kept in `build/voice/`, named after their words, so an interrupted run continues.
