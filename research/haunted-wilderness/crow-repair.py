"""Reuse exact verified prior input bytes; fix only inspected failures. No game build/voice synthesis."""
from pathlib import Path
import json,hashlib,sys,os,types,time,traceback
from PIL import Image
import numpy as np,cv2,torch,trimesh
from skimage.measure import marching_cubes
from huggingface_hub import hf_hub_download
from omegaconf import OmegaConf
import fast_simplification
E=Path('haunted-repair-evidence');E.mkdir(exist_ok=True)
P=Path('_prior_photo/haunted-photo-3d-evidence')
assert (P/'crow/original.bin').is_file(), f'expected exact artifact extraction path missing: {P}'
sha=lambda p:hashlib.file_digest(Path(p).open('rb'),'sha256').hexdigest()
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
assert sha(P/'crow/original.bin')=='c99aa8d952069716ba8293067a8c5f3ced4f2e28cb61834e74e653157b106df2'
assert sha(P/'crow/reference.jpg')=='bfd303808033e66dc32e80f54f762cf52cee21da64d6f063af434f9df3611804'
assert json.loads((P/'crow/metadata.json').read_text())['query']['pages'][0]['imageinfo'][0]['extmetadata']['LicenseShortName']['value']=='CC0'
rgb=np.asarray(Image.open(P/'crow/reference.jpg').convert('RGB'));assert rgb.shape[:2]==(800,800)
mask=np.zeros((800,800),np.uint8);cv2.fillPoly(mask,[np.array([[18,551],[40,534],[78,510],[128,481],[163,460],[185,440],[207,414],[242,396],[278,376],[314,353],[353,334],[391,303],[432,277],[465,258],[482,237],[494,209],[509,188],[528,170],[551,158],[577,153],[606,156],[635,170],[650,181],[677,191],[702,205],[720,219],[710,226],[675,221],[643,222],[627,232],[615,252],[604,286],[603,314],[592,349],[579,386],[561,424],[536,451],[506,474],[480,484],[459,503],[453,535],[448,559],[452,582],[467,607],[482,629],[503,647],[536,660],[556,674],[546,682],[520,670],[503,670],[527,692],[516,700],[487,679],[473,664],[456,659],[442,643],[434,625],[417,603],[411,584],[416,557],[422,532],[409,515],[391,521],[374,535],[369,557],[374,578],[391,601],[406,621],[420,627],[434,640],[428,651],[411,647],[399,635],[384,624],[367,604],[352,583],[343,566],[338,543],[337,528],[313,523],[282,509],[247,509],[212,514],[183,518],[145,532],[112,541],[72,553],[38,561]],np.int32)],255)
a=mask>0;ys,xs=np.where(a);crop=rgb[ys.min():ys.max()+1,xs.min():xs.max()+1].copy();aa=a[ys.min():ys.max()+1,xs.min():xs.max()+1];crop[~aa]=128
h,w=aa.shape;side=int(np.ceil(max(h,w)/.85));canvas=np.full((side,side,3),128,np.uint8);canvas[(side-h)//2:(side-h)//2+h,(side-w)//2:(side-w)//2+w]=crop
Image.fromarray(mask).save(E/'crow-mask.png');image=Image.fromarray(canvas).resize((512,512),Image.Resampling.LANCZOS);image.save(E/'crow-input.png')
# Pixel geometry derived from the reviewed manual contour. Hash PNG bytes separately (encoder differences allowed).
report={'status':'input_ready','source_sha256':sha(P/'crow/original.bin'),'reference_sha256':sha(P/'crow/reference.jpg'),'input_sha256':sha(E/'crow-input.png'),'mask_sha256':sha(E/'crow-mask.png'),'manual_contour':True,'limits':'toe edge approximate, no claim of rigging or game readiness'}
dump(E/'report.json',report)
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

try:
 with torch.inference_mode():
  t=time.monotonic();codes=m([image],device='cpu');assert torch.isfinite(codes).all()
  n=96;rad=float(m.renderer.cfg.radius);axis=torch.linspace(-rad,rad,n);grid=torch.cartesian_prod(axis,axis,axis)
  dens=m.renderer.query_triplane(m.decoder,grid,codes[0])['density_act'].reshape(n,n,n).cpu().numpy();assert np.isfinite(dens).all() and dens.min()<25<dens.max()
  v,f,_,_=marching_cubes(dens,25.,spacing=(2*rad/(n-1),)*3,allow_degenerate=False);v-=rad;raw=trimesh.Trimesh(vertices=v,faces=f,process=True)
  def write(o,name):
   if o.volume<0:o.invert()
   col=m.renderer.query_triplane(m.decoder,torch.tensor(o.vertices.copy(),dtype=torch.float32),codes[0])['color'].cpu().numpy();assert np.isfinite(col).all()
   o.visual.vertex_colors=np.column_stack([np.clip(col,0,1)*255,np.ones(len(col))*255]).astype(np.uint8)
   p=E/(name+'.glb');p.write_bytes(o.export(file_type='glb'));re=trimesh.load(p,force='mesh',process=False);_,counts=np.unique(re.edges_sorted,axis=0,return_counts=True)
   assert len(re.faces)==len(o.faces) and np.isfinite(re.vertices).all() and re.area_faces.min()>1e-12
   return {'triangles':len(re.faces),'vertices':len(re.vertices),'watertight':bool(re.is_watertight),'winding':bool(re.is_winding_consistent),'boundary_edges':int((counts==1).sum()),'nonmanifold_edges':int((counts>2).sum()),'components':len(re.split(only_watertight=False)),'sha256':sha(p),'bytes':p.stat().st_size}
  report['raw']=write(raw,'crow-raw')
  parts=raw.split(only_watertight=False);body=max(parts,key=lambda x:len(x.faces));assert body.is_watertight
  # VTK topology-preserving decimation, unlike previously nonmanifold QEM. Stop if exact budget cannot be met.
  import vtk
  from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
  pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(body.vertices),deep=True))
  cells=vtk.vtkCellArray();cells.SetCells(len(body.faces),numpy_to_vtkIdTypeArray(np.c_[np.full(len(body.faces),3),body.faces].astype(np.int64).ravel(),deep=True))
  data=vtk.vtkPolyData();data.SetPoints(pts);data.SetPolys(cells)
  dec=vtk.vtkDecimatePro();dec.SetInputData(data);dec.PreserveTopologyOn();dec.SplittingOff();dec.BoundaryVertexDeletionOff();dec.SetTargetReduction(max(0.,1-500/len(body.faces)));dec.Update()
  o=dec.GetOutput();vv=vtk_to_numpy(o.GetPoints().GetData()).copy();ff=vtk_to_numpy(o.GetPolys().GetData()).reshape(-1,4)[:,1:].copy();light=trimesh.Trimesh(vv,ff,process=True)
  report['light']=write(light,'crow-light');report['seconds']=time.monotonic()-t;dump(E/'report.json',report)
  assert report['light']['triangles']<=500 and report['light']['watertight'] and report['light']['winding'] and report['light']['components']==1 and report['light']['nonmanifold_edges']==0 and report['light']['boundary_edges']==0,'light topology/budget gate'
  report['status']='generated_pending_visual_review'
except Exception as exc:
 report['status']='failed';report['error']=str(exc);(E/'error.txt').write_text(traceback.format_exc());raise
finally:dump(E/'report.json',report)
