"""python build.py --clips DIR --vhs DIR --fonts DIR --work DIR --audio FILE --out recap.mp4
VHS opening (vhs_scene.py frames, every 2nd) + 53 shots (video or stills, HDR or rotated) on the reference's cut points + one credits scroll + end card."""
import argparse, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from shots import SHOTS, CUTS, END
ap = argparse.ArgumentParser()
for k in 'clips vhs fonts work audio out'.split(): ap.add_argument('--' + k)
a = ap.parse_args(); W = a.work; os.makedirs(W, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__))
def ff(*x): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *map(str, x)], check=True)
ENC = ['-an', '-r', 30, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', 15, '-pix_fmt', 'yuv420p']
fr = [round(c * 30) for c in CUTS] + []
HLG = 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,'
def find(c): return next(f'{a.clips}/{c}{e}' for e in ('.mp4', '.MOV', '.MP4', '.webm', '.jpg', '.png') if os.path.exists(f'{a.clips}/{c}{e}'))
def shot(i):
    c, t, date, *r = SHOTS[i]; cx, cy, h = (r + [.5, .5, 1][len(r):]); n = fr[i + 1] - fr[i]; src = find(c); still = src[-3:] in ('jpg', 'png')
    # expressions, not numbers: ffmpeg has already applied the phone's rotation when crop runs
    crop = f"crop='min(iw,ih*{h}*9/16)':'min(ih*{h},iw*16/9)':'min(max({cx}*iw-ow/2,0),iw-ow)':'min(max({cy}*ih-oh/2,0),ih-oh)'"
    look = 'unsharp=5:5:.5,setsar=1,eq=contrast=1.04:saturation=.98:brightness=-.015'
    if still:
        vf = f"{crop},scale=2160:3840:flags=lanczos,zoompan=z='1+.004*on':d={n}:s=1080x1920:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':fps=30,{look}"; pre = ['-i', src]
    else:
        tr = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer', '-of', 'csv=p=0', src]).decode()
        vf = f"fps=30,{crop},{HLG if 'b67' in tr else ''}scale=1080:1920:flags=lanczos,{look}"; pre = ['-ss', t, '-i', src]
    y = 1330
    for k, s in enumerate(date.split()): vf += f",drawtext=fontfile={a.fonts}/vcr.ttf:text='{s}':fontsize=62:fontcolor=0xfff3e2:shadowcolor=black@.8:shadowx=3:shadowy=3:x=52:y={y + k * 54}"
    ff(*pre, '-vf', vf, '-frames:v', n, *ENC, f'{W}/s{i:02d}.mp4')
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
