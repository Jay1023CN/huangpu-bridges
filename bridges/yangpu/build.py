"""Yangpu Bridge · independent, metre-scale visualization. Blender 4.3+
blender -b --factory-startup -P build.py -- OUTPUT_DIRECTORY [--render]
Optional YANGPU_FONT: path to a CJK font for the outlined bridge name.
No imagery, survey files, private paths or external meshes required.

Reference dimensions (not a construction model):
https://www.sucdri.com/case/casedetails-160.html — 602 m, 208 + 12 m.
https://www.cnssce.org/52/201102/1160.html — spans, stays, girders.
https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=7082
— 30.35 m, tower levels, maintenance collar.
"""
import bpy, bmesh, math, sys, os, json
from pathlib import Path
from mathutils import Vector
from collections import defaultdict
from math import sin, cos, tau

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = Path(args[0] if args and not args[0].startswith('--') else '.').resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = 'Yangpu | Huangpu series'
sc.unit_settings.system = 'METRIC'
mats = {}
def material(key, rgb, rough=.5, metal=.08):
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    base=tuple(((int(rgb[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
    m.diffuse_color=base
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=base
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    mats[key]=m
for p in [
    ('oxide','BA4634',.55),('facet','9F372D',.58),('lip','D36448',.49),
    ('garnet','7D2D27',.54),('fender','454E52',.59),('base','9A9387',.76,0),
    ('bearing','3D454C',.63),('beam','943D32',.5,.24),('gable','B65B42',.57),
    ('stay','E8E4D3',.39,.17),('zinc','B9C2BE',.37,.51),
    ('brushed','78868A',.47,.53),('seal','30373B',.68),('lane','454B51',.86,0),
    ('stripe','F1EFDB',.61),('rim','C4C0B4',.71),('lamp','FFDFAB',.25),
    ('beacon','FF4420',.23),('gold','FFE4A0',.36,.28),('glass','324852',.31,.35),
    ('warm white','EBE8DC'), ('lagoon','325D70'),('sienna','B05E3A'),('onyx','292F32')]:
    material(*p)
batches=defaultdict(lambda:[[],[]])
def solid(group,mat,verts,faces):
    v,f=batches[group,mat]; k=len(v)
    v.extend(verts);f.extend([tuple(i+k for i in p) for p in faces])
def loft(group,mat,rings):
    n=len(rings[0]); m=len(rings)
    faces=[tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))]
    for i in range(m-1):
        j=i*n
        faces.extend((j+k,j+(k+1)%n,j+(k+1)%n+n,j+k+n) for k in range(n))
    solid(group,mat,[p for ring in rings for p in ring],faces)
def box(g,m,x,y,z,a,b,c):
    loft(g,m,[[(x+i*a/2,y+j*b/2,h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
              for h in (z-c/2,z+c/2)])
def rod(g,m,a,b,r,R=None,n=8):
    a,b=Vector(a),Vector(b)
    v=(b-a).normalized()
    e=v.cross(Vector((0,0,1) if abs(v.z)<.90 else (1,0,0))).normalized()
    f=v.cross(e)
    loft(g,m,[[pt+(e*cos(k*tau/n)+f*sin(k*tau/n))*rad for k in range(n)]
              for pt,rad in ((a,r),(b,r if R is None else R))])
def bevel(g,m,x,levels):
    rings=[]
    for z,y,w,d,b in levels:
        a=w/2;c=d/2
        rings.append([(x+i,y+j,z) for i,j in [(-a+b,-c),(a-b,-c),(a,-c+b),
        (a,c-b),(a-b,c),(-a+b,c),(-a,c-b),(-a,-c+b)]])
    loft(g,m,rings)

# Retain the parent sand-table deck elevation and bank joints.
def deck(x): return 60.5-1.8*(x/586)**2
def strip(g,m,y,w,bot,top,l=-586,r=586,count=160):
    xs=[l+(r-l)*i/count for i in range(count+1)]
    loft(g,m,[[(x,y+i*w/2,deck(x)+h) for i,h in ((-1,bot),(1,bot),(1,top),(-1,top))] for x in xs])
sides=(-1,1)
strip('Deck','rim',0,30.35,-.38,-.09)
strip('Pavement','lane',0,25.4,-.09,0)
strip('Median','rim',0,.56,0,.85)
strip('Median','brushed',0,.37,.85,1.04)
for s in sides:
    strip('Box girders','beam',s*12.5,2.4,-3.08,-.38)
    for h in (-3.08,-.51):
        strip('Box girder flanges','gable',s*12.5,2.61,h-.04,h+.06)
    strip('Service walk','rim',s*13.9375,2.475,-.09,.15)
    strip('Fascia','oxide',s*15.04,.22,-.68,.20)
    strip('Kerb','base',s*12.76,.32,0,.73)
    for y in (.66,12.21): strip('Edge lines','stripe',s*y,.15,.002,.013)
    for y in (4.55,8.37):
        for x in range(-582,581,9):
            strip('Lane dashes','stripe',s*y,.15,.002,.013,x,x+3,1)
    for h in (.60,.97,1.41):
        strip('Handrails','zinc',s*15.03,.095,h,h+.09)
    for x in range(-585,586,3):
        box('Posts','brushed',x,s*15.03,deck(x)+.83,.095,.12,1.34)
    for x in range(-576,577,36):
        y=s*13.11; z=deck(x)
        rod('Lighting','brushed',(x,y,z+.14),(x,y,z+10.13),.141,.079)
        rod('Lighting','zinc',(x,y,z+9.65),(x,s*10.64,z+10.28),.065)
        box('Light heads','brushed',x,s*10.38,z+10.29,.43,1.02,.19)
        box('Light heads','lamp',x,s*10.38,z+10.19,.34,.86,.065)
    # Selected light traffic, entirely procedural, no packaged textures.
    for ix,x in enumerate(range(-545,546,61)):
        x+=s*12; y=s*(2.61+3.81*((ix*7+s)%3));z=deck(x)
        box('Traffic',('warm white','lagoon','sienna','onyx')[ix%4],x,y,z+.62,4.52,1.81,.73)
        box('Cabins','glass',x-s*.18,y,z+1.19,2.65,1.61,.52)
        box('Roofs','rim',x-s*.22,y,z+1.48,2.27,1.55,.07)
        for i in sides:
            for j in sides:rod('Tyres','seal',(x+i*1.47,y+j*.68,z+.33),(x+i*1.47,y+j*.94,z+.33),.33,n=10)
for i in range(-130,131):
    x=i*4.5; z=deck(x)
    box('Crossbeam web','beam',x,0,z-1.35,.12,22.62,1.94)
    box('Crossbeam flange','gable',x,0,z-2.33,.38,22.62,.12)
    for s in sides:
        box('Stiffener','gable',x,s*13.747,z-1.76,.165,.155,2.50)
        rod('Walkway outrigger','beam',(x,s*13.7,z-2.53),(x,s*15.03,z-.5),.102,n=6)
for x in (-584,-544,-445,445,544,588):
    # End pier centre deliberately inset where the model stops at the symmetric bank joint.
    x=max(-582,min(582,x))
    z=deck(x)
    box('Piers','base',x,0,2.5,11,31,5)
    for s in sides:
        bevel('Piers','rim',x,[(4,s*10,5.4,6,.45),(z-11,s*10,4.3,5.3,.4),(z-7,s*10,5,8.5,.4)])
        box('Pier bearings','bearing',x,s*12.5,z-3.78,2.8,2.45,1.4)
    box('Piers','base',x,0,z-5.75,5.74,29,2.65)
for side in sides:
    x=301*side
    bevel('Footings','base',x,[(0,0,25,44,2.6),(7,0,25,44,2.6),(9,0,22,41,1.75)])
    for sy in sides:
        bevel('Diamond legs','oxide',x,[(9,sy*12.9,10.8,8,1.05),(45,sy*20,9.4,6.95,.84),
              (56,sy*19.88,9.15,6.33,.82),(121,sy*3.15,8.4,6.30,.71)])
    bevel('Saddle','facet',x,[(44.8,0,9.25,40,.45),(51.65,0,9.25,40,.45)])
    bevel('Upper shaft','oxide',x,[(121,0,8.4,12.60,.71),(143,0,8.40,7.7,.62),(208,0,8.4,7.7,.62)])
    bevel('Inspection collar','brushed',x,[(121.65,0,9.27,13.32,.73),(122.39,0,9.27,13.32,.73)])
    bevel('Crown','facet',x,[(208,0,8.5,7.83,.64),(209.3,0,10.22,8.66,.85),(219.5,0,10.22,8.66,.85)])
    bevel('Cap','lip',x,[(219.5,0,10.55,9.06,.88),(220,0,10.55,9.06,.88)])
    for sy in sides:
        box('Crown louvres','garnet',x,sy*4.36,214.9,6.33,.14,5.86)
        for row in range(9):
            box('Crown louvres','lip',x,sy*4.46,212.22+row*.65,6.4,.21,.105)
        for dx in sides:
            rod('Obstruction lamps','beacon',(x+dx*4,sy*3.4,220),(x+dx*4,sy*3.4,220.43),.165)
            box('Shaft arris','lip',x+dx*3.39,sy*3.86,175.42,.12,.10,64.84)
    # 2 pylons x 2 faces x 2 planes x 32 stations. The anchor coordinates are illustrative.
    for dx in sides:
        for sy in sides:
            for i in range(32):
                u=i/31; span=293 if dx==-side else 242
                j=x+dx*(13.5+(span-13.5)*u)
                a=Vector((j,sy*14.23,deck(j)+.24))
                b=Vector((x+dx*4.17,sy*2.68,126+80*u))
                direction=(b-a).normalized()
                box('Shoe','brushed',j,sy*14.23,deck(j)+.30,1.28,.88,.30)
                rod('Stays','stay',a,b,.105+.027*u,n=10)
                for pos,v in ((a,direction),(b,-direction)):
                    rod('Anchor sleeves','brushed',pos,pos+v*1.90,.27,.185)
                    rod('Anchor seals','seal',pos+v*1.9,pos+v*2.06,.21,.151)
                    rod('Anchor rings','zinc',pos+v*.52,pos+v*.65,.278)

groups={}
for (g,k),(vs,fs) in batches.items():
    mesh=bpy.data.meshes.new(g+' | '+k)
    mesh.from_pydata(vs,[],fs)
    mesh.update()
    assert not mesh.validate(),g
    mesh.materials.append(mats[k])
    obj=bpy.data.objects.new(mesh.name,mesh)
    if g not in groups:
        groups[g]=bpy.data.collections.new(g)
        sc.collection.children.link(groups[g])
    groups[g].objects.link(obj)
    if g in ['Diamond legs','Upper shaft','Crown','Saddle','Footings','Piers','Traffic','Cabins']:
        mod=obj.modifiers.new('Round edges','BEVEL');mod.width=.085 if g not in ['Traffic','Cabins','Roofs'] else .065
        mod.segments=3
font_path=Path(os.environ.get('YANGPU_FONT','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'))
if font_path.is_file():
    font=bpy.data.fonts.load(str(font_path))
    for side in sides:
        for sy in sides:
            for i,ch in enumerate('杨浦大桥'):
                cu=bpy.data.curves.new('Inscription','FONT')
                cu.font=font;cu.body=ch;cu.align_x='CENTER';cu.align_y='CENTER'
                cu.size=13.15;cu.extrude=.05;cu.resolution_u=4
                ob=bpy.data.objects.new('Name '+ch,cu)
                sc.collection.objects.link(ob)
                ob.location=(side*301,sy*3.882,186-i*7.82)
                ob.rotation_euler=(math.pi/2,0,math.pi if sy>0 else 0)
                cu.materials.append(mats['gold'])
                bpy.context.view_layer.objects.active=ob;ob.select_set(True)
                bpy.ops.object.convert(target='MESH');ob.select_set(False)
                bm=bmesh.new();bm.from_mesh(ob.data)
                bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0002)
                bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.0001)
                bmesh.ops.triangulate(bm,faces=list(bm.faces))
                bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.calc_area()<1e-5],context='FACES')
                bm.to_mesh(ob.data);bm.free()
    bpy.data.fonts.remove(font,do_unlink=True)
else:
    print('YANGPU_FONT not found: omitting the inscription.')
bpy.context.view_layer.update()
sc['Bridge']='杨浦大桥'
sc['Span_m']=602
sc['Stay_count']=256
sc['Notes']='Display reconstruction. Anchor stations, crown profile, traffic and lettering stylized; deck ends symmetrized for the sand table.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.export_scene.gltf(filepath=str(out/'yangpu.glb'),export_format='GLB',export_apply=True,export_texcoords=False,export_yup=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'yangpu.blend'),compress=True)
if '--render' in args:
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.57,.68,.80,1);bg.inputs[1].default_value=.93
    tree=sc.world.node_tree
    lp=tree.nodes.new('ShaderNodeLightPath')
    blend=tree.nodes.new('ShaderNodeMixRGB')
    blend.inputs[1].default_value=(.60,.73,.89,1)
    blend.inputs[2].default_value=(.034,.061,.092,1)
    tree.links.new(lp.outputs['Is Camera Ray'],blend.inputs[0])
    tree.links.new(blend.outputs[0],bg.inputs[0])
    sc.render.engine='CYCLES'
    sc.cycles.samples=32;sc.cycles.use_denoising=False
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1680;sc.render.resolution_y=840
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.light_add(type='SUN')
    sun=bpy.context.object;sun.data.energy=4;sun.data.angle=.08;sun.data.color=(1,.82,.62)
    sun.rotation_euler=(.67,-.62,.22)
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.clip_end=5000
    cam.data.type='ORTHO'
    def render(key,xyz,at,width):
        cam.location=xyz
        cam.rotation_euler=(Vector(at)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=width
        sc.render.filepath=str(out/(key+'.jpg'))
        bpy.ops.render.render(write_still=True)
    render('hero',(-1150,-795,275),(0,0,118),865)
    render('detail',(-430,-192,138),(-301,0,134),398)

