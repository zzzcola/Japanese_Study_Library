"""Deterministic voice assignments and reusable audio for both books."""
from pathlib import Path
import hashlib,asyncio,json,sys,re,unicodedata
pr=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(pr/'vol1'))
import speech,edge_tts
from voice import key
folder=pr/'spoken'
profiles={'N':('Nanami',0,0),'K':('Keita',0,0),'F':('Nanami',-19,-7),'M':('Keita',-16,-8),'Y':('Nanami',20,6),'T':('Keita',15,5)}
# One voice per speaker in the same scene. Keep recurring characters consistent.
preferred={'ミラー':'K','管理人':'M','山田':'M','山田一郎':'M','山田友子':'F','佐藤':'N','木村':'F',
'マリア':'N','マリア・サントス':'N','ジョゼ・サントス':'T','サントス':'T','ワン':'K','カリナ':'N',
'小川':'M','鈴木':'T','タワポン':'K','ワット':'M','シュミット':'K','イー':'N','クララ':'N',
'松本良子':'N','松本':'F','駅員':'M','男の人':'K','女の人':'N','医者':'K','小林':'M','カリオ':'K',
'運転手':'M','不動産屋':'M','お茶の先生':'F','中村課長':'M','林':'N','渡辺':'Y','小川よね':'F',
'学長':'M','皆':'Y','司会者':'F','大学職員':'T','店の人':'N','先生':'M','ガイド':'K','店員Ａ':'F','店員Ｂ':'K'}
def cast(lines):
 roles=list(dict.fromkeys(x['role'] for x in lines))
 result={}
 for r in sorted(roles,key=lambda r:r not in preferred):
  p='F' if r=='松本良子' and 'マリア' in roles else preferred.get(r,'N')
  result[r]=next(v for v in dict.fromkeys(p+'NKMFTY') if v not in result.values())
 return result
def example_roles(lines):
 # A leading ellipsis marks the reply. Extra sentences belong to the same turn.
 p='K'
 for i,s in enumerate(lines):
  if s.startswith('…'):p='N'
  elif i and p=='N' and (lines[i-1] in {'……どんなうちですか。','……何を見ましたか。','……辞書を見ましたか。','……どんなロボットですか。','……何かあったんですか。','……どうしたんですか。','……ベッドはどうしたんですか。','……何時ごろ帰りますか。','いつ帰りますか。','いつですか。'} or s in {'3か月だけですか。','じゃ、またあとで来ます。','ちょっと手伝って。','壁に花や動物の絵がかいてあるんです。','なければ、これで終わりましょう。'} or (lines[0].startswith(('パワー電気は何日','ちょっと飲みに行きませんか。')) and i==3) or (lines[0]=='ちょっと切符を拝見します。' and i==2)):p='K'
  elif i and p=='N' and i+1<len(lines) and lines[i+1].startswith('…'):p='K'
  yield p
def questions(wd,pattern='keys'):
 d={}
 for f in sorted(wd.glob(pattern+'*.txt')):
  for line in f.read_text('utf8').splitlines():
   if not line:continue
   if line.startswith('#'):
    n=int(line[1:]);assert n not in d
    d[n]=[];p=0
   elif line=='+':p+=1
   else:
    label,*ans=line.split('|')
    assert ans and all(ans),(n,line)
    d[n].append(dict(label=label.strip('*'),free=label.startswith('*'),answers=ans,side=p))
 return d
