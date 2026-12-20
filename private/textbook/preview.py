from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
import re
pr=Path(__file__).resolve().parents[1]
class Preview(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  route=unquote(self.path)
  if route in ['/','/one','/two']:
   self.path={'/':'/午间日语-教材版.html','/one':'/午间日语-初级1-离线版.html','/two':'/午间日语-初级2-离线版.html'}[route]
  elif not re.fullmatch(r'/(?:vol[12]/(?:pages|sound)|nanami|cd|spoken)/[a-z0-9-]+\.(?:webp|mp3)',route):
   self.send_error(404);return
  super().do_GET()
 def do_HEAD(self):self.send_error(405)
if __name__=='__main__':
 from functools import partial
 ThreadingHTTPServer(('127.0.0.1',8577),partial(Preview,directory=str(pr))).serve_forever()
