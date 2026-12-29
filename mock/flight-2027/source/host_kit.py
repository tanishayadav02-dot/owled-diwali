def link(o,mat,sub=0):
    o.data.materials.append(mat)
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
    if sub:s=o.modifiers.new('s','SUBSURF');s.render_levels=sub
    return o
def grid(P3,mat,cyc=False,thick=0,sub=1,name='g'):
    n=len(P3);m_=len(P3[0]);vv=[tuple(p) for r in P3 for p in r];F=[]
    for i in range(n if cyc else n-1):
        for j in range(m_-1):a=i*m_+j;b_=((i+1)%n)*m_+j;F.append((a,b_,b_+1,a+1))
    me=bpy.data.meshes.new(name);me.from_pydata(vv,[],F);o=bpy.data.objects.new(name,me);C.objects.link(o)
    if thick:t=o.modifiers.new('t','SOLIDIFY');t.thickness=thick;t.offset=0
    return link(o,mat,sub)
# silk: cream with a crimson and a gold line, by the V coordinate stored in vertex colour
def silk():
    mt=bpy.data.materials.new('silk');mt.use_nodes=True;t=mt.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.3;b.inputs['Sheen Weight'].default_value=.3;b.inputs['Coat Weight'].default_value=.15
    a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='st';r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.interpolation='CONSTANT';e=r.color_ramp.elements;e[0].position=0;e[0].color=srgb('#8a1029');e[1].position=.14;e[1].color=srgb('#f4e6d2')
    for p,cx in((.74,'#d9a04e'),(.80,'#f4e6d2'),(.86,'#8a1029')):q=e.new(p);q.color=srgb(cx)
    t.links.new(a.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);return mt
SILK=silk()
def st(o,m_):
    at=o.data.attributes.new('st','FLOAT','POINT')
    for i,d_ in enumerate(at.data):d_.value=(i%m_)/(m_-1)
    return o
# neck scarf: wraps the neck, a knot on the side, two short tails
nk=(bl(np.array([jp('neck01____head')]))[0]*1.0);T_=Garr[idx['neck01']];nk=bl((T_[:3,:3]@jp('neck01____head')+T_[:3,3])[None])[0];nz=nk[2]+NS[2];nc=Vector((nk[0]+NS[0],nk[1]+NS[1],0))
rows=[]
for i in range(48):
    a=i/48*2*math.pi;row=[]
    for j in range(9):
        t=j/8;bul=math.sin(t*math.pi)*.009;w_=.0035*math.sin(a*5+t*6)+.0025*math.sin(a*11-t*9)
        rx=NS[3]+(1-t)*.011+bul+w_*.6;ry=NS[4]+(1-t)*.012+bul+w_*.6
        fr_=-math.sin(a) # 1 at the front
        row.append((nc.x+rx*math.cos(a),nc.y+ry*math.sin(a),nz+(t-.5)*.052-.020*max(0,fr_)*(1-t*.4)+w_*.5+.006*(-fr_ if fr_<0 else 0)))
    rows.append(row)
st(grid(rows,SILK,True,.002,2,'scarf'),9)
kx=math.radians(-62);kp=Vector((nc.x+(NS[3]+.016)*math.cos(kx),nc.y+(NS[4]+.020)*math.sin(kx),nz-.022))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=kp);kn=bpy.context.object;kn.scale=(.0135,.0105,.0165);kn.rotation_euler=(.2,.35,.3);link(kn,CREAM)
for s_,ln,sp in((-1,.085,.020),(1,.105,.022)):
    rows=[]
    for i in range(14):
        u=i/13;w=.007+sp*u**.7;cx=kp.x+s_*.030*u**.8+.006*math.sin(u*5+s_);cz=kp.z-ln*u;hit=ray((cx,-1,cz),(0,1,0));cy=min(kp.y-.004,(hit[0].y if hit else kp.y)-.009)
        rows.append([(cx+(j/8-.5)*2*w+(.010*(j/8-.5) if i==13 else 0),cy-.0045*math.cos((j/8-.5)*9+s_)*(1-u*.35),cz+(.014*(j/8) if i==13 else 0)*s_) for j in range(9)])
    st(grid(rows,SILK,False,.0016,2,'tail'),9)
# pillbox cap
Hd=Garr[idx['head']];hx=bl(Vp[np.argsort(-Vp[:13380,1])[:1]])[0]
cr=bpy.data.objects.new('cap',None);C.objects.link(cr);cr.location=(hd[:,0].mean()+HT[0],hd[:,1].mean()+HT[1],hz+HT[2]);cr.rotation_euler=(math.radians(HT[3]),math.radians(HT[4]),math.radians(-9))
def capm(prof,mat,sub=1):
    N=64;rows=[[(r*math.cos(i/N*2*math.pi)*.94,r*1.08*math.sin(i/N*2*math.pi),z) for r,z in prof] for i in range(N)];o=grid(rows,mat,True,0,sub,'cap');o.parent=cr;return o
h_=.050;R_=HT[5];capm([(R_,-.004),(R_*1.0,.002),(R_*.985,h_*.5),(R_*.955,h_*.88),(R_*.93,h_*.98),(R_*.86,h_*1.03),(R_*.45,h_*1.06),(.0005,h_*1.07)],RED,2)
capm([(R_+.0002,-.0035),(R_+.0022,-.002),(R_+.0022,.0035),(R_+.0002,.005)],GOLD)
def wings(par,loc,rot,k):
    e=bpy.data.objects.new('w',None);C.objects.link(e);e.location=loc;e.rotation_euler=rot;e.scale=(k,k,k)
    if par:e.parent=par
    for s in(-1,1):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0105,minor_radius=.0022,major_segments=48,minor_segments=12,location=(s*.0125,0,0),rotation=(math.pi/2,0,0));o=link(bpy.context.object,GOLD);o.parent=e
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.0046,location=(s*.0098,0,0));o=link(bpy.context.object,GOLD);o.scale=(1,.5,1);o.parent=e
        for q in range(4):
            L=.044-q*.008;rows=[]
            for i in range(9):
                u=i/8;ww=.0032*math.sin(math.pi*min(1,.18+u*.86))**.6+.0002;x0=.0235+L*u;z0=.006-q*.0058+.006*u*u*(1-q*.2);rows.append([(s*x0,-.0016*math.sin(math.pi*j/6),z0+(j/6-.5)*2*ww) for j in range(7)])
            o=grid(rows,GOLD,False,.0014,1,'f');o.parent=e
    return e
wings(cr,(0,-R_*1.08*.985-.0035,h_*.5),(math.radians(-6),0,0),.62)
hit=ray((WP[0],-1,hz-WP[1]),(0,1,0));n=hit[1];wings(None,hit[0]+n*.004,(math.atan2(n.z,-n.y)*-1*-1,0,math.atan2(n.x,-n.y)),.82)
