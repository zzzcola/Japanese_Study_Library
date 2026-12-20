"""Build encrypted Pages resources. Keep the personal bookmark outside Pages."""
import os,sys,base64,secrets,json,hashlib,shutil
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
pr=Path(__file__).resolve().parents[1]
here=pr/'textbook'
web=Path(sys.argv[1]).resolve()/'study'
lib=Path(sys.argv[2]).resolve()
assert web.parent!=lib and (lib/'.git').is_dir()
web.mkdir(exist_ok=True)
secret=pr/'access.key'
if not secret.exists():secret.write_bytes(AESGCM.generate_key(bit_length=256))
key=secret.read_bytes()
code=base64.urlsafe_b64encode(key).decode().rstrip('=')
cipher=AESGCM(key)
refs={}
def seal(folder,data):
 d=web/folder
 d.mkdir(exist_ok=True)
 name=folder+'/'+hashlib.sha256(data).hexdigest()[:32]+'.bin'
 f=web/name
 if f.exists():
  raw=f.read_bytes()
  assert cipher.decrypt(raw[:12],raw[12:],name.encode())==data
 else:
  iv=secrets.token_bytes(12)
  f.write_bytes(iv+cipher.encrypt(iv,data,name.encode()))
 return name
def pack(folder,rows,limit):
 chunk=bytearray()
 pending={}
 def flush():
  if not pending:return
  name=seal(folder,bytes(chunk))
  for k,(pos,size) in pending.items():refs[k]=[name,pos,size]
  pending.clear();chunk.clear()
 for k,f in rows:
  if k in refs or k in pending:continue
  buf=f.read_bytes()
  if len(chunk)+len(buf)>limit:flush()
  pending[k]=(len(chunk),len(buf))
  chunk.extend(buf)
 flush()
for v in (1,2):
 pack(f'book{v}',[(f'p{v}-{i}',pr/f'vol{v}/pages/{i}.webp') for i in range(1,372)],1)
 pack(f'tracks{v}',[('cd'+f.stem,f) for f in sorted((pr/'cd').glob(f'{v}-*.mp3'))],1)
if 'init' in sys.argv:sys.exit()
from make import out,assets,answer_groups,shell,dump
for n,x in out.items():
 keys=[y['a'] for part in ['patterns','examples','dialogue'] for y in x[part]]
 keys.extend(k for g in answer_groups(x) for turns in g['audio'] for k in turns)
 pack('speech',[(k,assets[k]) for k in keys],530000)
assert set(assets)<=set(refs)
manifest=seal('index',dump([out,refs]).encode())
page=shell().replace('/*DATA*/','').replace('<script></script><script>',"""<script>
(async()=>{
"""+(here/'cloud.js').read_text('utf8').replace('MANIFEST',manifest)+'\n')
page=page.replace('</script></body>',"""
})().catch(()=>{
 document.body.innerHTML='<main class="gate card"><h1>午间日语</h1><p>无法打开教材。请检查网络，或从私有仓库首页重新打开个人学习链接。</p><a class="link" href="https://github.com/zzzcola/Japanese_Study_Library">前往个人教材库 ↗</a></main>'
})
</script></body>""")
page=page.replace("img-src 'self'","connect-src 'self'; img-src blob: 'self'").replace("media-src 'self'","media-src blob: 'self'").replace('<head>','<head><meta name="referrer" content="no-referrer">')
page=page.replace('</style>','.gate{max-width:440px;padding:26px;margin:12vh auto;line-height:1.8}.gate h1{font-size:22px}.gate .link{color:var(--green)}</style>')
page=page.replace('<body>',"""<body><main class="gate card" id="gate"><h1>午间日语</h1><p>正在打开个人教材…</p></main><div id="study" hidden>""").replace('<script>','</div><script>')
assert code not in page and 'lessons={' not in page
(web/'index.html').write_text(page,'utf8')
link='https://zzzcola.github.io/Japanese_Study_Web/study/#'+code
(lib/'README.md').write_text(f"""# 午间日语 · 个人教材库

## [打开教材开始学习 ↗]({link})

手机用 Safari 或 Chrome 打开上面的链接，然后收藏。链接含个人解锁信息，请勿转发、公开或截图分享。网页会按需加载书页和音频。进度保存在当前浏览器，换设备前请在「笔记与备份」中导出。

- 「练习」与「课后题」点「查看答案」后可朗读，打开「展开自动朗读」可直接听答案。练习 A 沿用原书替换表。
- 「会话」按角色分声线。「例文」标有 A / B，可整段连播或逐句点读。
- 「原书」含两册全部书页，复习页也能听答案。
- [下载两册离线版](../../releases/tag/reader) · [原书 PDF、CD 和配套课件](../../releases/tag/sources)

题目按所提供的第二版教材整理。参考答案依据题目和录音编写，未经出版社答案册逐题核对。合成音采用 Nanami、Keita 及其音高、语速变体。
""".replace('../../releases/','https://github.com/zzzcola/Japanese_Study_Library/releases/'),'utf8')
print('ready',len(refs),'resources')

