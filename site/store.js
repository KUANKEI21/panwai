// 進度＋加密同步。每個改動記時間（S.at），兩部裝置合併時取較新的一邊
import D from'./data.js';import{toast}from'./util.js';
export const L=Object.fromEntries(D.lessons.map((l,i)=>[l.id,{...l,n:i+1}])),T=Object.fromEntries(D.terms.map(t=>[t.t,t])),IV=[1,3,7,16,35,80];
const isDay=x=>typeof x==='string'&&/^\d{4}-\d\d-\d\d$/.test(x),own=Object.hasOwn,KINDS=['cards','wrong','say','log','talk'];
export function clean(o){const r={done:{},cards:{},wrong:{},say:{},log:{},talk:{},exam:{},step:{},at:{},pace:5,brief:''};if(!o||typeof o!=='object')return r;const E=k=>Object.entries(o[k]&&typeof o[k]==='object'?o[k]:{});
 for(const[k,v]of E('done'))if(own(L,k)&&isDay(v))r.done[k]=v;
 for(const[k,v]of E('step'))if(own(L,k)&&Number.isInteger(v)&&v>=0&&v<9)r.step[k]=v;
 for(const[k,v]of E('cards'))if((own(T,k)||k[0]==='§'&&own(L,k.slice(1)))&&v&&isDay(v.d)&&Number.isInteger(v.i)&&v.i>=0&&v.i<IV.length)r.cards[k]={i:v.i,d:v.d};
 for(const[k,v]of E('wrong')){const[a,b]=k.split('/');if(own(L,a)&&L[a].Q[+b]&&v)r.wrong[a+'/'+(+b)]=1}
 for(const[k,v]of E('say'))if(own(L,k))r.say[k]=String(v).slice(0,4000);
 for(const[k,v]of E('log'))if(isDay(k)&&Array.isArray(v))r.log[k]=[0,1,2].map(i=>String(v[i]??'').slice(0,2000));
 for(const[k,v]of E('talk'))if(/^\w{1,20}\/\d$/.test(k)&&Array.isArray(v)&&isDay(v[0]))r.talk[k]=[v[0],v[1]?1:0];
 for(const[k,v]of E('exam'))if((k==='all'||D.parts[k])&&v>=0&&v<=100)r.exam[k]=+v;
 const now=Date.now()+6e5;for(const[k,v]of E('at'))if(k.length<80&&Number.isFinite(v)&&v>0&&(k==='pace'||KINDS.includes(k.split('|')[0])))r.at[k]=Math.min(v,now);
 if([3,5,7].includes(o.pace))r.pace=o.pace;r.brief=String(o.brief??'').slice(0,20000);return r}
export function merge(a,b){const r=clean(a);for(const[k,v]of Object.entries(b.done))r.done[k]=r.done[k]&&r.done[k]<v?r.done[k]:v;
 for(const[k,v]of Object.entries(b.step))r.step[k]=Math.max(v,r.step[k]||0);for(const[k,v]of Object.entries(b.exam))r.exam[k]=Math.max(v,r.exam[k]||0);
 for(const K of KINDS)for(const k of new Set([...Object.keys(a[K]),...Object.keys(b[K]),...Object.keys(b.at).filter(x=>x.startsWith(K+'|')).map(x=>x.slice(K.length+1))])){const q=K+'|'+k,ta=a.at[q]||0,tb=b.at[q]||0;
  if(tb>ta||(tb===ta&&!own(a[K],k))){if(own(b[K],k))r[K][k]=b[K][k];else delete r[K][k];if(tb)r.at[q]=tb}}
 if((b.at.pace||0)>(a.at.pace||0)){r.pace=b.pace;r.at.pace=b.at.pace}if(!r.brief)r.brief=b.brief;return clean(r)}
