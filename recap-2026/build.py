"""python build.py --clips DIR --vhs DIR --fonts DIR --work DIR --audio FILE --out recap.mp4
VHS opening (vhs_scene.py frames, every 2nd) + 53 shots on the reference's cut points + one credits scroll + end card."""
import argparse, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from shots import SHOTS, CUTS, END
ap = argparse.ArgumentParser()
for k in 'clips vhs fonts work audio out cuts'.split(): ap.add_argument('--' + k)
a = ap.parse_args(); W = a.work; os.makedirs(W, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
def ff(*x): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *map(str, x)], check=True)
ENC = ['-an', '-r', 30, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 15, '-pix_fmt', 'yuv420p']
fr = [round(c * 30) for c in CUTS] + []
def start(clip, t, d):
    """nearest start to t whose window has no cut inside it"""
    cuts = [float(x) for x in open(f'{a.cuts}/{clip}.webm.txt')] if a.cuts else []
    for k in range(60):
        for s in ((k * .05), -(k * .05)):
            if t + s >= 0 and not any(t + s - .07 < c < t + s + d + .07 for c in cuts): return round(t + s, 2)
    print('no clean window', clip, t); return t
def shot(i):
    c, t, *r = SHOTS[i]; cx, cy, h = (r + [.5, .5, 1][len(r):]); n = (fr[i + 1] - fr[i]); src = f'{a.clips}/{c}.webm'
    sw, sh = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().split(',')[:2])
    ch = sh * h; cw = min(sw, ch * 9 / 16); ch = cw * 16 / 9; x = min(max(cx * sw - cw / 2, 0), sw - cw); y = min(max(cy * sh - ch / 2, 0), sh - ch)
    ff('-ss', start(c, t, n / 30), '-i', src, '-vf', f'fps=30,crop={cw:.0f}:{ch:.0f}:{x:.0f}:{y:.0f},scale=1080:1920:flags=lanczos,unsharp=5:5:.5,setsar=1,eq=contrast=1.04:saturation=.94:brightness=-.02', '-frames:v', n, *ENC, f'{W}/s{i:02d}.mp4')
assert len(SHOTS) >= len(CUTS) - 1, (len(SHOTS), len(CUTS))
SN = len(CUTS) - 1
with ThreadPoolExecutor(2) as ex: list(ex.map(shot, range(SN)))
# credits
page = open(f'{here}/credits.html').read().replace('FONTS', 'file://' + os.path.abspath(a.fonts))
open(f'{here}/_c.html', 'w').write(page)
js = f"""const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{here}/_c.html');await p.evaluate(()=>document.fonts.ready);
await p.locator('#roll').screenshot({{path:'{W}/roll.png',omitBackground:true}});await p.locator('#veil').screenshot({{path:'{W}/veil.png',omitBackground:true}});await p.locator('#end').screenshot({{path:'{W}/end.png'}});await b.close()}})()"""
subprocess.run(['node', '-e', js], check=True); os.remove(f'{here}/_c.html')
H = int(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=height', '-of', 'csv=p=0', f'{W}/roll.png'])); print('credits height', H)
# end card, opening, join
ff('-loop', 1, '-i', f'{W}/end.png', '-vf', f"zoompan=z='1+.0006*on':d=1:s=1080x1920:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':fps=30,format=yuv420p", '-frames:v', round(END * 30) - fr[-1], *ENC, f'{W}/end.mp4')
parts = [f's{i:02d}.mp4' for i in range(SN)] + ['end.mp4']
if a.vhs:
    ff('-framerate', 15, '-pattern_type', 'glob', '-i', f'{a.vhs}/f*.jpg', '-vf', "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,tpad=stop_mode=clone:stop_duration=1,scale=1080:1920:flags=lanczos,unsharp=5:5:.6,noise=alls=7:allf=t,setsar=1", '-frames:v', fr[0], *ENC, f'{W}/vhs.mp4')
else:
    ff('-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30', '-frames:v', fr[0], *ENC, f'{W}/vhs.mp4')
open(f'{W}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in ['vhs.mp4'] + parts))
ff('-f', 'concat', '-safe', 0, '-i', f'{W}/list.txt', '-c', 'copy', f'{W}/base.mp4')
t0, t1 = CUTS[0], CUTS[-1]
fc = (f"[0:v]eq=saturation=1.08:enable='between(t,{t0-.01},{t1-.01})'[g];[g][2:v]overlay=enable='between(t,{t0-.01},{t1-.01})'[d];"
      f"[d][1:v]overlay=x=0:y='1920-(1920+{H})*(t-{t0})/({t1-t0})':enable='between(t,{t0-.01},{t1-.01})':eval=frame,noise=alls=4:allf=t,format=yuv420p[v]")
cmd = ['-i', f'{W}/base.mp4', '-loop', 1, '-framerate', 30, '-i', f'{W}/roll.png', '-loop', 1, '-framerate', 30, '-i', f'{W}/veil.png']
if a.audio: cmd += ['-i', a.audio]; fc += f';[3:a]apad,afade=t=out:st={END-1.2}:d=1.2,loudnorm=I=-14:TP=-1.5[a]'
ff(*cmd, '-filter_complex', fc, '-map', '[v]', *(['-map', '[a]', '-c:a', 'aac', '-b:a', '192k', '-ar', 48000] if a.audio else []), '-t', END, '-r', 30, '-c:v', 'libx264', '-preset', 'faster', '-crf', 20, '-maxrate', '12M', '-bufsize', '20M', '-movflags', '+faststart', a.out)
