from pathlib import Path
import os,sys,json,hashlib,time,types,platform,traceback
from PIL import Image
import numpy as np,cv2,torch,trimesh
from skimage.measure import marching_cubes
from huggingface_hub import hf_hub_download
from omegaconf import OmegaConf
E=Path('triposr-evidence').resolve();E.mkdir(exist_ok=True)
P=Path('_source');UP=Path('_triposr').resolve()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
report={'status':'started','device':'cpu','python':platform.python_version(),'torch':torch.__version__,'cuda':torch.cuda.is_available(),'model_revision':'5b521936b01fbe1890f6f9baed0254ab6351c04a','code_revision':'107cefdc244c39106fa830359024f6a2f1c78871','method':'official TSR neural network; explicit CPU Lewiner extraction; vertex colors; raw master only','stages':{}}
def save():
 (E/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
def stage(n):
 report['stages'][n]=time.monotonic()-start;save();print(n,report['stages'][n],flush=True)
start=time.monotonic();save()
try:
 torch.set_num_threads(min(4,os.cpu_count() or 1))
 import base64
 src=Path('research/v12-shape-unity/input.jpg.b64')
 raw=base64.b64decode(''.join(src.read_text().split()),validate=True)
 assert hashlib.sha256(raw).hexdigest()=='b2abca70aa0980b409d2d0199d3217489f6007a3b48612b2b25dbe00507b441b'
 (E/'input-ci.jpg').write_bytes(raw)
 image=Image.open(E/'input-ci.jpg').convert('RGB');assert image.size==(320,320)
 image=image.resize((512,512),Image.Resampling.LANCZOS);image.save(E/'input.png')
 report['source_concept_sha256']='54c46b7f3b52d367934cff16621107b9e3dc645542b141bc1f427754fd202010'
 report['input_sha256']=sha(E/'input-ci.jpg');report['processed_sha256']=sha(E/'input.png')
 report['input_note']='manual alpha matte from approved three-quarter concept, 320px JPEG transport, 512px resize; other views held out'
 report['baseline_master_sha256']='c1abcb3499966bb966a7b6d5abb0b298bbbef1bd0cda3d5e12adfb92c3ed82c8';stage('preprocess')
 rev=report['model_revision'];cfg=Path(hf_hub_download('stabilityai/TripoSR','config.yaml',revision=rev));wt=Path(hf_hub_download('stabilityai/TripoSR','model.ckpt',revision=rev));assert sha(wt)=='429e2c6b22a0923967459de24d67f05962b235f79cde6b032aa7ed2ffcd970ee'
 dino=Path(hf_hub_download('facebook/dino-vitb16','config.json'));report['weights_sha256']=sha(wt);report['config_sha256']=sha(cfg);report['dino_config_sha256']=sha(dino);report['dino_snapshot']=dino.parent.name;stage('weights_verified')
 # Explicit unavailable optional paths: never pretend the upstream CUDA extension or rembg ran.
 def unused(*a,**k):raise RuntimeError('unused optional extension in CPU experiment')
 stub=types.ModuleType('torchmcubes');stub.marching_cubes=unused;sys.modules['torchmcubes']=stub
 stub=types.ModuleType('rembg');stub.remove=unused;stub.new_session=unused;sys.modules['rembg']=stub
 sys.path.insert(0,str(UP))
 from tsr.system import TSR
 import tsr.models.tokenizers.image as tokenizer_image
 tokenizer_image.hf_hub_download=lambda **k:str(dino) if k=={'repo_id':'facebook/dino-vitb16','filename':'config.json'} else unused()
 config=OmegaConf.load(cfg);OmegaConf.resolve(config)
 model=TSR(config)
 ckpt=torch.load(wt,map_location='cpu',weights_only=True,mmap=True)
 model.load_state_dict(ckpt,strict=True,assign=True);del ckpt
 model.eval();model.renderer.set_chunk_size(4096);stage('model_loaded')
 with torch.inference_mode():
  codes=model([image],device='cpu')
  assert torch.isfinite(codes).all();report['scene_code_shape']=list(codes.shape);stage('neural_forward')
  n=96;rad=float(model.renderer.cfg.radius);a=torch.linspace(-rad,rad,n);grid=torch.cartesian_prod(a,a,a)
  dens=model.renderer.query_triplane(model.decoder,grid,codes[0])['density_act'].reshape(n,n,n).cpu().numpy()
  assert np.isfinite(dens).all() and dens.min()<25<dens.max()
  spacing=2*rad/(n-1);v,f,_,_=marching_cubes(dens,25.,spacing=(spacing,)*3,allow_degenerate=False);v-=rad
  mesh=trimesh.Trimesh(vertices=v,faces=f,process=True)
  if mesh.volume<0:mesh.invert()
  def colored(m):
   colors=model.renderer.query_triplane(model.decoder,torch.tensor(m.vertices.copy(),dtype=torch.float32),codes[0])['color'].cpu().numpy()
   assert np.isfinite(colors).all();m.visual.vertex_colors=np.column_stack([np.clip(colors,0,1)*255,np.ones(len(colors))*255]).astype(np.uint8);return m
  def export(m,name):
   p=E/(name+'.glb');p.write_bytes(m.export(file_type='glb'));s=trimesh.load(p,force='scene');re=next(iter(s.geometry.values()));assert len(re.faces)==len(m.faces) and np.isfinite(re.vertices).all() and re.area_faces.min()>1e-12
   assert len(re.visual.vertex_colors)==len(re.vertices)
   return {'triangles':len(m.faces),'vertices':len(m.vertices),'bounds':m.bounds.tolist(),'watertight':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'components':len(m.split(only_watertight=False)),'volume':float(m.volume),'min_area':float(m.area_faces.min()),'sha256':sha(p),'bytes':p.stat().st_size,'vertex_colors':len(re.visual.vertex_colors)}
  report['raw']=export(colored(mesh),'jiangshi-tsr-master');stage('raw_glb')
  # Deliberately retain original MASTER; no decimation until visual approval.
 report['status']='generated_pending_art_review'
except Exception as exc:
 report['status']='failed';report['error']=str(exc);(E/'traceback.txt').write_text(traceback.format_exc());raise
finally:save()
