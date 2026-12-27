// The shelf: every game in boxes/games.json as a real box that can be picked up, turned and put back.
// All measures are in inches. Nothing is drawn while nothing moves.
import * as T from "./vendor/three.js";

const W = 8, H = 10, D = 2;                      // a big box, as they were
const SIDES = ["right", "left", "top", "bottom", "front", "back"];
const FACE = { right: [D, H], left: [D, H], top: [W, D], bottom: [W, D], front: [W, H], back: [W, H] };

const stage = document.querySelector(".stage"), canvas = stage.querySelector("canvas");
const card = stage.querySelector(".held"), picks = stage.querySelector(".picks");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const ease = (t) => t < .5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2;
let seed = 5;
const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };

const loads = [], loader = new T.TextureLoader(), fetched = (url) => { const p = loader.loadAsync(url); loads.push(p); return p; };
const boards = fetched("img/shelf-wood.webp"), lettering = document.fonts.load('700 62px "Archivo Narrow"').catch(() => {});
const games = await (await fetch("boxes/games.json")).json();
const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFShadowMap;
const scene = new T.Scene(), camera = new T.PerspectiveCamera(26, 1, 1, 400);
scene.background = new T.Color("#050308");
scene.add(camera);

/* ---------- Light ---------- */
{ // What the varnish reflects: a dark room with long shop lamps in it.
  const room = new T.Scene(), glow = (color, power, w, h, at) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(color).multiplyScalar(power), side: T.DoubleSide }));
    m.position.set(...at); m.lookAt(0, 0, 0); room.add(m);
  };
  room.background = new T.Color("#17121c");
  glow("#ffe2b8", 9, 9, 1.2, [0, 7, 5]); glow("#ffe2b8", 5, 9, .8, [0, 8, -2]);
  glow("#9db4ff", 1.5, 1.2, 7, [-9, 1, 2]); glow("#ffc27a", 1.3, 1.2, 6, [9, 0, 2]); glow("#5a4468", 1, 14, 5, [0, -7, 3]);
  const pmrem = new T.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(room, .035).texture;
  scene.environmentIntensity = .68;
  pmrem.dispose();
}
const key = new T.SpotLight("#ffe0b5", 9000, 0, .62, .75, 2);
key.castShadow = true; key.shadow.autoUpdate = false;
key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -.0004; key.shadow.normalBias = .04;
const fill = new T.DirectionalLight("#8fa6ff", .1), hand = new T.DirectionalLight("#fff1dc", 0);
scene.add(key, key.target, fill); camera.add(hand); hand.position.set(-16, 17, 2); hand.target.position.set(0, 0, -30); camera.add(hand.target);

/* ---------- Materials ---------- */
const sharp = Math.min(8, renderer.capabilities.getMaxAnisotropy());
const picture = (url, onload) => { let t; loads.push(new Promise((ok) => { t = loader.load(url, () => { ok(); onload?.(); wake(); }, undefined, ok); })); t.colorSpace = T.SRGBColorSpace; t.anisotropy = sharp; return t; };
const painted = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.anisotropy = sharp; return t; };

// Soft random blotches, used for wear, for uneven gloss and for the grain of the board.
const noise = painted(256, 256, (g, w, h) => {
  const im = g.createImageData(w, h), sum = new Float32Array(w * h);
  for (let step = 64, amp = .5; step >= 1; step /= 2, amp *= .62) {
    const n = w / step, grid = Float32Array.from({ length: n * n }, () => rnd());
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const fx = x / step, fy = y / step, x0 = fx | 0, y0 = fy | 0, s = (v) => v * v * (3 - 2 * v), u = s(fx - x0), v = s(fy - y0);
      const at = (i, j) => grid[((j + n) % n) * n + (i + n) % n];
      sum[y * w + x] += amp * ((at(x0, y0) * (1 - u) + at(x0 + 1, y0) * u) * (1 - v) + (at(x0, y0 + 1) * (1 - u) + at(x0 + 1, y0 + 1) * u) * v);
    }
  }
  let lo = 9, hi = -9; for (const v of sum) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  sum.forEach((v, i) => { const k = 255 * (v - lo) / (hi - lo); im.data.set([k, k, k, 255], i * 4); });
  g.putImageData(im, 0, 0);
});
noise.wrapS = noise.wrapT = T.RepeatWrapping;

