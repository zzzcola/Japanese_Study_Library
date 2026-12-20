from pathlib import Path
import sys,re,asyncio,unicodedata,json
wd=Path(__file__).resolve().parent
root=wd.parents[1]
sys.path.insert(0,str(root/'tools'))
from voice import synthesize,key
nums=[6,18,30,44,56,68,80,94,106,118,130,142,158,170,182,194,208,220,232,244,256,268,282,294,306]
def examples():
 d={}
 for f in sorted(wd.glob('examples*.txt')):
  for line in f.read_text('utf8').splitlines():
   if not line.strip():continue
   if line.startswith('#'):
    n=int(line[1:])
    assert n not in d
    d[n]=[]
   else:d[n].append(line.split('|'))
 return d
def speak(s):
 t=unicodedata.normalize('NFKC',s).replace('...','').replace(' ','')
 t=re.sub(r'[\[\]「」]','',t).replace('何で東京','なんで東京').replace('あの方','あのかた').replace('18,600','18600').replace('何の','なんの')
 return re.sub('か。$','か？',t)
if __name__=='__main__':
 groups=examples()
 phrases=[speak(s) for i,gs in groups.items() for g in gs for s in g]
 print(len(groups),len(phrases),flush=True)
 asyncio.run(synthesize(phrases,wd/'sound'))
