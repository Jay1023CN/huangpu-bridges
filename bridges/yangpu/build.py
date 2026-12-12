"""Yangpu Bridge · independent, metre-scale visualization. Blender 4.3+
blender -b --factory-startup -P build.py -- OUTPUT_DIRECTORY
Optional YANGPU_FONT: path to a CJK font for the outlined bridge name.
No imagery, survey files, private paths or external meshes required.

Reference dimensions (not a construction model):
https://www.sucdri.com/case/casedetails-160.html — 602 m, 208 + 12 m.
https://www.cnssce.org/52/201102/1160.html — spans, stays, girders.
https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=7082
— 30.35 m, tower levels, maintenance collar.
"""
import random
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
    ('oxide','BC4332',.62,0),('facet','9F372D',.58),('lip','D36448',.49),
    ('garnet','7D2D27',.54),('fender','454E52',.59),('base','9A9387',.76,0),
    ('bearing','3D454C',.63),('beam','943D32',.5,.24),('gable','B65B42',.57),
    ('stay','BCC1BA',.39,.17),('zinc','B9C2BE',.37,.51),
    ('brushed','78868A',.47,.53),('seal','30373B',.68),('lane','565551',.86,0),
    ('stripe','F1EFDB',.61),('rim','C4C0B4',.71),('lamp','FFDFAB',.25),
    ('beacon','FF4420',.23),('gold','FFE4A0',.36,.28),('glass','324852',.31,.35),
    ('warm white','EBE8DC'), ('lagoon','325D70'),('sienna','B05E3A'),('onyx','292F32')]:
    material(*p)
for item in [('stainless','D1CED0',.29,.65),('cool silver','ACB2B8',.35,.47),
             ('tail light','AB160F',.23),('form seam','883526',.64),
             ('streak','514F4B',.91,0),('wheel','898682',.3,.65),
             ('sealant','2E3033',.87,0),('reflector','F7A845',.28),
             ('concrete joint','726F6A',.74,0), ('soaked granite','605E58',.69,0)]:
    material(*item)