/** Printed, varnished card. The ink is rubbed off along the folds and corners, differently on every box. */
function print(side, map, paper, wear) {
  const m = new T.MeshPhysicalMaterial({ ...(map && { map }), color: map ? "#fff" : paper, roughness: .5, specularIntensity: .7, clearcoat: .32, clearcoatRoughness: .22, bumpMap: noise, bumpScale: .22, envMapIntensity: 1 });
  const face = new T.Vector2(...FACE[side]);
  m.bumpMap = noise.clone(); m.bumpMap.needsUpdate = true; m.bumpMap.repeat.set(face.x * .9, face.y * .9);
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { uNoise: { value: noise }, uFace: { value: face }, uWear: { value: wear }, uFlap: { value: side === "top" || side === "bottom" ? 1 : 0 } });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vFace;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvFace = uv;");
    s.fragmentShader = s.fragmentShader
      .replace("#include <common>", "#include <common>\nvarying vec2 vFace; uniform sampler2D uNoise; uniform vec2 uFace; uniform vec3 uWear; uniform float uFlap;")
      .replace("#include <map_fragment>", `#include <map_fragment>
        vec2 inch = vFace * uFace, rim = min(inch, uFace - inch);
        float big = texture2D(uNoise, inch * .13 + uWear.xy).r, fine = texture2D(uNoise, inch * .9 + uWear.yx).r;
        float fold = 1. - smoothstep(.0, .045 + .10 * big * big, min(rim.x, rim.y) + (fine - .5) * .05);
        float worn = fold * smoothstep(.50, .80, big * .62 + fine * .38);
        worn = max(worn, (1. - smoothstep(.02, .17, length(rim) + (fine - .5) * .14)) * .9);
        float scuff = smoothstep(.80, .97, texture2D(uNoise, vec2(inch.x * .05 + inch.y * .04, inch.y * .8 - inch.x * .5) + uWear.yx).r) * smoothstep(.45, .8, big);
        worn = clamp(worn * uWear.z, 0., 1.);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .56, .47) * (.75 + .4 * fine), worn * .82);
        diffuseColor.rgb += scuff * .007;
        diffuseColor.rgb *= 1. - .75 * uFlap * (1. - smoothstep(.012, .035, abs(rim.y - .07))) * step(inch.y, uFace.y * .5);`)
      .replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + (big - .5) * .22 + worn * .5 + scuff * .25, .08, 1.);")
      .replace("#include <lights_physical_fragment>", "#include <lights_physical_fragment>\nmaterial.clearcoat *= 1. - worn;");
  };
  return m;
}

