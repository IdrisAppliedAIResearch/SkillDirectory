# Scene patterns

Code for the rest of the deck vocabulary, kept general. Everything here plugs into `assets/template.html` and uses its helpers (`txt`, `numRow`, `line`, `rect`, `svgEl`, `counter`, `fade`, `hideAll`, `home`, `makeParticles`, `landing`, `numeralZone`, `showRow`, `strip`, `CAT`).

1. Extra helpers
2. Sorting machine (hopper, gates, bins, miss tray)
3. Gates and the collapse to one pass
4. Racing lanes with honest clocks
5. Large fields (1,000+ dots)
6. Word chips and attention arcs
7. Stream vs one look
8. Wall of text into a record
9. Learning curve
10. Systems × items matrix
11. Build, cross out, become something else
12. Hollow vs solid numerals
13. Title backgrounds
14. One picture across slides
15. Builds: the presenter's click plays the next beat
16. A recorded call with live captions
17. Reset and layout gotchas

## 1. Extra helpers

```js
// second actors come from the template's palette: PEOPLE (green) for people and staff, STOP (red) once, for a stop
const clamp01 = (v) => Math.max(0, Math.min(1, v));
const mixHex = (a, b, t) => { const c = (h, i) => parseInt(h.slice(1 + 2 * i, 3 + 2 * i), 16); return `rgb(${[0, 1, 2].map((i) => Math.round(c(a, i) + (c(b, i) - c(a, i)) * t)).join(',')})`; };
const EASE = { in1: gsap.parseEase('power1.in'), in2: gsap.parseEase('power2.in'), io2: gsap.parseEase('power2.inOut'), out2: gsap.parseEase('power2.out') };
fmt.signed = (v, d = 2) => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(d);
// A label built from colored runs, e.g. a name with its qualifier in another color.
function lblParts(hud, { x, y, size = 18, parts, a = 'l', cls = 'lbl' }) {
  const el = document.createElement('div');
  el.className = `t ${cls}${a === 'c' ? ' c' : a === 'r' ? ' r' : ''}`;
  el.style.cssText = `left:calc(${x} * var(--u));top:calc(${y} * var(--u));font-size:calc(${Math.max(size, 16)} * var(--u));`;
  for (const [text, color] of parts) { const s = document.createElement('span'); s.style.color = color; s.textContent = text; el.appendChild(s); }
  hud.appendChild(el);
  return el;
}
// A monospace line built from colored runs. Indent with NBSP because .t is nowrap.
function codeLine(hud, { x, y, size = 18, parts }) {
  const el = document.createElement('div');
  el.className = 't mono';
  el.style.cssText = `left:calc(${x} * var(--u));top:calc(${y} * var(--u));font-size:calc(${Math.max(size, 16)} * var(--u));`;
  for (const [text, color] of parts) { const s = document.createElement('span'); if (color) s.style.color = color; s.textContent = text; el.appendChild(s); }
  hud.appendChild(el);
  return el;
}
// One progress tween evaluated per frame, for fields too large to tween dot by dot.
function analytic(tl, t, dur, fn) {
  const o = { v: 0 };
  tl.fromTo(o, { v: 0 }, { v: dur, duration: dur, ease: 'none', immediateRender: false, onUpdate: () => fn(o.v) }, t);
}
```

## 2. Sorting machine

The signature mechanism: items sit in a hopper, fall (or walk down gates) into bins on a floor, and a wrong call lands hollow on a miss tray under the floor. Dashed ghost outlines show where each stack would end if every call were right, so the gap reads at a glance. Bin counts read `right/total` and step as each item lands.

