import bpy, bmesh, math, random, sys, json
from pathlib import Path
from mathutils import Vector, Quaternion
from collections import defaultdict
from math import sin, cos, pi
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=Path(args[0] if args and not args[0].startswith('--') else 'build/nanpu').resolve()
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
main=col('01  主桥 · Main span'); ramp=col('02  浦西盘旋引桥 · Spiral'); east=col('03  浦东接桥 · Approach'); base=col('04  可独立底座 · River plinth'); studio=col('05  摄影棚 · Studio')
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
 if c in (main,ramp,east):
  for pt in me.vertices: pt.co.z=.071+(pt.co.z-.071)*.79
  me.update()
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
Z=1.34; S=.44; axle=2.10; bar=.325
def distance(p):return sum((Vector(a)-Vector(b)).length for a,b in zip(p,p[1:]))
def road(c,p,w,divs,kind=''):
 ribbon(c,'Steel underside','Oxide red steel',p,w*.965,0,-.135,-.046)
 ribbon(c,'Continuous roadway','Road asphalt',p,w,0,-.047,.0)
 for s in (-1,1):
  ribbon(c,'Concrete walkways','Ivory concrete',p,.064,s*(w/2-.018),-.049,.012)
  guard=[p]
  if kind=='spiral' and s==-1: guard=[p[:16],p[38:]]
  if kind=='branch' and s==1: guard=[p[23:]]
  for section in guard:
   ribbon(c,'Guardrails','Ivory concrete',section,.016,s*(w/2+.006),.011,.064)
  ribbon(c,'Road edge paint','Off white paint',p,.008,s*(w/2-.061),.0003,.0018)
 ribbon(c,'Median barrier','Median',p,.026,0,.0004,.017)
 stride=max(2,round(.22/(distance(p)/(len(p)-1))))
 for i in range(1,len(p)-stride,stride):
  for off in divs:
   ribbon(c,'Dashed lane markings','Off white paint',p[i:i+max(2,stride//2)],.007,off,.0015,.0025)
 for i in range(2,len(p)-2,max(1,round(.49/(distance(p)/(len(p)-1))))):
  for s in (-1,1):
   if kind=='spiral' and s==-1 and 15<=i<=38:continue
   if kind=='branch' and s==1 and i<25:continue
   q=Vector(p[i])+vleft(p,i)*s*(w/2+.004)
   beam(c,'Light poles','Median',q,(q.x,q.y,q.z+.21),.012,6)
   tip=q-vleft(p,i)*s*.063

   beam(c,'Luminaire arms','Roadside galvanized',(q.x,q.y,q.z+.209),(tip.x,tip.y,q.z+.21),.009,6)
   bv(c,'Luminaire housing','Roadside galvanized',(tip.x,tip.y,q.z+.208),(.041,.027,.016))
   bv(c,'Luminaire lens','Lamp warm glass',(tip.x,tip.y,q.z+.197),(.023,.017,.008))
   if i%3==0: roadLights.append((tip.x,tip.y,q.z+.186))
 # Millwork: thin open secondary rail and repeat joints with visible abutment stops.
 for s in (-1,1):
  sections=[p]
  if kind=='spiral' and s==-1:sections=[p[:16],p[38:]]
  if kind=='branch' and s==1:sections=[p[23:]]
  for section in sections:
   ribbon(c,'Upper handrail','Roadside galvanized',section,.009,s*(w/2+.008),.080,.091)
   for j in range(1,len(section)-1,max(1,round(.11/(distance(section)/(len(section)-1))))):
    v=Vector(section[j])+vleft(section,j)*s*(w/2+.008)
    beam(c,'Handrail posts','Roadside galvanized',(v.x,v.y,v.z+.057),(v.x,v.y,v.z+.087),.0048,6)
road(main,line_range((-4.3,0,Z),(4.28,0,Z),160),.72,[-.196,-.098,.098,.196])
for x in [-4.17,-2.10,0,2.10,4.17]:
 bv(main,'Fine expansion joints','Road joint',(x,0,Z+.001),(.019,.685,.005))
for y in (-.267,.267):
 bv(main,'Underdeck longitudinal box beams','Oxide red steel',(0,y,Z-.145),(8.42,.069,.060))
for i in range(29):
 x=-4.16+8.32*i/28
 bv(main,'Underdeck steel crossheads','Oxide red steel',(x,0,Z-.129),(.050,.675,.052))
 if i%2==0:
  beam(main,'Lower steel cross bracing','Oxide red steel',(x,-.271,Z-.151),(x+.18,.271,Z-.153),.018,6)

# Folded, double-leg concrete portals with two integral crossbeams.
for x in [-axle,axle]:
 piece(main,'Tower footing','Warm stone',(x,0,.101),(.47,1.18,.24),.025)
 for s in (-1,1):
  steps=[(.12,s*.430,.28,.25),(1.29,s*.422,.245,.185),(2.25,s*.396,.215,.164),(3.57,s*.348,.165,.136)]
  v=[]
  for z,y,w,d in steps:
   v += [(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)]
  f=[(3,2,1,0),(12,13,14,15)]+[(4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j) for i in range(3) for j in range(4)]
  ob=mesh(main,'Folded H pylon','Ivory concrete',v,f)
  b=ob.modifiers.new('Concrete arris','BEVEL');b.width=.017;b.segments=3
  ob.modifiers.new('Face normals','WEIGHTED_NORMAL')
  bv(main,'Warning beacon cap','Lamp red glass',(x,s*.348,3.585),(.033,.033,.039))
  for d in (-1,1):
   for i in range(12):
    dist=.30+i*(1.75/11); z=2.27+i*.103
    yy=.395-.042*((z-2.25)/1.32)
    start=(x+d*.055,s*yy,z)
    end=(x+d*dist,s*.328,Z+.016)
    beam(main,'Stay cables · twin planes','Cable zinc',start,end,.010 if i%3 else .0115,9)
    beam(main,'Cable anchorage shoes','Oxide red steel',(end[0],end[1],Z-.025),(end[0],end[1],Z+.055),.021,8)
 piece(main,'H portal upper crossbeam','Ivory concrete',(x,0,2.28),(.239,.864,.157),.016)
 piece(main,'H portal lower crossbeam','Ivory concrete',(x,0,1.18),(.275,.901,.141),.016)
 # Real bridge has no pier in the navigation span.
for x in (-3.65,3.65):
 piece(main,'Side span trestle','Ivory concrete',(x,0,.60),(.187,.39,1.26),.018)
 piece(main,'Side span abutment','Warm stone',(x,0,.09),(.41,.67,.18),.024)
# West: continuous two overlapping turns, a tangent exit, and an independently supported collector.
p=line_range((-4.3004,0,Z),(-6.55,0,1.29),42)
N=206;sweep=pi*2.87
for i in range(1,N+1):
 t=i/N; a=pi/2+sweep*t;rad=1.65+.17*(1-cos(pi*t))/2
 p.append((-6.55+rad*cos(a),-1.65+rad*sin(a),1.29-.95*t))
v=Vector(p[-1])-Vector(p[-2]); v.z=0;v.normalize(); tail=Vector(p[-1])+v*1.14;tail.z=.132
p+=line_range(p[-1],tail,18)[1:]; road(ramp,p,.58,[-.108,.108],'spiral')
# Secondary short off-ramp on the side which does not intersect the next turn.
q=[]
for i in range(51):
 t=i/50;q.append((-5.13-2.94*t,.222+1.33*t*t,1.324-1.192*(.040*t+.960*t*t*t)))
road(ramp,q,.228,[],'branch')
pEast=[]
for i in range(75):
 t=i/74;pEast.append((4.2798+2.30*t,.81*t*t,Z-(Z-.13)*(.06*t+.94*t*t)))
road(east,pEast,.59,[-.12,.12])
def supports(c,path,w,idxs):
 built=[]
 for i in idxs:
  x,y,z=path[i]
  if z<.38 or any(math.hypot(x-a,y-b)<.20 for a,b in built):continue
  built.append((x,y))
  # Keep tall shafts out of lower roadway envelopes: if another turn is immediately below,
  # choose shoulders outside the deck rather than pierce the road.
  n=vleft(path,i)
  lower=min((math.hypot(x-a,y-b) for j,(a,b,h) in enumerate(path) if abs(j-i)>9 and h<z-.20),default=99)
  paired=lower<w*.48
  for o in ((-.36,.36) if paired else (0,)):
   px=x+n.x*o; py=y+n.y*o
   if paired and any(math.hypot(px-a,py-b)<w*.50 for j,(a,b,h) in enumerate(path) if abs(j-i)>9 and h<z-.20):continue
   bv(c,'Pier columns','Ivory concrete',(px,py,(z-.118+.062)/2),(.105,.105,z-.118-.062))
   bv(c,'Pier shoes','Warm stone',(px,py,.082),(.17,.17,.057))
  a=math.atan2(n.y,n.x)
  bv(c,'Pier caps','Warm stone',(x,y,z-.164),(.82 if paired else w*.86,.128,.076),a)
supports(ramp,p,.58,[14,38,59,77,97,120,144,165,187,209,232])
supports(ramp,q,.228,[21,34]);supports(east,pEast,.59,[13,32,50,64])
# Small cars provide visible scale without crowding the structure.
def car(c,pt,vec,ma):
 x,y,z=pt;dx,dy=vec[:2];a=math.atan2(dy,dx)
 bv(c,'Scale vehicles',ma,(x,y,z+.0175),(.09,.038,.036),a)
 bv(c,'Vehicle glass tops','Glass charcoal',(x+.009*cos(a),y+.009*sin(a),z+.041),(.052,.029,.018),a)
for x,y in [(-3.2,.12),(-2.68,-.205),(-.81,-.18),(.51,.122),(1.2,.21),(2.91,-.13)]:
 car(main,(x,y,Z),(1,0,0),['Ivory concrete','Vehicle vermilion','Vehicle blue'][round(abs(x)*11)%3])
for i in [30,54,77,108,133,157,184,210,228]:
 pt=Vector(p[i])+vleft(p,i)*(.088 if i%2 else -.152)
 car(ramp,pt,Vector(p[i+1])-Vector(p[i]),['Ivory concrete','Vehicle vermilion','Vehicle blue'][i%3])
# Compact presentation base; all display geometry lives outside the bridge collections.
piece(base,'Rounded display plinth','Plinth dark',(-1.04,-.45,-.335),(17.47,8.29,.49),.135)
piece(base,'Thin brass reveal','Bronze trim',(-1.04,-.45,-.175),(17.30,8.16,.033),.013)
piece(base,'Water tray','River jade',(-1.04,-.45,-.082),(17.24,8.09,.15),.066)
def bank_polygon(x0,x1,left):
 pts=[]
 for i in range(61):
  y=-4.35+i*(7.78/60); x=x1+.29*sin(y*.74)+.10*sin(y*1.65)
  pts.append((x,y))
 if left:pts.extend([(x0,3.43),(x0,-4.35)])
 else:pts.extend([(x0,3.43),(x0,-4.35)])
 v=[(x,y,z) for z in (-.015,.076) for x,y in pts]; ns=len(pts)
 f=[tuple(reversed(range(ns))),tuple(range(ns,ns*2))]+[(i,(i+1)%ns,(i+1)%ns+ns,i+ns) for i in range(ns)]
 ob=mesh(base,'Shaped waterfront bank','Park paths',v,f); b=ob.modifiers.new('Shore edge','BEVEL');b.width=.033;b.segments=3
 edge=[(x,y,.077) for x,y in pts[:61]]
 ribbon(base,'River walk','Ivory concrete',edge,.113,(-.11 if left else .11),0,.014)
bank_polygon(-9.53,-2.42,True);bank_polygon(7.45,2.45,False)

def contour(n,pos,rx,ry,ma,z0,z1,style=0):
 x,y=pos;npt=80
 xy=[]
 for i in range(npt):
  a=2*pi*i/npt; f=1+.075*sin(3*a+style)+.044*sin(5*a-style)
  xy.append((x+rx*cos(a)*f,y+ry*sin(a)*f))
 v=[(x,y,z) for z in (z0,z1) for x,y in xy]
 f=[tuple(reversed(range(npt))),tuple(range(npt,npt*2))]+[(i,(i+1)%npt,(i+1)%npt+npt,i+npt) for i in range(npt)]
 ob=mesh(base,n,ma,v,f)
 b=ob.modifiers.new('Soft landscape shore','BEVEL');b.width=.018;b.segments=2
contour('Puxi roundabout garden',(-6.52,-1.65),1.13,1.05,'Garden',.074,.112,1)
contour('Pudong river garden',(4.40,-1.59),1.42,1.01,'Garden',.074,.111,2)
contour('Quay park',(-4.38,2.12),1.45,.81,'Garden',.074,.108,1)
contour('Pudong pocket park',(5.18,2.15),1.50,.74,'Garden',.074,.108,4)

def ellipse(c,n,ma,center,rx,ry,w,z):
 pts=[(center[0]+rx*cos(i*pi/90),center[1]+ry*sin(i*pi/90),z) for i in range(181)];ribbon(c,n,ma,pts,w,0,-.004,.004)
ellipse(base,'Walking loop','Park paths',(-6.52,-1.65),.89,.73,.037,.1)
ellipse(base,'Pudong promenade','Park paths',(4.40,-1.59),1.05,.61,.052,.1)
random.seed(622)

def mass(n,ma,x,y,z,sx,sy,sz):
 k=10; rr=6; vv=[(x,y,z-sz)]
 for r in range(1,rr):
  t=pi*r/rr
  for j in range(k):
   a=j*2*pi/k;u=1+.09*sin(3*a+.7*x)+.065*sin(4*a+y)
   vv.append((x+sx*cos(a)*sin(t)*u,y+sy*sin(a)*sin(t)*u,z-sz*cos(t)))
 vv.append((x,y,z+sz))
 f=[]
 for j in range(k):
  nj=(j+1)%k;f.append((0,nj+1,j+1));f.append((len(vv)-1,len(vv)-1-k+j,len(vv)-1-k+nj))
  for r in range(rr-2):
   off=1+r*k;f.append((off+j,off+nj,off+k+nj,off+k+j))
 geom(base,n,ma,vv,f)
def tree(x,y,z,sz):
 stem=.10+sz*.68
 beam(base,'Tree trunks','Wood detail',(x,y,z-.015),(x+.01,y,z+stem),.015,7)
 for k in range(3):
  a=sz*(.97 if k==0 else .65)
  xx=x+(k-1)*sz*.36; yy=y+ sin(k*2.6)*sz*.37
  ma=['Jade canopy','Shade canopy','Ochre canopy'][int(abs(x*39+y*72)+k*3)%3] if .89<sin(x*15+y*4) else ('Shade canopy' if k==1 else 'Jade canopy')
  mass('Grouped mature canopies',ma,xx,yy,z+stem+.02*k,a,a*.89,a*.80)
for cx,cy,n,l,w in [(-6.51,-1.63,23,.77,.68),(4.39,-1.62,29,1.02,.60),(-4.34,2.12,19,1.12,.51),(5.18,2.15,17,1.22,.48)]:
 placed=[]
 for i in range(n*3):
  a=random.uniform(-l,l);b=random.uniform(-w,w)
  if (a/l)**2+(b/w)**2>=1 or any(math.hypot(c-a,d-b)<.24 for c,d in placed):continue
  placed.append((a,b)); tree(cx+a,cy+b,.108,random.uniform(.10,.177))
  if len(placed)>=n:break
for sign in (-1,1):
 for j in range(23):
  x=sign*(2.67+.22*sin(j*.35)); y=-3.03+j*.272
  bv(base,'Quay bollards','Roadside galvanized',(x,y,.115),(.035,.035,.073))
  if j%3==1: mass('Shrubs at river walk','Shrub moss',x+sign*.16,y,.134,.102,.102,.075)
# Architectural context stays low so the bridge stays the subject.
for k,(x,y,w,d,h) in enumerate([(-8.72,2.29,.39,.54,.39),(-8.11,2.58,.60,.36,.55),(-7.45,2.32,.44,.51,.34),(-8.57,1.59,.50,.35,.32),(-7.84,1.68,.59,.37,.24),(5.16,2.77,.52,.38,.38),(5.92,2.61,.55,.52,.55),(6.63,2.47,.46,.42,.44),(6.78,1.87,.46,.38,.34)]):
 a='Facade grey' if k%3 else 'Facade warm'
 bv(base,'Low context blocks',a,(x,y,.076+h/2),(w,d,h))
 bv(base,'Parapet caps','Warm stone',(x,y,.080+h),(w+.018,d+.018,.021))
 bv(base,'Rooftop service boxes',a,(x-.05,y+.03,.108+h),(.122,.130,.063))
 for z in [0.171+i*.103 for i in range(int(h/.103)-1)]:
  for j in (-1,0,1):
   bv(base,'Window bands','Warm window' if (k+j+int(z*10))%4==0 else 'Facade glazing',(x+j*w*.27,y-d/2-.002,z),(w*.19,.009,.043))
   bv(base,'Side windows','Facade glazing',(x+w/2+.002,y+j*d*.27,z),(.009,d*.16,.043))
for i in range(42):
 y=random.uniform(-3.8,3.1);x=random.uniform(-1.97,1.93);l=random.uniform(.065,.22)
 pts=[(x-.023*cos(t/9*pi),y+l*t/9,-.0067) for t in range(10)]
 ribbon(base,'River hatching','River lines',pts,.003,0,.000,.0013)
# A small river barge and its V wake make the navigable span read immediately.
piece(base,'Barge hull','Plinth dark',(.62,-2.07,.027),(.201,.78,.068),.045)
piece(base,'Barge deck','Warm stone',(.62,-2.08,.063),(.166,.64,.024),.015)
piece(base,'Barge cargo','Oxide red steel',(.62,-2.06,.09),(.118,.40,.048),.013)
piece(base,'Barge cabin','Ivory concrete',(.62,-2.34,.103),(.121,.104,.072),.013)
for s in (-1,1):
 pts=[(.62+s*(.06+.052*i),-2.44-.115*i,-.0068) for i in range(9)]
 ribbon(base,'Wake traces','River lines',pts,.008,0,0,.002)
def label(name,body,size,p,ma,c=base):
 cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.size=size;cu.space_character=1.23;cu.extrude=.0008
 ob=bpy.data.objects.new(name,cu);c.objects.link(ob);ob.location=p;cu.materials.append(m[ma])
piece(base,'Atlas inlay','Plinth dark',(4.62,-3.76,.088),(5.02,.90,.052),.075)

label('Nameplate','NANPU BRIDGE',.290,(2.30,-3.73,.117),'Bronze lettering')
label('Nameplate microtype','01   /   HUANGPU RIVER ATLAS     SHANGHAI',.102,(2.32,-3.98,.116),'Bronze trim')
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
stage=piece(studio,'Studio floor','Matte stage',(0,0,-.643),(200,200,.11),0)
for i,(x,y,z) in enumerate(roadLights):
 point(studio,'Amber street practicals',(x,y,.071+(z-.071)*.79),.75,(1,.56,.31),.048)
for x in (-2.1,2.1):
 for y in (-.405,.405):
  point(studio,'Pylon grazing light',(x-.27,y,.20),7.5,(1,.64,.41),.18)

def aim(ob,to):ob.rotation_euler=(Vector(to)-ob.location).to_track_quat('-Z','Y').to_euler()
def cam(n,where,to,ortho):
 dt=bpy.data.cameras.new(n);dt.type='ORTHO';dt.ortho_scale=ortho;dt.lens=50; ob=bpy.data.objects.new(n,dt);studio.objects.link(ob);ob.location=where;aim(ob,to);return ob
hero=cam('A · Desk model',(-11.4,-17.8,12.2),(-1.25,-.48,.48),19.6)
detail=cam('D · Spiral and lights',(-12.3,-9.5,7.6),(-5.77,-.86,.57),9.8)
top=cam('B · Plan and stacked ramps',(-1.04,-.46,22),(-1.04,-.45,.30),19.5)
low=cam('C · Side silhouette',(-4.1,-20.2,5.75),(-1.02,-.45,.82),19.85)
def lamp(n,p,to,power,size,color):
 dt=bpy.data.lights.new(n,'AREA');dt.energy=power;dt.shape='DISK';dt.size=size;dt.color=color
 ob=bpy.data.objects.new(n,dt);studio.objects.link(ob);ob.location=p;aim(ob,to)

lamp('Warm softbox',(-6,-4,8),(-1,0,0),1130,4.5,(1,.68,.40))
lamp('Cool river bounce',(5,-4,8),(0,0,0),1030,6,(.36,.64,1))
lamp('Rim',(-2,6,7),(0,0,1),1840,5.5,(1,.75,.52))
lamp('Cool edge separation',(8,3,6),(3,0,0),650,6,(.43,.69,1))

sc.world=bpy.data.worlds.new('Daylight studio');sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.22,.34,.56,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.22
sc.render.engine='CYCLES';sc.cycles.samples=112;sc.cycles.use_denoising=False;sc.cycles.adaptive_threshold=.023
sc.cycles.device='CPU'
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
pstage=next(x for x in m['Matte stage'].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
pstage.inputs['Base Color'].default_value=(.108,.139,.168,1)

sc.camera=hero;sc.render.resolution_x=1950;sc.render.resolution_y=1280;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc['Project']='Huangpu Bridges / Nanpu Bridge'
sc['Scale note']='Stylized tabletop model units; not live geodata or civil-engineering measurements.'
sc['Reference']='Shanghai Municipal Archives and Tongji University; stylized desktop maquette, not a surveyed as-built model.'
sc['Bridge ID']='HPA-01 / NANPU'
sc['Bridge asset collections']='01 Main span + 02 Puxi interchange + 03 Pudong approach'
sc['Display collection']='04 scenic river plinth (not in bridge GLB)'
for scr in bpy.data.screens:
 for ar in scr.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_perspective='CAMERA'
   ar.spaces.active.overlay.show_overlays=False
sc.render.filepath='//nanpu-hero.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'nanpu.blend'),compress=True)
geometry=[x for c in (main,ramp,east) for x in c.objects if x.type=='MESH']
for ob in bpy.context.view_layer.objects:ob.select_set(ob in geometry)
# The GLB deliberately uses portable PBR base colors, not procedural noise.
portable=[]
for name in ('Road asphalt','Ivory concrete','Park paths','Oxide red steel'):
 ma=m[name]; pnode=next(x for x in ma.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 for slot in ('Base Color','Normal'):
  for li in list(pnode.inputs[slot].links):
   portable.append((ma.node_tree,li.from_socket,li.to_socket));ma.node_tree.links.remove(li)
bpy.ops.export_scene.gltf(filepath=str(out/'nanpu.glb'),export_format='GLB',use_selection=True,export_cameras=False,export_lights=False,export_animations=False)
for tree,src,dst in portable:tree.links.new(src,dst)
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
print('AUDIT',json.dumps(qa),flush=True)
(out/'geometry-audit.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')

if '--export-only' in args:
 raise SystemExit(0)
if '--preview' in args:
 shots=[(hero,960,630,'nanpu-hero.png',19),(detail,920,740,'nanpu-spiral.png',17)]
else:
 shots=[(hero,1850,1215,'nanpu-hero.png',168),(detail,1550,1230,'nanpu-spiral.png',136),(top,1440,950,'nanpu-plan.png',72)]
for camera,x,y,name,samples in shots:
 sc.camera=camera;sc.render.resolution_x=x;sc.render.resolution_y=y;sc.cycles.samples=samples
 sc.render.filepath=str(out/name)
 bpy.ops.render.render(write_still=True)
