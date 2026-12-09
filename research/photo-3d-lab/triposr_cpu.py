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
report={'status':'started','device':'cpu','python':platform.python_version(),'torch':torch.__version__,'cuda':torch.cuda.is_available(),'model_revision':'5b521936b01fbe1890f6f9baed0254ab6351c04a','code_revision':'107cefdc244c39106fa830359024f6a2f1c78871','method':'official TSR neural network; explicit CPU Lewiner extraction and QEM simplification; vertex colors','stages':{}}
def save():
 (E/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
def stage(n):
 report['stages'][n]=time.monotonic()-start;save();print(n,report['stages'][n],flush=True)
start=time.monotonic();save()
try:
 torch.set_num_threads(min(4,os.cpu_count() or 1))
 src=P/'met-1979.438-1.jpg';assert sha(src)=='49d27425a8db199621e017cad00afaa7ea6e6b49b3c5989185b72ab5752c261f'
 meta=json.loads((P/'museum-object.json').read_text());assert meta['objectID']==44797 and meta['accessionNumber']=='1979.438' and meta['isPublicDomain'] is True
 assert sha(P/'met-1979.438-0.jpg')=='b24116040f404f7a7d92ef01c63f36d36970702091156530eeead410294785d1'
 rgb=np.array(Image.open(src).convert('RGB').resize((800,600)));r,g,b=rgb.astype('float32').transpose(2,0,1);roi=np.zeros((600,800),bool);roi[80:555,135:630]=True
 seed=((r-b)>24)&(r>65)&roi;allowed=((r-b)>9)&(r>35)&roi
 mask=np.full((600,800),cv2.GC_BGD,np.uint8);mask[roi]=cv2.GC_PR_BGD;mask[allowed]=cv2.GC_PR_FGD;mask[seed]=cv2.GC_FGD
 cv2.setRNGSeed(0);cv2.grabCut(rgb,mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),4,cv2.GC_INIT_WITH_MASK)
 mask=np.uint8((mask==1)|(mask==3))*255;n,l,stats,_=cv2.connectedComponentsWithStats(mask);assert n>1;mask=np.uint8(l==1+np.argmax(stats[1:,4]))*255;mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
 Image.fromarray(mask).save(E/'mask.png')
 ys,xs=np.where(mask);assert len(ys)>10000
 x0,x1=xs.min(),xs.max()+1;y0,y1=ys.min(),ys.max()+1;obj=rgb[y0:y1,x0:x1].copy();alpha=mask[y0:y1,x0:x1]>0;obj[~alpha]=128
 h,w=alpha.shape;side=int(np.ceil(max(w,h)/.85));canvas=np.full((side,side,3),128,np.uint8);canvas[(side-h)//2:(side-h)//2+h,(side-w)//2:(side-w)//2+w]=obj
 image=Image.fromarray(canvas).resize((512,512),Image.Resampling.LANCZOS);image.save(E/'input.png')
 Image.open(P/'met-1979.438-0.jpg').thumbnail((800,600)) if False else None
 holdout=Image.open(P/'met-1979.438-0.jpg');holdout.thumbnail((800,600));holdout.save(E/'holdout.jpg')
 report['input_sha256']=sha(src);report['processed_sha256']=sha(E/'input.png');stage('preprocess')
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
  report['raw']=export(colored(mesh),'guardian-ai-raw');stage('raw_glb')
  import fast_simplification
  v2,f2=fast_simplification.simplify(mesh.vertices.copy(),mesh.faces.copy(),target_count=1000)
  light=trimesh.Trimesh(vertices=v2,faces=f2,process=True)
  if light.volume<0:light.invert()
  report['light']=export(colored(light),'guardian-ai-light');assert len(light.faces)<=1000
  stage('light_glb')
 report['status']='generated_pending_art_review'
except Exception as exc:
 report['status']='failed';report['error']=str(exc);(E/'traceback.txt').write_text(traceback.format_exc());raise
finally:save()
