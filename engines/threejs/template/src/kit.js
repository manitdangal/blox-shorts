// Roblox-style kit: textures, R6 characters, flowers, houses. 1 unit = 1 stud, a character is 5 tall and faces +Z.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const PI = Math.PI;
export const rnd = n => { const s = Math.sin(n * 127.1 + 11.7) * 43758.5453; return s - Math.floor(s); };
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }

// ---------- tiling textures (grey = tinted by the material colour, also used as bump)
const gr = v => `rgb(${v | 0},${v | 0},${v | 0})`;
const speck = (k, w, n, a, s = 3) => { for (let i = 0; i < n; i++) { k.fillStyle = `rgba(${rnd(i) > .5 ? '255,255,255' : '0,0,0'},${a * rnd(i + 3.3)})`; const r = s * (.4 + rnd(i + 8.1)); k.fillRect(rnd(i + 1.7) * w, rnd(i + 5.9) * w, r, r); } };
const DRAW = {
  cobble(k, w) { k.fillStyle = gr(70); k.fillRect(0, 0, w, w); for (let j = 0; j < 10; j++) for (let i = -1; i < 8; i++) { const c = 64, x = i * c + (j % 2) * 32; k.fillStyle = gr(150 + rnd(((i + 8) % 8) * 13 + j * 7) * 80); k.beginPath(); k.roundRect(x + 3, j * 51.2 + 3, c - 6, 45, 13); k.fill(); k.strokeStyle = 'rgba(255,255,255,.2)'; k.lineWidth = 3; k.stroke(); } speck(k, w, 5000, .16); },
  plaster(k, w) { k.fillStyle = gr(232); k.fillRect(0, 0, w, w); for (let i = 0; i < 60; i++) { k.fillStyle = `rgba(${rnd(i) > .5 ? '255,255,255' : '90,80,70'},.06)`; k.beginPath(); k.ellipse(rnd(i + 2) * w, rnd(i + 4) * w, 20 + rnd(i) * 70, 10 + rnd(i + 7) * 40, rnd(i) * 3, 0, 7); k.fill(); } speck(k, w, 9000, .13); },
  brick(k, w) { k.fillStyle = gr(190); k.fillRect(0, 0, w, w); for (let j = 0; j < 16; j++) for (let i = -1; i < 8; i++) { k.fillStyle = gr(115 + rnd(((i + 8) % 8) * 3 + j * 17) * 75); k.fillRect(i * 64 + (j % 2) * 32 + 2, j * 32 + 2, 60, 28); } speck(k, w, 6000, .15); },
  tile(k, w) { k.fillStyle = gr(60); k.fillRect(0, 0, w, w); for (let j = 0; j < 8; j++) for (let i = -1; i < 12; i++) { const x = i * 42.67 + (j % 2) * 21.3, y = j * 64, q = k.createLinearGradient(0, y, 0, y + 64), v = 130 + rnd((i + 12) % 12 + j * 19) * 75; q.addColorStop(0, gr(v * .45)); q.addColorStop(1, gr(v)); k.fillStyle = q; k.beginPath(); k.roundRect(x + 1, y, 40, 61, [0, 0, 18, 18]); k.fill(); } speck(k, w, 4000, .12); },
  wood(k, w) { for (let j = 0; j < 8; j++) { k.fillStyle = gr(165 + rnd(j * 3) * 60); k.fillRect(0, j * 64, w, 64); for (let i = 0; i < 26; i++) { k.strokeStyle = `rgba(0,0,0,${.04 + rnd(i + j * 5) * .1})`; k.lineWidth = 1 + rnd(i) * 2; const y = j * 64 + rnd(i * 3 + j) * 64; k.beginPath(); k.moveTo(0, y); k.bezierCurveTo(170, y + 6, 340, y - 6, w, y); k.stroke(); } k.fillStyle = 'rgba(0,0,0,.6)'; k.fillRect(0, j * 64, w, 3); k.fillRect(rnd(j + 20) * w, j * 64, 3, 64); } },
  stone(k, w) { k.fillStyle = gr(95); k.fillRect(0, 0, w, w); for (let j = 0; j < 4; j++) for (let i = -1; i < 3; i++) { k.fillStyle = gr(165 + rnd(((i + 3) % 3) * 7 + j * 11) * 55); k.beginPath(); k.roundRect(i * 170.67 + (j % 2) * 85 + 3, j * 128 + 3, 165, 122, 6); k.fill(); } speck(k, w, 14000, .16); },
  grass(k, w) { k.fillStyle = gr(150); k.fillRect(0, 0, w, w); for (let i = 0; i < 9000; i++) { k.strokeStyle = `rgba(${rnd(i) > .5 ? '255,255,255' : '0,0,0'},.16)`; const x = rnd(i + 2) * w, y = rnd(i + 6) * w; k.beginPath(); k.moveTo(x, y); k.lineTo(x + rnd(i) * 6 - 3, y - 9); k.stroke(); } },
  cloth(k, w) { k.fillStyle = gr(225); k.fillRect(0, 0, w, w); k.filter = 'blur(7px)'; for (let i = 0; i < 16; i++) { k.strokeStyle = i % 3 ? 'rgba(0,0,0,.2)' : 'rgba(255,255,255,.3)'; k.lineWidth = 6 + rnd(i) * 14; const x = rnd(i + 4) * w, y = rnd(i + 9) * w; k.beginPath(); k.moveTo(x, y); k.quadraticCurveTo(x + 60, y + 30, x + (rnd(i) - .5) * 200, y + 100); k.stroke(); } k.filter = 'none'; speck(k, w, 5000, .05, 2); },
  leaf(k, w) { k.fillStyle = gr(130); k.fillRect(0, 0, w, w); for (let i = 0; i < 2600; i++) { k.fillStyle = gr(80 + rnd(i) * 170); k.beginPath(); k.ellipse(rnd(i + 2) * w, rnd(i + 6) * w, 9, 5, rnd(i) * 6, 0, 7); k.fill(); } } };
