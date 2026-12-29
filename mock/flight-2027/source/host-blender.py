# Air host, built from CC0 MakeHuman data. usage: host.py <smile|blink|talk1|talk2> <out.png> <scale> <spp> [hair id] [lit]
import bpy,bmesh,math,sys,json,gzip,struct,os
import numpy as np
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__));A=H+'/as_/';M=H+'/mp_/'
fr,out,scale,spp=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);hair=sys.argv[5] if len(sys.argv)>5 else 'rehmanpolanski_hair_bun_brown';view=sys.argv[6] if len(sys.argv)>6 else ''
def pack(f):
    b=gzip.open(A+f+'.pack').read();n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);d=(8+n+3)//4*4;T={'Uint32Array':'<u4','Float32Array':'<f4','Uint8Array':'u1','Uint16Array':'<u2'}
    return h['meta'],{a['name']:np.frombuffer(b,T[a['type']],a['length'],d+a['offset']) for a in h['arrays']}
meta,B=pack('base');V=B['positions'].reshape(-1,3).astype(float).copy()
def tgt(p,w):
    f=M+p;o=gzip.open(f+'.target.gz','rt') if os.path.exists(f+'.target.gz') else open(f+'.target')
    for l in o:
        if l[0] in'#\n':continue
        a=l.split();V[int(a[0])]+=w*np.array([float(a[1]),float(a[2]),float(a[3])])
m='mpfb2/targets/'
def EX():
    for k,w in XT.items():
        if os.path.exists(M+m+k+'.target.gz'):tgt(m+k,w)
        else:print('no',k)
XT={'torso/torso-scale-horiz-decr':.55,'neck/neck-scale-vert-incr':.35,'eyes/l-eye-scale-incr':.3,'eyes/r-eye-scale-incr':.3,'mouth/mouth-scale-vert-incr':.25,'head/head-scale-horiz-decr':.25,'chin/chin-width-decr':.4,'torso/measure-shoulder-dist-decr':.7,'arms/measure-upperarm-circ-decr':.5,'arms/l-upperarm-shoulder-muscle-decr':.6,'arms/r-upperarm-shoulder-muscle-decr':.6,'mouth/mouth-lowerlip-volume-incr':.3,'cheek/l-cheek-bones-incr':.25,'cheek/r-cheek-bones-incr':.25}
for r,w in(('asian',.25),('caucasian',.55),('african',.2)):tgt(m+f'macrodetails/{r}-female-young',w)
tgt(m+'macrodetails/universal-female-young-averagemuscle-averageweight',.2);tgt(m+'macrodetails/universal-female-young-minmuscle-minweight',.35);tgt(m+'macrodetails/universal-female-young-averagemuscle-minweight',.45)
tgt(m+'macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions',.7)
tgt(m+'head/head-oval',.35);tgt(m+'nose/nose-scale-horiz-decr',.35);EX()
fu='faceunits01/targets/faceunits/'
U={'smile':dict(mouthSmileLeft=1.15,mouthSmileRight=1.1,cheekSquintLeft=.5,cheekSquintRight=.5,browInnerUp=.35,browOuterUpLeft=.2,browOuterUpRight=.2),
 'blink':dict(mouthSmileLeft=1.15,mouthSmileRight=1.1,cheekSquintLeft=.5,cheekSquintRight=.5,browInnerUp=.35,browOuterUpLeft=.2,browOuterUpRight=.2,eyeBlinkLeft=.97,eyeBlinkRight=.97),
 'talk1':dict(mouthSmileLeft=.85,mouthSmileRight=.85,cheekSquintLeft=.25,cheekSquintRight=.25,jawOpen=.15,mouthLowerDownLeft=.15,mouthLowerDownRight=.15,browInnerUp=.6,browOuterUpLeft=.45,browOuterUpRight=.45),
 'talk2':dict(mouthSmileLeft=.75,mouthSmileRight=.75,cheekSquintLeft=.25,cheekSquintRight=.25,jawOpen=.1,mouthFunnel=.22,browInnerUp=.45,browOuterUpLeft=.3,browOuterUpRight=.3)}[fr]
for k,w in U.items():tgt(fu+k,w)
R=V.copy()
# pose: rotate joints, then blend the skin
bones=meta['bones'];J=meta['joints'];idx={b['name']:i for i,b in enumerate(bones)};jp=lambda n:R[J[n]].mean(0)
def rot(ax,deg):
    a=math.radians(deg);c,s=math.cos(a),math.sin(a);x,y,z=np.array(ax)/np.linalg.norm(ax);return np.array([[c+x*x*(1-c),x*y*(1-c)-z*s,x*z*(1-c)+y*s],[y*x*(1-c)+z*s,c+y*y*(1-c),y*z*(1-c)-x*s],[z*x*(1-c)-y*s,z*y*(1-c)+x*s,c+z*z*(1-c)]])
