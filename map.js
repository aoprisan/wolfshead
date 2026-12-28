// The map: a sheet drawn from the same data and the same ground() the wood is raised from. It only draws; game.js owns the view, the route and the input.
// view: { x, z what is in the middle, k pixels to a metre, rot, cx, cy where the middle falls on the canvas }.
// what: { W, me, dir, goal, mark, route, folk, mini, cross }. Leave out me, goal and route and the sheet says nothing about where you are.
const placeName = k => MAP.names?.[k] ?? PLACE[k] ?? '';
const Chart = {
  ink: '#241a12', red: '#8e1c14', W: null,
  // what does not change during a night is worked out once
  sheet(W) {
    if (this.W === W) return this; this.W = W; const [ex, ez, ec] = EDGE(), hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
    const inside = (x, z) => Math.hypot(x / ex, (z - ec) / ez), S = 2, x0 = -ex * 1.1, z0 = ec - ez * 1.1, w = Math.ceil(ex * 2.2 / S), h = Math.ceil(ez * 2.2 / S), c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'), I = g.createImageData(w, h), H = new Float32Array((w + 1) * (h + 1)); for (let j = 0; j <= h; j++) for (let i = 0; i <= w; i++) H[j * (w + 1) + i] = ground(x0 + i * S, z0 + j * S);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = x0 + (i + .5) * S, z = z0 + (j + .5) * S, n = j * (w + 1) + i, slope = (H[n + 1] - H[n]) * .5 + (H[n + w + 1] - H[n]) * .85, wet = mireK(x, z) > .5 && dryD(x, z) > 1.6, a = clamp((1.12 - inside(x, z)) / .16), o = (j * w + i) * 4; const v = wet ? 0 : clamp(slope * .55, -.3, .3); I.data.set(wet ? [52, 66, 62, 150 * a] : v > 0 ? [40, 27, 15, 255 * v * a] : [236, 220, 184, 255 * -v * a], o); }
    g.putImageData(I, 0, 0); this.shade = { c, x: x0, z: z0, w: w * S, h: h * S };
    const T = this.trees = new Path2D(), R = this.reeds = new Path2D(), step = 6.2; for (let a = -Math.ceil(ex / step); a <= ex / step; a++) for (let b = -Math.ceil(ez / step); b <= ez / step; b++) {
      const x = a * step + (hash(a, b) - .5) * 4.6, z = ec + b * step + (hash(b, a + 9) - .5) * 4.6; if (inside(x, z) > 1.02) continue;
      if (wading(x, z)) { R.moveTo(x - .9, z); R.lineTo(x + .9, z); R.moveTo(x - .4, z); R.lineTo(x - .6, z - 1.3); R.moveTo(x + .2, z); R.lineTo(x + .3, z - 1.6); continue; }
      if (hash(a + 3, b + 7) < (MAP.look?.gaps ?? .2) || !inWood(x, z, 1.5) || trailD(x, z) < 3.6) continue; const s = 1.1 + hash(a, b + 4) * .8; T.moveTo(x, z); T.lineTo(x, z + s * .7); T.moveTo(x - s * .75, z); T.lineTo(x, z - s * 1.7); T.lineTo(x + s * .75, z); T.closePath(); }
    const L = this.trails = new Path2D(); for (const t of TRAILS) t.forEach((p, i) => i ? L.lineTo(p[0], p[1]) : L.moveTo(p[0], p[1]));
    this.stream = null; if (MAP.sx !== undefined) { const s = this.stream = new Path2D(); let on = false; for (let z = ec - ez; z <= ec + ez; z += 2) { const x = streamX(z); if (inside(x, z) > 1.03) { on = false; continue; } on ? s.lineTo(x, z) : s.moveTo(x, z); on = true; } }
    const B = this.walls = new Path2D(); for (const t of W.obst) { if (t === W.thornOb) continue; if (t.r) { if (t.r > .7) { B.moveTo(t.x + t.r, t.z); B.arc(t.x, t.z, t.r, 0, 6.3); } continue; } if (Math.max(t.hx, t.hz) < .4) continue; [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([u, v], i) => { u *= Math.max(t.hx, .2); v *= Math.max(t.hz, .2); const x = t.x + u * t.c + v * t.s, z = t.z - u * t.s + v * t.c; i ? B.lineTo(x, z) : B.moveTo(x, z); }); B.closePath(); }
    return this;
  },
  at(v, x, z) { const c = Math.cos(v.rot || 0), s = Math.sin(v.rot || 0), a = (x - v.x) * v.k, b = (z - v.z) * v.k; return [v.cx + a * c - b * s, v.cy + a * s + b * c]; },
  draw(g, w, h, px, v, o) {
    const M = this.sheet(o.W), { ink, red } = this, mini = o.mini; g.setTransform(px, 0, 0, px, 0, 0); g.lineCap = g.lineJoin = 'round'; g.setLineDash([]); g.globalAlpha = 1;
    const p = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, Math.hypot(w, h) / 2); p.addColorStop(0, '#a99878'); p.addColorStop(.6, '#94835f'); p.addColorStop(1, '#4b3f2c'); g.fillStyle = p; g.fillRect(0, 0, w, h);
    /* the ground, in metres */
    g.save(); g.translate(v.cx, v.cy); g.rotate(v.rot || 0); g.scale(v.k, v.k); g.translate(-v.x, -v.z); const u = 1 / v.k;
    g.drawImage(M.shade.c, M.shade.x, M.shade.z, M.shade.w, M.shade.h); if (M.stream) { g.strokeStyle = '#3d4f50'; g.lineWidth = 4.4; g.stroke(M.stream); g.strokeStyle = '#66797633'; g.lineWidth = 2; g.stroke(M.stream); }
    g.strokeStyle = '#4a3723'; g.lineWidth = Math.max(2.6, 3.4 * u); g.stroke(M.trails); g.strokeStyle = '#cdbb92'; g.lineWidth = Math.max(1.9, 1.8 * u); g.stroke(M.trails);
    if (!mini) { g.strokeStyle = ink; g.lineWidth = u; g.globalAlpha = .55; g.stroke(M.trees); g.stroke(M.reeds); g.globalAlpha = 1; }
    g.fillStyle = '#3a2a1c'; g.fill(M.walls); if (o.W.closed && o.W.thornOb) { const t = o.W.thornOb; g.strokeStyle = red; g.lineWidth = 1.6 * u; g.beginPath(); for (let i = -4; i <= 4; i++) { const x = t.x + i * Math.max(t.hx, 1) / 4; g.moveTo(x - .6, t.z - .8); g.lineTo(x + .6, t.z + .8); g.moveTo(x + .6, t.z - .8); g.lineTo(x - .6, t.z + .8); } g.stroke(); }
    if (o.route) { g.strokeStyle = o.mark ? '#1d3a5c' : red; g.lineWidth = (mini ? 2 : 2.6) * u; g.setLineDash([(mini ? 3 : 7) * u, (mini ? 4 : 6) * u]); g.beginPath(); o.route.forEach(([x, z], i) => i ? g.lineTo(x, z) : g.moveTo(x, z)); g.stroke(); g.setLineDash([]); }
    g.restore();
    /* signs and names, in pixels: they keep their size at every zoom */
    const F = o.W.F, r = mini ? 2.6 : 5, fire = (x, y, on) => { g.beginPath(); g.moveTo(x, y - r * 1.7); g.quadraticCurveTo(x + r * 1.5, y, x + r * .8, y + r * .7); g.quadraticCurveTo(x, y + r * 1.3, x - r * .8, y + r * .7); g.quadraticCurveTo(x - r * 1.3, y - r * .2, x, y - r * 1.7); g.fillStyle = on ? '#e8742a' : '#00000000'; g.strokeStyle = ink; g.lineWidth = mini ? 1 : 1.4; g.fill(); g.stroke(); };
    for (const k in PLACES) { const f = F[k]; if (f) fire(...this.at(v, f.x, f.z), f.on); }
    const star = (q, c, n) => { const [x, y] = q; g.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, l = i % 2 ? n * .36 : n; g[i ? 'lineTo' : 'moveTo'](x + Math.sin(a) * l, y - Math.cos(a) * l); } g.closePath(); g.lineWidth = 3; g.strokeStyle = '#d9c99f'; g.stroke(); g.fillStyle = c; g.fill(); };
    const rim = q => { if (!mini) return q; const a = q[0] - v.cx, b = q[1] - v.cy, d = Math.hypot(a, b), m = w / 2 - 8; return d > m ? [v.cx + a / d * m, v.cy + b / d * m] : q; };
    if (!mini) {
      const used = [], hit = b => used.some(a => b[0] < a[2] && b[2] > a[0] && b[1] < a[3] && b[3] > a[1]), word = (t, x, z, size, gap = 14, must) => { const [X, Y] = this.at(v, x, z); if (!t || X < -60 || X > w + 60 || Y < -20 || Y > h + 20) return; g.font = `${size}px "IM Fell English",Georgia,serif`; const l = g.measureText(t).width / 2; for (const y of [Y + gap + size * .5, Y - gap - size * .5]) { const b = [X - l - 3, y - size * .55, X + l + 3, y + size * .55]; if (!must && hit(b)) continue; used.push(b); g.lineWidth = 4; g.strokeStyle = '#b3a27fd0'; g.strokeText(t, X, y); g.fillStyle = ink; g.fillText(t, X, y); return; } };
      g.textAlign = 'center'; g.textBaseline = 'middle'; for (const q of [o.me, o.goal, o.mark]) if (q) { const [x, y] = this.at(v, q.x, q.z); used.push([x - 9, y - 9, x + 9, y + 9]); }
      for (const k in PLACES) word(placeName(k), PLACES[k].x, PLACES[k].z, 18); for (const e of MAP.extra || []) word(placeName(e.kind), e.x, e.z, 16, 8); for (const f of o.folk || []) { const [x, y] = this.at(v, f.x, f.z); g.beginPath(); g.arc(x, y, 3.2, 0, 6.3); g.fillStyle = ink; g.fill(); if (v.k > 6) word(f.label, f.x, f.z, 15, 6); }
    }
    if (o.goal) star(rim(this.at(v, o.goal.x, o.goal.z)), red, mini ? 6 : 10); if (o.mark) star(rim(this.at(v, o.mark.x, o.mark.z)), '#1d3a5c', mini ? 6 : 10);
    if (o.me) { const [x, y] = this.at(v, o.me.x, o.me.z), s = mini ? .62 : 1; g.save(); g.translate(x, y); g.rotate(Math.PI - o.dir + (v.rot || 0)); g.scale(s, s); g.beginPath(); g.moveTo(0, -13); g.lineTo(8.5, 9); g.lineTo(0, 4.5); g.lineTo(-8.5, 9); g.closePath(); g.lineWidth = 3.5; g.strokeStyle = '#efe3c2'; g.stroke(); g.fillStyle = '#120c08'; g.fill(); g.restore(); }
    if (o.cross) { g.strokeStyle = ink; g.lineWidth = 1.5; g.beginPath(); g.moveTo(v.cx - 11, v.cy); g.lineTo(v.cx + 11, v.cy); g.moveTo(v.cx, v.cy - 11); g.lineTo(v.cx, v.cy + 11); g.stroke(); }
    if (mini) { const a = v.rot || 0, m = w / 2 - 8; g.font = '700 13px "IM Fell English",serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; const x = v.cx + Math.sin(a) * m, y = v.cy - Math.cos(a) * m; g.lineWidth = 3; g.strokeStyle = '#a99878'; g.strokeText('N', x, y); g.fillStyle = ink; g.fillText('N', x, y); return; }
    /* north, where the moon stands, and a scale */
    { const x = 40, y = o.top + 34; g.strokeStyle = g.fillStyle = ink; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y + 26); g.lineTo(x, y - 6); g.moveTo(x - 5, y + 1); g.lineTo(x, y - 8); g.lineTo(x + 5, y + 1); g.stroke(); g.beginPath(); g.arc(x, y - 18, 6.5, 0, 6.3); g.fillStyle = '#e4dcc4'; g.fill(); g.stroke(); g.fillStyle = ink; g.font = '16px "IM Fell English",serif'; g.fillText('N', x - 13, y + 18); }
    { const n = [10, 25, 50, 100].findLast(n => n * PACE * v.k < 130) || 10, l = n * PACE * v.k, x = 20, y = h - o.bot - 14; g.strokeStyle = ink; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y - 5); g.lineTo(x, y); g.lineTo(x + l, y); g.lineTo(x + l, y - 5); g.stroke(); g.font = '15px "IM Fell English",serif'; g.fillStyle = ink; g.textAlign = 'left'; g.fillText(`${n} paces`, x + 4, y - 11); }
  }
};
const PACE = .75; // metres