const TX = {}, MT = {};
const tex = n => TX[n] ||= (() => { const t = canvasTex(512, 512, DRAW[n]); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; })();
export const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .6, ...o });
export const glow = (c, i = 1, o = {}) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), ...o });
export const tm = (n, c, rough = .85, bump = 2.5) => MT[n + c + rough] ||= new THREE.MeshStandardMaterial({ map: tex(n), bumpMap: tex(n), bumpScale: bump, color: c, roughness: rough });
export const pm = c => MT['p' + c] ||= mat(c, { roughness: .4 });
const M = m => typeof m === 'string' ? pm(m) : m;
export function mesh(geo, m, x = 0, y = 0, z = 0, p) { const o = new THREE.Mesh(geo, M(m)); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p?.add(o); return o; }
export function tb(w, h, d, m, x, y, z, p, tile = 4) { // box with world-scaled texture
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, D = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; for (let i = 0; i < 24; i++) { const q = D[i >> 2]; uv.setXY(i, uv.getX(i) * q[0] / tile, uv.getY(i) * q[1] / tile); } return mesh(g, m, x, y, z, p);
}
export const box = (w, h, d, m, x, y, z, p, r = .08) => mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.1, h / 2.1, d / 2.1)), m, x, y, z, p);
export const cyl = (a, b, h, m, x, y, z, p, n = 20) => mesh(new THREE.CylinderGeometry(a, b, h, n), m, x, y, z, p);
export const ball = (r, m, x, y, z, p, n = 20) => mesh(new THREE.SphereGeometry(r, n, n * .7 | 0), m, x, y, z, p);
export const plane = (w, h, t, x, y, z, p, o = {}) => mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: .8, ...o }), x, y, z, p);
const clean = g => { g = g.index ? g.toNonIndexed() : g.clone(); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k); g.morphAttributes = {}; g.clearGroups(); return g; };
export const merge = gs => mergeGeometries(gs.map(clean));
export function bake(grp) { // merge static meshes per material
  grp.updateMatrixWorld(true); const inv = grp.matrixWorld.clone().invert(), B = new Map(), dead = [];
  (function walk(o) { for (const c of o.children) { if (c.userData.keep) continue; if (c.isMesh && !c.isInstancedMesh) { const k = c.material.uuid + c.castShadow; if (!B.has(k)) B.set(k, { m: c.material, s: c.castShadow, g: [] }); B.get(k).g.push(clean(c.geometry).applyMatrix4(inv.clone().multiply(c.matrixWorld))); dead.push(c); } walk(c); } })(grp);
  dead.forEach(d => d.removeFromParent()); for (const b of B.values()) { const o = mesh(mergeGeometries(b.g), b.m, 0, 0, 0, grp); o.castShadow = b.s; } return grp;
}

