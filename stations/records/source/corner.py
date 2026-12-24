# Renders the record corner. python corner.py mode=wide|tall what=base|parts dir=<out> scale=1.8 spp=80   (needs: pip install bpy, Python 3.13)
import bpy,bmesh,math,sys,random,json,os
from mathutils import Vector,Matrix
import mathutils
A=dict(a.split('=') for a in sys.argv[1:]);MODE=A.get('mode','wide');OUT=A.get('out','out.png');SC=float(A.get('scale',.5));SPP=int(A.get('spp',48))
R=os.path.dirname(os.path.abspath(__file__))+'/';WEB=os.path.abspath(R+'../../../media/web')+'/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(7);WIDE=MODE=='wide'
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
# ---------- materials
def mat(name,col='#ffffff',rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=lin(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    for q,v in k.items():b.inputs[q.replace('_',' ')].default_value=v
    return m
def img(p,data=False):
    i=bpy.data.images.load(p,check_existing=True)
    if data:i.colorspace_settings.name='Non-Color'
    return i
def texmat(name,tex,scale=1,rot=0,sat=1,val=1,hue=.5,tint=None,rough=None,bump=.3,coat=0,swap=False):
    """box-mapped photo texture in object space"""
    m=mat(name);t=m.node_tree;n=t.nodes;b=n['Principled BSDF'];co=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;mp.inputs['Rotation'].default_value=rot if isinstance(rot,tuple) else(0,0,rot);t.links.new(co.outputs['Object'],mp.inputs[0])
    def im(s,d):
        i=n.new('ShaderNodeTexImage');i.image=img(R+f'tex/{tex}_{s}.jpg',d);i.projection='BOX';i.projection_blend=.05;t.links.new(mp.outputs[0],i.inputs[0]);return i
    d=im('diff',False);h=n.new('ShaderNodeHueSaturation');h.inputs['Hue'].default_value=hue;h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;t.links.new(d.outputs[0],h.inputs['Color']);o=h.outputs[0]
    if tint:
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=lin(tint);t.links.new(o,x.inputs[6]);o=x.outputs[2]
    t.links.new(o,b.inputs['Base Color'])
    if rough is None:t.links.new(im('rough',True).outputs[0],b.inputs['Roughness'])
    else:b.inputs['Roughness'].default_value=rough
    if bump:
        bw=n.new('ShaderNodeBump');bw.inputs['Strength'].default_value=bump;bw.inputs['Distance'].default_value=.0006;t.links.new(d.outputs[0],bw.inputs['Height']);t.links.new(bw.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.06;return m
def plaster():
    m=mat('plaster','#EDEAE5',.92);t=m.node_tree;n=t.nodes;b=n['Principled BSDF'];co=n.new('ShaderNodeTexCoord')
    a=n.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=5;a.inputs['Detail'].default_value=3;c=n.new('ShaderNodeTexNoise');c.inputs['Scale'].default_value=160;c.inputs['Detail'].default_value=5
    for x in(a,c):t.links.new(co.outputs['Object'],x.inputs['Vector'])
    p=n.new('ShaderNodeBump');p.inputs['Strength'].default_value=.35;p.inputs['Distance'].default_value=.006;q=n.new('ShaderNodeBump');q.inputs['Strength'].default_value=.22;q.inputs['Distance'].default_value=.0008
    t.links.new(a.outputs[0],p.inputs['Height']);t.links.new(c.outputs[0],q.inputs['Height']);t.links.new(p.outputs[0],q.inputs['Normal']);t.links.new(q.outputs[0],b.inputs['Normal']);return m
def photo(name,path,rough=.45):
    m=mat(name,rough=rough);t=m.node_tree;i=t.nodes.new('ShaderNodeTexImage');i.image=img(path);u=t.nodes.new('ShaderNodeUVMap');t.links.new(u.outputs[0],i.inputs[0]);t.links.new(i.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']);return m
oakH=texmat('oakH','white_oak_veneer',1.1,(0,math.pi/2,0),.80,1.52,tint='#FFF6E8',rough=.46,bump=.25);oakV=texmat('oakV','white_oak_veneer',1.1,0,.80,1.52,tint='#FFF6E8',rough=.46,bump=.25)
floor=texmat('floor','laminate_floor_02',.42,0,.30,2.15,rough=.42,bump=.5);wallm=plaster();white=mat('white','#E9E6E0',.42);matte=mat('mattewhite','#EFEDE8',.6)
black=mat('black','#17171A',.45);foamm=mat('foam','#4B4A4E',.95);alu=mat('alu','#D2D3D5',.28,1);steel=mat('steel','#DADADA',.14,1);brass=mat('brass','#D0B078',.33,1);rubber=mat('rubber','#1B1B1C',.8);paper=mat('paper','#EDE8DE',.8);skirt=mat('skirt','#E9E6E0',.5)
# ---------- shapes
def obj(name,me,m,loc=(0,0,0),smooth=None,bevel=0,seg=3,rot=None,parent=None):
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.location=loc
    if rot:o.rotation_euler=rot
    for x in(m if isinstance(m,(list,tuple)) else[m]):me.materials.append(x)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=.6;b.harden_normals=False
    if smooth or bevel:
        for p in me.polygons:p.use_smooth=True
        me.set_sharp_from_angle(angle=smooth or .6)
    if parent:o.parent=parent
    return o
def box(name,c,s,m,bevel=.0015,**k):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=s,verts=bm.verts);me=bpy.data.meshes.new(name);bm.to_mesh(me);return obj(name,me,m,c,bevel=bevel,**k)
def lathe(name,pr,m,loc=(0,0,0),n=128,ang=.5,**k):
    v=[(r*math.cos(i/n*2*math.pi),r*math.sin(i/n*2*math.pi),z) for r,z in pr for i in range(n)];f=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(pr)-1) for i in range(n)]
    if pr[0][0]>1e-6:f.append(tuple(range(n))[::-1])
    if pr[-1][0]>1e-6:f.append(tuple((len(pr)-1)*n+i for i in range(n)))
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();return obj(name,me,m,loc,smooth=ang,**k)
def tube(name,pts,r,m,res=16,poly=False,**k):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=6;c.use_fill_caps=True;c.resolution_u=res;s=c.splines.new('POLY' if poly else 'NURBS');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    if not poly:s.use_endpoint_u=True;s.order_u=min(4,len(pts))
    c.materials.append(m);o=bpy.data.objects.new(name,c);sc.collection.objects.link(o)
    if 'parent' in k:o.parent=k['parent']
    return o
def empty(loc,rot=(0,0,0),scale=1):
    e=bpy.data.objects.new('e',None);sc.collection.objects.link(e);e.location=loc;e.rotation_euler=rot;e.scale=(scale,)*3;return e
def extrude(name,pts,z0,z1,m,bevel=.002,**k):
    bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,y,z0)) for x,y in pts]);bmesh.ops.recalc_face_normals(bm,faces=[f]);r=bmesh.ops.extrude_face_region(bm,geom=[f]);bmesh.ops.translate(bm,vec=(0,0,z1-z0),verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new(name);bm.to_mesh(me);return obj(name,me,m,bevel=bevel,**k)
# ---------- room. wall is y=0, camera stands at -y
def quad(name,pts,m):
    me=bpy.data.meshes.new(name);me.from_pydata(pts,[],[(0,1,2,3)]);me.update();return obj(name,me,m)
quad('wall',[(-3,0,0),(3,0,0),(3,0,2.9),(-3,0,2.9)],wallm);quad('floor',[(-3,-6,0),(3,-6,0),(3,0,0),(-3,0,0)],floor);box('skirting',(0,-.007,.04),(6,.014,.08),skirt,.003)
def foam(x0,z0,w,h,p=.062,hi=.032):
    nx=round(w/p*8);nz=round(h/p*8);v=[];f=[]
    for j in range(nz+1):
        for i in range(nx+1):
            x=w*i/nx;z=h*j/nz;s=math.sin(x*2*math.pi/p/1)*math.sin(z*2*math.pi/p/1);e=.5 if i in(0,nx) or j in(0,nz) else 1
            v.append((x0+x,-(.016+hi*(.5+.5*s))*(1 if e==1 else .02),z0+z))
    for j in range(nz):
        for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
    me=bpy.data.meshes.new('foam');me.from_pydata(v,[],f);me.update();return obj('foam',me,foamm,smooth=1.2)
# ---------- cabinet, hung on the wall
TOP=.62
def cabinet(x0,x1,bays):
    d=.40;t=.022;h=.385;w=x1-x0;cx=(x0+x1)/2;y=-d/2-.002
    box('ctop',(cx,y,TOP-t/2),(w,d,t),oakH);box('cbot',(cx,y,TOP-h+t/2),(w,d,t),oakH);box('cback',(cx,-.008,TOP-h/2),(w-.01,.01,h-.01),oakH)
    for i in range(bays+1):
        x=x0+t/2+(w-t)*i/bays;box('cside',(x,y+(0 if i in(0,bays) else .006),TOP-h/2),(t,d-(0 if i in(0,bays) else .012),h-2*t-.0006),oakV)
    return [(x0+t+(w-t)*i/bays,x0+(w-t)*(i+1)/bays,TOP-h+t) for i in range(bays)]
SP=['#E8E2D6','#D9D2C4','#2A2A2D','#1D1E22','#F1EEE8','#B9AE9C','#4A4846','#8C2F2A','#C98A3C','#24364F','#CFC8BB','#6B645C','#EFEAE0','#33312F']
spm=[mat('sp%d'%i,c,.6) for i,c in enumerate(SP)]
def spines(x0,x1,z,lean=True):
    x=x0+.002
    while x<x1-.006:
        t=random.choice([.0032,.0036,.004,.0045,.007]);
        if x+t>x1:break
        b=box('sp',(x+t/2,-.215+random.uniform(-.005,.004),z+.1575+.0004),(t*.94,.315,.315),random.choice(spm),.0005,seg=1);x+=t+.0002
    if lean:
        for k in range(3):
            a=.10+.012*k;b=box('sp',(x+.004+k*.0058+.1575*math.sin(a),-.215,z+.1575*math.cos(a)+.0004),(.0036,.315,.315),random.choice(spm),.0005,seg=1,rot=(0,-a,0))
# ---------- sleeves
def digits(txt,bg,fg,path):
    pass
def sleeve(name,x,z,tex,ty=-.052,s=.315,yaw=0):
    a=math.radians(6);h=s/2;t=.0035;e=empty((x,ty,z),(-a,0,yaw))
    b=box(name,(0,0,h),(s,t,s),paper,.0007,seg=2,parent=e)
    me=bpy.data.meshes.new(name+'f');k=s/2-.0006;me.from_pydata([(-k,-t/2-.0002,h-k),(k,-t/2-.0002,h-k),(k,-t/2-.0002,h+k),(-k,-t/2-.0002,h+k)],[],[(0,1,2,3)]);u=me.uv_layers.new()
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=q
    me.update();obj(name+'f',me,photo(name,tex),parent=e)
def ledge(x0,x1,z):
    w=x1-x0;c=(x0+x1)/2;box('ledge',(c,-.041,z-.009),(w,.080,.018),oakH);box('lip',(c,-.0855,z+.004),(w,.009,.026),oakH)
REC=[];ARM=[]
# ---------- turntable. local origin: centre of the platter, on the cabinet
def turntable(cx,cy):
    z=TOP;e=empty((cx,cy,z))
    for x in(-.17,.225):
        for y in(-.13,.13):lathe('foot',[(.018,0),(.022,.002),(.022,.014),(.016,.018),(0,.018)],rubber,(x,y,0),48,parent=e)
    box('plinth',(.027,0,.040),(.455,.345,.044),matte,.006,seg=5,parent=e);zt=.062
    lathe('platter',[(.148,zt+.002),(.1515,zt+.004),(.1515,zt+.021),(.1495,zt+.023),(0,zt+.023)],alu,(0,0,0),256,parent=e);lathe('mat',[(.147,zt+.023),(.147,zt+.0255),(0,zt+.0255)],rubber,(0,0,0),128,parent=e)
    zr=zt+.0256
    v=mat('vinyl','#0B0B0C',.24);t=v.node_tree;n=t.nodes;b=n['Principled BSDF'];co=n.new('ShaderNodeTexCoord');l=n.new('ShaderNodeVectorMath');l.operation='LENGTH';sep=n.new('ShaderNodeSeparateXYZ');cm=n.new('ShaderNodeCombineXYZ');t.links.new(co.outputs['Object'],sep.inputs[0]);t.links.new(sep.outputs[0],cm.inputs[0]);t.links.new(sep.outputs[1],cm.inputs[1]);t.links.new(cm.outputs[0],l.inputs[0])
    nz=n.new('ShaderNodeTexNoise');nz.noise_dimensions='1D';nz.inputs['Scale'].default_value=900;nz.inputs['Detail'].default_value=2;t.links.new(l.outputs['Value'],nz.inputs['W'])
    mr=n.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.16;mr.inputs['To Max'].default_value=.42;t.links.new(nz.outputs[0],mr.inputs[0]);t.links.new(mr.outputs[0],b.inputs['Roughness'])
    b.inputs['Anisotropic'].default_value=.85;tg=n.new('ShaderNodeTangent');tg.direction_type='RADIAL';tg.axis='Z';t.links.new(tg.outputs[0],b.inputs['Tangent']);b.inputs['Anisotropic Rotation'].default_value=.0
    pr=[(.1505,zr),(.1510,zr+.0010),(.1500,zr+.0019),(.146,zr+.0017)]
    for g in(.128,.109,.088):pr+=[(g+.0012,zr+.0017),(g+.0008,zr+.0013),(g-.0008,zr+.0013),(g-.0012,zr+.0017)]
    pr+=[(.061,zr+.0017),(.060,zr+.0013),(.052,zr+.0013),(.0505,zr+.0018),(0,zr+.0018)];REC.append(lathe('record',pr,v,(0,0,0),256,.3,parent=e))
    me=bpy.data.meshes.new('label');N=96;me.from_pydata([(.05*math.cos(i/N*6.28318),.05*math.sin(i/N*6.28318),zr+.0021) for i in range(N)],[],[tuple(range(N))]);u=me.uv_layers.new()
    for i in range(N):u.data[i].uv=(.5+.5*math.cos(i/N*6.28318),.5+.5*math.sin(i/N*6.28318))
    me.update();REC.append(obj('label',me,mat('label','#F4F1EA',.6),parent=e));lathe('spindle',[(.0036,zr),(.0036,zr+.010),(.0025,zr+.0125),(0,zr+.013)],steel,(0,0,0),32,parent=e)
    # arm
    ax,ay=.205,.105;zz=zt;lathe('armbase',[(.033,zz),(.033,zz+.006),(.031,zz+.008),(.019,zz+.008),(.018,zz+.024),(.0165,zz+.026),(0,zz+.026)],alu,(ax,ay,0),96,parent=e)
    za=zr+.0225;before=set(bpy.data.objects);PIV=empty((ax,ay,0));PIV.parent=e;p2=empty((-ax,-ay,0));p2.parent=PIV;ARM.append(PIV);stay=e;e=p2;box('yoke',(ax,ay,za-.001),(.024,.018,.018),black,.003,parent=e)
    tip=Vector((.093*math.cos(-.62),.093*math.sin(-.62)));p0=Vector((ax,ay));dr=(tip-p0);L=dr.length;dr.normalize();nr=Vector((-dr.y,dr.x))
    P=lambda s,o,h:(*(p0+dr*s+nr*o),h);zl=zr+.0105
    tube('arm',[P(0,0,za),P(L*.25,0,za-.002),P(L*.45,.004,za-.004),P(L*.62,.012,za-.006),P(L*.78,.012,za-.008),P(L-.045,.004,zl+.002)],.0042,steel,parent=e)
    tube('armback',[P(0,0,za),P(-.05,0,za+.001)],.0042,steel,poly=True,parent=e)
    c=lathe('weight',[(.0,-.014),(.0145,-.014),(.0155,-.013),(.0155,.013),(.0145,.014),(0,.014)],alu,(0,0,0),64,parent=e);c.location=P(-.05,0,za+.001);c.rotation_euler=Vector((dr.x,dr.y,0)).to_track_quat('Z','Y').to_euler()
    hd=box('headshell',(0,0,0),(.050,.017,.0035),black,.0012,parent=e);hd.location=P(L-.022,.0025,zl);ang=math.atan2(dr.y,dr.x);hd.rotation_euler=(0,.03,ang-.12)
    ct=box('cart',(0,0,0),(.026,.015,.0085),mat('cart','#D8452F',.4),.0015,parent=e);ct.location=P(L-.010,.001,zl-.0055);ct.rotation_euler=(0,.03,ang-.12)
    tube('lift',[P(L-.02,-.008,zl+.001),P(L-.018,-.02,zl+.002),P(L-.014,-.028,zl+.006)],.0011,steel,parent=e)
    ARM.extend(o for o in set(bpy.data.objects)-before if o.type!='EMPTY');e=stay
    lathe('rest',[(.005,zz),(.005,zz+.022),(0,zz+.022)],alu,(ax+.002,ay-.085,0),32,parent=e)
    lathe('knob',[(.013,zz),(.013,zz+.009),(.012,zz+.010),(0,zz+.010)],alu,(-.17,-.14,0),64,parent=e);lathe('knob2',[(.007,zz),(.007,zz+.004),(0,zz+.0045)],alu,(.215,-.145,0),48,parent=e)
# ---------- acoustic guitar with a cutaway. local: x right, y up, z towards the room
def spline(pts,k=14):
    o=[];n=len(pts)
    for i in range(n):
        a,b,c,d=[Vector(pts[(i+j)%n]) for j in(-1,0,1,2)]
        for j in range(k):
            t=j/k;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t)))
    return o