```js
// zone {x, w}; size 'A' fills the left zone (x 80, w 920), 'B' fits a lane (w 440-560).
// opt: { size, tray, labels = ['LOW','MID','HIGH'], truth: per-bin totals for the ghosts, dy, and any geometry key to override }
function machine(stage, zone, opt) {
  const B = opt.size === 'B';
  const g = B
    ? { hopTop: 200, hopCols: 15, hopPitch: 20, r: 6, wallTop: 410, floor: 540, binW: 120, binGap: 40, stackPitch: 15, stackCols: 7, trayLine: 566, trayPitch: 11, trayR: 4.2, labelY: 580, labelSize: 16, countY: 602, countSize: 30, inset: 0 }
    : { hopTop: 170, hopCols: 27, hopPitch: 22, r: 6.5, wallTop: 545, floor: 690, binW: 240, binGap: 60, stackPitch: 18, stackCols: 12, trayLine: 728, trayPitch: 16, trayR: 5.2, labelY: 744, labelSize: 18, countY: 768, countSize: 34, inset: 40 };
  const dy = opt.dy || 0;
  for (const k of ['hopTop', 'wallTop', 'floor', 'trayLine', 'labelY', 'countY']) g[k] += dy;
  for (const k of ['r', 'binW', 'binGap', 'stackCols', 'stackPitch', 'hopCols', 'hopPitch', 'trayPitch', 'trayR']) if (opt[k] !== undefined) g[k] = opt[k];
  g.trayY = g.trayLine - g.trayR - 1.5;
  const trayReserve = B ? 0 : 96;
  const names = opt.labels || ['LOW', 'MID', 'HIGH'];
  const cx = zone.x + zone.w / 2, bx0 = cx - (g.binW * names.length + g.binGap * (names.length - 1)) / 2;
  const bins = names.map((_, i) => { const x = bx0 + i * (g.binW + g.binGap); return { x, cx: x + g.binW / 2 }; });
  const svg = stage.svg, hud = stage.hud;
  for (const b of bins) { line(svg, b.x, g.wallTop, b.x, g.floor, LINE, 1.5); line(svg, b.x + g.binW, g.wallTop, b.x + g.binW, g.floor, LINE, 1.5); line(svg, b.x - 0.75, g.floor, b.x + g.binW + 0.75, g.floor, CHALK, 2); }
  const labels = bins.map((b, i) => txt(hud, { x: b.cx, y: g.labelY, size: g.labelSize, cls: 'lbl fog', text: names[i], a: 'c' }));
  const counts = bins.map((b) => txt(hud, { x: b.cx, y: g.countY, size: g.countSize, cls: 'num', text: '', a: 'c' }));
  if (opt.truth) opt.truth.forEach((n, i) => { const h = Math.ceil(n / g.stackCols) * g.stackPitch + 4, w = (g.stackCols - 1) * g.stackPitch + g.r * 2 + 6; rect(svg, bins[i].cx - w / 2, g.floor - h, w, h, 'none', { stroke: LINE2, 'stroke-width': 1.2, 'stroke-dasharray': '4 4' }); });
  let trayCount = null;
  if (opt.tray) {
    line(svg, zone.x + g.inset, g.trayLine, zone.x + zone.w - g.inset, g.trayLine, LINE2, 1.5);
    trayCount = txt(hud, { x: zone.x + zone.w - g.inset, y: g.trayLine - 19, size: 16, cls: 'mono fog', text: 'MISS', a: 'r' });
  }
  const hopperSlot = (i, n) => { const row = Math.floor(i / g.hopCols), col = i % g.hopCols, inRow = Math.min(g.hopCols, n - row * g.hopCols); return { x: cx - ((inRow - 1) * g.hopPitch) / 2 + col * g.hopPitch, y: g.hopTop + row * g.hopPitch }; };
  const binSlot = (bi, k) => { const col = k % g.stackCols, row = Math.floor(k / g.stackCols); return { x: bins[bi].cx - ((g.stackCols - 1) * g.stackPitch) / 2 + col * g.stackPitch, y: g.floor - g.r - 1.5 - row * g.stackPitch }; };
  const traySlot = (k) => { const perRow = Math.floor((zone.w - 2 * g.inset - 24 - trayReserve) / g.trayPitch), row = Math.floor(k / perRow), col = k % perRow; return { x: zone.x + g.inset + 12 + g.trayR + col * g.trayPitch, y: g.trayY - row * g.trayPitch * 0.95 }; };
  return { g, bins, labels, counts, trayCount, hopperSlot, binSlot, traySlot };
}

// items: [{ p, truth, pred, delay, mode: 'fall' | 'pass' | 'rungs', dur?, ease? }], truth and pred as bin indices.
// A right call lands solid in its truth bin; a wrong one lands hollow on the tray. Counts step on the beat each item lands,
// so a serial field never shows a total that hasn't happened yet.
function sortField(tl, m, items, opt) {
  const { t0 = 0.3, fall = 0.6, rungY = null, rungX = null, step = 0.2, dwell = 0.08, passDur = 0.16, onCounts = null } = opt;
  const nb = m.bins.length, perBin = new Array(nb).fill(0); let miss = 0;
  for (const it of items.slice().sort((a, b) => a.delay - b.delay)) {
    const correct = it.pred === it.truth;
    const target = correct ? m.binSlot(it.truth, perBin[it.truth]++) : m.traySlot(miss++);
    const p = it.p; let t = t0 + it.delay;
    if (it.mode === 'rungs' && rungY) {
      // the walk plus the drop add up to exactly it.dur, so a serial lane keeps its measured rate
      const k = rungY.length, total = it.dur || (k * (step + dwell) + fall * 0.75);
      const drop = total * 0.18, hop = (total - drop) / k, move = hop * 0.72;
      const tx = correct ? target.x : (m.bins[it.pred] || m.bins[0]).cx; let cx = p.x;
      for (let r = 0; r < k; r += 1) {
        cx += (tx - cx) / (k - r + 1);
        const px = rungX ? Math.min(Math.max(cx, rungX[0] + 8), rungX[1] - 8) : cx;
        tl.to(p, { x: px, y: rungY[r] - p.r - 1, duration: move, ease: 'power2.inOut' }, t);
        t += hop;
      }
      tl.to(p, { x: target.x, y: target.y, duration: drop, ease: 'power2.in' }, t); t += drop;
    } else {
      const d = it.dur || (it.mode === 'pass' ? passDur : fall);
      tl.to(p, { x: target.x, y: target.y, duration: d, ease: it.ease || 'power2.in' }, t); t += d;
    }
    tl.call(() => { p.hollow = !correct; if (opt.colorOnLand) p.color = CAT[it.truth]; }, null, t - 0.001);
    tl.add(landing(p), t);
    it.correct = correct; it.landT = t;
  }
  const truth = new Array(nb).fill(0); for (const it of items) truth[it.truth] += 1;
  const run = new Array(nb).fill(0); let rmiss = 0;
  for (const it of items.slice().sort((a, b) => a.landT - b.landT)) {
    if (it.correct) run[it.truth] += 1; else rmiss += 1;
    const snap = run.slice(), sm = rmiss;
    tl.call(() => {
      m.counts.forEach((el, i) => { el.textContent = onCounts ? onCounts(snap[i], truth[i], i) : `${snap[i]}/${truth[i]}`; });
      if (m.trayCount) m.trayCount.textContent = `MISS ${sm}`;
    }, null, it.landT);
  }
  const lands = items.map((it) => it.landT);
  return { tStart: Math.min(...lands), tEnd: Math.max(...lands), miss };
}
```

