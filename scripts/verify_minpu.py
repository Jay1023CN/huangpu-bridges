"""blender -b --factory-startup --python-exit-code 1 -P verify_minpu.py -- path/to/minpu.glb [...]"""
import bpy,sys,json,math,struct
from pathlib import Path
from mathutils import Vector
for path in sys.argv[sys.argv.index('--')+1:]:
 p=Path(path).resolve()
 with p.open('rb') as glb:
  magic,ver,n,j,kind=struct.unpack('<4sIIII',glb.read(20));meta=json.loads(glb.read(j))
 assert magic==b'glTF' and ver==2 and n==p.stat().st_size and not meta.get('images') and 'uri' not in meta['buffers'][0]
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(p))
 bpy.context.view_layer.update()
 obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
 def measure(prefix):
  a=next(o for o in obs if o.name.startswith(prefix))
  pts=[a.matrix_world@Vector(v) for v in a.bound_box]
  return [max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3)]
 lengths={'minpu':1212,'minpu2':436.65,'minpu3':540}
 x,y,z=measure('MP3 upper deck' if p.stem=='minpu3' else 'Road surface')
 assert abs(x-lengths[p.stem])<.01
 count=sum(len(o.data.polygons) for o in obs)
 assert count>100000 and all(o.data.materials for o in obs)
 assert all(math.isfinite(x) for o in obs for v in o.data.vertices for x in v.co)
 if p.stem=='minpu2':
  car=next(o for o in obs if '铝合金车厢' in o.name)
  assert len(car.data.polygons)==6*76
  rails=next(o for o in obs if o.name.startswith('Rail steel'))
  ys=sorted({round((rails.matrix_world@v.co).y,3) for v in rails.data.vertices})
  assert len(ys)==8 and abs((ys[2]+ys[3]-ys[0]-ys[1])/2-1.435)<.002
  print('CAR AND TRACK',len(car.data.polygons)//76,ys)
 print('REIMPORT',p.stem,len(obs),x,y,z,count,flush=True)
 def bounds(o):
  zz=[(o.matrix_world@v.co).z for v in o.data.vertices]
  return (min(zz),max(zz))
 def group(prefix):return [bounds(o) for o in obs if o.name.startswith(prefix)]
 foundations=['Pier socket']+[{'minpu':'Waisted foundation cap','minpu2':'Single tower underwater footing','minpu3':'MP3 rounded rectangular foundation cap'}[p.stem]]
 if p.stem=='minpu3':foundations.append('MP3 lift group granite plinth')
 for key in foundations:
  lim=group(key)
  assert len(lim)==({'minpu':8,'minpu2':3,'minpu3':4}[p.stem] if key=='Pier socket' else (4 if 'plinth' in key else 1))
  print('SEAT',key,len(lim),round(max(i[0] for i in lim),4),round(min(i[1] for i in lim),4))
  assert all(lo<1.45 and hi>1.88 for lo,hi in lim)
 assert max(z[0] for z in group('Pier shaft'))<=min(z[1] for z in group('Pier socket'))+.002
 # Match each shaft to its own plinth in plan, not just by group height.
 def centroid(o):
  pts=[o.matrix_world@Vector(v) for v in o.bound_box]
  return tuple(round(sum(v[k] for v in pts)/len(pts),3) for k in (0,1))
 plinths={centroid(o):bounds(o) for o in obs if o.name.startswith('Pier socket')}
 shafts={centroid(o):bounds(o) for o in obs if o.name.startswith('Pier shaft')}
 assert set(shafts)==set(plinths) and len(plinths)==len(group('Pier socket'))
 for xy,(lo,hi) in plinths.items():
  assert 0 <= hi-shafts[xy][0] <= .1
 print('MATCHED SHAFTS',len(shafts))
 if p.stem=='minpu':
  for side in (-1,1):
   def half_z(label):
    return [(o.matrix_world@v.co).z for o in obs if o.name.startswith(label)
            for v in o.data.vertices if (o.matrix_world@v.co).x*side>0]
   base=half_z('Waisted foundation cap')
   pier=half_z('Tapered portal pylon')
   assert min(base)<1.45 and abs(max(base)-min(pier))<.002
   print('MAIN SEAT',side,round(min(base),3),round(max(base),3))
