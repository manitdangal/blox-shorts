// Real 3D models in a three.js film: library models (houses, trees, rigged people) and your own GLBs from Blender.
// Models live in assets/ (tools/pick_assets.py copies them there and writes assets/index.json).
// Units: the library is in metres (a person is 1.70 m); the film kit is in studs (a kit character is 5 tall),
// so models are scaled by STUD = 5 / 1.7 unless you pass another scale.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';

export const STUD = 5 / 1.7;
const loader = new GLTFLoader(), CACHE = {};
let INDEX = {};

// load every model the film names, before the first frame (await this, then set window.READY)
export async function loadAssets(names) {
  INDEX = await fetch('assets/index.json').then(r => r.json()).catch(() => ({}));
  await Promise.all(names.map(async n => { CACHE[n] = await loader.loadAsync(`assets/${INDEX[n]?.file || n + '.glb'}`); }));
}

function prep(o) { o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material?.map) m.material.map.anisotropy = 8; } }); return o; }

// a static model (house, tree, bench, a prop you exported from Blender): returns its root group.
// h = wanted height in metres (library models come in many sizes: a house h: 8, a tree h: 7, a bench h: 1); else scale.
export function place(parent, name, { x = 0, z = 0, y = 0, ry = 0, h, scale = 1 } = {}) {
  const g = CACHE[name]; if (!g) throw new Error(`asset "${name}" was not loaded (add it to loadAssets)`);
  const o = prep(g.scene.clone(true)), size = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
  o.scale.setScalar(STUD * (h ? h / Math.max(size.y, 1e-3) : scale)); o.position.set(x, y, z); o.rotation.y = ry; parent.add(o); return o;
}

// a rigged library character with its animations (Idle, Walk, Run) and face shape keys (happy sad shocked angry blink).
// Everything is set from t, so every frame stays a pure function of t (needed for parallel rendering).
export function actor(parent, name, scale = 1) {
  const g = CACHE[name]; if (!g) throw new Error(`asset "${name}" was not loaded`);
  const root = prep(skClone(g.scene)); root.scale.setScalar(STUD * scale); parent.add(root);
  const mixer = new THREE.AnimationMixer(root), clips = Object.fromEntries(g.animations.map(c => [c.name, c]));
  const faces = []; root.traverse(m => { if (m.morphTargetDictionary) faces.push(m); });
  let act = null;
  const a = {
    root, clips: Object.keys(clips),
    // pose for film time t: anim = 'Idle' | 'Walk' | 'Run' | a clip from Blender; face = { happy: 1, blink: .5 }
    set({ x = 0, z = 0, y = 0, ry = 0, anim = 'Idle', t = 0, speed = 1, face = {} } = {}) {
      root.visible = true; root.position.set(x, y, z); root.rotation.y = ry;
      const c = clips[anim] || clips.Idle || Object.values(clips)[0];
      if (c) { if (!act || act.getClip() !== c) { mixer.stopAllAction(); act = mixer.clipAction(c); act.play(); } mixer.setTime((t * speed) % c.duration); }
      for (const m of faces) for (const [k, i] of Object.entries(m.morphTargetDictionary)) m.morphTargetInfluences[i] = face[k] || 0;
      return a;
    },
    hide() { root.visible = false; return a; },
  };
  return a;
}