/** A folded card box: rounded edges, panels that give a little and corners that have been knocked. */
function carton(give, knocks) {
  const half = [W / 2, H / 2, D / 2], r = .06, pos = [], nor = [], uv = [], idx = [], geo = new T.BufferGeometry();
  const ticks = (h) => { const edge = [0, .12, .35, .65, 1].map((k) => -h + r * k), mid = []; for (let i = 1; i < 12; i++) mid.push((-h + r) + (2 * h - 2 * r) * i / 12); return [...edge, ...mid, ...edge.map((v) => -v).reverse()]; };
  const dents = Array.from({ length: knocks }, () => ({ at: new T.Vector3(...half.map((h) => h * Math.sign(rnd(-1, 1)))), size: rnd(.35, .7), depth: rnd(.05, .11) }));
  // side: the axis it faces, which way, then the axes and directions of its u and v
  [[0, 1, 2, -1, 1, 1], [0, -1, 2, 1, 1, 1], [1, 1, 0, 1, 2, -1], [1, -1, 0, 1, 2, 1], [2, 1, 0, 1, 1, 1], [2, -1, 0, -1, 1, 1]].forEach(([n, s, a, sa, b, sb], side) => {
    const us = ticks(half[a]), vs = ticks(half[b]), first = pos.length / 3, start = idx.length;
    for (const v of vs) for (const u of us) {
      const p = [0, 0, 0]; p[n] = s * half[n]; p[a] = sa * u; p[b] = sb * v;
      const inner = p.map((c, i) => clamp(c, -half[i] + r, half[i] - r)), q = new T.Vector3(...p), c = new T.Vector3(...inner), normal = q.clone().sub(c).normalize();
      q.copy(c).addScaledVector(normal, r);
      const fu = Math.PI * u / half[a] / 2, fv = Math.PI * v / half[b] / 2, big = Math.min(half[a], half[b]) / 4 * give;
      q.setComponent(n, q.getComponent(n) - s * big * Math.cos(fu) * Math.cos(fv));
      const lean = new T.Vector3(); lean.setComponent(a, -sa * big * Math.sin(fu) * Math.cos(fv) * Math.PI / half[a] / 2); lean.setComponent(b, -sb * big * Math.cos(fu) * Math.sin(fv) * Math.PI / half[b] / 2);
      normal.add(lean).normalize();
      for (const d of dents) { const k = Math.exp(-((q.distanceTo(d.at) / d.size) ** 2) * 3); q.addScaledVector(d.at.clone().normalize(), -d.depth * k); }
      pos.push(...q); nor.push(...normal); uv.push((u + half[a]) / half[a] / 2, (v + half[b]) / half[b] / 2);
    }
    for (let j = 0; j < vs.length - 1; j++) for (let i = 0; i < us.length - 1; i++) { const k = first + j * us.length + i; idx.push(k, k + 1, k + us.length + 1, k, k + us.length + 1, k + us.length); }
    geo.addGroup(start, idx.length - start, side);
  });
  geo.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); geo.setAttribute("normal", new T.Float32BufferAttribute(nor, 3)); geo.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
  return geo;
}
const cartons = [carton(.035, 2), carton(.05, 3), carton(.02, 1), carton(.045, 2)];

for (const g of games) {
  g.faces = {};
  for (const s of ["front", "left", "right", "top"]) g.faces[s] = picture(`boxes/${g.slug}/${s}-small.webp`);
}

/* ---------- The furniture ---------- */
const wood = await boards, grain = wood.clone(); grain.needsUpdate = true;

wood.colorSpace = T.SRGBColorSpace;
for (const t of [wood, grain]) { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = sharp; }
const oak = (w, h, tint, rough = .5) => {
  const map = wood.clone(), bump = grain.clone();
  for (const t of [map, bump]) { t.repeat.set(w / 26, h / 26); t.offset.set(rnd(), rnd()); t.needsUpdate = true; }
  return new T.MeshPhysicalMaterial({ map, bumpMap: bump, bumpScale: 1.2, color: tint, roughness: rough, clearcoat: rough < .5 ? .2 : 0, clearcoatRoughness: .4 });
};
const shade = (draw) => { const t = painted(128, 128, draw); return new T.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, color: "#000", toneMapped: false }); };
const fade = shade((g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, "#ffff"); l.addColorStop(.35, "#fff8"); l.addColorStop(1, "#fff0"); g.fillStyle = l; g.fillRect(0, 0, w, h); });
const under = shade((g, w, h) => { g.filter = "blur(9px)"; g.fillStyle = "#fff"; g.fillRect(24, 24, w - 48, h - 48); g.fillRect(28, 28, w - 56, h - 56); });
fade.opacity = .85; under.opacity = .8;
const warm = new T.MeshBasicMaterial({ map: fade.map, transparent: true, depthWrite: false, blending: T.AdditiveBlending, color: "#5a3115" });

const world = new T.Group(); scene.add(world);
const boxes = [], targets = [];

function makeBox(game, i, at, turn, main) {
  const { front, left, right, top, bottom } = game.faces, wear = new T.Vector3(rnd(), rnd(), main ? .85 : 1);
  const maps = { front, left, right, top, bottom, back: game.faces.back };
  const mesh = new T.Mesh(cartons[i % cartons.length], SIDES.map((s) => print(s, maps[s], game.box.paper, wear)));
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.position.copy(at); mesh.rotation.y = turn;
  world.add(mesh); targets.push(mesh);
  const box = { mesh, game, main, home: at.clone(), stand: mesh.quaternion.clone(), t: 0, lift: 0 };
  mesh.userData.box = box; boxes.push(box);
  const s = new T.Mesh(new T.PlaneGeometry(1, 1), under); s.rotation.set(-Math.PI / 2, 0, turn); s.scale.set(W * 1.32, D * 2.1, 1); s.position.set(at.x, at.y - H / 2 + .012, at.z);
  s.renderOrder = 1; world.add(s); box.under = s;
  return box;
}

