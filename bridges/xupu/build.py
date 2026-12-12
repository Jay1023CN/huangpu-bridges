"""Huangpu Bridges · Xupu | source: https://csdqyfh.ijournals.cn/csdqyfh/article/html/250527
Blender 4.3.2. Standalone 1:100 study. Schematic surroundings / fittings.
"""
# SPDX-License-Identifier: MIT
# Local X across river, Z up. Use only collection 01 for the original 100x atlas transform.
import bpy, bmesh, math, random, sys, json
from pathlib import Path
from mathutils import Vector, Quaternion
from collections import defaultdict
from math import sin, cos, pi
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=Path(args[0] if args and not args[0].startswith('--') else 'build/xupu').resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
main=col('01  主桥 · Main span'); ramp=col('02  西岸接线 · West approach'); east=col('03  东岸接线 · East approach'); base=col('04  滨江与城市 · Waterfront'); studio=col('05  日光与机位 · Daylight')
def sr(v):
 return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
def mat(n,h,rough=.45,metal=0):
 a=bpy.data.materials.new(n);a.use_nodes=True
 p=next(x for x in a.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 c=(*[sr(int(h[i:i+2],16)/255) for i in (0,2,4)],1)
 p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;a.diffuse_color=c
 return a
m={}
for n,h,r,k in [
 ('Ivory concrete','E4DBC9',.59,0),('Warm stone','B9AA94',.61,0),('Oxide red steel','963E34',.46,0),('Road asphalt','39424A',.75,0),('Off white paint','E1DECB',.55,0),('Cable zinc','D9E0DF',.29,.72),('Bronze trim','C5A16D',.33,.45),('Median','9A9B94',.64,0),('Plinth dark','23323A',.49,0),('River jade','377D80',.30,0),('River lines','75AA9F',.41,0),('Garden','5F7563',.75,0),('Garden light','7E8E70',.70,0),('Tree shadows','466557',.74,0),('Park paths','CBBFAE',.72,0),('Matte stage','D7D3C8',.76,0),('Vehicle vermilion','A94D39',.34,0),('Vehicle blue','84A2A8',.35,0),('Glass charcoal','293844',.28,0)]:
 m[n]=mat(n,h,r,k)

for name,h,r,k in [
 ('Roadside galvanized','81969C',.27,.64),('Lamp warm glass','FDD7A2',.29,0),
 ('Lamp red glass','F37753',.3,0),('Road joint','272C32',.74,0),
 ('Shrub moss','657953',.77,0),('Shade canopy','405B45',.75,0),
 ('Jade canopy','72875C',.71,0),('Ochre canopy','A88A55',.72,0),
 ('Quay coping','B9A892',.41,0),('Warm window','FFC693',.26,0),
 ('Facade grey','829298',.50,0),('Facade warm','AC9F8B',.55,0),
 ('Facade glazing','405661',.26,.16),('Wood detail','836248',.59,0),
 ('Bronze lettering','E9C689',.32,.5)]:
 m[name]=mat(name,h,r,k)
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
weather('Road asphalt','323231','686666',177,.0006)
weather('Ivory concrete','CBBDAB','E4DDCC',11,.0045)
weather('Park paths','B7AD9B','C9C0AA',23,.003)
weather('Oxide red steel','74322C','A35749',14,0)
weather('River jade','2A3531','535241',.43,0)
for ma,power in [('Lamp warm glass',.2),('Lamp red glass',3.3),('Warm window',2.4)]:
 p=next(x for x in m[ma].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 p.inputs['Emission Color'].default_value=p.inputs['Base Color'].default_value
 p.inputs['Emission Strength'].default_value=power
def point(c,n,p,e,color,radius):
 d=bpy.data.lights.new(n,'POINT');d.energy=e;d.color=color;d.shadow_soft_size=radius
 ob=bpy.data.objects.new(n,d);c.objects.link(ob);ob.location=p
 return ob
roadLights=[]
water=m['River jade']; nd=water.node_tree.nodes; nl=water.node_tree.links
tex=nd.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=13;tex.inputs['Detail'].default_value=2.3
co=nd.new('ShaderNodeTexCoord');va=nd.new('ShaderNodeVectorMath');va.operation='MULTIPLY';va.inputs[1].default_value=(1.15,3.10,1)
nl.new(co.outputs['Object'],va.inputs[0]);nl.new(va.outputs[0],tex.inputs['Vector'])
bum=nd.new('ShaderNodeBump');bum.inputs['Strength'].default_value=.12;bum.inputs['Distance'].default_value=.024
nl.new(tex.outputs['Fac'],bum.inputs['Height']);nl.new(bum.outputs[0],next(n for n in nd if n.type=='BSDF_PRINCIPLED').inputs['Normal'])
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
def piece(c,n,ma,p,s,b=.03):
 x,y,z=p;a,h,k=[q*.5 for q in s]
 v=[(x+i*a,y+j*h,z+l*k) for i,j,l in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 ob=mesh(c,n,ma,v,cube_f)
 if b:
  mod=ob.modifiers.new('Edge highlights','BEVEL');mod.width=b;mod.segments=3
  mod=ob.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return ob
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
def line_range(a,b,n):return [tuple(Vector(a).lerp(Vector(b),i/n)) for i in range(n+1)]
def distance(p):return sum((Vector(a)-Vector(b)).length for a,b in zip(p,p[1:]))

mode='xupu'
name,span,mainL,roadw,lanes,zD = ('徐浦大桥',5.90,10.74,.3595,8,.605)
spanH=span/2
L=mainL/2
sc.unit_settings.scale_length=1.0
sc['Scale note']='1:100; local X spans the river; Z is up. Reference model, not a construction drawing.'
sc['Bridge']=name
for key,h,rough,metal in [
 ('Concrete fair face','A8A6A0',.68,0),('Arch pale silver','C4CCCD',.37,.32),
 ('Arch lower shade','8D9A9E',.46,.3),('Cold steel flange','566A76',.41,.46),
 ('Cable coating','B8C5CC',.37,.38),('Atlas base','202D3A',.42,.10),
 ('Quay chalk','C7B8A1',.61,0),('Xupu pylon','DFE1DE',.56,0),
 ('Steel shadow','374550',.47,.52),('Safety amber','FF9E40',.36,.05)]:
 m[key]=mat(key,h,rough,metal)
weather('Arch pale silver','B7B8B0','E8E6DB',45,.00045)
weather('Xupu pylon','C6CAC8','ECEEE8',27,.00065)
weather('Concrete fair face','92908C','C1BDB1',36,.0011)
def pier(c,x,y,z,w=.102,d=.17):
 piece(c,'Pier socket','Warm stone',(x,y,.079),(.29,.39,.056),.018)
 piece(c,'Pier shaft','Concrete fair face',(x,y,(z+.102)/2),(w,d,z-.102),.009)
 piece(c,'Pier cap','Concrete fair face',(x,y,z-.012),(w*1.32,d*1.35,.04),.009)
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

def z_at(x):
 return zD-.018*(x/L)**2

def line(x0,x1,dy=0,off=0,n=80):
 return [(x,dy,z_at(x)+off) for i in range(n+1) for x in [x0+(x1-x0)*i/n]]

def road(c,pts,w,n):
 ribbon(c,'Road surface','Road asphalt',pts,w,0,-.003,0)
 ribbon(c,'Central barrier','Median',pts,.0068,0,-.0004,.010)
 inner=w*.405
 for side in (-1,1):
  ribbon(c,'Median white line','Off white paint',pts,.0016,side*.0063,.00008,.00026)
  ribbon(c,'Edge white line','Off white paint',pts,.0018,side*inner,.00008,.00026)
  ribbon(c,'Inspection sidewalk','Warm stone',pts,.022,side*w*.457,-.002,.002)
  ribbon(c,'Guardrail','Roadside galvanized',pts,.0026,side*(w*.5-.0015),.013,.016)
  ribbon(c,'Guardrail lower','Cold steel flange',pts,.002,side*(w*.5-.0015),.006,.008)
  for i in range(0,len(pts),2):
   p=Vector(pts[i])+vleft(pts,i)*side*(w*.5-.0015)
   bv(c,'Guardrail post','Roadside galvanized',p+Vector((0,0,.007)),(.0027,.0028,.016))
  for j in range(1,n//2):
   for i in range(0,len(pts)-1,4):
    ribbon(c,'Lane stripes','Off white paint',pts[i:i+2],.00165,side*(.0063+(inner-.0063)*2*j/n),.00008,.00026)
 for i in range(4,len(pts)-2,10):
  side=1 if (i//10)%2 else -1
  v=vleft(pts,i)*side
  q=Vector(pts[i])+v*(w*.482)
  p=q+Vector((0,0,.091));tip=p-v*.031
  beam(c,'Lighting mast','Roadside galvanized',q,p,.0013,6)
  beam(c,'Luminaire arm','Cold steel flange',p,tip,.00115,6)
  bv(c,'Luminaire shell','Steel shadow',tip,(.011,.006,.003))
  bv(c,'Warm LED diffuser','Lamp warm glass',tip-Vector((0,0,.0018)),(.009,.005,.0012))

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
  for a,b in [(a,back),(-.002,-.002),(.014,.005)]:
   between_box(main,'Pillars',body,p(a,t*.0086,.009),p(b,t*.00745,roof),.00087,.00078)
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
   traffic(xx,s,lane,rng);xx+=rng.uniform(.36,1.37)
# Three-axle rigid box vehicles. Coordinates run nose-positive along the lane.
def lorry(x,s,lane,paint):
 y=s*(.0063+(roadw*.405-.0063)*(lane+.5)/(lanes//2))
 def p(u,v,h):
  a=x-s*u;return (a,y-s*v,z_at(a)+h)
 def van(label,ma,u,v,h,l,w,d):bv(main,label,ma,p(u,v,h),(l,w,d))
 van('Lorry chassis','Tread',0,0,.009,.093,.021,.005)
 van('Freight box','Pale steel',-.012,0,.024,.070,.024,.026)
 van('Cab',paint,.035,0,.013,.022,.023,.014)
 van('Cab glass','Windscreen',.035,0,.023,.021,.022,.011)
 van('Cab visor',paint,.035,0,.029,.022,.023,.0022)
 van('Cab ventilation','Tread',.046,0,.014,.001,.016,.007)
 van('Underride strip','Pale steel',-.047,0,.006,.002,.023,.0022)
 van('Door gap','Tread',-.047,0,.024,.0006,.00041,.025)
 for i in (-1,1):
  van('Box upright','Sill',-.047,i*.006,.024,.00075,.00055,.025)
  van('Cab marker','Pearl',.046,i*.008,.009,.001,.005,.0017)
  van('Rear lamp','Brake',-.047,i*.008,.009,.001,.005,.0017)
  for k in [.025,.044]:
   van('Cab posts',paint,k,.011*i,.023,.0012,.001,.012)
  for k in range(25):
   van('Ribbed siding','Silver',-.046+.0028*k,.012*i,.024,.00072,.00048,.0248)
  for k in [-.035,-.022,.034]:
   beam(main,'Commercial tyre','Tread',p(k,.007*i,.0053),p(k,.0123*i,.0053),.0053,12)
   beam(main,'Commercial hub','Sill',p(k,.0123*i,.0053),p(k,.0126*i,.0053),.0033,10)
for params in [(-3.425,-1,3,'Pearl'),(-2.56,1,2,'Vehicle vermilion'),(-1.25,-1,2,'Pearl'),(.36,1,3,'Cobalt'),(2.55,-1,2,'Pearl')]:
 lorry(*params)
# Reflector plates, kerb joints and maintenance shoulder. The stepped guard
# keeps moving traffic apart from the cable anchorage and maintenance walk.
for s in (-1,1):
 for f in [-1,1]:
  a,b=sorted([0,f*L]);ps=line(a,b,n=120)
  sections=[(line(0,f*4.97,n=162),roadw),(line(f*4.97,f*L,n=16),.3395)]
  for ps,rw in sections:
   for u,lo,hi,w,ma in [(.422,0,.0038,.0068,'Median'),(.422,.0038,.008,.0036,'Median'),(.422,.008,.010,.0027,'Pale steel'),(.49,.008,.009,.0013,'Sill')]:
    ribbon(main,'Crash barrier profile',ma,ps,w,s*rw*u,lo,hi)
 for j in range(1,int(2*L/.06)):
  x=-L+j*.06;h=z_at(x);rw=roadw if abs(x)<4.97 else .3395
  bv(main,'Sidewalk joint','Sealant',(x,s*rw*.458,h+.0021),(.00065,.018,.0003))
  if j%2==0:
   bv(main,'Reflector plate','Sill',(x,s*(rw*.422-.0019),h+.006),(.0031,.00095,.0028))
   bv(main,'Reflector lens','Curb reflector',(x,s*(rw*.422-.0025),h+.006),(.0023,.00037,.0019))
  if j%4==0:
   bv(main,'Storm inlet','Tread',(x,s*rw*.397,h+.00016),(.0064,.00345,.00037))
   for i in range(-2,3):bv(main,'Drain grate','Sill',(x+i*.0012,s*rw*.397,h+.00045),(.00045,.0035,.0003))

# 40+40+3*39+45+590+45+3*39+40+40 m. Transition slabs are 2 m narrower.
for a,b,w,n in [(-L,-4.97,.3395,14),(-4.97,4.97,roadw,332),(4.97,L,.3395,14)]:
 road(main,line(a,b,n=n),w,lanes)
 path=line(a,b,n=max(4,n//4))
 ribbon(main,'Bridge slab','Concrete fair face',path,w,0,-.009,-.003)
 for sy in (-1,1):
  ribbon(main,'Side fascia','Xupu pylon',path,.005,sy*(w*.5-.0025),-.025,-.008)
  ribbon(main,'Box web','Arch lower shade',path,.009,sy*(w*.45),-.045,-.007)
  ribbon(main,'Box lower flange','Cold steel flange',path,.024,sy*(w*.45),-.049,-.044)
  ribbon(main,'Maintenance rail','Steel shadow',path,.003,sy*(w*.45),-.053,-.048)
for sign in (-1,1):
 for j in (3.4,3.79,4.18,4.57,4.97,5.37):
  x=sign*j;h=z_at(x)
  piece(main,'Pier footing','Warm stone',(x,0,.064),(.162,.373,.100),.014)
  for sy in (-1,1):
   piece(main,'Pier twin columns','Concrete fair face',(x,.115*sy,(h-.080+.105)/2),(.055,.065,h-.080-.105),.005)
   bv(main,'Elastomeric isolator','Steel shadow',(x,.156*sy,h-.056),(.052,.035,.012))
  piece(main,'Raked pier cap','Xupu pylon',(x,0,h-.075),(.067,.357,.031),.005)
 for j in [4.97,5.34]:
  x=sign*j
  bv(main,'Deck joint','Road joint',(x,0,z_at(x)+.00026),(.004,.334,.0004))
  for idx in range(51):
   bv(main,'Finger joints','Roadside galvanized',(x+(-1)**idx*.00065,(idx-25)*.00635,z_at(x)+.00058),(.0041,.0035,.00034))
for j in range(-59,60):
 x=j*.09;h=z_at(x)
 bv(main,'Transom web','Arch lower shade',(x,0,h-.025),(.0026,.318,.033))
 bv(main,'Transom bottom flange','Cold steel flange',(x,0,h-.042),(.0065,.318,.0034))
for side in [-1,1]:
 x=spanH*side
 piece(main,'Tower platform','Warm stone',(x,0,.063),(.36,1.02,.134),.023)
 levels=[(.10,.37,.155,.145),(.54,.310,.122,.107),(1.20,.198,.103,.090),(1.83,.087,.093,.086),(2.12,.064,.075,.074),(2.18,.061,.069,.072)]
 def profile(z):
  for a,b in zip(levels,levels[1:]):
   if a[0]<=z<=b[0]:
    return tuple(u+(v-u)*(z-a[0])/(b[0]-a[0]) for u,v in zip(a[1:],b[1:]))
  raise ValueError(z)
 for sy in [-1,1]:
  # Explicit arrises; no runtime modifier required to preserve the tapered eight-sided form.
  def ring(z,sx=0,sz=0):
   y,w,d=profile(z);a=w/2+sx;b=d/2+sx;r=.005
   return [(x+u,sy*y+v,z+sz) for u,v in [(-a,-b+r),(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),(a-r,b),(-a+r,b),(-a,b-r)]]
  sec_tube(main,'A-frame taper leg','Xupu pylon',[ring(z) for z,*_ in levels])
  for j in range(1,19):
   z=.107+.11*j
   sec_tube(main,'塔柱分段线 · Form lines','Arch lower shade',[ring(z,.0004),ring(z+.00085,.0004)])
  for sign in [-1,1]:
   for j in range(30):
    off=.24+j*.09 if sign==-side else .12+j*.065  # fit stays inside the 202 m side span
    z=1.51+j*.021
    yc,w,d=profile(z)
    p=Vector((x+sign*(w/2-.002),sy*yc,z))
    u=x+sign*off; y=sy*roadw*.470;dz=z_at(u)
    q=Vector((u,y,dz-.006));axis=(p-q).normalized();rad=(.0032 if j%4 else .004)*.42
    beam(main,'Cable-stay array','Cable coating',p,q,rad,8)
    beam(main,'Deck anchor','Cold steel flange',q-Vector((0,0,.023)),q+Vector((0,0,.014)),.0049,8)
    beam(main,'Inclined anchor sleeve','Steel shadow',q+axis*.008,q+axis*.030,rad*1.85,8)
    beam(main,'Zinc flanged ring','Roadside galvanized',q+axis*.029,q+axis*.031,rad*2.02,8)
    beam(main,'Pylon cable socket','Cold steel flange',p+axis*.0005,p-axis*.008,rad*1.93,8)
  piece(main,'Pier leg collar','Concrete fair face',(x,sy*.37,.148),(.184,.173,.052),.009)
# Both pylon openings and a shallow crown, following the west-to-east
# April 2020 bridge-deck photograph. Lettering is drawn with local strokes.
 piece(main,'Upper portal tie','Xupu pylon',(x,0,2.13),(.078,.208,.071),.004)
 piece(main,'Middle portal tie','Xupu pylon',(x,0,1.277),(.103,.352,.127),.003)
 piece(main,'Crown drip edge','Concrete fair face',(x,0,2.179),(.126,.219,.011),.002)
 piece(main,'Crown lip','Pale steel',(x,0,2.185),(.129,.223,.004),.0016)
 sec_tube(main,'Shallow white crown','Tower enamel',[[(x+u*w,v*d,z) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,d in [(2.186,.065,.112),(2.21,.004,.018)]])
 beam(main,'Cap beacon','Lamp red glass',(x,0,2.21),(x,0,2.219),.0021,9)
 beam(main,'Crown finial','Sill',(x,0,2.21),(x,0,2.234),.00064,7)
 for k in [-1,1]:
  for j in range(-5,6):
   bv(main,'Drip bracket','Sill',(x+k*.059,j*.018,2.173),(.005,.0025,.0055))
 for h in [1.213,2.094]:
  beam(main,'Inspection hatch','Steel shadow',(x,0,h-.001),(x,0,h+.003),.0095,12)
 piece(main,'Pylon saddle beam','Concrete fair face',(x,0,zD-.103),(.199,.662,.081),.009)
 for sy in (-1,1):
  bv(main,'Tower support','Steel shadow',(x,sy*.162,z_at(x)-.056),(.11,.038,.015))
strokes={
 '徐':[[3,0,1.8,1.6,.4,2.6],[3,2.5,1.7,4.3,0,5.9],[1.6,4.5,1.6,10],[6.1,.1,4.7,2.3,2.8,3.8],[6.0,.4,7.65,2.3,9.9,3.6],[4.4,3.8,8.3,3.6],[3.1,6,9.5,5.8],[6.5,3.7,6.5,9.8,5.2,9.2],[4.8,7,3,9.3],[7.9,7.1,9.8,9.2]],
 '浦':[[.4,.6,2,2],[0,4,1.7,5.1],[.4,9.6,2.1,6.5],[2.5,2.2,10,1.8],[6,0,6,9.8],[8,0,9,.9],[3.3,10,3.3,4,9.3,3.8,9.3,10,8,9.5],[3.3,6,9.3,5.8],[3.3,8,9.3,7.8]],
 '大':[[.3,4.2,9.7,3.2],[5.4,0,5,3,4.4,6,3,8,.4,10],[5,3.6,6,6.5,7.8,8.6,9.6,10]],
 '桥':[[0,3,4,2.7],[2,0,2,10],[2,3,.1,7.4],[2,4.5,3.6,6],[4,1.5,9.6,.2],[4,3.4,10,3.2],[6.5,1,6.2,3.7,5.1,5.3,3.5,6.8],[7,3.4,8.2,5.2,10,6.5],[5.5,6.2,5.5,8,4.3,10],[8.1,6.2,8.1,10]]}
m['Inscription red']=mat('Inscription red','8F241C',.43,.09)
for side in [-1,1]:
 for sg in (-1,1):
  x=side*spanH+sg*.0525
  for i,ch in enumerate(name):
   for j,stroke in enumerate(strokes[ch]):
    pts=[Vector((x,sg*((i-1.5)*.052+(a-5)*.0041+(5-b)*.00048),1.277+(5-b)*.0050)) for a,b in zip(stroke[::2],stroke[1::2])]
    for k,(a,b) in enumerate(zip(pts,pts[1:])):
     axis=(b-a).normalized();u=Vector((.00132,0,0));v=axis.cross(Vector((1,0,0)))
     w=.00175 if j%3==1 else .00205
     sec_tube(main,'手绘桥名 · 徐浦大桥','Inscription red',[[tuple(p+u*i+v*r*t) for i,t in [(-1,-1),(1,-1),(1,1),(-1,1)]] for p,r in [(a-axis*.001,w),(b+axis*.001,w*(.67 if k==len(pts)-2 else 1))]])
# Fabrication and maintenance details, indicative rather than shop drawings.
for side in [-1,1]:
 for sy in [-1,1]:
  x=side*spanH
  for j in range(30):
   for sign in [-1,1]:
    off=.24+j*.09 if sign==-side else .12+j*.065
    u=x+sign*off;y=sy*roadw*.470;h=z_at(u)
    bv(main,'Socket footing','Pale steel',(u,y,h+.003),(.015,.014,.005))
    for v in [-1,1]:
     for w in [-1,1]:
      beam(main,'Anchor nut','Sill',(u+.005*v,y+.005*w,h+.0055),(u+.005*v,y+.005*w,h+.0067),.00097,6)
  for i in range(1,20):
   h=.108+i*.099;u,w,d=profile(h)
   for dx in [-1,1]:
    bv(main,'Sleeve recess','Arch lower shade',(x+dx*w*.28,sy*(u+d/2+.0001),h),(.0029,.0009,.003))
  for j in range(1,60):
   a=j*.09*side;h=z_at(a)
   bv(main,'Box stiffeners','Pale steel',(a,sy*.166,h-.031),(.0026,.0055,.023))
  ribbon(main,'Lower paint band','Oxide red steel',line(0,side*4.96),.006,sy*.1775,-.027,-.016)
  ribbon(main,'Outer rim','Tower enamel',line(0,side*4.96),.0055,sy*.1775,-.013,-.003)

# Cable transition finish and external inspection fittings.
for side in [-1,1]:
 for sy in [-1,1]:
  x=side*spanH
  for sign in [-1,1]:
   for j in range(30):
    off=.24+j*.09 if sign==-side else .12+j*.065
    z=1.51+j*.021
    yc,w,d=profile(z)
    p=Vector((x+sign*(w/2-.002),sy*yc,z))
    u=x+sign*off
    q=Vector((u,sy*roadw*.470,z_at(u)-.006))
    axis=(p-q).normalized();rad=(.0032 if j%4 else .004)*.42
    beam(main,'Anchor seal','Tread',q+axis*.031,q+axis*.034,rad*1.60,8)
    beam(main,'Anchor seal lip','Pale steel',q+axis*.0333,q+axis*.0343,rad*1.76,8)
    beam(main,'Pylon socket ferrule','Roadside galvanized',p-axis*.008,p-axis*.010,rad*2.12,8)
  for i in range(-30,31):
   xx=x+i*.039
   bv(main,'Fascia drain cap','Sill',(xx,sy*.1803,z_at(xx)-.010),(.006,.002,.004))
  for a in [-1,1]:
   for i in range(-8,9):
    y=.021*i+sy*.186
    bv(main,'Beam rail post','Sill',(x+a*.091,y,zD-.056),(.0012,.0012,.016))
   beam(main,'Bearing gallery','Pale steel',(x+a*.091,sy*.018,zD-.048),(x+a*.091,sy*.354,zD-.048),.00071,6)
# Approach geometry is deliberately schematic and separate from the measured main span.
for c,sgn in [(ramp,-1),(east,1)]:
 width=.3395
 length=.76
 pts=[(sgn*(L+length*t),sgn*(.14)*t*t,z_at(L)-.130*t*(.24+.76*t)) for i in range(33) for t in [i/32]]
 road(c,pts,width,lanes)
 ribbon(c,'Return box','Concrete fair face',pts,width,0,-.035,-.003)
 for i in [8,24,32]:
  x,y,z=pts[i]; pier(c,x,y,z-.041,.075,.165)
# The standalone scene has an illustrative waterfront.
# A long reach and a distant bend keep the horizon continuous at boat level.
for label,h,r,k in [('Riprap','6E6861',.83,0),('Wet wall','41453D',.7,0),('Jetty','685D54',.78,0),('Leaves','445333',.71,0),('Leaves sun','626D3A',.8,0),('Leaves pine','263D2E',.86,0),('Leaves gold','797336',.76,0),('Hull','2B3036',.34,.32),('Rust belt','884432',.68,.1),('Window shade','35434D',.24,.44),('Window glint','8399A4',.21,.58),('Sand','A79B8F',.79,0),('Aluminium','BDC1B9',.34,.39),('Highrise','758490',.43,.12),('Warehouse','939380',.77,0),('Sky reflection','77838A',.25,.46),('Flats','ACA296',.86,0),('Ground','596044',.94,0)]:
 m[label]=mat(label,h,r,k)
weather('Riprap','48443B','968D7D',120,.0009)
weather('Wet wall','28291F','585F4D',95,.0012)
weather('Ground','313F29','6E6B45',13,.0035)
for i,ma in enumerate(['Leaves','Leaves sun','Leaves pine','Leaves gold']):
 weather(ma,['16220D','253212','18240E','534620'][i],['587039','808647','3E5639','A49A42'][i],150,.008)
rng=random.Random(313)
# BEGIN XUPU | Riverside ecology. Instanced tree meshes, no image planes.
# Normalised branch lengths follow tree height; leaf patches get finer near
# the quay. Separate random streams keep traffic, river and towers unchanged.
eco=random.Random(1958)
for label,h in [('Plane bark','5D493C'),('Cambium','75614B'),('Shade leaf','25391E'),('Olive leaf','475628'),('Plane leaf','677841'),('Lime leaf','839350'),('Tea leaf','394C29'),('Gold leaf','9D833B'),('Ochre leaf','BA9742'),('Autumn leaf','8B5627'),('Green leaf','3A5C32'),('Sun leaf','71904C'),('Patina','515448'),('Buff stone','9F9A8D'),('Coal','303431'),('Ochre stone','8F8275'),('Worn stone','7D7465')]:
 m[label]=mat(label,h,.76)
weather('Plane bark','372D25','806B57',11,.001)
weather('Patina','313732','787C65',110,.002)
for key in ['Buff stone','Worn stone','Ochre stone']:
 weather(key,'6B665A','ABA293',160,.0008)
nursery={}
def specimen(kind,style,close):
 key=(kind,style,close)
 if key in nursery:return nursery[key]
 r=random.Random(901+173*style+345*kind+int(close)*64)
 v=[];f=[];mi=[]
 shades=[('Shade leaf','Tea leaf','Olive leaf','Plane leaf','Lime leaf'),
         ('Shade leaf','Olive leaf','Plane leaf','Lime leaf','Gold leaf'),
         ('Tea leaf','Autumn leaf','Olive leaf','Gold leaf','Ochre leaf'),
         ('Shade leaf','Tea leaf','Green leaf','Plane leaf','Sun leaf')][kind]
 slots=['Plane bark','Cambium',*shades]
 def face(ix,t):
  f.append(ix);mi.append(t)
 def branch(a,b,ra,rb,k):
  u=(b-a).normalized();ax=u.cross(Vector((1,0,0))).normalized();ay=u.cross(ax)
  start=len(v)
  for center,rad in [(a,ra),(b,rb)]:
   for i in range(k):
    t=i*2*pi/k;v.append(tuple(center+rad*(cos(t)*ax+sin(t)*ay)))
  for j in range(k):
   q=start+j;p=start+(j+1)%k;face((q,p,p+k,q+k),1 if j%4==1 else 0)
  face(tuple(range(start+k-1,start-1,-1)),0)
  face(tuple(range(start+k,start+2*k)),0)
 def scatter(q,rad,density,vertical,colour):
  # Ragged, tilted leaf sprays distributed over a tuft, not a closed blob.
  for _ in range(density):
   theta=r.random()*2*pi;t=r.uniform(-1,1);u=math.sqrt(1-t*t);rho=r.random()**.4*rad
   x=q.x+u*rho*cos(theta);y=q.y+u*rho*sin(theta);z=q.z+rho*t*vertical
   size=rad*r.uniform(.14,.3) if close else rad*r.uniform(.29,.50)
   a=r.random()*pi*2;h=r.uniform(-.61,.6)*size;dx=size*cos(a);dy=size*sin(a)
   i=len(v);b=r.uniform(.3,.88)
   v.extend([(x-dx,y-dy,z-h),(x+dy*b,y-dx*b,z+size*.23),(x+dx,y+dy,z+h),(x-dy*b,y+dx*b,z-size*.23)])
   tone=round(colour+t*.74+r.uniform(-1.15,1.15));face((i,i+1,i+2,i+3),min(6,max(2,tone)))
 bark=[Vector((0,0,0)),Vector((r.uniform(-.018,.018),r.uniform(-.018,.018),.25)),Vector((r.uniform(-.03,.03),r.uniform(-.03,.03),.48)),Vector((r.uniform(-.075,.075),r.uniform(-.075,.075),.86))]
 branch(bark[0],bark[1],.023,.014,7);branch(bark[1],bark[2],.014,.012,7);branch(bark[2],bark[3],.012,.0047,5)
 width=r.uniform(.77,1.17) if kind!=3 else .65
 count=12 if close else 9
 for j in range(count):
  frac=j/(count-1);ang=j*2.40+r.uniform(-.32,.32)
  radius=width*r.uniform(.15,.34)*(1-frac**2)
  root=bark[1].lerp(bark[2],frac*1.5) if frac<.666 else bark[2].lerp(bark[3],(frac-.666)*1.8)
  end=Vector((radius*cos(ang),radius*sin(ang),.49+frac*.42+r.uniform(-.079,.062)))
  knuckle=root.lerp(end,.58)+Vector((r.uniform(-.04,.04),r.uniform(-.04,.04),-.047))
  branch(root,knuckle,.011-frac*.005,.006,5);branch(knuckle,end,.006,.0029,4)
  sprigs=8 if close else 5
  for n in range(sprigs):
   a=n*2.4+ang;rr=r.uniform(.035,.143)*width
   leaf=end+Vector((cos(a)*rr,sin(a)*rr,r.uniform(-.095,.117)))
   if close:branch(knuckle.lerp(end,.67),leaf,.00296,.00092,3)
   scatter(leaf,r.uniform(.065,.107)*(1 if close else 1.28),78 if close else 20,1.25 if kind==3 else .86,3.75+frac*.9)
 me=bpy.data.meshes.new('Crown %s.%s%s'%(kind,style,' near' if close else ' distant'));me.from_pydata(v,[],f)
 for name in slots:me.materials.append(m[name])
 me.polygons.foreach_set('material_index',mi);me.update();nursery[key]=me
 return me
def plant(x,y,h,shrub=False):
 near=abs(x)<4.20 and -6.25<y<.87
 kind=eco.choices([0,1,2,3],[42,26,8,24])[0]
 me=specimen(kind,eco.randrange(2),near and not shrub)
 ob=bpy.data.objects.new('Riverfront understorey' if shrub else 'Plane, tallow and camphor',me)
 base.objects.link(ob);ob.location=(x,y,.053 if not shrub else .049)
 ob.rotation_euler=(eco.uniform(-.08,.08),eco.uniform(-.08,.08),eco.random()*2*pi)
 a=eco.uniform(.86,1.17)*(2.6 if shrub else 1)
 ob.scale=(h*a,h*a*eco.uniform(.78,1.14),h)
# Original, illustrative context. All dimensions use the model's 1:100 convention.
# Use a per-building RNG so edits here do not move any bridge or tree placements.
for label,h,r,k in [
 ('Tower plaster','99938B',.81,0),('Warm balcony concrete','BDB2A3',.83,0),
 ('Shadow reveal','30424C',.52,.03),('Cloud in glazing','697982',.32,.16),
 ('Darker glazing','475761',.31,.13),('Roof gravel','777266',.92,0),
 ('Roof cap zinc','999D93',.64,.2),('Facade trim','C9BFB0',.69,0),
]:
 m[label]=mat(label,h,r,k)

def skyline(x,y,w,d,h,full):
 road_z=.053
 detail=full and abs(x)<4.8 and -4.3<y<9.2
 def front(name,mat,cx,yy,cz,ww,hh):
  geom(base,name,mat,[(cx-ww/2,yy,cz-hh/2),(cx+ww/2,yy,cz-hh/2),(cx+ww/2,yy,cz+hh/2),(cx-ww/2,yy,cz+hh/2)],[(0,1,2,3)])
 def sideface(name,mat,xx,cy,cz,ww,hh,side):
  v=[(xx,cy-ww/2,cz-hh/2),(xx,cy+ww/2,cz-hh/2),(xx,cy+ww/2,cz+hh/2),(xx,cy-ww/2,cz+hh/2)]
  geom(base,name,mat,v,[(0,1,2,3) if side>0 else (3,2,1,0)])
 rr=random.Random(round(x*23657)+round(y*123807))
 is_glass=rr.random()<(.34 if h>.62 else .11)
 is_plate=rr.random()<.22 and h>.27
 main_mat=rr.choice(['Facade grey','Warm balcony concrete','Warehouse','Tower plaster'])
 trim='Roof cap zinc' if is_glass else rr.choice(['Tower plaster','Facade trim','Warm balcony concrete'])
 if is_plate:
  w*=1.10;d*=.75
 elif is_glass:
  w*=.88;d*=1.1
 podium=min(.18,max(.053,h*rr.uniform(.13,.28))) if h>.36 else h*.14
 crown=rr.uniform(.019,.044) if h>.27 else .012
 body_h=h-podium-crown
 roof=road_z+h
 bay=rr.choice([.029,.033,.037,.042])
 n=max(3,int(w/bay)); np=max(2,int(d/(bay*rr.uniform(1,1.25))))
 z=road_z+podium+body_h*.5
 # Real setbacks: a lower street volume, a different tower footprint,
 # and modest rooftop equipment rather than one identical rod on each top.
 bv(base,'Street podium',main_mat,(x,y,road_z+podium/2),(w*1.10,d*1.10,podium))
 bv(base,'Tower volume',main_mat,(x,y,z),(w,d,body_h))
 bv(base,'Roof slab',trim,(x,y,roof-crown*.58),(w*1.006,d*1.006,crown*.87))
 if rr.random()<.46:
  core_h=rr.uniform(.024,.071)
  bv(base,'Stair core at roof',main_mat,(x+w*.16,y+d*.11,roof+core_h/2),(w*rr.uniform(.34,.53),d*.37,core_h))
  bv(base,'Roof equipment',trim,(x-w*.21,y-d*.15,roof+.013),(w*.16,d*.14,.021))
 if rr.random()<.44 and h>.36:
  bv(base,'Service bulkhead',main_mat,(x+w*.37,y+d*.08,z),(w*.17,d*.45,body_h))
 nlevels=max(1,int(body_h/rr.choice([.027,.03,.032,.036])))
 step=body_h/nlevels
 for j in range(0,nlevels,1 if detail else 2):
  zfloor=road_z+podium+step*(j+.51)
  for i in range(n):
   xw=x-w*.5+w*(i+.5)/n
   color=rr.choices(['Shadow reveal','Cloud in glazing','Darker glazing'],[.34,.35,.31])[0]
   if is_glass and (j%4 != 0 or i%3):
    ww=w/n*.91; hh=step*.75
   else:
    ww=w/n*rr.uniform(.58,.77);hh=step*.61
   front('Front window bays',color,xw,y-d*.5-.00055,zfloor,ww,hh)
   if not is_glass and detail and 0<i<n-1 and (i+int(rr.random()<.4))%3:
    bv(base,'Balcony floor slabs',trim,(xw,y-d*.5-.006,zfloor-step*.36),(ww*1.17,.013,.0035))
  if detail or j%4==0:
   side=-1 if x>0 else 1
   for i in range(np):
    yw=y-d*.5+d*(i+.5)/np
    color=rr.choice(['Shadow reveal','Cloud in glazing','Darker glazing'])
    sideface('Side window bays',color,x+side*(w*.5+.00055),yw,zfloor,d/np*.70,step*.62,side)
 for side in [-1,1]:
  bv(base,'Roof edging',trim,(x+side*w*.48,y,roof+.003),(.006,d,.010))
 if detail and rr.random()<.64:
  zbase=road_z+podium*.41
  for i in range(max(2,n-1)):
   xx=x-w*.41+.82*w*i/max(1,n-2)
   bv(base,'Ground floor opening','Shadow reveal',(xx,y-d*.55-.0004,zbase),(w/n*.68,.0015,podium*.55))
# Sanlin and Huajing. Sculpted approximation of the upstream sweep and
# downstream turn. These profiles are scenic, not a survey or chart.
bv(base,'Huangpu','River jade',(0,0,-.06),(64,60,.12))
def shore(s,y):
 # Smooth broad bends. Local floodwall is inset on the west side.
 if s>0:
  return 2.825+.225*math.tanh(.92*y)-.030*y*y/(1+.024*y*y)-.77*math.log1p(math.exp(-1.06*(y+5.43)))-.30*max(0,y-3.1)
 return -2.35-.27*y-.036*y*y/(1+.065*y*y)-1.25*math.log1p(math.exp(-.93*(y+3.03)))+.38*math.exp(-1.22*(y+1.30)**2)+.28*max(0,y-10)
# Optionally stage a private map-derived render. The default publication
# geometry is standalone, without any supplied map reference.
if '--river-profile' in args:
 import bisect
 shorelines=json.loads(Path(args[args.index('--river-profile')+1]).read_text())['banks']
 scenic=shore
 def cross_section(y):
  crossings=sorted([a+(b-a)*(y-i)/(j-i) for ring in shorelines for (a,i),(b,j) in zip(ring,ring[1:]+ring[:1]) if min(i,j)<=y<max(i,j) and abs(a)<16])
  if len(crossings)<2:return [scenic(-1,y),scenic(1,y)]
  return max(zip(crossings[::2],crossings[1::2]),key=lambda pair:pair[1]-pair[0])
 slices=[-8.5+i*.05 for i in range(465)]
 banks=[cross_section(y) for y in slices]
 def shore(s,y):
  idx=int(s>0);i=bisect.bisect_right(slices,y)
  if i in (0,len(slices)):
   j=0 if not i else -1
   return scenic(s,y)+banks[j][idx]-scenic(s,slices[j])
  return banks[i-1][idx]+(banks[i][idx]-banks[i-1][idx])*(y-slices[i-1])/.05
 sc['River reference']='© OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright'
for s in (-1,1):
 ys=[-15+.125*j for j in range(300)]
 edge=[(shore(s,y),y,0) for y in ys]
 for a,b in zip(ys,ys[1:]):
  v=[(x,y,z) for z in (-.04,.047) for x,y in [(shore(s,a),a),(s*28,a),(s*28,b),(shore(s,b),b)]]
  geom(base,'Bank plateau','Ground',v,cube_f)
 for label,material,width,offset,low,high in [
  ('Floodwall','Riprap',.035,0,-.02,.053),
  ('Floodwall waterline','Patina',.006,.016,-.013,.017),
  ('Floodwall cap','Worn stone',.043,0,.052,.057),
  ('Riverside path','Buff stone',.088,-.065,.047,.051),
  ('Drainage strip','Wet wall',.008,-.113,.047,.052),
  ('Steel handrail','Sill',.0013,.007,.068,.069),
  ('Steel stringer','Sill',.00085,.007,.060,.061)]:
  ribbon(base,label,material,edge,width,s*offset,low,high)
 for j in range(-223,466):
  y=j*.025
  def q(u,h):return (shore(s,y)+s*u,y,h)
  bv(base,'Fencing post','Aluminium',q(-.007,.0625),(.001,.001,.013))
  bv(base,'Masonry joint','Wet wall',q(-.0175,.033),(.0017,.00096,.040))
  if j%9==0:
   bv(base,'Fender rubber','Tread',q(-.021,.014),(.012,.013,.066))
   bv(base,'Fender paint','Off white paint',q(-.021,.040),(.0127,.0135,.005))
   beam(base,'Lamp standard','Sill',q(.09,.051),q(.09,.112),.00125,7)
   bv(base,'Walk lamp','Pale steel',q(.09,.112),(.008,.005,.003))
  if abs(y)>.61:
   plant(shore(s,y)+s*eco.uniform(.135,.18),y,eco.uniform(.014,.033),True)
 # Expansion seams, worn cap blocks, tide marks and regular rescue ladders.
 for i in range(-240,61):
  y=i*.025
  da=(shore(s,y+.004)-shore(s,y-.004))/.008
  a=-math.atan(da);k=math.sqrt(1+da*da)
  def q(u,h):
   return (shore(s,y)+s*u/k,y-da*s*u/k,h)
  bv(base,'Paving joint','Coal',q(.065,.05105),(.086,.0004,.00021),a)
  bv(base,'Worn coping','Ochre stone' if i%3 else 'Worn stone',q(0,.05735),(.043,.0247*k,.001),a)
  h=.019+.0026*sin(y*5.32)+.0013*sin(y*16.1)
  bv(base,'Tide mark','Patina',q(-.0186,h),(.0024,.0251*k,.0047),a)
  for z in (.022,.031,.040,.049):
   bv(base,'Stone course','Wet wall',q(-.0177,z),(.00098,.0251*k,.00053),a)
  if i%34==4:
   for t in [-1,1]:
    y=i*.025+.0031*t
    beam(base,'Access ladder','Sill',q(-.021,.005),q(-.021,.065),.00044,6)
   for t in range(15):
    z=.006+t*.0036
    y=i*.025-.0031;l=q(-.021,z)
    y=i*.025+.0031
    beam(base,'Rungs','Sill',l,q(-.021,z),.00031,6)
 for j in range(280):
  y=eco.uniform(-5.27,-.56)
  x=shore(s,y)+s*eco.uniform(.185,.77)
  plant(x,y,eco.uniform(.046,.145))
 for j in range(735):
  y=rng.uniform(-6,14)
  if abs(y)<.44:continue
  x=shore(s,y)+s*rng.uniform(.16,1.18)
  if s<0 and 1.35<y<3.6:continue
  plant(x,y,rng.uniform(.043,.156 if s>0 else .117))
 for row in range(4):
  for i in range(25):
   y=-4+i*.81+rng.uniform(-.12,.12)
   x=shore(s,y)+s*(1.62+row*1.22+rng.uniform(-.25,.21))
   if abs(y)<.69 or abs(y-s*(.12+.23*(abs(x)-L-.82)))<.66:continue
   h=rng.uniform(.10,.30)+row*rng.uniform(.03,.28)
   if s>0 and row==0 and y<4:continue
   if s<0 and row==0 and 1<y<6:h*=.5
   skyline(x,y,rng.uniform(.30,.63),rng.uniform(.26,.56),h,True)
 # Distant viaduct as a continuous extension of the approach, not a
 # cascade of horizontal blocks. Remains outside the portable GLB.
 length=.76
 width=.3395
 shift=.14
 def tangent(t):
  return (s*(L+length+t),s*(shift+.23*t+ .12*.47*(1-math.exp(-t/.47))),z_at(L)-.13-.044*t-.047*(1-math.exp(-t/.35)))
 pts=[tangent(i*.05) for i in range(101)]
 ribbon(base,'Distant viaduct','Concrete fair face',pts,width,0,-.035,-.003)
 road(base,pts,width,lanes)
 for j in range(1,11):
  x,y,z=tangent(j*.5)
  bv(base,'Viaduct bearing','Concrete fair face',(x,y,z-.049),(.064,.294,.03),.22)
  for off in [-.092,.092]:
   bv(base,'Approach piers','Concrete fair face',(x,y+off,.5*(z-.01)),(.037,.048,z-.114))
bv(base,'River bend','Ground',(0,19,.016),(28,4,.078))
# Distant blocks have irregular widths, several scales and overlapping
# silhouettes behind lower industrial riverfront sheds.
for row in range(3):
 xpos=-12.
 while xpos<12:
  w=rng.uniform(.25,.56)
  h=rng.uniform(.105,.345)+row*rng.uniform(.01,.32)
  if abs(xpos+2)<2.46 and row==2:h*=1.35
  skyline(xpos,17.55+1.65*row+rng.uniform(-.41,.48),w,rng.uniform(.20,.51),h,False)
  xpos+=w+rng.uniform(.09,.51)
for j in range(139):
 plant(rng.uniform(-8,6),rng.uniform(17.1,17.3),rng.uniform(.054,.21))
# Illustrative river infrastructure: several lattice jibs, pivot house
# and gantry legs on a common loading quay, across from Sanlin.
for i,y in enumerate([1.78,2.50,3.32]):
 x=shore(-1,y)-.22
 a=-.63+.47*i
 def port(u,v,h):return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),h)
 def rod(ax,bx,r,ma='Oxide red steel'):beam(base,'Harbour crane',ma,port(*ax),port(*bx),r,6)
 for s in [-1,1]:
  for d in [-1,1]:
   rod((.068*s,.062*d,.047),(.031*s,.028*d,.201),.012)
   rod((.036*s,.013*d,.205),(-.063,.012*d,.391),.006)
  rod((-.063,.012*s,.391),(.280,.009*s,.491+i*.035),.0011,'Steel shadow')
  rod((-.063,.012*s,.391),(-.098,.025*s,.229),.0027,'Steel shadow')
  rod((.247,.01*s,.464+i*.035),(.247,.01*s,.238),.0018,'Steel shadow')
 bv(base,'Gantry turntable','Oxide red steel',port(0,0,.205),(.15,.114,.021),a)
 bv(base,'Pivot motor','Warm stone',port(-.069,0,.239),(.077,.09,.049),a)
 bv(base,'Crane cab','Pearl',port(.034,0,.249),(.056,.065,.048),a)
 bv(base,'Control glass','Window shade',port(.037,0,.256),(.056,.066,.020),a)
 bv(base,'Grab hopper','Steel shadow',port(.247,0,.228),(.046,.035,.023),a)
 for j in range(13):
  def jib(t,s):return (.031+.249*t,.014*s,.246+t*(.245+i*.035))
  for s in (-1,1):
   rod(jib(j/13,s),jib((j+1)/13,s),.0038)
   rod(jib(j/13,s),jib((j+1)/13,-s),.00183)
# A low river lighter with coaming, gangways, wheelhouse, aerial and tires.
def lighter(x,y,t):
 def box(n,ma,a,b,c,w,d,h):bv(base,n,ma,(x+a*t,y+b*t,c*t),(w*t,d*t,h*t))
 sec_tube(base,'Light displacement hull','Hull',[[(x+a*t,y+b*t,c*t) for a,c in [(-w*.72,-.012),(w*.72,-.012),(w,h),(-w,h)]] for b,w,h in [(-.38,.035,.038),(-.333,.054,.042),(-.28,.063,.035),(.245,.063,.035),(.337,.053,.042),(.362,.025,.046)]])
 box('Freeboard','Rust belt',0,0,.012,.111,.581,.007)
 box('Hatch','Riprap',0,.04,.035,.113,.45,.013)
 for i in range(18):
  box('Hatch rib','Sill',0,.025*i-.18,.043,.109,.002,.003)
 for s in [-1,1]:
  box('Bulwark','Hull',s*.057,.026,.041,.005,.57,.008)
  for i in range(-9,10):
   box('Coaming','Hull',s*.057,.03*i,.046,.003,.003,.015)
  box('Pipe rail','Sill',s*.057,0,.053,.002,.54,.001)
  for j in range(7):
   a=x+s*.060*t;b=y+(.078*j-.23)*t
   beam(base,'Mooring tyre','Tread',(a,b,.028*t),(a+.005*s*t,b,.028*t),.007*t,9)
 for h in [0,.023]:
  box('Wheelhouse','Pearl',0,-.25,h+.048,.084,.070,.023)
  box('Wheelhouse glazing','Window shade',0,-.25,h+.051,.0845,.0705,.010)
  box('Sun canopy','Pearl',0,-.25,h+.061,.093,.078,.003)
  for i in range(-3,4):box('Window frames','Aluminium',i*.011,-.25,h+.05,.0018,.071,.013)
 box('Radio mast','Pale steel',0,-.252,.103,.002,.002,.042)
 box('Radar','Pearl',0,-.252,.119,.021,.005,.004)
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
 def P(x,y,z):return (-.47+.0121*x,-3.18+.0121*y,.0121*z)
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
lighter(1.06,2.17,.88)
lighter(-1.25,5.2,.77)

for (coll,n,ma),(vv,ff) in batch.items():
 mesh(coll,n,ma,vv,ff)
# The two display cameras are perspectives. Only plan view is orthographic.
def camera(n,loc,aim,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.002;d.clip_end=140
 ob=bpy.data.objects.new(n,d);studio.objects.link(ob);ob.location=loc
 ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
 return ob
hero=camera('01 | Huajing to Sanlin',(-2.22,-5.68,.36),(-.51,0,.855),27)
detail=camera('02 | S20 portal',(-3.91,-.018,.669),(-2.03,.013,.779),37)
portrait=camera('04 | West tower inscription',(-4.53,-.013,1.122),(-2.95,0,1.277),99)
plan=camera('03 | Deck plan',(0,0,16),(0,0,0),36);plan.data.type='ORTHO';plan.data.ortho_scale=2*L+2.2
sc.world=bpy.data.worlds.new('Huangpu • maritime haze');sc.world.use_nodes=True
wt=sc.world.node_tree;N=wt.nodes.new;link=wt.links.new
direction=N('ShaderNodeTexCoord');sep=N('ShaderNodeSeparateXYZ');link(direction.outputs['Normal'],sep.inputs[0])
height=N('ShaderNodeMath');height.operation='MULTIPLY';height.inputs[1].default_value=-1;link(sep.outputs[2],height.inputs[0])
gr=N('ShaderNodeValToRGB');r=gr.color_ramp
r.elements[0].color=(.98,.98,.93,1);r.elements[1].color=(.082,.21,.41,1)
r.elements.new(.13).color=(.425,.647,.85,1);r.elements.new(.45).color=(.095,.28,.54,1)
link(height.outputs[0],gr.inputs[0])
v=N('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1.7,1,7)
link(direction.outputs['Normal'],v.inputs[0])
noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=2.35;noise.inputs['Detail'].default_value=7;noise.inputs['Roughness'].default_value=.67
link(v.outputs[0],noise.inputs[0]);c=N('ShaderNodeValToRGB');c.color_ramp.elements[0].position=.47;c.color_ramp.elements[1].position=.67
link(noise.outputs[0],c.inputs[0])
blend=N('ShaderNodeMixRGB');link(gr.outputs[0],blend.inputs[1]);link(c.outputs[0],blend.inputs[0]);blend.inputs[2].default_value=(1.08,1.03,.95,1)
bg=wt.nodes['Background'];bg.inputs[1].default_value=.90;link(blend.outputs[0],bg.inputs[0])
sun=bpy.data.lights.new('Afternoon','SUN');sun.energy=4.1;sun.angle=.036;sun.color=(1,.843,.647)
ob=bpy.data.objects.new('Sun',sun);studio.objects.link(ob)
ob.rotation_euler=Vector((-.69,.73,-.58)).to_track_quat('-Z','Y').to_euler()
# Wind ripple laid over the longer current. Distances account for scale.
nodes=water.node_tree.nodes;wlink=water.node_tree.links.new
pb=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
pb.inputs['Roughness'].default_value=.135;pb.inputs['IOR'].default_value=1.335
t=nodes.new('ShaderNodeTexCoord')
last=None
for f,u,strength,dist in [(21,(1,1.9,1),.32,.006),(128,(1,2.5,1),.23,.0012),(450,(.8,1.5,1),.11,.00045)]:
 vec=nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=u;wlink(t.outputs['Object'],vec.inputs[0])
 n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=2.8;wlink(vec.outputs[0],n.inputs[0])
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=dist
 wlink(n.outputs[0],bump.inputs['Height'])
 if last:wlink(last,bump.inputs['Normal'])
 last=bump.outputs[0]
wlink(last,pb.inputs['Normal'])
# Restrained depth-dependent extinction; no external compositing plates.
sc.view_layers[0].use_pass_mist=True;mist=sc.world.mist_settings
mist.start=0;mist.depth=36;mist.falloff='LINEAR'
sc.use_nodes=True;nt=sc.node_tree;nt.nodes.clear()
rl=nt.nodes.new('CompositorNodeRLayers');mix=nt.nodes.new('CompositorNodeMixRGB');comp=nt.nodes.new('CompositorNodeComposite')
mix.inputs[2].default_value=(.83,.886,.95,1)
ext=nt.nodes.new('CompositorNodeValToRGB');hazeramp=ext.color_ramp
hazeramp.elements[1].color=(0,0,0,1)
for dist,val in [(.13,.026),(.27,.135),(.48,.46),(.69,.76),(.99,.91)]:
 hazeramp.elements.new(dist).color=(val,val,val,1)
nt.links.new(rl.outputs['Mist'],ext.inputs[0]);nt.links.new(ext.outputs[0],mix.inputs[0]);nt.links.new(rl.outputs['Image'],mix.inputs[1])
soft=nt.nodes.new('CompositorNodeBlur');soft.filter_type='GAUSS';soft.size_x=1;soft.size_y=1
nt.links.new(mix.outputs[0],soft.inputs[0]);nt.links.new(soft.outputs[0],comp.inputs[0])
# Keep the analytic sky and scene geometry; add actual scattering in the same
# space as reflection rays, then a restrained far-only exposure veil.
weather_collection=studio
mist_curve=ext.color_ramp
for point in mist_curve.elements:
    value=point.color[0]*.52
    point.color=(value,value,value,1)
bpy.ops.mesh.primitive_cube_add(size=2,location=(0,5,1.56))
air=bpy.context.object;air.name='Humidity over the river'
for old in list(air.users_collection):old.objects.unlink(air)
weather_collection.objects.link(air)
air.scale=(19,27,1.62)
air.display_type='WIRE'
mist_air=bpy.data.materials.new('River daylight scattering')
mist_air.use_nodes=True
mtn=mist_air.node_tree.nodes;mtn.clear()
ve=mtn.new('ShaderNodeVolumeScatter')
ve.inputs['Color'].default_value=(.80,.85,.92,1)
ve.inputs['Density'].default_value=.014
ve.inputs['Anisotropy'].default_value=.24
mo=mtn.new('ShaderNodeOutputMaterial')
mist_air.node_tree.links.new(ve.outputs[0],mo.inputs['Volume'])
air.data.materials.append(mist_air)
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
 along=sub(-2.74,wet.outputs['Y']);away=sub(along,.885);x=abs1(sub(wet.outputs['X'],-.47))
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
pb.inputs['Roughness'].default_value=.138
sc.cycles.volume_bounces=1
sc.cycles.volume_step_rate=2.5

sc.camera=hero;sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=False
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
geometry=[o for c in (main,ramp,east) for o in c.objects if o.type=='MESH']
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

qa.update({'scale':'1:100','span_m':round(span*100),'main_length_m':round(mainL*100),'lanes':lanes})
def count(label,n):
 ob=next(o for o in geometry if o.name.startswith(label));assert len(ob.data.vertices)%n==0;return len(ob.data.vertices)//n
qa['stays']=count('Cable-stay array',16)
qa['sleeves']=count('Inclined anchor sleeve',16)
assert qa['stays']==qa['sleeves']==240
print('AUDIT',qa,flush=True)
(out/'geometry-audit.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
assert not any(qa[k] for k in ('nonmanifold_edges','degenerate_faces','unassigned','inverted_components')),qa
if '--export-only' not in args:
 for shot,label in [(hero,'preview'),(detail,'detail')]:
  sc.camera=shot
  sc.cycles.samples=4 if '--preview' in args else (14 if label=='preview' else 12)
  sc.render.resolution_percentage=48 if '--preview' in args else 100
  sc.render.filepath=str(out/(label+'.jpg'))
  bpy.ops.render.render(write_still=True)
