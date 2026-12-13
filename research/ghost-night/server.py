from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import functools,hashlib,sys,os
class Handler(SimpleHTTPRequestHandler):
 def end_headers(self):
  self.send_header('Cache-Control','no-store, max-age=0')
  super().end_headers()
 def do_GET(self):
  # A plain static origin must serve the exact current bytes; prevent an old
  # Last-Modified conditional 304 from masking a same-size worker replacement.
  if 'If-Modified-Since' in self.headers:del self.headers['If-Modified-Since']
  if self.path.split('?')[0].endswith('/sw.js'):
   with open(self.translate_path(self.path),'rb') as f: print('SW GET',self.path,hashlib.sha256(f.read()).hexdigest(),flush=True)
  super().do_GET()
ThreadingHTTPServer(('127.0.0.1',8769),functools.partial(Handler,directory='evidence')).serve_forever()