/** The full-size sides, the back and the underside are fetched when somebody first reaches for the box. */
function complete(game) {
  if (game.whole) return; game.whole = true;
  for (const s of SIDES) {
    const t = picture(`boxes/${game.slug}/${s}.webp`, () => {
      game.faces[s] = t; for (const b of boxes) if (b.game === game) { const m = b.mesh.material[SIDES.indexOf(s)]; m.map = t; m.color.set("#fff"); m.needsUpdate = true; }
    });
  }
}

const LAMP = 8;
const ROW = 14.6, DEEP = 11, FRONT = 4.6;        // from board to board, front to back, and how far the board reaches past the boxes
let layout = "", mid = new T.Vector3(), far = 60;

function label(game, x, y) {
  const t = painted(640, 128, (g, w, h) => {
    g.fillStyle = "#f6ead0"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#c8323c"; g.fillRect(w - 158, 0, 158, h);
    g.textBaseline = "middle"; g.fillStyle = "#2a1626"; g.font = '700 66px "Archivo Narrow"';
    const k = Math.min(1, (w - 210) / g.measureText(game.title).width); g.save(); g.translate(26, h / 2 + 3); g.scale(k, 1); g.fillText(game.title, 0, 0); g.restore();
    g.fillStyle = "#fff3d8"; g.textAlign = "center"; g.fillText("Free", w - 79, h / 2 + 3);
  });
  t.colorSpace = T.SRGBColorSpace;
  const brass = new T.Mesh(new T.BoxGeometry(5.5, 1.24, .1), new T.MeshStandardMaterial({ color: "#a87a34", metalness: 1, roughness: .32 }));
  brass.position.set(x, y, FRONT + .05); brass.castShadow = true; world.add(brass);
  const paper = new T.Mesh(new T.PlaneGeometry(5.2, 1.04), new T.MeshStandardMaterial({ map: t, color: "#b9afa2", roughness: .8 }));
  paper.position.set(x, y, FRONT + .115); world.add(paper);
}

