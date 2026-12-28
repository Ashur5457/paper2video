// 3D views (three.js) laid over the drawing, and playback of MuJoCo simulations. z is up. Units are yours.
// const w = view('slab', {x, y, w, h, o opacity, fov}, w => { build once }, w => { move every frame });
// w.look(turn, tilt, distance, [x, y, z] target): degrees; w.at([x, y, z]): where that point is on the 1920 x 1080 canvas.
const VIEWS = {};
let FADE = 1;
function view(id, b, build, step) {
  let w = VIEWS[id];
  if (!w) {
    w = VIEWS[id] = {b, scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(b.fov || 28, b.w / b.h, .1, 1000), gl: new THREE.WebGLRenderer({antialias: true, alpha: true, preserveDrawingBuffer: true})};
    w.camera.up.set(0, 0, 1);
    w.look = (turn, tilt, far, to = [0, 0, 0]) => {
      const a = turn * Math.PI / 180, e = tilt * Math.PI / 180;
      w.camera.position.set(to[0] + far * Math.cos(e) * Math.sin(a), to[1] - far * Math.cos(e) * Math.cos(a), to[2] + far * Math.sin(e));
      w.camera.lookAt(...to);
      w.camera.updateMatrixWorld();
    };
    w.at = p => { const v = new THREE.Vector3(...p).project(w.camera); return [w.b.x + (v.x + 1) / 2 * w.b.w, w.b.y + (1 - v.y) / 2 * w.b.h]; };
    w.gl.setSize(b.w, b.h);
    w.gl.setClearColor(0, 0);
    w.gl.domElement.style.cssText = `position:absolute;left:${b.x}px;top:${b.y}px`;
    document.body.append(w.gl.domElement);
    w.scene.add(new THREE.AmbientLight('#fff', 1.7));
    const sun = new THREE.DirectionalLight('#fff', 2.1);
    w.camera.add(sun);
    sun.position.set(-3, 4, 5);
    w.scene.add(w.camera);
    w.look(20, 20, 10);
    build(w);
  }
  const o = (b.o ?? 1) * FADE;
  w.seen = o > .01;
  if (w.seen) { step?.(w); w.gl.render(w.scene, w.camera); w.gl.domElement.style.opacity = o; }
  return w;
}
const mat = (c, o = 1) => new THREE.MeshLambertMaterial({color: c, transparent: o < 1, opacity: o, depthWrite: o == 1, side: THREE.DoubleSide});
const put3 = (w, geometry, c, p = [0, 0, 0], o = 1) => { const m = new THREE.Mesh(geometry, mat(c, o)); m.position.set(...p); w.scene.add(m); return m; };
const box3 = (w, size, c, p, o) => put3(w, new THREE.BoxGeometry(...size), c, p, o);
const rod3 = (w, r, h, c, p, o) => { const m = put3(w, new THREE.CylinderGeometry(r, r, h, 28), c, p, o); m.rotation.x = Math.PI / 2; return m; };

// many balls in one draw call. items: [{p: [x, y, z], r, c}]; move one with .set(i, p, size, colour)
function balls(w, items) {
  const m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 18, 12), new THREE.MeshLambertMaterial(), items.length), M = new THREE.Matrix4(), K = new THREE.Color();
  m.frustumCulled = false;
  m.set = (i, p = items[i].p, size = 1, c) => {
    const r = Math.max(1e-6, items[i].r * size);
    m.setMatrixAt(i, M.makeScale(r, r, r).setPosition(...p));
    m.instanceMatrix.needsUpdate = true;
    if (c) { m.setColorAt(i, K.set(c)); m.instanceColor.needsUpdate = true; }
  };
  items.forEach((a, i) => m.set(i, a.p, 1, a.c));
  w.scene.add(m);
  return m;
}

