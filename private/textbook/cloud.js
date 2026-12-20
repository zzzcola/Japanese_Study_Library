'use strict'
const fragment=location.hash.slice(1)
if(!/^[a-zA-Z0-9_-]{43}$/.test(fragment)){
 document.querySelector('#gate').innerHTML='<h1>午间日语 · 教材版</h1><p>请登录自己的 GitHub 账号，在私有仓库首页点击「打开教材开始学习」。</p><a class="link" href="https://github.com/zzzcola/Japanese_Study_Library">前往个人教材库 ↗</a>'
 return
}
const secretKey=await crypto.subtle.importKey('raw',Uint8Array.from(atob(fragment.replace(/-/g,'+').replace(/_/g,'/')+'='),c=>c.charCodeAt(0)),'AES-GCM',false,['decrypt'])
const pending=new Map(),recent=new Map(),links=new Map()
async function unpack(path){
 if(recent.has(path))return recent.get(path)
 if(pending.has(path))return pending.get(path)
 const task=(async()=>{
  const response=await fetch(path,{cache:'force-cache',referrerPolicy:'no-referrer'})
  if(!response.ok)throw Error()
  const bytes=new Uint8Array(await response.arrayBuffer())
  const data=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.subarray(0,12),additionalData:new TextEncoder().encode(path)},secretKey,bytes.subarray(12))
  if(recent.size>=12)recent.delete(recent.keys().next().value)
  recent.set(path,data)
  return data
 })()
 pending.set(path,task)
 try{return await task}finally{pending.delete(path)}
}
const [lessons,files]=JSON.parse(new TextDecoder().decode(await unpack('MANIFEST')))
async function fetchMedia(id){
 if(links.has(id))return links.get(id)
 const [path,start,size]=files[id]
 const data=await unpack(path)
 if(links.has(id))return links.get(id)
 const url=URL.createObjectURL(new Blob([new Uint8Array(data,start,size)],{type:id.startsWith('p')?'image/webp':'audio/mpeg'}))
 if(links.size>=64){
  const oldest=links.keys().next().value
  URL.revokeObjectURL(links.get(oldest))
  links.delete(oldest)
 }
 links.set(id,url)
 return url
}
document.querySelector('#gate').remove()
document.querySelector('#study').hidden=false