/** Put the boards up and the boxes out, for as many games as there are and as wide a window as there is. */
function build(cols, stock) {
  world.traverse((o) => { if (o.isMesh && !cartons.includes(o.geometry)) o.geometry.dispose(); if (o.isMesh) for (const m of [o.material].flat()) if (m !== fade && m !== under && m !== warm) m.dispose(); });
  world.clear(); boxes.length = targets.length = 0; seed = 5;
  const rows = Math.ceil(games.length / cols), pitch = cols > 2 ? 10.9 : 9.9, wide = 130;
  const boards = rows + 1 + (stock ? 1 : 0), backZ = FRONT - DEEP;
  const tall = (boards + 1) * ROW, wall = new T.Mesh(new T.PlaneGeometry(wide, tall), oak(wide, tall, "#8d7f86", .8));
  wall.position.set(0, ROW - tall / 2 + ROW, backZ); wall.receiveShadow = true; world.add(wall);
  for (let b = 0; b < boards; b++) {             // board 0 is over the first row
    const y = ROW - b * ROW - 1, m = oak(wide, DEEP, "#ffffff", .42), lip = oak(wide, 1.7, "#e8d8d0", .66);
    const board = new T.Mesh(new T.BoxGeometry(wide, .9, DEEP), m); board.position.set(0, y - .45, FRONT - DEEP / 2); board.castShadow = board.receiveShadow = true; world.add(board);
    const front = new T.Mesh(new T.BoxGeometry(wide, 1.7, .5), lip); front.position.set(0, y - .84, FRONT - .24); front.castShadow = front.receiveShadow = true; world.add(front);
    const a = new T.Mesh(new T.PlaneGeometry(wide, 10), warm); a.position.set(0, y - .9 - 5, backZ + .02); world.add(a);          // a lamp hidden behind the lip
    const c = new T.Mesh(new T.PlaneGeometry(wide, 2.6), fade); c.rotation.z = Math.PI; c.position.set(0, y + 1.3, backZ + .03); world.add(c);
    const d = new T.Mesh(new T.PlaneGeometry(wide, 4), fade); d.rotation.x = -Math.PI / 2; d.position.set(0, y + .006, backZ + 2); world.add(d);
  }
  const eye = 62;
  games.forEach((game, i) => {
    const row = Math.floor(i / cols), n = Math.min(cols, games.length - row * cols), x = (i % cols - (n - 1) / 2) * pitch, y = -row * ROW - 1 + H / 2;
    const toCam = Math.atan2(-x, eye), out = x > .1 ? 1 : x < -.1 ? -1 : 1, turn = toCam * .6 + out * (cols > 2 ? .34 : .24);
    makeBox(game, i, new T.Vector3(x, y, .9), turn, true);
    for (let k = 1; k < (cols > 2 ? 3 : 2); k++) makeBox(game, i + k, new T.Vector3(x - Math.sin(turn) * D * 1.04 * k + rnd(-.1, .1), y, .9 - Math.cos(turn) * D * 1.04 * k), turn + rnd(-.012, .012), false);
    label(game, x, y - H / 2 - .82);
  });
  if (stock) {                                   // the row below: more copies, spines out
    const y = -rows * ROW - 1 + H / 2; let x = -cols * pitch / 2 - 13, i = 0;
    while (x < cols * pitch / 2 + 13) {
      const game = games[(i * 3 + Math.floor(i / 5)) % games.length], run = 2 + Math.floor(rnd(0, 3));
      for (let k = 0; k < run; k++) { makeBox(game, i + k, new T.Vector3(x, y, rnd(-.5, -.2)), Math.PI / 2 * (k % 2 ? 1 : 1) + rnd(-.012, .012), false); x += D + .05; }
      x += rnd() < .3 ? 1.3 : .12; i++;
    }
  }
  mid.set(0, -(rows - 1) * ROW / 2 - 1 + H / 2 - (cols > 2 ? .9 : .2), 0);
  picks.replaceChildren(...games.map((g, i) => {
    const b = document.createElement("button"); b.type = "button"; b.textContent = `Pick up ${g.title}`;
    const box = () => boxes.find((o) => o.main && o.game === g);
    b.addEventListener("focus", () => { hover = box(); wake(); }); b.addEventListener("blur", () => { hover = null; wake(); });
    b.addEventListener("click", () => held ? putBack() : pickUp(box())); return b;
  }));
}

/* ---------- Window ---------- */
let size = [0, 0], span = [44, 17];
const frameFor = (aspect, more = 1) => { camera.aspect = aspect; camera.fov = T.MathUtils.radToDeg(2 * Math.atan(more * Math.max(span[1], span[0] / aspect) / 2 / (far - 3))); camera.updateProjectionMatrix(); };
function resize() {
  const w = stage.clientWidth, h = stage.clientHeight; if (!w || !h) return;
  if (w !== size[0] || h !== size[1]) { size = [w, h]; renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setSize(w, h, false); camera.aspect = w / h; }
  const cols = w / h > 1.25 ? Math.min(4, games.length) : Math.min(2, games.length), rows = Math.ceil(games.length / cols), want = `${cols}`;
  if (want !== layout && !held) { layout = want; build(cols, cols > 2); }
  span = [cols * (cols > 2 ? 10.9 : 9.9) + (cols > 2 ? 1.5 : .3), rows * ROW + (cols > 2 ? 2.6 : 1)];
  // The camera stays where it is for a layout and only its angle changes, so that the still picture in index.html lines up.
  far = Math.max(span[1], span[0] / (cols > 2 ? 2.13 : .667)) / 2 / .2309 + 3;
  frameFor(camera.aspect);
  camera.position.set(0, mid.y + far * .085, far); camera.lookAt(mid);
  camera.updateMatrixWorld();
  key.position.set(-span[0] * .22, mid.y + 17 + rows * 3, 50); key.target.position.set(0, mid.y - 2, 0); key.intensity = LAMP * key.position.distanceToSquared(key.target.position);
  key.angle = Math.min(1.1, Math.atan2(Math.hypot(span[0], span[1]) * .62, key.position.distanceTo(key.target.position)) + .08);
  key.shadow.camera.near = 12; key.shadow.camera.far = 110; key.shadow.camera.updateProjectionMatrix();
  fill.position.set(30, mid.y + 6, 40); key.shadow.needsUpdate = true;
  wake();
}
new ResizeObserver(resize).observe(stage);

