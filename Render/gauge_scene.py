"""Path-traces the gauge. Blender -b -P gauge_scene.py -- <day|night> <beauty|dial|needle> <outdir> [samples] [scale]
Units: pivot at the origin, +Z towards the viewer. The print mask covers PW x PH; the camera
frames VW x VH, off-centre because the scale is open on the left. Keep VW/VX in step with GaugeView.swift."""
import bpy, sys, math, os
from mathutils import Vector, Matrix
a=sys.argv[sys.argv.index("--")+1:]
MODE,WHAT,OUT=a[0],a[1],a[2]; SAMPLES=int(a[3]) if len(a)>3 else 128; SCALE=float(a[4]) if len(a)>4 else 1
HERE=os.path.dirname(os.path.abspath(__file__)); night=MODE=="night"
PW,PH=4.10,5.33
VW,VH,VX=3.627,4.715,.2085   # view width, height, and centre x relative to the pivot
VY=0
WALL=os.environ.get("WALL")=="1"     # iPhone Lock Screen: 1320 x 2868, dial in the lower half, clear of the clock
if WALL: VW,VY=3.95,.93; VH=VW*2868/1320
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine="CYCLES"
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL" if sys.platform=="darwin" else "OPTIX"; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device="GPU"; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=False
sc.view_settings.view_transform="Standard"; sc.view_settings.look="None"

def mat(name,col,rough,spec=.5,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough
    b.inputs["Specular IOR Level"].default_value=spec; b.inputs["Metallic"].default_value=metal
    return m,b
def grain(m,b,scale,strength,dist=.004):
    nt=m.node_tree; tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=3; n.inputs["Roughness"].default_value=.6
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=strength; bp.inputs["Distance"].default_value=dist
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); nt.links.new(n.outputs["Fac"],bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"],b.inputs["Normal"]); return n,bp

# --- dial: satin moulded plastic with screen-printed ink
bpy.ops.mesh.primitive_plane_add(size=1); dial=bpy.context.object; dial.scale=(PW*1.6,PH*(2.4 if WALL else 1.6),1)
bpy.ops.object.transform_apply(scale=True)
m,b=mat("dial",(.0075,.0075,.0072),.44,.30); nt=m.node_tree; L=nt.links
n,bp=grain(m,b,62,.42,.0075)
geo=nt.nodes.new("ShaderNodeNewGeometry"); mp=nt.nodes.new("ShaderNodeMapping")
mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/PW,1/PH,1)
im=nt.nodes.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(HERE,"print_mask.png"))
im.image.colorspace_settings.name="Non-Color"; im.extension="CLIP"; im.interpolation="Cubic"
L.new(geo.outputs["Position"],mp.inputs["Vector"]); L.new(mp.outputs["Vector"],im.inputs["Vector"])
def mix(kind,A,B,sock):
    x=nt.nodes.new("ShaderNodeMix"); x.data_type=kind
    i=(6,7,2) if kind=="RGBA" else (2,3,0)
    x.inputs[0].default_value=0; x.inputs[i[0]].default_value=A; x.inputs[i[1]].default_value=B
    L.new(im.outputs["Color"],x.inputs[0]); L.new(x.outputs[i[2]],sock); return x
mix("RGBA",(.0075,.0075,.0072,1),(.86,.83,.045,1),b.inputs["Base Color"])
mix("FLOAT",.44,.60,b.inputs["Roughness"])
ink=nt.nodes.new("ShaderNodeBump"); ink.inputs["Strength"].default_value=.6; ink.inputs["Distance"].default_value=.010
L.new(im.outputs["Color"],ink.inputs["Height"]); L.new(bp.outputs["Normal"],ink.inputs["Normal"]); L.new(ink.outputs["Normal"],b.inputs["Normal"])
dial.data.materials.append(m)

def bevel(o,w,seg=4):
    q=o.modifiers.new("b","BEVEL"); q.width=w; q.segments=seg; q.limit_method="ANGLE"; bpy.context.view_layer.objects.active=o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
def cyl(r,z0,z1,x=0,y=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2)); return bpy.context.object

