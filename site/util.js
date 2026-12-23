export const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
export const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const day=(n=0)=>{const d=new Date();d.setDate(d.getDate()+n);return[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-')};
export const shuf=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
export const toast=(t,ms=2600)=>{const e=$('#toast');e.textContent=t;e.classList.add('on');clearTimeout(e.t);e.t=setTimeout(()=>e.classList.remove('on'),ms)};
export function speak(t){const s=window.speechSynthesis;if(!s)return toast('這個瀏覽器不支援朗讀');if(s.speaking){s.cancel();return}const v=s.getVoices(),u=new SpeechSynthesisUtterance(t);u.voice=v.find(x=>/zh[-_]HK/i.test(x.lang))||v.find(x=>/zh[-_]TW/i.test(x.lang))||null;u.lang=u.voice?.lang||'zh-HK';s.speak(u)}
