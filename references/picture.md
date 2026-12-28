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

## 3D and physics

The default is a flat drawing. Use the other two only where they explain more than a flat drawing would:

| Use | For | Not for |
|---|---|---|
| SVG kit | numbers, curves, steps, one plane of a thing | |
| three.js | shape and depth: crystal structures, plates, instruments, a surface of results | text, plain bars |
| MuJoCo | motion that must obey physics: falling, bouncing, pouring, collisions, moving arms | anything you could draw as a simple path; chemistry, diffusion, heat |

A 3D picture lies over the SVG in the box you give it, so put labels outside that box or place them with `w.at()`. Each `view` in a scene is drawn on every frame it is visible: at most two at a time.

```js
S.slab = k => {
  const s = panel();
  const w = view('slab', {x: 130, y: 250, w: 900, h: 600, o: k.p(0), fov: 14},
    w => { const c = layered('P2', 5, 2, 3); balls(w, c.Na.map(p => ({p, r: .27, c: C.sodium}))); },  // once
    w => w.look(15 * Math.sin(T / 4), 8, 30, [0, 0, 1.5]));                                          // every frame
  const [x, y] = w.at([2, 0, 1]);
  return s + tx(x + 20, y, L('鈉', 'Sodium'), 40);
};
```

- **`view(id, {x, y, w, h, o, fov}, build, step)`**. `id` is unique in the video. z is up. `w.look(turn, tilt, distance, target)` sets the camera in degrees; `w.at([x, y, z])` tells where a point is on the canvas, after `look`.
- **Shapes** (`engine/space.js`): `box3 rod3 put3` (any three.js geometry), `balls` (hundreds of balls, move one with `.set(i, p, size, colour)`), `hull` (solid around points, for polyhedra), `layered` (P2 and O3 oxides). `THREE` itself is there too.
- Everything in `step` depends on `T` and `k` only, never on the frame before. Use a fixed formula instead of `Math.random()`.
- Turn slowly and swing back and forth, no more than about 15 degrees either way. A layered structure seen edge-on stays readable.
- Long lens: `fov` 8 to 18 and a larger distance. Atoms then keep one size.

**A simulation** is `sim/<name>.py` in the job. It runs by itself before the next `check`, `stills` or `render`, and again when the file changes:

```python
SECONDS = 6
def xml(): return "<mujoco><worldbody> ... </worldbody></mujoco>"
def control(model, data, t): ...   # optional, before every step
```

In the scene, `w.sim = replay(w, '<name>')` goes in `build` and `w.sim(T - byScene.<id>.lines[0].start)` in `step`. three.js draws it. Geoms with alpha 0 are not drawn: use them as unseen walls that keep things in the picture. A list of geom names and colours can be the third argument of `replay`.

- Fix the random seed. A few hundred bodies is plenty.
- Compare fairly: give both sides the same throws, and change only the thing you explain.
- Say on screen that it is a schematic or a simulation. Its sizes, speeds and counts are yours, not the paper's; never read a result off it.

`example/scenes.js` uses both.

## Cropping a figure

Crop from `paper/pages/` into `img/` and place it with `img()`.

- Find the white gap between panels in the image; do not guess a fraction. Tick labels of the row above often sit lower than they look.
- Keep axis labels, tick labels and panel letters whole, and white out leftovers of a neighbouring panel.
- Check the licence before the video leaves your own use. CC BY needs the credit on screen; otherwise redraw from the data.

## Looking at the sheets

Open every sheet, both languages. Look for: a scene that is empty for its first line, a label that covers a curve, a drawing whose meaning needs the caption, an object that changes colour, a picture that runs ahead of the words, a 3D object cut off by its box or too small in it.
