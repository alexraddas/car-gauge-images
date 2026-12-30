"""Path-traces a digital dash. Blender -b -P gauge_scene_digital.py -- <car> <day|night> <off|on> <outdir> [samples] [scale]
"off" has every segment dark, "on" has all of them lit; the app shows "on" only where a segment is lit."""
import bpy,sys,os,json,math
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index("--")+1:]; CAR,MODE,ST,OUT=a[:4]; SAMPLES=int(a[4]) if len(a)>4 else 256; SC=float(a[5]) if len(a)>5 else 1
# base/rough/spec of the panel, inner = same for recessed windows, day/night = strength of the light, spill = colour of the glow on the panel at night
C=dict(audi=dict(base=(.0052,.0064,.0064),rough=.30,spec=.36,day=.42,night=.95,spill=(.6,1,.9)),
 z31=dict(base=(.0115,.0125,.0135),rough=.42,spec=.30,day=.40,night=.95,spill=(.4,1,.7)),
 monza=dict(base=(.050,.053,.060),rough=.50,spec=.30,inner=((.0070,.0076,.0088),.26,.38),day=.30,night=.95,spill=(1,.85,.5)),
 orca=dict(base=(.0062,.0080,.0072),rough=.32,spec=.34,day=.50,night=.95,spill=(.6,1,.4)),
 tundra=dict(base=(.0070,.0095,.0060),rough=.36,spec=.32,day=.48,night=.92,spill=(.7,1,.4)),
 incas=dict(base=(.0052,.0052,.0062),rough=.30,spec=.36,day=.50,night=.95,spill=(1,.35,.3)),
 vector=dict(base=(.0200,.0080,.0022),rough=.24,spec=.40,day=.55,night=.92,back=(.030,.0085,.0006),spill=(1,.6,.2)))[CAR]
