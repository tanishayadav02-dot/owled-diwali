/* Globe flyover. Every frame is a pure function of time: MAP.draw(t). */
(async () => {
const D = window.DATA, W = 1080, H = 1920, REGION = [66, 5, 110, 36];
const LINE = ['#4aa8ff', '#ff9d2e', '#ff4fb0', '#35e0c0', '#ff4747', '#b9ee3f', '#7a5cff', '#ffe03a', '#ff7a45', '#d45cff', '#3fd2ff', '#ffffff', '#5dff8f', '#ffb3d1', '#c6ff00', '#ff9e80', '#9fe8ff'];
const CREDIT = 'Imagery: NASA Blue Marble · © ESA WorldCover 2021, modified Copernicus Sentinel data';

/* ── maths ── */
const R = Math.PI / 180, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const ease = x => { x = clamp(x); return mix(x * x * (3 - 2 * x), x, .25); };
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(...a), nrm = a => mul(a, 1 / len(a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const vec = (lon, lat) => [Math.cos(lat * R) * Math.cos(lon * R), Math.cos(lat * R) * Math.sin(lon * R), Math.sin(lat * R)];
const geo = v => [Math.atan2(v[1], v[0]) / R, Math.asin(clamp(v[2] / len(v), -1, 1)) / R];

/* ── legs: geometry + timing ── */
const P = D.places; for (const k in P) P[k].v = vec(P[k].lon, P[k].lat);
const INTRO = 2.5, colourOf = {}; let T = INTRO, cur = D.start, nCol = 0;
const events = [{ t: 1.25, c: P[cur].country }];        // country highlights
const stops = [{ t: 1.4, id: cur }];                    // arrivals
for (const L of D.legs) {
  const a = P[L.from].v, b = P[L.to].v, th = Math.acos(clamp(dot(a, b), -1, 1));
  L.th = th; L.pts = []; L.ground = [];
  if (L.mode === 'plane') {
    const side = nrm(cross(a, b)), n = 120;
    for (let i = 0; i <= n; i++) {
      const s = i / n, g = nrm(add(add(mul(a, Math.sin((1 - s) * th)), b, Math.sin(s * th)), side, -Math.sin(Math.PI * s) * th * .035 * Math.sin(th)));
      L.ground.push(g); L.pts.push(mul(g, 1 + Math.sin(Math.PI * s) * th * .07));
    }
  } else { L.pts = L.path.map(p => vec(...p)); L.ground = L.pts; }
  L.cum = [0]; for (let i = 1; i < L.pts.length; i++) L.cum.push(L.cum[i - 1] + len(add(L.pts[i], L.pts[i - 1], -1)));
  const pair = L.mode !== 'plane' ? [L.from, L.to].sort().join() + L.mode : L.from + L.to + 'p';
  L.repeat = pair in colourOf; L.col = colourOf[pair] ??= LINE[nCol++ % LINE.length];
  L.t0 = T; L.t1 = T + clamp(.8 + th * 1.5, .9, 1.7); L.km1 = L.km;
  const abroad = P[L.to].country !== P[L.from].country;
  if (abroad) events.push({ t: L.t1 - .55, c: P[L.to].country });
  // label goes under the dot when the vehicle comes in from the north, so it is never hidden
  stops.push({ t: L.t1, id: L.to, km: L.km, below: (P[L.from].lat - P[L.to].lat) > .6 * Math.abs(P[L.from].lon - P[L.to].lon) });
  L.abroad = abroad;
  T = L.t1 + (abroad ? .85 : .36);
  const lo = [P[L.from].lon, P[L.to].lon], la = [P[L.from].lat, P[L.to].lat];
  const dx = Math.abs(lo[0] - lo[1]) * R * Math.cos((la[0] + la[1]) / 2 * R), dy = Math.abs(la[0] - la[1]) * R;
  L.d = clamp(Math.max(dx / .25, dy / .40), .19, 2);
  L.mid = nrm(add(a, b));
}
stops.forEach((s, i) => {                               // same when it leaves northwards
  const L = D.legs[i], I = D.legs[i - 1], up = l => P[l.to].lat - P[l.from].lat > .6 * Math.abs(P[l.to].lon - P[l.from].lon);
  if (L && up(L) && !(I && up(I))) s.below = true;
});
const OUT = T + .15, DUR = OUT + 4.6;
const at = (L, s) => { const x = s * L.cum.at(-1); let i = 1; while (i < L.cum.length - 1 && L.cum[i] < x) i++; const k = clamp((x - L.cum[i - 1]) / (L.cum[i] - L.cum[i - 1] || 1)); return { p: add(mul(L.pts[i - 1], 1 - k), L.pts[i], k), i, k }; };
const prog = (L, t) => ease((t - L.t0) / (L.t1 - L.t0));

/* ── camera: aim at the action, then smooth the whole track once ── */
const DT = 1 / 60, raw = [];
for (let i = 0; i <= DUR / DT + 1; i++) {
  const t = i * DT; let f, d;
  if (t < INTRO - .1) { const k = ss(.35, INTRO - .2, t); f = nrm(add(mul(vec(84, 14), 1 - k), P[D.start].v, k)); d = Math.exp(mix(Math.log(4.6), Math.log(.62), k)); }
  else if (t > OUT) { f = vec(89, 15.5); d = 1.5; }
  else {
    const k = D.legs.findIndex(L => t < L.t1 + (L.abroad ? .6 : .12)), L = D.legs[k < 0 ? D.legs.length - 1 : k];
    f = nrm(add(mul(L.mid, .5), at(L, prog(L, t)).p, .5)); d = L.d;
  }
  raw.push([...geo(f), Math.log(d)]);
}
const cams = raw.map((_, i) => {
  const t = i * DT, sg = mix(.2, .42, ss(OUT - .6, OUT + .2, t)) / DT, n = Math.ceil(sg * 2.6); let s = [0, 0, 0], w = 0;
  for (let j = -n; j <= n; j++) { const g = Math.exp(-j * j / (2 * sg * sg)), q = raw[clamp(i + j, 0, raw.length - 1)]; w += g; for (let c = 0; c < 3; c++) s[c] += q[c] * g; }
  return s.map(x => x / w);
});
const TAN = Math.tan(22.5 * R);
function camera(t) {
  const x = clamp(t / DT, 0, cams.length - 1), i = Math.floor(x), a = cams[i], b = cams[Math.min(i + 1, cams.length - 1)], q = a.map((v, c) => mix(v, b[c], x - i));
  const d = Math.exp(q[2]) * (t > OUT ? 1 + .025 * (t - OUT) / 4.6 : 1), n = vec(q[0], q[1]), e = [-Math.sin(q[0] * R), Math.cos(q[0] * R), 0], N = cross(n, e);
  const p = (38 * (1 - ss(1.1, 3.6, d))) * R;
  const C = add(add(n, n, d * Math.cos(p)), N, -d * Math.sin(p)), F = nrm(add(n, C, -1)), X = nrm(cross(F, N)), U = cross(X, F);
  return { C, F, X, U, d, D: len(C) };
}
function project(cam, q) {
  const r = add(q, cam.C, -1), z = dot(r, cam.F); if (z < .01) return null;
  const s = H / 2 / TAN / z;
  // hidden if the sphere blocks the sight line
  const dir = mul(r, 1 / len(r)), b = -dot(cam.C, dir), h2 = dot(cam.C, cam.C) - b * b;
  const hid = h2 < .99999 && b > 0 && b - Math.sqrt(1 - h2) < len(r) - .004 * cam.d - 1e-3;
  return { x: W / 2 + dot(r, cam.X) * s, y: H / 2 - dot(r, cam.U) * s, hid };
}

/* ── globe (one full-screen shader that ray-traces the sphere) ── */
const glc = Object.assign(document.createElement('canvas'), { width: W, height: H }), gl = glc.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
if (!gl) { play.textContent = 'No WebGL'; return; }
const FS = `#version 300 es
precision highp float; uniform vec3 C,F,X,U; uniform vec4 reg; uniform vec2 fill; uniform float tn; uniform sampler2D earth,region,mask; out vec4 o;
const float PI=3.14159265;
float hash(vec2 p){return fract(fract(p.x*.1031+p.y*.0973)*(fract(p.y*.1371+p.x*.0719)+33.33)*17.17);}
void main(){
  vec2 s=(gl_FragCoord.xy-vec2(540.,960.))/960.*tn; vec3 r=normalize(F+X*s.x+U*s.y);
  float b=-dot(C,r), h=sqrt(max(dot(C,C)-b*b,0.)), px=tn/960.*b*1.2;
  vec3 col=vec3(.012,.014,.022);
  vec2 g=floor(gl_FragCoord.xy/5.); float st=hash(g); col+=step(.9975,st)*.45*hash(g+7.)*smoothstep(1.02,1.3,h);
  col+=vec3(.16,.42,.72)*exp(-max(h-1.,0.)*75.)*.85*step(0.,b);
  float cover=1.-smoothstep(1.-px,1.+px*.2,h);
  float hh=min(h,.99999); vec3 q=normalize(C+r*(b-sqrt(1.-hh*hh)));
  float lon=atan(q.y,q.x)/PI*180., lat=asin(clamp(q.z,-1.,1.))/PI*180.;
  vec3 e=texture(earth,vec2((lon+180.)/360.,(90.-lat)/180.)).rgb;
  vec2 uv=vec2((lon-reg.x)/(reg.z-reg.x),(reg.w-lat)/(reg.w-reg.y));
  vec3 hi=texture(region,uv).rgb; vec4 m=texture(mask,uv);
  float ed=min(min(lon-reg.x,reg.z-lon),min(lat-reg.y,reg.w-lat));
  e=mix(e,hi,smoothstep(.1,1.6,ed));
  float L=dot(e,vec3(.3,.59,.11)); e=mix(vec3(L),e,1.12); e=pow(e,vec3(.78))*1.05;
  float ff=ed>0.?dot(m.rg,fill):0.; e=mix(e,vec3(.93,.96,.88),ff*.36);
  float mu=clamp(dot(q,-r),0.,1.);
  e=mix(e,vec3(.42,.62,.82),pow(1.-mu,4.)*.62); e*=mix(.72,1.,smoothstep(0.,.35,mu));
  o=vec4(mix(col,e,cover*step(0.,b)),1.);
}`;
const pr = gl.createProgram();
for (const [ty, src] of [[gl.VERTEX_SHADER, `#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}`], [gl.FRAGMENT_SHADER, FS]]) { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); gl.attachShader(pr, s); }
gl.linkProgram(pr); gl.useProgram(pr); gl.viewport(0, 0, W, H);
const u = n => gl.getUniformLocation(pr, n), load = async src => { const i = new Image(); i.src = src; await i.decode(); return i; };
const maxT = gl.getParameter(gl.MAX_TEXTURE_SIZE), aniso = gl.getExtension('EXT_texture_filter_anisotropic');
function tex(unit, name, img) {
  if (img.width > maxT) { const c = document.createElement('canvas'); c.width = maxT; c.height = Math.round(img.height * maxT / img.width); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); img = c; }
  gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 8);
  gl.uniform1i(u(name), unit);
}
const isos = Object.keys(D.countries), mk = Object.assign(document.createElement('canvas'), { width: 2816, height: 1984 }), mx = mk.getContext('2d');
mx.fillStyle = '#000'; mx.fillRect(0, 0, mk.width, mk.height); mx.globalCompositeOperation = 'lighter';
isos.forEach((c, i) => { mx.fillStyle = ['#f00', '#0f0'][i]; for (const ring of D.borders[c]) { mx.beginPath(); for (const [x, y] of ring) mx.lineTo((x - REGION[0]) / (REGION[2] - REGION[0]) * mk.width, (REGION[3] - y) / (REGION[3] - REGION[1]) * mk.height); mx.fill(); } });
const [im1, im2] = await Promise.all([load('assets/earth.jpg'), load('assets/region.jpg'), document.fonts.load('600 30px Inter'), document.fonts.load('700 30px Inter')]);
tex(0, 'earth', im1); tex(1, 'region', im2); tex(2, 'mask', mk);
gl.uniform4f(u('reg'), ...REGION); gl.uniform1f(u('tn'), TAN);
const borderV = Object.fromEntries(isos.map(c => [c, D.borders[c].map(r => r.map(p => vec(...p)))]));

/* ── overlay ── */
const x = document.getElementById('out').getContext('2d');
const font = (w, s) => { x.font = `${w} ${s}px Inter`; };
function flag(c, X, Y, h) {
  const w = h * 1.5; x.save(); x.translate(X, Y); x.beginPath(); x.roundRect(0, 0, w, h, h * .12); x.clip();
  if (c === 'IN') { ['#ff9933', '#fff', '#138808'].forEach((f, i) => { x.fillStyle = f; x.fillRect(0, i * h / 3, w, h / 3 + 1); }); x.strokeStyle = '#000080'; x.lineWidth = h * .035; x.beginPath(); x.arc(w / 2, h / 2, h * .125, 0, 7); x.stroke(); x.beginPath(); for (let i = 0; i < 12; i++) { const a = i * Math.PI / 12; x.moveTo(w / 2 - Math.cos(a) * h * .12, h / 2 - Math.sin(a) * h * .12); x.lineTo(w / 2 + Math.cos(a) * h * .12, h / 2 + Math.sin(a) * h * .12); } x.lineWidth = h * .012; x.stroke(); }
  else { x.fillStyle = '#da251d'; x.fillRect(0, 0, w, h); x.fillStyle = '#ff0'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = h * (i % 2 ? .115 : .3); x.lineTo(w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r); } x.fill(); }
  x.restore();
}
function poly(cam, pts, n, last) {           // projected path, broken where the globe hides it
  x.beginPath(); let pen = false;
  for (let i = 0; i <= n; i++) { const q = i === n ? last : pts[i]; if (!q) continue; const p = project(cam, q); if (!p || p.hid) { pen = false; continue; } pen ? x.lineTo(p.x, p.y) : x.moveTo(p.x, p.y); pen = true; }
}
function label(id, X, Y, a, sz = 34, full = true) {
  if (a <= .01) return; const p = P[id], txt = full ? D.countries[p.country] + ', ' + p.name : p.name;
  font(600, sz); const tw = x.measureText(txt).width, fh = sz * .74, w = tw + fh * 1.5 + sz * 1.35, h = sz * 1.75;
  x.globalAlpha = a; X = clamp(X, w / 2 + 24, W - w / 2 - 24); x.fillStyle = 'rgba(34,32,52,.74)'; x.beginPath(); x.roundRect(X - w / 2, Y - h, w, h, sz * .5); x.fill();
  flag(p.country, X - w / 2 + sz * .5, Y - h / 2 - fh / 2, fh); x.fillStyle = '#fff'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText(txt, X - w / 2 + sz * .8 + fh * 1.5, Y - h / 2 + 1); x.globalAlpha = 1;
}
const both = (fn) => { fn(1); fn(-1); };
function planeShape(shadow) {                // nose along -y, about 100 units long
  const f = c => { x.fillStyle = shadow ? '#000' : c; };
  const g = x.createLinearGradient(-50, 0, 50, 0); g.addColorStop(0, '#f8fafc'); g.addColorStop(.5, '#dfe5ec'); g.addColorStop(1, '#b7c1cd');
  both(s => { f('#7f8b99'); x.beginPath(); x.roundRect(s * 18 - 3.2, -13, 6.4, 13, 3); x.fill(); });
  both(s => { f(g); x.beginPath(); x.moveTo(s * 4, -12); x.lineTo(s * 49, 14); x.lineTo(s * 50, 20); x.lineTo(s * 20, 11); x.lineTo(s * 4, 11); x.fill(); f('#2f6fe4'); x.beginPath(); x.moveTo(s * 45, 11.7); x.lineTo(s * 49, 14); x.lineTo(s * 50, 20); x.lineTo(s * 45, 18.4); x.fill(); });
  both(s => { f(g); x.beginPath(); x.moveTo(s * 2, 34); x.lineTo(s * 18, 45); x.lineTo(s * 18, 50); x.lineTo(s * 2, 45); x.fill(); });
  const b = x.createLinearGradient(-6, 0, 6, 0); b.addColorStop(0, '#fff'); b.addColorStop(.55, '#f1f4f7'); b.addColorStop(1, '#a9b4c1');
  f(b); x.beginPath(); x.moveTo(0, -50); x.bezierCurveTo(5, -46, 6, -38, 6, -30); x.lineTo(6, 26); x.quadraticCurveTo(5, 42, 0, 51); x.quadraticCurveTo(-5, 42, -6, 26); x.lineTo(-6, -30); x.bezierCurveTo(-6, -38, -5, -46, 0, -50); x.fill();
  if (!shadow) { f('#2b3644'); x.beginPath(); x.moveTo(-3.6, -40); x.quadraticCurveTo(0, -45, 3.6, -40); x.lineTo(3, -37); x.quadraticCurveTo(0, -40, -3, -37); x.fill(); f('#2f6fe4'); x.beginPath(); x.moveTo(-1.3, 30); x.lineTo(1.3, 30); x.lineTo(1.6, 50); x.lineTo(-1.6, 50); x.fill(); }
}
function carShape(shadow) {
  const f = c => { x.fillStyle = shadow ? '#000' : c; }, rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); x.fill(); };
  both(s => { f('#15171b'); rr(s * 22 - 4, -34, 8, 17, 3); rr(s * 22 - 4, 19, 8, 17, 3); });
  const g = x.createLinearGradient(-23, 0, 23, 0); g.addColorStop(0, '#ff5a4d'); g.addColorStop(.5, '#e0281f'); g.addColorStop(1, '#a5130f');
  f(g); rr(-23, -50, 46, 100, 13); if (shadow) return;
  f('#1d2733'); x.beginPath(); x.moveTo(-18, -20); x.quadraticCurveTo(0, -28, 18, -20); x.lineTo(15, -7); x.lineTo(-15, -7); x.fill(); x.beginPath(); x.moveTo(-15, 27); x.lineTo(15, 27); x.lineTo(18, 37); x.lineTo(-18, 37); x.fill();
  both(s => { x.beginPath(); x.moveTo(s * 20, -15); x.lineTo(s * 16.5, -4); x.lineTo(s * 16.5, 24); x.lineTo(s * 20, 32); x.fill(); f('#fff3c4'); rr(s * 15 - 4.5, -49, 9, 5, 2); f('#1d2733'); });
  f('#ee3b30'); rr(-14.5, -6, 29, 32, 5); f('rgba(255,255,255,.22)'); rr(-12, -4, 7, 28, 3);
}
function busShape(shadow) {                  // longer and boxier than the car, with roof units
  const f = c => { x.fillStyle = shadow ? '#000' : c; }, rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, r); x.fill(); };
  both(s => { f('#15171b'); rr(s * 19 - 3.5, -40, 7, 15, 2); rr(s * 19 - 3.5, 22, 7, 15, 2); rr(s * 23 - 2, -52, 4, 8, 1.5); });
  const g = x.createLinearGradient(-20, 0, 20, 0); g.addColorStop(0, '#ffd34d'); g.addColorStop(.5, '#ffb81c'); g.addColorStop(1, '#c98200');
  f(g); rr(-20, -60, 40, 120, 7); if (shadow) return;
  f('#1d2733'); rr(-17, -58, 34, 9, 3); rr(-14, 54, 28, 4, 1.5); both(s => rr(s * 18.2 - 1.3, -44, 2.6, 94, 1));
  f('#fff6df'); rr(-13.5, -44, 27, 94, 4); f('#c9ced6'); rr(-9, -34, 18, 20, 3); rr(-9, 16, 18, 20, 3); f('#8d96a3'); for (const y of [-29, -24, -19, 21, 26, 31]) rr(-6, y, 12, 1.8, .9); f('#ffb81c'); rr(-13.5, -4, 27, 9, 0);
}
function sprite(cam, q, fwd, size, shape, alpha, shadow) {
  const n = nrm(q), f = nrm(add(fwd, n, -dot(fwd, n))), r = cross(f, n), e = .004 * cam.d, o = project(cam, q), a = project(cam, add(q, f, e)), b = project(cam, add(q, r, e)); if (!o || !a || !b || o.hid) return;
  const k = size / 100 / Math.max(Math.hypot(a.x - o.x, a.y - o.y), Math.hypot(b.x - o.x, b.y - o.y));
  x.save(); x.globalAlpha = alpha; x.transform((b.x - o.x) * k, (b.y - o.y) * k, -(a.x - o.x) * k, -(a.y - o.y) * k, o.x, o.y);
  if (shadow) x.filter = 'blur(5px)'; shape(shadow); x.restore();
}
const fmt = n => Math.round(n).toLocaleString('en-US').replace(/,/g, ' ');
const inn = (t, a, b, f = .25) => ss(a, a + f, t) * (1 - ss(b - f, b, t));

