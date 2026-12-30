"""Path-traces every needle gauge except the Volvo.
Blender -b -P gauge_scene_cars.py -- <car> <day|night> <beauty|dial|digits|needle|sub|hour|minute> <outdir> [samples] [scale] [seconds]
Same units, lights and camera idea as gauge_scene.py; geometry comes from cars.py (x right, y DOWN there, y up here)."""
import bpy, sys, math, os
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from cars import CARS,PLATE,K
from vw import FIRST
a=sys.argv[sys.argv.index("--")+1:]
CAR,MODE,WHAT,OUT=a[:4]; SAMPLES=int(a[4]) if len(a)>4 else 128; SCALE=float(a[5]) if len(a)>5 else 1; SEC=float(a[6]) if len(a)>6 else 35
C=CARS[CAR]; PV=C.get("pivot",(0,0)); PX_,PY_=PV[0]*K,-PV[1]*K; night=MODE=="night"; PW,PH=PLATE[0]*K,PLATE[1]*K; VW=C["view"]*K; VH=1.3*VW
WALL=os.environ.get("WALL")=="1"; VY=.93 if WALL else 0      # iPhone Lock Screen: 1320 x 2868, dial in the lower half, clear of the clock
if WALL: VH=VW*2868/1320
LIVE=os.environ.get("LIVE")=="1"      # with WALL: for a wallpaper that an app draws, so every hand that moves stays off the dial
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine="CYCLES"
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL" if sys.platform=="darwin" else "OPTIX"; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device="GPU"; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=False
TUNE=os.environ.get("TUNE",""); sc.render.use_persistent_data="p" in TUNE; sc.cycles.denoising_use_gpu="g" in TUNE      # speed: keep the scene loaded between images, denoise on the graphics chip
sc.view_settings.view_transform="Standard"; sc.view_settings.look="None"
def mat(name,col,rough,spec=.5,metal=0,glow=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Specular IOR Level"].default_value=spec; b.inputs["Metallic"].default_value=metal
    if glow: b.inputs["Emission Color"].default_value=(*col,1); b.inputs["Emission Strength"].default_value=glow
    return m,b
def grain(m,b,scale,strength,dist=.004):
    nt=m.node_tree; tc=nt.nodes.new("ShaderNodeNewGeometry"); n=nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=3; n.inputs["Roughness"].default_value=.6
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=dist
    nt.links.new(tc.outputs["Position"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"],b.inputs["Normal"]); return bp

# --- dial material: plastic + coloured ink, projected straight down so recessed parts line up too
D=C["dial"]; base=(D["base"],D["base"],D["base"]*.97)
m,b=mat("dial",base,D["rough"],D["spec"]); nt=m.node_tree; L=nt.links
bp=grain(m,b,D["grain"][0]*.72,D["grain"][1],.0075)
geo=nt.nodes.new("ShaderNodeNewGeometry"); mp=nt.nodes.new("ShaderNodeMapping")
mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/PW,1/PH,1); L.new(geo.outputs["Position"],mp.inputs["Vector"])
def tex(f,cs,ext="CLIP"):
    t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(HERE,f)); t.image.colorspace_settings.name=cs; t.image.alpha_mode="CHANNEL_PACKED"
    t.extension=ext; t.interpolation="Cubic"; L.new(mp.outputs["Vector"],t.inputs["Vector"]); return t
ink=tex(f"print_{CAR}.png","sRGB")
# ink only where the surface faces the viewer, never down the side of a cut-out
sep=nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"],sep.inputs[0])
def math_(op,x,y):
    n=nt.nodes.new("ShaderNodeMath"); n.operation=op
    for i,v in enumerate((x,y)):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: L.new(v,n.inputs[i])
    return n.outputs[0]
fac=math_("MULTIPLY",ink.outputs["Alpha"],math_("GREATER_THAN",sep.outputs["Z"],.9))
cm=nt.nodes.new("ShaderNodeMix"); cm.data_type="RGBA"; cm.inputs[6].default_value=(*base,1); L.new(fac,cm.inputs[0]); L.new(ink.outputs["Color"],cm.inputs[7]); L.new(cm.outputs[2],b.inputs["Base Color"])
rm=nt.nodes.new("ShaderNodeMix"); rm.data_type="FLOAT"; rm.inputs[2].default_value=D["rough"]; rm.inputs[3].default_value=.60; L.new(fac,rm.inputs[0]); L.new(rm.outputs[0],b.inputs["Roughness"])
ib=nt.nodes.new("ShaderNodeBump"); ib.inputs["Strength"].default_value=.55; ib.inputs["Distance"].default_value=.009
L.new(ink.outputs["Alpha"],ib.inputs["Height"]); L.new(bp.outputs["Normal"],ib.inputs["Normal"]); L.new(ib.outputs["Normal"],b.inputs["Normal"])
if night or C.get("lit"):   # bulbs behind the dial shine through the ink; lit: also by day, for clusters that are always on
    em=emtex=tex(f"emit_{CAR}.png","sRGB"); gl=tex(f"glow_{CAR}.png","Non-Color","EXTEND")
    L.new(em.outputs["Color"],b.inputs["Emission Color"]); L.new(math_("MULTIPLY",math_("MULTIPLY",fac,gl.outputs["Color"]),C["emit"] if night else C["lit"]),b.inputs["Emission Strength"])

# --- dial plate, with the window cut out of it
def spline(cu,pts):
    s=cu.splines.new("POLY"); s.points.add(len(pts)-1); s.use_cyclic_u=True
    for p,q in zip(s.points,pts): p.co=(q[0]*K,-q[1]*K,0,1)
statics=[]; W=C["window"]; cu=bpy.data.curves.new("plate","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"
PY=4.2 if WALL else 3; spline(cu,[(-2.4,-PY),(2.4,-PY),(2.4,PY),(-2.4,PY)])
if W:
    (tx,ty),(lx,ly)=W["top"],W["low"]; ux,uy=lx-tx,ly-ty; n=math.hypot(ux,uy); ux/=n; uy/=n
    B=tx*ux+ty*uy; t=-B+math.sqrt(B*B-(tx*tx+ty*ty)+W["out"]**2); ex,ey=tx+ux*t,ty+uy*t     # sides run out to the edge of the real dial
    pts=[]; e=math.atan2(ex,ey); pts+=[(W["out"]*math.sin(e-2*e*i/48),W["out"]*math.cos(e-2*e*i/48)) for i in range(49)]
    if W["arc"]:
        c0=(ty*ty+tx*tx-W["arc"]**2)/(2*(ty-W["arc"])); R_=abs(W["arc"]-c0); q=math.atan2(tx,ty-c0)  # curved top edge, sagging in the middle
        pts+=[(R_*math.sin(-q+2*q*i/32),c0+R_*math.cos(-q+2*q*i/32)) for i in range(33)]
    else: pts+=[(-tx,ty),(tx,ty)]
    spline(cu,pts)
TH=.10; cu.extrude=TH/2; cu.bevel_depth=.011; cu.bevel_resolution=3; cu.offset=-.011
plate=bpy.data.objects.new("plate",cu); sc.collection.objects.link(plate); plate.location.z=-TH/2-.011; bpy.context.view_layer.objects.active=plate; plate.select_set(True); bpy.ops.object.convert(target="MESH"); plate=bpy.context.object
plate.data.materials.clear(); plate.data.materials.append(m); catch=[plate]
if W:
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.85*K,-W["depth"])); fl=bpy.context.object; fl.scale=(2.4*K,1.4*K,1); fl.data.materials.append(m); catch.append(fl)

