"""Nanpu | Blender 4.3.2 · run blender -b -t 2 -P build.py -- ./out
The editable main-source.blend contains only the main span. No location data or media needed.
The procedural interchange is a shape study, not a surveyed set of routes.
"""
# SPDX-License-Identifier: MIT
import bpy,bmesh,sys,json,math,random
from math import sin, cos, pi
from pathlib import Path
from collections import defaultdict
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=Path(args[0] if args else 'out').resolve()
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
with bpy.data.libraries.load(str(Path(__file__).with_name('main-source.blend')),link=False) as (source,target):
 target.collections=[next(c for c in source.collections if c.startswith('01 Main'))]
bridge=target.collections[0]
sc.collection.children.link(bridge)
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c

base=col("NP · vessel & wake")
features=col("NP · tower & superstructure")
def sr(v):
 return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
def mat(n,h,rough=.45,metal=0):
 a=bpy.data.materials.new(n);a.use_nodes=True
 p=next(x for x in a.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 c=(*[sr(int(h[i:i+2],16)/255) for i in (0,2,4)],1)
 p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;a.diffuse_color=c
 return a
m={}
def weather(name,cold,warm,scale,depth):
 a=m[name];nd=a.node_tree.nodes;lk=a.node_tree.links
 p=next(x for x in nd if x.type=='BSDF_PRINCIPLED')
 co=nd.new('ShaderNodeTexCoord');n=nd.new('ShaderNodeTexNoise')
 n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3
 lk.new(co.outputs['Object'],n.inputs['Vector'])
 r=nd.new('ShaderNodeValToRGB')
 for i,k in enumerate((cold,warm)):
  q=r.color_ramp.elements[i];q.position=.20+i*.63
  q.color=(*[sr(int(k[j:j+2],16)/255) for j in (0,2,4)],1)
 lk.new(n.outputs['Fac'],r.inputs[0]);lk.new(r.outputs[0],p.inputs['Base Color'])
 if depth:
  b=nd.new('ShaderNodeBump');b.inputs['Strength'].default_value=.16;b.inputs['Distance'].default_value=depth
  lk.new(n.outputs['Fac'],b.inputs['Height']);lk.new(b.outputs[0],p.inputs['Normal'])
batch=defaultdict(lambda:([],[]))
def geom(c,n,ma,v,f):
 vv,ff=batch[(c,n,ma)];offset=len(vv);vv.extend(v);ff.extend(tuple(i+offset for i in face) for face in f)
cube_f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def bv(c,n,ma,p,s,ang=0):
 x,y,z=p; a,b,h=[q*.5 for q in s];u,v=cos(ang),sin(ang)
 seq=[(-a,-b,-h),(a,-b,-h),(a,b,-h),(-a,b,-h),(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)]
 geom(c,n,ma,[(x+i*u-j*v,y+i*v+j*u,z+k) for i,j,k in seq],cube_f)
def beam(c,n,ma,a,b,r,k=7):
 a,b=Vector(a),Vector(b); ax=(b-a).normalized()
 u=ax.cross(Vector((0,0,1))) if abs(ax.z)<.97 else ax.cross(Vector((1,0,0)))
 u.normalize();w=ax.cross(u)
 vv=[tuple(p+r*(cos(i*2*pi/k)*u+sin(i*2*pi/k)*w)) for p in (a,b) for i in range(k)]
 ff=[tuple(range(k-1,-1,-1)),tuple(range(k,k*2))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
 geom(c,n,ma,vv,ff)
def mesh(c,n,ma,v,f):
 me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.to_mesh(me);bm.free()
 ob=bpy.data.objects.new(n,me);c.objects.link(ob);me.materials.append(m[ma]);return ob
def sec_tube(c,n,matl,sections):
 k=len(sections[0]);v=[p for arr in sections for p in arr]
 f=[tuple(range(k-1,-1,-1))]+[(k*i+j,k*i+(j+1)%k,k*(i+1)+(j+1)%k,k*(i+1)+j) for i in range(len(sections)-1) for j in range(k)]
 f.append(tuple(range(len(v)-k,len(v))));geom(c,n,matl,v,f)
def between_box(c,n,ma,a,b,w,h):
 a,b=Vector(a),Vector(b);v=(b-a).normalized()
 up=Vector((0,0,1));u=v.cross(up)
 if u.length<.001:u=v.cross(Vector((1,0,0)))
 u.normalize();t=u.cross(v); t.normalize()
 sec_tube(c,n,ma,[[tuple(p+u*i*w*.5+t*j*h*.5) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for p in (a,b)])

# BEGIN SHIP | Synthetic loaded inland freighter; proportions in metres.
# The original drive direction, placement and presentation camera are unchanged.
def huangpu_freighter():
 rng=random.Random(526)
 for ma,h,r,k in [('River blue','253A45',.54,.19),('Immersion','623930',.63,.04),
  ('Oxide plate','874635',.63,.06),('Boot top','4F3029',.63,.12),('Deck green','42564E',.68,.08),
  ('Raw teak','746756',.73,.08),('Scupper','1F292C',.73,.1),('Rubbing steel','30383C',.5,.38),
  ('Hatch canvas','6B7470',.86,.03),('Hatch seam','484D4B',.8,0),('Shipside enamel','DBDFDB',.43,.18),
  ('Bridge blue','294355',.13,.55),('Bridge grey','536B73',.15,.61),('Window rubber','1B2529',.77,.04),
  ('Vent blade','57686A',.63,.24),('Orange buoy','D8662E',.49,0),('Chafe','8C735F',.64,.13),
  ('Boat cordage','BAA982',.81,0),('Zinc rail','939B9B',.44,.42),('Fender','212223',.82,.02)]:
  m[ma]=mat(ma,h,r,k)
 for ma,h1,h2,scale,depth in [
  ('River blue','162834','41535A',64,.00036),('Boot top','492D22','9B5740',87,.00040),
  ('Deck green','253933','50675E',63,.00028),('Shipside enamel','BCBEB2','F1F3EC',44,.00019),
  ('Hatch canvas','495952','8C9684',51,.00034),('Rubbing steel','1D2226','494C48',71,.00030)]:
  weather(ma,h1,h2,scale,depth)
 def P(x,y,z):return (.0121*x,.0121*y,.0121*z)
 def box(n,ma,x,y,z,w,d,h):bv(base,'Barge | '+n,ma,P(x,y,z),(.0121*w,.0121*d,.0121*h))
 def rod(n,ma,a,b,r,k=7):beam(base,'Barge | '+n,ma,P(*a),P(*b),r*.0121,k)
 def ring(n,ma,p,ax,ay,r,thick,k=16):
  def point(a):return tuple(Vector(p)+r*(cos(a)*Vector(ax)+sin(a)*Vector(ay)))
  for j in range(k):rod(n,ma,point(j*2*pi/k),point((j+1)*2*pi/k),thick,6)
 def strip(n,ma,a,b,w,h):between_box(base,'Barge | '+n,ma,P(*a),P(*b),.0121*w,.0121*h)
 # Slab sides only through the parallel midbody. The stern and forefoot taper
 # underwater independently of the flared upper plates and overhanging bow.
 stations=[(-38,3.02,2.83),(-37.4,4.40,2.76),(-35.2,5.7,2.60),(-32.4,6.30,2.47),
           (-29.7,6.35,2.40),(-19,6.35,2.30),(14,6.35,2.28),(22,6.34,2.33),(25,6.27,2.41),
           (28,6.06,2.59),(31,5.55,2.92),(33.5,4.69,3.26),(35.3,3.48,3.62),(36.4,2.27,3.77),(37.1,.37,3.91)]
 def halfwidth(y,w,z):
  loss=max(0,(y-22)/15)**2*.71+max(0,(-y-31)/7)**2*.46
  return w*(1-loss*max(0.,1-z/4))*(.98 if z<0 else 1.)
 def slab(n,ma,z0,z1,extra=0):
  bands=[]
  for y,w,h in stations:
   lo,hi=z0(h),z1(h)
   bands.append([P(side*(halfwidth(y,w,z)+extra),y,z) for side,z in [(-1,lo),(1,lo),(1,hi),(-1,hi)]])
  sec_tube(base,'Barge | '+n,ma,bands)
 slab('Bilge and waterline','Immersion',lambda h:-1.33,lambda h:.085)
 slab('Weathered boot stripe','Boot top',lambda h:.085,lambda h:.51)
 slab('Flared topsides','River blue',lambda h:.51,lambda h:h-.08)
 slab('Green working deck','Deck green',lambda h:h-.08,lambda h:h)
 slab('Gunwale rub rail','Rubbing steel',lambda h:h-.22,lambda h:h-.1,.075)
 for s in [-1,1]:
  for a,b in zip(stations,stations[1:]):
   p,w,h=a;q,v,j=b
   strip('Cap rail','Zinc rail',(s*w,p,h+.63),(s*v,q,j+.63),.094,.080)
   strip('Low bulwark','River blue',(s*w,p,h+.30),(s*v,q,j+.30),.1,.604)
   strip('Chine guard','Rubbing steel',(s*halfwidth(p,w,1.54),p,1.54),(s*halfwidth(q,v,1.54),q,1.54),.115,.146)
  for j in range(23):
   y=-28+j*2.30
   box('Freeing port','Scupper',s*6.396,y,2.51,.022,.54,.136)
   box('Plate butt','Rubbing steel',s*6.358,y+.42,1.32,.018,.025,1.67)
  for j in range(110):
   y=rng.uniform(-28,21.5);z=rng.choice([.48,1.52,2.10,2.51]);h=rng.uniform(.031,.50)
   ma=rng.choice(['Oxide plate','Chafe','Rubbing steel','Scupper'])
   box('Rain streak',ma,s*(6.358 if z<2.2 else 6.402),y,z-h/2,rng.uniform(.01,.018),rng.uniform(.021,.091),h)
  # Rubber tyre fenders suspended from small chain loops.
  for y in [-28,-24,-18,-9,1,10,18]:
   h=1.42+rng.uniform(-.19,.21)
   for d in [-1,1]:rod('Fender chain','Zinc rail',(s*6.46,y+.28*d,h+.33),(s*6.40,y+.50*d,2.95),.024,5)
   ring('Tyre fender','Fender',(s*6.55,y,h),(0,1,0),(0,0,1),.48,.145,12)
  for j in range(8):
   box('Draft ticks','Shipside enamel',s*6.38,-25.8,.24+j*.175,.038,.22 if j%2 else .35,.049)
  for y in [-34.1,29.1,32.1]:
   x=s*(4.44 if y<0 else (4.98 if y<30 else 4.23));z=2.62 if y<0 else (2.89 if y<30 else 3.18)
   box('Bitts plate','Rubbing steel',x,y,z,.66,1.31,.14)
   for d in [-.38,.38]:
    rod('Bitt','Rubbing steel',(x,y+d,z),(x,y+d,z+.62),.149,10)
    rod('Bitt top','Zinc rail',(x,y+d,z+.58),(x,y+d,z+.66),.202,10)
 # Raised hatch coaming and differentially sagged green-grey textile covers.
 box('Coaming','River blue',0,2.15,3.34,10.14,45.60,2.18)
 for s in [-1,1]:
  box('Rust cap','Oxide plate',s*5.12,2.15,4.39,.25,45.88,.16)
  for j in range(39):
   y=-20.36+1.18*j
   box('Coaming ribs','Deck green',s*5.12,y,3.44,.186,.12,1.85)
  for j in range(18):
   y=-20+j*2.62
   rod('Walkway stanchion','Zinc rail',(s*5.86,y,2.32),(s*5.86,y,3.51),.032)
  for z in [3.07,3.5]:rod('Walkway handrail','Zinc rail',(s*5.86,-20,z),(s*5.86,24.55,z),.026)
 for j in range(9):
  yy=-20.54+5.06*j
  covers=[]
  for q in range(9):
   y=yy+5.04*q/8;w=5.13;z=4.60-.114*sin(q*pi/8)+rng.uniform(-.033,.032)
   covers.append([P(x,y,h) for x,h in [(-w,4.39),(w,4.39),(w,z),(2,z+.32),(0,z+.45),(-2,z+.32),(-w,z)]])
  sec_tube(base,'Barge | Soft covers','Hatch canvas',covers)
  for s in [-1,1]:
   rod('Cover seam','Hatch seam',(0,yy,5.075),(s*5.17,yy,4.62),.047)
   rod('Cover tie','Boat cordage',(s*5.17,yy,4.62),(s*5.38,yy+.68,3.05),.037)
   rod('Cover tie','Boat cordage',(s*5.38,yy+.68,3.05),(s*5.17,yy+1.36,4.62),.037)
 # Wheelhouse stepped above a low, wider accommodation deck. Standing
 # glazing is split into separate panes; there is no continuous black stripe.
 box('After accommodation','Shipside enamel',0,-28.16,3.76,9.96,9.64,2.89)
 box('Promenade awning','Deck green',0,-28.16,5.24,11.34,10.47,.24)
 box('Aft upper cabin','Shipside enamel',0,-27.22,6.32,8.31,5.81,2.27)
 box('Navigation deck','Shipside enamel',0,-26.38,7.52,10.04,6.98,.29)
 box('Bridge base','Shipside enamel',0,-25.68,8.07,7.95,4.94,1.03)
 box('Pilot roof','Shipside enamel',0,-25.42,10.14,9.08,6.35,.26)
 box('Pilot roof rim','Deck green',0,-25.42,10.29,9.19,6.45,.116)
 for s in [-1,1]:
  for j in range(5):
   y=-31.48+j*1.69
   box('Porthole frame','Window rubber',s*4.99,y,4.06,.08,.94,.93)
   box('Porthole','Bridge blue',s*5.04,y,4.06,.04,.80,.79)
  for j in range(4):
   box('Upper window','Bridge blue',s*4.17,-29.14+j*1.27,6.54,.08,.84,.86)
   box('Pilot glass','Bridge grey' if j==1 else 'Bridge blue',s*3.97,-27.36+j*1.26,9.23,.098,1.204,1.52)
  for j in range(5):
   box('Pilot mullion','Shipside enamel',s*3.971,-28+j*1.259,9.23,.133,.081,1.54)
  for j in range(7):
   box('Bridge glazing','Bridge blue' if j%3 else 'Bridge grey',-3.39+1.13*j,-25.56+s*2.52,9.23,1.065,.09,1.53)
   box('Bridge frame','Shipside enamel',-3.955+1.13*j,-25.56+s*2.52,9.23,.080,.133,1.53)
  for z,y0,y1,w in [(5.38,-33.1,-23.19,5.47),(7.62,-29.61,-23.18,4.96)]:
   for j in range(8):
    y=y0+(y1-y0)*j/7
    rod('Rail posts','Shipside enamel',(s*w,y,z),(s*w,y,z+1.04),.034)
   for h in [.5,1.04]:rod('Rail','Shipside enamel',(s*w,y0,z+h),(s*w,y1,z+h),.031)
  ring('Life ring','Orange buoy',(s*5.54,-26.1,5.95),(0,1,0),(0,0,1),.415,.102,16)
  rod('Stack','Rubbing steel',(s*3.80,-32,5.31),(s*3.80,-32,8.69),.358,12)
  rod('Stack collar','Oxide plate',(s*3.8,-32,7.3),(s*3.8,-32,7.95),.364,12)
  box('Nav light bracket','River blue',s*4.26,-25.82,10.48,.40,.62,.31)
  # Bow anchor windlass, bollards and a pair of mooring line reels.
  rod('Windlass axle','Rubbing steel',(s*.42,29.30,3.64),(s*2.33,29.30,3.64),.43,12)
  for u in [.42,1.53,2.36]:rod('Winch drum flange','River blue',(s*u,29.30,3.64),(s*(u+.12),29.30,3.64),.63,12)
  box('Winch bedding','Deck green',s*1.58,29.30,3.16,2.66,1.69,.56)
  for j in range(9):
   rod('Foredeck rail','Zinc rail',(s*4.71,25+j*.95,2.60),(s*4.71,25+j*.95,4.28),.043)
  rod('Foredeck rail','Zinc rail',(s*4.71,25,4.28),(s*4.71,32.6,4.28),.043)
  box('Aft vents','Vent blade',s*3.32,-33.02,3.62,1.76,.11,1.18)
  for j in range(6):box('Vent blade','Shipside enamel',s*3.32,-33.10,3.13+.18*j,1.74,.1,.052)
 for j in range(3):box('Stern windows','Bridge grey',-1.85+j*1.85,-33.01,4.12,1.15,.1,.91)
 for j in range(5):box('Upper stern window','Bridge blue',-2.95+j*1.47,-30.16,6.54,1,.116,.92)
 rod('Mast','Shipside enamel',(0,-25.38,10.33),(0,-25.38,14.86),.088,9)
 rod('VHF whip','Zinc rail',(0,-25.38,14.85),(0,-25.38,16.32),.031)
 box('Scanner mount','Shipside enamel',0,-25.38,12.11,1.56,.48,.31)
 box('Radar','Shipside enamel',0,-25.38,12.46,2.18,.33,.26)
 rod('Jack staff','Zinc rail',(0,34.21,3.46),(0,34.21,6.61),.046)
 for s in [-1,1]:
  rod('Stay','Zinc rail',(0,-25.38,14.02),(s*3.61,-26.5,10.32),.024)
  rod('Antenna','Zinc rail',(s*3.60,-27,10.32),(s*3.60,-27,12.74),.025)
huangpu_freighter()
# END SHIP
sx=-.71;sy=-3.15;yaw=.049
for (c,name,ma),(v,f) in batch.items():
 ob=mesh(c,name,ma,v,f)
 ob.location=(sx,sy,.019)
 ob.rotation_euler.z=yaw
batch.clear()
def vleft(ps,i):
 a=Vector(ps[min(i+1,len(ps)-1)])-Vector(ps[max(0,i-1)])
 return Vector((-a.y,a.x,0)).normalized()
def ribbon(c,n,ma,ps,w,off,zbot,ztop):
 v=[]
 for i,p in enumerate(ps):
  p=Vector(p)+vleft(ps,i)*off;l=vleft(ps,i)*w/2
  for q,dz in [(p-l,zbot),(p+l,zbot),(p+l,ztop),(p-l,ztop)]:v.append((q.x,q.y,q.z+dz))
 f=[(3,2,1,0)]
 for i in range(len(ps)-1):
  for j in range(4):f.append((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j))
 l=len(v)-4;f.append(tuple(range(l,l+4)));geom(c,n,ma,v,f)
# Puxi: a descending double return; Pudong: a gently curving divided approach.
helix=col('02 Puxi | helix study');east=col('03 Pudong | approach study')
for label,h in [('Asphalt','434445'),('Cast pier','BDBAAE'),('Rail','788284'),('Traffic white','E2DED0')]:
 m[label]=mat(label,h,.72)
weather('Asphalt','31363A','555450',100,.00006)
weather('Cast pier','908878','D6D5CB',24,.00014)
for side in [-1,1]:
 r=1.24-side*.067
 path=[(-4.23-r*sin(t),1.24-r*cos(t),.491-.411*t/(2.5*pi)) for t in [2.5*pi*j/300 for j in range(301)]]
 x,y,z=path[-1]
 path+=[(x,y+.89*k/30,z-.04*k/30) for k in range(1,31)]
 link=[(4.23+j*.04,.066*side+.38*(1-cos(j*pi/110)),.491-.44*j/110) for j in range(111)]
 for c,pts in [(helix,path),(east,link)]:
  ribbon(c,'Roadway','Asphalt',pts,.122,0,-.003,0)
  ribbon(c,'Approach slab','Cast pier',pts,.123,0,-.024,-.003)
  for s in [-1,1]:
   ribbon(c,'Curb','Cast pier',pts,.0042,.059*s,0,.008)
   ribbon(c,'Top rail','Rail',pts,.0021,.059*s,.008,.01)
   ribbon(c,'Edge paint','Traffic white',pts,.0013,.054*s,.0001,.00027)
   for j in range(1,len(pts)-2,3):
    ribbon(c,'Lane markings','Traffic white',pts[j:j+2],.0012,.0178*s,.0001,.0003)
  for j in range(6,len(pts)-2,11):
   x,y,z=pts[j];sgn=math.atan2(pts[j+1][1]-y,pts[j+1][0]-x)
   lower=max([p[2]+.016 for p in pts if p[2]<z-.05 and math.hypot(p[0]-x,p[1]-y)<.05] or [.017])
   beam(c,'Approach pier','Cast pier',(x,y,lower),(x,y,z-.032),.015,12)
   bv(c,'Pier cap','Cast pier',(x,y,z-.029),(.049,.103,.01),sgn)
   loc=Vector((x,y,z))+vleft(pts,j)*side*.058
   top=loc+Vector((0,0,.074))
   beam(c,'Luminaire','Rail',loc,top,.0011)
   beam(c,'Cantilever','Rail',top,top-vleft(pts,j)*side*.031,.00072)
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
batch.clear()
def detail(m, color_pair, hf, bump_strength, distance, roughness):
    nt=m.node_tree;nn=nt.nodes;ll=nt.links
    p=next((x for x in nn if x.type=='BSDF_PRINCIPLED'),None)
    if not p:return
    def get(t,s):
        v=nn.new(t);v.label=s;return v
    cp=get('ShaderNodeTexCoord','Texture in scene length')
    fine=get('ShaderNodeTexNoise','Micro surface');fine.inputs['Scale'].default_value=hf;fine.inputs['Detail'].default_value=2.0
    wide=get('ShaderNodeTexNoise','Larger variation');wide.inputs['Scale'].default_value=14;wide.inputs['Detail'].default_value=4.0
    for v in (fine,wide):ll.new(cp.outputs['Object'],v.inputs['Vector'])
    color=get('ShaderNodeValToRGB','Albedo variation')
    for i,col in enumerate(color_pair):
        color.color_ramp.elements[i].color=(*col,1);color.color_ramp.elements[i].position=.22+i*.56
    ll.new(wide.outputs['Fac'],color.inputs[0]);ll.new(color.outputs[0],p.inputs['Base Color'])
    bump=get('ShaderNodeBump','Grain / subtle ripple');bump.inputs['Strength'].default_value=bump_strength;bump.inputs['Distance'].default_value=distance
    ll.new(fine.outputs['Fac'],bump.inputs['Height']);ll.new(bump.outputs['Normal'],p.inputs['Normal'])
    for lk in list(p.inputs['Roughness'].links):ll.remove(lk)
    p.inputs['Roughness'].default_value=roughness
for name,colors,hf,strength,dist,rough in [

    ('NP lane asphalt',((.025,.028,.03),(.087,.090,.092)),2150,.31,.00005,.79),
    ('NP floodwall',((.16,.151,.121),(.33,.32,.28)),570,.25,.00017,.87),
    ('NP concrete sunlight',((.27,.251,.207),(.52,.5,.44)),825,.17,.00011,.83),
    ('Ivory concrete',((.43,.408,.364),(.62,.60,.54)),700,.16,.00010,.76),
    ('NP bridge rust-red',((.125,.052,.035),(.26,.115,.077)),740,.18,.00008,.52),
]:
    if bpy.data.materials.get(name):detail(bpy.data.materials[name],colors,hf,strength,dist,rough)
main=col('NP · traffic')
roadw=.3035;lanes=6;L=4.23
def z_at(x):return .515-.024*(x/L)**2+.00011
m['Vehicle blue']=mat('Vehicle blue','465C72',.38,.44)
m['Vehicle vermilion']=mat('Vehicle vermilion','B43C30',.36,.49)
# Traffic as independent colour batches: two body profiles, daylight reflectors,
# tyre sidewalls, inner hubs and curved, overhanging belt lines. Dimensions local.
for key,h,r,k in [
 ('Pearl','E9EBED',.23,.23),('Cobalt','22354F',.19,.48),('Silver','A9B6BF',.26,.42),
 ('Lacquer','202328',.2,.55),('Brake','B42E22',.18,.2),('Tread','161719',.88,0),
 ('Shaded sidewall','363737',.58,0),('Sill','647178',.32,.62),('Windscreen','20333E',.12,.36),
 ('Grip paint','CCC9B8',.77,0),('Sealant','494743',.77,0),('Pale steel','C3CCCE',.36,.35),
 ('Fresh mix','4B4E50',.82,0),('Tower enamel','E2E0D5',.41,.08),('Curb reflector','F19F22',.34,.15)]:
 m[key]=mat(key,h,r,k)
def traffic(x,s,lane,rng):
 y=s*(.0063+(roadw*.405-.0063)*(lane+.5)/(lanes//2))+rng.uniform(-.0012,.0012)
 z=z_at(x); slope=(z_at(x+.005)-z_at(x-.005))*100
 body=rng.choice(['Pearl','Silver','Lacquer','Cobalt','Vehicle blue','Pearl','Lacquer','Vehicle vermilion'])
 wagon=rng.choice([True,False,False]); roof=.0161 if wagon else .014
 def p(a,b,h):return x-s*a,y-s*b,z+h-s*a*slope
 def v(n,ma,a,b,h,u,w,t):bv(main,n,ma,p(a,b,h),(u,w,t))
 def section(a,b,h,top):
  return [p(a,j,k) for j,k in [(-b+.001,h),(b-.001,h),(b,h+.001),(b,top-.001),(b-.001,top),(-b+.001,top),(-b,top-.001),(-b,h+.001)]]
 sec_tube(main,'Coachwork',body,[section(a,b,h,t) for a,b,h,t in [(-.023,.008,.0035,.009),(-.019,.0092,.0021,.0098),(.013,.0093,.0018,.0093),(.021,.0087,.0026,.0079),(.023,.0077,.0034,.0069)]])
 a=-.0202 if wagon else -.015; back=-.017 if wagon else -.009
 sec_tube(main,'Curved glazing','Windscreen',[[p(u,v,k) for u,v in [(a,-.0086),(a,.0086),(.014,.0086),(.014,-.0086)] for k in [.0091]],[p(u,v,roof) for u,v in [(back,-.0074),(back,.0074),(.005,.0074),(.005,-.0074)]]])
 v('Roof panel',body,(back+.005)/2,0,roof,.005-back,.0147,.00065)
 for t in (-1,1):
  v('Rear optics','Brake',-.023,t*.0058,.0074,.0006,.0041,.0017)
  v('Headlamp','Pearl',.0229,t*.0057,.0058,.0006,.0036,.0013)
  v('Side mirrors',body,.008,t*.0099,.0099,.002,.002,.0011)
  for a1,b in [(a,back),(-.002,-.002),(.014,.005)]:
   between_box(main,'Pillars',body,p(a1,t*.0086,.009),p(b,t*.00745,roof),.00087,.00078)
  for a in [-.0144,.0148]:
   beam(main,'Tyre','Tread',p(a,t*.006,.00341),p(a,t*.00985,.00341),.00342,12)
   beam(main,'Hub','Silver',p(a,t*.00985,.00341),p(a,t*.0101,.00341),.00218,10)
   beam(main,'Hub shadow','Sill',p(a,t*.0101,.00341),p(a,t*.01025,.00341),.00146,8)
 v('Air intake','Tread',.023,0,.0047,.0007,.007,.0017)
 v('Rear plate','Cobalt',-.023,0,.006,.0007,.0042,.00135)
rng=random.Random(1987)
for s in (-1,1):
 for lane in range(lanes//2):
  xx=-L+rng.uniform(.05,.87)
  while xx<L-.04:
   traffic(xx,s,lane,rng);xx+=rng.uniform(.26,.96)
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
batch.clear()
# Tower detail pass. Dimensions for the small fittings are inferred visual proxies.
for label,h,r,k in [('Red enamel','AD241C',.46,.18),('Grey mast','777C79',.45,.44),('Survey light','B11F11',.33,.12),('Access steel','687073',.33,.52),('Porcelain white','D3CFC4',.44,.18),('Formwork joint','8D877B',.79,0),('Surface grime','726C5F',.7,.17)]:
 m[label]=mat(label,h,r,k)
for ob in list(sc.objects):
 if ob.name.startswith('NP 塔梁红色桥名'):
  bm=bmesh.new();bm.from_mesh(ob.data)
  bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
  bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000015)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  bm.normal_update()
  bmesh.ops.dissolve_limit(bm,angle_limit=.017,verts=list(bm.verts),edges=list(bm.edges))
  bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="BEAUTY",ngon_method="BEAUTY")
  bmesh.ops.beautify_fill(bm,faces=list(bm.faces),edges=list(bm.edges),method="AREA")
  bm.to_mesh(ob.data);bm.free()
  ob.scale=(.78,.78,1.75)
  ob.location.z=1.016
  from mathutils import Matrix
  ob.rotation_euler=(Matrix.Rotation(pi,3,"Z")@ob.rotation_euler.to_matrix()).to_euler()
  ob.data.materials[0]=m['Red enamel']
 if ob.name.startswith(('Folded H portal','Lower H transverse','Nanpu H tower base')):
  mod=ob.modifiers.new('Cast corners','BEVEL');mod.width=.0016;mod.segments=3;mod.harden_normals=True
  ob.modifiers.new('Normals','WEIGHTED_NORMAL')
 if ob.name.startswith('Upper H transverse'):
  for mod in list(ob.modifiers):ob.modifiers.remove(mod)
  mod=ob.modifiers.new('Cap radius','BEVEL');mod.width=.0016;mod.segments=2
for x in [-2.115,2.115]:
 for s in (-1,1):
  y=s*.195
  bv(features,'Cap flashing','Grey mast',(x,y,1.5001),(.051,.052,.0012))
  for i in (-1,1):
   for j in (-1,1):
    xx=x+i*.022;yy=y+j*.022
    beam(features,'Lightning rod','Grey mast',(xx,yy,1.50),(xx,yy,1.519),.00049)
    beam(features,'Inspection railing','Access steel',(xx,yy,1.51),(x-i*.022,yy,1.51),.00037)
    beam(features,'Inspection railing returns','Access steel',(xx,yy,1.51),(xx,y-j*.022,1.51),.00037)
  beam(features,'Marker support','Grey mast',(x,y,1.50),(x,y,1.517),.00151)
  beam(features,'Obstruction marker','Survey light',(x,y,1.517),(x,y,1.52),.00211)
  for z0,z1,u0,u1,v0,v1,w0,w1 in [(.08,.51,.047,.041,.296,.270,.216,.198),(.51,1.09,.041,.033,.270,.245,.198,.181),(1.09,1.5,.033,.026,.245,.221,.181,.169)]:
   for j in range(1,math.ceil((z1-z0)/.042)):
    t=j*.042/(z1-z0);z=z0+.042*j
    a=u0+(u1-u0)*t;b=v0+(v1-v0)*t;c=w0+(w1-w0)*t
    for sign in (-1,1):
     bv(features,'Casting lifts','Formwork joint',(x+sign*(a+.000018),s*(b+c)*.5,z),(.00006,b-c-.003,.00038))
     bv(features,'Form ties','Formwork joint',(x,s*((b if sign==1 else c)+sign*.000021),z),(a*2-.003,.00006,.00038))
  for sign in [-1,1]:
   n=23 if sign*x<0 else 22
   for j in range(n):
    t=j/(n-1);ax=x+sign*(.17+(1.88 if sign*x<0 else 1.922)*t);dz=.515-.024*(ax/4.23)**2
    a=Vector((x+sign*.021,s*(.215-.02*t),1+.455*t));b=Vector((ax,s*.14,dz))
    u=(b-a).normalized();location=a+u*((.034-t*.007-.021)/abs(u.x))
    beam(features,'Stay exit tube','Porcelain white',a,location+.012*u,.00271,10)
    beam(features,'Spring seal','Access steel',location+.011*u,location+.015*u,.00283,10)
    beam(features,'Damping collar','Access steel',b.lerp(a,.033),b.lerp(a,.033)-u*.0037,.00305,10)
 for h in [-1,1]:
  between_box(features,'Beam drip cap','Grey mast',(x+h*.042,-.181,1.0758),(x+h*.042,.181,1.0758),.0039,.00148)
  for t in range(-8,9):
   bv(features,'Maintenance lamp','Access steel',(x+h*.045,t*.0198,1.002),(.0056,.0068,.0028))
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
batch.clear()
# Daylight: the stock lamps should not be glowing.
for material in bpy.data.materials:
 if material.use_nodes and material.name.startswith(('Lamp warm','NP signal','NP window warm')):
  for node in material.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':node.inputs['Emission Strength'].default_value=0

# Single procedural river; no external texture files.
water=mat('NP reflected water','494D41',.19)
m[water.name]=water
bv(base,'Huangpu | river',water.name,(0,0,.009),(50,50,.02))
m['Bank']=mat('Bank','545B46',.78)
m['Walk']=mat('Walk','999587',.78)
for side in [-1,1]:
 bv(base,'Shore','Bank',(side*11.07,0,.013),(18,44,.032))
 bv(base,'Path','Walk',(side*2.22,0,.028),(.29,44,.009))
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
batch.clear()
sc.world=bpy.data.worlds.new('Nishita daylight');sc.world.use_nodes=True
wt=sc.world.node_tree
sky=wt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=.42;sky.sun_rotation=1.2
wt.links.new(sky.outputs[0],wt.nodes['Background'].inputs[0]);wt.nodes['Background'].inputs[1].default_value=.25
# Gray-green, turbid water. Rays reflect the very same directional sky as the camera.
water=bpy.data.materials['NP reflected water'];nt=water.node_tree;n=nt.nodes;l=nt.links
pb=next(x for x in n if x.type=='BSDF_PRINCIPLED')
def clear(socket):
 for q in list(socket.links):l.remove(q)
for k in ('Base Color','Roughness','Normal','Metallic'):clear(pb.inputs[k])
pb.inputs['IOR'].default_value=1.333
pb.inputs['Metallic'].default_value=0
pb.inputs['Transmission Weight'].default_value=0
tc=n.new('ShaderNodeTexCoord')
def anisotropic(scale,xy,offset):
    m=n.new('ShaderNodeVectorMath');m.operation='MULTIPLY';m.inputs[1].default_value=xy
    l.new(tc.outputs['Object'],m.inputs[0])
    a=n.new('ShaderNodeVectorMath');a.operation='ADD';a.inputs[1].default_value=offset
    l.new(m.outputs[0],a.inputs[0])
    x=n.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=scale
    x.inputs['Detail'].default_value=2.2;x.inputs['Roughness'].default_value=.64
    l.new(a.outputs[0],x.inputs[0]);return x
tint=anisotropic(1.33,(1.6,.43,1.0),(0,2,11))
ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22
ramp.color_ramp.elements[0].color=(.034,.041,.025,1)
ramp.color_ramp.elements[1].position=.78
ramp.color_ramp.elements[1].color=(.082,.086,.060,1)
l.new(tint.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],pb.inputs['Base Color'])
v=anisotropic(3.35,(.54,1.75,1),(0,7,3))
sp=n.new('ShaderNodeMapRange');sp.clamp=True;sp.inputs['To Min'].default_value=.13;sp.inputs['To Max'].default_value=.27
l.new(v.outputs['Fac'],sp.inputs[0]);l.new(sp.outputs[0],pb.inputs['Roughness'])
last=None
for s,k,d,mag,off in [(24,(.82,1.50,1),.0032,.55,(0,0,9)),
                     (133,(1.40,.76,1),.00125,.34,(0,3,0)),
                     (640,(.83,1.24,1),.00029,.24,(4,0,0))]:
  v=anisotropic(s,k,off);b=n.new('ShaderNodeBump')
  b.label='River chop in multiple directions'
  b.inputs['Distance'].default_value=d;b.inputs['Strength'].default_value=mag
  l.new(v.outputs['Fac'],b.inputs['Height'])
  if last is not None:l.new(last,b.inputs['Normal'])
  last=b.outputs[0]
l.new(last,pb.inputs['Normal'])
# Retain wake network as a separately composable node.
wake=next((x for x in n if x.label in ('Diverging gravity ripples','Shallow wake normals')),None)
if wake:
 l.new(last,wake.inputs['Normal'])
 l.new(wake.outputs[0],pb.inputs['Normal'])

nodes=n;wlink=l.new;t=tc
# BEGIN SHIP WAKE | use the existing river shader and its fine normal.
def river_wash():
 def op(mode,a,b=0):
  no=nodes.new('ShaderNodeMath');no.operation=mode;no.label='River wash'
  for i,v in enumerate([a,b]):
   if isinstance(v,(int,float)):no.inputs[i].default_value=v
   else:wlink(v,no.inputs[i])
  return no.outputs[0]
 def mul(a,b):return op('MULTIPLY',a,b)
 def add(a,b):return op('ADD',a,b)
 def sub(a,b):return op('SUBTRACT',a,b)
 def abs1(a):return op('ABSOLUTE',a)
 def mx(a,b):return op('MAXIMUM',a,b)
 def smooth_band(a,w):return mx(0,sub(1,mul(abs1(a),1/w)))
 def turb(f):
  n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=3.4
  wlink(t.outputs['Object'],n.inputs['Vector']);return sub(n.outputs[0],.5)
 wet=nodes.new('ShaderNodeSeparateXYZ');wlink(t.outputs['Object'],wet.inputs[0])
 dx=sub(wet.outputs['X'],sx);dy=sub(wet.outputs['Y'],sy)
 along=sub(.44,add(mul(dx,-sin(yaw)),mul(dy,cos(yaw))));away=sub(along,.885)
 x=abs1(add(mul(dx,cos(yaw)),mul(dy,sin(yaw))))
 eddy=turb(46);fine=turb(193)
 drift=add(x,mul(eddy,.031))
 # Broken oblique bow waves. The shoulders start at the stem, fold around
 # the hull and broaden toward the stern. Small crest wakes fade downstream.
 flank=sub(drift,add(.044,mul(along,.211)))
 bow=mul(smooth_band(flank,.024),mul(op('GREATER_THAN',along,0),smooth_band(along,1.41)))
 cut=mul(smooth_band(sub(drift,.078),.016),smooth_band(sub(along,.42),.48))
 # Air entrained behind the propeller dissipates in a widening fan, while
 # the upper hull creates a pair of diverging surface ripples.
 astern=mul(op('GREATER_THAN',away,0),smooth_band(away,1.37))
 wash=mul(astern,mx(0,sub(1,op('DIVIDE',drift,mx(.042,add(.055,mul(.131,away)))))))
 arm=sub(drift,add(.046,mul(away,.254)))
 aft=mul(astern,smooth_band(arm,.061))
 wake=add(mul(.72,cut),add(mul(.64,bow),add(mul(.63,aft),wash)))
 crest=mul(wake,add(mul(eddy,.59),add(mul(.69,fine),mul(op('SINE',add(mul(away,81),mul(x,146))),.24))))
 wp=nodes.new('ShaderNodeBump');wp.label='Diverging gravity ripples';wp.inputs['Strength'].default_value=.61
 wp.inputs['Distance'].default_value=.0065
 wlink(crest,wp.inputs['Height']);wlink(last,wp.inputs['Normal']);wlink(wp.outputs[0],pb.inputs['Normal'])
 foam=mul(wake,mx(0,add(.43,add(mul(eddy,2.17),mul(fine,2.19)))))
 foam_shader=nodes.new('ShaderNodeBsdfDiffuse');foam_shader.label='Air entrainment';foam_shader.inputs[0].default_value=(.70,.71,.64,1)
 wlink(wp.outputs[0],foam_shader.inputs['Normal'])
 sm=nodes.new('ShaderNodeMixShader');sm.label='Broken foam lines'
 wlink(foam,sm.inputs[0]);out_node=next(i for i in nodes if i.type=='OUTPUT_MATERIAL' and i.is_active_output)
 wlink(out_node.inputs[0].links[0].from_socket,sm.inputs[1]);wlink(foam_shader.outputs[0],sm.inputs[2]);wlink(sm.outputs[0],out_node.inputs[0])
river_wash()
# END SHIP WAKE

for name,location,aim,lens in [('Puxi',(-6.5,5.3,3.55),(-3.07,.57,.51),32),('Approach',(-3.94,-.09,.524),(-2.13,-.045,.881),26),('Main',(-5.6,-13.9,5.3),(-.67,.41,.48),41)]:
 bpy.ops.object.camera_add()
 cam=bpy.context.object;cam.name=name;sc.camera=cam
 cam.data.clip_start=.005;cam.data.clip_end=135;cam.data.lens=lens;cam.location=location
 cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
mode="nanpu"
sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False
sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=1500;sc.render.resolution_y=850;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=-.28
sc.render.filepath='//preview.jpg'

for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA'
  a.spaces.active.overlay.show_overlays=False
  a.spaces.active.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(mode+'.blend')),compress=True)
geometry=[o for c in (bridge,helix,east,features) for o in c.objects if o.type=='MESH']
for ob in bpy.context.view_layer.objects:ob.select_set(ob in geometry)
# GLB flat face normals are computed on import. Preserve the procedural material graph in the BLEND.
portable=[]
for ma in bpy.data.materials:
 if ma.use_nodes:
  p=next((x for x in ma.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
  if p:
   for key in ('Base Color','Normal'):
    for li in list(p.inputs[key].links):
     portable.append((ma.node_tree,li.from_socket,li.to_socket));ma.node_tree.links.remove(li)
bpy.ops.export_scene.gltf(filepath=str(out/(mode+'.glb')),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False,export_normals=False,export_apply=True)
for tree,source,target in portable:tree.links.new(source,target)
for ob in geometry:ob.select_set(False)
deps=bpy.context.evaluated_depsgraph_get();qa={'bridge_meshes':len(geometry),'triangles':0,'nonmanifold_edges':0,'degenerate_faces':0,'unassigned':0,'inverted_components':0}
for ob in geometry:
 evo=ob.evaluated_get(deps);mes=evo.to_mesh();mes.calc_loop_triangles();qa['triangles']+=len(mes.loop_triangles)
 bm=bmesh.new();bm.from_mesh(mes);qa['nonmanifold_edges']+=sum(not e.is_manifold for e in bm.edges)
 qa['degenerate_faces']+=sum(f.calc_area()<=1e-10 for f in bm.faces)
 qa['unassigned']+=int(not len(mes.materials))
 visited=set()
 for f in bm.faces:
  if f in visited:continue
  island=[f];visited.add(f);volume=0; origin=f.verts[0].co.copy()
  for q in island:
   for e in q.edges:
    for neighbor in e.link_faces:
     if neighbor not in visited:visited.add(neighbor);island.append(neighbor)
   v=[v.co-origin for v in q.verts]
   volume+=sum(v[0].dot(v[i].cross(v[i+1]))/6 for i in range(1,len(v)-1))
  qa['inverted_components']+=volume< -1e-9
 bm.free();evo.to_mesh_clear()


qa.update({'scale':'1:100','span_m':423,'main_length_m':846,'lanes':6,'stays':len(bpy.data.objects['NP 180 stays'].data.vertices)//16})
assert qa['stays']==180
print('AUDIT',qa,flush=True)
(out/'geometry-audit.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
assert not any(qa[k] for k in ('nonmanifold_edges','degenerate_faces','unassigned','inverted_components')),qa
