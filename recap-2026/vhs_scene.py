"""Owled 2026 recap: the VHS opening, rendered in Blender (pip install bpy).
python vhs_scene.py --fonts DIR --out DIR --frames 0-155 --res 540 --samples 24
A crimson owl wing loads the tape and presses play. 30 fps, 5.2 s."""
import argparse, math, random, bpy
from mathutils import Vector
ap = argparse.ArgumentParser()
ap.add_argument('--fonts'); ap.add_argument('--out'); ap.add_argument('--frames', default='0-155')
ap.add_argument('--res', type=int, default=540); ap.add_argument('--samples', type=int, default=24); ap.add_argument('--threads', type=int, default=4); ap.add_argument('--step', type=int, default=1)
a = ap.parse_args()
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def srgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]

def mat(name, col, rough=.5, metal=0, emit=0, bump=0, scale=60, sheen=0, wood=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = srgb(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = srgb(col); b.inputs['Emission Strength'].default_value = emit
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if bump or wood:
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector'])
        if wood:
            mp.inputs['Scale'].default_value = wood
            r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .7
            r.color_ramp.elements[0].color = [x * .3 for x in srgb(col)[:3]] + [1]; r.color_ramp.elements[1].color = srgb(col)
            nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump or .15; bp.inputs['Distance'].default_value = .01
        nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def feather_mat(name, col):
    m = mat(name, col, .85, sheen=.25); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'barb'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = 1; mx.inputs[6].default_value = srgb(col); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    return m

M = dict(
    vcr=mat('vcr', '#1b1a1a', .42, bump=.12, scale=220), face=mat('face', '#121111', .22), btn=mat('btn', '#2b2928', .4),
    hole=mat('hole', '#020202', .9), tape=mat('tape', '#171616', .38, bump=.15, scale=160), paper=mat('paper', '#efe3cc', .85, bump=.08, scale=40),
    ink=mat('ink', '#17120f', .8), red=mat('red', '#cf1134', .6), reel=mat('reel', '#e9e2d4', .5), glass=mat('glass', '#3a332c', .12),
    wood=mat('wood', '#7a4526', .45, wood=(.6, 9, 9), scale=3), wall=mat('wall', '#6d3a1d', .55, wood=(9, 9, .5), scale=2.2),
    tv=mat('tv', '#b9ab93', .5), scr=mat('scr', '#6f7a78', .12), grey=mat('grey', '#bdb4a6', .6), led=mat('led', '#ff3b1f', .5, emit=9), amber=mat('amber', '#ffb43b', .5, emit=5),
    fA=feather_mat('fA', '#b80f2e'), fB=feather_mat('fB', '#8e0c25'), fC=feather_mat('fC', '#6a0a1d'), quill=mat('quill', '#c98f3a', .6))

def box(name, size, loc, m, bev=.02, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
        for p in o.data.polygons: p.use_smooth = True
        o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

def cyl(r, d, loc, m, rot=(0, 0, 0), parent=None, v=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=v); o = bpy.context.object
    o.data.materials.append(m)
    if parent: o.parent = parent
    return o

fonts = {k: bpy.data.fonts.load(f'{a.fonts}/{f}') for k, f in dict(marker='marker.ttf', anton='Anton.ttf', vcr='vcr.ttf').items()}
def text(s, size, loc, rot, m, font='marker', parent=None, spacing=1):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.font = fonts[font]; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0012
    c.space_character = spacing; c.space_line = .82
    o = bpy.data.objects.new('t', c); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; c.materials.append(m)
    if parent: o.parent = parent
    return o
FRONT = (math.pi / 2, 0, 0)

# ── the VCR ──
SX, SZ, SW, SH = -.75, .67, 2.06, .37
body = box('vcr', (4.7, 3, 1.0), (0, 1.5, .5), M['vcr'], .035)
cut = box('cut', (SW, 2.4, SH), (SX, 1.0, SZ), M['hole'], 0); cut.hide_render = True
bo = body.modifiers.new('slot', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
body.modifiers.move(len(body.modifiers) - 1, 0)
box('back', (SW, .02, SH), (SX, 2.1, SZ), M['hole'], 0)
flap = box('flap', (SW - .02, .025, SH - .02), (0, 0, -(SH - .02) / 2), M['face'], .006)
hinge = bpy.data.objects.new('hinge', None); sc.collection.objects.link(hinge); hinge.location = (SX, .03, SZ + SH / 2 - .01); flap.parent = hinge
box('panel', (1.5, .02, .37), (1.36, -.005, .67), M['face'], .008)
text('OWLED', .15, (-1.52, -.012, .405), FRONT, M['grey'], 'anton', spacing=1.1)
text('HI-FI  STEREO', .075, (.02, -.012, .4), FRONT, M['grey'], 'vcr')
clock = text('12:00', .27, (1.36, -.02, .665), FRONT, M['amber'], 'vcr'); play_t = text('PLAY', .27, (1.36, -.02, .665), FRONT, M['amber'], 'vcr')
btns = {}
for i, l in enumerate(['REW', 'PLAY', 'STOP', 'F.FWD', 'PAUSE', 'REC']):
    x = -1.5 + i * .46
    btns[l] = box('b' + l, (.42, .1, .14), (x, -.02, .165), M['btn'], .015)
    text(l, .068, (x, -.012, .285), FRONT, M['grey'], 'vcr')
led = cyl(.02, .02, (-1.04, -.012, .345), M['led'], FRONT)
plit = text('PLAY', .068, (-1.04, -.014, .285), FRONT, M['amber'], 'vcr')
cyl(.09, .06, (1.75, -.03, .19), M['btn'], FRONT); cyl(.09, .06, (2.03, -.03, .19), M['btn'], FRONT)

# ── the room ──
box('shelf', (14, 5, .3), (0, 1.3, -.17), M['wood'], .03)
box('under', (14, .5, 3), (0, 3.0, -1.9), M['wall'], 0)
box('wall', (16, .1, 12), (0, 4.4, 3), M['wall'], 0)
box('top', (4.4, 2.6, .05), (0, 1.6, 1.03), M['vcr'], .02)
box('tv', (3.7, 2.2, 3.0), (-.75, 2.35, 2.6), M['tv'], .12); box('bez', (2.55, .06, 2.1), (-1.1, 1.24, 2.7), M['face'], .1)
s = box('scr', (2.35, .1, 1.9), (-1.1, 1.23, 2.7), M['scr'], .09)
for k in range(9): box('g', (.62, .02, .035), (.62, 1.24, 2.1 + k * .09), M['face'], 0)
cyl(.14, .08, (.62, 1.23, 3.45), M['btn'], FRONT); cyl(.03, .04, (.85, 1.23, 1.45), M['led'], FRONT)

# ── the tape: 1.87 x 1.02 x .25, label side up (+z), spine to camera (-y) ──
T = bpy.data.objects.new('tape', None); sc.collection.objects.link(T)
box('shell', (1.87, 1.02, .25), (0, 0, 0), M['tape'], .022, T)
for sx in (-1, 1):
    box('win', (.42, .5, .01), (sx * .66, .08, .127), M['glass'], .004, T)
    cyl(.17, .008, (sx * .66, .08, .131), M['reel'], parent=T); cyl(.075, .012, (sx * .66, .08, .133), M['tape'], parent=T)
    for k in range(6):
        t = k * math.pi / 3; box('tooth', (.045, .03, .012), (sx * .66 + .065 * math.cos(t), .08 + .065 * math.sin(t), .134), M['reel'], 0, T).rotation_euler[2] = t
box('label', (.84, .62, .006), (0, .06, .127), M['paper'], .002, T)
box('stripe', (.84, .075, .007), (0, -.2, .1275), M['red'], .001, T)
text('OWLED', .062, (0, -.2, .1325), (0, 0, 0), M['paper'], 'anton', T, 1.2)
text('2026\nRECAP', .215, (0, .115, .132), (0, 0, .045), M['ink'], parent=T)
box('spine', (1.45, .006, .17), (0, -.511, 0), M['paper'], .002, T)
box('sred', (.11, .007, .17), (-.67, -.5115, 0), M['red'], .001, T)
text('OWLED 2026 RECAP', .118, (.05, -.517, .0), FRONT, M['ink'], parent=T)

# ── the wing ──
def feather(L, W, m, parent, loc, rot, curl=.25):
    U, V = 90, 22; vs, fs, cols = [], [], []; ph = random.uniform(0, 9)
    for i in range(U + 1):
        u = i / U; w = W * (min(1, u / .12) ** .6) * (max(0, 1 - max(0, (u - .62) / .38) ** 2.2)) ** .55
        w *= 1 - .05 * abs(math.sin(u * 31 + ph)) - .07 * (math.sin(u * 13 + ph * 2) > .93)
        for j in range(V + 1):
            v = j / V * 2 - 1
            st = math.sin((u * 60 - abs(v) * 9) * 2.6 + ph) ; barb = .004 * st * abs(v)
            g = (.62 + .26 * st + random.uniform(-.1, .1)) * (.75 + .4 * u) * (.7 if abs(v) < .06 else 1); cols.append((g, g, g, 1))
            vs.append((-u * L, v * w - .05 * W * math.sin(u * 3), .10 * W * (1 - v * v) - curl * u * u * L * .5 + barb))
    for i in range(U):
        for j in range(V):
            q = i * (V + 1) + j; fs.append((q, q + 1, q + V + 2, q + V + 1))
    me = bpy.data.meshes.new('f'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('f', me); sc.collection.objects.link(o)
    ca = me.color_attributes.new('barb', 'FLOAT_COLOR', 'POINT')
    for q, c in enumerate(cols): ca.data[q].color = c
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); sm = o.modifiers.new('s', 'SOLIDIFY'); sm.thickness = .018
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    c = bpy.data.curves.new('q', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0055; sp = c.splines.new('POLY'); sp.points.add(11)
    for k in range(12):
        u = k / 11 * .9; sp.points[k].co = (-u * L, -.05 * W * math.sin(u * 3), .10 * W - curl * u * u * L * .5 + .012, 1)
    c.materials.append(M['quill']); qo = bpy.data.objects.new('q', c); sc.collection.objects.link(qo); qo.parent = o
Wg = bpy.data.objects.new('wing', None); sc.collection.objects.link(Wg)
# origin = the gripping tip. long primaries on top, one thumb feather below, coverts further up the arm
for k, (y, L, r) in enumerate([(-.36, 1.5, .30), (-.14, 1.75, .13), (.08, 1.85, -.02), (.29, 1.7, -.17)]):
    feather(L, .19, M['fA'] if k % 2 else M['fB'], Wg, (1.52, y * 1.25 + .1, .30 + .015 * k), (0, .05, r * -.8), .16)
feather(1.3, .2, M['fB'], Wg, (1.5, -.1, -.38), (math.pi, -.12, .12), .12)
for row in range(3):
    for k in range(6):
        feather(.95, .24, [M['fA'], M['fB'], M['fC']][(row + k) % 3], Wg, (1.95 + row * .42, -.62 + k * .25, .40 + row * .06 - .05 * abs(k - 2.5)), (random.uniform(-.1, .1), .1, (k - 2.5) * -.13 + random.uniform(-.05, .05)), .2)
arm = bpy.data.objects.new('armm', bpy.data.meshes.new('armm'))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(3.0, 0, .05)); arm = bpy.context.object; arm.scale = (1.6, .72, .36); arm.data.materials.append(M['ink']); arm.parent = Wg
for p in arm.data.polygons: p.use_smooth = True

# ── animation (seconds) ──
def key(o, path, pts, idx=-1):
    for t, v in pts:
        if idx < 0: setattr(o, path, v)
        else:
            c = list(getattr(o, path)); c[idx] = v; setattr(o, path, c)
        o.keyframe_insert(path, index=idx, frame=t * 30)
r = math.radians
IN = SZ - .01
key(T, 'location', [(0, (-.72, -1.55, .78)), (.75, (-.74, -1.5, .8)), (1.75, (SX, -1.12, IN)), (2.35, (SX, -.62, IN)), (3.0, (SX, .3, IN)), (3.35, (SX, .62, IN))])
key(T, 'rotation_euler', [(0, (r(62), r(-5), r(7))), (.75, (r(60), r(-2), r(4))), (1.6, (r(6), 0, r(1))), (1.9, (0, 0, 0))])
key(hinge, 'rotation_euler', [(2.1, (0, 0, 0)), (2.45, (r(82), 0, 0)), (3.3, (r(82), 0, 0)), (3.5, (0, 0, 0))])
from mathutils import Euler
TIP = Vector((1.52 - 1.85, .2 - .05 * .19 * math.sin(3), .33 - .16 * 1.85 * .5))
def at(t, target, rot): return (t, tuple(Vector(target) - Euler(rot).to_matrix() @ TIP))
PR = (r(12), r(8), r(-52))
key(Wg, 'location', [(0, (.12, -1.62, .82)), (.75, (.10, -1.58, .82)), (1.75, (SX + .93, -1.2, IN)), (2.35, (SX + .93, -.78, IN)), (2.9, (SX + .8, -.5, IN + .02)), (3.3, (.75, -1.1, .55)), (3.75, (-.1, -1.1, .5)), at(4.25, (-1.0, -.42, .3), PR), at(4.48, (-1.04, -.09, .18), PR), at(4.6, (-1.04, -.045, .165), PR), at(4.8, (-1.04, -.045, .165), PR), at(5.2, (-.98, -.3, .24), PR)])
key(Wg, 'rotation_euler', [(0, (r(42), r(-6), r(-10))), (.75, (r(40), r(-4), r(-12))), (1.75, (r(4), 0, r(-14))), (2.9, (0, r(4), r(-24))), (3.75, (r(10), r(10), r(-48))), (4.25, PR), (5.2, PR)])
key(btns['PLAY'], 'location', [(4.48, -.02), (4.6, .028), (4.95, .028)], 1)
for o, vis in ((clock, lambda t: t < 4.6), (play_t, lambda t: t >= 4.6), (led, lambda t: t >= 4.6), (plit, lambda t: t >= 4.6)):
    for t in (0, 4.6): o.hide_render = not vis(t); o.keyframe_insert('hide_render', frame=t * 30)

# ── light + camera ──
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area((-3.6, -3.2, 4.2), (-.5, 0, .5), 1.6, 240, (1, .74, .5))
area((1.5, -6, 1.2), (-.6, 0, .4), 3, 120, (1, .68, .45))
area((2.4, 2.6, 4.6), (1.5, 4.4, 2.6), .8, 90, (1, .55, .25))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.09, .05, .03, 1); bg.inputs[1].default_value = .5
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 48; cam.dof.use_dof = True; cam.dof.aperture_fstop = .5
foc = bpy.data.objects.new('foc', None); sc.collection.objects.link(foc); cam.dof.focus_object = foc
tr = co.constraints.new('TRACK_TO'); tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
key(co, 'location', [(0, (-1.75, -6.1, 1.75)), (2.4, (-1.6, -5.7, 1.65)), (3.5, (-1.6, -5.3, 1.45)), (5.2, (-1.7, -4.6, 1.3))])
key(tgt, 'location', [(0, (-.62, -.9, .98)), (2.4, (-.62, 0, .85)), (3.4, (-.66, 0, .72)), (4.4, (-.78, 0, .5)), (5.2, (-.8, 0, .48))])
key(foc, 'location', [(0, (-.7, -1.75, .8)), (.8, (-.7, -1.75, .8)), (1.75, (-.7, -1.65, .7)), (2.6, (-.7, -.9, .7)), (3.3, (-.7, 0, .6)), (5.2, (-.95, -.1, .3))])

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = a.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5; cy.sample_clamp_indirect = 4
sc.render.resolution_x = a.res; sc.render.resolution_y = a.res * 16 // 9; sc.render.fps = 30
sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads; sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
for part in a.frames.split(','):
    p = part.split('-'); lo, hi = int(p[0]), int(p[-1])
    for f in range(lo, hi + 1, a.step):
        sc.frame_set(f); sc.render.filepath = f'{a.out}/f{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