// ---------- face
export const FACE0 = { eo: 1, lx: 0, ly: 0, b: 0, by: 0, m: 'smile', mo: 0, tear: 0, tt: 0, blush: 0, wide: 0, pale: 0 };
function drawFace(g, f, o) {
  g.clearRect(0, 0, 512, 448); g.lineCap = g.lineJoin = 'round'; const ink = '#160e0c';
  if (f.blush) for (const s of [-1, 1]) { const q = g.createRadialGradient(256 + s * 150, 250, 4, 256 + s * 150, 250, 58); q.addColorStop(0, `rgba(255,70,90,${.5 * f.blush})`); q.addColorStop(1, 'rgba(255,70,90,0)'); g.fillStyle = q; g.fillRect(0, 150, 512, 200); }
  if (f.pale) for (const s of [-1, 1]) { g.strokeStyle = `rgba(110,60,110,${.4 * f.pale})`; g.lineWidth = 13; g.beginPath(); g.ellipse(256 + s * 92, 196, 44, 42, 0, .5, 2.64); g.stroke(); }
  for (const s of [-1, 1]) {
    const x = 256 + s * 92, y = 176, rx = 29, ry = 47 * f.eo;
    g.fillStyle = g.strokeStyle = ink;
    if (ry < 8) { g.lineWidth = 12; g.beginPath(); g.moveTo(x - 38, y); g.quadraticCurveTo(x, y + 30, x + 38, y); g.stroke(); if (o.lash) { g.lineWidth = 8; g.beginPath(); g.moveTo(x + s * 34, y + 5); g.lineTo(x + s * 54, y + 18); g.stroke(); } }
    else {
      if (f.wide) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y, 58, 64 * f.eo, 0, 0, 7); g.fill(); g.lineWidth = 8; g.stroke(); g.fillStyle = ink; g.beginPath(); g.arc(x + f.lx * 22, y + f.ly * 22, 20, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x - 6 + f.lx * 22, y - 8 + f.ly * 22, 7, 0, 7); g.fill(); }
      else {
        const X = x + f.lx * 18, Y = y + f.ly * 16; g.beginPath(); g.ellipse(X, Y, rx, ry, 0, 0, 7); g.fill(); g.save(); g.clip(); g.fillStyle = o.iris || '#5a3420'; g.beginPath(); g.ellipse(X, Y + ry * .55, rx * .75, ry * .55, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(X - 8, Y - ry * .38, 10, 0, 7); g.arc(X + 10, Y + ry * .35, f.tear ? 9 : 5, 0, 7); g.fill(); if (f.tear) { g.fillStyle = 'rgba(150,215,255,.75)'; g.fillRect(X - 40, Y + ry * .62, 80, 40); } g.restore();
        if (o.lash) { g.lineWidth = 9; g.strokeStyle = ink; g.beginPath(); g.moveTo(X - s * 24, Y - ry * .8); g.quadraticCurveTo(X + s * 8, Y - ry * 1.25, X + s * 46, Y - ry * .85); g.stroke(); }
      }
    }
    const by = 92 - f.by * 24; g.strokeStyle = ink; g.lineWidth = o.lash ? 10 : 15; g.beginPath(); g.moveTo(x - s * 42, by + f.b * 26); g.quadraticCurveTo(x, by - 12, x + s * 44, by - f.b * 22); g.stroke();
    if (f.tear) { g.strokeStyle = `rgba(120,205,255,${.55 * f.tear})`; g.lineWidth = 16; g.beginPath(); g.moveTo(x + s * 4, 222); g.quadraticCurveTo(x + s * 20, 300, x + s * 10, 222 + 216 * f.tear); g.stroke(); for (let i = 0; i < 2; i++) { const u = (f.tt * .8 + i * .5 + (s > 0 ? .25 : 0)) % 1, ty = 226 + u * 210 * f.tear; g.fillStyle = `rgba(190,235,255,${.95 * f.tear})`; g.beginPath(); g.ellipse(x + s * 13, ty, 11, 16, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + s * 13 - 3, ty - 4, 4, 0, 7); g.fill(); } }
  }
  const mx = 256, my = 338; g.lineWidth = 12; g.strokeStyle = ink; g.fillStyle = '#4a0f14'; const P = (...a) => { g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(a[2], a[3], a[4], a[5]); g.stroke(); };
  const open = (w, h) => { g.beginPath(); g.ellipse(mx, my, w, h, 0, 0, 7); g.fill(); g.lineWidth = 8; g.stroke(); };
  if (f.mo > .25 && f.m !== 'cry') open(26 + f.mo * 14, 8 + f.mo * 24);
  else if (f.m === 'smile') P(mx - 66, my - 16, mx, my + 46, mx + 66, my - 16);
  else if (f.m === 'grin') { g.beginPath(); g.moveTo(mx - 78, my - 22); g.quadraticCurveTo(mx, my + 92, mx + 78, my - 22); g.closePath(); g.fill(); g.stroke(); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(mx - 80, my - 24, 160, 22); g.fillStyle = '#e8616c'; g.beginPath(); g.ellipse(mx, my + 44, 36, 22, 0, 0, 7); g.fill(); g.restore(); }
  else if (f.m === 'soft') P(mx - 42, my - 4, mx, my + 20, mx + 42, my - 4);
  else if (f.m === 'flat') P(mx - 42, my, mx, my, mx + 42, my);
  else if (f.m === 'smirk') P(mx - 46, my + 4, mx + 14, my + 26, mx + 56, my - 18);
  else if (f.m === 'sad') P(mx - 52, my + 20, mx, my - 30, mx + 52, my + 20);
  else if (f.m === 'o') open(26, 38);
  else if (f.m === 'cry') { const w = 70, h = 26 + f.mo * 34; g.beginPath(); g.moveTo(mx - w, my + h); g.quadraticCurveTo(mx - w * .8, my - h, mx, my - h); g.quadraticCurveTo(mx + w * .8, my - h, mx + w, my + h); g.quadraticCurveTo(mx, my + h * .35, mx - w, my + h); g.fill(); g.stroke(); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(mx - 60, my - h - 4, 120, 16); g.restore(); }
  if (o.mustache) { g.fillStyle = o.mustache; g.beginPath(); g.moveTo(mx, 288); g.quadraticCurveTo(mx + 70, 276, mx + 88, 318); g.quadraticCurveTo(mx + 40, 306, mx, 308); g.quadraticCurveTo(mx - 40, 306, mx - 88, 318); g.quadraticCurveTo(mx - 70, 276, mx, 288); g.fill(); }
  if (o.tika) { g.fillStyle = '#c8102e'; g.beginPath(); g.arc(256, 66, 11, 0, 7); g.fill(); }
}