def guitar(e):
    spruce=texmat('spruce','white_maple_veneer',2.2,0,1.0,1.18,tint='#F3BE7C',rough=.28,bump=.1,coat=.8);sidem=texmat('side','rosewood_veneer1',1.6,0,1,1.0,rough=.25,bump=.05,coat=.7);ros=texmat('ros','rosewood_veneer1',3,0,.8,.6,rough=.45,bump=.2);bind=mat('bind','#EFE4CB',.35)
    body=[(0,.0),(-.09,.006),(-.165,.045),(-.200,.125),(-.190,.205),(-.150,.268),(-.134,.315),(-.143,.375),(-.146,.43),(-.115,.482),(-.055,.502),(-.0,.503),(.034,.500),(.046,.470),(.072,.436),(.108,.432),(.136,.405),(.139,.36),(.136,.315),(.150,.268),(.190,.205),(.200,.125),(.165,.045),(.09,.006)]
    o=spline(body);extrude('gbody',o,.0,.100,sidem,.004,parent=e);c=Vector((0,.23));ins=lambda k:[tuple(c+(Vector(p)-c)*(1-k)) for p in o]
    extrude('gbind',ins(.004),.096,.1035,bind,.0015,parent=e);extrude('gtop',ins(.022),.1030,.1042,spruce,.0004,parent=e)
    H=(0,.352);disc=lambda n,r0,r1,z,m:lathe(n,[(r1,z-.0006),(r1,z),(r0,z)] if r0 else [(r1,z-.0003),(r1,z),(0,z)],m,(H[0],H[1],0),128,parent=e)
    disc('ros1',0,.0635,.10445,ros);disc('ros2',0,.0600,.10455,bind);disc('ros3',0,.0585,.10462,ros);disc('ros4',0,.0525,.10470,bind);disc('hole',0,.0510,.10478,mat('hole','#0A0706',.95))
    g=[(.050,.318),(.062,.335),(.0655,.36),(.075,.33),(.098,.285),(.105,.245),(.085,.225),(.060,.25),(.044,.285)];extrude('guard',spline(g,10),.1041,.1056,mat('guard','#3A130C',.12,Coat_Weight=1),.0005,parent=e)
    extrude('bridge',spline([(-.075,.150),(-.03,.147),(.03,.147),(.075,.150),(.078,.160),(.04,.172),(0,.176),(-.04,.172),(-.078,.160)],8),.104,.1125,ros,.002,parent=e);box('saddle',(0,.165,.1135),(.072,.003,.005),bind,.0006,parent=e)
    nt=.845
    extrude('neck',[(-.0275,.42),(.0275,.42),(.0215,nt),(-.0215,nt)],.088,.108,sidem,.006,parent=e);extrude('fb',[(-.0275,.408),(.0275,.408),(.0215,nt),(-.0215,nt)],.108,.1135,ros,.0008,parent=e)
    sl=nt-.165
    for i in range(1,21):
        y=nt-sl*(1-2**(-i/12));w=.0215+(.006)*(nt-y)/(nt-.41)
        if y>.412:box('fret',(0,y,.1139),(2*w-.002,.0016,.0014),steel,.0005,seg=2,parent=e)
    for i in(3,5,7,9,12,15):
        y=nt-sl*(1-(2**(-i/12)+2**(-(i-1)/12))/2)
        for x in((-.009,.009) if i==12 else(0,)):lathe('dot',[(.003,.1134),(.003,.1138),(0,.1138)],bind,(x,y,0),24,parent=e)
    box('nut',(0,nt+.002,.112),(.043,.005,.009),bind,.001,parent=e)
    he=empty((0,nt+.004,.104),(-.22,0,0));he.parent=e;extrude('head',[(-.0225,0),(.0225,0),(.034,.035),(.037,.16),(.018,.172),(0,.166),(-.018,.172),(-.037,.16),(-.034,.035)],-.012,.003,ros,.002,parent=he)
    for i in range(6):
        s=-1 if i<3 else 1;k=i%3;x=s*.024;y=.045+k*.043;lathe('post',[(.0065,.003),(.0065,.005),(.003,.006),(.003,.016),(0,.017)],steel,(x,y,0),32,parent=he);b=lathe('button',[(0,-.004),(.007,-.003),(.0075,0),(.007,.003),(0,.004)],steel,(s*.054,y,-.006),24,parent=he);b.scale=(1.3,.8,1);tube('shaft',[(s*.03,y,-.006),(s*.05,y,-.006)],.002,steel,poly=True,parent=he)
        q=(i if i<3 else 8-i);x0=(-.027+.0108*q);x1=(-.0175+.007*q);r=[.00065,.00055,.00045,.00036,.0003,.00026][q];tube('string',[(x0,.165,.1165),(x1,nt+.002,.1168)],r,brass if q<4 else steel,poly=True,parent=e)
        yp=.045+(k if i<3 else k)*.043;tube('string2',[(x1,nt+.002,.1168),(x,nt+.004+yp*math.cos(.22),.104+.009-yp*math.sin(.22))],r,steel,poly=True,parent=e)