# --- hub: deeper black than the dial, so it reads as its own part
hm,hb=mat("hub",(.0012,.0012,.0012),.30,.22); 
hub=cyl(.315,-.02,.15); bevel(hub,.035); hub.data.materials.append(hm)
# --- dial screws
sm,sb=mat("screw",(.16,.155,.145),.33,.5,1.0)
dark,_=mat("slot",(.002,.002,.002),.8,.1)
statics=[hub]
for x,y,rot in((-.835,.05,.5),(.85,.085,-.9)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=1,location=(x,y,0)); s=bpy.context.object
    s.scale=(.088,.088,.052); bpy.ops.object.shade_smooth(); s.data.materials.append(sm)
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,.05)); c=bpy.context.object; c.scale=(.2,.02,.044); c.rotation_euler[2]=rot; c.hide_render=True
    q=s.modifiers.new("slot","BOOLEAN"); q.object=c; q.operation="DIFFERENCE"
    statics.append(s)

# --- needle: square-ended painted bar with a counterweight tail, riding over the hub
nm,nb=mat("needle",(.70,.69,.655),.45,.35); grain(nm,nb,22,.10,.004)
v=[]; TIP,TAIL=1.86,-.49
for z in(.205,.262):
    v+=[(-.052,TAIL,z),(.052,TAIL,z),(.066,TIP,z),(-.066,TIP,z)]
me=bpy.data.meshes.new("n"); me.from_pydata(v,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); me.update()
needle=bpy.data.objects.new("needle",me); sc.collection.objects.link(needle); bevel(needle,.012,3); me.materials.append(nm)
post=cyl(.05,.14,.21); post.data.materials.append(hm)

# --- light
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]
def area(loc,size,power,col,target=(0,0,0)):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size,l.size_y=size; l.energy=power; l.color=col
    o=bpy.data.objects.new("a",l); sc.collection.objects.link(o); o.location=loc; o.visible_camera=False
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
if night:
    bg.inputs[0].default_value=(.35,.45,.7,1); bg.inputs[1].default_value=.004
    # cluster bulbs hidden above the top edge, raking down the dial
    for x,p in((-1.05,98),(1.0,106)): area((x,3.4,1.7),(.75,.45),p,(1,.86,.64),(x*.55,.75,0))
else:
    bg.inputs[0].default_value=(.88,.93,1,1); bg.inputs[1].default_value=.24
    area((-3.6,4.6,5.2),(3.2,2.6),560,(1,.965,.90),(0,0,0))       # window
    area((5.5,-2.5,5.0),(5,5),70,(.92,.95,1),(0,0,0))              # room bounce

cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=(0,0,8); sc.camera=co
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_depth="16"; r.film_transparent=False
PXU=(1320 if WALL else 844)/VW*SCALE
def shoot(path): r.filepath=path; bpy.ops.render.render(write_still=True)
def frame(w_,h_): 
    r.resolution_x=round(w_*PXU); r.resolution_y=round(h_*PXU); r.resolution_percentage=100; cam.ortho_scale=max(w_,h_)
os.makedirs(OUT,exist_ok=True)
def angle(v): return math.radians(342.7+(v-10)*10/3)
if WHAT=="beauty":
    needle.rotation_euler[2]=-angle(float(a[5]) if len(a)>5 else 4); frame(VW,VH); co.location.x=VX; co.location.y=VY; shoot(f"{OUT}/{MODE}_beauty.png")
elif WHAT=="dial":
    needle.hide_render=True; post.hide_render=True; frame(VW,VH); co.location.x=VX; co.location.y=VY; shoot(f"{OUT}/{MODE}_dial.png")
else:
    # needle + its shadow only, camera turning with the needle so each sprite stands upright
    r.film_transparent=True; sc.cycles.use_denoising=True; r.image_settings.color_mode="RGBA"
    dial.is_shadow_catcher=True
    for s in statics: s.is_shadow_catcher=True
    cam.shift_y=0; SW,SH,CY=1.7,3.70,.70
    for i in range(0,55 if WALL else 41):
        t=math.radians(309.36+i*5)
        needle.rotation_euler[2]=-t; co.rotation_euler[2]=-t
        co.location=Matrix.Rotation(-t,3,"Z")@Vector((0,CY,8)); frame(SW,SH); shoot(f"{OUT}/{MODE}_needle_{i:02d}.png")
