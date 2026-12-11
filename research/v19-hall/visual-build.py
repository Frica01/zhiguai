import pathlib,hashlib,json,shutil
E=pathlib.Path('evidence');E.mkdir(exist_ok=True)
src=pathlib.Path('_verified/Y.html');s=src.read_text()
sha=lambda s:hashlib.sha256(s.encode()).hexdigest()
assert sha(s)=='c5a019eba62183618fd20dfc67cd3bfc78fc0ce30c25b2dbdd10acbccd34a7ba'
changes=[]
def patch(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1);changes.append((a,b))
patch("const timber=wood.clone('hall old timber'),plaster=wall.clone('hall worn plaster'),tile=roof.clone('hall gray tile'),stone=rock.clone('hall stone'),lacquer=mat('hall aged black lacquer','#392a25'),gold=mat('hall faded gold','#a18a60');", """const timber=mat('hall old timber','#805d48'),plaster=mat('hall worn plaster','#9c9078'),tile=mat('hall gray tile','#3d4950'),stone=mat('hall stone','#72797a'),lacquer=mat('hall aged black lacquer','#523b30'),gold=mat('hall faded gold','#a18a60');
 // Reuse the exact original texture objects. No deep clone of canvas-backed DynamicTexture.
 timber.diffuseTexture=wood.diffuseTexture;plaster.diffuseTexture=wall.diffuseTexture;stone.diffuseTexture=rock.diffuseTexture;""")
patch("timber.emissiveColor=C('#291b12');plaster.emissiveColor=C('#29231c');lacquer.emissiveColor=C('#281810');gold.emissiveColor=C('#44331c');", """timber.emissiveColor=C('#422d1e');plaster.emissiveColor=C('#403a2c');stone.emissiveColor=C('#293134');tile.emissiveColor=C('#1e252a');lacquer.emissiveColor=C('#39251a');gold.emissiveColor=C('#44331c');""")
patch("observed,obstacles:obstacles.map(b=>({...b})),","observed,materials:[{name:timber.name,shared:timber.diffuseTexture===wood.diffuseTexture,ready:timber.diffuseTexture.isReady()},{name:plaster.name,shared:plaster.diffuseTexture===wall.diffuseTexture,ready:plaster.diffuseTexture.isReady()},{name:stone.name,shared:stone.diffuseTexture===rock.diffuseTexture,ready:stone.diffuseTexture.isReady()}],obstacles:obstacles.map(b=>({...b})),")
rev=s
for a,b in reversed(changes):
 assert rev.count(b)==1
 rev=rev.replace(b,a,1)
assert sha(rev)==sha(src.read_text())
shutil.copyfile(src,E/'Y.html');(E/'Z.html').write_text(s)
(E/'visual-build.json').write_text(json.dumps({'baseline':sha(rev),'candidate':sha(s),'scope':'material binding and local bounded emissive only; existing geometry and interaction byte-preserved','reversible':True},indent=2))
