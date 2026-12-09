"""Five-source experimental batch. Source/license receipt first; never treat automatic masks as human-reviewed."""
from pathlib import Path
import json,hashlib,urllib.request,urllib.parse,io,traceback,sys,os,types,time
from PIL import Image,ImageOps
import numpy as np,cv2,torch,trimesh
from skimage.measure import marching_cubes
from huggingface_hub import hf_hub_download
from omegaconf import OmegaConf
import fast_simplification
E=Path('haunted-photo-evidence');E.mkdir(exist_ok=True)
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def fetch(url,limit=25*1024*1024):
 assert urllib.parse.urlparse(url).scheme=='https'
 r=urllib.request.Request(url,headers={'User-Agent':'ZHIGUAI-open-art-research/1.0 (Frica01/zhiguai; noncommercial asset prototype)'})
 with urllib.request.urlopen(r,timeout=25) as s:
  b=s.read(limit+1)
 assert len(b)<=limit
 return b
sources={'stele':42695,'dead-tree':'File:A Lone Tree.jpg','crow':'File:Common Carrion Crow Side Profile.jpg','rooster':'File:Rooster - Public Domain.jpg','hen':'File:White hen 2025.jpg'}
records={}
def acquire(k,v):
 d=E/k;d.mkdir(exist_ok=True)
 if isinstance(v,int):
  raw=fetch('https://collectionapi.metmuseum.org/public/collection/v1/objects/'+str(v));m=json.loads(raw);assert m['objectID']==v and m['isPublicDomain'] is True
  url=m['primaryImage'];assert url.startswith('https://images.metmuseum.org/')
  receipt={'provider':'Met','license':'Public Domain / Open Access','source':m['objectURL'],'title':m['title'],'note':'Stone epitaph, not a standing headstone; study only.'}
 else:
  q=urllib.parse.urlencode({'action':'query','titles':v,'prop':'imageinfo','iiprop':'url|sha1|extmetadata','format':'json','formatversion':2})
  raw=fetch('https://commons.wikimedia.org/w/api.php?'+q);page=json.loads(raw)['query']['pages'][0];assert not page.get('missing')
  m=page['imageinfo'][0];x=m['extmetadata'];license=x['LicenseShortName']['value'];assert license in ['CC0','CC0 1.0','Public domain','Public Domain'],license
  url=m['url'];assert url.startswith('https://upload.wikimedia.org/')
  receipt={'provider':'Wikimedia Commons','license':license,'source':m['descriptionurl'],'title':page['title'],'source_sha1':m['sha1'],'artist':x.get('Artist',{}).get('value','')}
 (d/'metadata.json').write_bytes(raw)
 b=fetch(url)
 if 'source_sha1' in receipt:
  actual=hashlib.sha1(b).hexdigest();expected=receipt['source_sha1'];assert int(actual,16)==int(expected,16 if len(expected)==40 else 36)
 p=d/'original.bin';p.write_bytes(b);receipt.update({'url':url,'sha256':sha(p),'bytes':len(b)});dump(d/'source.json',receipt)
 im=ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB');im.thumbnail((800,800));im.save(d/'reference.jpg',quality=92)
 rgb=np.asarray(im);h,w=rgb.shape[:2];mask=np.zeros((h,w),np.uint8);cv2.setRNGSeed(0)
 cv2.grabCut(rgb,mask,(max(1,w//20),max(1,h//20),w-max(2,w//10),h-max(2,h//10)),np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),4,cv2.GC_INIT_WITH_RECT)
 mask=np.uint8((mask==1)|(mask==3))*255;Image.fromarray(mask).save(d/'mask.png')
 n,l,stats,_=cv2.connectedComponentsWithStats(mask);assert n>1
 mask=np.uint8(l==1+np.argmax(stats[1:,4]))*255;Image.fromarray(mask).save(d/'largest-mask.png')
 ys,xs=np.where(mask);ratio=len(ys)/(w*h);assert .03<ratio<.85,('ambiguous foreground',ratio)
 crop=rgb[ys.min():ys.max()+1,xs.min():xs.max()+1].copy();a=mask[ys.min():ys.max()+1,xs.min():xs.max()+1]>0;crop[~a]=128
 hh,ww=a.shape;side=int(np.ceil(max(hh,ww)/.85));canvas=np.full((side,side,3),128,np.uint8);canvas[(side-hh)//2:(side-hh)//2+hh,(side-ww)//2:(side-ww)//2+ww]=crop
 image=Image.fromarray(canvas).resize((512,512),Image.Resampling.LANCZOS);image.save(d/'input.png')
 receipt['mask_ratio']=ratio;receipt['status']='automatic_mask_pending_review';return image,receipt
images={}
for k,v in sources.items():
 try:images[k],records[k]=acquire(k,v)
 except Exception as e:records[k]={'status':'source_or_mask_blocked','error':str(e)};(E/k/'error.txt').write_text(traceback.format_exc())
 dump(E/'report.json',records)
assert images,'no licensed, processable sources'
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
