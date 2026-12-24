# ---------- light: morning sun through a window behind the viewer, plus the white room around it
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=lin('#F3F4F5');bg.inputs[1].default_value=.76
d=Vector((.80,.80,-.40)).normalized()   # way the sun travels
s=bpy.data.lights.new('sun','SUN');s.energy=4.6;s.angle=math.radians(1.1);s.color=(1,.96,.90);so=bpy.data.objects.new('sun',s);sc.collection.objects.link(so);so.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# window in the left-hand wall: a card with panes cut out. (tx,tz) = where its middle lands on the back wall
tx,tz,Y0=(-.10,.99,-1.9) if WIDE else(-.06,1.22,-1.9);t=-Y0/d.y;gx,gz=tx-d.x*t,tz-d.z*t
def card(a0,a1,z0,z1):
    q=quad('card',[(gx,Y0+a0,gz+z0),(gx,Y0+a1,gz+z0),(gx,Y0+a1,gz+z1),(gx,Y0+a0,gz+z1)],matte);q.visible_camera=False;q.visible_glossy=False;q.visible_diffuse=False;q.visible_transmission=False
W2,H2,B=(.74,.60,.022) if WIDE else(.44,.86,.018);F=12
card(-F,-W2,-F,F);card(W2,F,-F,F);card(-W2,W2,H2,F);card(-W2,W2,-F,-H2);card(-B,B,-H2,H2);card(-W2,W2,.14-B,.14+B)
def area(loc,to,size,e,col):
    l=bpy.data.lights.new('a','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('a',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
area((-2.6,-2.4,2.3),(0,0,.8),1.6,40,(1,.98,.955))
# ---------- camera: level, like an architecture photograph, so nothing leans
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;D=4.2
if WIDE:X0,X1,ZB=-1.09,1.51,-.075;RX,RY=1440,900
else:X0,X1,ZB=-.62,.62,-.34;RX,RY=390,844
CZ=1.9;EXT=1920 if WIDE and A.get('what')=='base' else RY   # the wide picture is taller than the screen, so squarer screens see more wall and floor
fw=X1-X0;fh=fw*RY/RX;big=max(fw,fw*EXT/RX);CX=.1 if WIDE else 0;co.location=(CX,-D,CZ);co.rotation_euler=(math.pi/2,0,0);c.sensor_fit='AUTO';c.sensor_width=36;c.lens=36*D/big
c.shift_y=(ZB+fh/2-CZ)/big;c.shift_x=((X0+X1)/2-CX)/big
r=sc.render;r.engine='CYCLES';r.resolution_x=RX;r.resolution_y=EXT;r.resolution_percentage=round(100*SC);y=sc.cycles;y.samples=SPP;y.use_denoising=True;y.denoiser='OPENIMAGEDENOISE';y.max_bounces=8;y.use_adaptive_sampling=True;y.adaptive_threshold=.01
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for q in p.devices:q.use=q.type=='METAL'
y.device='GPU';r.use_persistent_data=True;sc.view_settings.view_transform='Khronos PBR Neutral';sc.view_settings.look='None';r.image_settings.file_format='PNG'
DIR=A.get('dir','.')+'/';show=lambda L,v:[setattr(o,'hide_render',not v) for o in L]
def shot(n):r.filepath=DIR+MODE+'-'+n+'.png';bpy.ops.render.render(write_still=True)
if A.get('what')=='base':
    show(REC,False);show(ARM,False);shot('base')
else:
    # part renders: a window round the turntable. BOX is in design pixels, also used by the page
    BOX=(440,430,420,160) if WIDE else(80,490,215,95);x,yy,w_,h_=BOX;r.use_border=True;r.use_crop_to_border=True;r.border_min_x=x/RX;r.border_max_x=(x+w_)/RX;r.border_max_y=1-yy/RY;r.border_min_y=1-(yy+h_)/RY
    show(REC,False);show(ARM,False);shot('empty');show(REC,True);shot('record');show(ARM,True)
    # arm angle a = between "towards the spindle" and the arm. as modelled the needle sits at radius .093
    d0=math.hypot(.205,.105);Lg=math.hypot(.205-.093*math.cos(-.62),.105-.093*math.sin(-.62));al=lambda q:math.degrees(math.acos((Lg*Lg+d0*d0-q*q)/(2*Lg*d0)));a0=al(.093)
    KEYS=[62.9,58.5,54,50,46,42,38.4,34.4,30.4,26.4,22.4,18.4,14.9];print('ARM',json.dumps(dict(L=Lg,d=d0,outer=al(.145),inner=al(.064),keys=KEYS)))
    for i,a in enumerate(KEYS):ARM[0].rotation_euler=(0,0,math.radians(a-a0));bpy.context.view_layer.update();shot('arm%02d'%i)
    if WIDE:
        # the loose record, seen flat from above, for its flight
        for o in sc.objects:
            if o.type in('MESH','CURVE') and o not in REC and not o.name.startswith('card'):o.hide_render=True
        show(REC,True);r.use_border=False;r.film_transparent=True;r.image_settings.color_mode='RGBA';r.resolution_x=r.resolution_y=640;r.resolution_percentage=100;c.type='ORTHO';c.ortho_scale=.304;c.shift_x=c.shift_y=0;co.location=(-.02,-.215,3);co.rotation_euler=(0,0,0);shot('disc')
