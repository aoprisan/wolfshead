// Skinned people and wolves: bodies come from models.json, weapons are built here, walking comes from motion capture (moves.json).
let MODELS = null, MOVES = null; const BONES = ['hip', 'torso', 'head', 'armL', 'armR', 'foreL', 'foreR', 'legL', 'legR', 'shinL', 'shinR'], PARENT = { torso: 'hip', head: 'torso', armL: 'torso', armR: 'torso', foreL: 'armL', foreR: 'armR', legL: 'hip', legR: 'hip', shinL: 'legL', shinR: 'legR' };
async function loadModels() {
  const t = atob((await (await fetch('models.json')).json()).glb), y = new Uint8Array(t.length); for (let i = 0; i < y.length; i++) y[i] = t.charCodeAt(i); const b = y.buffer, v = new DataView(b), n = v.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 20, n))).extras, base = 28 + n; MODELS = {}; MOVES = await (await fetch('moves.json')).json();
  for (const k in J.kinds) {
    const K = MODELS[k] = J.kinds[k]; K.bones ||= BONES; K.parent ||= PARENT; K.inv = K.bones.map(q => { const r = K.rot[q], p = K.joints[q]; return new T3.Matrix4().set(r[0], r[1], r[2], p[0], r[3], r[4], r[5], p[1], r[6], r[7], r[8], p[2], 0, 0, 0, 1).invert(); });
    K.geo = K.meshes.map(m => {
      const g = new T3.BufferGeometry(), N = m.n, P = new Uint16Array(b, base + m.pos, N * 4), p = new Float32Array(N * 3), U = new Uint16Array(b, base + m.uv, N * 2), u = new Float32Array(N * 2), C = new Uint8Array(b, base + m.col, N * 4), S = new Uint8Array(b, base + m.sway, N), fx = new Float32Array(N * 2);
      for (let i = 0; i < N; i++) { for (let a = 0; a < 3; a++) p[i * 3 + a] = m.pmin[a] + P[i * 4 + a] / 65535 * m.psz[a]; for (let a = 0; a < 2; a++) u[i * 2 + a] = m.uvmin[a] + U[i * 2 + a] / 65535 * m.uvsz[a]; fx[i * 2] = C[i * 4 + 3] / 255 * 4; fx[i * 2 + 1] = S[i] / 2000; }
      const cf = new Float32Array(N * 3); for (let i = 0; i < N; i++) for (let a = 0; a < 3; a++) cf[i * 3 + a] = C[i * 4 + a] / 255 * 1.2; // colours are linear reflectances
      g.setAttribute('position', new T3.BufferAttribute(p, 3)); g.setAttribute('normal', new T3.InterleavedBufferAttribute(new T3.InterleavedBuffer(new Int8Array(b, base + m.nor, N * 4), 4), 3, 0, true)); u.forEach((x, i) => { if (i & 1) u[i] = 1 - x; }); g.setAttribute('uv', new T3.BufferAttribute(u, 2)); g.setAttribute('color', new T3.BufferAttribute(cf, 3)); g.setAttribute('fx', new T3.BufferAttribute(fx, 2));
      g.setAttribute('skinIndex', new T3.BufferAttribute(new Uint8Array(b, base + m.si, N * 4), 4)); g.setAttribute('skinWeight', new T3.BufferAttribute(new Uint8Array(b, base + m.sw, N * 4), 4, true)); g.setIndex(new T3.BufferAttribute(m.big ? new Uint32Array(b, base + m.idx, m.i) : new Uint16Array(b, base + m.idx, m.i), 1)); return { slot: m.mat, g };
    });
  }
}
const blade = (g, len, w, t, y, col, glow = 0) => { const s = new T3.Shape(); s.moveTo(-w, 0); s.lineTo(-w * .82, len * .86); s.lineTo(0, len); s.lineTo(w * .82, len * .86); s.lineTo(w, 0); g.add(new T3.ExtrudeGeometry(s, { depth: t * .3, bevelEnabled: true, bevelThickness: t * .5, bevelSize: w * .55, bevelOffset: -w * .55, bevelSegments: 1 }), { p: [0, y, -t * .15] }, col, glow); };
const GEAR = {
  axe() { const w = new Geo(.2), m = new Geo(.3), l = new Geo(.06); w.add(Cy(.015, .019, .86, 10), { p: [0, .22, 0] }, '#5a432c'); const s = new T3.Shape(); s.moveTo(-.022, -.04); s.lineTo(.03, -.045); s.quadraticCurveTo(.10, -.06, .165, -.135); s.quadraticCurveTo(.205, -.01, .175, .105); s.quadraticCurveTo(.10, .035, .03, .045); s.lineTo(-.03, .04); s.closePath(); m.add(new T3.ExtrudeGeometry(s, { depth: .010, bevelEnabled: true, bevelThickness: .010, bevelSize: .010, bevelOffset: -.010, bevelSegments: 1, curveSegments: 8 }), { p: [0, .58, .005], r: [0, -1.571, 0] }, '#77787a'); m.box(.036, .085, .05, 0, .58, 0, '#4c4b4a'); for (const y of [-.06, -.02, .02, .06]) l.add(Cy(.0205, .0205, .03, 10), { p: [0, y, 0] }, '#2a1a10'); return { wood: w, metal: m, leather: l }; },
  torch() { const w = new Geo(.2), c = new Geo(.05), p = new Geo(); w.add(Cy(.021, .016, .72, 9), { p: [0, .22, 0] }, '#4f3a27'); c.add(Cy(.044, .030, .19, 11), { p: [0, .60, 0] }, '#17100c'); p.add(Sp(.032, 8), { p: [0, .69, 0], s: [1, 1.3, 1] }, '#ff7a28', 1.4); return { wood: w, cloth: c, plain: p }; },
  staff() { const w = new Geo(.2); w.add(Cy(.016, .02, 1.7, 9), { p: [0, .12, 0] }, '#4a3826'); return { wood: w }; }
};
const gearCache = {};
function gear(name, set) { const G = gearCache[name] ||= Object.fromEntries(Object.entries(GEAR[name]()).map(([k, g]) => [k, g.build()])), o = new T3.Group(); for (const s in G) { const m = new T3.Mesh(G[s], set.get(s)); m.castShadow = s !== 'plain'; m.frustumCulled = false; o.add(m); } return o; }
function makeRig(kind, set, scale = 1) {
  const K = MODELS[kind], root = new T3.Group(), R = { root, kind, mat: set, K, wolf: kind === 'wolf' };
  for (const b of K.bones) { const o = R[b] = new T3.Bone(), p = V3(...K.joints[b]); if (K.parent[b]) p.applyMatrix4(K.inv[K.bones.indexOf(K.parent[b])]); o.position.copy(p); (K.parent[b] ? R[K.parent[b]] : root).add(o); }
  R.hy = K.joints.hip[1]; const skel = new T3.Skeleton(K.bones.map(b => R[b]), K.inv), I = new T3.Matrix4();
  for (const { slot, g } of K.geo) { const m = new T3.SkinnedMesh(g, set.get(slot, K.skin)); m.bind(skel, I); m.castShadow = !['plain', 'hair', 'fur'].includes(slot); m.receiveShadow = true; m.frustumCulled = false; root.add(m); }
  if (!R.wolf) { R.weap = new T3.Group(); R.off = new T3.Group(); R.weap.position.set(...K.palmR).applyMatrix4(K.inv[6]); R.off.position.set(...K.palmL).applyMatrix4(K.inv[5]); R.foreR.add(R.weap); R.foreL.add(R.off); }
  root.scale.setScalar(scale); return R;
}
const Qa = new T3.Quaternion(), Qb = new T3.Quaternion(), Eu = new T3.Euler();
const sample = (c, b, k, out) => { const a = c.q[b], n = a.length, x = ((k % 1) + 1) % 1 * n, i = x | 0; return out.fromArray(a[i % n]).slerp(Qb.fromArray(a[(i + 1) % n]), x - i); };
const LEG = .93; // hip to ankle of the captured stride, scaled to a man
/* People. e: { sp metres per second, ph stride phase, atk 0..1 or -1, combo, hitT, torch 0..1 raised, pose } */
function animate(R, e, t, dt) {
  const sp = e.sp || 0, run = clamp((sp - 2.2) / 1.6), mv = clamp(sp / .9), W = MOVES.walk, U = MOVES.run; const stride = LEG * (W.stride * (1 - run) + U.stride * run); e.ph = (e.ph || 0) + dt * (sp > .05 ? Math.max(.35, sp / stride) : 0) * (e.back ? -1 : 1);
  const br = Math.sin(t * 1.6 + (e.id || 0) * 1.7), sh = Math.sin(t * .55 + (e.id || 0) * 2.1), k = 1 - Math.exp(-dt * 14), kf = 1 - Math.exp(-dt * 26), gown = R.kind !== 'woodward', put = (b, q, kk = k) => R[b].quaternion.slerp(q, kk), eu = (x, y, z) => Qa.setFromEuler(Eu.set(x, y, z));
  const hc = (c, p) => { const n = c.h.length, x = ((p % 1) + 1) % 1 * n, i = x | 0; return c.h[i % n] + (c.h[(i + 1) % n] - c.h[i % n]) * (x - i); }, off = .03; // the two clips start on different feet
  const hy = R.hy + mv * ((hc(W, e.ph) - 1.045) * (1 - run) + (hc(U, e.ph + off) - 1.05) * run) * .9 - (e.crouch || 0) * .16; R.hip.position.y += (hy - R.hip.position.y) * kf;
  const idle = { hip: [0, sh * .03, 0], torso: [.05 + br * .012, -sh * .02, 0], head: [.02 - br * .01, sh * .12, 0], legL: [-.05, 0, .06], legR: [.03, 0, -.06], shinL: [.10, 0, 0], shinR: [.07, 0, 0], armL: [.04 + br * .01, 0, .13], armR: [.02 + br * .01, 0, -.13], foreL: [-.28, 0, 0], foreR: [-.30, 0, 0] };
  const Q1 = animate.q ||= new T3.Quaternion(), Q2 = animate.r ||= new T3.Quaternion();
  for (const b of BONES) { sample(W, b, e.ph, Q1); if (run > 0) Q1.slerp(sample(U, b, e.ph + off, Q2), run); Q2.setFromEuler(Eu.set(...idle[b])); if (gown && (b.startsWith('leg') || b.startsWith('shin'))) Q1.slerp(Q2, .3); Q2.slerp(Q1, mv); if (e.crouch && b.startsWith('leg')) Q2.multiply(eu(-.55 * e.crouch, 0, 0)); if (e.crouch && b.startsWith('shin')) Q2.multiply(eu(.95 * e.crouch, 0, 0)); put(b, Q2, kf); }
  const s = Math.sin(e.ph * 6.283), arm = (b, x, y, z, kk = kf, w = 1) => { Qa.setFromEuler(Eu.set(x, y, z)); R[b].quaternion.slerp(Qa, w * (kk === 1 ? 1 : kk)); }, set = (b, x, y, z, w = 1) => { Q1.setFromEuler(Eu.set(x, y, z)); const o = R[b]; o.userData.q ||= o.quaternion.clone(); o.userData.q.slerp(Q1, kf); o.quaternion.copy(w < 1 ? Q2.copy(o.quaternion).slerp(o.userData.q, w) : o.userData.q); };
  if (e.armed) { // axe low on the right, torch carried forward on the left
    let ax = -.12 + s * .30 * mv * (1 + run * .6), az = -.20, ay = 0, fx = -.55 - run * .7, wx = 1.75, tw = 0, tx = 0; const T = e.torch || 0; let lx = -.62 - T * 1.05 - s * .06 * mv, lz = .62 - T * .3, lf = -1.12 + T * .75;
    if (e.atk >= 0) { const a = e.atk, w = clamp(a / .40), f = clamp((a - .40) / .20), r = clamp((a - .74) / .26), E = f * f * (3 - 2 * f), w2 = w * w * (3 - 2 * w), b = 1 - r * r;
      if (e.combo === 2) { ax = (-2.75 * w2 + E * 2.1) * b + ax * r; fx = (-1.25 * w2 + E * .95) * b + fx * r; tx = (-.22 * w2 + E * .75) * b; wx = 2.0 - .35 * E * b; tw = (-.25 * w2 + E * .35) * b; az = -.12; }
      else { const d = e.combo === 1 ? -1 : 1; tw = d * (-.75 * w2 + E * 1.45) * b; ax = (-1.45 * w2 + E * .15) * b + ax * r; az = ((d > 0 ? -1.15 : .55) * w2 + E * (d > 0 ? 1.75 : -1.75)) * b + az * r; fx = (-.95 * w2 + E * .75) * b + fx * r; wx = 1.9 + .3 * b; tx = .22 * E * b; }
      lx += .3 * E * b; }
    R.weap.rotation.x += (wx - R.weap.rotation.x) * kf; set('armR', ax, ay, az, e.atk >= 0 ? 1 : 1 - .15 * mv); set('foreR', fx, 0, 0); if (e.hasTorch) { set('armL', lx, 0, lz); set('foreL', lf, 0, 0); R.off.rotation.x = -(lx + lf) * .92 + .05; }
    R.tw = (R.tw || 0) + (tw - (R.tw || 0)) * kf; R.tx = (R.tx || 0) + (tx - (e.hitT > 0 ? .4 : 0) - (R.tx || 0)) * kf; R.torso.quaternion.multiply(Qa.setFromEuler(Eu.set(R.tx, R.tw, 0))); R.head.quaternion.multiply(Qa.setFromEuler(Eu.set(-R.tx * .6, -R.tw * .6, 0)));
  }
  if (e.pose === 'staff') { arm('armR', -.75, 0, -.12, 1); arm('foreR', -.95, 0, 0, 1); R.weap.rotation.x = 1.70; }
  if (e.pose === 'pray') { arm('armR', -.62, 0, .28, 1); arm('foreR', -1.45, .5, .15, 1); arm('armL', -.62, 0, -.28, 1); arm('foreL', -1.45, -.5, -.15, 1); arm('head', .28 + br * .02, 0, 0, 1); }
  if (e.pose === 'fold') { arm('armR', -.38, 0, .18, 1); arm('foreR', -1.35, .6, .1, 1); arm('armL', -.30, 0, -.18, 1); arm('foreL', -1.30, -.6, -.1, 1); }
  if (e.look !== undefined) { e.lk = (e.lk || 0) + (clamp(e.look, -1, 1) - (e.lk || 0)) * k * .4; R.head.quaternion.multiply(Qa.setFromEuler(Eu.set(e.talk ? Math.sin(t * 5.3) * .03 : 0, e.lk, 0))); }
}
// a body on the ground
function layDead(R, i) { const z = (b, ...a) => R[b].quaternion.setFromEuler(Eu.set(...a)), m = i % 2 ? -1 : 1; R.hip.position.set(0, .13, 0); z('hip', -1.571, 0, .10 * m); z('torso', .05, .18 * m, .08); z('head', .10, .75 * m, .1); z('armL', -.25, 0, 1.15); z('foreL', -.75, 0, .3); z('armR', .05, 0, -.45); z('foreR', -.35, 0, 0); z('legL', -.16, 0, .22); z('shinL', .28, 0, 0); z('legR', .02, 0, -.10); z('shinR', .06, 0, 0); }
/* Wolves. e: { sp, ph, four 0..1 down on all fours, atk, combo, howl 0..1, hitT, dead 0..1 } */
function animateWolf(R, e, t, dt) {
  const k = 1 - Math.exp(-dt * 16), sp = e.sp || 0, f = e.four || 0, gal = clamp((sp - 3) / 3), mv = clamp(sp / 1.1); e.ph = (e.ph || 0) + dt * (sp > .05 ? (f > .5 ? .55 + sp * .27 : .35 + sp * .42) : 0); const p = e.ph * 6.283, S = Math.sin, C = Math.cos, br = S(t * 2.3 + (e.id || 0) * 1.9), M = T3.MathUtils.lerp;
  const L = (b, x, y = 0, z = 0) => { const r = R[b].rotation; r.x += (x - r.x) * k; r.y += (y - r.y) * k; r.z += (z - r.z) * k; }, flex = S(p) * .22 * gal * f, bob = f * (gal * S(p + .8) * .07 + (1 - gal) * mv * S(p * 2) * .012) + (1 - f) * mv * S(p * 2) * .02;
  let hx = M(.14, 1.12, f), tx = M(.38 + br * .02, .22 + flex, f), nx = M(-.10, -.55 - flex * .5, f), hd = M(-.20, -.42, f), jw = .10 + .05 * br, tw = 0, py = M(R.hy - .06, .80, f) + bob, rz = 0;
  const arms = [], legs = [];
  for (const [s, m, o] of [['L', 1, 0], ['R', -1, .5]]) {
    const wl = p + o * 6.283, ga = p + o * .9, gl = p + 2.6 + o * .8; // walk alternates, gallop gathers
    const as = f * ((1 - gal) * S(wl + 3.14) * .42 * mv + gal * S(ga) * .85), ls = M(S(wl) * .5 * mv, (1 - gal) * S(wl) * .40 * mv + gal * S(gl) * .75, f);
    const al = Math.max(0, C(wl + 3.14)) * (1 - gal) * mv + Math.max(0, C(ga)) * gal, ll = Math.max(0, C(wl)) * (1 - gal) * mv + Math.max(0, C(gl)) * gal;
    arms.push([M(-.30 - S(wl) * .22 * mv, -1.30 - as, f), M(.26, .06, f) * m, M(-.50 + br * .03, -.25 - al * .75 * f, f), M(.10, .55 + al * .4, f)]);
    legs.push([M(-.30 - ls, -1.42 - ls, f), .07 * m, M(.38 + ll * .55, .62 + ll * .75, f), M(-.16 - ll * .2, -.32 - ll * .4, f)]);
  }
  if (e.howl > 0) { const h = clamp(e.howl * 3) * clamp((1 - e.howl) * 4); hx = M(hx, .02, h); tx = M(tx, -.28, h); nx = M(nx, -.45, h); hd = M(hd, -.75, h); jw = M(jw, .62 + S(t * 9) * .03, h); for (const [a, m] of [[arms[0], 1], [arms[1], -1]]) { a[0] = M(a[0], .35, h); a[1] = M(a[1], .55 * m, h); a[2] = M(a[2], -.9, h); } }
  if (e.atk >= 0) { const a = e.atk, w = clamp(a / .45), x = clamp((a - .45) / .17), r = clamp((a - .72) / .28), E = x * x * (3 - 2 * x), w2 = w * w * (3 - 2 * w), b = 1 - r * r * (3 - 2 * r); jw = .10 + .5 * b * Math.max(w2 * .7, E);
    if (e.combo === 2) { hx = M(hx, .55, b * E); tx = M(tx, -.15 * w2 + E * .65, b); nx = M(nx, -.5 * E, b); for (const [q, m] of [[arms[0], 1], [arms[1], -1]]) { q[0] = M(q[0], -2.5 * w2 + E * 1.35, b); q[1] = M(q[1], (.55 - .5 * E) * m, b); q[2] = M(q[2], -.7 * w2 + E * .45, b); } }
    else { const d = e.combo === 1 ? 1 : 0, q = arms[d ? 0 : 1], m = d ? 1 : -1; tw = m * (.75 * w2 - E * 1.5) * b; tx = M(tx, .22 + E * .25, b); q[0] = M(q[0], -2.15 * w2 + E * .95, b); q[1] = M(q[1], (.95 * w2 - E * 1.35) * m, b); q[2] = M(q[2], -.85 * w2 + E * .55, b); } }
  if (e.hitT > 0) { tx -= .45; nx += .3; jw = .5; }
  if (e.dead > 0) { const d = clamp(e.dead * 1.8); py = M(py, .26, d * d); hx = M(hx, 1.45, d); tx = M(tx, .15, d); nx = M(nx, .1, d); hd = M(hd, -.1, d); rz = d * .5; arms.forEach((a, i) => { a[0] = M(a[0], -1.2 + i * .9, d); a[2] = M(a[2], -.5, d); }); legs.forEach((a, i) => { a[0] = M(a[0], -.7 - i * .5, d); a[2] = M(a[2], .9, d); }); jw = .3; }
  R.hip.position.y += (py - R.hip.position.y) * k; L('hip', hx, 0, rz); L('torso', tx, tw, 0); L('neck', nx, -tw * .4 + (e.look || 0) * .5, 0); L('head', hd, -tw * .3 + (e.look || 0) * .5, S(t * .9 + (e.id || 0)) * .05); L('jaw', jw); L('tail', M(.25, -.55, f) + S(t * 1.7) * .08, S(t * 1.3 + p) * .18, 0);
  ['L', 'R'].forEach((s, i) => { const a = arms[i], l = legs[i]; L('arm' + s, a[0], 0, a[1]); L('fore' + s, a[2]); L('hand' + s, a[3]); L('leg' + s, l[0], 0, l[1]); L('shin' + s, l[2]); L('foot' + s, l[3]); });
}
