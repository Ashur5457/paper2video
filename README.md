# paper2video

An Agent Skill that turns a paper into a short narrated explainer video in Traditional Chinese or English. Pictures are drawn in code, flat or in 3D, the voice is made on your own machine, and every number is checked against the paper before the video is rendered.

把論文做成短的解說影片的 Agent Skill，支援繁體中文和英文。畫面用程式畫，平面和 3D 都可以，配音在自己的機器上產生，影片輸出前會把每個數字跟論文原文核對。

![Example: the same four scenes in Chinese and English](assets/preview.jpg)

## Install / 安裝

Python 3.10 or newer. 需要 Python 3.10 以上。

```bash
git clone https://github.com/Ashur5457/paper2video.git ~/.claude/skills/paper2video    # Claude Code
git clone https://github.com/Ashur5457/paper2video.git ~/.agents/skills/paper2video    # Codex
pip install -r ~/.claude/skills/paper2video/requirements.txt
playwright install chromium
```

The first video also downloads the voice model (about 4.3 GB), a speech recogniser and a font. A GPU is optional: on 4 CPU cores one minute of narration takes about 4 to 6 minutes. Tested on Linux; Windows and macOS are not tested yet.

第一次製作時還會下載語音模型（約 4.3 GB）、語音辨識模型和字型。沒有顯示卡也能跑：4 核心 CPU 錄 1 分鐘旁白約需 4 到 6 分鐘。目前只在 Linux 測過，Windows 和 macOS 還沒測。

## Use / 使用

Ask for it in words, or call `/paper2video`. 直接說需求，或用 `/paper2video` 呼叫：

> 把這篇論文跟合成有關的部分做成 3 分鐘的中文解說影片，我自己學習用。
>
> Make an English version of that video for my supervisor.

Commands the skill uses / 它使用的指令：

```bash
python scripts/p2v.py new    my-video                 # start from the example
python scripts/p2v.py paper  my-video P1 paper.pdf    # text and page images, also from .docx
python scripts/p2v.py check  my-video                 # sources, numbers, layout
python scripts/p2v.py stills my-video                 # contact sheets
python scripts/p2v.py voice  my-video                 # narration and timing
python scripts/p2v.py render my-video                 # out/*.mp4 and *.srt
python scripts/p2v.py verify my-video                 # flashes, pauses, loudness; render runs it too
```

## How it fits together / 架構

| File | Role |
|---|---|
| `video.json` | words, sources, colours. The only place to edit text. 文字、出處、配色，改稿只改這裡 |
| `scenes.js` | one drawing function per scene, shared by both languages. 每段一個畫圖函式，中英文共用 |
| `sim/*.py` | optional MuJoCo simulations, played back in 3D by three.js. 選用：MuJoCo 物理模擬，由 three.js 畫出來 |
| `build/`, `out/` | generated. 自動產生 |

For slide decks see [academic-slide-style](https://github.com/Ashur5457/academic-slide-style); its `video()` helper can place the finished mp4 on a slide. 簡報請用 academic-slide-style，做好的影片可以直接放進投影片。

## Credits / 來源

Ideas, no code, from: [SunandBean/paper2video](https://github.com/SunandBean/paper2video) (claims tied to quotes and checked by script) and [Lunamos/paper2video](https://github.com/Lunamos/paper2video) (words first, voice next, picture timed to the voice). Audience checks and figure-cropping rules come from [academic-slide-style](https://github.com/Ashur5457/academic-slide-style).

The example uses the text of Abdolhosseini et al., *Chem. Eng. J.* 526 (2025) 171287, [doi:10.1016/j.cej.2025.171287](https://doi.org/10.1016/j.cej.2025.171287), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Downloaded at run time, under their own licences: [three.js](https://github.com/mrdoob/three.js) (MIT, only for videos with 3D), [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS), [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) with SenseVoice, [MuJoCo](https://github.com/google-deepmind/mujoco) (Apache 2.0, from `requirements.txt`), [Noto Sans TC](https://fonts.google.com/noto/specimen/Noto+Sans+TC).

MIT, see [LICENSE](LICENSE).