def bevel(o,w,seg=4):
    q=o.modifiers.new("b","BEVEL"); q.width=w; q.segments=seg; q.limit_method="ANGLE"; bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
def cyl(r,z0,z1,x=0,y=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2)); return bpy.context.object
H=C["hub"]; hm,hb=mat("hub",H["color"],H["rough"],.32,1 if H.get("metal") else 0)
if H.get("metal"):                  # turned aluminium: highlights smeared around the axis
    hb.inputs["Anisotropic"].default_value=.75; tg=hm.node_tree.nodes.new("ShaderNodeTangent"); tg.direction_type="RADIAL"; tg.axis="Z"; hm.node_tree.links.new(tg.outputs[0],hb.inputs["Tangent"])
else: grain(hm,hb,40,.10,.004)
hub=cyl(H["r"]*K,-.02,H["h"],PX_,PY_); bevel(hub,.030); hub.data.materials.append(hm); caps=[hub]
if H.get("rim"):                    # R32: black moulding around a grey cap
    rm_,_=mat("rim",H["rim"],.34,.4); hub.data.materials[0]=rm_; top=cyl(H["r"]*K*.875,H["h"]-.02,H["h"]+.012,PX_,PY_); bevel(top,.012); top.data.materials.append(hm); caps.append(top)
