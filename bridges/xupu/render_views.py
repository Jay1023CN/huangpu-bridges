"""Xupu bridge | gallery lighting, close view and west pylon study.
Example: blender -b xupu.blend -t 2 -P render_views.py -- out pure-sky.hdr
The HDR is optional. Without one, use the built-in procedural world.
"""
# SPDX-License-Identifier: MIT
import bpy, math, sys
from pathlib import Path

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
r=Path(args[0] if args else "renders").resolve()
r.mkdir(parents=True,exist_ok=True)
sc=bpy.context.scene
tr=None
if len(args)>1 and args[1] != "-":
 sc.world=bpy.data.worlds.new('Sky-only HDR · consistent illumination')
 sc.world.use_nodes=True
 wt=sc.world.node_tree
 env=wt.nodes.new('ShaderNodeTexEnvironment')
 env.image=bpy.data.images.load(str(Path(args[1]).resolve()),check_existing=True)
 env.image.name='Sky-only lighting'
 
 co=wt.nodes.new('ShaderNodeTexCoord')
 tr=wt.nodes.new('ShaderNodeVectorRotate');tr.rotation_type='Z_AXIS'
 view=wt.nodes.new('ShaderNodeVectorMath');view.operation='SCALE';view.inputs['Scale'].default_value=-1
 wt.links.new(co.outputs['Normal'],view.inputs[0]);wt.links.new(view.outputs[0],tr.inputs['Vector']);wt.links.new(tr.outputs[0],env.inputs[0])
 bg=wt.nodes['Background'];wt.links.new(env.outputs['Color'],bg.inputs[0]);bg.inputs['Strength'].default_value=.80
 for ob in sc.objects:
  if ob.type=='LIGHT':ob.hide_render=True
 sc.view_settings.exposure=.15
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.use_nodes=False
 for ob in sc.objects:
  if ob.name.startswith('Humidity over the river'):
   ns=ob.data.materials[0].node_tree.nodes
   for n in ns:
    if n.type=='VOLUME_SCATTER':
     n.inputs['Density'].default_value=.0115
     n.inputs['Anisotropy'].default_value=.44
 
# Gray-green, turbid water. Rays reflect the very same directional sky as the camera.
water=bpy.data.materials['River jade'];nt=water.node_tree;n=nt.nodes;l=nt.links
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
sp=n.new('ShaderNodeMapRange');sp.clamp=True;sp.inputs['To Min'].default_value=.084;sp.inputs['To Max'].default_value=.198
l.new(v.outputs['Fac'],sp.inputs[0]);l.new(sp.outputs[0],pb.inputs['Roughness'])
last=None
for s,k,d,mag,off in [(24,(.82,1.50,1),.0046,.57,(0,0,9)),
                     (133,(1.40,.76,1),.00152,.38,(0,3,0)),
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



percent=int(args[2]) if len(args)>2 else 100
sc.render.resolution_percentage=percent
sc.cycles.adaptive_threshold=.03
sc.render.image_settings.quality=99
for label,cam,quality,yaw in [('preview','01 |',38,250),('detail','02 |',32,268),('portal','04 |',24,268)]:
    if tr is not None:
        tr.inputs['Angle'].default_value=math.radians(yaw)
    sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and o.name.startswith(cam))
    sc.cycles.samples=quality if percent>=100 else 6
    sc.render.filepath=str(r/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)