Usage. To introduce the labeled set, sort with `pred = truth`, `colorOnLand: true` and `onCounts: (c) => String(c)`, and count the numeral-zone rows up over `tEnd - tStart` with ease `none` so they track the landings.

```js
scenes.push((stage) => {
  stage.chrome(`PIPELINE · ${D.items.length} ITEMS · ${STEPS.length} GATES`);
  const m = machine(stage, { x: 80, w: 920 }, { size: 'A', tray: true, truth: [0, 1, 2].map((b) => D.items.filter((it) => it.truth === b).length) });
  const gates = rungs(stage, STEPS, { x0: 284, x1: 900, y0: 330, pitch: 20, labelX: 260 });
  const ps = makeParticles(D.items.length, CHALK, m.g.r, 0.85); stage.fields.push(ps);
  ps.forEach((p, i) => { const s = m.hopperSlot(i, ps.length); p.x = s.x; p.y = s.y; p.color = CAT[D.items[i].truth]; }); home(ps);
  const z = numeralZone(stage, { heroText: '0.0', unit: '%', heroLabel: 'RIGHT' });
  hideAll(z.hero.u, z.heroLabel);
  return () => {
    const tl = gsap.timeline({ paused: true });
    const items = ps.map((p, i) => ({ p, truth: D.items[i].truth, pred: D.items[i].pred, delay: i * 0.02, mode: 'rungs', dur: 0.55 }));
    const r = sortField(tl, m, items, { rungY: gates.map((g) => g.y), rungX: [284, 900] });
    tl.add(counter(z.hero.n, 0, D.pct, fmt.pct1, 1.2), r.tEnd + 0.2); tl.add(fade(z.hero.u), r.tEnd + 1.3); tl.add(fade(z.heroLabel), r.tEnd + 1.4);
    return tl;
  };
});
```

## 3. Gates and the collapse to one pass

```js
// Process steps as horizontal rungs the dots walk down. Model calls get the deck's second accent; fixed rules stay line2.
// steps = [{ name, llm? }]
function rungs(stage, steps, { x0, x1, y0, pitch, labelX = null, accent = SIGNAL }) {
  return steps.map((s, k) => {
    const y = y0 + k * pitch;
    const l = line(stage.svg, x0, y, x1, y, s.llm ? accent : LINE2, s.llm ? 2.5 : 1.5);
    const t = labelX === null ? null : txt(stage.hud, { x: labelX, y: y - 8, size: 16, cls: 'mono', text: s.name, a: 'r', color: s.llm ? accent : FOG });
    return { l, t, y };
  });
}
```

To show the collapse, draw the same rungs in the same place on the next slide so the audience reads the change against what they just saw, then fold them onto the last one, which turns into a single Signal plate:

```js
const LASTY = gates.at(-1).y;
const plate = txt(stage.hud, { x: 260, y: LASTY - 8, size: 16, cls: 'lbl signal', text: '1 PASS', a: 'r' }); plate.style.opacity = 0;
// timeline:
gates.slice(0, -1).forEach((g, k) => { const t = 0.3 + k * 0.05; tl.to(g.l, { attr: { y1: LASTY, y2: LASTY }, opacity: 0, duration: 0.5, ease: 'expo.inOut' }, t); tl.to(g.t, { opacity: 0, duration: 0.3 }, t); });
tl.to(gates.at(-1).l, { attr: { stroke: SIGNAL, 'stroke-width': 4 }, duration: 0.25 }, 0.85);
tl.to(gates.at(-1).t, { opacity: 0, duration: 0.2 }, 0.85); tl.add(fade(plate), 0.95);
// the hero counts down from the old figure to the new one; tween minWidth so the shrinking number doesn't jump left
tl.add(counter(z.hero.n, oldMs, newMs, fmt.int, 1.6), 0.5);
tl.fromTo(z.hero.n, { minWidth: '4.4ch' }, { minWidth: '3ch', duration: 1.6, ease: 'power2.out', immediateRender: false }, 0.5);
```

