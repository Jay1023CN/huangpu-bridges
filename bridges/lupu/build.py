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
main=col('01  主桥 · Main span'); ramp=col('02  西岸接线 · West approach'); east=col('03  东岸接线 · East approach'); base=col('04  可独立底座 · River plinth'); studio=col('05  摄影棚 · Studio')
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
weather('Road asphalt','263038','3F4851',57,.003)
weather('Ivory concrete','CBBDAB','E4DDCC',11,.0045)
weather('Park paths','B7AD9B','C9C0AA',23,.003)
weather('Oxide red steel','74322C','A35749',14,0)
weather('River jade','294D5A','416A73',.43,0)
for ma,power in [('Lamp warm glass',10),('Lamp red glass',3.3),('Warm window',2.4)]:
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
weather('Arch pale silver','ADB8BB','D1D4D1',45,.00045)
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

# Simplified silhouettes, not attributed to a particular vehicle brand.
def traffic(x,sg,idx):
 y=sg*(.0063+(roadw*.405-.0063)*(idx+.5)/(lanes//2))
 z=z_at(x)
 body=['Vehicle blue','Vehicle vermilion','Ivory concrete','Cold steel flange'][int(abs(x*10))%4]
 bv(main,'Saloons',body,(x,y,z+.008),(.046,.018,.009))
 sec_tube(main,'Tinted cabin','Glass charcoal',[[(x+u,y+v,z+h) for u,h in [(-.016,.012),(-.011,.018),(.008,.018),(.014,.012)]] for v in [-.0074,.0074]])
 for dx in (-.014,.014):
  beam(main,'Tyres','Road joint',(x+dx,y-.0094,z+.0041),(x+dx,y+.0094,z+.0041),.0041,8)
 for dy in (-.006,.006):
  bv(main,'Tail lights','Lamp red glass',(x+sg*.023,y+dy,z+.008),(.001,.004,.002))
for j in range(14):
 traffic(L*((j+.3)/7-1),(-1)**j,(j*5+1)%(lanes//2))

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

# Approach geometry is deliberately schematic and separate from the measured main span.
for c,sgn in [(ramp,-1),(east,1)]:
 width=roadw if is_lupu else .3395
 length=.85 if is_lupu else .76
 pts=[(sgn*(L+length*t),sgn*(.08 if is_lupu else .14)*t*t,z_at(L)-.130*t*(.24+.76*t)) for i in range(33) for t in [i/32]]
 road(c,pts,width,lanes)
 ribbon(c,'Return box','Concrete fair face',pts,width,0,-.035,-.003)
 for i in [8,24,32]:
  x,y,z=pts[i]; pier(c,x,y,z-.041,.075,.165)
base_width=10.15 if is_lupu else 13.4
half=base_width/2
river=2.4 if is_lupu else spanH-.38
piece(base,'Museum plinth','Atlas base',(0,0,-.207),(base_width,5.63,.345),.105)
piece(base,'Thin metal reveal','Bronze trim',(0,0,-.096),(base_width-.13,5.51,.021),.010)
piece(base,'Huangpu water tray','River jade',(0,0,-.057),(base_width-.17,5.47,.105),.044)
def bankshape(s):
 xy=[(s*(river+.09*sin(y*1.45)+.04*sin(y*2.7)),y) for y in [-2.68+5.36*i/70 for i in range(71)]]
 xy += [(s*(half-.15),2.68),(s*(half-.15),-2.68)]
 n=len(xy);v=[(x,y,z) for z in [-.012,.052] for x,y in xy]
 f=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 o=mesh(base,'Cut riverfront terrain','Park paths',v,f);d=o.modifiers.new('Bank chamfer','BEVEL');d.width=.022;d.segments=3
 pts=[(x,y,.051) for x,y in xy[:71]]
 ribbon(base,'Quay stone coping','Quay chalk',pts,.087,-s*.052,0,.016)
 ribbon(base,'Riverfront walking path','Ivory concrete',pts,.042,-s*.178,0,.006)
 for i in range(3,68,3):
  x,y,z=pts[i];bv(base,'Quay bollards','Roadside galvanized',(x+s*.07,y,.078),(.022,.022,.040))
bankshape(-1);bankshape(1)
random.seed(348 if mode=='lupu' else 367 if mode=='xupu' else 393)
def foliage(x,y,z,r):
 # Shaped irregular closed rings, rather than a sphere billboard.
 n=10;k=7;v=[(x,y,z-r*.69)]
 for j in range(1,k):
  b=pi*j/k
  for i in range(n):
   a=2*pi*i/n
   q=(1+.07*sin(a*3+x)+.05*cos(a*5-y))*sin(b)
   v.append((x+r*q*cos(a),y+r*q*sin(a),z-r*.76*cos(b)))
 v.append((x,y,z+r*.76))
 f=[]
 for j in range(n):
  a=(j+1)%n;f.extend([(0,1+a,1+j),(len(v)-1,len(v)-n-1+j,len(v)-n-1+a)])
  for i in range(k-2):
   q=1+i*n;f.append((q+j,q+a,q+a+n,q+j+n))
 geom(base,'Park canopy','Shade canopy' if random.random()<.47 else 'Jade canopy',v,f)
def park(x,y,dx,dy):
 pts=[(x+dx*cos(j*pi/35)*(1+.055*sin(j*pi*3/35)),y+dy*sin(j*pi/35)) for j in range(70)]
 n=len(pts);v=[(x,y,z) for z in (.050,.067) for x,y in pts]
 f=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 mesh(base,'Landscaped river park','Garden',v,f)
 placed=[]
 for j in range(86):
  u=random.uniform(-dx*.77,dx*.77);v=random.uniform(-dy*.70,dy*.70)
  if (u/dx)**2+(v/dy)**2>=.90 or any(math.hypot(a-u,b-v)<.113 for a,b in placed):continue
  placed.append((u,v));r=random.uniform(.049,.086)
  beam(base,'Trunk groups','Wood detail',(x+u,y+v,.062),(x+u,y+v,.145),.008,6)
  foliage(x+u,y+v,.150,r)
  foliage(x+u+r*.42,y+v-r*.25,.178,r*.55)
  if len(placed)>=21:break
parklist=[(-river-.94,1.12,.74,.49),(river+1.08,-1.05,.83,.50),(-river-1.32,-1.24,1.01,.48),(river+.83,1.32,.68,.43)]

for p in parklist:park(*p)
for side in (-1,1):
 for i in range(6):
  xx=side*(river+(1.22 if mode=='minpu2' else 1.24)+(i%3)*.46); yy=(1.86 if side==1 or mode=='nanpu' else -1.93)+.36*(i//3)
  sx=.242+.047*(i%3); sy=.194+.030*(i%2); sz=.181+.06*((i*5)%4)
  ma='Facade warm' if i%2 else 'Facade grey'
  bv(base,'Low riverfront buildings',ma,(xx,yy,.051+sz*.5),(sx,sy,sz))
  bv(base,'Building roof caps','Warm stone',(xx,yy,.054+sz),(sx+.013,sy+.009,.011))
  for j in range(1,int(sz/.044)):
   for k in [-1,1]:
    bv(base,'Facade windows','Warm window' if (i+j+k)%5==0 else 'Facade glazing',(xx+k*sx*.242,yy-sy/2-.002,.058+j*.044),(sx*.32,.007,.021))
# Cargo vessel; horizontal waterline reads the actual medium of the span.
bx=.72;by=-1.44
piece(base,'Freighter hull','Plinth dark',(bx,by,.022),(.141,.64,.060),.023)
piece(base,'Freighter deck','Warm stone',(bx,by,.055),(.126,.55,.020),.009)
for j in [-1,0,1]:
 piece(base,'Barge container blocks','Oxide red steel' if j else 'Facade glazing',(bx,by+j*.13,.083),(.089,.102,.047),.005)
piece(base,'Cabin','Ivory concrete',(bx,by-.237,.101),(.102,.083,.075),.009)
for s in (-1,1):
 pts=[(bx+s*(.033+.023*j),by-.31-.060*j,-.003) for j in range(11)]
 ribbon(base,'Barge wake','River lines',pts,.0046,0,0,.0018)

for (coll,n,ma),(vv,ff) in batch.items():
 mesh(coll,n,ma,vv,ff)
def cam(n,loc,target,size):
 data=bpy.data.cameras.new(n);data.type='ORTHO';data.ortho_scale=size
 ob=bpy.data.objects.new(n,data);studio.objects.link(ob)
 ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 return ob
hero=cam('01 | Full bridge',(7.8,-13,6.1),(0,0,.43 if is_lupu else .80),8.77 if is_lupu else 11.8)
detail=cam('02 | Connection study',(4,-5,2.0),(1.18,0,.73),2.3) if is_lupu else cam('02 | Portal and stay array',(7,-3,2.6),(2.90,0,1.36),2.95)
plan=cam('03 | Deck plan',(0,0,15),(0,0,0),2*L+2.20)
def light(n,loc,energy,size,tint):
 data=bpy.data.lights.new(n,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=tint
 ob=bpy.data.objects.new(n,data);studio.objects.link(ob);ob.location=loc
 ob.rotation_euler=(Vector((0,0,.5))-ob.location).to_track_quat('-Z','Y').to_euler()
light('West bank sunlight',(-3,-4,7),930,4.2,(1,.87,.7))
light('Sky fill',(3,-1,5),440,7,(.61,.80,1))
light('Rim',(-1,4,4.2),730,3,(1,.93,.83))
sc.world=bpy.data.worlds.new('Harbour');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.13,.19,.25,1)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.52
sc.camera=hero;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=False
sc.render.resolution_x=1500;sc.render.resolution_y=850;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath='//'+mode+'-preview.jpg'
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
if '--export-only' not in args:
 sc.cycles.samples=24 if '--preview' in args else 48
 sc.render.resolution_x=1180;sc.render.resolution_y=700
 sc.render.filepath=str(out/(mode+'-preview.jpg'))
 bpy.ops.render.render(write_still=True)
