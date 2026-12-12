"""Huangpu atlas • Minpu bridges. Blender 4.3, no imported meshes or texture dependencies.
blender -b --factory-startup --python-exit-code 1 -P build_minpu.py -- OUTPUT_DIR minpu2 [--preview]
Valid keys: minpu, minpu2, minpu3. Optional last argument --font=/path/to/NotoSansCJK-Regular.ttc.
Internal geometry is in 100 m units. Export uses metres. Illustrative, not a construction model.
"""
import bpy, bmesh, math, random, sys, json
from pathlib import Path
from mathutils import Vector, Quaternion
from collections import defaultdict
from math import sin, cos, pi
out=Path(sys.argv[sys.argv.index('--')+1])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
def col(n):
 c=bpy.data.collections.new(n);sc.collection.children.link(c);return c

out.mkdir(parents=True,exist_ok=True)
main=col('Main span')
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
 ('Facade grey','829298',.50,0),('Facade warm','AC9F8B',.55,0),
 ('Bronze lettering','E9C689',.32,.5)]:
 m[name]=mat(name,h,r,k)
for ma,power in [('Lamp warm glass',10),('Lamp red glass',3.3)]:
 p=next(x for x in m[ma].node_tree.nodes if x.type=='BSDF_PRINCIPLED')
 p.inputs['Emission Color'].default_value=p.inputs['Base Color'].default_value
 p.inputs['Emission Strength'].default_value=power
roadLights=[]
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
Z=1.34; S=.44; axle=2.10; bar=.325
def distance(p):return sum((Vector(a)-Vector(b)).length for a,b in zip(p,p[1:]))
mode=sys.argv[sys.argv.index('--')+2]
cfg={
 'minpu':('05','闵浦大桥','MINPU BRIDGE',7.08,12.12,.436,8,'https://www.cnssce.org/52/201102/1161.html'),
 'minpu3':('07','闵浦三桥','KUNYANG ROAD BRIDGE',4.40,5.40,.280,6,'https://csdqyfh.ijournals.cn/csdqyfh/article/pdf/240488'),
 'minpu2':('06','闵浦二桥','MINPU SECOND BRIDGE',2.514,4.3665,.18,4,'https://www.sucdri.com/case/casedetails-157.html')
}[mode]
number,name,latin,span,mainL,roadw,lanes,source=cfg
m['Quay chalk']=mat('Quay chalk','C1B6A0',.59)
zD={'minpu':.63,'minpu2':.402,'minpu3':.385}[mode]
spanH=span/2
L=mainL/2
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
 if mode=='minpu3':return zD-.017*(x/L)**2
 if mode=='minpu2':return zD+.005*x-(300-math.sqrt(300**2-x*x))
 return zD-(170-math.sqrt(170**2-x*x))
def crossline(c,n,ma,x,y0,y1,z,w):
 bv(c,n,ma,(x,(y0+y1)*.5,z),(w,y1-y0,.0032))
