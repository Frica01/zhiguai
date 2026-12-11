import bpy,pathlib,json,hashlib,shutil
from mathutils import Vector
D=pathlib.Path('evidence');D.mkdir(exist_ok=True)
A=pathlib.Path('_rendered')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for n,h in {'master-paper.png':'4e97a7876fa98deb9dce0fea5a1038d6295322e3332139db543cb7682870bdbb','lod-450.png':'2de4526ce81ef8c37f934a47def2285defefb4f02b7b0915b120f27a9b1d2014','paper-horse-studio.blend':'3f33d11984046c36e21ea71731137ef948f2cae4919d16468b6dd1b2d001f253'}.items():
 assert sha(A/n)==h;shutil.copyfile(A/n,D/n)
bpy.ops.wm.open_mainfile(filepath=str((A/'paper-horse-studio.blend').resolve()))
s=bpy.context.scene;meshes=[o for o in s.objects if o.type=='MESH'];assert len(meshes)==6 and sum(len(o.data.polygons) for o in meshes)==1306
import numpy
def render(n):
 s.render.filepath=str((D/(n+'.png')).resolve());bpy.ops.render.render(write_still=True)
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
 if target!=450:render('lod-'+str(target))
 bpy.ops.object.select_all(action='DESELECT')
 for cp in copies:cp.select_set(True)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.export_scene.gltf(filepath=str((D/('lod-'+str(target)+'.glb')).resolve()),export_format='GLB',use_selection=True)
 report['lods'].append({'target':target,'actual_triangles':count,'bounds':bounds,'status':'research candidate, native procedural bump may not export to glTF'})
 for cp in copies:bpy.data.objects.remove(cp,do_unlink=True)
 for obj in meshes:obj.hide_render=False
 (D/'native-lod-report.json').write_text(json.dumps(report,indent=2))