// ---------- hair: a cap plus tapered locks
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function lock(pts, w) { const cv = new THREE.CatmullRomCurve3(pts), n = 10, g = new THREE.TubeGeometry(cv, n, w, 7), p = g.attributes.position; for (let i = 0; i <= n; i++) { const c = cv.getPointAt(i / n), k = i / n, s = .55 + .6 * Math.sin(Math.min(1, k * 1.2) * 2.2) - Math.max(0, k - .75) * 2.9; for (let j = 0; j < 8; j++) { const q = i * 8 + j; p.setXYZ(q, c.x + (p.getX(q) - c.x) * Math.max(.06, s), c.y + (p.getY(q) - c.y) * Math.max(.06, s), c.z + (p.getZ(q) - c.z) * Math.max(.06, s)); } } g.computeVertexNormals(); return g; }
const HG = {};
function hairGeo(kind) {
  return HG[kind] ||= (() => {
    const gs = [], cap = new THREE.SphereGeometry(.665, 28, 18, 0, 7, 0, 1.62); cap.rotateX(-.42); cap.translate(0, .74, -.04); gs.push(cap);
    const on = (a, r, y, z0 = -.04) => V(Math.sin(a) * r, y, Math.cos(a) * r + z0), fem = kind !== 'short';
    for (let i = 0; i < 34; i++) {
      const a = (i / 34 - .5) * 2 * PI + .01, f = Math.abs(a), sw = fem ? 0 : .42;
      if (!fem) { const y = f < 1.0 ? .97 + .08 * rnd(i) : f < 1.75 ? .74 + rnd(i) * .1 : .34 + rnd(i) * .12; gs.push(lock([V(.12, 1.36, -.08), on(a * .9 + .1, .5, 1.27), on(a + sw * .6, .68, (y + 1.2) / 2 + .03), on(a + (f < 1.2 ? sw : 0), .68, y)], .17 + rnd(i + 3) * .04)); }
      else if (f < .95) { const s = Math.sign(a), e = s * (1.05 + f * .35); gs.push(lock([V(s * .02, 1.4, .05), on(s * .3 + a * .4, .55, 1.28), on((a + e) / 2, .67, 1.2), on(e, .71, .72 - rnd(i) * .1)], .16)); }
      else { const L = kind === 'bun' ? .3 : f < 1.35 ? -.75 : -1.25 - rnd(i) * .25, b = Math.sign(a) * Math.max(f, 1.22); gs.push(lock([V(0, 1.4, -.05), on(b, .6, 1.2), on(b, .72, .6), on(b, .74, -.1), on(b * 1.03, .8, L * .6), on(b * 1.02, .72, L)], .17)); }
    }
    if (kind === 'bun') gs.push(new THREE.SphereGeometry(.36, 18, 12).translate(0, 1.12, -.62));
    return merge(gs);
  })();
}
// ---------- R6 character
const HEAD = (() => { const p = [], r = .6, h = 1.2, c = .24; p.push(new THREE.Vector2(0, 0)); for (let i = 0; i <= 8; i++) { const a = -PI / 2 + i / 8 * PI / 2; p.push(new THREE.Vector2(r - c + Math.cos(a) * c, c + Math.sin(a) * c)); } for (let i = 0; i <= 8; i++) { const a = i / 8 * PI / 2; p.push(new THREE.Vector2(r - c + Math.cos(a) * c, h - c + Math.sin(a) * c)); } p.push(new THREE.Vector2(0, h)); return new THREE.LatheGeometry(p, 40); })();
const RB = {}; const rb = (w, h, d, r = .1) => RB[[w, h, d]] ||= new RoundedBoxGeometry(w, h, d, 4, r);
const FG = new THREE.CylinderGeometry(.608, .608, 1.02, 30, 1, true, -1, 2);
export function makeChar(o) {
  const X = o.override, cl = (c, r = .48) => X || tm('cloth', c, r, 1.5), sk = X || mat(o.skin, { roughness: .42 }), root = new THREE.Group(); root.rotation.order = 'YXZ';
  const body = new THREE.Group(); body.rotation.order = 'YXZ'; root.add(body);
  mesh(rb(2, 2, 1), cl(o.shirt), 0, 1, 0, body);
  if (o.jacket) { for (const k of [-1, 1]) box(.66, 2.04, 1.1, cl(o.jacket), k * .7, 1, 0, body, .1); box(2.04, 2.04, .3, cl(o.jacket), 0, 1, -.4, body, .1); for (const k of [-1, 1]) { const l = box(.22, .8, .14, cl(o.trim || o.jacket), k * .34, 1.66, .53, body, .05); l.rotation.z = k * .22; } box(1.3, .3, .8, cl(o.trim || o.jacket), 0, 1.98, -.25, body, .12); }
  if (o.sash) { const s = box(.5, 2.5, 1.12, cl(o.sash), 0, 1, 0, body, .08); s.rotation.z = -.62; s.scale.y = .93; box(.46, 1.9, .14, cl(o.sash), .72, .5, -.56, body, .06); }
  if (o.band) box(2.04, .16, 1.04, cl(o.band), 0, .1, 0, body, .04);
  let skirt; if (o.kurta) { skirt = new THREE.Group(); body.add(skirt); const s = mesh(new THREE.CylinderGeometry(1.06, 1.42, 1.45, 4, 1, true), X || Object.assign(tm('cloth', o.kurta, .5, 1.5).clone(), { side: 2 }), 0, -.6, 0, skirt); s.geometry = new THREE.CylinderGeometry(1.4, 1.72, 1.4, 4, 1, true).rotateY(PI / 4).scale(1, 1, .56); box(2.46, .1, 1.4, cl(o.band || o.kurta), 0, -1.28, 0, skirt, .04); }
  const neck = new THREE.Group(); neck.position.y = 2; neck.rotation.order = 'YXZ'; body.add(neck); mesh(HEAD, sk, 0, 0, 0, neck);
  const c = document.createElement('canvas'); c.width = 512; c.height = 448; const g = c.getContext('2d'), tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 8;
  const face = new THREE.Mesh(FG, new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: .45, polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false, opacity: o.faceOp ?? 1 })); face.position.y = .58; neck.add(face); face.receiveShadow = true;
  if (o.hair) mesh(hairGeo(o.hair), X || mat(o.hairCol || '#15100e', { roughness: .36 }), 0, 0, 0, neck);
  if (o.shawl) { const s = mesh(new THREE.SphereGeometry(.9, 26, 16, 0, 7, 0, 1.85), Object.assign(tm('cloth', o.shawl, .9, 1.5).clone(), { side: 2 }), 0, .68, -.12, neck); s.rotation.x = -.62; const b = box(1.5, .5, 1.2, cl(o.shawl), 0, .02, -.05, neck, .2); }
  if (o.clip) { const r = roseHead(.16); r.position.set(.52, 1.0, .3); neck.add(r); }
  if (o.topi) { const t = mesh(new THREE.CylinderGeometry(.42, .62, .55, 24), cl(o.topi), .03, 1.42, -.03, neck); t.rotation.z = -.12; }
  const arm = k => { const s = new THREE.Group(); s.position.set(k * 1.5, 1.5, 0); s.rotation.order = 'YZX'; body.add(s); mesh(rb(1, 1.5, 1), o.sleeve === 'skin' ? sk : cl(o.sleeve || o.jacket || o.shirt), 0, -.25, 0, s); mesh(rb(.96, .7, .96), sk, 0, -1.15, 0, s); if (o.cuff) box(1.05, .16, 1.05, cl(o.cuff), 0, -.92, 0, s, .04); const hand = new THREE.Group(); hand.position.y = -1.35; s.add(hand); return { s, hand }; };
  const leg = k => { const s = new THREE.Group(); s.position.set(k * .5, 0, 0); body.add(s); mesh(rb(.98, 2, .98), cl(o.pants, .55), 0, -1, 0, s); box(1.02, .36, 1.06, o.shoes || '#1c1c20', 0, -1.83, .02, s, .08).material = X || pm(o.shoes || '#1c1c20'); return s; };
  const AL = arm(1), AR = arm(-1), LL = leg(1), LR = leg(-1); let key = '';
  if (X) root.traverse(m => { m.castShadow = m.receiveShadow = false; });
  const ch = { root, body, neck, AL, AR, o,
    set(p = {}, f = {}) {
      const P = { x: 0, y: 0, z: 0, ry: 0, rx: 0, rz: 0, by: 0, tp: 0, tr: 0, ty: 0, hp: 0, hy: 0, hr: 0, aL: [0, 0], aR: [0, 0], lL: 0, lR: 0, ...p }; root.visible = true; root.position.set(P.x, P.y, P.z); root.rotation.set(P.rx, P.ry, P.rz);
      body.position.y = 2 + P.by; body.rotation.set(P.tp, P.ty, P.tr); neck.rotation.set(P.hp, P.hy, P.hr); for (const [A, v, k] of [[AL, P.aL, 1], [AR, P.aR, -1]]) A.s.rotation.set(-v[0], -k * (v[2] || 0), k * v[1]); LL.rotation.x = -P.lL - P.tp; LR.rotation.x = -P.lR - P.tp;
      if (skirt) { skirt.visible = Math.abs(P.lL) < .9; skirt.rotation.x = -P.tp; }
      const F = { ...FACE0, ...f }; F.mo = Math.round(F.mo * 6) / 6; F.eo = Math.round(F.eo * 10) / 10; F.tt = F.tear ? Math.round(F.tt * 15) / 15 : 0; F.lx = Math.round(F.lx * 10) / 10; F.by = Math.round(F.by * 8) / 8; F.b = Math.round(F.b * 8) / 8; F.tear = Math.round(F.tear * 12) / 12;
      const K = JSON.stringify(F); if (K !== key) { key = K; drawFace(g, F, o); tx.needsUpdate = true; } return ch;
    },
    hand(s) { root.updateMatrixWorld(true); return (s === 'L' ? AL : AR).hand.getWorldPosition(new THREE.Vector3()); } };
  return ch;
}

