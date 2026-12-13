"""Hand-modeled illustrative Huangpu bulk carrier. No photo cut-outs or imported vessel mesh."""
import bpy,math,random,sys
from mathutils import Vector
from pathlib import Path
from collections import defaultdict
sc=bpy.context.scene
out=Path(__file__).parent
for o in list(sc.objects):
 if o.name.startswith('Barge |'):bpy.data.objects.remove(o,do_unlink=True)
group=bpy.data.collections.new('Huangpu · low-freeboard bulk carrier');sc.collection.children.link(group)
k=globals().get("SHIP_SCALE",.0121)
cx,cy,wet=globals().get("SHIP_ORIGIN",(.43,-2.08,-.0188))
rng=random.Random(2153)
def point(x,y,z):return (cx+k*x,cy+k*y,wet+k*z)
M={}
def paint(key,cold,light,r=.55,metal=.12):
 m=bpy.data.materials.new('Freighter · '+key);m.use_nodes=True;m.diffuse_color=(*cold,1)
 nt=m.node_tree;n=nt.nodes;l=nt.links;b=n.get('Principled BSDF')
 b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
 g=n.new('ShaderNodeNewGeometry');v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1/k,1/k,.28/k);l.new(g.outputs['Position'],v.inputs[0])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.57;noise.inputs['Detail'].default_value=4.2;l.new(v.outputs[0],noise.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB')
 for j,(p,c) in enumerate([(.22,cold),(.83,light)]):ramp.color_ramp.elements[j].position=p;ramp.color_ramp.elements[j].color=(*c,1)
 l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],b.inputs['Base Color'])
 grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=15;l.new(v.outputs[0],grain.inputs['Vector'])
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.02645*k
 l.new(grain.outputs['Fac'],bump.inputs['Height'])
 if key!='glazing':l.new(bump.outputs[0],b.inputs['Normal'])
 M[key]=m
for args in [
 ('hull',(.018,.022,.023),(.087,.094,.088),.57,.28),('wet',(.010,.014,.014),(.034,.041,.039),.35,.24),
 ('rust',(.060,.026,.019),(.234,.078,.035),.68,.20),('offwhite',(.38,.39,.35),(.76,.75,.64),.56,.14),
 ('steel',(.094,.11,.10),(.25,.26,.23),.45,.33),('hatch',(.075,.025,.019),(.28,.062,.044),.61,.24),
 ('glazing',(.015,.029,.039),(.068,.1,.12),.24,.60),('rubber',(.007,.008,.007),(.026,.03,.027),.78,.0),
 ('deck',(.044,.053,.041),(.169,.18,.146),.69,.18),('aluminium',(.12,.13,.12),(.34,.36,.35),.46,.36),
 ('orange',(.24,.058,.011),(.61,.22,.038),.56,.13),
]:paint(*args)
B=defaultdict(lambda:([],[]))
def geom(key,vs,fs):
 v,f=B[key];o=len(v);v.extend(point(*a) for a in vs);f.extend(tuple(o+j for j in face) for face in fs)
def tube(key,sec):
 N=len(sec[0]);verts=[p for row in sec for p in row]
 fs=[tuple(range(N-1,-1,-1))]+[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(sec)-1) for j in range(N)]
 fs.append(tuple(range(len(verts)-N,len(verts))));geom(key,verts,fs)
