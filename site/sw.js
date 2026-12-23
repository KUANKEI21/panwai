// 程式先拿最新，斷線用快取
const V='p-8',CORE=['./','index.html','style.css','app.js','data.js','util.js','store.js','scenes.js','talk.js','brief.json','lab.js','manifest.webmanifest','icon.svg'];
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('p-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{const r=e.request;const u=new URL(r.url);if(r.method!=='GET')return;if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname))return e.respondWith(caches.open(V).then(async c=>await c.match(r)||fetch(r).then(x=>{c.put(r,x.clone());return x})));if(u.origin!==location.origin)return;e.respondWith(fetch(r).then(x=>{if(x.ok){const y=x.clone();caches.open(V).then(c=>c.put(r,y))}return x}).catch(()=>caches.match(r).then(m=>m||caches.match('./'))))});
