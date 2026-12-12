"""Huangpu Bridges · Lupu | source: https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200706003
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
out=Path(args[0] if args and not args[0].startswith('--') else 'build/lupu').resolve()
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

mode='lupu'
is_lupu = mode == 'lupu'
name,span,mainL,roadw,lanes,zD = ('卢浦大桥',5.50,7.50,.298,6,.56) if is_lupu else ('徐浦大桥',5.90,10.74,.3595,8,.605)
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
 return zD-(90-math.sqrt(90**2-x*x)) if is_lupu else zD-.018*(x/L)**2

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
# Reflector plates, kerb joints and maintenance shoulder. The stepped guard
# keeps moving traffic apart from the cable anchorage and maintenance walk.
for s in (-1,1):
 for f in [-1,1]:
  a,b=sorted([0,f*L]);ps=line(a,b,n=120)
  sections=[(ps,roadw)] if is_lupu else [(line(0,f*4.97,n=162),roadw),(line(f*4.97,f*L,n=16),.3395)]
  for ps,rw in sections:
   for u,lo,hi,w,ma in [(.422,0,.0038,.0068,'Median'),(.422,.0038,.008,.0036,'Median'),(.422,.008,.010,.0027,'Pale steel'),(.49,.008,.009,.0013,'Sill')]:
    ribbon(main,'Crash barrier profile',ma,ps,w,s*rw*u,lo,hi)
 for j in range(1,int(2*L/.06)):
  x=-L+j*.06;h=z_at(x);rw=roadw if is_lupu or abs(x)<4.97 else .3395
  bv(main,'Sidewalk joint','Sealant',(x,s*rw*.458,h+.0021),(.00065,.018,.0003))
  if j%2==0:
   bv(main,'Reflector plate','Sill',(x,s*(rw*.422-.0019),h+.006),(.0031,.00095,.0028))
   bv(main,'Reflector lens','Curb reflector',(x,s*(rw*.422-.0025),h+.006),(.0023,.00037,.0019))
  if j%4==0:
   bv(main,'Storm inlet','Tread',(x,s*rw*.397,h+.00016),(.0064,.00345,.00037))
   for i in range(-2,3):bv(main,'Drain grate','Sill',(x+i*.0012,s*rw*.397,h+.00045),(.00045,.0035,.0003))

road(main,line(-L,L,n=250),roadw,lanes)
# Published rise, rib inward lean, tapered tops and trapezoid lower box profile.
mcat=1.6; k=math.acosh(mcat)
zfoot=.10
def rise(x):return (mcat-math.cosh(k*x/spanH))/(mcat-1)
def arch(x,s):
 z=rise(x);return (x,s*(.255-.20*z),zfoot+z)
for s in (-1,1):
 sect=[]
 for i in range(193):
  x=-spanH+span*i/192
  y,z=arch(x,s)[1:];h=.09-.03*rise(x)
  sect.append([(x,y+dy,z+dz) for dy,dz in [(-.015,-h*.5),(.015,-h*.5),(.025,-h*.5+.03),(.025,h*.5),(-.025,h*.5),(-.025,-h*.5+.03)]])
 sec_tube(main,'Central basket arch · box rib', 'Arch pale silver',sect)
 for f in [-1,1]:
  sect=[]
  for i in range(37):
   t=i/36; x=f*(spanH+(L-spanH)*t)
   yc=s*(.255-.10*t);z=zfoot+(z_at(x)-zfoot)*(.75*t+.25*t*t);h=.09-.02*t
   sect.append([(x,yc+dy,z+dz) for dy,dz in [(-.015,-h*.5),(.015,-h*.5),(.025,-h*.5+.03),(.025,h*.5),(-.025,h*.5),(-.025,-h*.5+.03)]])
  sec_tube(main,'Side-span counter arch','Arch pale silver',sect)
  for i in range(4):
   t=.11+.22*i;x=f*(spanH+(L-spanH)*t)
   z=zfoot+(z_at(x)-zfoot)*(.75*t+.25*t*t)
   y=s*(.255-.10*t)
   between_box(main,'Side-span rigid columns','Arch lower shade',(x,y,z+.026),(x,s*.145,z_at(x)-.019),.038,.034)
  for x in [spanH+.30,spanH+.54]:
   t=(x-spanH)/(L-spanH); x*=f;z=zfoot+(z_at(x)-zfoot)*(.75*t+.25*t*t)
   if s==1:
    d=.255-.10*t
    between_box(main,'Below-deck wind bracing of side arch','Arch lower shade',(x,-d,z),(x,d,z),.025,.022)
 for j in range(28):
  x=(j-13.5)*.135; _,yc,zc=arch(x,s);zb=z_at(x)
  for dx in (-.009,.009):
   xa=x+dx; ya=yc+s*.20*(zc-zb)-s*.005
   za=zc-.014
   beam(main,'Double hangers · every station','Cable coating',(xa,yc,za),(xa,ya,zb-.006),.001376,8)
   beam(main,'Hanger anchor heads','Arch lower shade',(xa,ya,zb-.022),(xa,ya,zb+.012),.003,8)
for f in [-1,1]:
 for xi in (2.34,2.56):
  x=f*xi;p=arch(x,-1);q=arch(x,1)
  between_box(main,'Central below-deck K strut','Arch pale silver',p,(x+.07*f,0,p[2]-.009),.026,.025)
  between_box(main,'Central below-deck K strut','Arch pale silver',q,(x+.07*f,0,p[2]-.009),.026,.025)
 for s in [-1,1]:
  x=f*spanH
  piece(main,'Footing at the shared spring point','Concrete fair face',(x,s*.253,-.002),(.24,.22,.107),.015)
  piece(main,'Arch shoe plate','Arch lower shade',(x,s*.253,.039),(.139,.111,.046),.008)
  between_box(main,'Main pier vertical column','Arch pale silver',(x,s*.25,.064),(x,s*.142,z_at(x)-.016),.052,.057)
 x=f*L
 pier(main,x,0,z_at(x)-.029,.112,.197)
def z(x):return .56-90+math.sqrt(90**2-x*x)
def swept(name,ma,x0,x1,prof):
 n=math.ceil((x1-x0)/.071)
 sec_tube(main,name,ma,[[(x,y,z(x)+h) for y,h in prof] for j in range(n+1) for x in [x0+(x1-x0)*j/n]])
steel='Arch lower shade'; ribs='Arch pale silver'; gal='Roadside galvanized'; dark='Cold steel flange'
# Fig. 7: deck plate runs across entire cross section, with two closed 7.5 m shoulder boxes and an open underside between.
aa=1.925; W=.1975; wi=.1225; bottom=-.029; top=-.003
swept('LUPU 07 · main steel deck plate 39.5 m',ribs,-aa,aa,[(-W,top),(W,top),(W,-.007),(-W,-.007)])
for sy in (-1,1):
 swept('LUPU 07 · closed box at shoulder',steel,-aa,aa,[(sy*wi,top),(sy*W,top),(sy*(W+.0003),-.010),(sy*.194,bottom),(sy*wi,bottom)])
# Fig. 4: 41 m sealed outer span box; double plate edges meet springing.
for a,b in [(-3.75,-aa),(aa,3.75)]:
 swept('LUPU 04 · 41 m side-span closed box',steel,a,b,[(-.205,top),(.205,top),(.205,-.010),(.201,bottom),(-.201,bottom),(-.205,-.010)])
 for sy in (-1,1):
  swept('LUPU 04 · massive parapet upstand',ribs,a,b,[(sy*.196,.001),(sy*.204,.001),(sy*.204,.013),(sy*.196,.013)])
# Figure 7 floor beams are no longer rectangular blocks: independent tapered flange/web/flange layers.
for i in range(-56,57):
 x=i*.03375; zz=z(x)
 bv(main,'LUPU 07 · 3.375 m grid I-beam top flange',ribs,(x,0,zz-.0084),(.008,.246,.0036))
 bv(main,'LUPU 07 · 3.375 m grid I-beam web',steel,(x,0,zz-.0173),(.0031,.246,.017))
 bv(main,'LUPU 07 · 3.375 m grid I-beam lower flange',ribs,(x,0,zz-.0273),(.0078,.246,.0031))
for i in range(-18,19):
 y=i*.00655
 swept('LUPU 07 · orthotropic U-rib underside',ribs,-aa,aa,[(y-.0027,-.0066),(y+.0027,-.0066),(y+.0015,-.013),(y-.0015,-.013)])
for sy in (-1,1):
 for y in (.088,.174):
  for axis in (.0,.0055):
   u=sy*y+axis
   swept('LUPU 04/07 · bridge inspection carriage rails',dark,-3.60,3.60,[(u-.0016,-.032),(u+.0016,-.032),(u+.0016,-.036),(u-.0016,-.036)])
  for j in range(-89,90,4):
   x=j*.038
   bv(main,'LUPU 04/07 · inspection rail carriers',ribs,(x,sy*y,z(x)-.032),(.005,.015,.012))
for x in (-3.70,3.70):
 for j in range(97):
  y=(j-48)*.0029
  bv(main,'LUPU · fingerplate end joints',dark,(x+(.0012 if j%2 else -.0012),y,z(x)+.00060),(.009,.00225,.0013))
 for sg in (-1,1):
  bv(main,'LUPU · shoulder water seal',dark,(x,sg*.174,z(x)+.0006),(.009,.055,.0013))
# §5.3.3 corrected first (outside) and middle sizes; center line and count unchanged.
k=math.acosh(1.6)
for j in range(-13,14):
 x=j*.135;r=(1.6-math.cosh(k*x/2.75))/.6; yc=.255-.2*r; zz=.10+r
 if abs(j)==13:width,depth=.041,.04324
 else:width,depth=.021,.02942+(.04115-.02942)*abs(j)/12
 between_box(main,'LUPU 08 · upper rectangular wind braces',ribs,(x,-yc,zz+.009),(x,yc,zz+.009),width,depth)
# Visible topside and soffit are separate close-ups with no plinth foreground.

# Visible ascent in 2026 Pudong photograph: stairs on top of both arch ribs,
# narrow railings, red nameboard and the glazed elevator mass beside the approach.
for sg in (-1,1):
 for sy in (-1,1):
  rail=[[],[]]
  for j in range(177):
   x=sg*(2.03-j*.0105);h=(1.6-math.cosh(k*x/2.75))/.6;yy=sy*(.255-.20*h);zz=.10+h+.5*(.09-.03*h)
   bv(main,'Photo · arch-top access treads',ribs,(x,yy,zz+.006),(.01049,.022,.013))
   for ix,r in enumerate((-.014,.014)):
    rail[ix].append((x,yy+r,zz+.020))
    if j%4==0:beam(main,'Photo · arch stair railing posts',gal,(x,yy+r,zz-.001),(x,yy+r,zz+.020),.0013,6)
  for r in rail:
   ribbon(main,'Photo · arch stair rails',gal,r,.0028,0,-.001,.001)
# Measured deck is not modified by the location of the schematic access building.
for sx in [1]:
 x=sx*3.84;y=-.278
 piece(main,'Photo · Pudong stair-lift building', 'Ivory concrete',(x,y,.308),(.172,.165,.565),.007)
 bv(main,'Photo · glazed stair lift strip','Facade glazing',(x+.050,y-.086,.312),(.045,.009,.524))
 for j in range(12):
  bv(main,'Photo · lift mullions','Roadside galvanized',(x+.050,y-.092,.089+j*.041),(.048,.003,.004))
 for j in range(1,7):
  bv(main,'Photo · stairwell dark windows','Facade glazing',(x-.039,y-.085,.121+j*.060),(.020,.004,.026))
 bv(main,'Photo · enclosed gallery link','Facade glazing',(x-.026,y+.065,.493),(.154,.220,.061))
 for j in range(7):
  bv(main,'Photo · enclosed gallery mullions','Roadside galvanized',(x+.053,y+.103-j*.022,.493),(.003,.002,.065))

# Schematic crown platform tying the four stair runs across both ribs.
bv(main,'拱顶平台 · Crown deck','Arch lower shade',(0,0,1.131),(.361,.156,.008))
for sg in (-1,1):
 y=sg*.077
 for j in range(13):
  x=-.178+j*.356/12
  beam(main,'拱顶平台 · Posts','Roadside galvanized',(x,y,1.134),(x,y,1.150),.001,6)
 for z in [1.142,1.150]:
  beam(main,'拱顶平台 · Rail','Roadside galvanized',(-.178,y,z),(.178,y,z),.001,6)
 x=.179*sg
 for z in [1.142,1.150]:
  beam(main,'拱顶平台 · Rail','Roadside galvanized',(x,-.041,z),(x,.041,z),.001,6)
 for y in [-.041,.041]:
  beam(main,'拱顶平台 · Posts','Roadside galvanized',(x,y,1.134),(x,y,1.150),.001,6)
# Hand-stroked red name panels in place of bundled font outlines.
strokes={
 '卢':[[5,0,5,4],[5,2,9.7,2],[2,4,9,4,9,7,2,7],[2,4,2,7,.6,10]],
 '浦':[[.4,.6,2,2],[0,4,1.7,5.1],[.4,9.6,2.1,6.5],[2.5,2,10,2],[6,0,6,9.8],[8,0,9,.9],[3.3,10,3.3,4,9.3,4,9.3,10,8,10],[3.3,6,9.3,6],[3.3,8,9.3,8]],
 '大':[[.3,3.6,9.7,3.6],[5,0,5,3,4.4,6,3,8,.4,10],[5,3.6,6,6.5,7.8,8.6,9.6,10]],
 '桥':[[0,3,4,3],[2,0,2,10],[2,3,.1,7.4],[2,4.5,3.6,6],[4,1.5,9.6,.2],[4,3.4,10,3.4],[6.5,1,6.2,3.7,5.1,5.3,3.5,6.8],[7,3.4,8.2,5.2,10,6.5],[5.5,6.2,5.5,8,4.3,10],[8.1,6.2,8.1,10]]}
for sg in (-1,1):
 x=sg*1.755;h=arch(x,sg)[2]+.009
 bv(main,'Name plaque','Ivory concrete',(x+sg*.0213,0,h),(.002,.259,.053))
 for i,ch in enumerate(name):
  for stroke in strokes[ch]:
   pts=[(x+sg*.0229,sg*((i-1.5)*.053+(a-5)*.0036),h+(5-b)*.0036) for a,b in zip(stroke[::2],stroke[1::2])]
   for a,b in zip(pts,pts[1:]):between_box(main,'手绘桥名 · 卢浦大桥','Oxide red steel',a,b,.0015,.00255)
# Closed saddle collars and beveled bearing zones; minor fittings illustrative.
for side in (-1,1):
 for j in range(28):
  x=(j-13.5)*.135; _,yc,zc=arch(x,side);zb=z_at(x)
  for dx in [-.009,.009]:
   p=Vector((x+dx,yc,zc-.014));q=Vector((x+dx,yc+side*.20*(zc-zb)-side*.005,zb-.006));u=(p-q).normalized()
   for start,direction,a,b in [(q,u,.015,.029),(p,-u,.009,.027)]:
    beam(main,'吊杆锚端 · Steel sleeves','Cold steel flange',start+direction*a,start+direction*b,.0028,8)
    beam(main,'吊杆锚端 · Sealing ring','Steel shadow',start+direction*(b-.0009),start+direction*(b+.0009),.003,8)
 for j in range(-13,14):
  x=.135*j;_,y,h=arch(x,side)
  bv(main,'风撑端板 · Box junction','Arch lower shade',(x,y-side*.025,h+.009),(.045 if abs(j)==13 else .025,.0018,.046 if abs(j)==13 else .033+.011*abs(j)/12))
 for j in range(-12,13,2):
  x=j*.135;_,y,zc=arch(x,side);hh=.09-.03*rise(x)
  for s in (-1,1):
   beam(main,'拱肋拼接 · Seam','Cold steel flange',(x,y+s*.025,zc-hh*.5+.03),(x,y+s*.025,zc+hh*.5),.00046,6)
for j in range(16):
 y=(-1 if j<8 else 1)*(.142+.0066*(j%4));dz=-.0140-.0041*((j%8)//4)
 sec_tube(main,'内置纵向系索 · 16','Cable coating',[[(x,y+.0009*cos(i*pi/3),z+.0009*sin(i*pi/3)) for i in range(6)] for x,y,z in line(-L,L,y,dz,30)])

# Fabrication and maintenance details, indicative rather than shop drawings.
for side in [-1,1]:
 for sy in [-1,1]:
  if is_lupu:
   for i in range(1,23):
    x=side*i*.12
    def collar(u):
     _,y,z1=arch(u,sy);h=.09-.03*rise(u)
     return [(u,y+a,z1+b) for a,b in [(-.0154,-h/2-.0004),(.0154,-h/2-.0004),(.0255,-h/2+.0298),(.0255,h/2+.0004),(-.0255,h/2+.0004),(-.0255,-h/2+.0298)]]
    sec_tube(main,'Arch splice band','Arch lower shade',[collar(x-.00062),collar(x+.00062)])
   for j in range(14):
    x=side*(j+.5)*.135
    _,y,z1=arch(x,sy);h=z_at(x)
    yy=y+sy*(.2*(z1-h)-.005)
    for dx in [-.009,.009]:
     q=Vector((x+dx,yy,h));u=Vector((x+dx,y,z1-.014))-q
     if u.length>.03:
      u.normalize()
      beam(main,'Hanger boot','Steel shadow',q,q+u*.023,.0025,10)
      beam(main,'Hanger collar','Pale steel',q+u*.022,q+u*.025,.0031,10)
    bv(main,'Hanger cap','Pale steel',(x,yy,h+.002),(.031,.012,.006))
   ribbon(main,'Fascia outer rim','Tower enamel',line(0,side*1.923),.0035,sy*.197,-.009,.003)
   for j in range(48):
    x=side*(j+.5)*.04
    bv(main,'Edge slats','Pale steel',(x,sy*.1967,z_at(x)+.006),(.002,.002,.012))
   ribbon(main,'Outer handrail','Pale steel',line(0,side*1.92),.0026,sy*.1967,.011,.013)
  else:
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

# Approach geometry is deliberately schematic and separate from the measured main span.
for c,sgn in [(ramp,-1),(east,1)]:
 width=roadw if is_lupu else .3395
 length=.85 if is_lupu else .76
 pts=[(sgn*(L+length*t),sgn*(.08 if is_lupu else .14)*t*t,z_at(L)-.130*t*(.24+.76*t)) for i in range(33) for t in [i/32]]
 road(c,pts,width,lanes)
 ribbon(c,'Return box','Concrete fair face',pts,width,0,-.035,-.003)
 for i in [8,24,32]:
  x,y,z=pts[i]; pier(c,x,y,z-.041,.075,.165)
# Context is a wholly synthetic river view, not a georeferenced map.
# A long reach and a distant bend keep the horizon continuous at boat level.
river=2.40 if is_lupu else spanH-.38
for label,h,r,k in [('Riprap','6E6861',.83,0),('Wet wall','41453D',.7,0),('Jetty','685D54',.78,0),('Leaves','445333',.71,0),('Leaves sun','626D3A',.8,0),('Leaves pine','263D2E',.86,0),('Leaves gold','797336',.76,0),('Hull','2B3036',.34,.32),('Rust belt','884432',.68,.1),('Window shade','35434D',.24,.44),('Window glint','8399A4',.21,.58),('Sand','A79B8F',.79,0),('Aluminium','BDC1B9',.34,.39),('Highrise','758490',.43,.12),('Warehouse','939380',.77,0),('Sky reflection','77838A',.25,.46),('Flats','ACA296',.86,0),('Ground','596044',.94,0)]:
 m[label]=mat(label,h,r,k)
weather('Riprap','48443B','968D7D',120,.0009)
weather('Wet wall','28291F','585F4D',95,.0012)
weather('Ground','313F29','6E6B45',13,.0035)
for i,ma in enumerate(['Leaves','Leaves sun','Leaves pine','Leaves gold']):
 weather(ma,['16220D','253212','18240E','534620'][i],['587039','808647','3E5639','A49A42'][i],150,.008)
rng=random.Random(313)
# BEGIN LUPU | Riverside ecology. Instanced tree meshes, no image planes.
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
 near=abs(x)<3.58 and -3.21<y<1.33
 kind=eco.choices([0,1,2,3],[42,26,8,24])[0]
 me=specimen(kind,eco.randrange(3),near and not shrub)
 ob=bpy.data.objects.new('Riverfront understorey' if shrub else 'Plane, tallow and camphor',me)
 base.objects.link(ob);ob.location=(x,y,.053 if not shrub else .049)
 ob.rotation_euler=(eco.uniform(-.08,.08),eco.uniform(-.08,.08),eco.random()*2*pi)
 a=eco.uniform(.86,1.17)*(2.6 if shrub else 1)
 ob.scale=(h*a,h*a*eco.uniform(.78,1.14),h)
def tree(x,y,height):
 # Preserve original district PRNG position so the new trees can be compared
 # from exactly the same camera against the same background.
 rng.choice(range(5))
 for i in range(227):rng.random()
 plant(x,y,height)
for s in (-1,1):
 for j in range(-54,55):
  y=.056*j
  if abs(y)<.41 or eco.random()<.16:continue
  for a in range(2):
   plant(s*(river+.132+.043*a),y+eco.uniform(-.014,.014),eco.uniform(.012,.027),True)
 for j in range(-38,36):
  y=j*.081
  bv(base,'Bullnose seam','Coal',(s*(river-.0216),y,.054),(.00067,.0011,.0059))
  for row in range(4):
   u=y+row*.02025
   bv(base,'Quay kerb','Buff stone',(s*(river-.016),u,.05725),(.012,.01995,.0013))
   for sign in [-1,1]:
    bv(base,'Granite paving',eco.choice(['Buff stone','Ochre stone','Worn stone']),(s*(river+.057+.019*sign),u,.05575),(.0379,.02002,.00056))
   # Water-level patina follows the irregular old stone blocks.
   h=eco.uniform(.004,.014)
   bv(base,'Splash course','Patina',(s*(river-.0186),u,.016+h*.5),(.0013,.02026,h))
   for level in range(3):
    bv(base,'Granite joint','Patina',(s*(river-.0182),u,.026+level*.0082),(.0008,.02034,.00051))
  if not j%2:
   for a in (-1,1):
    beam(base,'Quay tie rods','Coal',(s*(river-.0183),y+a*.015,.044),(s*(river-.0197),y+a*.015,.044),.00142,7)
# END LUPU | Riverside ecology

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
bv(base,'Huangpu','River jade',(0,0,-.06),(38,60,.12))
for s in (-1,1):
 bv(base,'River terrace','Ground',(s*(river+7.5),0,.008),(15,51,.09))
 bv(base,'Sheet pile','Riprap',(s*river,0,.021),(.036,51,.065))
 bv(base,'Storm line','Wet wall',(s*(river-.016),0,.008),(.009,51,.018))
 bv(base,'Coping','Warm stone',(s*river,0,.054),(.043,51,.006))
 bv(base,'Promenade','Park paths',(s*(river+.057),0,.054),(.081,51,.003))
 for x in [.017,.098]:
  bv(base,'Edge walk','Aluminium',(s*(river+x),0,.055),(.003,51,.003))
 for h in [.061,.068]:
  bv(base,'Pipe rail','Sill',(s*river,0,h),(.0012,27,.0014))
 for j in range(-196,388):
  y=j*.027
  bv(base,'Rail post','Sill',(s*river,y,.063),(.0016,.0015,.012))
  if j%3==0:
   bv(base,'Cap slab seam','Riprap',(s*(river+.057),y,.0555),(.08,.00089,.0002))
   bv(base,'Sheet lines','Wet wall',(s*(river-.018),y,.028),(.0018,.0022,.052))
  if j%8==0:
   bv(base,'Fender','Tread',(s*(river-.022),y,.023),(.012,.013,.061))
   bv(base,'Fender paint','Off white paint',(s*(river-.0225),y,.041),(.0124,.0135,.006))
   beam(base,'Lantern support','Sill',(s*(river+.095),y,.055),(s*(river+.095),y,.107),.0012,6)
   bv(base,'Lantern','Pale steel',(s*(river+.095),y,.106),(.008,.005,.003))
 for j in range(500):
  y=rng.uniform(-5,12)
  if abs(y)<.40:continue
  x=rng.uniform(.14,1.17)
  tree(s*(river+x),y,rng.uniform(.041,.174))
 for row in range(4):
  for i in range(23):
   x=s*(river+1.63+row*1.20+rng.uniform(-.2,.2))
   y=-4+i*.82+rng.uniform(-.10,.10)
   if abs(y)<.65:continue
   if abs(y-s*(.12+.23*(abs(x)-L-.82)))<.62:y+=s*.67
   h=rng.uniform(.12,.36)+row*rng.uniform(.02,.39 if is_lupu else .18)
   skyline(x,y,rng.uniform(.22,.60),rng.uniform(.22,.59),h,True)
 # Distant viaduct as a continuous extension of the approach, not a
 # cascade of horizontal blocks. Remains outside the portable GLB.
 length=.85 if is_lupu else .76
 width=roadw if is_lupu else .3395
 shift=.08 if is_lupu else .14
 def tangent(t):
  return (s*(L+length+t),s*(shift+.23*t+(.12 if not is_lupu else 0)*.47*(1-math.exp(-t/.47))),z_at(L)-.13-.044*t-.047*(1-math.exp(-t/.35)))
 pts=[tangent(i*.05) for i in range(101)]
 ribbon(base,'Distant viaduct','Concrete fair face',pts,width,0,-.035,-.003)
 road(base,pts,width,lanes)
 for j in range(1,11):
  x,y,z=tangent(j*.5)
  bv(base,'Viaduct bearing','Concrete fair face',(x,y,z-.049),(.064,.294,.03),.22)
  for off in [-.092,.092]:
   bv(base,'Approach piers','Concrete fair face',(x,y+off,.5*(z-.01)),(.037,.048,z-.114))
bv(base,'River bend','Ground',(0,19,.016),(28,4,.078))
for j in range(48):
 x=-13+j*.56
 skyline(x,rng.uniform(17.4,20),rng.uniform(.31,.52),rng.uniform(.26,.51),rng.uniform(.18,1.37 if is_lupu else .77),False)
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
lighter(.355 if is_lupu else -.64,-2.01 if is_lupu else -3.56,1.21)
lighter(1.34,1.81,.92)

for (coll,n,ma),(vv,ff) in batch.items():
 mesh(coll,n,ma,vv,ff)
# The two display cameras are perspectives. Only plan view is orthographic.
def camera(n,loc,aim,lens):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.002;d.clip_end=140
 ob=bpy.data.objects.new(n,d);studio.objects.link(ob);ob.location=loc
 ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()
 return ob
if is_lupu:
 hero=camera('01 | Expo waterfront',(2.13,-4.03,.093),(.44,0,.435),24)
 detail=camera('02 | Basket rib',(-3.29,-.48,.708),(-.52,0,.77),39)
else:
 hero=camera('01 | Sanlin reach',(-2.22,-5.72,.14),(-.50,0,.876),26)
 detail=camera('02 | S20 portal',(-4.04,-.067,.650),(-2.45,.094,.772),31)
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
mist.start=0;mist.depth=26 if is_lupu else 36;mist.falloff='LINEAR'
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
# The hero's closer cargo ship is shown underway. A narrow v-shaped normal
# wake sits behind the modeled stern, with no flat white geometry.
def op(name,mode,a,b=None):
    no=nodes.new('ShaderNodeMath');no.label=name;no.operation=mode
    for i,value in enumerate((a,b)):
        if value is None:continue
        if isinstance(value,(int,float)):no.inputs[i].default_value=value
        else:wlink(value,no.inputs[i])
    return no.outputs[0]
wet=nodes.new('ShaderNodeSeparateXYZ');wlink(t.outputs['Object'],wet.inputs[0])
dist=op('Distance aft','SUBTRACT',-2.47,wet.outputs['Y'])
across=op('Absolute lateral offset','ABSOLUTE',op('From ship center','SUBTRACT',wet.outputs['X'],.355))
fork=op('Wake arms','ABSOLUTE',op('At arm','SUBTRACT',across,op('Widen downstream','MULTIPLY',dist,.247)))
taper=op('Fade away from edge','MAXIMUM',0,op('Off wake','SUBTRACT',1,op('Narrow shore-scale wake','MULTIPLY',fork,32)))
pos=op('Only astern','GREATER_THAN',dist,0)
length=op('Wake dissipates','MAXIMUM',0,op('Length','SUBTRACT',1,op('Decay','MULTIPLY',dist,.44)))
env=op('Wake amplitude','MULTIPLY',op('Aft mask','MULTIPLY',taper,pos),length)
phase=op('Wake ripple spacing','ADD',op('Crests on axis','MULTIPLY',dist,77),op('Oblique crest','MULTIPLY',across,31))
ridge=op('Crossing fine wake lines','MULTIPLY',op('Ripple','COSINE',phase),env)
wp=nodes.new('ShaderNodeBump');wp.label='Shallow wake normals';wp.inputs['Strength'].default_value=.23
wp.inputs['Distance'].default_value=.00058
wlink(ridge,wp.inputs['Height']);wlink(last,wp.inputs['Normal']);wlink(wp.outputs[0],pb.inputs['Normal'])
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
if is_lupu:
 qa['double_hanger_members']=count('Double hangers',16)
 qa['wind_braces']=count('LUPU 08',8)
 assert qa['double_hanger_members']==112 and qa['wind_braces']==27
else:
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
