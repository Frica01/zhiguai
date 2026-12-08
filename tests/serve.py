from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
root=Path(__file__).resolve().parent.parent/'docs'
class Handler(SimpleHTTPRequestHandler):
 def translate_path(self,path):
  p=unquote(urlsplit(path).path)
  if p=='/zhiguai': return str(root)
  if not p.startswith('/zhiguai/'): return str(root/'__not_found__')
  return super().translate_path(p[len('/zhiguai'):])
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(root),**kwargs)
ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