if H["over"] and H.get("pip",True):  # moulding dimple in the middle of the cap
    pip=cyl(.022,H["h"]-.01,H["h"]+.006); pm,_=mat("pip",(.012,.015,.02),.5,.3); pip.data.materials.append(pm); caps.append(pip)
elif not H["over"]: catch.append(hub)
if H.get("pin"):
    pn=cyl(H["pin"]*K,H["h"]-.01,H["h"]+.004); pm,_=mat("pin",(.01,.01,.01),.4,.3); pn.data.materials.append(pm); caps.append(pn)
if C.get("ring"):                   # polished trim ring around the dial
    bpy.ops.mesh.primitive_torus_add(major_radius=C["ring"][0]*K,minor_radius=C["ring"][1]*K,major_segments=256,minor_segments=24,location=(0,0,.012)); rg=bpy.context.object; bpy.ops.object.shade_smooth()
    gm,_=mat("ring",(.80,.80,.80),.16,.5,1); rg.data.materials.append(gm); catch.append(rg)
covers=[]
for q in C.get("covers",[]):        # raised lid that hides the foot of a small needle: circle cut off by the dial edge
    ax,ay=q["at"][0]*K,-q["at"][1]*K; d=math.hypot(ax,ay); R0,R1=q["clip"]*K,q["r"]*K; t0=math.atan2(ay,ax)
    e0=math.acos((d*d+R0*R0-R1*R1)/(2*d*R0)); e1=math.acos((d*d+R1*R1-R0*R0)/(2*d*R1)); n=64
    pts=[(R0*math.cos(t0-e0+2*e0*i/n),R0*math.sin(t0-e0+2*e0*i/n)) for i in range(n+1)]+[(ax-R1*math.cos(t0-e1+2*e1*i/n),ay-R1*math.sin(t0-e1+2*e1*i/n)) for i in range(1,n)]
    if sum(pts[i-1][0]*pts[i][1]-pts[i][0]*pts[i-1][1] for i in range(len(pts)))<0: pts=pts[::-1]
    n=len(pts); me=bpy.data.meshes.new("cover"); me.from_pydata([(x,y,z) for z in(-.02,.095) for x,y in pts],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); me.update()
    o=bpy.data.objects.new("cover",me); sc.collection.objects.link(o); bevel(o,.014,3); cm_,cb_=mat("cover",base,D["rough"],D["spec"]); grain(cm_,cb_,D["grain"][0]*.72,D["grain"][1],.0075); me.materials.append(cm_); covers.append(o); catch.append(o)
