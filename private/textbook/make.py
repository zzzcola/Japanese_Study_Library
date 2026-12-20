from pathlib import Path
import os,sys,json,re,base64,zipfile,shutil,html,unicodedata
home=Path(__file__).resolve().parent
pr=home.parent
root=pr.parent
sys.path.insert(0,str(pr/'vol1'))
import speech
from kana import annotate
def read(p):return p.read_text(encoding='utf8')
def load(p):return json.loads(read(p))
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def uri(f):
 ext=f.suffix
 typ={'.mp3':'audio/mpeg','.webp':'image/webp','.svg':'image/svg+xml'}[ext]
 return 'data:'+typ+';base64,'+base64.b64encode(f.read_bytes()).decode()
course=load(root/'content'/'links.json')
old=load(next(pr.glob('初级1-2*.book.json')))
titles=json.loads(read(root/'site'/'course.js').split('=',1)[1].strip()[:-1])
starts=speech.nums+[2,14,26,38,50,64,76,88,100,112,128,140,152,164,176,190,202,214,226,238,252,264,276,288,300]
assets={}
out={}
def asset(name,path):
 assert path.exists() and path.stat().st_size>500,path
 assets[name]=path
 return name
import voices
def audio_ref(path):
 return asset('s'+path.stem,path)
def questions(wd,pattern='keys'):
 d=voices.questions(wd,pattern)
 for groups in d.values():
  for g in groups:
   g['audio']=[[audio_ref(voices.clip(p,t)) for p,t in voices.answer(a,g['label'],pattern)] for a in g['answers']]
 return d
def answer_groups(x):
 return x['bkeys']+x['ckeys']+x['keys']+[g for gs in x['reviews'].values() for g in gs]
for v in [1,2]:
 wd=pr/f'vol{v}'
 speech.wd=wd
 groups=speech.examples()
 qs=questions(wd);bs=questions(wd,'bkeys');cs=questions(wd,'ckeys')
 reviews=questions(wd,'reviews')
 for n in range(v*25-24,v*25+1):
  b=old['books'][n-1]
  start=starts[n-1]
  item=dict(n=n,v=v,start=start,end=start+(9 if n==19 else 11),title=b['title'].replace('　',''),theme=titles[str(n)]['title'],videos=course[str(n)]['video'],tracks=course[str(n)]['tracks'],examples=[],patterns=[],dialogue=[],keys=qs[n],bkeys=bs.get(n,[]))
  item['ckeys']=cs[n]
  item['reviews']={p:gs for p,gs in reviews.items() if start+21<=p< (starts[n]+21 if n%25 else 372)}
  for g in cs[n]:
   g['side']=2
   g['free']=True
  for g in item['bkeys']:g['free']=True
  for (lesson,group),breakpoint in {(5,4):6,(12,5):2,(14,5):2,(18,5):3,(20,4):7,(21,4):3,(26,5):1,(27,5):1,(30,5):2,(31,5):2,(33,6):0,(43,5):0,(46,5):0,(49,5):1}.items():
   if n==lesson:
    item['keys'][group-1]['second']=1
    item['keys'][group-1]['split']=breakpoint
  for i,g in enumerate(groups[n],1):
   for t,profile in zip(g,voices.example_roles(g)):
    path=voices.clip(profile,speech.speak(t))
    jp=annotate(t)
    cn=''
    if n==12:
     entry=b['lines'][len(item['examples'])]
     jp=entry['jp'];cn=entry['cn']
    item['examples'].append(dict(group=i,jp=jp,cn=cn,voice=profile,a=audio_ref(path)))
  roles=voices.cast(b['dialogue'])
  for part in ['patterns','dialogue']:
   for line in b[part]:
    profile=roles[line['role']] if part=='dialogue' else 'N'
    path=pr/'nanami'/(line['sound']+'.mp3') if profile=='N' else voices.clip(profile,voices.dialogue(line))
    item[part].append(dict(group=line['group'],role=line.get('role',''),jp=line['jp'],cn=line.get('cn',''),voice=profile,a=audio_ref(path)))
  for t in item['tracks']:asset(f'cd{v}-{t}',pr/'cd'/f'{v}-{t}.mp3')
  assert item['keys'][-1]['side']==1 and item['examples'] and item['dialogue']
  out[n]=item
 for i in range(1,372):asset(f'p{v}-{i}',wd/'pages'/f'{i}.webp')
for part in ['examples','keys','bkeys','ckeys','patterns','dialogue']:
 print(part,sum(len(x[part]) for x in out.values()),sum(len(y.get('answers',[])) for x in out.values() for y in x[part]))
print(len(assets),'assets')
def shell():
 return read(home/'layout.html').replace('/*CSS*/',read(root/'site/style.css')+'\n'+read(home/'style.css')).replace('/*JS*/',read(home/'reader.js')).replace('LOGO_SVG',uri(root/'site/icon.svg')).replace('SHOP_SVG',uri(root/'site/shop.svg'))
def render(name,selection,inline,rootdir):
 data={n:out[n] for n in selection}
 def selected(k):
  if k.startswith('p'):return int(k[1]) in vols
  return k in used
 vols={x['v'] for x in data.values()}
 used={y['a'] for x in data.values() for part in ['examples','patterns','dialogue'] for y in x[part]}
 used.update(f"cd{x['v']}-{t}" for x in data.values() for t in x['tracks'])
 used.update(k for x in data.values() for g in answer_groups(x) for turns in g['audio'] for k in turns)
 files={k:f for k,f in assets.items() if selected(k)}
 base=shell()
 if inline:
  refs={k:uri(f) for k,f in files.items()}
 else:
  refs={k:os.path.relpath(f,rootdir).replace(os.sep,'/') for k,f in files.items()}
 assert all(refs[k] for k in used)
 base=base.replace('/*DATA*/',f'const lessons={dump(data)},files={dump(refs)};')
 f=rootdir/name
 f.write_text(base,encoding='utf8')
 print(f.name,f.stat().st_size)
if __name__=='__main__':
 render('午间日语-教材版.html',range(1,51),False,pr)
 if 'fast' not in sys.argv:
  for i in (1,2):
   render(f'午间日语-初级{i}-离线版.html',range(25*i-24,25*i+1),True,pr)
