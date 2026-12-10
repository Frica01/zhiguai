from pathlib import Path
import json,hashlib,sys,os,types,time,traceback
from PIL import Image
import numpy as np,torch,trimesh
from skimage.measure import marching_cubes
from huggingface_hub import hf_hub_download
from omegaconf import OmegaConf
import fast_simplification
E=Path('pine-reconstruction-evidence');d=E/'pine'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
image=Image.open(d/'input.png').convert('RGB')
assert hashlib.sha256(np.asarray(image).tobytes()).hexdigest()=='bdd52c0548973cca4ba3923315ebeff6c08947544381cc7658a13f24d0a9614c'
images={'pine':image};records={'pine':{'status':'reviewed_input_ready','source_sha256':'22d11519adce5616beca1a162b2bbcf6319eeef37ec7f890b57d9ecf551cf49c','input_sha256':sha(d/'input.png'),'license':'CC0','device':'cpu','limits':'single-view inference, foliage edge artifacts and wire; not historical tree or final art'}}
dump(E/'report.json',records)
torch.set_num_threads(min(4,os.cpu_count() or 1))
def unused(*a,**k):raise RuntimeError('optional CUDA/segmentation module not used')
for n,attrs in [('torchmcubes',['marching_cubes']),('rembg',['remove','new_session'])]:
 mod=types.ModuleType(n)
 for x in attrs:setattr(mod,x,unused)
 sys.modules[n]=mod
sys.path.insert(0,str(Path('_triposr').resolve()))
from tsr.system import TSR
import tsr.models.tokenizers.image as ti
rev='5b521936b01fbe1890f6f9baed0254ab6351c04a';cfg=Path(hf_hub_download('stabilityai/TripoSR','config.yaml',revision=rev));wt=Path(hf_hub_download('stabilityai/TripoSR','model.ckpt',revision=rev))
assert sha(wt)=='429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee'
dino=Path(hf_hub_download('facebook/dino-vitb16','config.json',revision='f205d5d8e640a89a2b8ef0369670dfc37cc07fc2'));assert sha(dino)=='b87c0270b97db085fd82cf114a761fd0f62ae7914fbd407c752a2260646b689c';assert sha(cfg)=='74ca708ce086bf68e97709ea6b3d91f14717921c04691e84043f0eb8fcc68e62';ti.hf_hub_download=lambda **k:str(dino) if k=={'repo_id':'facebook/dino-vitb16','filename':'config.json'} else unused()
c=OmegaConf.load(cfg);OmegaConf.resolve(c);m=TSR(c);weights=torch.load(wt,map_location='cpu',weights_only=True,mmap=True);m.load_state_dict(weights,strict=True,assign=True);del weights;m.eval();m.renderer.set_chunk_size(4096)
dump(E/'model.json',{'model_revision':rev,'weights_sha256':sha(wt),'config_sha256':sha(cfg),'dino_config_sha256':sha(dino),'upstream_commit':'107cefdc244c39106fa830359024f6a2f1c78871'})
for k,image in images.items():
 t=time.monotonic();d=E/k
 try:
  with torch.inference_mode():
   codes=m([image],device='cpu');assert torch.isfinite(codes).all()
   n=96;rad=float(m.renderer.cfg.radius);a=torch.linspace(-rad,rad,n);grid=torch.cartesian_prod(a,a,a)
   dens=m.renderer.query_triplane(m.decoder,grid,codes[0])['density_act'].reshape(n,n,n).cpu().numpy();assert np.isfinite(dens).all() and dens.min()<25<dens.max()
   v,f,_,_=marching_cubes(dens,25,spacing=(2*rad/(n-1),)*3,allow_degenerate=False);v-=rad;raw=trimesh.Trimesh(vertices=v,faces=f,process=True)
   def write(o,n):
    if o.volume<0:o.invert()
    col=m.renderer.query_triplane(m.decoder,torch.tensor(o.vertices.copy(),dtype=torch.float32),codes[0])['color'].cpu().numpy();assert np.isfinite(col).all()
    o.visual.vertex_colors=np.column_stack([np.clip(col,0,1)*255,np.ones(len(col))*255]).astype(np.uint8)
    p=d/(n+'.glb');p.write_bytes(o.export(file_type='glb'));r=trimesh.load(p,force='mesh',process=False);assert len(r.faces)==len(o.faces) and np.isfinite(r.vertices).all() and r.area_faces.min()>1e-12
    return {'triangles':len(r.faces),'vertices':len(r.vertices),'watertight':bool(r.is_watertight),'components':len(r.split(only_watertight=False)),'sha256':sha(p),'bytes':p.stat().st_size}
   records[k]['raw']=write(raw,'raw')
   target=1000
   v2,f2=fast_simplification.simplify(raw.vertices.copy(),raw.faces.copy(),target_count=target)
   light=trimesh.Trimesh(vertices=v2,faces=f2,process=True);assert len(light.faces)<=target
   records[k]['light']=write(light,'light')
   records[k]['status']='generated_pending_visual_and_license_review';records[k]['seconds']=time.monotonic()-t
 except Exception as e:records[k]['status']='inference_failed';records[k]['error']=str(e);(d/'inference-error.txt').write_text(traceback.format_exc())
 dump(E/'report.json',records)
assert all(r.get('status')=='generated_pending_visual_and_license_review' for r in records.values()),'partial asset batch; preserve evidence, no adoption'