// ---------- flowers
const petalG = (() => { const g = new THREE.SphereGeometry(1, 8, 8, -.85, 1.7, .55, 1.35), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y > .45) { const k = (y - .45) * .5; p.setX(i, p.getX(i) * (1 + k)); p.setZ(i, p.getZ(i) * (1 + k)); } } g.translate(0, .3, 0); g.computeVertexNormals(); return g; })();
const petalM = i => { const r = .22 + i * .056, m = new THREE.Matrix4().makeRotationY(i * 2.4).multiply(new THREE.Matrix4().makeRotationX(Math.max(0, i - 4) * .06)); return m.multiply(new THREE.Matrix4().makeScale(r, .62 + .03 * (i % 3) - i * .012, r)); };
export const RED = mat('#c40a24', { roughness: .42, side: 2 });
let RHG; export const roseGeo = () => RHG ||= merge([...Array(14)].map((_, i) => petalG.clone().applyMatrix4(petalM(i))));
export const roseHead = (s, m = RED) => { const o = mesh(roseGeo(), m); o.scale.setScalar(s); return o; };
export function makeRose(sep) { // origin at the grip, head 1.15 up
  const g = new THREE.Group(), stemM = mat('#2f7a2e', { roughness: .6 }); cyl(.045, .05, 1.5, stemM, 0, .35, 0, g, 8); for (const [y, a] of [[.55, 0], [.8, 2.4], [.3, 4.4]]) { const l = mesh(new THREE.SphereGeometry(.2, 10, 6), stemM, Math.sin(a) * .2, y, Math.cos(a) * .2, g); l.scale.set(.6, .12, 1.1); l.rotation.set(.5, a, 0, 'YXZ'); }
  const hd = new THREE.Group(); hd.position.y = 1.08; g.add(hd); ball(.13, stemM, 0, 0, 0, hd, 10); let pet = [], pm_;
  if (sep) { pm_ = RED.clone(); pet = [...Array(14)].map((_, i) => { const o = mesh(petalG, pm_, 0, 0, 0, hd); o.matrixAutoUpdate = false; o.matrix.copy(new THREE.Matrix4().makeScale(.42, .42, .42).multiply(petalM(i))); return o; }); } else hd.add(roseHead(.42));
  return { g, hd, pet, pm: pm_, stemM };
}
const marG = new THREE.IcosahedronGeometry(1, 1);
export function garland(pts, n, r, p) { const cv = new THREE.CatmullRomCurve3(pts.map(q => V(...q))), m = new THREE.InstancedMesh(marG, mat('#fff', { roughness: .8, flatShading: true }), n), M4 = new THREE.Matrix4(), q = new THREE.Quaternion(); for (let i = 0; i < n; i++) { q.setFromEuler(new THREE.Euler(i, i * 2, i * 3)); const s = r * (.85 + rnd(i) * .3); m.setMatrixAt(i, M4.compose(cv.getPointAt(i / (n - 1)), q, V(s, s, s))); m.setColorAt(i, new THREE.Color(['#ff8a00', '#ffb300', '#ff7300'][i % 3])); } m.castShadow = true; m.frustumCulled = false; p?.add(m); return m; }
export function heap(n, rx, rz, h, p, roses) { const m = new THREE.InstancedMesh(roses ? roseGeo() : marG, mat('#fff', { roughness: .7, flatShading: !roses, side: 2 }), n), M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), cs = roses ? ['#c40a24', '#e0506a', '#f4d6dc', '#a30820'] : ['#ff8a00', '#ffb300', '#ffd23f', '#ff5a3c']; for (let i = 0; i < n; i++) { const a = rnd(i) * 6.28, d = Math.sqrt(rnd(i + 31)), s = (roses ? .3 : .17) * (.8 + rnd(i + 7) * .5); q.setFromEuler(new THREE.Euler((rnd(i + 3) - .5) * 1.2, i, (rnd(i + 4) - .5) * 1.2)); m.setMatrixAt(i, M4.compose(V(Math.cos(a) * d * rx, h * (1 - d) + .08, Math.sin(a) * d * rz), q, V(s, s, s))); m.setColorAt(i, new THREE.Color(cs[i % 4])); } m.castShadow = true; m.frustumCulled = false; p?.add(m); return m; }
export function bouquet() { // dome of roses, origin at the grip
  const g = new THREE.Group(), n = 110, m = new THREE.InstancedMesh(roseGeo(), RED, n), M4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0); for (let i = 0; i < n; i++) { const t = Math.acos(1 - (i + .5) / n * .86), a = i * 2.39996, d = V(Math.sin(t) * Math.cos(a), Math.cos(t), Math.sin(t) * Math.sin(a)); q.setFromUnitVectors(up, d); const s = .42 + rnd(i) * .06; m.setMatrixAt(i, M4.compose(V(d.x * 1.75, 1.1 + d.y * 1.25, d.z * 1.75), q, V(s, s, s))); m.setColorAt(i, new THREE.Color(i % 7 === 3 ? '#ffd0d8' : i % 5 === 2 ? '#ff6f86' : '#ff9aa6')); } m.castShadow = true; m.frustumCulled = false; g.add(m);
  ball(1.35, '#6a0c1c', 0, .9, 0, g).scale.y = .85; for (let k = 0; k < 2; k++) { const w = mesh(new THREE.CylinderGeometry(1.8 - k * .1, .32, 2.2, 22, 1, true), mat(k ? '#f7e3d0' : '#fff6ea', { side: 2, roughness: .9 }), 0, -.15, 0, g), p = w.geometry.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 1) p.setY(i, p.getY(i) + (i % 2 ? .25 : -.1)); w.geometry.computeVertexNormals(); w.rotation.y = k * .2; }
  const r = cyl(.62, .5, .35, '#d81b48', 0, -.7, 0, g, 20); for (const k of [-1, 1]) { const b = box(.55, .34, .14, '#d81b48', k * .38, -.68, .62, g, .12); b.rotation.z = k * .4; const c = box(.2, .8, .08, '#d81b48', k * .18, -1.15, .6, g, .03); c.rotation.z = k * .2; } return g;
}
export const softTex = canvasTex(128, 128, g => { const r = g.createRadialGradient(64, 64, 2, 64, 64, 62); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.4, 'rgba(255,255,255,.4)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
export const sprite = (c, add, p) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: softTex, color: c, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); p?.add(s); return s; };

