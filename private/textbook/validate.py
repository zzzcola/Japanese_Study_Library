from make import *
import concurrent.futures,subprocess,imageio_ffmpeg
from PIL import Image
audio=[p for k,p in assets.items() if not k.startswith('p')]
decoder=imageio_ffmpeg.get_ffmpeg_exe()
def checkfile(p):
 runner=subprocess.run([decoder,'-nostdin','-v','error','-xerror','-i',str(p),'-f','null','-'],stderr=subprocess.PIPE)
 assert runner.returncode==0,(str(p),runner.stderr)
with concurrent.futures.ThreadPoolExecutor(5) as t:list(t.map(checkfile,audio))
print('audio ok',len(audio),flush=True)
for k,path in assets.items():
 if k.startswith('p'):
  with Image.open(path) as im:
   im.load()
   assert im.width==1370 and im.height>1200
assert len(out)==50
for n,b in out.items():
 assert len(b['ckeys'])==3
 assert sorted(set(x['side'] for x in b['bkeys']))==[0,1]
 assert b['keys'][0]['side']==0
 assert all(x['answers'] for k in ['keys','ckeys','bkeys'] for x in b[k])
 assert all(f"cd{b['v']}-{t}" in assets for t in b['tracks'])
 assert len({x['group'] for x in b['examples']})>=5
 for g in answer_groups(b):
  assert len(g['answers'])==len(g['audio'])
  for turns in g['audio']:assert turns and all(k in assets for k in turns)
 roles={x['role']:x['voice'] for x in b['dialogue']}
 assert len(set(roles.values()))==len(roles)
 assert all(roles[x['role']]==x['voice'] for x in b['dialogue'])
assert sum(len(g['audio']) for x in out.values() for g in answer_groups(x))==3731
print('checks passed')