/* ---------- Picking up, turning, putting back ---------- */
const veil = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ color: "#04020a", transparent: true, opacity: 0, depthWrite: false, toneMapped: false }));
veil.renderOrder = 5; veil.visible = false; camera.add(veil);
let held = null, hover = null, spin = new T.Quaternion(), swing = [0, 0], zoom = 1, zoomTo = 1, pan = [0, 0], panTo = [0, 0];
const X = new T.Vector3(1, 0, 0), Y = new T.Vector3(0, 1, 0), q = new T.Quaternion(), v = new T.Vector3();
const near = () => { const half = Math.tan(T.MathUtils.degToRad(camera.fov / 2)); return Math.max(H * .5 / (size[0] > 720 ? .74 : .70) / half, W * .5 / .80 / half / camera.aspect) + D / 2; };

function turnBy(dx, dy) { spin.premultiply(q.setFromAxisAngle(Y, dx)).premultiply(q.setFromAxisAngle(X, dy)).normalize(); wake(); }

function pickUp(box) {
  if (held || !box) return;
  complete(box.game); held = box; hover = null; zoom = zoomTo = 1; pan = [0, 0]; panTo = [0, 0]; swing = [0, 0];
  spin.setFromEuler(new T.Euler(.06, box.home.x > 0 ? .30 : -.30, 0));
  box.from = [box.mesh.position.clone(), box.mesh.quaternion.clone()];
  stage.classList.add("holding"); stage.scrollIntoView({ block: "center", behavior: calm.matches ? "auto" : "smooth" });
  card.querySelector("strong").textContent = box.game.title;
  const play = card.querySelector("a"); play.href = box.game.url; play.textContent = `Play ${box.game.title}`;
  card.inert = false; wake();
}
function putBack() {
  if (!held) return;
  held.back = [held.mesh.position.clone(), held.mesh.quaternion.clone()]; held.leaving = true; held.k = 1; held = null;
  stage.classList.remove("holding"); card.inert = true; canvas.style.cursor = ""; wake();
}

/** Where a box in the hand is: in front of the camera, by zoom and pan. */
function inHand(outP, outQ) {
  const d = near() / zoom, half = Math.tan(T.MathUtils.degToRad(camera.fov / 2));
  const shift = size[0] > 720 ? 0 : .13;         // leave room for the button on a phone
  outP.set(pan[0] * d * half * camera.aspect, (pan[1] + shift) * d * half, -d).applyMatrix4(camera.matrixWorld);
  outQ.copy(camera.quaternion).multiply(spin);
}
const hp = new T.Vector3(), hq = new T.Quaternion();
let last = 0, asked = false;
function wake() { if (!asked && stage.classList.contains("ready")) { asked = true; requestAnimationFrame(frame); } }