sm,sb=mat("screw",(.028,.027,.026),.36,.5,.55)
for i,(x,y) in enumerate(C["screws"]):
    x,y=x*K,-y*K; k=C["screw"]
    if k=="hole":                  # E30: domed black pins
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(x,y,0)); s=bpy.context.object; s.scale=(.076,.076,.070); bpy.ops.object.shade_smooth()
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(x,y,0)); s=bpy.context.object; s.scale=(.078,.078,.052); bpy.ops.object.shade_smooth()
        for r_ in ((.35-i*.9,) if k=="slot" else (.4+i,.4+i+math.pi/2)):
            bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,.05)); c=bpy.context.object; c.scale=((.2 if k=="slot" else .11),.019,.044); c.rotation_euler[2]=r_; c.hide_render=True
            q=s.modifiers.new("cut","BOOLEAN"); q.object=c; q.operation="DIFFERENCE"
    s.data.materials.append(sm); catch.append(s)

# --- needles
def bar(tip,tail,w0,w1,point,z0,z1,col,glow,loc=(0,0,0),rnd=False,ring=None):
    if rnd:                         # Saab: rounded at both ends
        r0,r1=w0/2,w1/2; arc=lambda r,y,a:[(r*math.cos(a+math.pi*i/16),y+r*math.sin(a+math.pi*i/16)) for i in range(17)]
        pts=arc(r1,tip-r1,0)+arc(r0,-tail+r0,math.pi)
    else: pts=[(-w0/2,-tail),(w0/2,-tail),(w1/2,tip-point)]+([(0.004,tip),(-.004,tip)] if point else [])+[(-w1/2,tip-point)]
    n=len(pts)
    v=[(x*K,y*K,z) for z in(z0,z1) for x,y in pts]
    me=bpy.data.meshes.new("n"); me.from_pydata(v,[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); me.update()
    o=bpy.data.objects.new("needle",me); sc.collection.objects.link(o); o.location=loc; bevel(o,.010,3)
    nm,nb=mat("needle",col,.45,.35,0,glow if night else 0); grain(nm,nb,16,.10,.004); me.materials.append(nm); return o
N=C["needle"]; needle=bar(N["tipbar"][0] if N.get("tipbar") else N["tip"],N["tail"],N["w0"],N["w1"],N["point"],.205,.255,N["color"],N["glow"],(PX_,PY_,0),N.get("round"))
if N.get("tailbar"):                # R32: dark counterweight behind the cap
    tb=bar(0,N["tailbar"][0],N["tailbar"][1],N["tailbar"][1],0,.200,.250,(.014,.014,.014),0); tb.parent=needle
if N.get("tipbar"):                 # Alfa: the needle steps down to a finer point
    r_,w_=N["tipbar"]; tb=bar(N["tip"],-r_+.01,w_,w_,0,.207,.253,N["color"],N["glow"]); tb.parent=needle
for q in C.get("bars",[]):          # needles that never move in the app
    o=bar(q["r1"],-q["r0"],q["w0"],q["w1"],0,q["z"],q["z"]+.030,q["color"],N["glow"],(q["at"][0]*K,-q["at"][1]*K,0)); o.rotation_euler[2]=-math.radians(q["deg"]); catch.append(o)
post=None
if not H["over"]: post=cyl(.045,.08,.21,PX_,PY_); post.data.materials.append(hm)
Q=C["sub"]; sub=None
if Q:
    sub=bar(Q["length"],0,Q["w"],Q["w"]*.8,0,*((.040,.062) if Q.get("up") else (-W["depth"]+.045,-W["depth"]+.070)),Q["color"],N["glow"]*.55,(Q["pivot"][0]*K,-Q["pivot"][1]*K,0))
Z=C.get("clock"); hands={}; chub=None
if Z:
    cx,cy=Z["pivot"][0]*K,-Z["pivot"][1]*K
    chub=cyl(Z["hub"]*K*.86,-.02,.055,cx,cy); bevel(chub,.015); chub.data.materials.append(hm); catch.append(chub)
    F=Z.get("flat")                 # Volvo 240: broad flat bars, only the minute hand has a tail
    if F: hands={"hour":bar(Z["hour"],0,F["hour"],F["hour"]*.94,F["point"],.075,.105,N["color"],N["glow"],(cx,cy,0)),"minute":bar(Z["minute"],F["tail"],F["minute"],F["minute"]*.94,F["point"],.125,.155,N["color"],N["glow"],(cx,cy,0))}
    # hour hand is a ring with a pointer, the minute hand passes over it
    else:
      ho=bar(Z["hour"],-Z["hub"]*.95,.046,.020,0,.075,.100,N["color"],N["glow"],(cx,cy,0),True)
      bpy.ops.mesh.primitive_torus_add(major_radius=Z["hub"]*K,minor_radius=.020,major_segments=96,minor_segments=16,location=(0,0,.0875)); to=bpy.context.object; to.scale[2]=.62; to.data.materials.append(ho.data.materials[0]); to.parent=ho; bpy.ops.object.shade_smooth()
      hands={"hour":ho,"minute":bar(Z["minute"],.075,.060,.022,0,.125,.150,N["color"],N["glow"],(cx,cy,0),True)}
def hide(o,v=True):
    o.hide_render=v
    for c in o.children: c.hide_render=v
def aim(level):                     # sub needle: fixed for the E30 oil gauge, battery level for the Mk2 fuel gauge
    if Q["aim"]: dx,dy=Q["aim"][0]-Q["pivot"][0],Q["aim"][1]-Q["pivot"][1]; sub.rotation_euler[2]=math.atan2(-dy,dx)-math.pi/2
    elif Q.get("up"): sub.rotation_euler[2]=-math.radians(Q["sweep"]*(2*level-1))
    else: sub.rotation_euler[2]=math.pi+math.radians(Q["sweep"]*(2*level-1))

# --- light: identical daylight to the Volvo, tinted bulbs at the top for night
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]
def area(loc,size,power,col,target=(0,0,0)):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size,l.size_y=size; l.energy=power; l.color=col
    o=bpy.data.objects.new("a",l); sc.collection.objects.link(o); o.visible_camera=False; o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
