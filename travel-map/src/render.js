// node src/render.js out.mp4 [fps=30] [workers=4]   |   node src/render.js --stills dir t1 t2 …
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), { spawnSync } = require('child_process'), os = require('os');
const root = path.join(__dirname, '..'), a = process.argv.slice(2);
(async () => {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, 'http://x').pathname)); if (!f.startsWith(root)) return r.writeHead(403).end(); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg' }[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
  const url = `http://localhost:${srv.address().port}/index.html?render&v=${process.env.V || ''}`;
  const open = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); p.on('pageerror', e => { console.error(e); process.exit(1); }); p.on('console', m => m.type() === 'error' && console.error(m.text())); await p.goto(url); await p.waitForFunction('window.MAP', null, { timeout: 120000 }); return p; };
  const grab = async (p, t, f) => { const s = await p.evaluate(t => { MAP.draw(t); return document.getElementById('out').toDataURL('image/jpeg', .96); }, t); fs.writeFileSync(f, Buffer.from(s.split(',')[1], 'base64')); };
  if (a[0] === '--stills') { const p = await open(); console.log('duration', await p.evaluate('MAP.duration')); fs.mkdirSync(a[1], { recursive: true }); let i = 0; for (const t of a.slice(2)) await grab(p, +t, `${a[1]}/${String(i++).padStart(3, '0')}.jpg`); process.exit(); }
  const fps = +a[1] || 30, k = +a[2] || 4, dir = fs.mkdtempSync(path.join(os.tmpdir(), 'map-')), ps = await Promise.all(Array.from({ length: k }, open)), n = Math.round(await ps[0].evaluate('MAP.duration') * fps); let i = 0;
  await Promise.all(ps.map(async p => { while (i < n) { const j = i++; await grab(p, j / fps, `${dir}/${String(j).padStart(5, '0')}.jpg`); if (j % 100 === 0) console.log(j, '/', n); } }));
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', fps, '-i', `${dir}/%05d.jpg`, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', a[0]], { stdio: 'inherit' });
  fs.rmSync(dir, { recursive: true }); process.exit(r.status);
})();
