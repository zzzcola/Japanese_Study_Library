const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const home=path.resolve(__dirname,'..')
for(const book of ['教材版','初级1-离线版','初级2-离线版']){
 const text=fs.readFileSync(path.join(home,'午间日语-'+book+'.html'),'utf8')
 const scripts=[...text.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1])
 assert.equal(scripts.length,2)
 const doc={querySelector:()=>({}),addEventListener(){}}
 const data=new Function('document','Audio',scripts[0]+scripts[1].slice(0,scripts[1].lastIndexOf('draw()'))+';return {lessons,files,ids,state,entries,practice,reader,examples,all}') (doc,class{})
 function answers(html,items){
  assert(!html.includes('undefined'))
  assert((html.match(/id="rate"/g)||[]).length<=1)
  const blocks=[...html.matchAll(/<article class="answer-card" id="ref-([^"]+)">([\s\S]*?)<\/article>/g)]
  for(const [,id,content] of blocks){
   const [visible,hidden]=content.split('<div class="answer" hidden>')
   assert(!visible.includes('data-clip='))
   const x=items.find(x=>x.id===id)
   assert(x.clips.length>0)
   assert(hidden.includes('data-clip="'+x.clips.join(' ')+'"'))
   for(const k of x.clips)assert(data.files[k])
  }
 }
 let count=0
 for(const n of data.ids){
  const b=data.lessons[n]
  data.state.n=n
  const cast=new Map(b.dialogue.map(x=>[x.role,x.voice]))
  assert.equal(new Set(cast.values()).size,cast.size)
  assert(b.dialogue.every(x=>x.voice===cast.get(x.role)))
  for(const x of [...b.dialogue,...b.patterns,...b.examples])assert(data.files[x.a])
  for(const g of new Set(b.examples.map(x=>x.group)))assert.equal(new Set(b.examples.filter(x=>x.group===g).map(x=>x.voice)).size,2)
  for(let t=0;t<3;t++){
   data.state.t=t
   const html=data.examples()
   assert.equal((html.match(/class="play"/g)||[]).length,b[['patterns','examples','dialogue'][t]].length)
   assert(!html.includes('undefined'))
  }
  for(let t=3;t<=4;t++){
   data.state.t=t
   const expected=data.entries(n,t).map(x=>x.id).sort(),actual=[]
   for(let pg=0;pg<(t===3?4:2);pg++){
    data.state.loc[`${n}-${t}`]=pg
    const html=data.practice()
    answers(html,data.entries(n,t))
    const found=Array.from(html.matchAll(/id="ref-([^"]+)"/g),x=>x[1])
    assert.equal(found.length,(html.match(/class="answer" hidden/g)||[]).length)
    actual.push(...found)
   }
   assert.deepEqual(actual.sort(),expected)
   count+=actual.length
  }
  data.state.t=5
  assert(!data.reader().includes('undefined'))
  for(const page of Object.keys(b.reviews)){
   data.state.loc[n+'-5']=Number(page)
   const rows=data.entries(n,5).filter(x=>x.page===Number(page))
   assert.equal((data.reader().match(/class="answer" hidden/g)||[]).length,rows.length)
   answers(data.reader(),rows)
   count+=rows.length
  }
 }
 for(const [k,s] of Object.entries(data.files)){
  if(book==='教材版')assert(fs.existsSync(path.join(home,s)))
  else assert(s.startsWith(k.startsWith('p')?'data:image/webp;base64,':'data:audio/mpeg;base64,'))
 }
 assert.equal(count,data.all.length)
 assert.equal(new Set(data.all.map(a=>a.id)).size,count)
 console.log(book,count,'matched once',Object.keys(data.files).length,'assets')
}
