'use strict'
const $=sel=>document.querySelector(sel),e=s=>String(s??'').replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[a]))
const ids=Object.keys(lessons).map(Number),volumes=[...new Set(ids.map(n=>lessons[n].v))]
const tabs=['文型','例文','会话','练习','课后题','原书']
const key='noon-v1-books-'+volumes.join('-')
const settings=()=>({n:lessons[11]?11:ids[0],t:1,loc:{},draft:{},notes:{},marks:{},rate:1,autoRead:false,cn:false,kana:true})
const dlg=$('#dialog')
let state=settings(),selected,player=null,active=null,queue=[],tid,timeout,token=0,largeScale=1,redo=null
function restore(s){
 if(!ids.includes(s.n)||!Number.isInteger(s.t)||!tabs[s.t]||![.75,.85,1,1.15,1.25].includes(s.rate))throw Error()
 for(const k of ['draft','notes','loc','marks']){
  if(!s[k]||Object.getPrototypeOf(s[k])!==Object.prototype)throw Error()
  for(const [id,v] of Object.entries(s[k])){
   if(!/^[a-z0-9.-]+$/i.test(id))throw Error()
   if(['draft','notes'].includes(k)?typeof v!=='string':!Number.isSafeInteger(v)||v<0||v>900)throw Error()
  }
 }
 s.autoRead=s.autoRead===true
 return s
}
try{state=restore(JSON.parse(localStorage.getItem(key)))}catch{}
const L=()=>lessons[state.n],pad=i=>String(i).padStart(2,'0')
selected=L().v
function notify(t){
 const toast=$('#toast')
 ;(dlg.open?dlg:document.body).append(toast)
 toast.textContent=t;toast.hidden=false
 clearTimeout(timeout);timeout=setTimeout(()=>toast.hidden=true,3200)
}
function save(){try{localStorage.setItem(key,JSON.stringify(state))}catch{notify('当前浏览器不能保存进度，请导出备份。')}}
const btn=(cmd,title,cls='',args='')=>`<button data-cmd="${cmd}" class="${cls}" ${args}>${title}</button>`
const pressed=y=>`aria-pressed="${!!y}"`
const jp=s=>`<div class="jp" lang="ja">${e(s).replace(/(4時間|[49]時|(?:10|30|1)分|7月|1週間|[1234]人|3日(?=\{みっか)|[一-龥々]+|[24])\{([ぁ-ゖー]+)\}/g,'<ruby>$1<rt>$2</rt></ruby>')}</div>`
const icon='<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 9h4l6-5v16l-6-5H3Z"/><path d="M16 8q4 4 0 8m3-11q7 7 0 14" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" fill="none"/></svg>'
function voice(id,title,track=false){
 return btn('play',`${icon}${track?' '+e(title):''}`,track?'listen soft':'play',`aria-label="${title==='朗读答案'?'朗读答案':'播放'+e(title)}" data-clip="${id}"`)
}
const online=typeof fetchMedia==='function'
const audio=new Audio()
function stop(){
 clearTimeout(tid);token++;queue=[]
 if(player){player.onended=null;player.pause();player.removeAttribute('src');player.load();player=null}
 if(active){active.innerHTML=active.dataset.label;active.classList.remove('active');active.setAttribute('aria-label',active.dataset.aria);active=null}
 if($('#seq'))$('#seq').textContent='连续播放'
}
function play(b,list=[]){
 const same=b===active
 stop()
 if(same&&!list.length)return
 active=b;queue=list
 const current=token
 if(list.length&&$('#seq'))$('#seq').textContent='停止连播'
 b.dataset.label=b.innerHTML;b.dataset.aria=b.getAttribute('aria-label');b.classList.add('active')
 b.innerHTML='■';b.setAttribute('aria-label','停止播放')
 const a=player=audio
 const parts=b.dataset.clip.split(' ')
 const fail=()=>{if(current===token){stop();notify('播放失败，请检查网络、音频文件或浏览器播放权限。')}}
 async function nextPart(){
  try{
   const id=parts.shift()
   const src=online?await fetchMedia(id):files[id]
   if(current!==token)return
   a.src=src
   a.playbackRate=state.rate
   a.onended=()=>{
    if(current!==token)return
    if(parts.length){tid=setTimeout(nextPart,230);return}
    if(!queue.length){stop();return}
    tid=setTimeout(()=>{
     if(current!==token)return
     const [next,...rest]=queue
     next.scrollIntoView({block:'nearest',behavior:'smooth'})
     play(next,rest)
     if($('#seq'))$('#seq').textContent='停止连播'
    },450)
   }
   await a.play()
  }catch{fail()}
 }
 nextPart()
}
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
const rates=()=>`<select id="rate" aria-label="播放速度">${[.75,.85,1,1.15,1.25].map(r=>`<option value="${r}" ${r===state.rate?'selected':''}>${r===1?'1.0':r}×</option>`).join('')}</select>`
const loc=()=>`${state.n}-${state.t}`
const here=()=>Math.min(371,state.loc[loc()]||L().start+21)
const pLabel=p=>p<=21||p>370?`PDF ${p}`:`书页 ${p-21}`
const pages=(n,t)=>{const b=lessons[n],end=b.end+21;return t===3?[end-5,end-2]:[end-1,end]}
function entries(n,t){
 if(t===5){
  const list=[]
  for(const [pg,groups] of Object.entries(lessons[n].reviews))for(const g of groups){
   const [i,first=1]=g.label.split('.').map(Number)
   g.answers.forEach((ans,j)=>list.push({n,t,g,i:i-1,j:j+first-1,ans,clips:g.audio[j],id:`${n}-r-${pg}-${i}-${j}`,page:+pg}))
  }
  return list
 }
 const k=t===3?'bkeys':'keys',result=[]
 lessons[n][k].forEach((g,i)=>g.answers.forEach((ans,j)=>result.push({n,t,g,i,j,ans,clips:g.audio[j],id:`${n}-${t}-${i}-${j}`})))
 if(t===3)lessons[n].ckeys.forEach((g,i)=>g.answers.forEach((ans,j)=>result.push({n,t,g,i,j,ans,clips:g.audio[j],id:`${n}-c-${i}-${j}`})))
 return result
}
const all=ids.flatMap(n=>[...entries(n,3),...entries(n,4),...entries(n,5)])
function stats(n){
 const rows=all.filter(x=>x.n===n),done=rows.filter(x=>state.marks[x.id]===2).length
 return [done,rows.length]
}
function catalog(){
 const arr=ids.filter(n=>lessons[n].v===selected)
 return `<div class="row"><h3>大家的日语</h3><small>第二版</small></div>
 <div class="seg">${volumes.map(v=>btn('book','初级 '+(v===1?'Ⅰ':'Ⅱ'),'',`data-v="${v}" ${pressed(v===selected)}`)).join('')}</div>
 <div class="lessons">${arr.map(n=>{
 const [done,total]=stats(n)
 return btn('lesson',`<i>${pad(n)}</i><span>${e(lessons[n].theme)}</span><b>${done===total?'✓':done?done+'/'+total:n===state.n?'●':''}</b>`,'',`data-n="${n}" ${pressed(n===state.n)}`)}).join('')}</div>`
}
function align(where){
 const b=where.querySelector('.lessons [aria-pressed=true]')
 if(b)b.parentNode.scrollTop=b.offsetTop-b.parentNode.offsetTop-b.parentNode.clientHeight/2+20
}
function go(n,t=state.t,p=null,again=null){
 if(!ids.includes(n))return
 stop();dlg.close();redo=again
 state.n=n;state.t=t;selected=L().v
 if(p!==null)state.loc[loc()]=p
 draw();save();window.scrollTo({top:0})
}
function modal(title,body){stop();$('#title').textContent=title;$('#body').innerHTML=body;if(!dlg.open)dlg.showModal();dlg.scrollTop=0}
const goto=(p,label)=>btn('jump',label,'',`data-p="${p}"`)
function jumpPage(p){
 const n=ids.filter(n=>lessons[n].v===L().v&&lessons[n].start+21<=p).pop()||ids.find(n=>lessons[n].v===L().v)
 go(n,5,p)
}
function sourcePage(p){
 return `<button class="source-page" data-cmd="zoom" data-p="${p}" aria-label="放大${pLabel(p)}"><img ${online?'data-page="p'+L().v+'-'+p+'"':'src="'+files['p'+L().v+'-'+p]+'"'} alt="第 ${p} 张原书扫描页"></button>`
}
function cdTrack(i){
 const v=L().v,t=L().tracks[i]
 return t?voice(`cd${v}-${t}`,`MP3 ${pad(t)}`,true):''
}
function sectionNav(){
 const p=L().start+21,q=L().end+21
 const lookup=[['例文',p],['会话',p+1],['单词',p+2],['语法',L().n===19?p+3:p+4],['练习 A',q-5],['练习 B',q-4],['练习 C',q-2],['問題',q-1]]
 return `<div class="shortcuts">${lookup.map(([name,page])=>goto(page,name)).join('')}</div>`
}
function reader(){
 const n=state.n,b=L(),p=here()
 const hasCD=p===b.start+22||p>=b.end+20&&p<=b.end+21
 const special=b.v===1?[[1,'封面'],[16,'目录'],[23,'发音'],[63,'复习 A'],[113,'复习 B'],[175,'复习 C'],[227,'复习 D'],[263,'复习 E'],[301,'复习 F'],[339,'复习 G'],[343,'总复习'],[355,'索引']]:[[1,'封面'],[17,'目录'],[83,'复习 H'],[145,'复习 I'],[209,'复习 J'],[271,'复习 K'],[333,'复习 L'],[337,'总复习'],[349,'索引']]
 const extra=entries(n,5).filter(x=>x.page===p)
 return `${sectionNav()}<section class="card sheet">
 <div class="paging">${btn('back','上页','',p===1?'disabled':'')}<div><input type="number" id="page" min="1" max="371" aria-label="PDF 页码" value="${p}"> / 371 ${btn('goto','跳转')}</div>${btn('forward','下页','',p===371?'disabled':'')}</div>
 <div class="row sub"><small>${pLabel(p)} · 点书页放大</small>${btn('where','全册目录','soft')}</div>
 ${hasCD?`<div class="tools">${p===b.start+22?cdTrack(0):b.tracks.slice(1).map((_,i)=>cdTrack(i+1)).join('')}${rates()}</div>`:''}
 ${sourcePage(p)}</section>
 <div class="actions">${btn('back','← 上页','soft',p===1?'disabled':'')}${btn('forward','下页 →','primary',p===371?'disabled':'')}</div>
 <div class="tools">${special.map(([i,title])=>goto(i,title)).join('')}</div>
 ${extra.length?`<section class="card group"><h3>复习 · 本页参考答案</h3><p>依原书大题与小题编号。表格按行核对，连续多空以「・」分隔。</p>${answerTools(!hasCD)}${extra.map(answerBlock).join('')}</section>`:''}`
}
function examples(){
 const b=L(),t=state.t,k=['patterns','examples','dialogue'][t],rows=b[k],p=b.start+21+(t===2?1:0)
 const by=new Map()
 rows.forEach((row,i)=>{if(!by.has(row.group))by.set(row.group,[]);by.get(row.group).push({...row,index:i})})
 return `<div class="row small intro">${goto(p,'原书第 '+(p-21)+' 页 ↗')}<span>${t===1?by.size+' 组 · ':''}${rows.length} 句 · ${t===0?'Nanami':t===1?'双人问答':new Set(rows.map(r=>r.role)).size+' 个角色'}</span></div>
 <div class="row playbar"><div class="stack">${t===2?cdTrack(0):''}${rows.some(r=>r.jp.includes('{'))?btn('kana','假名','',pressed(state.kana)):''}${rows.some(r=>r.cn)?btn('cn','中文','',pressed(state.cn)):''}${rates()}</div>${btn('seq','连续播放','soft','id="seq"')}</div>
 ${Array.from(by,([id,lines])=>`<section class="card passage">
 <div class="speaker">${pad(id)}${t===2?'<span class="cast v'+lines[0].voice+'">'+e(lines[0].role)+'</span>':''}</div>
 ${lines.map((r,j)=>`<div class="line"><div class="words">${t===1?'<small class="turn v'+r.voice+'">'+(r.voice==='K'?'A':'B')+'</small>':''}${jp(r.jp)}${state.cn&&r.cn?`<div class="cn">${e(r.cn)}</div>`:''}</div>
 ${voice(r.a,`${tabs[t]} ${id} 第 ${j+1} 句`)}</div>`).join('')}</section>`).join('')}
 <div class="actions">${btn('jump','查看原页','soft',`data-p="${p}"`)}${btn('tab',t===0?'例文 →':t===1?'会话 →':'练习 →','primary',`data-t="${t+1}"`)}</div>`
}