rng=random.Random(202612)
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
    # Slightly worn tracks, recessed expansion seals and street furniture.
    for line in (2.61,6.42,10.23):
        for off in (-.73,.73):strip('Wheel track','streak',s*(line+off),.46,.0004,.001)
    for x in range(-576,577,36):
        y=s*13.11; z=deck(x)
        rod('Streetlight spigot','brushed',(x,y,z+.15),(x,y,z+1.20),.204,.157)
        box('Streetlight flange','zinc',x,y,z+.20,.51,.49,.1)
        box('Delineators','brushed',x,s*12.76,z+.86,.057,.21,.26)
        box('Delineators','reflector',x,s*12.76,z+.89,.061,.16,.135)
    for x in range(-585,586,9):
        z=deck(x)
        box('Parapet joints','concrete joint',x,s*12.76,z+.39,.036,.327,.692)
        box('Post foot','zinc',x,s*15.03,z+.247,.238,.207,.108)
    for x in (-545,-445,-301,301,445,545):
        for delta in (-.21,.21):
            strip('Road joint','brushed',s*6.54,12.07,.015,.022,x+delta-.05,x+delta+.05,1)
        strip('Road joint','sealant',s*6.54,12.07,.014,.017,x-.16,x+.16,1)
    # Individual four-door silhouettes with swept glass, pillars, bumpers, rear lights and rims.
    for i in range(37):
        x=-560+31*i+rng.uniform(-11,11); y=-s*(2.61+3.81*rng.randrange(3)+rng.uniform(-.13,.13));z=deck(x)
        paint=rng.choice(['cool silver','warm white','warm white','lagoon','sienna','onyx','onyx'])
        L=rng.uniform(.92,1.09); H=rng.choice([1.,1.,1.1])
        def car(shell,coat,sections):
            rings=[]
            for h,start,end,w,c in sections:
                rings.append([(x+s*a*L,y+s*b,z+h*H) for a,b in [(start+c,-w),(end-c,-w),(end,-w+c),(end,w-c),(end-c,w),(start+c,w),(start,w-c),(start,-w+c)]])
            loft(shell,coat,rings)
        car('Body',paint,[(.18,-2.18,2.12,.825,.17),(.42,-2.31,2.29,.91,.19),(.81,-2.23,2.20,.89,.21),(.91,-2.12,1.54,.865,.18)])
        car('Glazing','glass',[(.90,-1.92,1.47,.85,.12),(1.40,-1.22,.64,.724,.18)])
        car('Roof',paint,[(1.39,-1.24,.66,.746,.18),(1.464,-1.07,.53,.67,.19)])
        for j in sides:
            for k in sides:
                X=x+j*1.436*L
                rod('Tyres','sealant',(X,y+k*.69,z+.33),(X,y+k*.93,z+.33),.329,n=12)
                rod('Alloys','wheel',(X,y+k*.912,z+.33),(X,y+k*.943,z+.33),.208,n=10)
            rod('Window mullions','seal',(x-s*.24,y+j*.853,z+.9*H),(x-s*.28,y+j*.73,z+1.42*H),.05,n=5)
            box('Front lamps','stripe',x+2.205*s*L,y+j*.60,z+.69*H,.14,.38,.125)
            box('Stop lamps','tail light',x-2.245*s*L,y+j*.63,z+.692*H,.144,.39,.171)
            box('Mirrors',paint,x+s*.963*L,y+j*.934,z+1.032*H,.204,.255,.143)
        box('Air intake','sealant',x+2.269*s*L,y,z+.464*H,.085,.986,.18)
        box('Rear plate','lagoon',x-2.289*s*L,y,z+.49*H,.052,.44,.14)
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
    # Flood-stained footing, fender strips, and tower lift lines. No rigid tower-to-deck support.
    for z0,z1,width,finish in ((.03,2.19,25.12,'soaked granite'),(2.19,2.37,25.15,'concrete joint'),(6.68,7.,25.18,'rim')):
        bevel('Caisson courses',finish,x,[(z0,0,width,width+19,2.61),(z1,0,width,width+19,2.61)])
    for sy in sides:
        for ux in range(-8,9,4):
            box('Fender plates','brushed',x+ux,sy*22.15,3.84,1.73,.34,4.76)
            box('Fender blocks','sealant',x+ux,sy*22.42,3.84,1.18,.39,4.44)
        for ux in range(-16,17,4):
            box('Fender blocks','sealant',x+sy*12.74,ux,3.8,.52,1.32,4.38)
        for z in range(145,208,4):
            bevel('Lift lines','form seam',x,[(z,0,8.42,7.72,.62),(z+.034,0,8.42,7.72,.62)])
        for h in (.28,.86):
            rod('Gallery rail','zinc',(x-4.0,sy*6.492,122.39+h),(x+4.,sy*6.492,122.39+h),.048)
            rod('Gallery rail','zinc',(x+sy*4.431,-6.52,122.39+h),(x+sy*4.431,6.52,122.39+h),.048)
        for ix in range(-4,5):
            rod('Gallery uprights','brushed',(x+ix,sy*6.492,122.32),(x+ix,sy*6.492,123.27),.039)
            rod('Gallery uprights','brushed',(x+sy*4.431,ix*1.614,122.32),(x+sy*4.431,ix*1.614,123.27),.039)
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
                for sx in sides:
                    for dy in sides:
                        rod('Baseplate bolts','stainless',(j+sx*.482,sy*14.23+dy*.311,deck(j)+.429),(j+sx*.482,sy*14.23+dy*.311,deck(j)+.528),.056,n=6)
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
    if g in ('Stays','Lighting','Anchor sleeves','Anchor seals','Anchor rings','Tyres','Alloys','Streetlight spigot'):
        for p in mesh.polygons:
            p.use_smooth=len(p.vertices)==4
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
                # A glyph's collinear cap vertices may create sliver triangles.
                # Flip the shared diagonal rather than dropping a face, which opens the mesh.
                for _ in range(64):
                    sliver=next((p for p in bm.faces if p.calc_area()<1e-6), None)
                    if sliver is None:break
                    e=max(sliver.edges,key=lambda edge:edge.calc_length())
                    bmesh.ops.rotate_edges(bm,edges=[e],use_ccw=False)
                assert all(p.calc_area()>1e-9 for p in bm.faces),ch
                assert all(e.is_manifold for e in bm.edges),ch
                bm.normal_update()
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

# Cycles procedural finishes applied after export; GLB has the plain PBR equivalents.
def grain(key,scale,relief,stretch=(1,1,1),factor=.27):
    m=mats[key];t=m.node_tree;n=t.nodes;l=t.links;p=n.get('Principled BSDF')
    c=n.new('ShaderNodeTexCoord'); c.location=(-1120,0)
    a=n.new('ShaderNodeVectorMath');a.operation='MULTIPLY';a.inputs[1].default_value=stretch
    a.location=(-920,0);l.new(c.outputs['Object'],a.inputs[0])
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=6;tex.inputs['Roughness'].default_value=.62
    tex.location=(-715,0);l.new(a.outputs[0],tex.inputs[0])
    r=n.new('ShaderNodeValToRGB');r.location=(-475,30)
    for j,el in enumerate(r.color_ramp.elements):
        el.position=.26+.48*j;el.color=tuple(i*(1+factor*(2*j-1)) for i in m.diffuse_color[:3])+(1,)
    l.new(tex.outputs[0],r.inputs[0]);l.new(r.outputs[0],p.inputs['Base Color'])
    b=n.new('ShaderNodeBump');b.location=(-413,-302);b.inputs['Strength'].default_value=.29;b.inputs['Distance'].default_value=relief
    l.new(tex.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
for k in ('oxide','lip','facet','gable','beam','form seam'):grain(k,.91,.003,(1,1,.17),.22)
for k in ('base','rim','soaked granite'):grain(k,1.10,.008,(1,1,.35),.41)
for k in ('streak','lane'):grain(k,2.87,.003,(.17,1,1),.35)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'yangpu.blend'),compress=True)