P={}
def both(n,ax,d):
    P[n+'.L']=rot(ax,d)@P.get(n+'.L',np.eye(3));P[n+'.R']=rot((ax[0],-ax[1],-ax[2]),d)@P.get(n+'.R',np.eye(3))
both('shoulder01',(0,0,1),-6);both('upperarm01',(0,0,1),-28);both('upperarm01',(1,0,0),12);both('lowerarm01',(1,0,0),-62);both('lowerarm01',(0,1,0),-52)
P['neck02']=rot((0,1,0),-7);P['head']=rot((0,0,1),4)@rot((0,1,0),-9)@rot((1,0,0),4)
P['spine03']=rot((0,1,0),6)
G=[None]*len(bones);done=set()
def solve(i):
    if G[i] is not None:return G[i]
    b=bones[i];h=jp(b['head']);r=P.get(b['name'],np.eye(3));L=np.eye(4);L[:3,:3]=r;L[:3,3]=h-r@h
    G[i]=(solve(idx[b['parent']])@L) if b.get('parent') else L;return G[i]
for i in range(len(bones)):solve(i)
Garr=np.array(G);W=np.zeros((len(V),len(bones)));o=B['wOff']
for v in range(len(V)):
    W[v,B['wBone'][o[v]:o[v+1]]]+=B['wVal'][o[v]:o[v+1]]
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
def skin(p,w):
    T=np.einsum('vb,bij->vij',w,Garr);return np.einsum('vij,vj->vi',T[:,:3,:3],p)+T[:,:3,3]
bl=lambda p:np.stack([p[:,0],-p[:,2],p[:,1]],1)*.1
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;C=bpy.context.collection
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [((v+.055)/1.055)**2.4 if v>.04 else v/12.92 for v in c]+[1]
def mesh(n,P3,sizes,fv,fu_,uvs,mat,keep=None,sub=1):
    P3=bl(P3);st=np.concatenate([[0],np.cumsum(np.asarray(sizes,int))]).astype(int);F=[];Q=[]
    for i,s in enumerate(sizes):
        a=fv[st[i]:st[i+1]]
        if keep is None or keep(a):F.append([int(x) for x in a]);Q+= [int(x) for x in fu_[st[i]:st[i+1]]]
    me=bpy.data.meshes.new(n);me.from_pydata([tuple(p) for p in P3],[],F);ul=me.uv_layers.new();uv=uvs.reshape(-1,2)
    for l,q in zip(ul.data,Q):l.uv=uv[q]
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(n,me);C.objects.link(ob);me.materials.append(mat)
    if sub:s=ob.modifiers.new('s','SUBSURF');s.render_levels=sub;s.levels=sub
    return ob
def tex(n,f,rough=.5,alpha=False,sss=0,tint=None,sheen=0,ior=None,bump=None,nc=None):
    mt=bpy.data.materials.new(n);mt.use_nodes=True;t=mt.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough;b.inputs['Sheen Weight'].default_value=sheen
    im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(f);src=im.outputs[0]
    if tint:
        x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(src,x.inputs[6]);x.inputs[7].default_value=srgb(tint) if isinstance(tint,str) else tint;src=x.outputs[2]
    t.links.new(src,b.inputs['Base Color'])
    if alpha:t.links.new(im.outputs[1],b.inputs['Alpha'])
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.32,.16);b.inputs['Subsurface Scale'].default_value=.012
    if bump:
        tc=t.nodes.new('ShaderNodeTexCoord');k=t.nodes.new('ShaderNodeTexNoise');k.inputs['Scale'].default_value=bump[0];t.links.new(tc.outputs['Object'],k.inputs['Vector']);a=t.nodes.new('ShaderNodeBump');a.inputs['Strength'].default_value=bump[1];a.inputs['Distance'].default_value=.0006;t.links.new(k.outputs[0],a.inputs['Height']);t.links.new(a.outputs[0],b.inputs['Normal'])
    return mt
