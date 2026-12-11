// Blox Shorts MIXED film: the three.js engine + real 3D models from the asset library or Blender (src/assets.js). window.renderOut(t) draws second t on #c (1080x1920) and must be a pure function of t.
// Top part = the engine (renderer, sky + light looks, camera, captions, 2D overlays, acting helpers). Edit the STORY part below it.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import * as K from './kit.js';
import { DUR, CAPS, ENV } from './timing.js';
const { rnd, mat, glow, tm, mesh, tb, box, cyl, ball, plane, canvasTex, sprite, PI } = K;
const W = 1080, H = 1920, cv = document.getElementById('c'), g = cv.getContext('2d');
const glc = document.createElement('canvas'); glc.width = W; glc.height = H;
const R = new THREE.WebGLRenderer({ canvas: glc, antialias: false, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(55, W / H, .1, 400); scene.add(cam);
const sun = new THREE.DirectionalLight('#fff', 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0004; sun.shadow.normalBias = .05; sun.shadow.radius = 4; scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight('#fff', '#555', 1); scene.add(hemi);
const rim = new THREE.DirectionalLight('#fff', 0); scene.add(rim, rim.target); const pt = new THREE.PointLight('#fff', 0, 30, 1.4); scene.add(pt); const fill = new THREE.DirectionalLight('#fff4e8', .8); scene.add(fill, fill.target);
const comp = new EffectComposer(R, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), .3, .6, .9); comp.addPass(new RenderPass(scene, cam)); comp.addPass(bloom); comp.addPass(new OutputPass());

// ---------- maths
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, u) => a + (b - a) * u, st = (a, b, x) => cl((x - a) / (b - a)), ss = (a, b, x) => { const u = st(a, b, x); return u * u * (3 - 2 * u); };
const eo = u => 1 - (1 - u) ** 3, eio = u => u < .5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2, S = Math.sin, C = Math.cos, v3 = (a, b, u) => a.map((x, i) => mix(x, b[i], u));
const env = t => ENV[cl(Math.round(t * 30), 0, ENV.length - 1)];

// ---------- sky + light looks
const skyU = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sc: { value: new THREE.Color() }, sd: { value: new THREE.Vector3(0, 1, 0) }, cl: { value: .5 }, cc: { value: new THREE.Color('#fff') }, tm: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: skyU, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d;uniform vec3 top,hor,sc,sd,cc;uniform float cl,tm;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float F(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.1+7.3;a*=.5;}return s;}
  void main(){vec3 q=normalize(d);float y=max(q.y,0.);vec3 c=mix(hor,top,pow(y,.5));float s=max(dot(q,normalize(sd)),0.);c+=sc*(pow(s,400.)*3.+pow(s,24.)*.5+pow(s,5.)*.22);vec2 p=q.xz/(q.y+.22)*1.4+vec2(tm*.012,0.);float k=smoothstep(.48,.78,F(p))*cl*smoothstep(.02,.22,q.y);c=mix(c,cc*(.75+.35*F(p*2.3)),k);gl_FragColor=vec4(c,1.);}` })); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
const LOOK = { // top, horizon, sun colour, intensity, direction, clouds, cloud colour, hemi, env, exposure
  morn: ['#2c7fe0', '#ffdcae', '#ffc37a', 3.4, [14, 14, 16], .9, '#fff4e6', .75, .55, 1.0], day: ['#1e6fdc', '#bfe2ff', '#fff0d2', 3.4, [10, 20, 14], .9, '#ffffff', .8, .55, 1.0],
  warm: ['#e59a6a', '#ffe0ae', '#ffcf90', 3.2, [10, 13, 14], .7, '#fff0d8', .9, .6, 1.08], gray: ['#59636f', '#b9bfc6', '#dce4ee', 1.3, [6, 20, 10], 1, '#8e969f', .9, .6, .88], cold: ['#4a5664', '#a3adb8', '#cfdcf0', 1.5, [12, 16, 12], 1, '#7d8792', .8, .55, .85],
  dusk: ['#1a1f52', '#ff8a52', '#ff8a4a', 2.6, [-10, 9, -20], .85, '#d0607a', .5, .45, 1.0], room: ['#4a8fe0', '#cfe6ff', '#ffe6c2', 2.4, [-6, 14, 12], .6, '#fff', 1.0, .45, .95], hosp: ['#8fb0c8', '#d8e8f2', '#dff0ff', 1.7, [5, 14, 8], .3, '#fff', 1.0, .5, .82] };
const envS = new THREE.Scene(); const pmrem = new THREE.PMREMGenerator(R), ENVS = {}; let cur;
const setSky = l => { skyU.top.value.set(l[0]); skyU.hor.value.set(l[1]); skyU.sc.value.set(l[2]); skyU.sd.value.set(...l[4]); skyU.cl.value = l[5]; skyU.cc.value.set(l[6]); };
for (const [k, l] of Object.entries(LOOK)) { setSky(l); const s2 = new THREE.Mesh(sky.geometry, sky.material); s2.scale.setScalar(.3); envS.clear(); envS.add(s2); const f = new THREE.Mesh(new THREE.CircleGeometry(80, 20), new THREE.MeshBasicMaterial({ color: new THREE.Color(l[1]).multiplyScalar(.35) })); f.rotation.x = -PI / 2; f.position.y = -6; envS.add(f); R.toneMapping = THREE.NoToneMapping; ENVS[k] = pmrem.fromScene(envS, 0, .1, 200).texture; R.toneMapping = THREE.ACESFilmicToneMapping; }
function light(n, tgt = [0, 0, 0], ext = 16, o = {}) {
  const l = LOOK[n]; setSky(l); sky.visible = true; scene.environment = ENVS[n]; scene.environmentIntensity = l[8]; sun.color.set(l[2]); sun.intensity = o.sun ?? l[3]; const d = new THREE.Vector3(...(o.dir || l[4])).normalize().multiplyScalar(45); sun.target.position.set(...tgt); sun.position.copy(sun.target.position).add(d); const s = sun.shadow.camera; s.left = s.bottom = -ext; s.right = s.top = ext; s.near = 1; s.far = 110; s.updateProjectionMatrix();
  hemi.color.set(l[0]).lerp(new THREE.Color('#fff'), .5); hemi.groundColor.set(l[1]).multiplyScalar(.4); hemi.intensity = l[7]; R.toneMappingExposure = (o.exp ?? l[9]) * 1.22; fill.intensity = o.fill ?? .9; scene.fog = new THREE.Fog(l[1], 50, 330); rim.intensity = 0; pt.intensity = 0; bloom.strength = o.bloom ?? .28;
}
const ptl = (c, i, x, y, z) => { pt.color.set(c); pt.intensity = i; pt.position.set(x, y, z); }, rimL = (c, i, d, t) => { rim.color.set(c); rim.intensity = i; rim.target.position.set(...t); rim.position.set(t[0] + d[0], t[1] + d[1], t[2] + d[2]); };
let T_ = 0; const look = (a, b, f = 50, hh = 1) => { cam.position.set(a[0] + S(T_ * 1.1) * .03 * hh, a[1] + S(T_ * 1.37 + 1) * .03 * hh, a[2]); cam.fov = f; cam.lookAt(b[0] + S(T_ * .9 + 2) * .03 * hh, b[1] + S(T_ * 1.2) * .025 * hh, b[2]); cam.updateProjectionMatrix(); fill.position.set(a[0], a[1] + 1.5, a[2]); fill.target.position.set(...b); };

let shake = 0; const lk = (a, b, f, hh = 1) => look(a.map((x, i) => x + (shake ? S(T_ * (53 + i * 7) + i * 2) * shake * (i === 1 ? .6 : 1) : 0)), b, f, hh);
const blink = t => ((t + .7) % 2.9) < .11 ? .1 : 1;
// ---------- particles + 2D helpers (from Maya ko phool)
const PN = 140, petals = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 8, 6, 0, 1.8, .7, 1.4), mat('#fff', { side: 2, roughness: .6 }), PN); petals.frustumCulled = false; scene.add(petals); const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EU = new THREE.Euler(), VV = new THREE.Vector3(), SV = new THREE.Vector3(); let pn = 0;
const petal = (x, y, z, s, a, c) => { if (pn >= PN) return; QQ.setFromEuler(EU.set(a, a * 1.7, a * .6)); petals.setMatrixAt(pn, M4.compose(VV.set(x, y, z), QQ, SV.set(s, s, s))); petals.setColorAt(pn++, new THREE.Color(c)); };
const drift = (t, n, c, b, up = -1) => { for (let i = 0; i < n; i++) { const u = (t * (.12 + rnd(i) * .1) + rnd(i + 9)) % 1, y = up < 0 ? 1 - u : u; petal(mix(b[0], b[3], rnd(i + 2)) + S(t * .8 + i) * .9, mix(b[1], b[4], y), mix(b[2], b[5], rnd(i + 4)), .12 + rnd(i) * .08, t * (1 + rnd(i)) * 2 + i, c[i % c.length]); } };
let post = []; const ov = f => post.push(f), tint = c => ov(() => { g.fillStyle = c; g.fillRect(0, 0, W, H); });
const vig = (a, c = '0,0,0') => ov(() => { const r = g.createRadialGradient(W / 2, H * .46, 420, W / 2, H * .46, 1200); r.addColorStop(0, `rgba(${c},0)`); r.addColorStop(1, `rgba(${c},${a})`); g.fillStyle = r; g.fillRect(0, 0, W, H); });
const flash = (u, c = '255,250,240') => u >= 0 && u < 1 && tint(`rgba(${c},${(1 - u) ** 2 * .8})`); let desat = 0;
const scr = v => { cam.updateMatrixWorld(); const p = v.clone().project(cam); return [(p.x + 1) / 2 * W, (1 - p.y) / 2 * H]; };
const emo = (s, x, y, sz, a = 1, r = 0) => ov(() => { g.globalAlpha = a; g.translate(x, y); g.rotate(r); g.font = `${Math.max(1, sz)}px "Segoe UI Emoji"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, 0); });
const bubble = (txt, x, y, u) => ov(() => { const s = eo(cl(u * 4)); g.translate(x, y); g.scale(s, s); g.font = 'bold 66px Arial, "Segoe UI Emoji"'; const w = g.measureText(txt).width + 80; g.fillStyle = '#fff'; g.strokeStyle = '#111'; g.lineWidth = 8; g.beginPath(); g.roundRect(-w / 2, -70, w, 140, 60); g.fill(); g.stroke(); g.beginPath(); g.moveTo(-40, 64); g.lineTo(-110, 150); g.lineTo(10, 64); g.fill(); g.stroke(); g.fillRect(-48, 50, 64, 20); g.fillStyle = '#e8305a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 2); });
const heartPath = (k, s) => { k.beginPath(); k.moveTo(0, s * .35); k.bezierCurveTo(-s * .9, -s * .25, -s * .45, -s * .95, 0, -s * .45); k.bezierCurveTo(s * .45, -s * .95, s * .9, -s * .25, 0, s * .35); };
const brokenHeart = (x, y, s, u) => ov(() => { g.translate(x, y); const sp = eo(cl(u * 2)) * 70, sc = .6 + .4 * eo(cl(u * 6)); g.scale(sc, sc); const crack = [[0, -s * .45], [-s * .1, -s * .2], [s * .1, 0], [-s * .06, s * .18], [0, s * .35]];
  for (const side of [-1, 1]) { g.save(); g.translate(side * sp, sp * .3); g.rotate(side * sp / 400); g.beginPath(); g.moveTo(side * s * 2, -s * 2); crack.forEach(p => g.lineTo(p[0], p[1])); g.lineTo(side * s * 2, s * 2); g.closePath(); g.clip(); heartPath(g, s); g.fillStyle = '#e0203f'; g.fill(); g.lineWidth = 12; g.strokeStyle = '#5a0010'; g.stroke(); g.restore(); } });
const ring = (x, y, rx, ry, u) => u > 0 && ov(() => { g.strokeStyle = '#ff2030'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.ellipse(x, y, rx, ry, -.1, -PI / 2, -PI / 2 + PI * 2.1 * eo(cl(u))); g.stroke(); });
function caption(t) { let i = -1; for (let k = 0; k < CAPS.length; k++) if (CAPS[k][1] <= t) i = k; for (const k of [i]) { const c = CAPS[k]; if (!c) continue; const a = st(0, .07, t - c[1]) * (1 - st(0, .09, t - c[2])); if (a <= 0) continue; g.save(); g.globalAlpha = a; g.translate(W / 2, 1402); const s = 1 + .12 * (1 - eo(st(0, .16, t - c[1]))); g.scale(s, s); const key = c[3], tx = c[0].replace(/"/g, ''); g.font = `bold ${key ? 92 : 84}px Arial, "Segoe UI Emoji"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 14; g.shadowOffsetY = 5; g.lineWidth = 17; g.strokeStyle = '#000'; g.strokeText(tx, 0, 0); g.shadowColor = 'transparent'; g.fillStyle = key ? '#ffd23f' : '#fff'; g.fillText(tx, 0, 0); g.restore(); } }

// ---------- acting helpers
const walk = (t, sp = 9, a = .7) => ({ lL: S(t * sp) * a, lR: -S(t * sp) * a, aL: [-S(t * sp) * a, .06], aR: [S(t * sp) * a, .06], by: -Math.abs(C(t * sp)) * .08 });
const talk = t => env(t);
// hold a prop in a hand: held(prop, char, 'L'|'R', offset [x,y,z], rotation [x,y,z])
const held = (o, ch, s, off = [0, 0, 0], rot = [0, 0, 0]) => { const h = ch.hand(s), ry = ch.root.rotation.y; o.visible = true; o.position.copy(h).add(new THREE.Vector3(off[0] * C(ry) + off[2] * S(ry), off[1], -off[0] * S(ry) + off[2] * C(ry))); o.rotation.set(rot[0], ry + rot[1], rot[2], 'YXZ'); };

// ================= STORY (replace everything from here to the end for a new film) =================
// Demo: "In this town, your shoes light up when you tell the truth." Houses, trees and the walking student are library models.
import { loadAssets, place, actor } from './assets.js';
await loadAssets(['mint-cartoon-suburban-house', 'mint-cartoon-shop-building', 'mint-cartoon-oak-tree', 'mint-cartoon-pine-tree', 'student-in-a-hoodie-7c8223']);
const blinkT = t => ((t + .7) % 2.9) < .11 ? .1 : 1;

// ---------- cast (K.makeChar: skin, shirt, sleeve, jacket, trim, kurta, band, cuff, pants, shoes, hair, hairCol, topi, mustache, lash, iris, shawl ...)
const CAST = [], mk = o => { const c = K.makeChar(o); CAST.push(c); scene.add(c.root); return c; };
const me = mk({ skin: '#d9a37a', shirt: '#d9a035', sleeve: '#d9a035', pants: '#6f8299', shoes: '#f2f2f2', hair: 'short', hairCol: '#4a2c1a' });
const friend = mk({ skin: '#b87850', shirt: '#2f9e48', sleeve: 'skin', pants: '#24306a', shoes: '#f2f2f2', hair: 'short', hairCol: '#121216' });
const town = [0, 1, 2, 3].map(i => mk({ skin: ['#d19a6c', '#e0b088', '#b5784c', '#f0c9a0'][i], shirt: ['#7b3fa0', '#e8b92c', '#1f9e89', '#d3432f'][i], pants: '#2c3440', shoes: '#f2f2f2', hair: i % 2 ? 'bun' : 'short', hairCol: '#24140e', lash: i % 2 }));
// glowing shoes: a bright sole under each foot, shown when someone tells the truth
const PROPS = [];
const glowShoes = c => { const m = glow('#7fffd4', 2.4); const s = [-1, 1].map(k => { const o = mesh(new THREE.BoxGeometry(1.1, .18, 1.14), m, k * .5, .09, .02, c.root); o.visible = false; return o; }); PROPS.push(...s); return on => s.forEach(o => o.visible = on); };
const meGlow = glowShoes(me), friendGlow = glowShoes(friend), townGlow = town.map(glowShoes);

// ---------- sets (K.ground, K.hills, K.house, K.tree, K.lamp, K.bench, tb/box/cyl/ball with tm('cobble'|'brick'|'wood'|'grass'|...))
const sets = {}, addSet = n => { const o = new THREE.Group(); sets[n] = o; scene.add(o); return o; };
const park = addSet('park');
{ K.ground(park, 'grass', '#5fa83a'); K.hills(park); tb(90, .1, 4.5, tm('cobble', '#c9c0b2'), 0, -.04, 1.5, park, 5);
  place(park, 'mint-cartoon-suburban-house', { x: -15, z: -16, ry: .3, h: 4 }); place(park, 'mint-cartoon-shop-building', { x: 3, z: -18, h: 4.5 }); place(park, 'mint-cartoon-suburban-house', { x: 19, z: -15, ry: -.4, h: 4 });
  for (const [n, x, z, h] of [['mint-cartoon-oak-tree', -25, -5, 3.2], ['mint-cartoon-pine-tree', -8, -7, 3], ['mint-cartoon-oak-tree', 11, -7, 3.4], ['mint-cartoon-pine-tree', 26, -4, 3.3]]) place(park, n, { x, z, h, ry: x });
  K.lamp(park, -5, -1.2); K.lamp(park, 8, -1.2); K.bench(park, 4, 0, -2.5); }
// a rigged library character (animations Idle/Walk/Run, face keys happy/sad/shocked/angry/blink)
const student = actor(scene, 'student-in-a-hoodie-7c8223', 1.6 / 1.7); PROPS.push(student.root);

// ---------- shots: [t0, t1, set, draw(l = seconds into shot, u = 0..1 through shot, t = film time), name]
const SHOTS = [
  [0, 2.6, 'park', (l, u, t) => { light('day', [0, 0, 0], 22); town.forEach((c, i) => { c.set({ x: -9 + i * 6, z: -1 + (i % 2) * 2, ry: .2 * (i - 1.5), ...walk(t + i, 8, .5) }, { m: 'smile', eo: blinkT(t + i) }); townGlow[i](true); }); me.set({ x: 0, z: 3, ry: 0 }, { m: 'smile', eo: blinkT(t) }); student.set({ x: mix(-7, 1, u), z: -2.5, ry: PI / 2, anim: 'Walk', t, face: { happy: 1 } }); lk(v3([0, 30, 40], [0, 6, 18], eo(u)), [0, 2.5, 0], 50); }, 'the town'],
  [2.6, 5.2, 'park', (l, u, t) => { light('day', [0, 0, 2], 14); friend.set({ x: 0, z: 2, ry: .15, aR: [1.2, -.3] }, { m: 'o', mo: talk(t), eo: blinkT(t) }); friendGlow(false); lk([1.5, 4.6, 15 - u], [0, 3.6, 2], 40); }, 'friend lies'],
  [5.2, 8, 'park', (l, u, t) => { light('warm', [0, 0, 2], 14); const g = l > .6; me.set({ x: -2.7, z: 2, ry: .35 }, { m: g ? 'grin' : 'o', mo: talk(t), eo: blinkT(t), blush: g ? .5 : 0 }); meGlow(g); friend.set({ x: 2.7, z: 2, ry: -.45, aL: [.4, .1] }, { m: g ? 'o' : 'smile', wide: g ? 1 : 0, eo: blinkT(t + 1) }); student.set({ x: 0, z: -3.5, ry: 0, anim: 'Idle', t, face: { shocked: g ? 1 : 0, happy: g ? 0 : .6 } }); if (g) emo('😳', 760, 520, 120, cl((l - .6) * 4)); lk([0, 4, 19], [0, 3, 2], 40); }, 'my shoes glow'],
];

// ================= frame (keep) =================
window.VH_SCENES = SHOTS.map((s, i) => ({ name: `${i + 1} ${s[4]}`, t0: s[0], t1: Math.min(s[1], DUR) }));
window.renderOut = t => {
  t = cl(t, 0, DUR - .001); T_ = t; const s = SHOTS.find(q => t < q[1]) || SHOTS.at(-1); post = []; pn = 0; desat = 0; shake = 0;
  for (const [k, o] of Object.entries(sets)) o.visible = k === s[2]; CAST.forEach(c => c.root.visible = false); PROPS.forEach(p => p.visible = false); skyU.tm.value = t * 4;
  const l = t - s[0]; s[3](l, l / (Math.min(s[1], DUR) - s[0]), t);
  petals.count = pn; petals.visible = pn > 0; petals.instanceMatrix.needsUpdate = true; if (petals.instanceColor) petals.instanceColor.needsUpdate = true;
  comp.render(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; if (desat) g.filter = `saturate(${1 - desat})`; g.drawImage(glc, 0, 0); g.filter = 'none'; post.forEach(f => { g.save(); f(); g.restore(); }); caption(t);
};
window.renderOut(0); window.READY = true;
// open index.html?t=3 to see one frame, index.html?play to play with sound (needs a local server: npm run preview)
{ const q = new URLSearchParams(location.search);
  if (q.has('t')) window.renderOut(+q.get('t'));
  if (q.has('play')) { const a = new Audio('audio/mix.wav'); let t0 = performance.now(); a.play().catch(() => {}); const loop = () => { const t = a.duration ? a.currentTime : (performance.now() - t0) / 1000 % DUR; window.renderOut(t % DUR); requestAnimationFrame(loop); }; loop(); } }