# Primary measured deck profiles use their own widths and actual lane count.
# The last few centimetres of livery are presentational; deck widths are constructor inputs.
def deck(c,pts,w,n,is_main=False):
 face='Cold steel flange' if mode=='minpu' else 'Roadside galvanized'
 thick=.025
 ribbon(c,'Longitudinal deck box',face,pts,w*.96,0,-thick,-.018)
 ribbon(c,'Road surface','Road asphalt',pts,w,0,-.020,0)
 if is_main:
  for s in (-1,1):
   ribbon(c,'Longitudinal girders',face,pts,w*.18,s*w*.29,-thick-.006,-thick+.004)
   ribbon(c,'Pale edge fascia','Ivory concrete',pts,.014,s*w*.49,-.025,-.002)
 pitch=distance(pts)/(len(pts)-1)
 spacing=max(3,round(.087/pitch))
 inner=w*.40
 for j in range(1,len(pts)-1,spacing):
  for k in range(1,n):
   if k==n//2:continue
   ribbon(c,'Lane marks', 'Off white paint',pts[j:j+max(2,spacing//2)],.0029,(k-n/2)*2*inner/n,.00018,.0012)
 ribbon(c,'Median barrier','Median',pts,.0115,0,.0005,.015)
 for s in (-1,1):
  off=s*w*.457
  ribbon(c,'Observation walkway','Warm stone',pts,.024,off,-.004,.005)
  ribbon(c,'Road edge stripe','Off white paint',pts,.003,s*w*.409,.0002,.0012)
  ribbon(c,'Outer guard bar','Roadside galvanized',pts,.0055,s*w*.5,.018,.026)
  ribbon(c,'Guard lower bar','Roadside galvanized',pts,.0044,s*w*.497,.009,.013)
  for j in range(2,len(pts)-2,max(2,round(.058/pitch))):
   q=Vector(pts[j])+vleft(pts,j)*(s*w*.499)
   beam(c,'Guardrail uprights','Roadside galvanized',(q.x,q.y,q.z-.004),(q.x,q.y,q.z+.025),.0023,6)
 for i,j in enumerate(range(4,len(pts)-3,max(3,round(.245/pitch))) if w!=.28 else []):
  s=1 if i%2 else -1
  v=vleft(pts,j)
  q=Vector(pts[j])+v*(s*w*.48);tip=q-v*s*.031
  beam(c,'Light standard','Roadside galvanized',(q.x,q.y,q.z),(q.x,q.y,q.z+.086),.0036,8)
  beam(c,'Lamp outreach','Roadside galvanized',(q.x,q.y,q.z+.085),(tip.x,tip.y,q.z+.084),.0032,7)
  bv(c,'Lamp housing','Roadside galvanized',(tip.x,tip.y,q.z+.0845),(.016,.010,.005))
  bv(c,'Amber lamp glass','Lamp warm glass',(tip.x,tip.y,q.z+.081),(.012,.007,.003))

 for i,j in enumerate(range(8,len(pts)-5,max(3,round(.32/pitch)))):
  if i%3==1:continue
  u=Vector(pts[j+1])-Vector(pts[j-1]);a=math.atan2(u.y,u.x)
  q=Vector(pts[j])+vleft(pts,j)*(w*.25*(1 if i%2 else -1))
  bv(c,'Traffic miniatures', ['Vehicle vermilion','Ivory concrete','Vehicle blue','Roadside galvanized'][i%4],(q.x,q.y,q.z+.007),(.049,.019,.013),a)
  bv(c,'Vehicle windows','Glass charcoal',(q.x,q.y,q.z+.015),(.027,.015,.008),a)

dist=lambda x,y:math.sqrt(x*x+y*y)
pts=[(x,0,z_at(x)) for x in [-L+2*L*i/360 for i in range(361)]]


for k,colr in [('MP zinc chord','8395A2'),('MP gray web','9CADB5'),('MP bearing black','323B41'),('M2 train paint','E1E7E8'),('M2 train purple','7E4A9F'),('M2 glazing','293B4E'),('M2 metal black','2B3845'),('NP white stripe','F4F1E7'),('MP3 guard red','BF4D37'),('MP3 cycle','AF5347'),('MP3 walk','52765F'),('MP3 glass','74A0B3'),('M3 metal black','364249'),('M3 fence','5A6B76'),('MP3 stone','D5D8D1'),('MP3 red characters','C52022'),('Cable coating','C2CCD2'),('Cold steel flange','758995'),('Concrete fair face','B5B1A9'),('Facade glazing','3B586D')]:
 m[k]=mat(k,colr,.25 if k=='MP3 glass' else .54,.27 if k in ['MP zinc chord','MP gray web','M3 fence'] else 0)
m['MP3 glass'].diffuse_color=(.14,.36,.44,.62)
next(n for n in m['MP3 glass'].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Alpha'].default_value=.62
def stay(p,q,rad):
 a,b=Vector(p),Vector(q);u=(a-b).normalized()
 beam(main,'Coated stays','Cable coating',p,q,rad,10)
 for label,x,y,r0,ma in [('Boot',-.004,.008,2.7,'Cold steel flange'),('Sleeve',.008,.023,1.8,'MP bearing black'),('Seal',.023,.0243,2.2,'MP zinc chord')]:
  beam(main,label,ma,b+x*u,b+y*u,r0*rad,12)
 beam(main,'Tower ferrule','Cold steel flange',a+.002*u,a-.020*u,2.3*rad,12)
 bv(main,'Anchor shoe','Cold steel flange',(b.x,b.y,b.z-.001),(.011,.007,.008))
def inscription(txt,x,z,sg,size):
 fontfile=next((arg[7:] for arg in sys.argv if arg.startswith('--font=')),'/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
 if not Path(fontfile).is_file():
  raise FileNotFoundError('Provide Noto Sans CJK with --font=/path/to/NotoSansCJK-Regular.ttc')
 cu=bpy.data.curves.new(txt,'FONT');cu.font=bpy.data.fonts.load(fontfile,check_existing=True);cu.body=txt
 cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.00032;cu.resolution_u=4
 o=bpy.data.objects.new('Name | '+txt,cu);main.objects.link(o);cu.materials.append(m['MP3 red characters'])
 o.location=(x,0,z);o.rotation_euler=(pi/2,0,sg*pi/2)
 bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
 bmesh.ops.beautify_fill(bm,faces=list(bm.faces),edges=list(bm.edges),use_restrict_tag=False,method='AREA')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
if mode!='minpu3':deck(main,pts,roadw,lanes,True)
for x in (-L,L):
 crossline(main,'Abutment joint','Road joint',x,-roadw*.49,roadw*.49,z_at(x)+.0001,.002)
if mode=='minpu3':
 # Dimensions in Blender units (100 m per unit); road top arranged as 0.5+12+0.5+2+0.5+12+0.5 m.
 m['Pylon concrete light']=mat('Pylon concrete light','E5E2D4',.56)
 m['Folded blue-grey steel']=mat('Folded blue-grey steel','7E99A0',.42,.25)
 m['Slow walkway paving']=mat('Slow walkway paving','B3A99A',.59)
 m['Lift blue glass']=mat('Lift blue glass','648C91',.27,.26)
 m['Pearl coated stays']=mat('Pearl coated stays','D3D9D6',.35,.12)
 # Figure 4 main composite section. Include suspended bottom cantilevers instead
 # of a gigantic second deck. Lower outer width includes rail strip.
 fbx=.139; a=.107; b=.0865
 sec=[(-a,-.003),(-b,-.0375),(b,-.0375),(a,-.003),(a,-.001),(-a,-.001)]
 sec_tube(main,'MP3 box girder 3.8 m section','Folded blue-grey steel',[[(x,y,z+h) for y,h in sec] for x,_,z in pts])
 ribbon(main,'MP3 upper deck 28 m','Road asphalt',pts,.28,0,-.0028,0)
 for sy in [-1,1]:
  def tr(y):return sy*y
  viz=[(tr(.0865),-.038),(tr(.139),-.038),(tr(.139),-.034),(tr(.0865),-.033)]
  sec_tube(main,'MP3 lower cantilever','Folded blue-grey steel',[[(x,y,z+h) for y,h in viz] for x,_,z in pts])
  ribbon(main,'MP3 slow path clear 3.5 m','Slow walkway paving',pts,.035,tr(.119),-.034,-.031)
  # Fig. 4 isolated single strip at each edge of lower path, no through box beneath the bridge.
  for off in (.10025,.13725):
   ribbon(main,'MP3 slow path handrails','Roadside galvanized',pts,.0018,tr(off),-.021,-.019)
   ribbon(main,'MP3 slow path bottom rail','Roadside galvanized',pts,.0013,tr(off),-.030,-.0285)
   for j in range(1,361,2):
    x,_,z=pts[j];bv(main,'MP3 fine lower walkway guard posts','Roadside galvanized',(x,tr(off),z-.0248),(.0016,.0016,.014))
  for off,h,w in [(.0125,.008,.005),(.1375,.010,.005)]:
   ribbon(main,'MP3 concrete road parapet','Pylon concrete light',pts,w,tr(off),0,h)
  for s in (.0155,.135):
   ribbon(main,'MP3 solid shoulder lines','Off white paint',pts,.0017,tr(s),.00014,.00040)
  for j in range(16,355,10):
   for y in (.0525,.0925):
    ribbon(main,'MP3 six lanes dash lines','Off white paint',pts[j:j+5],.0016,tr(y),.00013,.0004)
  for i in range(-11,12,2):
   x=i*.231;zz=z_at(x);yy=tr(.132)
   beam(main,'MP3 swan reach street lamp','Roadside galvanized',(x,yy,zz),(x,yy,zz+.091),.00185,7)
   beam(main,'MP3 swan reach street lamp','Roadside galvanized',(x,yy,zz+.091),(x,yy-sy*.028,zz+.094),.00135,7)
   bv(main,'MP3 warm luminaire lens','Lamp warm glass',(x,yy-sy*.03,zz+.093),(.011,.0065,.003))
  # One quarter box at each bank and side: 4 adjacent 4.8 m bays + 5.6 m stairs, Fig. 2.
  for sg in [-1,1]:
   xx=sg*2.24;yy=sy*.222; zf=.062; zh=z_at(xx)+.043
   piece(main,'MP3 lift group granite plinth','Quay chalk',(xx,yy,.064),(.288,.109,.027),.007)
   stairx=xx+.112
   piece(main,'MP3 enclosed stair tower','Folded blue-grey steel',(stairx,yy,(zh+zf+.019)/2),(.056,.094,zh-zf+.019),.002)
   for j in range(7):
    bv(main,'MP3 stair landing windows','Lift blue glass',(stairx,yy-sy*.048,zf+.043+j*.042),(.033,.004,.020))
   for zz in (z_at(xx)-.036,zh):
    bv(main,'MP3 lift gallery cap and gangway','Pylon concrete light',(xx+.015,(yy+sy*.135)*.5,zz),(.263,abs(yy-sy*.135)+.08,.0085))
 for x in [-2.7,-2.2,2.2,2.7]:
  pier(main,x,0,z_at(x)-.038,.079,.179)
 outline=[(.106*cos(pi*i/24),.128+.106*sin(pi*i/24)) for i in range(25)] + [(.106*cos(pi+pi*i/24),-.128+.106*sin(pi+pi*i/24)) for i in range(25)]
 sec_tube(main,'MP3 rounded rectangular foundation cap','Concrete fair face',[[(x,y,z) for x,y in outline] for z in (.028,.072)])
 # Figure 5: lower legs tilt outward, spread at the lower transverse beam, as the wider middle legs meet the centered shaft at z=.93.
 for sy in (-1,1):
  sections=[]
  for z,y,w,d in [(.065,.102,.090,.060),(.268,.197,.074,.045),(.311,.208,.072,.043),(.347,.200,.070,.042),(.558,.131,.070,.04),(.782,.058,.070,.040),(.925,.021,.070,.040)]:
   y*=sy
   sections.append([(ix*w/2,y+iy*d/2,z) for ix,iy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
  sec_tube(main,'MP3 diamond pylon sloped legs','Pylon concrete light',sections)
 piece(main,'MP3 lower transverse beam','Pylon concrete light',(0,0,.310),(.060,.386,.050),.003)
 for sy in (-1,1):
  bv(main,'MP3 vertical bridge bearings','Cold steel flange',(0,sy*.070,.340),(.035,.035,.013))
 # Upper shaft has 7 x 6 m section. 104 m from road centreline to top.
 piece(main,'MP3 upper pylon stem','Pylon concrete light',(0,0,1.166),(.070,.060,.518),0)
 for sy in (-1,1):
  for sg in (-1,1):
   for j in range(21):
    x=sg*(.197+j*.09); y=sy*.005; z=.973+j*.020
    zz=z_at(x)+.005

    stay((sg*.034,y,z),(x,y,zz),.00102 if j<12 else .00116)
 for sy in (-1,1):
  bv(main,'MP3 aviation marker','Lamp red glass',(0,sy*.024,1.427),(.016,.012,.008))

 zr=z_at;seq=pts
 for sy in (-1,1):
  for y,w,k in [(sy*.1141,.0220,'MP3 cycle'),(sy*.1301,.0100,'MP3 walk')]:
   ribbon(main,'慢行 · '+k, k,seq,w,y,-.0307,-.03035)
  ribbon(main,'慢行分色边界','NP white stripe',seq,.0009,sy*.1251,-.0303,-.03005)
  for y in (.1365,.0122):
   for dz in (.008,.016,.022):ribbon(main,'桥面连续朱红栏杆','MP3 guard red',seq,.0026,sy*y,dz-.0018,dz)
   for x,_,z in seq[1:-1:2]:bv(main,'桥面朱红栏杆立柱','MP3 guard red',(x,sy*y,z+.011),(.0020,.0030,.024))
  for sg in (-1,1):
   xx=sg*2.24; yy=sy*.222; zb=.047;zt=zr(xx)+.043
   for i in range(4):
    x=xx-.106+i*.048
    bv(main,'玻璃井道 · 内部升降门','M3 metal black',(x,yy-sy*.030,.084),(.024,.004,.065))
    for side in (-1,1):
     bv(main,'16 部电梯 · 玻璃幕墙','MP3 glass',(x,yy+side*.045,(zb+zt)/2),(.046,.0018,zt-zb))
     bv(main,'副面玻璃','MP3 glass',(x+side*.023,yy,(zb+zt)/2),(.0015,.088,zt-zb))
     for k in range(9):
      z=zb+(zt-zb)*k/8
      bv(main,'玻璃幕墙压条','M3 fence',(x,yy+side*.046,z),(.046,.0021,.0016))
     bv(main,'钢框立柱','M3 fence',(x+side*.022,yy+side*.044,(zb+zt)/2),(.0029,.0029,zt-zb))
    for z in (zb,.147,.239,.327,zt):bv(main,'楼层平台','MP3 stone',(x,yy,z),(.044,.088,.003))
 # Photo's four red glyphs sit on a freestanding forked median monument, not the main bridge tower.
 sgnx=-2.58;sy=0;z0=zr(sgnx);front=sgnx-.013
 for side in (-1,1):
  between_box(main,'题字碑 · 独立双足','MP3 stone',(sgnx,side*.013,z0+.003),(sgnx,side*.007,z0+.075),.006,.011)
 for j,ch in enumerate('闵浦三桥'):
  z=z0+.065-j*.014
  bv(main,'白色题字面板 · '+ch,'MP3 stone',(sgnx-.003,0,z),(.012,.017,.0127))

  inscription(ch,sgnx-.0093,z,-1,.0155)
 for sy in (-1,1):
  for j in range(-55,56):
   x=j*.045;z=zr(x)
   a=(x,sy*.104,z-.0385);b=(x,sy*.138,z-.041)
   between_box(main,'下层挑臂 · 横向隔板','Folded blue-grey steel',a,b,.003,.005)
  for j in range(-53,54,2):
   x=j*.047;z=zr(x)
   bv(main,'下层桥缘 · 嵌装反光灯','Lamp warm glass',(x,sy*.1372,z-.0207),(.003,.0016,.0013))

 for sy in [-1,1]:
  for x in range(-210,211,15):
   bv(main,'Cycle path joints','MP bearing black',(x*.01,sy*.119,z_at(x*.01)-.03031),(.00024,.032,.00011))
  for sg in [-1,1]:
   xx=sg*2.24;yy=sy*.222
   for i in range(4):
    x=xx-.106+i*.048
    z=.102+((i+(sg+1))%4)*.078
    bv(main,'Lift car','Cold steel flange',(x,yy,z),(.031,.049,.041))
    for off in (-.016,.016):
     bv(main,'Lift guides','M3 fence',(x+off,yy,.225),(.001,.002,.308))
elif mode=='minpu2':
 # One folded H tower separates the three asymmetric spans.
 tx=-L+.3825+1.47
 abut=-L+.3825
 pier(main, abut,0,z_at(abut)-.119,.064,.125)
 pier(main,-L,0,z_at(-L)-.119,.074,.145)
 pier(main,L,0,z_at(L)-.119,.074,.145)
 piece(main,'Single tower underwater footing','Concrete fair face',(tx,0,.024),(.212,.388,.092),.014)
 for sy in (-1,1):
  levels=[(.067,.160,.085,.068),(.321,.175,.077,.058),(.52,.163,.066,.047),(1.08,.121,.065,.042),(1.547,.121,.065,.042)]
  sections=[]
  for z,y,w,d in levels:
   y*=sy; sections.append([(tx-.5*w,y-.5*d,z),(tx+.32*w,y-.5*d,z),(tx+.5*w,y,z),(tx+.32*w,y+.5*d,z),(tx-.5*w,y+.5*d,z)])
  sec_tube(main,'Single folded H pylon legs','Ivory concrete',sections)
  for side in [-1,1]:
   for j in range(14):
    t=j/13;dx=(.31+.147*j) if side>0 else (.27+.108*j)
    x=tx+side*dx;z=z_at(x)

    stay((tx+side*.021,sy*.119,1.18+j*.020),(x,sy*.0965,z-.006),.00120)
 piece(main,'Top transverse portal beam','Ivory concrete',(tx,0,1.365),(.063,.254,.05),.003)
 piece(main,'Box lower transverse beam','Ivory concrete',(tx,0,.241),(.070,.341,.066),.004)
 lower=[(x,0,z-.096) for x,_,z in pts]
 ribbon(main,'Lower metro rail platform','Cold steel flange',lower,.105,0,-.017,.002)
 for yc in [-.024,.024]:
  for yy in [-.007175,.007175]:
   ribbon(main,'Rail steel on standard gauge','Roadside galvanized',lower,.0014,yc+yy,.002,.006)
  ribbon(main,'Concrete track bed','Median',lower,.029,yc,.001,.003)
 for sy in (-1,1):
  ribbon(main,'Upper main truss chord','Cold steel flange',pts,.010,sy*.097,-.010,.002)
  ribbon(main,'Lower main truss chord','Cold steel flange',lower,.010,sy*.097,-.009,.003)
  panels=[-L]+[tx-i*.147 for i in range(1,13) if tx-i*.147>-L]+[tx]+[tx+i*.147 for i in range(1,18) if tx+i*.147<L]+[L]
  panels.sort()
  for a,b in zip(panels,panels[1:]):
   dz=z_at(a);ez=z_at(b)
   between_box(main,'Triangular truss diagonal A','Roadside galvanized',(a,sy*.097,dz-.094),((a+b)/2,sy*.097,z_at((a+b)/2)-.008),.010,.007)
   between_box(main,'Triangular truss diagonal B','Roadside galvanized',((a+b)/2,sy*.097,z_at((a+b)/2)-.008),(b,sy*.097,ez-.094),.010,.007)

 for sg in [-1,1]:inscription('闵浦二桥',tx+sg*.0318,1.365,sg,.032)
 for x in panels:
  z=z_at(x)-.107
  bv(main,'Floor beam','Cold steel flange',(x,0,z),(.008,.199,.015))
  for sy in [-1,1]:
   bv(main,'Rail bearing','M2 metal black',(x,sy*.082,z+.005),(.012,.023,.005))
   bv(main,'Flange','MP zinc chord',(x,0,z+sy*.007),(.011,.199,.002))
 for yc in [-.024,.024]:
  ribbon(main,'Contact wire','M2 metal black',lower,.00042,yc,.0625,.063)
  for i in range(-210,211,15):
   x=i/100;z=z_at(x)
   bv(main,'Wire dropper','Cold steel flange',(x,yc,z-.028),(.0005,.0005,.012))
  for i in range(-217,218,2):
   x=i/100;z=z_at(x)-.096
   bv(main,'Tie','Concrete fair face',(x,yc,z+.00325),(.0026,.024,.001))
   for sy in [-1,1]:
    for off in [-.0013,.0013]:
     bv(main,'Rail fastener','M2 metal black',(x,yc+sy*.007175+off,z+.004),(.0018,.0013,.0010))
 zr=z_at
 # 南延伸过江段六节 C 型列车。以真实编组和色带为准，车体细节是缩尺重建。
 profile=[(-.0108,0),(.0108,0),(.0131,.004),(.0131,.030),(.0106,.034),(.006,.037),(-.006,.037),(-.0106,.034),(-.0131,.030),(-.0131,.004)]
 for i in range(6):
  cx=.405+(i-2.5)*.194;yy=-.024;z=zr(cx)-.096+.0108
  sect=[]
  for u,a in [(-.093,.89 if i==0 else .97),(-.087,1),(.087,1),(.093,.89 if i==5 else .97)]:
   sect.append([(cx+u,yy+a*y,z+v*a) for y,v in profile])
  sec_tube(main,'05C02 六节 · 铝合金车厢','M2 train paint',sect)
  for sy in (-1,1):
   ddy=yy+sy*.01322
   bv(main,'05C02 六节 · 紫色横向涂装','M2 train purple',(cx,ddy,z+.015),(.178,.0008,.0057))
   for j in range(-4,5):
    px=cx+j*.018
    bv(main,'05C02 六节 · 深色车窗','M2 glazing',(px,ddy+sy*.00053,z+.024),(.0131,.001,.0101))
   for j in (-3,0,3):
    px=cx+j*.019
    bv(main,'05C02 六节 · 车门门缝','M2 metal black',(px,ddy+sy*.001,z+.016),(.0006,.0013,.020))
  for j in (-1,1):
   for sy in (-1,1):
    beam(main,'05C02 六节 · 转向架车轮','M2 metal black',(cx+j*.058,yy+sy*.0064,z-.0007),(cx+j*.058,yy+sy*.0091,z-.0007),.0041,14)
  if i in (1,3,4):
   for a,b in [((cx-.013,yy,z+.035),(cx-.007,yy,z+.046)),((cx-.007,yy,z+.046),(cx+.012,yy,z+.052)),((cx+.01,yy-.011,z+.052),(cx+.01,yy+.011,z+.052))]:
    beam(main,'05C02 六节 · 车顶受电弓','M2 metal black',a,b,.0011,7)
  if i in (0,5):
   sg=-1 if i==0 else 1
   bv(main,'05C02 六节 · 驾驶端玻璃','M2 glazing',(cx+sg*.0934,yy,z+.024),(.0014,.020,.015))
   for sy in (-1,1):bv(main,'05C02 六节 · 端灯','NP white stripe',(cx+sg*.094,yy+sy*.009,z+.0091),(.0012,.0038,.0023))

  for j in [-1,1]:
   bv(main,'Bogie housing','M2 metal black',(cx+j*.058,yy,z-.001),(.024,.017,.005))
  if i<5:bv(main,'Gangway','M2 metal black',(cx+.097,yy,z+.016),(.009,.021,.028))
  for j in [-1,1]:
   bv(main,'Car rooftop unit','Cold steel flange',(cx+j*.052,yy,z+.038),(.033,.018,.0038))
elif mode=='minpu':
 deck(main,[(x,0,z-.09) for x,y,z in pts],.28,6,True)
 # Midspan section is 9 m high at the 27 m main-truss axes; edge chord axes are 41.5 m.
 L=6.06; H=3.54; span=7.08
 def upper_z(x):return .63-170+math.sqrt(170**2-x*x)
 def lower_z(x):return upper_z(x)-.09
 upperpts=[(L*(2*i/360-1),0,upper_z(L*(2*i/360-1))) for i in range(361)]
 lowerpts=[(x,0,z-.09) for x,y,z in upperpts]
 stations=[-L+i*.105 for i in range(24)]+[-H+span*i/47 for i in range(48)]+[H+i*.105 for i in range(1,25)]
 assert len(stations)==96 and all(a<b for a,b in zip(stations,stations[1:]))
 for sy in (-1,1):
  ribbon(main,'外边弦 · 41.5m轴距','MP zinc chord',upperpts,.021,sy*.2075,-.033,-.009)
  ribbon(main,'主桁上弦 · 27m轴距','MP zinc chord',upperpts,.017,sy*.135,-.027,-.011)
  ribbon(main,'主桁下弦 · 27m轴距','MP zinc chord',lowerpts,.021,sy*.135,-.029,-.014)
  for idx,(a,b) in enumerate(zip(stations,stations[1:])):
   mid=(a+b)/2
   c='中跨' if abs(mid)<H else '边跨'
   za=upper_z(a)-.019; zb=upper_z(b)-.019
   y=sy*.135
   between_box(main,c+' · N桁竖腹杆','MP gray web',(a,y,za-.090),(a,y,za),.0095,.0105)
   first,last=((a,y,za-.090),(b,y,zb)) if mid<0 else ((b,y,zb-.090),(a,y,za))
   between_box(main,c+' · N桁斜腹杆','MP gray web',first,last,.0105,.0105)
   for z in [za,za-.090]:
    bv(main,c+' · 腹杆节点板','MP zinc chord',(a,y+sy*.0067,z),(.021,.0035,.017))
   between_box(main,'上层外挑横梁','MP zinc chord',(a,y,za-.026),(a,sy*.2075,za+.005),.009,.0095)
   if idx%3==0:
    bv(main,'梁侧检修孔盖','MP bearing black',(a,y+sy*.0052,za-.040),(.006,.002,.009))
 for i,a in enumerate(stations):
  z=lower_z(a)-.027
  bv(main,'下层横梁 · 腹板','MP zinc chord',(a,0,z),(.008,.272,.017))
  for off in (-.008,.008):
   bv(main,'下层横梁 · 翼板','MP gray web',(a,0,z+off),(.013,.272,.0023))
  if i+1<len(stations):
   b=stations[i+1]
   for sy in (-1,1):
    between_box(main,'桥底横向联结撑','MP gray web',(a,.128*sy,z-.006),(b,0,lower_z(b)-.033),.006,.006)
  for y in (-.082,0,.082):
   bv(main,'连续梁底检修节点','MP gray web',(a,y,lower_z(a)-.012),(.013,.006,.006))
 for y in (-.110,-.088,-.066,-.044,-.022,0,.022,.044,.066,.088,.110):
  v=[(x,0,z-.018) for x,_,z in lowerpts if -H<=x<=H]
  ribbon(main,'中跨梁底 · 纵向加劲肋','MP gray web',v,.0042,y,-.0036,.0003)
 for side in (-1,1):
  for j in range(1,5):
   a=side*(H+.63*j);z=lower_z(a)-.029
   for sy in (-1,1):
    bv(main,'边跨墩顶叠层支座','MP bearing black',(a,sy*.108,z-.018),(.047,.059,.022))
    bv(main,'边跨墩顶钢垫片','MP zinc chord',(a,sy*.108,z-.006),(.058,.069,.003))
 for x in (-spanH,spanH):

  # Indented cap, with broad rounded end lobes at the two tower legs.
  half=.434 if x>0 else .407
  ring=[]
  for sign in [-1,1]:
   for j in range(17):
    angle=pi*j/16
    ring.append((x+sign*.22*cos(angle),sign*(half-.15+.15*sin(angle))))
   ring.extend([(x-sign*.16,sign*.18),(x-sign*.12,sign*.12),(x-sign*.12,-sign*.12),(x-sign*.16,-sign*.18)])
  sec_tube(main,'Waisted foundation cap','Concrete fair face',[[(a,b,z) for a,b in ring] for z in (.023,.093)])
  for sg in [-1,1]:inscription('闵浦大桥',x+sg*.0513,1.77,sg,.045)
  for sy in (-1,1):
   levels=[(.093,sy*.32,.145,.090),(.52,sy*.31,.11,.085),(1.26,sy*.288,.089,.073),(2.193,sy*.273,.080,.07)]
   profile=[]
   for z,y,w,d in levels:
    profile.append([(x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z)])
   sec_tube(main,'Tapered portal pylon','Ivory concrete',profile)
   for sgn in (-1,1):
    arm=(spanH-.09) if x*sgn<0 else (L-spanH-.11)
    for j in range(22):
     t=j/21;a=x+sgn*(.31+(arm-.31)*t);z=1.008+.989*t

     stay((x+sgn*.030,sy*(.288-.016*t),z),(a,sy*.2075,z_at(a)-.003),.00110)
   bv(main,'Pylon red beacon','Lamp red glass',(x,sy*.273,2.195),(.009,.009,.004))
  piece(main,'High portal crossbeam','Ivory concrete',(x,0,1.77),(.102,.622,.073),.008)
  piece(main,'Lower portal crossbeam','Ivory concrete',(x,0,.425),(.159,.71,.083),.008)
 for sg in (-1,1):
  for j in range(1,5):
   x=sg*(spanH+j*.63);pier(main,x,0,z_at(x)-.134,.126,.265)

  for sy in [-1,1]:
   bv(main,'Portal bearing','MP bearing black',(sg*spanH,sy*.108,.469),(.065,.055,.009))
for (c,n,ma),(v,f) in batch.items():mesh(c,n,ma,v,f)
count={'minpu':176,'minpu2':56,'minpu3':84}[mode]
assert len(bpy.data.objects['Coated stays'].data.vertices)==20*count
dg=bpy.context.evaluated_depsgraph_get()
obs=list(main.objects)
audit=dict(name=name,length_m=round(mainL*100,2),width_m=round(roadw*100,2),upper_lanes=lanes,stays=count,triangles=0,open_edges=0,degenerate_faces=0)
for o in obs:
 eo=o.evaluated_get(dg);me=eo.to_mesh();me.calc_loop_triangles()
 audit['triangles']+=len(me.loop_triangles)
 bm=bmesh.new();bm.from_mesh(me)
 ne=sum(not e.is_manifold for e in bm.edges)
 nf=sum(f.calc_area()<=1e-14 for f in bm.faces)
 if ne or nf:print('CHECK',o.name,ne,nf)
 audit['open_edges']+=ne;audit['degenerate_faces']+=nf
 bm.free();eo.to_mesh_clear()
print('AUDIT',audit)
assert not audit['open_edges'] and not audit['degenerate_faces']
(out/(mode+'.json')).write_text(json.dumps(audit,indent=2,ensure_ascii=False)+'\n')
root=bpy.data.objects.new(name,None);main.objects.link(root);root.scale=(100,100,100)
for o in obs:o.parent=root
bpy.context.view_layer.update()
if '--preview-only' not in sys.argv:
 for font in list(bpy.data.fonts):
  if font.filepath and font.filepath!='<builtin>':bpy.data.fonts.remove(font,do_unlink=True)
 bpy.context.preferences.filepaths.save_version=0
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active
    space.clip_end=20000;space.clip_start=.15
    space.region_3d.view_location=(0,0,zD*135)
    space.region_3d.view_distance=mainL*110
    space.region_3d.view_rotation=Vector((940,1100,-490)).to_track_quat('-Z','Y')
    space.region_3d.view_perspective='ORTHO'
    space.shading.color_type='MATERIAL';space.overlay.show_overlays=False
 bpy.ops.wm.save_as_mainfile(filepath=str((out/(mode+'.blend')).resolve()),compress=True)
 bpy.ops.export_scene.gltf(filepath=str((out/(mode+'.glb')).resolve()),export_format='GLB',export_apply=True,export_cameras=False,export_lights=False,export_animations=False)
if '--preview' in sys.argv:
 sc.world=bpy.data.worlds.new('Skylight');sc.world.use_nodes=True
 bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.67,.79,1,1);bg.inputs[1].default_value=.76
 sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.render.resolution_x=1350;sc.render.resolution_y=720;sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
 matfloor=mat('Slate','214154',.63)
 bpy.ops.mesh.primitive_plane_add(size=24000,location=(0,0,3.0))
 bpy.context.object.data.materials.append(matfloor)
 bpy.ops.object.light_add(type='SUN',location=(0,0,100));sun=bpy.context.object;sun.data.energy=4.3;sun.data.angle=.095
 sun.rotation_euler=(.67,-.58,-.42);sun.data.color=(1,.81,.63)
 # A studio fill for image previews only, not written to the model.
 for ma in bpy.data.materials:
  if not ma.use_nodes:continue
  p=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if p is not None and p.inputs['Emission Strength'].default_value==0:
   c=p.inputs['Base Color'].default_value
   p.inputs['Emission Color'].default_value=(c[0]*.78,c[1]*.90,c[2],1);p.inputs['Emission Strength'].default_value=.49
 sc.world.cycles.sampling_method='NONE'
 bpy.ops.object.camera_add();cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=16000
 def frame(n,at,aim,scale):
  cam.location=at;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
  sc.render.filepath=str((out/(mode+n+'.jpg')).resolve());bpy.ops.render.render(write_still=True)
 frame('',(-940,-1100,490),(0,0,{'minpu':84,'minpu2':61,'minpu3':57}[mode]),mainL*91)
 target={'minpu':(-340,0,55),'minpu2':(23,0,33),'minpu3':(-223,0,32)}[mode]
 frame('-detail',Vector(target)+Vector((-103,-193,35 if mode!='minpu2' else 7)),target,148 if mode!='minpu3' else 116)