function answerTools(withRate=true){
 return `<div class="row read-tools">${btn('autoRead','展开自动朗读','',pressed(state.autoRead))}${withRate?rates():''}</div>`
}
function answerBlock(x){
 const {id,g,i,j,ans}=x
 const label=`${i+1}·${j+1}`
 const k=redo===id?'retry-'+id:id
 return `<article class="answer-card" id="ref-${id}">
 <div class="row"><label for="q-${id}">${label}　<small>${g.free?'示例':state.marks[id]===2?'已掌握':state.marks[id]===1?'待复习':''}</small></label>
 ${btn('answer','查看答案','soft',`aria-expanded="false" aria-label="查看 ${label} 答案"`)}</div>
 <input id="q-${id}" data-draft="${k}" value="${e(state.draft[k])}" lang="ja" placeholder="默答或输入日语" autocomplete="off">
 <div class="answer" hidden><div class="row"><small>${g.label==='母语表达'?'示例回答 · 日语释义':g.free?'示例回答':'参考答案'}</small>
 ${voice(x.clips.join(' '),'朗读答案',true)}</div>${jp(ans)}
 <div class="actions">${[1,2].map(m=>btn('mark',m===1?'待复习':'已掌握','',`data-id="${id}" data-m="${m}" ${pressed(state.marks[id]===m)}`)).join('')}</div></div>
 </article>`
}
function practice(){
 const n=state.n,b=L(),t=state.t,isB=t===3
 const [start,end]=pages(n,t)
 const entriesHere=entries(n,t)
 const index=state.loc[loc()]??(isB&&b.bkeys.length?1:0)
 const count=end-start+1,offset=index<count?index:0,p=start+offset
 const names=isB?Array.from({length:count},(_,i)=>i===0?'A':i===count-1?'C':'B'+(count>3?' '+i:'')):['第 1 页','第 2 页']
 const side=isB?offset-1:offset
 const isC=isB&&offset===3
 const groups=(isC?b.ckeys:isB?b.bkeys:b.keys).map((g,i)=>({...g,i})).filter(g=>(g.side===side&&g.split!==0)||g.second===side)
 const label=isB?'练习 '+names[offset]:'课后問題'
 return `<div class="paging line-tabs">${names.map((a,j)=>btn('part',a,'',`data-p="${j}" ${pressed(offset===j)}`)).join('')}</div>
 <div class="study-grid"><section class="card sheet pin"><div class="row sub"><strong>${label} · ${pLabel(p)}</strong>${btn('zoom','放大','soft',`data-p="${p}"`)}</div>
 ${!isB&&!offset?`<div class="tools">${b.tracks.slice(1).map((_,i)=>cdTrack(i+1)).join('')}${rates()}</div>`:''}
 ${sourcePage(p)}</section>
 <section class="keys"><div class="card pad"><h3>${groups.length?'按原题号核对':'对照原书练习'}</h3>
 <p>${!groups.length?'按灰色栏里的词语替换，朗读完整句子。':isC?'按图或提示替换对话中画线的部分。下方是示例说法。':isB?'每小题给出一种参考表达。按原页示范补全问句或答句。':'根据原题和录音整理，非官方答案。× 在助词题中表示不填。'}</p>
 ${groups.length?answerTools(isB||offset!==0):''}
 ${groups.length?`<div class="tools">${groups.map(g=>btn('find','第 '+(g.i+1)+' 题','',`data-ref="group${g.i}"`)).join('')}</div>`:''}</div>
 ${groups.map(g=>`<section id="group${g.i}" class="card group">
 <div class="row"><h3>${g.i+1}　${e(g.label)}</h3>${!isB&&g.i<b.tracks.length-1?cdTrack(g.i+1):''}</div>
 ${entriesHere.filter(x=>x.i===g.i&&(!isB||x.g.side===side)&&(g.split===undefined||(side===0?x.j<g.split:x.j>=g.split))).map(answerBlock).join('')}
 </section>`).join('')}
 <div class="actions">${btn('top','↑ 回看原题','soft')}${offset<count-1?btn('part','下一页 →','primary',`data-p="${offset+1}"`):btn('tab',isB?'课后题 →':'例文 →','primary',`data-t="${isB?4:1}"`)}</div></section></div>`
}
async function loadPage(img){
 const id=img.dataset.page
 try{
  const url=await fetchMedia(id)
  if(img.isConnected&&img.dataset.page===id)img.src=url
 }catch{if(img.isConnected&&img.dataset.page===id)notify('书页加载失败，请检查网络后重试。')}
}
function draw(){
 const n=state.n,t=state.t,b=L()
 document.title=`第 ${n} 课 · ${b.theme} | 午间日语`
 document.body.classList.toggle('no-kana',!state.kana)
 document.body.classList.toggle('practice',t===3||t===4)
 $('#review').innerHTML=`待复习 <b id="count">${all.filter(x=>state.marks[x.id]===1).length}</b>`
 $('#side').innerHTML=catalog();align($('#side'))
 $('#hero-text').innerHTML=`<small>初级 ${b.v===1?'Ⅰ':'Ⅱ'}　/　第 ${pad(n)} 课</small><h1>${e(b.theme)}</h1><p lang="ja">${e(b.title)}</p>`
 $('#tabs').innerHTML=tabs.map((v,i)=>btn('tab',v,'',`data-t="${i}" ${pressed(t===i)}`)).join('')
 $('#content').innerHTML=t<3?examples():t===5?reader():practice()
 if(online)document.querySelectorAll('#content img[data-page]').forEach(loadPage)
 const [d,total]=stats(n)
 $('#foot').innerHTML=`<div class="row">${btn('lesson','← 上一课','',`data-n="${n-1}" ${ids.includes(n-1)?'':'disabled'}`)}<span>已掌握 ${d} / ${total}</span>${btn('lesson','下一课 →','',`data-n="${n+1}" ${ids.includes(n+1)?'':'disabled'}`)}</div>
 <p>《大家的日语》第二版 · 个人学习</p>
 <div class="tools">${b.videos.map(([name,i])=>`<a class="link" target="_blank" rel="noopener noreferrer" href="https://www.bilibili.com/video/BV1j741167og/?p=${i}">周业繁 ${e(name)} ↗</a>`).join('')}</div>`
}
function zoom(p){
 stop();largeScale=1
 $('#caption').textContent=pLabel(p)
 const id=`p${L().v}-${p}`
 if(online){
  $('#large').removeAttribute('src')
  $('#large').dataset.page=id
  loadPage($('#large'))
 }else $('#large').src=files[id]
 $('#large').style.width='100%'
 $('#zoom').showModal();$('#preview').scrollTo(0,0)
}
function jumpMenu(){
 const b=L()
 modal('全册目录',`<p>按 PDF 页序显示，书上的正文页码与 PDF 页码相差 21 页。</p><div class="tools">${goto(1,'封面')}${goto(b.v===1?16:17,'目录')}${goto(b.v===1?343:337,'总复习')}${goto(b.v===1?355:349,'索引')}</div>`+
 ids.filter(n=>lessons[n].v===b.v).map(n=>btn('jump',`<span>第 ${n} 课　${e(lessons[n].theme)}</span><small>书页 ${lessons[n].start}</small>`,'listbtn',`data-p="${lessons[n].start+21}"`)).join(''))
}
function backup(){
 const blob=new Blob([JSON.stringify(state)],{type:'application/json'})
 const url=URL.createObjectURL(blob)
 const a=document.createElement('a');a.href=url;a.download='午间日语-进度-'+volumes.join('-')+'.json';a.click()
 setTimeout(()=>URL.revokeObjectURL(url),1500)
}
$('#file').onchange=async ev=>{
 const file=ev.target.files[0]
 if(!file)return
 try{
  const s=restore(JSON.parse(await file.text()))
  if(!confirm('用备份替换当前学习进度和笔记？'))return
  state=s;go(s.n,s.t)
 }catch{notify('备份不符合当前书册或文件损坏。')}
}
document.addEventListener('input',ev=>{
 const b=ev.target
 if(b.dataset.draft)state.draft[b.dataset.draft]=b.value
 else if(b.id==='note')state.notes[state.n]=b.value
 else return
 save()
})
document.addEventListener('change',ev=>{
 if(ev.target.id==='rate'){
  state.rate=+ev.target.value
  if(player)player.playbackRate=state.rate
  save()
 }
})
document.addEventListener('keydown',ev=>{
 if(ev.key==='Enter'&&ev.target.id==='page')$('#content [data-cmd=goto]').click()
})
document.addEventListener('click',ev=>{
 if(ev.target.closest('a'))stop()
 const b=ev.target.closest('[data-cmd]')
 if(!b||b.disabled)return
 const d=b.dataset,cmd=d.cmd,n=state.n,t=state.t
 switch(cmd){
 case 'close':dlg.close();return
 case 'main':go(n,1);return
 case 'tab':go(n,+d.t);return
 case 'choose':selected=L().v;modal('切换课次',catalog());align($('#body'));return
 case 'book':{
  selected=+d.v
  const pane=dlg.open?$('#body'):$('#side')
  pane.innerHTML=catalog();align(pane);return
 }
 case 'lesson':go(+d.n,t);return
 case 'part':go(n,t,+d.p);return
 case 'jump':jumpPage(+d.p);return
 case 'goto':{
  const p=Number($('#page').value)
  if(Number.isInteger(p)&&p>=1&&p<=371)jumpPage(p)
  else notify('请输入 1 到 371 的 PDF 页码')
  return
 }
 case 'back':case 'forward':jumpPage(here()+(cmd==='back'?-1:1));return
 case 'where':jumpMenu();return
 case 'zoom':zoom(+d.p);return
 case 'exit':$('#zoom').close();return
 case 'grow':case 'shrink':
  largeScale=Math.max(.6,Math.min(4,largeScale+(cmd==='grow'?.45:-.45)))
  $('#large').style.width=`${largeScale*100}%`;return
 case 'seq':{
  if(active){stop();return}
  const [first,...rest]=document.querySelectorAll('.passage .play')
  if(first)play(first,rest)
  return
 }
 case 'play':play(b);return
 case 'cn':case 'kana':state[cmd]=!state[cmd];stop();draw();save();return
 case 'find':document.getElementById(d.ref).scrollIntoView({block:'start'});return
 case 'top':$('.pin').scrollIntoView({block:'start'});return
 case 'autoRead':
  state.autoRead=!state.autoRead
  b.setAttribute('aria-pressed',String(state.autoRead))
  save();return
 case 'answer':{
  const answer=b.closest('article').querySelector('.answer')
  answer.hidden=!answer.hidden
  b.textContent=answer.hidden?'查看答案':'收起答案'
  b.setAttribute('aria-expanded',String(!answer.hidden))
  if(answer.hidden){
   if(active&&answer.contains(active))stop()
  }else{
   if(state.autoRead)play(answer.querySelector('[data-clip]'))
   answer.scrollIntoView({block:'nearest'})
  }
  return
 }
 case 'mark':{
  const val=+d.m
  state.marks[d.id]=val
  if(redo===d.id)state.draft[d.id]=state.draft['retry-'+d.id]||''
  for(const a of b.parentElement.children)a.setAttribute('aria-pressed',a===b?'true':'false')
  b.closest('article').querySelector('label small').textContent=b.textContent
  $('#count').textContent=all.filter(r=>state.marks[r.id]===1).length
  const [done,total]=stats(n)
  $('#foot .row span').textContent=`已掌握 ${done} / ${total}`
  $('#side').innerHTML=catalog();align($('#side'));save();return
 }
 case 'reviews':{
  const rows=all.filter(x=>state.marks[x.id]===1)
  modal(`待复习 · ${rows.length}`,rows.length?rows.map(x=>btn('again',`${x.t===5?'初级 '+lessons[x.n].v+' · 复习 p.'+(x.page-21):'第 '+x.n+' 课'}　${x.t===3?(x.g.side===2?'练习 C':'练习 B'):tabs[x.t]} ${x.i+1}·${x.j+1}　${x.t===5?'':e(x.g.label)}`,'listbtn',`data-id="${x.id}"`)).join(''):'<p>核对答案后，点「待复习」把题目放到这里。</p>')
  return
 }
 case 'again':{
  const x=all.find(r=>r.id===d.id)
  delete state.draft['retry-'+x.id]
  go(x.n,x.t,x.page??(x.j>=x.g.split?1:x.g.side+(x.t===3?1:0)),x.id)
  document.getElementById('ref-'+x.id)?.scrollIntoView({block:'center'})
  return
 }
 case 'save':modal(`第 ${n} 课 · 笔记与备份`,`<textarea id="note" rows="5" placeholder="自动保存在本机">${e(state.notes[n])}</textarea>
 <div class="actions">${btn('export','导出进度','soft')}${btn('import','恢复进度','soft')}</div>
 <p>换浏览器或设备前请导出备份。备份仅包含学习记录与笔记。</p>
 <p>例文按所给的第二版主教材录入。文型参考 3A 目录，会话及中文辅助来自外研社配套课件。朗读使用 Nanami 和 Keita 合成音。多人会话通过音高和语速区分角色。请以原书页和 CD 为准。</p>
 <p>课后「問題」由原题和录音整理参考答案，未使用出版社解答册。开放题有多种表达。外部视频需联网。</p>`);return
 case 'export':backup();return
 case 'import':$('#file').value='';$('#file').click();return
 }
})
draw()