export let S;try{S=clean(JSON.parse(localStorage.panwai))}catch{S=clean()}
const write=()=>{try{localStorage.panwai=JSON.stringify(S)}catch{toast('儲存失敗，請先下載備份')}};
let tm=0;export const save=()=>{write();if(gist?.id){clearTimeout(tm);tm=setTimeout(()=>sync(),6000)}};
export const put=(K,k,v)=>{if(v===undefined)delete S[K][k];else S[K][k]=v;S.at[K+'|'+k]=Date.now();save()};
export const setPace=n=>{S.pace=n;S.at.pace=Date.now();save()};
export const importState=j=>{S=merge(S,clean(j));save()};
/* ---- 同步：加密後存進用戶自己的私人 Gist ---- */
const GK='panwai-gist',FN='panwai-progress.json',rd=k=>{try{return JSON.parse(localStorage.getItem(k)||'null')}catch{return null}};
export let gist=rd(GK),status=gist?.id?'已連接':'';export const nihongoToken=()=>rd('nihongo-gist')?.token||'';
let onPull=()=>{},busy=false,again=false,last=0;export const setOnPull=f=>{onPull=f};
const setG=g=>{gist=g;g?localStorage.setItem(GK,JSON.stringify(g)):localStorage.removeItem(GK);status=g?'已連接':''};
export const disconnect=()=>{clearTimeout(tm);setG(null)};
const gh=(p,o={})=>fetch('https://api.github.com'+p,{cache:'no-store',...o,headers:{Authorization:'Bearer '+gist.token,Accept:'application/vnd.github+json'}}).then(r=>{if(!r.ok)throw Error(r.status);return r.json()});
const b64=u=>{let s='';for(const x of u)s+=String.fromCharCode(x);return btoa(s)},un=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
const key=async()=>crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',new TextEncoder().encode('panwai|'+gist.token)),'AES-GCM',false,['encrypt','decrypt']);
const seal=async()=>{const iv=crypto.getRandomValues(new Uint8Array(12));return JSON.stringify({enc:1,iv:b64(iv),data:b64(new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv},await key(),new TextEncoder().encode(JSON.stringify(S)))))})};
const open=async t=>{try{const j=JSON.parse(t);return clean(JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:un(j.iv)},await key(),un(j.data)))))}catch{throw Error('KEY')}};
const body=async()=>JSON.stringify({description:'行情源碼學習進度（已加密）',public:false,files:{[FN]:{content:await seal()}}});
const find=async()=>(await gh('/gists?per_page=100')).filter(x=>x.files?.[FN]).sort((a,b)=>a.created_at<b.created_at?-1:1)[0]?.id;
const canon=o=>JSON.stringify(o,(k,v)=>v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.entries(v).sort(([a],[b])=>a<b?-1:1)):v);
export async function sync(strict){if(!gist?.id)return;if(busy){again=true;return}busy=true;clearTimeout(tm);last=Date.now();status='同步中';let er=null;
 try{let g;try{g=await gh('/gists/'+gist.id)}catch(e){if(e.message!=='404')throw e;const id=await find();setG({token:gist.token,id:id||(await gh('/gists',{method:'POST',body:await body()})).id});g=await gh('/gists/'+gist.id)}
  let f=g.files[FN],t=f?.content;if(f?.truncated)t=await fetch(f.raw_url,{cache:'no-store'}).then(r=>r.text());const R=await open(t),before=canon(S);S=merge(S,R);write();if(canon(S)!==canon(R))await gh('/gists/'+gist.id,{method:'PATCH',body:await body()});
  status='已同步 '+new Date().toTimeString().slice(0,5);if(canon(S)!==before)onPull()}
 catch(e){er=e;status=e.message==='KEY'?'打不開雲端進度：每部裝置要用同一個權杖':e.message==='401'?'權杖已失效，請重新連接':'暫時同步不到，稍後會再試'}
 busy=false;if(again){again=false;setTimeout(()=>sync(),0)}if(er&&strict)throw er}
export async function connect(token){setG({token});try{const id=await find();if(id)setG({token,id});else setG({token,id:(await gh('/gists',{method:'POST',body:await body()})).id});await sync(true)}catch(e){setG(null);throw e}}
addEventListener('visibilitychange',()=>{if(!gist?.id)return;if(document.visibilityState==='hidden'||Date.now()-last>3e4)sync()});
addEventListener('online',()=>sync());