// ---------- town pieces
export function house(p, x, z, ry, o) { // front face at local z=0, facing +z
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; p.add(g); const w = o.w || 12, h = o.h || 13, d = 10, trim = o.trim || '#f2e8d5';
  tb(w, h, d, tm('plaster', o.c), 0, h / 2, -d / 2, g, 6); tb(w + .1, 2.2, d + .1, tm('brick', '#b5573a'), 0, 1.1, -d / 2, g, 5); tb(w + .3, .35, d + .3, tm('plaster', trim), 0, 6.4, -d / 2, g);
  tb(w + .5, .4, d + .5, tm('wood', '#5a3820'), 0, h + .1, -d / 2, g); const rise = 4, sl = Math.hypot(d / 2 + 1.2, rise); for (const k of [-1, 1]) { const r = tb(w + 1.6, .35, sl, tm('tile', o.roof || '#a5492c'), 0, h + rise / 2 + .1, -d / 2 + k * (d / 4 + .5), g, 5); r.rotation.x = k * Math.atan2(rise, d / 2 + 1.2); }
  for (const k of [-1, 1]) { const s = new THREE.Shape([[-d / 2, 0], [d / 2, 0], [0, rise - .2]].map(q => new THREE.Vector2(...q))), t = mesh(new THREE.ShapeGeometry(s), Object.assign(tm('plaster', o.c).clone(), { side: 2 }), k * (w / 2 - .05), h + .2, -d / 2, g); t.rotation.y = PI / 2; }
  const glass = pm2('#6f9fd0'), win = (X, Y) => { tb(2.5, 3.1, .25, tm('wood', trim), X, Y, .08, g); mesh(new THREE.BoxGeometry(2, 2.6, .1), glass, X, Y, .18, g); tb(.12, 2.6, .16, tm('wood', trim), X, Y, .2, g); for (const q of [-.5, .5]) tb(2, .1, .16, tm('wood', trim), X, Y + q, .2, g); for (const k of [-1, 1]) tb(.9, 2.9, .16, tm('wood', o.shut || '#4f7a5a'), X + k * 1.75, Y, .1, g, 1.4); tb(2.9, .25, .7, tm('stone', '#cfc6b8'), X, Y - 1.65, .3, g); if (o.pots) { tb(2.4, .45, .5, tm('wood', '#6b4526'), X, Y - 1.3, .5, g); for (let i = 0; i < 6; i++) ball(.24, ['#e2445c', '#ffb300', '#f48fb1'][i % 3], X - 1 + i * .4, Y - .98, .52, g, 8); } };
  for (let f = 0; f * 6 + 9 < h; f++) for (const X of [-3.4, 3.4]) win(X, 9 + f * 6 - (h < 12 ? .8 : 0)); win(-3.8, 4); win(3.8, 4);
  tb(3.6, 6, .3, tm('wood', trim), 0, 3, .06, g); if (!o.noDoor) { tb(2.8, 5.5, .2, tm('wood', o.door || '#6b3d20'), 0, 2.75, .15, g, 2); ball(.13, '#e8b92c', 1, 2.7, .32, g, 8); } else mesh(new THREE.BoxGeometry(2.9, 5.5, .1), glow('#0b0a0c'), 0, 2.75, .2, g); const aw = tb(4.4, .25, 2, tm('tile', o.roof || '#a5492c'), 0, 6.3, .8, g, 4); aw.rotation.x = .3; return g;
}
const pm2 = c => MT['g' + c] ||= mat(c, { roughness: .08, metalness: .5, emissive: '#24405f', emissiveIntensity: .5 });
export function tree(p, x, z, s = 1, c = '#3f9a2e') { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); p.add(g); cyl(.4, .6, 5, tm('wood', '#5f4026'), 0, 2.5, 0, g, 10); const m = tm('leaf', c, .9, 4); for (const [X, Y, Z, r] of [[0, 7.4, 0, 2.4], [1.5, 6, .5, 1.9], [-1.5, 6.1, -.3, 2], [.2, 5.9, 1.4, 1.8], [0, 6, -1.4, 1.8]]) ball(r, m, X, Y, Z, g); }
export function lamp(p, x, z) { const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g); cyl(.12, .16, 8, '#1b1c20', 0, 4, 0, g, 10); cyl(.3, .4, .6, '#1b1c20', 0, .3, 0, g, 10); mesh(new THREE.CylinderGeometry(.42, .3, .8, 6), glow('#ffe9b0', 1.1), 0, 8.4, 0, g); mesh(new THREE.ConeGeometry(.6, .5, 6), '#1b1c20', 0, 9, 0, g); }
export function bench(p, x, y, z, ry = 0) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; p.add(g); const w = tm('wood', '#b0683a'); for (let i = 0; i < 3; i++) { tb(5, .15, .42, w, 0, 1.75, -.5 + i * .5, g, 3); tb(5, .36, .12, w, 0, 2.4 + i * .5, -.9, g, 3); } for (const k of [-2.1, 2.1]) { tb(.2, 1.7, 1.4, pm('#1b1c20'), k, .85, 0, g); tb(.2, 2, .2, pm('#1b1c20'), k, 2.7, -1, g); } }
export function hills(p, snow = 1) { const gm = tm('grass', '#5f8a45'); for (let i = 0; i < 22; i++) { const a = i / 22 * 6.28, h = mesh(new THREE.SphereGeometry(30, 20, 12), gm, Math.sin(a) * 115, -16 + rnd(i) * 5, Math.cos(a) * 115, p); h.castShadow = false; } if (snow) for (let i = 0; i < 16; i++) { const a = i / 16 * 6.28 + .2, H = 34 + rnd(i) * 22, g = new THREE.ConeGeometry(46, H, 11, 7), q = g.attributes.position; for (let j = 0; j < q.count; j++) { const n = (rnd(j % 12 + i * 5 + (j / 12 | 0) * 3) - .5) * 8; q.setX(j, q.getX(j) + n); q.setZ(j, q.getZ(j) + n); } const col = []; const gg = g.toNonIndexed(); gg.computeVertexNormals(); for (let j = 0; j < gg.attributes.position.count; j++) { const c = new THREE.Color(gg.attributes.position.getY(j) > H * -.02 + rnd(j) * 4 ? '#f4f8ff' : '#6f83a3'); col.push(c.r, c.g, c.b); } gg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); const m = mesh(gg, MT.mt ||= mat('#fff', { vertexColors: true, flatShading: true, roughness: 1, envMapIntensity: .3 }), Math.sin(a) * 175, H / 2 - 6, Math.cos(a) * 165, p); m.castShadow = false; m.userData.keep = 1; } }
export function ground(p, n, c, r = 170, tile = 6, y = -.02) { const g = new THREE.CircleGeometry(r, 40), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * 2 * r / tile, uv.getY(i) * 2 * r / tile); const o = mesh(g, tm(n, c), 0, y, 0, p); o.rotation.x = -PI / 2; o.castShadow = false; return o; }
export function pagoda(p, x, z, s = 1) { const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); p.add(g); tb(10, 1, 10, tm('stone', '#8d8a86'), 0, .5, 0, g); let y = 1; for (const [w, h, r] of [[7, 5, 11], [5, 3.2, 8], [3, 2.6, 5.4]]) { tb(w, h, w, tm('brick', '#a04c30'), 0, y + h / 2, 0, g); tb(w * .3, h * .7, .2, tm('wood', '#4a2a18'), 0, y + h * .38, w / 2 + .05, g, 2); y += h; const c = mesh(new THREE.ConeGeometry(r * .75, 2.6, 4), tm('tile', '#7a3a24'), 0, y + .6, 0, g); c.rotation.y = PI / 4; y += 1; } mesh(new THREE.ConeGeometry(.5, 2.2, 10), mat('#e8b92c', { metalness: .7, roughness: .3 }), 0, y + 1.6, 0, g); }
