import bpy,pathlib,json,hashlib,math
from mathutils import Vector
D=pathlib.Path('evidence');D.mkdir(exist_ok=True)
src=pathlib.Path('_native/paper-horse-native.blend')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2180c4e696a2569bbdd82fce16a9c45206b38d5fa9ef221d9c6f37423396c464'
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()))
s=bpy.context.scene;meshes=[o for o in s.objects if o.type=='MESH'];assert len(meshes)==6 and sum(len(o.data.polygons) for o in meshes)==1306
# Keep the editable source intact. Actual CPU Cycles preview exposes the paper bump material.
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False;s.render.resolution_x=840;s.render.resolution_y=630;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.12,.14,.16,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.55
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,energy,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,.7))
light('paper studio key',(2,-3,3),260,3);light('paper fill',(-2,2,2),150,2.5)
bpy.ops.object.camera_add(location=(2.7,-3.2,1.75));cam=bpy.context.object;aim(cam,(0,0,.70));cam.data.type='ORTHO';cam.data.ortho_scale=2.0;s.camera=cam
s.render.image_settings.file_format='PNG'
def render(n):
 s.render.filepath=str((D/(n+'.png')).resolve());bpy.ops.render.render(write_still=True)
render('master-paper')
bpy.ops.wm.save_as_mainfile(filepath=str((D/'paper-horse-studio.blend').resolve()))
report={'master_triangles':1306,'blender':bpy.app.version_string,'renderer':'Cycles CPU','lods':[]}
# Native decimation experiments on independent duplicates. Retain material names and separate parts.
for target in (450,200,117):
 copies=[]
 for obj in meshes:
  obj.hide_render=True;cp=obj.copy();cp.data=obj.data.copy();s.collection.objects.link(cp);cp.hide_render=False;copies.append(cp)
  bpy.context.view_layer.objects.active=cp;cp.select_set(True)
  mod=cp.modifiers.new('experimental decimation','DECIMATE');mod.ratio=min(1,target/1306);mod.use_collapse_triangulate=True
  bpy.ops.object.modifier_apply(modifier=mod.name);cp.select_set(False)
 count=sum(len(o.data.polygons) for o in copies)
 bounds=[[min((o.matrix_world@Vector(v))[k] for o in copies for v in o.bound_box) for k in range(3)],[max((o.matrix_world@Vector(v))[k] for o in copies for v in o.bound_box) for k in range(3)]]
 render('lod-'+str(target))
 bpy.ops.object.select_all(action='DESELECT')
 for cp in copies:cp.select_set(True)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.export_scene.gltf(filepath=str((D/('lod-'+str(target)+'.glb')).resolve()),export_format='GLB',use_selection=True)
 report['lods'].append({'target':target,'actual_triangles':count,'bounds':bounds,'status':'research candidate, native procedural bump may not export to glTF'})
 for cp in copies:bpy.data.objects.remove(cp,do_unlink=True)
 for obj in meshes:obj.hide_render=False
 (D/'native-lod-report.json').write_text(json.dumps(report,indent=2))