/* end card: fixed label slots worked out once on the final framing, so nothing jitters or overlaps */
const slots = (() => {
  const cam = camera(DUR), sz = 21, used = [], res = {}; font(600, sz);
  const pts = Object.entries(P).map(([id, p]) => [id, project(cam, p.v)]), dots = pts.map(([, q]) => q);
  for (const [id, q] of pts.sort((a, b) => a[1].y - b[1].y)) {
    const w = x.measureText(P[id].name).width + sz * .74 * 1.5 + sz * 1.35, h = sz * 1.75; let best;
    for (const rad of [16, 34, 56, 84, 116, 150]) { for (const [ax, ay] of [[0, -1], [1, 0], [-1, 0], [1, -.7], [-1, -.7], [1, .7], [-1, .7], [0, 1]]) {
      const cx = q.x + ax * (rad + w / 2), cy = q.y + ay * (rad + h / 2), b = [cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4];
      if (b[0] < 24 || b[2] > W - 24 || used.some(o => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]) || dots.some(o => o.x > b[0] - 6 && o.x < b[2] + 6 && o.y > b[1] - 6 && o.y < b[3] + 6)) continue;
      best = { dx: cx - q.x, dy: cy + h / 2 - q.y, h, w, far: rad > 20 }; used.push(b); break; } if (best) break; }
    res[id] = best;
  } return res;
})();

