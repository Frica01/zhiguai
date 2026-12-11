import pathlib,json,hashlib
D=pathlib.Path('evidence');D.mkdir(exist_ok=True)
A=pathlib.Path('_lod');L=(A/'L.html').read_text();sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(L)=='1e4f81a6e9ec565f5c06f46f0e8df0aa65688d51ba2106c643df4e05ab268f51'
r=json.loads((A/'report.json').read_text());assert not r['errors'] and len(r['rows'])==4 and all(x['p']['triangles']==172330 for x in r['rows'])
anchor='const batches=new Map();'
patch="""// Remove only degenerate sphere-pole indices from the 15 original static burial mounds.
// Retain source vertices, normals, UV, transforms and collision proxies unchanged.
const moundBudget=[];
for(const m of staticMeshes.filter(q=>q.name==='low burial mound')){
 const p=m.getVerticesData(B.VertexBuffer.PositionKind),ix=m.getIndices(),out=[];let zero=0,tiny=0,maxCrossSq=0;
 if(m.subMeshes.length!==1)throw Error('mound submesh scope');
 for(let i=0;i<ix.length;i+=3){
  const a=ix[i]*3,b=ix[i+1]*3,c=ix[i+2]*3,ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2];
  const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,cross=x*x+y*y+z*z;
  if(cross<1e-24){if(cross===0)zero++;else tiny++;maxCrossSq=Math.max(maxCrossSq,cross);}else out.push(ix[i],ix[i+1],ix[i+2]);
 }
 const before=ix.length/3,after=out.length/3;const normals=m.getVerticesData(B.VertexBuffer.NormalKind),uv=m.getVerticesData(B.VertexBuffer.UVKind);
 const positionsCopy=Array.from(p),normalsCopy=Array.from(normals),uvCopy=Array.from(uv);
 m.setIndices(out,m.getTotalVertices(),false);
 if(m.getTotalIndices()/3!==after||m.getTotalVertices()*3!==positionsCopy.length||!positionsCopy.every((v,i)=>v===m.getVerticesData(B.VertexBuffer.PositionKind)[i])||!normalsCopy.every((v,i)=>v===m.getVerticesData(B.VertexBuffer.NormalKind)[i])||!uvCopy.every((v,i)=>v===m.getVerticesData(B.VertexBuffer.UVKind)[i]))throw Error('mound vertex buffer changed');
 moundBudget.push({position:m.position.asArray(),scaling:m.scaling.asArray(),before,after,zero,tiny,maxCrossSq});
}
if(moundBudget.length!==15||moundBudget.reduce((s,q)=>s+q.zero+q.tiny,0)<330)throw Error('insufficient exact/near-zero mound triangles');
"""
assert L.count(anchor)==1
G=L.replace(anchor,patch+anchor,1)
a='window.qa={paperSet:';b='window.qa={moundBudget:()=>moundBudget.map(q=>({...q})),paperSet:'
assert G.count(a)==1;G=G.replace(a,b,1)
assert G.replace(b,a,1).replace(patch+anchor,anchor,1)==L
(D/'G.html').write_text(G);(D/'L.html').write_text(L)
(D/'build.json').write_text(json.dumps({'L':sha(L),'G':sha(G),'reversible':True,'scope':'only burial mound degenerate index triangles; no buffer, material, transform or collision change','threshold_cross_squared':1e-24},indent=2))