function frame(now) {
  asked = false;
  const dt = Math.min(.05, (now - last) / 1000 || .016); last = now;
  let busy = false, veiled = 0;
  if (held && !drag) {
    if (Math.abs(swing[0]) + Math.abs(swing[1]) > .0004) { turnBy(swing[0], swing[1]); const f = Math.exp(-dt * 4.2); swing[0] *= f; swing[1] *= f; busy = true; } else swing = [0, 0];
  }
  const s = calm.matches ? 1 : 1 - Math.exp(-dt * 14);
  if (Math.abs(zoomTo - zoom) > .0005 || Math.hypot(panTo[0] - pan[0], panTo[1] - pan[1]) > .0005) { zoom += (zoomTo - zoom) * s; pan[0] += (panTo[0] - pan[0]) * s; pan[1] += (panTo[1] - pan[1]) * s; busy = true; }
  for (const b of boxes) {
    const want = b === held ? 1 : 0;
    if (b.t !== want) { b.t = calm.matches ? want : clamp(b.t + (want ? 1 : -1) * dt / .95, 0, 1); busy = true; }
    const up = b === hover && !held ? 1 : 0; if (Math.abs(up - b.lift) > .002) { b.lift += (up - b.lift) * (calm.matches ? 1 : 1 - Math.exp(-dt * 11)); busy = true; } else b.lift = up;
    if (b.t > 0) {
      if (b === held) inHand(hp, hq); else { hp.copy(b.back[0]); hq.copy(b.back[1]); }
      const k = ease(b.t), rest = b === held ? b.from[0] : b.home, restQ = b === held ? b.from[1] : b.stand;
      // It slides out over the lip first, then comes up to the eye.
      v.copy(rest).lerp(hp, k); const out = Math.sin(Math.PI * Math.min(1, k * 1.15)) * 3; if (k < .87) v.z += out;
      b.mesh.position.copy(v); b.mesh.quaternion.copy(restQ).slerp(hq, k);
      b.mesh.renderOrder = 10; for (const m of b.mesh.material) m.transparent = true;      // drawn after the veil
      veiled = Math.max(veiled, k); b.under.visible = false;
    } else {
      if (b.leaving) { b.leaving = false; setTimeout(resize);            // the window may have changed shape meanwhile
        b.mesh.renderOrder = 0; for (const m of b.mesh.material) m.transparent = false; }
      b.under.visible = true;
      b.mesh.position.copy(b.home); b.mesh.position.z += b.lift * 1.1; b.mesh.position.y += b.lift * .16;
      b.mesh.quaternion.copy(b.stand); if (b.lift) b.mesh.quaternion.multiply(q.setFromAxisAngle(X, -b.lift * .035));
    }
  }
  if (busy) key.shadow.needsUpdate = true;
  veil.visible = veiled > .001;
  if (veil.visible) {
    const d = near() * 1.75 + 4, half = Math.tan(T.MathUtils.degToRad(camera.fov / 2)); veil.position.z = -Math.min(d, far - 6); veil.scale.set(2.2 * d * half * camera.aspect, 2.2 * d * half, 1);
    veil.material.opacity = .74 * veiled;
  }
  hand.intensity = 1.5 * veiled; fill.intensity = .1 * (1 - veiled); key.intensity = LAMP * key.position.distanceToSquared(key.target.position) * (1 - .35 * veiled);
  renderer.render(scene, camera);
  if (busy) wake();
}

/* ---------- Mouse, trackpad, touch, keys ---------- */
const ray = new T.Raycaster(), touches = new Map(); let drag = null, pinch = 0;
const ndc = (e) => { const r = canvas.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2]; };
const under_ = (e) => { ray.setFromCamera(new T.Vector2(...ndc(e)), camera); const hit = ray.intersectObjects(targets, false)[0]; return hit?.object.userData.box ?? null; };
function zoomAt(e, by) {
  const to = clamp(zoomTo * by, .7, 4.2), k = to / zoomTo, [x, y] = ndc(e); zoomTo = to;
  const reach = Math.max(0, to - .9) * .9;
  panTo = [clamp(x - (x - panTo[0]) * k, -reach, reach), clamp(y - (y - panTo[1]) * k, -reach, reach)]; wake();
}

