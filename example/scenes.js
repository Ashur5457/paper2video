const src = () => tx(110, 922, 'Abdolhosseini et al., Chem. Eng. J. 526, 171287 (CC BY 4.0)', 26, {c: C.muted, free: 1});

S.gel = k => {
  const q = k.lin(0, 5, .8), h = 330 * (1 - .72 * q);
  let s = panel() + rc(335, 755 - h, 460, h, mix('#86b6d9', C.gel, q), {r: q * 30}) + path('M330 340V760H800V340', {s: C.ink, sw: 7});
  for (let i = 0; i < 6; i++) { const u = (T * .45 + i / 6) % 1; s += g((1 - u) * (1 - q * .6), drop(390 + i * 70, 720 - h - u * 180, .8, '#6fa8d6')); }
  return s + tx(1000, 440, '65 °C', 110, {w: 800}) + tx(1000, 550, L('2 天', '2 days'), 64, {w: 700, c: C.muted})
    + tx(1000, 670, q < .6 ? L('溶液', 'Solution') : L('凝膠', 'Gel'), 60, {w: 800, c: q < .6 ? '#2f6ea8' : C.gel}) + src();
};

S.burn = k => {
  const down = k.p(1, 1, .3), X = i => 330 + i * 170;
  let s = panel() + rc(230, 740, 880, 30, C.bg, {s: C.ink, sw: 5});
  for (let i = 0; i < 5; i++) {
    s += powder(X(i), 740, 3, C.gel);
    for (let n = 0; n < 5; n++) { const u = (T * .55 + n / 5 + i * .13) % 1, d = (n % 2 ? 1 : -1) * (30 + n * 14) * (1 - down * .8); s += g(1 - u * .5, ci(X(i) + d * u, 690 - 380 * u * (1 - u), 7, C.gel)) + g((1 - u) * .5, ci(X(i) + Math.sin(u * 6 + n) * 12, 680 - 330 * u, 14 + 18 * u, C.line)); }
  }
  let wall = ''; for (let i = 0; i < 6; i++) wall += rc(X(i) - 85 - 11, 420, 22, 316, C.muted);
  s += g(down, wall, `translate(0 ${-(1 - down) * 180})`) + mid(670, 840, down < .5 ? L('粉末會跳到隔壁', 'Powder jumps to the next sample') : L('側面示意圖：一個樣品一格', 'Side view: one cell per sample'), 38, {w: 700, c: down < .5 ? C.warn : C.ink});
  s += tx(1230, 400, '400 °C', 96, {w: 800, o: k.p(0)}) + tx(1230, 490, L('2 小時', '2 hours'), 54, {w: 700, c: C.muted, o: k.p(0, .5, .6)});
  return s + tx(1230, 640, L('煙囪（smokestack）', 'Smokestack'), 50, {w: 800, o: k.p(1), fit: 540}) + tx(1230, 710, L('8×8 格，鋁製', '8 × 8 cells, aluminium'), 42, {c: C.muted, o: k.p(1, .5, .6)}) + src();
};

S.sinter = k => {
  const ax = axes({x: 270, y: 290, w: 1460, h: 520}, [0, 18], [0, 900], [0, 6, 12, 18], [0, 300, 600, 900], {xu: ' h', yu: ' °C'});
  return panel() + ax.frame + curve(ax, [[0, 25], [2.75, 850], [14.75, 850], [17.5, 25]], k.lin(0, 3), C.P2) + curve(ax, [[0, 25], [2.58, 800], [5.58, 800], [8.17, 25]], k.lin(1, 3), C.O3)
    + tx(ax.X(14.6), ax.Y(850) - 24, L('P2：空氣，850 °C，12 小時', 'P2: air, 850 °C, 12 h'), 44, {a: 'end', w: 800, c: C.P2text, o: k.p(0, .5, .8)})
    + tx(ax.X(7.6), ax.Y(420), L('O3：氧氣，800 °C，3 小時', 'O3: oxygen, 800 °C, 3 h'), 44, {w: 800, c: C.O3text, o: k.p(1, .5, .8)}) + src();
};

S.air = k => panel() + tx(200, 310, L('10 天後還是 P2 的比例', 'P2 phase left after 10 days'), 46, {w: 700})
  + bars(420, 390, 1120, [['Li', 100, C.P2, '100%'], ['Ca', 100, C.P2, '100%'], ['Cu', 100, C.P2, '100%'], ['Al', 50.3, C.warn, '50.3%']], 100, k.lin(0, 3, .5), 70, 40) + src();