function draw(t) {
  t = clamp(t, 0, DUR); const cam = camera(t), end = ss(OUT + .5, OUT + 1.1, t);
  const hl = isos.map(c => Math.max(0, ...events.filter(e => e.c === c).map(e => inn(t, e.t + .15, e.t + 1.75, .45))));
  for (const k of 'CFXU') gl.uniform3f(u(k), ...cam[k]); gl.uniform2f(u('fill'), hl[0], hl[1] || 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
  x.globalAlpha = 1; x.drawImage(glc, 0, 0); x.lineJoin = x.lineCap = 'round';

  for (const e of events) {                  // border draws itself on
    const dt = t - e.t, a = 1 - ss(1.35, 1.8, dt); if (dt < 0 || a <= 0) continue;
    for (const ring of borderV[e.c]) { const n = Math.ceil(ring.length * ss(0, .8, dt)); if (n < 2) continue; poly(cam, ring, n - 1, ring[n - 1]); x.globalAlpha = a; x.shadowColor = 'rgba(255,255,255,.7)'; x.shadowBlur = 10; x.strokeStyle = '#fff'; x.lineWidth = 5; x.stroke(); x.shadowBlur = 0; }
    const name = D.countries[e.c], n = Math.ceil(clamp(dt / .45) * name.length);
    font(700, 60); const w = x.measureText(name).width + 84; x.globalAlpha = a; x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = 16; flag(e.c, W / 2 - w / 2, 1619, 42); x.fillStyle = '#fff'; x.textAlign = 'left'; x.textBaseline = 'middle'; x.fillText(name.slice(0, n), W / 2 - w / 2 + 84, 1642); x.shadowBlur = 0; x.globalAlpha = 1;
  }

  const live = D.legs.find(L => t >= L.t0 && t < L.t1 + .22), lw = mix(6, 4.5, end);
  for (const L of D.legs) {                  // trails
    if (t < L.t0 || L.repeat) continue; const A = at(L, prog(L, t));
    if (L === live && L.mode === 'plane') { const g = nrm(A.p); poly(cam, L.ground, A.i, g); x.strokeStyle = 'rgba(0,0,0,.28)'; x.lineWidth = 7; x.stroke(); }
    poly(cam, L.pts, A.i, A.p); x.strokeStyle = 'rgba(0,0,0,.35)'; x.lineWidth = lw + 3; x.stroke(); x.strokeStyle = L.col; x.lineWidth = lw; x.stroke();
  }
  const seen = {}; for (const s of stops) if (t >= s.t && !(s.id in seen)) seen[s.id] = s.t; if (live && !(live.to in seen)) seen[live.to] = live.t0;
  for (const id in seen) { const p = project(cam, P[id].v); if (!p || p.hid) continue; const k = ss(0, .25, t - seen[id]); x.fillStyle = 'rgba(0,0,0,.4)'; x.beginPath(); x.arc(p.x, p.y, 10 * k, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.arc(p.x, p.y, 7 * k, 0, 7); x.fill(); }
  for (const s of stops) { const k = (t - s.t) / .55; if (k <= 0 || k >= 1) continue; const p = project(cam, P[s.id].v); if (!p || p.hid) continue; x.globalAlpha = 1 - k; x.strokeStyle = '#fff'; x.lineWidth = 4; x.beginPath(); x.arc(p.x, p.y, 10 + 46 * k, 0, 7); x.stroke(); x.globalAlpha = 1; }

  if (live) {                                // vehicle
    const L = live, s = prog(L, t), A = at(L, s), h = L.mode !== 'plane' ? .03 : .01, f = add(at(L, clamp(s + h)).p, at(L, clamp(s - h)).p, -1);
    const a = ss(L.t0, L.t0 + .14, t) * (1 - ss(L.t1 + .02, L.t1 + .22, t)), k = mix(.6, 1, a);
    const shape = L.mode === 'bus' ? busShape : carShape;
    if (L.mode === 'plane') { sprite(cam, nrm(A.p), f, 135 * k, planeShape, .3 * a, true); sprite(cam, A.p, f, 150 * k, planeShape, a); }
    else { sprite(cam, add(A.p, cam.X, .003 * cam.d), f, 92 * k, shape, .4 * a, true); sprite(cam, A.p, f, 90 * k, shape, a); }
  }

  const lab = {};                            // place labels
  stops.forEach((s, i) => { const L = D.legs[i], P0 = D.legs[i - 1], a = inn(t, P0 ? P0.t0 + .1 : s.t, L ? mix(L.t0, L.t1, .5) : OUT + .5); if (a > (lab[s.id]?.a || 0)) lab[s.id] = { a, below: s.below }; });
  for (const id in lab) { const p = project(cam, P[id].v); if (p && !p.hid) label(id, p.x, p.y + (lab[id].below ? 86 : -26), lab[id].a); }
  for (const s of stops) { const k = t - s.t; if (!s.km || k < 0 || k > .8) continue; const p = project(cam, P[s.id].v); if (!p) continue; font(700, 32); x.globalAlpha = inn(k, 0, .8, .2); x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = 8; x.fillStyle = '#fff'; x.fillText('+' + fmt(s.km) + ' km', p.x, p.y + (s.below ? 118 : 58) - 14 * ss(0, .3, k)); x.shadowBlur = 0; x.globalAlpha = 1; }

  if (end > 0) {                             // end card
    for (const id in P) { const s = slots[id], p = project(cam, P[id].v); if (!s || !p || p.hid) continue; const lx = p.x + s.dx, ly = p.y + s.dy; if (s.far) { x.globalAlpha = end * .75; x.strokeStyle = '#fff'; x.lineWidth = 1.5; x.beginPath(); x.moveTo(p.x, p.y); x.lineTo(clamp(p.x, lx - s.w / 2, lx + s.w / 2), clamp(p.y, ly - s.h, ly)); x.stroke(); } label(id, lx, ly, end, 21, false); }
    const k = 1 - Math.pow(1 - clamp((t - OUT - .6) / 1.5), 3), y = 1330 + 24 * (1 - end), seenC = new Set(stops.map(s => P[s.id].country)).size;
    x.globalAlpha = end; x.fillStyle = 'rgba(14,22,38,.72)'; x.beginPath(); x.roundRect(90, y, 900, 150, 26); x.fill();
    [[Object.keys(seen).length, 'PLACES'], [D.legs.length, 'TRIPS'], [seenC, seenC === 1 ? 'COUNTRY' : 'COUNTRIES'], [D.legs.reduce((s, l) => s + l.km, 0), 'KM']].forEach(([n, l], i) => { const X = 202 + i * 225; x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#fff'; font(700, 52); x.fillText(fmt(n * k), X, y + 78); x.fillStyle = 'rgba(255,255,255,.72)'; font(600, 22); x.fillText(l, X, y + 116); if (i) { x.fillStyle = 'rgba(255,255,255,.18)'; x.fillRect(X - 113, y + 36, 2, 78); } });
    font(600, 17); x.fillStyle = 'rgba(255,255,255,.6)'; x.textAlign = 'center'; x.fillText(CREDIT, W / 2, y + 186); x.globalAlpha = 1;
  }
}

/* ── player ── */
const q = new URLSearchParams(location.search), $ = i => document.getElementById(i); let t = +q.get('t') || 0, on = false, prev;
const show = () => { draw(t); $('seek').value = t / DUR; $('clock').textContent = '0:' + String(Math.floor(t)).padStart(2, '0'); };
const tick = n => { if (!on) return; t += Math.min(.1, (n - prev) / 1000); prev = n; if (t >= DUR) { t = DUR; on = false; $('play').textContent = 'Replay'; } show(); requestAnimationFrame(tick); };
$('play').onclick = () => { if (!on && t >= DUR) t = 0; on = !on; $('play').textContent = on ? 'Pause' : 'Play'; prev = performance.now(); requestAnimationFrame(tick); };
$('seek').oninput = e => { t = e.target.value * DUR; show(); };
show(); $('play').disabled = false; $('play').textContent = 'Play';
window.MAP = { draw, duration: DUR };
if (!q.has('render') && !matchMedia('(prefers-reduced-motion: reduce)').matches) $('play').click();
})();
