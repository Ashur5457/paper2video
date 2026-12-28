const src = () => tx(110, 922, 'Abdolhosseini et al., Chem. Eng. J. 526, 171287 (CC BY 4.0)', 26, {c: C.muted, free: 1});

S.gel = k => {
  const q = k.lin(0, 5, .8), h = 330 * (1 - .72 * q);
  let s = panel() + rc(335, 755 - h, 460, h, mix('#86b6d9', C.gel, q), {r: q * 30}) + path('M330 340V760H800V340', {s: C.ink, sw: 7});
  for (let i = 0; i < 6; i++) { const u = (T * .45 + i / 6) % 1; s += g((1 - u) * (1 - q * .6), drop(390 + i * 70, 720 - h - u * 180, .8, '#6fa8d6')); }
  return s + tx(1000, 440, '65 °C', 110, {w: 800}) + tx(1000, 550, L('2 天', '2 days'), 64, {w: 700, c: C.muted})
    + tx(1000, 670, q < .6 ? L('溶液', 'Solution') : L('凝膠', 'Gel'), 60, {w: 800, c: q < .6 ? '#2f6ea8' : C.gel}) + src();
};

// MuJoCo throws the powder (sim/pop.py): the same throws on an open plate and inside a walled cover
S.burn = k => {
  const s = panel(); view('pop', {x: 130, y: 380, w: 1660, h: 420, fov: 7}, w => { w.sim = replay(w, 'pop'); }, w => { w.look(0, 12, 27, [0, 0, .75]); w.sim(T - byScene.burn.lines[0].start - 1); });
  return s + tx(180, 330, '400 °C', 84, {w: 800, o: k.p(0)}) + tx(500, 330, L('2 小時', '2 hours'), 54, {w: 700, c: C.muted, o: k.p(0, .5, .6)})
    + tx(960, 300, L('煙囪（smokestack）', 'Smokestack'), 50, {w: 800, o: k.p(1), fit: 600}) + tx(960, 360, L('8×8 格，鋁製', '8 × 8 cells, aluminium'), 38, {c: C.muted, o: k.p(1, .5, .6)})
    + mid(560, 850, L('粉末會跳到隔壁', 'Powder jumps to the next sample'), 44, {w: 700, c: C.warn, o: k.p(0, .5, 1.5)}) + mid(1360, 850, L('一個樣品一格', 'One cell per sample'), 44, {w: 700, o: k.p(1)})
    + tx(1790, 250, L('物理模擬的示意', 'Simulated, for illustration'), 28, {a: 'end', c: C.muted}) + src();
};

S.sinter = k => {
  const ax = axes({x: 270, y: 290, w: 1460, h: 520}, [0, 18], [0, 900], [0, 6, 12, 18], [0, 300, 600, 900], {xu: ' h', yu: ' °C'});
  return panel() + ax.frame + curve(ax, [[0, 25], [2.75, 850], [14.75, 850], [17.5, 25]], k.lin(0, 3), C.P2) + curve(ax, [[0, 25], [2.58, 800], [5.58, 800], [8.17, 25]], k.lin(1, 3), C.O3)
    + tx(ax.X(14.6), ax.Y(850) + 62, L('P2：空氣，850 °C，12 小時', 'P2: air, 850 °C, 12 h'), 44, {a: 'end', w: 800, c: C.P2text, o: k.p(0, .5, .8)})
    + tx(ax.X(7.6), ax.Y(420), L('O3：氧氣，800 °C，3 小時', 'O3: oxygen, 800 °C, 3 h'), 44, {w: 800, c: C.O3text, o: k.p(1, .5, .8)}) + src();
};

// three.js: the P2 structure, turning slowly beside the bars
S.air = k => {
  const s = panel(); view('p2', {x: 1290, y: 260, w: 500, h: 540, fov: 14}, w => { const c = w.c = layered('P2', 3, 2, 3); balls(w, [...c.O.map(p => ({p, r: .14, c: C.oxygen})), ...c.M.map(p => ({p, r: .22, c: C.P2})), ...c.Na.map(p => ({p, r: .27, c: C.sodium}))]); }, w => w.look(15 * Math.sin(T / 3), 8, 28, [0, 0, w.c.height / 2]));
  return s + tx(200, 310, L('10 天後還是 P2 的比例', 'P2 phase left after 10 days'), 46, {w: 700})
    + bars(320, 390, 780, [['Li', 100, C.P2, '100%'], ['Ca', 100, C.P2, '100%'], ['Cu', 100, C.P2, '100%'], ['Al', 50.3, C.warn, '50.3%']], 100, k.lin(0, 3, .5), 70, 40)
    + mid(1540, 850, L('P2 結構示意：鈉夾在層間', 'P2: sodium between the layers'), 34, {c: C.muted, fit: 480}) + src();
};
