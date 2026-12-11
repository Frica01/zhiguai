import bpy,json,pathlib,math
from mathutils import Vector
D=pathlib.Path('evidence');data=json.loads((D/'horse-mesh.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for k,m in data.items():
 mesh=bpy.data.meshes.new(k);p=m['p'];f=m['i'];mesh.from_pydata([(p[i],-p[i+2],p[i+1]) for i in range(0,len(p),3)],[],[f[i:i+3] for i in range(0,len(f),3)]);mesh.update();obj=bpy.data.objects.new(k,mesh);bpy.context.collection.objects.link(obj)
 material=bpy.data.materials.new(k+' paper');material.use_nodes=True;n=material.node_tree.nodes;links=material.node_tree.links;bs=n.get('Principled BSDF');rgb=[int(m['color'][i:i+2],16)/255 for i in (1,3,5)];rgb=[((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in rgb];bs.inputs['Base Color'].default_value=(*rgb,1);bs.inputs['Roughness'].default_value=.94
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=85;noise.inputs['Detail'].default_value=2.0
 bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.006;links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal']);obj.data.materials.append(material)
 for poly in mesh.polygons:poly.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=str((D/'paper-horse-native.blend').resolve()))
# Actual native DCC render, CPU Workbench geometry preview; procedural paper nodes are in saved project, not asserted visible in Workbench.
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.background_type='WORLD'
bpy.ops.object.camera_add(location=(2.7,-3.2,1.75));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.70))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.1;s.camera=cam
s.render.filepath=str((D/'native-preview.png').resolve());bpy.ops.render.render(write_still=True)
