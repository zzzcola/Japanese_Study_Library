from from_books import *
from reader_pack import uri
from collections import defaultdict
from pathlib import Path
import base64
def parallel(n):
 p=next((here/'handouts').rglob('第%d课-3回目.pptx'%n))
 main=turns(max(text_frames(p,3),key=lambda r:len(''.join(r))))
 for i in range(4,9):
  f=text_frames(p,i)
  if '会話練習' not in ''.join(sum(f,[])):continue
  content=next((r for r in f if len(''.join(r))>65),None)
  if not content:continue
  cn=turns([s.lstrip('… 　') for s in content])
  if n==31 and len(cn)==11: cn.insert(9,('',''))
  if len(cn)!=len(main):
   print('No auto match',n,len(cn),len(main))
   return []
  return [s for r,s in cn]
 return []
def make(audio=True):
 books=json.loads((here/'book_text.json').read_text('utf8'))
 shot=json.loads((here/'reader12.book.json').read_text('utf8'))['books'][0]
 clips={}
 def add(s):
  t=reading(s)
  k=key(t)
  if audio and k not in clips:clips[k]=uri((here/'nanami'/(k+'.mp3')).read_bytes(),'audio/mpeg')
  return k
 out=[]
 for n,b in books.items():
  n=int(n)
  cn=parallel(n)
  book={'lesson':n,'title':b['title'],'patterns':[],'dialogue':[],'lines':[],'pages':[],'questions':[]}
  for index,jp in enumerate(b['patterns'],1):
   book['patterns'].append(dict(group=index,jp=jp,sound=add(jp)))
  p=next((here/'handouts').rglob('第%d课-3回目.pptx'%n))
  for index,(role,txt) in enumerate(turns(max(text_frames(p,3),key=lambda r:len(''.join(r)))),1):
   sentences=[t for t in re.split(r'(?<=[。！？?!])(?=[^」』）])',txt) if re.search('[ぁ-ヿ一-龥a-zA-Z0-9０-９]',t)]
   for j,t in enumerate(sentences):
    book['dialogue'].append(dict(group=index,role=role,jp=t,cn=cn[index-1] if cn and j==len(sentences)-1 else '',sound=add(t)))
  if n==12:
   book['lines']=shot['lines']
   book['pages']=shot['pages']
   for row in book['lines']:
    k=key(spoken(row['jp']))
    clips[k]=row.pop('clip')
    row['sound']=k
  out.append(book)
 print('Lessons',len(out),'dialogue',sum(len(b['dialogue']) for b in out),'translations',sum(bool(row['cn']) for b in out for row in b['dialogue']))
 if not audio:return
 pack={'version':1,'books':out,'clips':clips}
 target=here/'初级1-2-个人资料.book.json'
 raw=json.dumps(pack,ensure_ascii=False,separators=(',',':'))
 target.write_text(raw,encoding='utf8')
 print('Private pack',len(clips),target.stat().st_size)
 html=(root/'午间日语.html').read_text('utf8')
 html=html.replace('const EMBEDDED_BOOK=null','const EMBEDDED_BOOK='+raw.replace('<',r'\u003c'))
 assert 'const EMBEDDED_BOOK={' in html
 (here/'午间日语-两册自用版.html').write_text(html,'utf8')
if __name__=='__main__':make('check' not in sys.argv)
