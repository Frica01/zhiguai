"""Exact reviewed rooster mask, single inference, no external image requests."""
from pathlib import Path
import json,hashlib,sys,os,types,time,traceback,base64,zlib
from PIL import Image
import numpy as np,cv2,torch,trimesh
from skimage.measure import marching_cubes
from huggingface_hub import hf_hub_download
from omegaconf import OmegaConf
import fast_simplification
E=Path('haunted-rooster-evidence');E.mkdir(exist_ok=True)
P=Path('_prior_source')/'rooster'
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
assert sha(P/'original.bin')=='a58fd2f0bb2452b85137fa190eb33bcddf4acbe2e3736474eee3b24b988ff98a'
assert sha(P/'reference.jpg')=='3c515ce88a2732776a4eb42c9cfb35cd53ee7569ea1592912a2b510c29fa0a01'
assert json.loads((P/'metadata.json').read_text())['query']['pages'][0]['imageinfo'][0]['extmetadata']['LicenseShortName']['value']=='CC0'
rgb=np.asarray(Image.open(P/'reference.jpg').convert('RGB'));assert rgb.shape==(533,800,3)
a=np.unpackbits(np.frombuffer(zlib.decompress(base64.b64decode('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')),np.uint8)).reshape(533,800)>0
mask=np.uint8(a)*255;assert hashlib.sha256(mask.tobytes()).hexdigest()=='28d123847948697880a5f52143b1348c616aa36302e1f88cf57b641781c8a88d'
d=E/'rooster';d.mkdir(exist_ok=True);Image.fromarray(mask).save(d/'mask.png')
ys,xs=np.where(a);crop=rgb[ys.min():ys.max()+1,xs.min():xs.max()+1].copy();al=a[ys.min():ys.max()+1,xs.min():xs.max()+1];crop[~al]=128;hh,ww=al.shape;side=int(np.ceil(max(hh,ww)/.85));canvas=np.full((side,side,3),128,np.uint8);canvas[(side-hh)//2:(side-hh)//2+hh,(side-ww)//2:(side-ww)//2+ww]=crop
image=Image.fromarray(canvas).resize((512,512),Image.Resampling.LANCZOS);image.save(d/'input.png')
assert hashlib.sha256(np.asarray(image).tobytes()).hexdigest()=='11bcf4923f11cde0539064b195cb0fadf8c5b188c0f186e5347ec4b51445b946','exact input pixel mismatch'
images={'rooster':image};records={'rooster':{'status':'exact_input_ready','source_sha256':sha(P/'original.bin'),'reference_sha256':sha(P/'reference.jpg'),'mask_sha256':sha(d/'mask.png'),'input_sha256':sha(d/'input.png'),'license':'CC0'}}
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
dino=Path(hf_hub_download('facebook/dino-vitb16','config.json'));ti.hf_hub_download=lambda **k:str(dino) if k=={'repo_id':'facebook/dino-vitb16','filename':'config.json'} else unused()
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
   target={'stele':600,'dead-tree':800,'crow':500,'rooster':1000,'hen':1000}[k]
   v2,f2=fast_simplification.simplify(raw.vertices.copy(),raw.faces.copy(),target_count=target)
   light=trimesh.Trimesh(vertices=v2,faces=f2,process=True);assert len(light.faces)<=target
   records[k]['light']=write(light,'light')
   records[k]['status']='generated_pending_visual_and_license_review';records[k]['seconds']=time.monotonic()-t
 except Exception as e:records[k]['status']='inference_failed';records[k]['error']=str(e);(d/'inference-error.txt').write_text(traceback.format_exc())
 dump(E/'report.json',records)
assert all(r.get('status')=='generated_pending_visual_and_license_review' for r in records.values()),'partial asset batch; preserve evidence, no adoption'