Send the items through one at a time at the measured rate (`mode: 'pass'`, `dur: ms / 1000`, `ease: 'none'`). Dropping them all at once would claim the whole batch takes one pass, which isn't true.

## 4. Racing lanes with honest clocks

Two lanes (`machine(..., { size: 'B' })` in zones x 180 and x 860, w 560) do the same job one item at a time, each at its measured rate. The slow lane runs in real time for its first few items, then compresses once the fast lane is done, and its rate label says so. The clock always shows true elapsed time. Each lane's result (a strip at y 700 with an 84-unit numeral under it) arrives only when that lane finishes.

PACE slows every timeline. If any slide says REAL TIME, set `PACE = 1`, or "real time" runs at 0.8×.

```js
// A clock that keeps true units through the compressed phase.
function laneClock(tl, el, { t0, tEnd, tSwitch, realSpan, speed, total, f }) {
  const o = { t: t0 };
  tl.fromTo(o, { t: t0 }, { t: tEnd, duration: tEnd - t0, ease: 'none', immediateRender: false, onUpdate: () => {
    const live = o.t <= tSwitch ? o.t - t0 : realSpan + (o.t - tSwitch) * speed;
    el.textContent = f(Math.max(0, Math.min(total, live)));
  } }, t0);
}
// slow lane: REAL items at true speed, the rest SPEED× faster
const DP = slowMs / 1000, REAL = 3, SPEED = 40, T0 = 0.4, TSW = T0 + REAL * DP;
let acc = 0;
const items = ps.map((p, i) => { const real = i < REAL; const it = { p, truth: T[i], pred: P[i], delay: acc, mode: 'rungs', dur: real ? DP : 0.5 }; acc += real ? DP : DP / SPEED; return it; });
const tEnd = sortField(tl, m, items, { t0: T0, rungY, rungX }).tEnd;
tl.to(rate, { opacity: 0, duration: 0.18 }, TSW - 0.2); tl.call(() => { rate.textContent = `× ${SPEED} SPEED`; }, null, TSW); tl.to(rate, { opacity: 1, duration: 0.18 }, TSW);
laneClock(tl, clock.n, { t0: T0, tEnd, tSwitch: TSW, realSpan: REAL * DP, speed: SPEED, total: N * DP, f: (v) => v.toFixed(1) });
// fast lane: tSwitch: Infinity, realSpan: 0, speed: 1
```

## 5. Large fields (1,000+ dots)

Use 2.2-3.2 unit dots on an 8-11 unit pitch, and drive the whole field from one `analytic` tween instead of thousands of tweens. Each dot's own progress is offset by its row or x position, so the field still ripples. Reset restores the dots through `home()`.

```js
analytic(tl, 0.2, 1.1, (now) => { for (const p of ps) p.alpha = 0.85 * clamp01((now - p.row * 0.038) / 0.3); });
analytic(tl, 1.2, 0.9, (now) => { for (const p of ps) { const e = EASE.io2(clamp01((now - ((p.a.x - 214) / 760) * 0.2) / 0.7)); p.x = p.a.x + (p.b.x - p.a.x) * e; p.y = p.a.y + (p.b.y - p.a.y) * e; } });
// recolor the agreeing ones toward their category, fade the rest to a trace
analytic(tl, 3.4, 1.0, (now) => { for (const p of ps) { const e = clamp01((now - p.col * 0.2) / 0.4); if (p.keep) p.color = mixHex(STEEL, CAT[p.cat], e); else p.alpha = 0.85 - 0.73 * e; } });
```

A filter cascade works the same way. Dots fall from a block through labeled rungs, and each one stops at the rung that removes it (alpha down to 0.12) while the survivors land on shelves. Each rung's `−n` count and the shelf counts are computed inside the same `analytic` callback from a sorted event list.

## 6. Word chips and attention arcs

Use these for any slide about how something reads text. The entrance makes the argument: the one-direction side arrives a word at a time (0.13s apart) while the all-at-once side arrives together.