def bar(key,A,C,w,h):
 A=Vector(A);C=Vector(C);v=(C-A).normalized();u=v.cross(Vector((0,0,1)))
 if u.length<1e-5:u=v.cross(Vector((1,0,0)))
 u.normalize();t=u.cross(v)
 tube(key,[[tuple(p+u*w*i/2+t*h*j/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for p in (A,C)])
def box(key,x,y,z,w,d,h):bar(key,(x,y-d/2,z),(x,y+d/2,z),w,h)
def rod(key,A,C,r,N=9):
 A=Vector(A);C=Vector(C);a=(C-A).normalized();b=a.cross(Vector((0,0,1)))
 if b.length<1.e-5:b=a.cross(Vector((1,0,0)))
 b.normalize();u=a.cross(b)
 tube(key,[[tuple(p+r*(b*math.cos(j*math.tau/N)+u*math.sin(j*math.tau/N))) for j in range(N)] for p in (A,C)])
def ring(key,x,y,z,r,rr,N=22):
 pts=[(x,y+r*math.cos(i*math.tau/N),z+r*math.sin(i*math.tau/N)) for i in range(N)]
 for i in range(N):rod(key,pts[i-1],pts[i],rr,7)
# Bow sheer rises rapidly; the stern and bilges narrow below the waterline.
stations=[(-49.5,1.44,3.45),(-48.8,3.52,3.41),(-47,5.33,3.31),(-44,6.63,3.13),(-40,7.24,2.90),(-34,7.46,2.74),
 (-27,7.50,2.64),(-11,7.50,2.53),(13,7.50,2.47),(24,7.42,2.48),(30,7.14,2.57),(35,6.61,2.81),
 (39,5.70,3.25),(42.4,4.56,3.88),(45.4,3.27,4.68),(47.5,2.05,5.29),(49.0,.85,5.79),(49.8,.09,6.03)]
def hull_width(y,w,z,h):
 if z>=0:return w*(.89+.11*(z/h)**.82)
 return w*(.89-.27*min(-z/3.2,1)**1.4)
def band(key,z0,z1):
 sections=[]
 for y,w,h in stations:
  lo,hi=z0(h),z1(h)
  sections.append([(side*hull_width(y,w,z,h),y,z) for side,z in [(-1,lo),(1,lo),(1,hi),(-1,hi)]])
 tube(key,sections)
band('wet',lambda h:-3.25,lambda h:.24)
band('hull',lambda h:.24,lambda h:h-.14)
band('deck',lambda h:h-.14,lambda h:h)
for side in [-1,1]:
 for a,b in zip(stations,stations[1:]):
  y,w,h=a;yy,ww,hh=b
  bar('steel',(w*side,y,h-.10),(ww*side,yy,hh-.10),.13,.17)
 for j in range(43):
  y=-32+1.64*j
  x=7.33*side if y<25 else (7.32-(y-25)*.095)*side
  rod('offwhite',(x,y,2.58),(x,y,3.68),.033,6)
 for dz in [3.08,3.67]:
  rod('aluminium',(7.37*side,-32,dz),(7.30*side,24,dz),.038,7)
  rod('aluminium',(7.30*side,24,dz),(6.30*side,36,dz+.38),.038,7)
 for y in [-34,-25,-17,-8,3,13,22]:
  x=side*(7.34+rng.random()*.08)
  ring('rubber',x,y,1.50+rng.uniform(-.17,.14),.49+rng.random()*.18,.13)
  rod('steel',(x,y,2.02),(side*7.37,y+.25,2.72),.028)
 # The pale reinforced coaming has authentic narrow rectangular vents and a dark base.
 box('offwhite',side*5.94,-.3,3.46,.32,58.0,1.52)
 box('rust',side*6.12,-.28,2.75,.16,58.0,.16)
 for j in range(36):
  y=-28.1+j*1.60
  box('steel',side*6.12,y,3.41,.052,1.15,.33)
  box('offwhite',side*6.17,y+.64,3.39,.19,.13,1.25)
 # Full cap rail around elevated bow.
 for y,w,h in stations[-7:]:
  rod('steel',(side*w*.93,y,h),(side*w*.93,y,h+1.02),.036)
 for q in [-1,1]:
  y=39.1+q*.55
  rod('steel',(side*4.12,y,3.74),(side*4.12,y,4.54),.19)
  rod('aluminium',(side*4.12,y,4.49),(side*4.12,y,4.57),.26)
# Several guarded steel hatch leaves; crowns are not a dead-flat stock plane.
for j in range(8):
 y=-28.9+7.26*j
 tube('hatch',[[(-5.89,z,4.21),(5.89,z,4.21),(5.89,z,4.41),(3.15,z,4.56),(0,z,4.72),(-3.15,z,4.56),(-5.89,z,4.41)] for z in (y,y+7.12)])
 for x in (-5,-2.6,0,2.6,5):
  box('steel',x,y+.23,4.49+.21*(1-abs(x)/5),.17,.38,.13)
# Beveled accommodation, flare at wheelhouse corners; a lower stern, not stacked boxes.
def cabin(key,y0,y1,z0,z1,w0,w1,r0,r1):
 def sec(z,w,r):
  return [(-w+r,y0,z),(w-r,y0,z),(w,y0+r,z),(w,y1-r,z),(w-r,y1,z),(-w+r,y1,z),(-w,y1-r,z),(-w,y0+r,z)]
 tube(key,[list(reversed(sec(z0,w0,r0))),list(reversed(sec(z1,w1,r1)))])
cabin('offwhite',-45.6,-32.8,3.07,7.55,5.21,5.05,.96,1.12)
cabin('offwhite',-44.78,-33.65,7.54,8.18,5.32,5.50,1.04,1.11)
cabin('glazing',-44.66,-33.54,8.17,9.47,5.38,5.60,1.07,1.24)
cabin('offwhite',-44.90,-33.26,9.46,9.73,5.66,5.68,1.15,1.2)
cabin('deck',-44.91,-33.26,9.73,9.83,5.65,5.65,1.14,1.17)
for side in [-1,1]:
 for j in range(7):
  y=-43.29+j*1.40
  rod('offwhite',(side*5.398,y,8.16),(side*5.621,y,9.48),.062,6)
 for j in range(4):
  y=-43.8+j*2.38
  box('steel',side*5.135,y,5.63,.07,1.19,.94)
  box('glazing',side*5.19,y,5.64,.05,1.04,.79)
 for j in range(7):
  x=-4.28+j*1.43
  rod('offwhite',(x,-33.52,8.15),(x,-33.52,9.49),.057,6)
  rod('offwhite',(x,-44.70,8.15),(x,-44.70,9.49),.057,6)
 ring('orange',side*5.36,-36.25,6.64,.34,.073)
 ring('orange',side*5.36,-42.12,6.57,.34,.073)
 rod('steel',(side*2.01,-46,3.22),(side*2.01,-46,9.24),.29,10)
 rod('rust',(side*2.01,-46,8.7),(side*2.01,-46,9.24),.31,10)
# Anchor opening, bitts, exhaust, life ring, winch, and wire stays.
for side in [-1,1]:
 ring('rubber',side*3.77,42.2,3.40,.46,.065,20)
 for y in (-45.6,-31.6,34.8,41.0):
  x=side*(4.44 if y<39 else 3.57);z=3.05 if y<0 else (3.12 if y<38 else 3.84)
  box('steel',x,y,z,.79,1.48,.13)
  for dy in (-.45,.45):
   rod('steel',(x,y+dy,z),(x,y+dy,z+.59),.17,9)
   rod('aluminium',(x,y+dy,z+.55),(x,y+dy,z+.65),.22,9)
rod('aluminium',(-2.05,36.1,3.79),(2.05,36.1,3.79),.45,13)
rod('steel',(0,-39.2,9.71),(0,-39.2,15.35),.09,10)
rod('aluminium',(-1.44,-39.2,12.94),(1.44,-39.2,12.94),.068)
rod('steel',(0,-39.2,15.18),(0,-39.2,16.51),.02)
rod('steel',(0,46.1,5.43),(0,46.1,9.29),.059)
for sx in [-1,1]:
 rod('steel',(0,-39.2,14.67),(sx*4.18,-41,9.83),.024,7)
# Aft deck access and fixtures give the accommodation block physical depth.
for side in (-1,1):
 x=side*5.31
 bar('steel',(x,-46.85,3.54),(x,-44.83,7.53),.18,.22)
 bar('steel',(side*5.82,-46.85,3.54),(side*5.82,-44.83,7.53),.18,.22)
 for t in range(11):
  y=-46.83+2.04*t/10;z=3.53+3.95*t/10
  box('aluminium',side*5.57,y,z,.65,.29,.075)
 bar('offwhite',(side*5.81,-46.70,4.61),(side*5.81,-44.70,8.72),.063,.063)
 box('steel',side*5.20,-35.72,4.54,.15,1.03,2.05)
 box('offwhite',side*5.28,-35.72,4.55,.084,.90,1.92)
 box('glazing',side*5.33,-35.72,5.02,.056,.45,.51)
 rod('aluminium',(side*5.345,-36.00,4.31),(side*5.345,-35.79,4.31),.030)
 box('steel',side*5.22,-42.40,3.85,.12,1.92,1.02)
 for j in range(7):
  box('aluminium',side*5.30,-42.40,3.44+.126*j,.081,1.81,.038)
 box('offwhite',side*5.36,-38.70,7.53,.88,9.72,.15)
 for j in range(10):
  y=-43.51+j*1.06
  rod('aluminium',(side*5.72,y,7.60),(side*5.72,y,8.50),.033,6)
 for h in (8.04,8.50):
  rod('aluminium',(side*5.72,-43.51,h),(side*5.72,-33.97,h),.032,7)
 box('hatch',side*3.45,-42.04,10.02,1.28,2.20,.28)
 box('steel',side*2.45,-36.67,10.09,.81,1.50,.45)
 for j in range(5):
  y=-36.82+j*.18
  box('aluminium',side*2.44,y,10.34,.71,.029,.025)
 # The stain is natural metal wear, not a pasted repeating texture; raised welds
 # are extremely narrow and broken into real plate lengths.
 for (y,w,h),(y1,w1,h1) in zip(stations[4:-1],stations[5:]):
  maxz=min(h,h1)-.32
  z=.62+(.05 if side<0 else 0)
  if maxz<z:continue
  bar('steel',(side*hull_width(y,w,z,h),y,z),(side*hull_width(y1,w1,z,h1),y1,z),.022,.018)
 for y in [-25,-10,6,21,32,38,43.7]:
  for (a,w,h),(b,w1,h1) in zip(stations,stations[1:]):
   if a<=y<b:
    t=(y-a)/(b-a);f=w+(w1-w)*t;top=h+(h1-h)*t
    def sidepoint(z):return (side*(hull_width(y,f,z,top)+.004),y,z)
    bar('hull',sidepoint(.36),sidepoint(top-.19),.015,.024)
    if y in (-25,38):
     for j in range(8):
      z=.37+.20*j
      ax,ay,az=sidepoint(z)
      box('offwhite',ax+side*.016,ay,az,.019,.16 if j%2 else .26,.037)
    break
for key,(v,f) in B.items():
 m=bpy.data.meshes.new('Freighter • '+key);m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new('Freighter • '+key,m);group.objects.link(o);m.materials.append(M[key])
 if key in ('hull','wet'):
  for q in m.polygons:
   if abs(q.normal.z)<.9:q.use_smooth=True
print('NEW FREIGHTER',len(group.objects))