canvas.addEventListener("pointerdown", (e) => {
  if (e.button) return;
  touches.set(e.pointerId, e);
  if (touches.size === 2) { const [a, b] = [...touches.values()]; pinch = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (drag) drag.far = 99; return; }
  drag = { x: e.clientX, y: e.clientY, far: 0, box: under_(e), at: performance.now() }; swing = [0, 0];
  if (held) { canvas.setPointerCapture(e.pointerId); canvas.style.cursor = "grabbing"; } else if (drag.box) complete(drag.box.game);
});
canvas.addEventListener("pointermove", (e) => {
  if (touches.has(e.pointerId)) {
    if (touches.size === 2 && held) {
      const [a0, b0] = [...touches.values()], mx = (a0.clientX + b0.clientX) / 2, my = (a0.clientY + b0.clientY) / 2;
      touches.set(e.pointerId, e); const [a, b] = [...touches.values()], d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), nx = (a.clientX + b.clientX) / 2, ny = (a.clientY + b.clientY) / 2;
      const reach = Math.max(0, zoomTo - .9) * .9; panTo = [clamp(panTo[0] + (nx - mx) / size[0] * 2, -reach, reach), clamp(panTo[1] - (ny - my) / size[1] * 2, -reach, reach)];
      if (pinch) zoomAt({ clientX: nx, clientY: ny }, d / pinch); pinch = d; return;
    }
    touches.set(e.pointerId, e);
  }
  if (!drag) { if (e.pointerType === "mouse") { const b = under_(e); if (!held && b !== hover) { hover = b; if (b) complete(b.game); wake(); } canvas.style.cursor = held ? (b === held ? "grab" : "") : b ? "pointer" : ""; } return; }
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far += Math.hypot(dx, dy);
  if (held && drag.far > 5) { const k = 4.4 / Math.min(size[0], size[1]) / Math.max(1, zoom * .8); swing = [dx * k, dy * k]; drag.at = performance.now(); turnBy(...swing); }
});
function release(e, cancelled) {
  touches.delete(e.pointerId); pinch = 0; if (touches.size || !drag) return;
  const d = drag; drag = null; canvas.style.cursor = held ? "grab" : "";
  if (performance.now() - d.at > 90 || calm.matches) swing = [0, 0];
  if (!cancelled && d.far <= 7) { if (held) { if (held.t > .6) putBack(); } else if (d.box && d.box === under_(e)) pickUp(d.box); }
  wake();
}
canvas.addEventListener("pointerup", (e) => release(e, false));
canvas.addEventListener("pointercancel", (e) => release(e, true));
canvas.addEventListener("pointerleave", () => { if (hover && !drag) { hover = null; wake(); } });
canvas.addEventListener("wheel", (e) => { if (!held) return; e.preventDefault(); zoomAt(e, Math.exp(-clamp(e.deltaY * (e.deltaMode ? 18 : 1), -120, 120) * (e.ctrlKey ? .012 : .0022))); }, { passive: false });
stage.querySelector(".back").addEventListener("click", () => { putBack(); });
addEventListener("keydown", (e) => {
  if (!held || e.ctrlKey || e.metaKey || e.altKey) return;
  const step = { ArrowLeft: [-.2, 0], ArrowRight: [.2, 0], ArrowUp: [0, -.2], ArrowDown: [0, .2] }[e.key], middle = { clientX: 0, clientY: 0 };
  { const r = canvas.getBoundingClientRect(); middle.clientX = r.left + r.width / 2; middle.clientY = r.top + r.height / 2; }
  if (step) { e.preventDefault(); if (calm.matches) turnBy(...step); else { swing[0] += step[0] * .16; swing[1] += step[1] * .16; } wake(); }
  else if (e.key === "Escape") putBack(); else if (e.key === "+" || e.key === "=") zoomAt(middle, 1.2); else if (e.key === "-") zoomAt(middle, 1 / 1.2);
});
canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); document.documentElement.classList.remove("shelf"); });

/** The shelf as a flat picture with a margin around it, for art/boxes.mjs. */
function still(width, aspect, more) {
  const was = renderer.getPixelRatio(); renderer.setPixelRatio(1); renderer.setSize(width, Math.round(width / aspect), false); frameFor(aspect, more); key.shadow.needsUpdate = true;
  renderer.render(scene, camera); const url = canvas.toDataURL("image/webp", .62);
  renderer.setPixelRatio(was); size = [0, 0]; resize(); return { url, fit: span[0] / span[1], over: more * Math.max(1, span[1] * aspect / span[0]) };
}

// A picture of the shelf stands here until the real one can be shown whole. A tap on it counts.
let early = null;
const tap = (e) => { early = e; stage.style.cursor = "progress"; };
stage.addEventListener("click", tap);
await lettering; card.inert = true; resize();
await Promise.all(loads);
await renderer.compileAsync(scene, camera).catch(() => {});
key.shadow.needsUpdate = true; renderer.render(scene, camera);
stage.classList.add("ready"); stage.removeEventListener("click", tap); stage.style.cursor = "";
setTimeout(() => stage.querySelector(".still")?.remove(), 600);
if (early) pickUp(under_(early)); wake();
// For the tests, and for the curious.
window.shelf = { games, still, pickUp: (slug) => pickUp(boxes.find((b) => b.main && b.game.slug === slug)), putBack, turnBy, zoomAt, state: () => ({ held: held?.game.slug ?? null, t: Math.max(...boxes.map((b) => b.t)), zoom, layout, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }), where: (slug) => { const b = boxes.find((o) => o.main && o.game.slug === slug); const p = b.mesh.position.clone().project(camera), r = canvas.getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; } };