GRID=dict(z31=(.026,.028,.029),monza=(.0045,.0045,.005))
night,on=MODE=="night",ST=="on"; VW=2.2*1.78; U=VW/600; VH=780*U; STR=C["night"] if night else C["day"]; WALL=os.environ.get("WALL")=="1"     # iPhone Lock Screen view
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine="CYCLES"
pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL" if sys.platform=="darwin" else "OPTIX"; pr.get_devices()
for d in pr.devices: d.use=True
sc.cycles.device="GPU"; sc.cycles.samples=SAMPLES; sc.cycles.use_denoising=False; sc.view_settings.view_transform="Standard"; sc.view_settings.look="None"
def material(name,base,rough,spec):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes["Principled BSDF"]; L=nt.links
    geo=nt.nodes.new("ShaderNodeNewGeometry"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value=(.5,.5,0); mp.inputs["Scale"].default_value=(1/VW,1/VH,1); L.new(geo.outputs["Position"],mp.inputs["Vector"])
    def tex(f):
        t=nt.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(os.path.join(HERE,"dg_%s_%s.png"%(CAR,f))); t.image.alpha_mode="CHANNEL_PACKED"; t.extension="CLIP"; t.interpolation="Cubic"; L.new(mp.outputs["Vector"],t.inputs["Vector"]); return t
    def mix(f,c0,c1):
        n=nt.nodes.new("ShaderNodeMix"); n.data_type="RGBA"
        for i,v in((0,f),(6,c0),(7,c1)):
            if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
            else: L.new(v,n.inputs[i])
        return n.outputs[2]
    p,pg,s,sg=(tex(f) for f in("print","pglow","seg","sglow")); col=mix(p.outputs["Alpha"],base,p.outputs["Color"]); em=mix(pg.outputs["Alpha"],C.get("back",(0,0,0)),pg.outputs["Color"])
    if WALL and CAR in GRID:            # the panel's grid carries on above and below it; same lines, so it hides under the print
        gt=nt.nodes.new("ShaderNodeTexImage"); gt.image=bpy.data.images.load(os.path.join(HERE,"dg_%s_wallgrid.png"%CAR)); gt.image.colorspace_settings.name="Non-Color"; gt.extension="CLIP"; gt.interpolation="Cubic"
        m2=nt.nodes.new("ShaderNodeMapping"); m2.inputs["Location"].default_value=(.5,.5,0); m2.inputs["Scale"].default_value=(1/(720*U),1/(1740*U),1); L.new(geo.outputs["Position"],m2.inputs["Vector"]); L.new(m2.outputs["Vector"],gt.inputs["Vector"])
        col=mix(p.outputs["Alpha"],mix(gt.outputs["Color"],base,GRID[CAR]),p.outputs["Color"])
    if on: col=mix(s.outputs["Alpha"],col,s.outputs["Color"]); em=mix(sg.outputs["Alpha"],em,sg.outputs["Color"])
    L.new(col,b.inputs["Base Color"]); L.new(em,b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value=STR; b.inputs["Roughness"].default_value=rough; b.inputs["Specular IOR Level"].default_value=spec
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=70; n.inputs["Detail"].default_value=3; bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.14; bp.inputs["Distance"].default_value=.004
    L.new(geo.outputs["Position"],n.inputs["Vector"]); L.new(n.outputs["Fac"],bp.inputs["Height"]); L.new(bp.outputs["Normal"],b.inputs["Normal"]); return m
panel=material("panel",C["base"],C["rough"],C["spec"]); win=json.load(open(os.path.join(HERE,"dg_%s_win.json"%CAR))); xy=lambda p:((p[0]-300)*U,(390-p[1])*U)
if win:
    cu=bpy.data.curves.new("plate","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"
    for q in [[(-2.4,-6),(2.4,-6),(2.4,6),(-2.4,6)]]+[[xy(p) for p in w] for w in win]:
        s=cu.splines.new("POLY"); s.points.add(len(q)-1); s.use_cyclic_u=True
        for p,(x,y) in zip(s.points,q): p.co=(x,y,0,1)
    TH=.06; cu.extrude=TH/2; cu.bevel_depth=.009; cu.bevel_resolution=3; cu.offset=-.009
    o=bpy.data.objects.new("plate",cu); sc.collection.objects.link(o); o.location.z=-TH/2-.009; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target="MESH"); o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(panel)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-.055 if win else 0)); f=bpy.context.object; f.scale=(4.8,12,1); f.data.materials.append(material("glass",*C["inner"]) if win else panel)
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; bgn=w.node_tree.nodes["Background"]
def area(loc,size,power,col,target=(0,0,0)):
    l=bpy.data.lights.new("a","AREA"); l.shape="RECTANGLE"; l.size,l.size_y=size; l.energy=power; l.color=col; q=bpy.data.objects.new("a",l); q.visible_camera=False; sc.collection.objects.link(q); q.location=loc; q.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat("-Z","Y").to_euler()
if night: bgn.inputs[0].default_value=(.35,.45,.7,1); bgn.inputs[1].default_value=.006; area((0,3.6,1.8),(2.4,.45),14,C["spill"],(0,.8,0))
else: bgn.inputs[0].default_value=(.88,.93,1,1); bgn.inputs[1].default_value=.22; area((-3.6,4.6,5.2),(3.2,2.6),520,(1,.965,.90)); area((5.5,-2.5,5.0),(5,5),65,(.92,.95,1))
cam=bpy.data.cameras.new("c"); cam.type="ORTHO"; co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); co.location=(0,0,8); sc.camera=co; cam.ortho_scale=VH
if WALL: cam.ortho_scale=VW/.95*2868/1320; co.location.y=.73
r=sc.render; r.image_settings.file_format="PNG"; r.image_settings.color_depth="16"; r.resolution_x=round(844*SC); r.resolution_y=round(1097*SC)
if WALL: r.resolution_x,r.resolution_y=round(1320*SC),round(2868*SC)
r.filepath=f"{OUT}/{CAR}_{MODE}_{ST}.png"; os.makedirs(OUT,exist_ok=True); bpy.ops.render.render(write_still=True)