```js
// A row of word chips. Monospace advance is 0.6em, so widths are exact without measuring.
function chipRow(hud, { x0, y, words, size = 17, h = 36 }) {
  const CH = size * 0.6, PADX = 8, GAP = 8;
  const ws = words.map((w) => CH * w.length + 2 * PADX);
  const xs = []; let cx = x0;
  words.forEach((w, i) => { if (i && w !== '.') cx += GAP; xs.push(cx); cx += ws[i]; });
  const els = words.map((w, i) => {
    const el = document.createElement('div');
    el.className = 't mono chip';
    el.style.cssText = `left:calc(${xs[i].toFixed(1)} * var(--u));top:calc(${y} * var(--u));width:calc(${ws[i].toFixed(1)} * var(--u));height:calc(${h} * var(--u));line-height:calc(${h} * var(--u));font-size:calc(${size} * var(--u));`;
    el.textContent = w;
    hud.appendChild(el);
    return el;
  });
  return { els, mid: xs.map((x, i) => x + ws[i] / 2), total: cx - x0, h };
}
// An arc from each source word into the target word, drawn on with a dash offset.
function fan(svg, mid, target, from, { yBase, up = true, color = FOG, cap = 48, k = 0.09, w = 1.2 }) {
  return from.map((j) => {
    const ax = mid[j], tx = mid[target], depth = Math.min(cap, 16 + Math.abs(ax - tx) * k);
    const cy = up ? yBase - depth * 2 : yBase + depth * 2;
    const p = svgEl(svg, 'path', { d: `M${ax.toFixed(1)},${yBase} Q${((ax + tx) / 2).toFixed(1)},${cy.toFixed(1)} ${tx.toFixed(1)},${yBase}`, fill: 'none', stroke: color, 'stroke-width': w, 'stroke-linecap': 'round' });
    const len = p.getTotalLength();
    p.style.strokeDasharray = `${len} ${len + 8}`; p.style.strokeDashoffset = `${len}`; p.style.opacity = 0;
    return { el: p, len };
  });
}
function pill(hud, { x, y, text, size = 18, h = 38, color = null }) {
  const w = size * 0.6 * text.length + 26;
  const el = document.createElement('div');
  el.className = 't mono chip';
  el.style.cssText = `left:calc(${x.toFixed(1)} * var(--u));top:calc(${y} * var(--u));width:calc(${w.toFixed(1)} * var(--u));height:calc(${h} * var(--u));line-height:calc(${h} * var(--u));font-size:calc(${size} * var(--u));${color ? `color:${color};border-color:${color};` : ''}`;
  el.textContent = text;
  hud.appendChild(el);
  return { el, w };
}
// timeline: the word in question inverts, arcs draw into it, words not yet available go quiet
tl.to(row.els[i], { backgroundColor: CHALK, color: BED, borderColor: CHALK, duration: 0.24, ease: 'power1.out' }, t);
arcs.forEach((a, k) => tl.fromTo(a.el, { strokeDashoffset: a.len, opacity: 0.7 }, { strokeDashoffset: 0, opacity: 0.7, duration: 0.42, ease: 'power1.inOut', immediateRender: false }, t + 0.3 + k * 0.06));
later.forEach((j, k) => tl.to(row.els[j], { color: LINE2, borderColor: LINE, duration: 0.3 }, t + 0.85 + k * 0.05));
```

A two-column contrast like this puts a 1-unit LINE divider at x 800, columns at x 96 and x 832 (w 672), each headed by a colored `.lbl` at y 180 with a mono fog sub-label at y 208. A row of three stat cells (x 80 + i × 480, label y 676, 44-unit value y 700) under a rule at y 648 closes the slide.

## 7. Stream vs one look

One side writes its answer as N dots at the measured rate. The other picks one of three chips under a Signal plate, and it's done before the first side has its second word.

```js
const o = { k: 0 };
tl.fromTo(o, { k: 0 }, { k: N, duration: DUR, ease: 'none', immediateRender: false, onUpdate: () => {
  const k = o.k, done = k >= N;
  for (let i = 0; i < N; i += 1) { const on = i < k; stream[i].alpha = on ? 0.95 : 0; stream[i].color = !done && on && k - i < 10 ? CHALK : FOG; }
} }, T0);
tl.to(opts[WIN].el, { backgroundColor: SIGNAL, color: BED, borderColor: SIGNAL, duration: 0.22 }, T0 + 0.45);
tl.to(opts.filter((_, i) => i !== WIN).map((o) => o.el), { color: LINE2, borderColor: LINE, duration: 0.3 }, T0 + 0.45);
tl.add(counter(rows[0].lv.n, 0, slowMs, fmt.int, DUR, 'none'), T0); // the clock runs at the real rate too
```

## 8. Wall of text into a record

Raw source lines (16-unit mono, fog body and steel header lines, 27-unit pitch) fade in as a wall 0.05s apart and hold about 3s so they read as too much. They fade out top to bottom, then the structured record builds one line at a time (20-unit mono, 37-unit pitch, 0.13s apart). Brackets then mark what goes in (READS, fog) and what comes out (ANSWERS, signal).

```js
const IND = ' '.repeat(2);
const pair = (key, val, vc, tail) => [[IND, null], ['"' + key + '"', FOG], [': ', LINE2], ['"' + val + '"', vc], [tail, LINE2]];
codeLine(stage.hud, { x: 210, y: 302 + i * 37, size: 20, parts: pair('band', 'HIGH', SIGNAL, ',') });
// keys fog, punctuation line2, inputs steel, the answer fields signal
// bracket: a vertical rule grown with attr y2 at x 196, an uppercase cap right-aligned at x 178
tl.fromTo(rule, { opacity: 0, attr: { y2: yTop } }, { opacity: 0.9, attr: { y2: yBottom }, duration: 0.45, ease: 'power2.out', immediateRender: false }, t);
```

