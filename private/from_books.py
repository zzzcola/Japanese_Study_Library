from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from urllib.request import urlopen
import re,json,unicodedata,html,sys,asyncio,collections
here=Path(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'tools'))
from voice import key,synthesize
from reader_pack import spoken
def text_frames(p,n):
 with ZipFile(p) as z:
  xml=ET.fromstring(z.read(f'ppt/slides/slide{n}.xml'))
  return [[(''.join(i.text or '' for i in node.iter() if i.tag.endswith('}t'))) for node in e.iter() if node.tag.endswith('}p')] for e in xml.iter() if e.tag.endswith('}txBody')]
def turns(body):
 seq=[]
 for x in body:
  x=re.sub(r'\s+','',x).replace('︰','：')
  if not x or re.fullmatch('[-－―ー・—…〜]+',x):continue
  m=re.match(r'^([^：:、。？！]{1,16})[：:](.*)',x)
  if m:seq.append([m[1],m[2]])
  elif seq:seq[-1][1]+=x
  else:seq.append(['会話',x])
 return seq
def get_books():
 books={}
 for v in [2300,2400]:
  local=here/f'3a-{v}.html'
  if not local.exists():local.write_bytes(urlopen(f'https://www.3anet.co.jp/np/books/{v}/').read())
  data=local.read_text('utf8')
  toc=re.search('<p class="index-list">(.*?)</p>',data,re.S)[1]
  for line in re.split(r'<br\s*/?>',html.unescape(toc)):
   t=line.strip()
   m=re.match('第([０-９0-9]+)課',t)
   if m:
    n=int(m[1])
    book=books[n]=dict(lesson=n,patterns=[],dialogue=[],title='')
    continue
   m=re.match(r'[０-９0-9]+[．.、](.+)',t)
   if m:book['patterns'].append(m[1])
   if t.startswith('会話：'):book['title']=t[3:]
 assert len(books)==50
 for n,b in books.items():
  p=next((here/'handouts').rglob('第%d课-3回目.pptx'%n))
  frames=text_frames(p,3)
  main=max(frames,key=lambda a:len(''.join(a)))
  for role,txt in turns(main):
   for jp in re.split(r'(?<=[。！？?!])(?=[^」』）])',txt):
    if not re.search('[ぁ-ヿ一-龥a-zA-Z0-9０-９]',jp):continue
    b['dialogue'].append([role,jp])
  if not b['title'] or not b['patterns'] or not b['dialogue']:print('Check',n,b['title'],len(b['patterns']),len(b['dialogue']))
 print('patterns:',sum(len(b['patterns']) for b in books.values()),'dialogue:',sum(len(b['dialogue']) for b in books.values()))
 return books
def reading(s):
 t=spoken(s).replace('　','')
 t=re.sub(r'[‐―─－—-]{3,}','',t)
 t=re.sub(r'^[。、，…・]+','',t)
 return t
if __name__=='__main__':
 books=get_books()
 (here/'book_text.json').write_text(json.dumps(books,ensure_ascii=False,indent=1),'utf8')
 phrases=[reading(s) for b in books.values() for s in [*b['patterns'],*[j for _,j in b['dialogue']]]]
 print(len(set(phrases)),'distinct',flush=True)
 if 'audio' in sys.argv:asyncio.run(synthesize(phrases,here/'nanami'))