# ---------- amplifier and the plant in its brass pot
def amp(cx,z):
    y=-.20;box('amp',(cx,y+.01,z+.062),(.40,.29,.100),black,.003);box('ampf',(cx,y-.137,z+.062),(.40,.008,.100),alu,.0015)
    for x in(-.16,.16):
        for yy in(-.1,.12):lathe('af',[(.016,0),(.016,.012),(0,.012)],rubber,(cx+x,y+yy,z),32)
    for x,rr in((.135,.027),(-.155,.012),(-.115,.012),(-.075,.012)):lathe('ak',[(rr,0),(rr,.017),(rr*.93,.019),(0,.019)],alu,(cx+x,y-.141,z+.062),64,rot=(math.pi/2,0,0));box('mk',(cx+x,y-.1605,z+.062+rr*.6),(.0012,.0006,rr*.5),black,0)
    box('win',(cx+.02,y-.1412,z+.066),(.10,.0008,.030),mat('win','#111214',.1),.0004)
def plant(x,y,z):
    lathe('pot',[(.040,0),(.0445,.003),(.050,.075),(.050,.082),(.047,.082),(.045,.07),(0,.07)],brass,(x,y,z),96);g=[mat('l%d'%i,c,.45,Subsurface_Weight=.0) for i,c in enumerate(['#4F7A3E','#5F8C49','#3F6A36'])]
    v=[];f=[];mi=[]
    for k in range(110):
        a=random.uniform(0,6.283);t=random.uniform(.15,1.25);L=random.uniform(.06,.115)*(1.1-.25*t);r0=random.uniform(0,.03);wd=random.uniform(.004,.0065);dx,dy=math.cos(a),math.sin(a);b=len(v);n=7
        for i in range(n+1):
            u=i/n;th=t*(.45+.9*u);h=L*u*math.cos(th*.8);o=r0+L*u*math.sin(th);w=wd*math.sin(math.pi*min(1,.12+u*.88))**.7
            for q in(-1,0,1):v.append((x+dx*o-dy*w*q,y+dy*o+dx*w*q,z+.07+h+abs(q)*w*.35))
        for i in range(n):
            for q in(0,1):f.append((b+i*3+q,b+i*3+q+1,b+i*3+q+4,b+i*3+q+3));mi.append(k%3)
    me=bpy.data.meshes.new('leaf');me.from_pydata(v,[],f);me.update();o=obj('leaf',me,g,smooth=1.5)
    for p_,i in zip(me.polygons,mi):p_.material_index=i