## 9. Learning curve

Put the chart in the left zone (box x 200, y 200, w 700, h 480) with the numeral zone at right. The pen label rides the line's tip. If only two measurements exist, join them with a dashed line and don't draw a curve between them.

```js
// Points are timed by cumulative path length so dots, pen and line agree.
function curveChart(stage, box, epochs) {
  const svg = stage.svg, hud = stage.hud; const { x, y, w, h } = box;
  const sx = (e) => x + (e / (epochs - 1)) * w; const sy = (v) => y + h - (v / 100) * h;
  for (const v of [0, 50, 100]) { line(svg, x, sy(v), x + w, sy(v), v === 0 ? LINE2 : LINE, v === 0 ? 1.5 : 1, v === 100 ? { 'stroke-dasharray': '4 6' } : {}); txt(hud, { x: x - 22, y: sy(v) - 8, size: 16, cls: 'mono fog', text: String(v), a: 'r' }); }
  for (const e of [0, epochs - 1]) { line(svg, sx(e), sy(0), sx(e), sy(0) + 8, LINE2, 1); txt(hud, { x: sx(e), y: sy(0) + 16, size: 16, cls: 'mono fog', text: String(e), a: 'c' }); }
  txt(hud, { x: x + w, y: sy(0) + 42, size: 16, cls: 'lbl fog', text: 'EPOCH', a: 'r' });
  const series = (vals, color, width, extra = {}) => {
    const pts2 = vals.map((v, i) => [sx(i), sy(v)]);
    const d = pts2.map(([px, py], i) => `${i ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`).join(' ');
    const path = svgEl(svg, 'path', { d, fill: 'none', stroke: color, 'stroke-width': width, 'stroke-linejoin': 'round', 'stroke-linecap': 'round', ...extra });
    const cum = [0]; for (let i = 1; i < pts2.length; i += 1) cum.push(cum[i - 1] + Math.hypot(pts2[i][0] - pts2[i - 1][0], pts2[i][1] - pts2[i - 1][1]));
    const len = path.getTotalLength(); path.style.strokeDasharray = `${len} ${len + 8}`; path.style.strokeDashoffset = `${len}`;
    const pts = vals.map((v, i) => { const c = svgEl(svg, 'circle', { cx: sx(i), cy: sy(v), r: width > 3 ? 5 : 3.5, fill: color }); c.style.opacity = 0; return c; });
    return { path, len, pts, vals, cum, total: cum[cum.length - 1] };
  };
  const pen = (color) => {
    const el = txt(hud, { x: sx(0) + 14, y: sy(0) - 40, size: 30, cls: 'num', text: '', color }); el.style.opacity = 0;
    const move = (e, v) => { const right = sx(e) + 14 + 66 > x + w; el.classList.toggle('r', right); el.style.left = `calc(${sx(e) + (right ? -14 : 14)} * var(--u))`; el.style.top = `calc(${sy(v) - 40} * var(--u))`; };
    return { el, move };
  };
  return { sx, sy, series, pen };
}
function drawSeries(tl, ser, t0, dur, pen = null) {
  tl.fromTo(ser.path, { strokeDashoffset: ser.len }, { strokeDashoffset: 0, duration: dur, ease: 'none' }, t0);
  ser.vals.forEach((v, i) => {
    const t = t0 + (dur * ser.cum[i]) / ser.total;
    tl.fromTo(ser.pts[i], { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, t);
    if (pen) tl.call(() => { pen.el.textContent = fmt.pctS(v); pen.move(i, v); }, null, t);
  });
  if (pen) tl.fromTo(pen.el, { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, t0);
}
```

## 10. Systems × items matrix

Columns are the test items grouped by their true category, with a 28-unit gap between groups and a colored group header showing the count. Rows are systems or repeated runs, with labels at x 80 and a score at x 1520 right-aligned. Each dot is that system's call, colored by the category it called, solid when right and hollow when wrong. Rows drop in 0.42s apart (dots 0.016s apart). A row's score counts up only after its last dot lands.

```js
rows.forEach((r, ri) => {
  const t0 = 0.4 + ri * 0.42;
  r.ps.forEach((p, i) => {
    const t = t0 + i * 0.016;
    tl.fromTo(p, { alpha: 0 }, { alpha: 0.85, duration: 0.15, immediateRender: false }, t);
    tl.to(p, { y: r.y, duration: 0.45, ease: 'power2.in' }, t);
    tl.call(() => { p.hollow = !r.right[i]; }, null, t + 0.449);
    tl.add(landing(p), t + 0.45);
  });
});
```

A follow-up slide can rebuild the same matrix at its resting state to re-judge under a different rule. It swaps the chrome title (fade out, change text, fade in), fades one group out, slides the rest together, recolors each dot with `mixHex`, flips hollow where the verdict changed (with a halo), and counts each score from its old value to its new one.

## 11. Build, cross out, become something else

This is the strategy-change closer. Build the old process as stacked boxes one step at a time (0.62s apart, slow enough to read each one), then draw an X across all of them in two strokes. The boxes dim to 0.22, and each one sheds hollow dots that arc into a growing pile, so the old effort visibly becomes the new material. A `repeat: -1` loop then keeps the new process running.

```js
cross.forEach((c, k) => tl.fromTo(c.el, { strokeDashoffset: c.len, opacity: 1 }, { strokeDashoffset: 0, opacity: 1, duration: 0.34, ease: 'power2.inOut', immediateRender: false }, TX + k * 0.28));
// an arc: x eases across while y rises, then falls
tl.to(p, { x: p.tx, duration: d, ease: 'power1.inOut' }, t0);
tl.to(p, { y: Math.min(sy, p.ty) - 70, duration: d * 0.45, ease: 'power2.out' }, t0);
tl.to(p, { y: p.ty, duration: d * 0.55, ease: 'power2.in' }, t0 + d * 0.45);
// the running loop
const loop = gsap.timeline({ repeat: -1, paused: true });
stage.loops.push(loop);
tl.call(() => { if (reduced) { loop.progress(0.35); loop.pause(); } else loop.play(0); }, null, TF);
```

## 12. Hollow vs solid numerals

A hollow hero (`numeralZone({ hollow: true, hollowColor: SIGNAL, hollowRgb: '0 113 188', heroColor: SIGNAL })`) or a hollow needle (`strip.needle(color, true)`) marks a figure that isn't the real test yet, such as an in-sample or off-the-shelf result. Solid marks the figure that counts. This matches the dots, where hollow means wrong.

## 13. Title backgrounds

The poster title's background is one simple ambient loop that is about the subject, chosen per deck. The template's dot field with pings is one example, not a default to reuse. Keep it quiet behind the title: one mechanism, low contrast, a hole for the words, killed with the slide (`stage.loops`), a still frame under reduced motion. Ideas:
- **A network** (systems, AI, integrations): nodes sit in 17 jittered columns past the stage edges. Each links forward to the nearest one or two nodes in the next columns, skipping any edge that crosses the title's rectangle (a Liang-Barsky test). Pings pick a new edge at every node, and each node flashes and rings as a ping arrives. Read its TITLE scene (section 14).
- **Rings from points** (calls, voice, outreach): drifting dots, and now and then one flashes and sends a ring outward; dots the ring crosses settle. Cap each ring's radius at the dot's distance to the title's hole.
- **A waveform or level meter** (speech, audio, signals): slow bars breathing along a line under the title.
- **A dot field with pings** (data, items, volume): the template's TITLE.
- **Flow along lanes** (process, logistics): faint lanes with packets gliding along them.

## 14. One picture across slides

Consecutive slides can be one picture changing (today's process, then the new one, then what is behind it). Keep the shared geometry in `D` (columns, rows, card spots, wire points). Each slide rebuilds the previous slide's end frame with the same build code, then changes it: what it adds starts hidden, what it drops fades or retracts. A card that moves keeps its parts placed from one live corner, so box, icon and words move as one.

A direct wire that gets a stop on the way (A → C becomes A → B, with B rising where the wire ran) retracts by its dash instead of being split in two, which would leave an antialiasing seam:

```js
const w = wire(svg, F.aiLink), keep = 60; // keep: the stretch that stays, up to B's edge
const full = () => { w.el.style.strokeDasharray = `${w.len} ${w.len + 8}`; }; full(); stage.resets.push(full);
const pull = { L: w.len };
tl.to(pull, { L: keep, duration: 0.4, ease: 'power2.inOut', onUpdate: () => { w.el.style.strokeDasharray = `${pull.L.toFixed(2)} ${w.len + 8}`; } }, 0.2);
```

Check every hand-off: freeze GSAP before jumping so the next slide stays on its first frame, then compare it with the previous slide's reduced-motion end frame. Below the chrome title, the changed-pixel count should be zero.

```js
await page.evaluate((i) => { gsap.globalTimeline.pause(); motionDeck.go(i, true); }, next);
```

## 15. Builds: the presenter's click plays the next beat

When a slide has two beats the presenter will talk between (today's figures, then what changes), pause its timeline at a label and let the next forward key play on. The template's engine has no builds; add them to its keydown handler, after the Home and End lines:

```js
// A slide with a build pauses at its 'build' label; the next forward press plays the build in place instead of moving on.
// A press before the pause first completes the opening.
const tl = fwd && !navigating && aligned() && current >= 0 ? stages[current].tl : null, B = tl ? tl.labels.build : undefined;
if (B !== undefined && tl.progress() < 1) {
  if (tl.time() < B - 0.001) { tl.pause(); tl.seek(B, false); return; }
  if (tl.paused()) { tl.play(); return; }
}
```

In the scene, at the moment the slide should wait: `tl.addLabel('build', B); tl.addPause('build');`. Clickers send PageDown or the arrows, so the remote drives builds. Under reduced motion the engine's `progress(1)` passes the pause, and the slide opens on its final frame.

## 16. A recorded call with live captions

A real recording on a slide: a play button, the waveform, and each line captioned as it is spoken.

- **Audio:** publish it as a supporting file next to the page (`files` on the Artifact publish). Artifacts serve .mp3, .wav, .ogg, .mp4 and .webm, not .m4a: `ffmpeg -i in.m4a -ac 1 -ar 16000 -b:a 48k call.mp3`.
- **Words:** take them from a transcript or log, verbatim. Label speech-to-text as heard (`CALLER · AS THE AI HEARD IT`) rather than tidying it.
- **Timing:** a stereo call recording has one side per channel. Per channel, take the RMS of 20 ms frames, mark frames above the floor plus about a third of the floor-to-peak range, merge gaps under 0.7 s, and drop runs under 0.15 s. Each run is one turn. Match the runs to the transcript's turns in order, and start each cue 0.15 s early.
- **Waveform:** about 190 bars, each the loudest frame of its stretch on a 42 dB scale, colored by whichever channel is louder. Bars are dim until played.

```js
D.call = { src: 'call.mp3', dur: 150.46, cues: [{ t: 2.0, who: 'a', text: '…' } /* … */], bars: [/* 0-1 */], who: 'aac..' };
// the play button lives in the HUD, which ignores the pointer, so it opts back in; its icon opts out of `.stage svg` (absolute, inset 0)
const btn = document.createElement('button');
btn.style.cssText = `position:absolute;left:calc(${BX - BR} * var(--u));top:calc(${BY - BR} * var(--u));width:calc(${2 * BR} * var(--u));height:calc(${2 * BR} * var(--u));border-radius:50%;border:0;background:${WHITE};cursor:pointer;pointer-events:auto;display:flex;align-items:center;justify-content:center;`;
const setIcon = (k) => { btn.innerHTML = `<svg viewBox="-24 -24 48 48" style="position:static;display:block;width:calc(44 * var(--u));height:calc(44 * var(--u));fill:${NAVY}">${k === 'play' ? '<path d="M-9 -14 L15 0 L-9 14 Z"/>' : '<path d="M-11 -13 H-3 V13 H-11 Z M3 -13 H11 V13 H3 Z"/>'}</svg>`; };
const audio = new Audio(K.src); audio.preload = 'auto';
let cue = -2, playing = false;
const show = (t) => { /* light bars up to t, set the clock, and swap the caption when the cue index changes (fade 0.2 s) */ };
const tick = () => show(audio.currentTime);
const play = () => audio.play().then(() => { playing = true; setIcon('pause'); gsap.ticker.add(tick); }, () => {});
const pause = () => { audio.pause(); playing = false; setIcon('play'); gsap.ticker.remove(tick); show(audio.currentTime); };
btn.addEventListener('click', () => (playing ? pause() : play()));
addEventListener('keydown', (e) => { if ((e.key === 'p' || e.key === 'P') && stage.section.classList.contains('is-active')) { e.preventDefault(); playing ? pause() : play(); } });
const rewind = () => { if (playing) pause(); audio.currentTime = 0; cue = -2; show(0); };
rewind(); stage.resets.push(rewind);        // leaving the slide stops and rewinds it
stage.still = () => { audio.currentTime = OUTCOME; show(OUTCOME); }; // for a PDF: pose the call at its outcome
```

The caption is a `.t` with `white-space: normal`, a width, and `line-height: 1.45`. A seek overlay (a transparent div with `pointer-events: auto`) over the waveform maps a click to `currentTime`. Before publishing, check what the recording says: names, birth dates and numbers go out to everyone the deck reaches.

## 17. Reset and layout gotchas

- **A hidden wire's round cap shows as a speck after a revisit:** a revert can re-apply the offset rounded. Park a hidden wire's dash 2 units past its length: `w.el.style.strokeDashoffset = `${w.len + 2}``.
- **What a `tl.call` changes needs a `stage.resets` entry** (text, classes, positions set from a proxy's `onUpdate`). The snapshot restores HUD text and opacity only.
- **The HUD ignores the pointer** (`.stage .hud { pointer-events: none }`). Anything clickable sets `pointer-events: auto`.
- **`.stage svg` is absolute and full-size,** so an inline SVG icon inside a HUD element needs `position: static`.
- **Archivo's & reads as an 8** at label tracking: wrap such text in `amp()`.
- **Width estimates for fitting text:** `.lbl` runs about 0.73 × size per character with its tracking; `.mono` runs 0.62 × size. When a fit is tight, measure in the browser: a Range over the text, then `getBoundingClientRect()`.
- **Revisit check:** shoot a slide's first frame, let it play, leave, come back, and compare. Only the progress bar should change. For the last slide, leave backwards.