if night:
    bg.inputs[0].default_value=(.35,.45,.7,1); bg.inputs[1].default_value=.004
    for x in(-1.05,1.0): area((x,3.4,1.7),(.75,.45),C["lamp"][1],C["lamp"][0],(x*.55,.75,0))
else:
    bg.inputs[0].default_value=(.88,.93,1,1); bg.inputs[1].default_value=.24
    area((-3.6,4.6,5.2),(3.2,2.6),560,(1,.965,.90)); area((5.5,-2.5,5.0),(5,5),70,(.92,.95,1))
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=(0,0,8); sc.camera=co
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_depth="16"; r.film_transparent=False; PXU=(1320 if WALL else 844)/VW*SCALE
def shoot(p): r.filepath=p; bpy.ops.render.render(write_still=True)
def frame(w_,h_): r.resolution_x=round(w_*PXU); r.resolution_y=round(h_*PXU); r.resolution_percentage=100; cam.ortho_scale=max(w_,h_)
os.makedirs(OUT,exist_ok=True); P=f"{OUT}/{C['family'] if C.get('family') and WHAT not in('dial','beauty','digits') else CAR}_{MODE}"   # the VW dials share needles
def angle(sec):
    if C.get("stops"): T=C["stops"]; i=min(int(sec/10),5); return math.radians(C["a0"]+T[i]+(T[i+1]-T[i])*(sec/10-i))
    return math.radians(C["a0"]+C["step"]*sec/C["per"])
def catcher():
    r.film_transparent=True; sc.cycles.use_denoising=True; r.image_settings.color_mode="RGBA"
    for o in catch: o.is_shadow_catcher=True
    if H["over"]:
        for o in caps: o.is_holdout=True
