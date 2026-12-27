# Pictures / 畫面

`scenes.js` holds one function per scene id. It returns SVG for the current moment and never keeps state, so any frame can be drawn on its own.

```js
S.gel = k => panel()
  + tx(1000, 440, '65 °C', 110, {w: 800, o: k.p(0)})
  + tx(1000, 550, L('2 天', '2 days'), 64, {o: k.p(0, .5, 1.2)});
```

- **Canvas** 1920 × 1080. Draw inside x 110–1810, y 200–900. Title and captions are added for you.
- **Time.** `k.p(i, dur, delay)` goes 0 to 1 after line `i` starts; `k.lin` the same at constant speed; `k.part(i, .5)` starts halfway through line `i`; `k.during(i)` is 1 only while line `i` is spoken. Tie every change to a line, never to seconds, so both languages and new takes stay in step.
- **Two languages.** `L(zh, en)` for words. English is longer: give tight places `fit: <max width>`.
- **Kit** (`engine/kit.js`): `tx mid rc ci path g panel img arrow`, `vial beaker plate powder drop flame`, `axes curve bars steps`. Add a job's own shapes in its `scenes.js`; move one into the kit when a second video needs it.

## Colours

Pick a palette for each video from its subject and mood: the colour of the material, the instrument, the field. Nothing is fixed, but:

- `bg panel ink muted line accent warn` have defaults; override any. Add names for the things in the story, such as `P2` and `O3`.
- One thing keeps one colour through the whole video. `warn` is only for what goes wrong.
- Colour never carries the meaning alone; label it.
- Text needs contrast 4.5 on what it stands on. The check tests the named text colours; for others make a darker twin, such as `P2text`.

## What to draw

- Show the mechanism, not a symbol for it: powder jumping between samples, then walls coming down between them.
- **Prefer the paper's own data.** Redraw a curve or bars from printed values with `axes`, `curve`, `bars`. Use a crop of the figure when its shape is the point.
- One focus at a time. New things appear when they are spoken about, and what is no longer needed fades.
- Something should change on screen at least every 8 seconds.
- Put the source under the picture it belongs to, with `free: 1`.

## Cropping a figure

Crop from `paper/pages/` into `img/` and place it with `img()`.

- Find the white gap between panels in the image; do not guess a fraction. Tick labels of the row above often sit lower than they look.
- Keep axis labels, tick labels and panel letters whole, and white out leftovers of a neighbouring panel.
- Check the licence before the video leaves your own use. CC BY needs the credit on screen; otherwise redraw from the data.

## Looking at the sheets

Open every sheet, both languages. Look for: a scene that is empty for its first line, a label that covers a curve, a drawing whose meaning needs the caption, an object that changes colour, a picture that runs ahead of the words.
