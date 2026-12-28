import bpy,bmesh,math,sys,json,random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wc
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
cam_k,light,out,scale,spp=args[0],args[1],args[2],float(args[3]),int(args[4]);lvl=float(args[5]) if len(args)>5 else 1.;patch=len(args)>6
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=bpy.context.collection
random.seed(3)
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [((v+.055)/1.055)**2.4 if v>.04 else v/12.92 for v in c]+[1]
def mat(n,col,rough=.5,metal=0,coat=0,bump=None,emit=0,sheen=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=srgb(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.2;b.inputs['Sheen Weight'].default_value=sheen
    if emit:b.inputs['Emission Color'].default_value=srgb(col);b.inputs['Emission Strength'].default_value=emit
    if bump:
        tc=t.nodes.new('ShaderNodeTexCoord');k,sc,st=bump
        if k=='leather':
            v=t.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=sc;v.feature='DISTANCE_TO_EDGE';n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=9;n1.inputs['Detail'].default_value=4;t.links.new(tc.outputs['Object'],v.inputs['Vector']);t.links.new(tc.outputs['Object'],n1.inputs['Vector'])
            r=t.nodes.new('ShaderNodeMapRange');r.inputs[2].default_value=.12;t.links.new(v.outputs['Distance'],r.inputs[0]);a=t.nodes.new('ShaderNodeBump');a.inputs['Strength'].default_value=st;a.inputs['Distance'].default_value=.0012;t.links.new(r.outputs[0],a.inputs['Height'])
            a2=t.nodes.new('ShaderNodeBump');a2.inputs['Strength'].default_value=.35;a2.inputs['Distance'].default_value=.012;t.links.new(n1.outputs[0],a2.inputs['Height']);t.links.new(a2.outputs[0],a.inputs['Normal']);t.links.new(a.outputs[0],b.inputs['Normal'])
        else:
            n1=t.nodes.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=sc;t.links.new(tc.outputs['Object'],n1.inputs['Vector']);a=t.nodes.new('ShaderNodeBump');a.inputs['Strength'].default_value=st;a.inputs['Distance'].default_value=.001;t.links.new(n1.outputs[0],a.inputs['Height']);t.links.new(a.outputs[0],b.inputs['Normal'])
    return m
RED=mat('red','#7d1226',.42,0,.12,('leather',420,.35));DEEP=mat('deep','#4a0a18',.5,0,.05,('leather',420,.3));CLOTH=mat('cloth','#f3e6d6',.9,0,0,('noise',900,.6),0,.4)
WALL=mat('wall','#e6d8c9',.42,0,.1,('noise',700,.12));TRIM=mat('trim','#d9a566',.24,1);DARK=mat('dark','#151113',.35,0,.2);GLOSS=mat('gloss','#050506',.08,0,1);BIN=mat('bin','#dccdbd',.38,0,.15);CARD=mat('card','#c9a878',.6);THREAD=mat('thread','#e8b48d',.7);CUR=mat('cur','#5d0e1f',.85,0,0,('noise',300,.3),0,.5)
WOOD=mat('wood','#3a1d12',.22,0,.9);nt=WOOD.node_tree;w=nt.nodes.new('ShaderNodeTexWave');w.inputs['Scale'].default_value=7;w.inputs['Distortion'].default_value=9;w.inputs['Detail'].default_value=4;cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.elements[0].color=srgb('#241009');cr.color_ramp.elements[1].color=srgb('#6b3a20');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(5,.6,5);nt.links.new(tc.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],w.inputs[0]);nt.links.new(w.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def add(me,m,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new(me.name,me);C.objects.link(o);o.location=loc;o.rotation_euler=rot;me.materials.append(m);return o
def rrect(w,h,r,n=12,taper=0):
    p=[]
    for cx,cz,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n);x=cx+r*math.cos(a);z=cz+r*math.sin(a);p.append((x*(1-taper*(z/h+.5)),z))
    return p
def slab(pts,d,m,loc,bev=.02,seg=6,rot=(0,0,0),puff=0):
    bm=bmesh.new();v=[bm.verts.new((x,-d/2,z)) for x,z in pts];f=bm.faces.new(v);bm.normal_update()
    r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,d,0),verts=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('slab');bm.to_mesh(me);bm.free();o=add(me,m,loc,rot);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(50)
    if puff:
        b.width=min(bev,d*.49)
    for p in me.polygons:p.use_smooth=True
    o.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=False
    return o
def cushion(w,h,d,m,loc,rot=(0,0,0),e=.32):
    # superellipsoid-ish pillow: soft like padded leather
    bm=bmesh.new();N=40;M=40;g=[]
    for s in(-1,1):
        rows=[]
        for i in range(N+1):
            row=[]
            for j in range(M+1):
                u=i/N*2-1;v=j/M*2-1;u2=math.copysign(1-(1-abs(u))**1.7,u);v2=math.copysign(1-(1-abs(v))**1.7,v)
                k=max(0,(1-abs(u2)**5)*(1-abs(v2)**5))**e;q=1-.06*(abs(u2)**6)*(abs(v2)**6)*1.0
                row.append(bm.verts.new((u2*w/2*q,s*d/2*k,v2*h/2*q)))
            rows.append(row)
        for i in range(N):
            for j in range(M):bm.faces.new((rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('cu');bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    return add(me,m,loc,rot)
def tube(pts,r,m,loc=(0,0,0),cyc=True):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,1)
    s.use_cyclic_u=cyc;o=bpy.data.objects.new('t',c);C.objects.link(o);o.location=loc;c.materials.append(m);return o
def stitch(pts,loc,step=.011):
    # thread dashes along a path
    pts=[Vector(p) for p in pts];acc=0
    segs=[]
    for a,b in zip(pts,pts[1:]):
        L=(b-a).length
        t=0
        while t<L:
            segs.append((acc+t,a+(b-a)*(t/L)));t+=.001
        acc+=L
    cu=bpy.data.curves.new('st','CURVE');cu.dimensions='3D';cu.bevel_depth=.0009;k=0
    while k*step<acc:
        q=[p for d,p in segs if k*step<=d<k*step+step*.6]
        if len(q)>1:
            s=cu.splines.new('POLY');s.points.add(1);s.points[0].co=(*q[0],1);s.points[1].co=(*q[-1],1)
        k+=1
    o=bpy.data.objects.new('st',cu);C.objects.link(o);o.location=loc;cu.materials.append(THREAD)
SW,SH,SZ=.435,.325,1.005   # screen
SY=.86                     # face of the seat back
def seat(x,main=True,y=SY):
    slab(rrect(.68,1.12,.14,taper=.05),.13,DEEP,(x,y+.085,.74),.05,8)
    tube([(a,-.0,b) for a,b in rrect(.665,1.105,.135,taper=.05)],.0045,TRIM,(x,y+.028,.74))
    cushion(.075,.80,.07,RED,(x-.291,y+.022,.77));cushion(.075,.80,.07,RED,(x+.291,y+.022,.77))
    cushion(.50,.085,.06,RED,(x,y+.022,1.232))
    cushion(.50,.36,.07,RED,(x,y+.028,.575))
    # head rest on two posts, with a linen cover
    for s in(-1,1):
        tube([(0,0,0),(0,0,.12)],.008,TRIM,(x+s*.09,y+.09,1.25),False)
    cushion(.40,.235,.12,RED,(x,y+.085,1.435));cushion(.27,.215,.124,CLOTH,(x,y+.083,1.440),e=.22)
    for s in(-1,1):
        r=.0125;bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.002,location=(x+s*.0145,y+.0195,1.40),rotation=(math.pi/2,0,0),vertices=48);bpy.context.object.data.materials.append(mat('l','#a90f2b',.7));bpy.ops.mesh.primitive_cylinder_add(radius=r*.45,depth=.003,location=(x+s*.0115,y+.0192,1.40),rotation=(math.pi/2,0,0),vertices=32);bpy.context.object.data.materials.append(CLOTH)
    # screen, set into a dark surround with a metal edge
    slab(rrect(SW+.052,SH+.052,.034),.05,DARK,(x,y+.024,SZ),.008,5);tube([(a,0,b) for a,b in rrect(SW+.050,SH+.050,.033)],.0022,TRIM,(x,y+.0,SZ))
    slab(rrect(SW+.016,SH+.016,.018),.012,GLOSS,(x,y-.002,SZ),.003,4)
    # knobs plate
    slab(rrect(.30,.064,.032),.018,DARK,(x,y-.004,.778),.005,4);tube([(a,0,b) for a,b in rrect(.30,.064,.032)],.0014,TRIM,(x,y-.0125,.778))
    for k in(-.075,.075):
        bpy.ops.mesh.primitive_cylinder_add(radius=.0205,depth=.012,location=(x+k,y-.016,.778),rotation=(math.pi/2,0,0),vertices=64);o=bpy.context.object;o.data.materials.append(TRIM);b=o.modifiers.new('b','BEVEL');b.width=.003;b.segments=4;b.limit_method='ANGLE'
        for q in o.data.polygons:q.use_smooth=len(q.vertices)==4
    # pocket
    cushion(.47,.24,.05,DEEP,(x,y-.018,.48));tube([(-.22,0,0),(.22,0,0)],.004,TRIM,(x,y-.036,.592),False)
    for s in(-1,1):stitch([(s*.291,0,-.36),(s*.291,0,.36)],(x,y-.0145,.77))
    stitch([(-.185,0,0),(.185,0,0)],(x,y-.0095,1.246));stitch([(-.185,0,0),(.185,0,0)],(x,y-.0095,1.217))
seat(0);seat(.78);
for yy in(1.95,):seat(0,y=yy);seat(.78,y=yy)
# side wall with real window cut-outs
WX=-.50;WZ,WH,WW=1.12,.43,.36
bpy.ops.mesh.primitive_cube_add(size=1,location=(WX-.016,1.6,1.0));wall=bpy.context.object;wall.scale=(.032,5.2,2.3);wall.data.materials.append(WALL)
def ring(w,h,r,n=20):return rrect(w,h,r,n)
holes=[]
for wy in(-.12,.98,2.08):
    pts=ring(WW,WH,.155);bm=bmesh.new();v=[bm.verts.new((-.1,a,b)) for a,b in pts];f=bm.faces.new(v);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(.2,0,0),verts=[e for e in r['geom'] if isinstance(e,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('h');bm.to_mesh(me);bm.free();o=add(me,DARK,(WX,wy,WZ));o.hide_render=True;m=wall.modifiers.new('b','BOOLEAN');m.object=o;m.solver='EXACT';o.hide_viewport=True;holes.append(o)
    tube([(0,a,b) for a,b in ring(WW+.012,WH+.012,.161)],.015,BIN,(WX+.002,wy,WZ));tube([(0,a,b) for a,b in ring(WW-.004,WH-.004,.153)],.0035,TRIM,(WX-.006,wy,WZ))
    tube([(0,a,b) for a,b in ring(WW+.10,WH+.13,.2)],.003,BIN,(WX+.0005,wy,WZ))
bv=wall.modifiers.new('n','BEVEL');bv.width=.004;bv.segments=3;bv.limit_method='ANGLE'
HO=bpy.data.materials.new('hold');HO.use_nodes=True;HO.node_tree.nodes.clear();a=HO.node_tree.nodes.new('ShaderNodeHoldout');b=HO.node_tree.nodes.new('ShaderNodeOutputMaterial');HO.node_tree.links.new(a.outputs[0],b.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=1,location=(WX-.034,1,1.1),rotation=(0,math.pi/2,0));p=bpy.context.object;p.scale=(1.6,5,1);p.data.materials.append(HO);p.visible_shadow=False;p.visible_diffuse=False;p.visible_glossy=False;p.visible_transmission=False
for wy in(.5,1.53):slab(rrect(.003,2.3,.001,2),.003,BIN,(WX+.001,wy,1.0),.001,1)
# side ledge, wood top
slab(rrect(.20,.05,.012),1.6,WOOD,(-.375,.55,.685),.006,4);slab(rrect(.19,.6,.02),1.55,WALL,(-.38,.55,.36),.01,4);tube([(0,-.8,0),(0,.8,0)],.003,TRIM,(-.2755,.55,.70),False)
# ceiling, bins, cove light
slab(rrect(.62,.34,.13),6,BIN,(-.33,2,1.93),.02,4);slab(rrect(.7,.34,.13),6,BIN,(1.25,2,1.93),.02,4);slab(rrect(4,.05,.01),6,WALL,(0,2,2.2),.01,3);slab(rrect(4,.05,.01),6,CUR,(0,2,-.02),.01,3)
warm=light=='lit'
COVE=mat('cove','#ffc98a',.5,emit=9 if warm else 3.2)
tube([(0,-1,0),(0,5,0)],.006,COVE,(-.085,0,1.80),False);tube([(0,-1,0),(0,5,0)],.006,COVE,(.94,0,1.80),False);tube([(0,-1,0),(0,3.4,0)],.004,COVE,(WX+.012,0,1.70),False)
# bulkhead and curtain ahead
slab(rrect(4,2.4,.01),.05,WALL,(0,3.4,1.0),.01,2)
for i in range(26):
    c=slab(rrect(.055,2.1,.02),.05,CUR,(.18+i*.042,3.30+.018*math.sin(i*1.9),1.0),.015,3)
def disc(r,x,z,m,y=3.37):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.012,location=(x,y,z),rotation=(math.pi/2,0,0),vertices=64);bpy.context.object.data.materials.append(m)
for s in(-1,1):disc(.075,-.17+s*.085,1.64,TRIM);disc(.034,-.17+s*.066,1.64,DEEP,3.36)
# the drink
def lathe(prof,m,loc):
    bm=bmesh.new();N=72;R=[]
    for r,z in prof:R.append([bm.verts.new((r*math.cos(i/N*6.28318),r*math.sin(i/N*6.28318),z)) for i in range(N)])
    for a,b in zip(R,R[1:]):
        for i in range(N):bm.faces.new((a[i],a[(i+1)%N],b[(i+1)%N],b[i]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('g');bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    return add(me,m,loc)
def gl(n,col,ior,rough=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=srgb(col);b.inputs['Transmission Weight'].default_value=1;b.inputs['Roughness'].default_value=rough;b.inputs['IOR'].default_value=ior;return m
G=gl('glass','#ffffff',1.45);LQ=gl('champ','#ffb93e',1.33);b=LQ.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=srgb('#ff9d1e');b.inputs['Emission Strength'].default_value=.22
gp=(-.352,.775,.711)
def bowl(z):# inner radius at height
    t=max(0,min(1,(z-.105)/.058));return .0025+.0445*(t**.42)
out_=[(0,0),(.032,0),(.033,.0015),(.012,.004),(.0035,.012),(.003,.06),(.0035,.098)]+[(bowl(.105+.058*i/16)+.0011,.1038+.0595*i/16) for i in range(1,17)];inn=[(bowl(.105+.058*i/16),.105+.058*i/16) for i in range(16,-1,-1)]+[(0,.105)]
lathe(out_+inn,G,gp)
if lvl>.03:
    top=.106+.046*lvl;pr=[(0,.1052)]+[(bowl(.105+(top-.105)*i/16)-.0002,.1052+(top-.1052)*i/16) for i in range(1,17)]+[(0,top)];lathe(pr,LQ,gp)
# lighting
def area(loc,rot,sx,sy,e,col,cam=False):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=srgb(col)[:3];o=bpy.data.objects.new('a',l);C.objects.link(o);o.location=loc;o.rotation_euler=rot;o.visible_camera=False;o.visible_glossy=cam;return o
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=srgb('#6f8fd6');S.world.node_tree.nodes['Background'].inputs[1].default_value=.05
for wy in(-.12,.98,2.08):area((WX-.028,wy,WZ+.02),(0,math.radians(-100),0),.36,.24,2.6 if not warm else 2,'#8fb0ff',True)
area((0,SY-.02,SZ),(math.radians(-90),0,0),SW,SH,.55,'#ffdcc0');area((.78,SY-.02,SZ),(math.radians(-90),0,0),SW,SH,.5,'#b9cfff')
if warm:
    area((.1,.1,1.98),(math.radians(28),0,0),.5,.3,13,'#ffd9ad',True);area((.45,1.6,2.1),(0,0,0),.6,3,16,'#ffd2a0');area((-.1,-.5,1.7),(math.radians(70),0,0),.8,.5,5,'#ffe2c4')
else:
    area((.05,-.1,1.95),(math.radians(33),0,0),.35,.2,2.6,'#ffc48c',True);area((.45,2.2,2.1),(0,0,0),.5,2,2.4,'#ffb070')
# camera
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;cam.sensor_fit='HORIZONTAL';cam.clip_start=.01
if cam_k=='p':RX,RY=1240,2160;co.location=(.0,-.02,1.17);yaw,pit,hf=11,-7,59
else:RX,RY=2000,1250;co.location=(.05,-.12,1.17);yaw,pit,hf=15,-6,80
cam.angle=math.radians(hf);co.rotation_euler=(math.radians(90+pit),0,math.radians(yaw))
S.render.resolution_x=RX;S.render.resolution_y=RY;S.render.resolution_percentage=int(scale*100);bpy.context.view_layer.update()
def P(v):
    q=wc(S,co,Vector(v));return [round(q.x,5),round(1-q.y,5)]
geo={'ar':RX/RY,'screen':[P((s*SW/2,SY-.0085,SZ+t*SH/2)) for s,t in((-1,1),(1,1),(1,-1),(-1,-1))],'hole':[P((WX-.016,.98+a,WZ+b)) for a,b in ring(WW,WH,.155,6)],'knobs':[P((k,SY-.013,.778)) for k in(-.075,.075)],'knob_r':P((.02,SY-.013,.778))[0]-P((0,SY-.013,.778))[0],'glass':[P((gp[0]+a,gp[1],gp[2]+z)) for a in(-.06,.06) for z in(-.02,.185)],'top':P((0,SY+.02,1.56)),'seatL':P((-.3,SY,1)),'seatR':P((.3,SY,1))}
if out=='geo':print('GEO',json.dumps(geo));sys.exit()
S.render.engine='CYCLES';c=S.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=8;c.transmission_bounces=8;c.caustics_refractive=False;c.caustics_reflective=False;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=1.15 if not warm else .35
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.threads_mode='AUTO';S.render.filepath=out
if patch:
    xs=[p[0] for p in geo['glass']];ys=[p[1] for p in geo['glass']];S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x,S.render.border_max_x=min(xs),max(xs);S.render.border_min_y,S.render.border_max_y=1-max(ys),1-min(ys)
bpy.ops.render.render(write_still=True)