# ---------- place everything
S=dict(e=WEB+'edleen-issa.webp',k=WEB+'khalil-ghadban.webp',b=WEB+'blu-penguin.webp',n30=R+'s30.png',n66=R+'s66.png')
if WIDE:
    bays=cabinet(-.84,.84,3);spines(bays[0][0],bays[0][1]-.09,bays[0][2]);spines(bays[2][0],bays[2][1]-.17,bays[2][2]);amp(0,bays[1][2]);turntable(-.02,-.215);plant(.60,-.17,TOP)
    LZ=.95;ledge(-.84,.84,LZ);q=.331
    for i,k in enumerate(['n30','k','b','e','n66']):sleeve(k,(i-2)*q,LZ,S[k],yaw=[.0,.01,-.006,.004,-.012][i])
    foam(1.07,.95,1.3,1.1)
    e=empty((1.40,-.052,.88),(math.pi/2,0,0));guitar(e)
else:
    bays=cabinet(-.52,.52,2);spines(bays[0][0],bays[0][1]-.09,bays[0][2]);amp(.255,bays[1][2]);turntable(-.10,-.215);plant(.37,-.17,TOP)
    ledge(-.52,.52,1.0);ledge(-.52,.52,1.44);
    for k,x,z in(('n30',-.342,1.44),('k',0,1.44),('b',.342,1.44),('e',-.342,1.0),('n66',0,1.0)):sleeve(k,x,z,S[k],yaw=random.uniform(-.012,.012))
exec(open(R+'light.py').read())
