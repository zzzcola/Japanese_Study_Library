const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const home=path.resolve(__dirname,'..')
const target=process.argv[2],lib=process.argv[3]
async function run(){
 const browser=await chromium.launch({channel:'chrome',headless:true})
 try{
 const page=await browser.newPage({viewport:{width:375,height:810},isMobile:true,hasTouch:true})
 page.setDefaultTimeout(17000)
 let errors=[]
 page.on('pageerror',e=>{errors.push(e.message);console.log(e.message.slice(0,120))})
 page.on('response',r=>{if(r.status()>=400)console.log('HTTP',r.status(),new URL(r.url()).pathname)})
 await page.addInitScript(()=>{
  window.plays=[]
  const a=window.Audio
  window.Audio=function(...args){const el=window.testAudio=new a(...args);el.addEventListener('playing',()=>window.plays.push(el.playbackRate));return el}
 })
 const local=['教材版','初级1-离线版','初级2-离线版'].includes(target)
 let url=local?pathToFileURL(path.join(home,'午间日语-'+target+'.html')).href:target
 if(!local){
  await page.goto(url)
  await page.waitForSelector('#gate a')
  assert.equal(await page.locator('.jp').count(),0)
  url+='#'+fs.readFileSync(path.join(lib,'README.md'),'utf8').match(/study\/#([\w-]{43})/)[1]
  await page.goto('about:blank')
 }
 await page.goto(url,{waitUntil:'domcontentloaded',timeout:90000})
 const first=s=>page.locator(s).first()
 const tap=async s=>first(s).click()
 const cmd=k=>'[data-cmd="'+k+'"]'
 const tab=async t=>tap('[data-t="'+t+'"]')
 const part=async t=>tap('[data-cmd=part][data-p="'+t+'"]')
 async function lesson(n){
  await tap(cmd('choose'))
  const v=n>25?2:1
  await tap('#body [data-v="'+v+'"]')
  await tap('#body [data-n="'+n+'"]')
 }
 async function plays(sel,count=1){
  const before=await page.evaluate(()=>window.plays.length)
  await tap(sel)
  await page.waitForFunction(n=>window.plays.length>=n,before+count)
  assert(await page.evaluate(()=>window.testAudio.duration>0))
 }
 async function answer(auto=false,turns=1){
  const open='.answer-card [data-cmd=answer]',read='.answer:not([hidden]) [data-clip]'
  assert.equal(await page.locator(read).count(),0)
  if(auto)await plays(open,turns)
  else{await tap(open);await plays(read,turns)}
  assert.equal(await page.locator(read).count(),1)
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
  await tap(open)
  assert(await page.evaluate(()=>window.testAudio.paused))
 }
 await page.waitForSelector('.passage .play')
 await plays('.passage .play')
 await tab(2)
 await plays('#seq',2)
 await tab(3)
 await page.waitForFunction(()=>document.querySelector('.source-page img')?.naturalWidth>0)
 await answer()
 await tap(cmd('autoRead'))
 await page.selectOption('#rate','0.85')
 await part(3)
 await answer(true)
 assert.equal(await page.evaluate(()=>window.plays.at(-1)),.85)
 await tab(4)
 await answer(true)
 await part(1)
 await answer(true)
 if(!local||target==='教材版'){
  await lesson(1)
  await tab(3)
  await part(3)
  await plays('#group1 [data-cmd=answer]',3)
  await tab(5)
  await tap('[data-cmd=jump][data-p="63"]')
  await answer(true)
  for(const n of [12,26,41,45,50]){
   await lesson(n)
   await tab(2)
   let roles=await page.locator('.cast').evaluateAll(xs=>Object.fromEntries(xs.map(x=>[x.textContent,x.className])))
   assert.equal(Object.keys(roles).length,new Set(Object.values(roles)).size)
   await plays('.passage .play')
   await tab(n%2?3:4)
   await answer(true)
  }
 }
 assert.deepEqual(errors,[])
 console.log(target,'mobile passed, playing events',await page.evaluate(()=>window.plays.length))
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e.message.replace(/#[\w-]{43}/g,'#hidden').slice(0,600));process.exitCode=1})