// solid around a few points, for coordination polyhedra
function hull(w, pts, c, o = .35) {
  const P = pts.map(p => new THREE.Vector3(...p)), mid = P.reduce((a, p) => a.add(p), new THREE.Vector3()).divideScalar(P.length), v = [];
  for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) for (let k = j + 1; k < P.length; k++) {
    const n = P[j].clone().sub(P[i]).cross(P[k].clone().sub(P[i])), side = P.map(p => n.dot(p.clone().sub(P[i])));
    if (n.length() > 1e-6 && (side.every(s => s < 1e-6) || side.every(s => s > -1e-6))) v.push(P[i], P[j], P[k]);
  }
  const g3 = new THREE.BufferGeometry().setFromPoints(v);
  g3.computeVertexNormals();
  return put3(w, g3, c, [0, 0, 0], o);
}

// layered oxide NaxMO2 as lists of points. kind 'P2' (repeats every 2 layers) or 'O3' (every 3).
// gap: extra opening of the sodium layers, in cell lengths. Returns {M, O, Na, height}; every point is [x, y, z, layer].
function layered(kind, nx, ny, layers, gap = 0) {
  const spot = {A: 0, B: 1, C: 2}, slab = .72, open = (kind == 'P2' ? 1.2 : 1.1) + gap, out = {M: [], O: [], Na: []};
  const order = {P2: [['A', 'C', 'B'], ['B', 'C', 'A']], O3: [['A', 'C', 'B'], ['C', 'B', 'A'], ['B', 'A', 'C']]}[kind];
  const sheet = (list, s, z, n) => { for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) list.push([i + (j % 2) / 2 + spot[s] / 2 - nx / 2, (j + spot[s] / 3) * .866 - ny * .433, z, n]); };
  for (let n = 0; n < layers; n++) {
    const [low, metal, top] = order[n % order.length], z = n * (slab + open);
    sheet(out.O, low, z, n); sheet(out.M, metal, z + slab / 2, n); sheet(out.O, top, z + slab, n);
    if (n < layers - 1) {
      const next = order[(n + 1) % order.length][0], free = ['A', 'B', 'C'].filter(s => s != top && s != next);
      sheet(out.Na, free[0], z + slab + open / 2, n);
    }
  }
  return {...out, height: layers * slab + (layers - 1) * open};
}

// MuJoCo playback. In build: w.sim = replay(w, 'name'); in step: w.sim(seconds since its start)
const SIM = {};
function replay(w, name, colours = {}) {
  const s = SIM[name], q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), turn = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), Math.PI / 2);
  const shape = {sphere: a => new THREE.SphereGeometry(a[0], 14, 10), box: a => new THREE.BoxGeometry(2 * a[0], 2 * a[1], 2 * a[2]), cylinder: a => new THREE.CylinderGeometry(a[0], a[0], 2 * a[1], 24), capsule: a => new THREE.CapsuleGeometry(a[0], 2 * a[1], 6, 14), plane: a => new THREE.BoxGeometry(2 * (a[0] || 50), 2 * (a[1] || 50), .001)};
  const mesh = s.geoms.map(a => a.type in shape && a.rgba[3] > 0 ? put3(w, shape[a.type](a.size), colours[a.name] || `rgb(${a.rgba.slice(0, 3).map(v => Math.round(v * 255))})`, [0, 0, 0], a.rgba[3]) : null);
  return t => {
    const f = Math.max(0, Math.min(s.frames.length - 1.001, t * s.fps)), i = Math.floor(f), u = f - i, a = s.frames[i], b = s.frames[i + 1];
    s.geoms.forEach((geom, n) => {
      if (!mesh[n]) return;
      const j = n * 7, v = k => a[j + k] + (b[j + k] - a[j + k]) * u;
      mesh[n].position.set(v(0), v(1), v(2));
      q0.set(a[j + 4], a[j + 5], a[j + 6], a[j + 3]); q1.set(b[j + 4], b[j + 5], b[j + 6], b[j + 3]);
      mesh[n].quaternion.copy(q0.slerp(q1, u));
      if (geom.type == 'cylinder' || geom.type == 'capsule') mesh[n].quaternion.multiply(turn);  // three.js draws them along y, MuJoCo along z
    });
  };
}
