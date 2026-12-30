"""Path-traces the Digifiz panel. Blender -b -P gauge_scene_digifiz.py -- <day|night> <off|on> <outdir> [samples]
"off" has every LCD segment dark, "on" has all of them lit; the app shows "on" only inside the segments it needs."""
import bpy,sys,os,json,math
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index("--")+1:]; MODE,ST,OUT=a[:3]; SAMPLES=int(a[3]) if len(a)>3 else 256
LG=(.375,.66,.150)     # badge by day: the digits' green, less the extra window light it catches
WALL=os.environ.get("WALL")=="1"; SC=float(a[4]) if len(a)>4 else 1; night,on=MODE=="night",ST=="on"; VW=2.2*1.78; U=VW/600; VH=780*U
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine="CYCLES"
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL" if sys.platform=="darwin" else "OPTIX"; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device="GPU"; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=False; sc.view_settings.view_transform="Standard"; sc.view_settings.look="None"
def new(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links
    geo=nt.nodes.new("ShaderNodeNewGeometry"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/VW,1/VH,1); L.new(geo.outputs["Position"],mp.inputs["Vector"])
    def tex(f):
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(HERE,f)); t.image.alpha_mode="CHANNEL_PACKED"; t.extension="CLIP"; t.interpolation="Cubic"; L.new(mp.outputs["Vector"],t.inputs["Vector"]); return t
    def mix(f,c0,c1):
        n=nt.nodes.new("ShaderNodeMix"); n.data_type="RGBA"
        for i,v in((0,f),(6,c0),(7,c1)):
            if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    return m,b,nt,L,geo,tex,mix
def grain(nt,L,geo,b,scale,st,dist):
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=3; bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=st; bp.inputs["Distance"].default_value=dist
    L.new(geo.outputs["Position"],n.inputs["Vector"]); L.new(n.outputs["Fac"],bp.inputs["Height"]); L.new(bp.outputs["Normal"],b.inputs["Normal"])
# panel: smooth dark film with the print on it
m,b,nt,L,geo,tex,mix=new("panel"); base=(.0088,.0092,.0112); ink=tex("dz_print.png"); seg=tex("dz_seg.png"); gl=tex("dz_glow.png")
col=mix(ink.outputs["Alpha"],base,ink.outputs["Color"])
if on: col=mix(seg.outputs["Alpha"],col,seg.outputs["Color"])
logo=tex("dz_logo.png").outputs["Alpha"]; col=mix(logo,col,LG)      # same colour as the big digits
L.new(col,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.36; b.inputs["Specular IOR Level"].default_value=.34; grain(nt,L,geo,b,70,.16,.004)
def emit(nt,L,b,colour,strength): L.new(colour,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=strength
if night:
    tn=nt.nodes.new("ShaderNodeMix"); tn.data_type="RGBA"; tn.blend_type="MULTIPLY"; tn.inputs[0].default_value=1; tn.inputs[7].default_value=(2.1,1.75,.62,1); L.new(ink.outputs["Color"],tn.inputs[6])
    gt=nt.nodes.new("ShaderNodeSeparateColor"); L.new(ink.outputs["Color"],gt.inputs[0]); lit=nt.nodes.new("ShaderNodeMath"); lit.operation="GREATER_THAN"; lit.inputs[1].default_value=.2; L.new(gt.outputs[0],lit.inputs[0])
    ml=nt.nodes.new("ShaderNodeMath"); ml.operation="MULTIPLY"; L.new(lit.outputs[0],ml.inputs[0]); L.new(ink.outputs["Alpha"],ml.inputs[1])     # unlit warning lamps stay dark
    c=mix(ml.outputs[0],(0,0,0),tn.outputs[2])
    if on: c=mix(seg.outputs["Alpha"],c,gl.outputs["Color"])
    emit(nt,L,b,mix(logo,c,(1.15,1.15,.713)),.80)
else: emit(nt,L,b,mix(logo,mix(seg.outputs["Alpha"],(0,0,0),seg.outputs["Color"]) if on else (0,0,0),LG),.34)
pts=json.load(open(os.path.join(HERE,"_dz_windows.json"))); xy=lambda p:((p[0]-300)*U,(390-p[1])*U)
cu=bpy.data.curves.new("plate","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"
def spline(q):
    s=cu.splines.new("POLY"); s.points.add(len(q)-1); s.use_cyclic_u=True
    for p,(x,y) in zip(s.points,q): p.co=(x,y,0,1)
spline([(-2.4,-6),(2.4,-6),(2.4,6),(-2.4,6)])
for w in pts: spline([xy(p) for p in w])
TH=.05; cu.extrude=TH/2; cu.bevel_depth=.005; cu.bevel_resolution=2; cu.offset=-.005
o=bpy.data.objects.new("plate",cu); sc.collection.objects.link(o); o.location.z=-TH/2-.005; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target="MESH"); o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(m)
# LCD glass a little below the panel
m2,b,nt,L,geo,tex,mix=new("lcd"); seg=tex("dz_seg.png"); gl=tex("dz_glow.png"); bg=(.020,.052,.038)
L.new(mix(seg.outputs["Alpha"],bg,seg.outputs["Color"]) if on else mix(seg.outputs["Alpha"],bg,(.0185,.047,.0345)),b.inputs["Base Color"])
b.inputs["Roughness"].default_value=.20; b.inputs["Specular IOR Level"].default_value=.40
back=(.0035,.062,.036)
if night: emit(nt,L,b,mix(seg.outputs["Alpha"],back,gl.outputs["Color"]) if on else mix(seg.outputs["Alpha"],back,(.0033,.057,.033)),.92)
elif on: emit(nt,L,b,mix(seg.outputs["Alpha"],(0,0,0),seg.outputs["Color"]),.34)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-.040)); f=bpy.context.object; f.scale=(4.8,12,1); f.data.materials.append(m2)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bgn=w.node_tree.nodes["Background"]
def area(loc,size,power,col,target=(0,0,0)):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size,l.size_y=size; l.energy=power; l.color=col; q=bpy.data.objects.new("a",l); q.visible_camera=False; sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
if night: bgn.inputs[0].default_value=(.35,.45,.7,1); bgn.inputs[1].default_value=.006; area((0,3.6,1.8),(2.4,.45),16,(.75,1,.80),(0,.8,0))
else: bgn.inputs[0].default_value=(.88,.93,1,1); bgn.inputs[1].default_value=.24; area((-3.6,4.6,5.2),(3.2,2.6),560,(1,.965,.90)); area((5.5,-2.5,5.0),(5,5),70,(.92,.95,1))
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=(0,0,8); sc.camera=co; cam.ortho_scale=VH
if WALL: cam.ortho_scale=VW/.95*2868/1320; co.location.y=.73
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_depth="16"; r.resolution_x=844; r.resolution_y=1097
if WALL: r.resolution_x,r.resolution_y=round(1320*SC),round(2868*SC)
r.filepath=f"{OUT}/digifiz_{MODE}_{ST}.png"; os.makedirs(OUT,exist_ok=True); bpy.ops.render.render(write_still=True)