def plain(n,col,rough=.4,metal=0,coat=0,sheen=0):
    mt=bpy.data.materials.new(n);mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=srgb(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Sheen Weight'].default_value=sheen;return mt
GOLD=plain('gold','#e0ac62',.22,1);RED=plain('red','#8a1029',.7,0,0,.4);CREAM=plain('cream','#f6ead9',.5,0,0,.2);DARK=plain('dark','#5a0a18',.5)
SK=tex('skin',H+'/r/skin.png',.46,sss=.18,bump=(900,.18))
prox={}
def proxy(f,mat,sub=1,push=0):
    mm,D=pack('proxies/'+f);ref=D['refs'].reshape(-1,3);w=D['weights'].reshape(-1,3);of=D['offsets'].reshape(-1,3).copy()
    for a,s in enumerate(mm['scale']):
        if s and s[0] is not None:of[:,a]*=abs(R[s[0]][a]-R[s[1]][a])/s[2]
    p=np.einsum('vi,vij->vj',w,R[ref])+of;ww=np.einsum('vi,vij->vj',np.abs(w),W[ref]);ww/=np.maximum(ww.sum(1,keepdims=True),1e-9);q=skin(p,ww);prox[f]=q
    return mesh(f,q,D['faceSizes'],D['faceVerts'],D['faceUVs'],D['uvs'],mat,sub=sub),D
suit,SD=proxy('outfit_toigo_female_suit',tex('suit',H+'/r/suit.png',.78,sheen=.35,bump=(1600,.35)))
dele=set(int(x) for x in SD['deleteVerts']);Vp=skin(V,W)
body=mesh('body',Vp,np.full(len(B['faceVerts'])//4,4),B['faceVerts'],B['faceUVs'],B['uvs'],SK,lambda a:a.max()<13380 and not any(int(x) in dele for x in a),2)
EY=tex('eye',A+'textures/eyes_brown.png',.06,alpha=True);proxy('eyes_high-poly',EY,1)
proxy('eyebrows_eyebrow001',tex('brow',A+'textures/eyebrows_eyebrow001.png',.8,alpha=True,tint='#6b4a38'),0);proxy('eyelashes_eyelashes02',tex('lash',A+'textures/eyelashes_eyelashes02.png',.8,alpha=True,tint='#1a0f0c'),0)
proxy('teeth_teeth_base',tex('teeth',A+'textures/teeth_teeth_base.png',.25,alpha=True),1)
HM=tex('hair',H+'/r/hair.png',.52,alpha=True,bump=None);hb=HM.node_tree.nodes['Principled BSDF'];hb.inputs['Anisotropic'].default_value=.75;hb.inputs['Specular IOR Level'].default_value=.35
nt=HM.node_tree;u=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(260,260,9);nx=nt.nodes.new('ShaderNodeTexNoise');nx.inputs['Scale'].default_value=1;nx.inputs['Detail'].default_value=3;bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.0015
nt.links.new(u.outputs['Object'],mp.inputs[0]);nt.links.new(mp.outputs[0],nx.inputs['Vector']);nt.links.new(nx.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],hb.inputs['Normal'])
proxy('hair_'+hair,HM,1)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
top=bl(Vp[:13380]);hd=top[top[:,2]>top[:,2].max()-.24];hz=top[:,2].max();print('HEADTOP',hz,'cx',hd[:,0].mean(),hd[:,1].mean())
def ray(o_,d,ob=(suit,)):
    best=None
    for q in ob:
        e=q.evaluated_get(dg);ok,l,n,_=e.ray_cast(Vector(o_),Vector(d))
        if ok and(best is None or(l-Vector(o_)).length<best[2]):best=(l,n,(l-Vector(o_)).length)
    return best
# scarf: centre dx,dy,dz, radii / cap: dx,dy,dz,tilt x,y, radius / chest wings: x, below top
NS=(0,-.002,.047,.055,.059);HT=(.012,.055,-.034,-14,5,.066);WP=(.085,.42)
exec(open(H+'/host_kit.py').read())
# camera and light
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);C.objects.link(co);S.camera=co;cam.sensor_fit='VERTICAL'
aim=Vector((0,0,hz-.33));co.location=aim+Vector((-.30,-2.1,.05));fov=22
if view=='face':aim=Vector((0,0,hz-.13));co.location=aim+Vector((-.25,-1.5,.0));fov=13
if view=='side':aim=Vector((0,0,hz-.2));co.location=aim+Vector((-1.5,-.4,.05));fov=20
cam.angle=math.radians(fov);co.rotation_euler=(aim-co.location).to_track_quat('-Z','Y').to_euler()
S.render.resolution_x=1200;S.render.resolution_y=1300;S.render.resolution_percentage=int(scale*100)
def area(loc,to,sx,sy,e,col):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=srgb(col)[:3];o_=bpy.data.objects.new('a',l);C.objects.link(o_);o_.location=loc;o_.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
f=Vector((0,0,hz-.15));area((-.9,-1.5,hz+.55),f,.9,.7,24,'#ffeedd');area((1.3,-1.0,hz+.1),f,.8,1.2,8,'#ffdcc4');area((-1.2,1.0,hz+.4),f,.5,1.2,34,'#9db8ff');area((1.0,1.1,hz+.6),f,.4,1.0,34,'#ffc98a');area((0,-1.6,hz-.9),f,1.0,.4,6,'#ffe6d8')
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=srgb('#d9c8c0');S.world.node_tree.nodes['Background'].inputs[1].default_value=.16
S.render.engine='CYCLES';c=S.cycles;c.samples=spp;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=6;c.transparent_max_bounces=24;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.05
S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath=out;bpy.ops.render.render(write_still=True)
