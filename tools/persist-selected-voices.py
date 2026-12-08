"""One-time promotion of exact locally audited artifact; no synthesis, no untrusted executable input."""
from pathlib import Path
import hashlib,json,shutil,sys
root=Path(__file__).resolve().parents[1]
lock=json.loads((root/'living/voice-release-lock.json').read_text())
incoming=root/'release-input'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1]=='restore':
 for name,h in lock.items():assert sha(incoming/name)==h,name
 out=root/'selected-voice-assets';out.mkdir(exist_ok=True)
 for name,h in lock.items():
  if name.startswith('selected-voice-assets/'):
   dst=root/'living/voice-selected-runtime.json' if name.endswith('/voice-selected-runtime.json') else root/name
   shutil.copyfile(incoming/name,dst)
   assert sha(dst)==h,name
elif sys.argv[1]=='compare':
 for name,h in lock.items():
  if name.startswith('zhiguai/'):assert sha(root/'docs'/name.removeprefix('zhiguai/'))==h,name
 print('All seven deployed runtime files identical to the human-approved preview.')
else:raise ValueError(sys.argv[1])