if WHAT=="beauty":                  # for a quick look, so smoothed
    sc.cycles.use_denoising=True
    needle.rotation_euler[2]=-angle(SEC); 
    if sub: aim(.7)
    if Z: hands["hour"].rotation_euler[2]=-math.radians(304); hands["minute"].rotation_euler[2]=-math.radians(54)
    frame(VW,VH); co.location.y=VY; shoot(f"{P}_beauty.png")
elif WHAT=="dial":
    hide(needle)
    if WALL and Z and not LIVE: hands["hour"].rotation_euler[2]=-math.radians(304.5); hands["minute"].rotation_euler[2]=-math.radians(54)     # a wallpaper can't tell the time: ten past ten
    else:
        for h_ in hands.values(): hide(h_)
    if post: post.hide_render=True
    if sub: aim(.7); sub.hide_render=Q["aim"] is None and (LIVE or not WALL)
    frame(VW,VH); co.location.y=VY; shoot(f"{P}_dial.png")
elif WHAT=="digits":                # the counter windows with every wheel at 0, then 1 ... 9; the rest of the picture stays black
    import json; hide(needle); q=[w_ for c_ in json.load(open(os.path.join(HERE,f"wheels_{CAR}.json"))) for w_ in c_]; frame(VW,VH)
    if post: post.hide_render=True
    r.use_border=True; r.use_crop_to_border=False; g=.02
    r.border_min_x=.5+(min(x-w_/2 for x,y,w_,h_ in q)-g)*K/VW; r.border_max_x=.5+(max(x+w_/2 for x,y,w_,h_ in q)+g)*K/VW
    r.border_min_y=.5-(max(y+h_/2 for x,y,w_,h_ in q)+g)*K/VH; r.border_max_y=.5-(min(y-h_/2 for x,y,w_,h_ in q)-g)*K/VH
    for i in range(10):
        for t_,n_ in((ink,"print"),(emtex if night else None,"emit")):
            if t_: im_=bpy.data.images.load(os.path.join(HERE,f"{n_}_{CAR}_d{i}.png")); im_.colorspace_settings.name="sRGB"; im_.alpha_mode="CHANNEL_PACKED"; t_.image=im_
        shoot(f"{P}_digit_{i}.png")
elif WHAT=="sub":                   # Mk2 fuel needle at 21 battery levels
    catcher(); hide(needle); hub.hide_render=True; post.hide_render=True; q=Q.get("crop",(0,.80,1.0,.60)); frame(q[2]*K,q[3]*K); co.location=(q[0]*K,-q[1]*K,8)
    if W: plate.is_shadow_catcher=False; plate.is_holdout=True
    for o in covers: o.is_shadow_catcher=False; o.is_holdout=True
    for i in range(21): aim(i/20); shoot(f"{P}_sub_{i:02d}.png")
elif WHAT in hands:                 # Saab clock hands every 10 degrees
    catcher(); hide(needle); o=hands[WHAT]
    if post: post.hide_render=True
    for k_,h_ in hands.items(): hide(h_,k_!=WHAT)
    for i in range(36):
        t=math.radians(i*10); o.rotation_euler[2]=-t; co.rotation_euler[2]=-t; co.location=(cx,cy,8); frame(Z.get("frame",1.1)*K,Z.get("frame",1.1)*K); shoot(f"{P}_{WHAT}_{i:02d}.png")
else:
    catcher()
    if sub: sub.hide_render=True
    for h_ in hands.values(): hide(h_)
    for i in range(int(SEC) if WALL else C["count"] if C.get("count") else math.ceil(C["step"]*60/C["per"]/5)+1):      # Lock Screen: as many as the last argument asks for
        t=math.radians(C.get("first",FIRST if C.get("family") else C["a0"])+i*5); needle.rotation_euler[2]=-t; co.rotation_euler[2]=-t
        co.location=Vector((PX_,PY_,0))+Matrix.Rotation(-t,3,"Z")@Vector((0,.70,8)); frame(1.7,3.70); shoot(f"{P}_needle_{i:02d}.png")