words={'真棒！':'すごいですね！','加油！':'がんばってください！','祝你顺利！':'うまくいきますように！','一起加油！':'いっしょにがんばりましょう！',
'○':'まる','①':'いちばん','②':'にばん','③':'さんばん','へ':'え','は':'わ','を':'お','何':'なに','何時':'なんじ','何人':'なんにん','何枚':'なんまい','何台':'なんだい','何階':'なんがい','間':'あいだ','隣（右）':'となり、みぎ','に（から）':'に、または、から','食べない（飲まない）':'食べない、または、飲まない','寝':'ね','古':'ふる','怖':'こわ','何日':'なんにち','何月':'なんがつ','何時間':'なんじかん','何歳':'なんさい','何番':'なんばん','何曜日':'なんようび'}
words.update(zip('abcdef','エー ビー シー ディー イー エフ'.split()))
def normalize(s,label):
 s=re.sub(r'（(?:夫妻|[0-9]|示例|开放题|承接|例|[ぁ-ん]{2,})[^）]*）','',s)
 if s=='000の1234の5678です。':return 'ゼロゼロゼロのいちにさんよんのごろくななはちです。'
 if label=='听数字':
  if '-' in s:return 'の'.join('、'.join('ゼロ いち に さん よん ご ろく なな はち きゅう'.split()[int(q)] for q in x) for x in s.split('-'))+'。'
  s=re.sub(r'(\d+):(\d+)',lambda m:m[1]+'時'+('' if m[2]=='00' else m[2]+'分'),s)
  if '〜' in s:s=s.replace('〜','から')+'まで'
 s=s.replace('〇〇','まるまる').replace('モナ・リザ','モナリザ').replace('（し）','し')
 s=re.sub(r'(?<=\d),(?=\d)','',s)
 s=re.sub(r'(?<!\d)4人','よにん',s)
 def atom(w):
  if w=='×':return '何も入れません' if '助词' in label else 'ばつ'
  if re.match('[a-f] ',w):return words[w[0]]+'、'+w[2:]
  return words.get(w.lower(),w)
 s='。'.join(atom(w.strip()).rstrip('。') for w in re.split('[／・→]',s))
 s=speech.speak(s)
 return s if s.endswith(('?','!','。')) else s+('?' if s.endswith('か') and len(s)>2 else '。')
def answer(s,label,pattern):
 if pattern in ('bkeys','ckeys') or label in ('补全会话','改为礼貌体','会话填空','烦恼与建议'):
  s=re.sub(r'(?<=か。)(?=はい、|いいえ、)','／ ',s)
  turns=re.split(r'\s*／\s+',s)
  if len(turns)>1:
   return [('K' if i%2==0 else 'N',normalize(t,label)) for i,t in enumerate(turns)]
 return [('N',normalize(s,label))]
def dialogue(line):
 return re.sub('か。$','か？',line['jp'].replace('　','').replace(' ','').replace('[','').replace(']',''))
jobs={}
cache={x.stem:x for path in (pr/'nanami',pr/'vol1/sound',pr/'vol2/sound') for x in path.glob('*.mp3')}
def clip(p,s):
 assert s.strip('。 '),s
 if p=='N' and key(s) in cache:return cache[key(s)]
 name=hashlib.sha256((str(profiles[p])+s).encode()).hexdigest()[:24]
 path=folder/(name+'.mp3')
 jobs[path]=(p,s)
 return path
def plan():
 for b in json.load(next(pr.glob('初级1-2*.book.json')).open(encoding='utf8'))['books']:
  roles=cast(b['dialogue'])
  for row in b['dialogue']:
   p=roles[row['role']]
   if p!='N':clip(p,dialogue(row))
 for v in (1,2):
  wd=speech.wd=pr/f'vol{v}'
  for groups in speech.examples().values():
   for lines in groups:
    for p,s in zip(example_roles(lines),lines):clip(p,speech.speak(s))
  for pattern in ('bkeys','ckeys','keys','reviews'):
   for groups in questions(wd,pattern).values():
    for g in groups:
     for s in g['answers']:
      for p,t in answer(s,g['label'],pattern):clip(p,t)
async def generate(workers):
 folder.mkdir(exist_ok=True)
 pending=[(f,v) for f,v in jobs.items() if not f.exists() or f.stat().st_size<900]
 print('planned',len(jobs),'pending',len(pending),flush=True)
 total=len(pending);failed=[];it=iter(pending);done=0
 async def worker():
  nonlocal done
  for f,(p,s) in it:
   voice,hz,rate=profiles[p]
   tmp=f.with_suffix('.part')
   for attempt in range(5):
    try:
     await asyncio.wait_for(edge_tts.Communicate(s,'ja-JP-'+voice+'Neural',pitch=f'{hz:+d}Hz',rate=f'{rate:+d}%').save(str(tmp)),timeout=30)
     if tmp.stat().st_size<900:raise ValueError('short')
     tmp.replace(f);break
    except Exception as err:
     if attempt==4:
      failed.append(f);print('failed',s,type(err).__name__,flush=True)
     else:await asyncio.sleep(2**attempt)
   done+=1
   if done%50==0:print(done,total,flush=True)
 await asyncio.gather(*(worker() for _ in range(workers)))
 print('finished',done,'failed',len(failed))
 if failed:sys.exit(1)
if __name__=='__main__':
 plan()
 asyncio.run(generate(int(sys.argv[1]) if len(sys.argv)>1 else 6))
