// 講課圖：content/figs.py 給資料，這裡只負責畫。色調 0 主色 1 灰 2 綠 3 紅；線另用虛實分辨，不靠顏色
import{esc}from'./util.js';
const T=['var(--ac)','var(--mu)','var(--up)','var(--dn)'],D=['','6 5','2 4','10 4 2 4'],f1=n=>+n.toFixed(1);
let uid=0;
const wd=t=>[...t].reduce((s,c)=>s+(c.charCodeAt()>255?1:.58),0),cl=(x,t,a,z)=>{const w=wd(t)*z,l=a==='middle'?w/2:a==='end'?w:0;return Math.max(l+2,Math.min(358-(w-l),x))};
const tx=(x,y,t,a='start',s=13,c='ink',w='')=>`<text x="${f1(x)}" y="${f1(y)}" text-anchor="${a}" font-size="${s}" fill="var(--${c})"${w}>${esc(t)}</text>`;
const svg=(h,b,l)=>`<svg viewBox="0 0 360 ${h}" role="img" aria-label="${esc(l)}">${b}</svg>`;
const K={
xy(g,l){const W=360,H=250,L=g.yt.length?46:20,R=348,Tp=32,B=g.xt.length?200:206,X=v=>L+(v-g.xr[0])/(g.xr[1]-g.xr[0])*(R-L),Y=v=>B-(v-g.yr[0])/(g.yr[1]-g.yr[0])*(B-Tp);let s='';
 g.yt.forEach(([v,t])=>s+=`<path d="M${L} ${f1(Y(v))}H${R}" stroke="var(--ln)"/>`+tx(L-6,Y(v)+4,t,'end',12,'mu'));
 g.xt.forEach(([v,t])=>s+=tx(X(v),B+17,t,'middle',12,'mu'));
 s+=`<path d="M${L} ${Tp-6}V${B}H${R}" fill="none" stroke="var(--mu)"/>`+tx(4,15,g.yl,'start',13,'mu')+tx(R,B+36,g.xl,'end',13,'mu');
 g.b.forEach(([a,b,t])=>s+=`<rect x="${f1(X(a))}" y="${Tp}" width="${f1(X(b)-X(a))}" height="${B-Tp}" fill="var(--ac)" opacity=".13"/>`+tx((X(a)+X(b))/2,Tp+13,t,'middle',12));
 g.h.forEach(([v,t])=>s+=`<path d="M${L} ${f1(Y(v))}H${R}" stroke="var(--ink)" stroke-dasharray="3 4"/>`+tx(R,Y(v)-6,t,'end',12,'ink',' class="hl"'));
 g.v.forEach(([v,t])=>s+=`<path d="M${f1(X(v))} ${Tp}V${B}" stroke="var(--ink)" stroke-dasharray="3 4"/>`+tx(X(v)+5,Tp+12,t,'start',12));
 g.s.forEach(q=>{const c=T[q.c];s+=q.k?q.p.map(p=>`<circle cx="${f1(X(p[0]))}" cy="${f1(Y(p[1]))}" r="4" fill="${c}"/>`).join(''):`<path d="M${q.p.map(p=>f1(X(p[0]))+' '+f1(Y(p[1]))).join('L')}" fill="none" stroke="${c}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"${q.d?` stroke-dasharray="${D[q.d]}"`:''}/>`});
 g.s.forEach(q=>{if(!q.n)return;const p=q.at||q.p[q.p.length-1],x=X(p[0]),r=x>250;const an=r&&!q.at?'end':'start';s+=tx(cl(x+(q.at?0:r?-2:6),q.n,an,13),Y(p[1])+(q.at?0:-9),q.n,an,13,'ink',' class="hl"')});
 g.p.forEach(([x,y,t,w='r'])=>{if(w!=='n')s+=`<circle cx="${f1(X(x))}" cy="${f1(Y(y))}" r="5" fill="var(--ink)" stroke="var(--bg)" stroke-width="2"/>`;const an={r:'start',l:'end'}[w]||'middle';if(t)s+=tx(cl(X(x)+({r:9,l:-9}[w]||0),t,an,12),Y(y)+({t:-11,b:20}[w]||4),t,an,12,'ink',' class="hl"')});
 return svg(H,s,l)},
bar(g){const a=g.r.map(r=>Array.isArray(r[1])?r[1]:[0,r[1]]),lo=Math.min(0,...a.flat()),hi=Math.max(0,...a.flat()),z=hi-lo||1;
 return`<ul class="fb1">${g.r.map((r,i)=>{const[p,q]=a[i],x=Math.min(p,q);return`<li><span>${esc(r[0])}</span><b>${esc(r[2])}</b><i><u style="left:${f1((x-lo)/z*100)}%;width:${f1(Math.max(.6,Math.abs(q-p)/z*100))}%;background:${T[r[3]]}"></u>${lo<0?`<s style="left:${f1(-lo/z*100)}%"></s>`:''}</i></li>`}).join('')}</ul>`},
flow(g){return`<ol class="ff${g.loop?' lp':''}">${g.n.map(x=>`<li>${esc(x)}</li>`).join('')}</ol>${g.loop?`<p class="ffb">${esc(g.loop)}</p>`:''}`},
tl(g){return`<ol class="ft">${g.e.map(([a,b])=>`<li><b>${esc(a)}</b><span>${esc(b)}</span></li>`).join('')}</ol>`},
tab(g){return`<table class="fa"><thead><tr>${g.h.map(x=>`<th scope="col">${esc(x)}</th>`).join('')}</tr></thead><tbody>${g.r.map(r=>`<tr>${r.map((x,i)=>i?`<td${/^[↑升]/.test(x)?' class="u"':/^[↓跌]/.test(x)?' class="d"':''}>${esc(x)}</td>`:`<th scope="row">${esc(x)}</th>`).join('')}</tr>`).join('')}</tbody></table>`},
stack(g){const m=Math.max(...g.c.map(c=>c[1].reduce((s,x)=>s+x[1],0))),thin=x=>210*x[1]/m<20;return`<div class="fs">${g.c.map(([t,b])=>{const n=b.reduce((s,x)=>s+x[1],0);return`<div><div class="fsc" style="height:${Math.round(210*n/m)}px;margin-top:${210-Math.round(210*n/m)}px">${b.map(x=>`<div class="t${x[3]}" style="flex:${x[1]} 0 0">${thin(x)?'':`<span>${esc(x[0])}</span><b>${esc(x[2])}</b>`}</div>`).join('')}</div><p>${esc(t)}</p>${b.filter(thin).map(x=>`<p class="fsl"><i class="t${x[3]}"></i>薄層：${esc(x[0])} <b>${esc(x[2])}</b></p>`).join('')}</div>`}).join('')}</div>`},
ppl(g){return`<div class="fp">${g.g.map(([n,t,c])=>`<div><p><b>${n}</b>${esc(t)}</p><div>${`<i class="t${c}"></i>`.repeat(n)}</div></div>`).join('')}</div>`},
net(g,l){const id='ar'+uid++,N=g.n,rows=Math.max(...Object.values(N).map(n=>n[1])),H=rows*98+72,P=k=>[60+N[k][0]*120,36+N[k][1]*98],w=54,h=24;let s=`<defs><marker id="${id}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="var(--ac)"/></marker></defs>`,lb='';
 g.e.forEach(([a,b,t])=>{const[x,y]=P(a),[u,v]=P(b),dx=u-x,dy=v-y,n=Math.hypot(dx,dy),two=g.e.some(e=>e[0]===b&&e[1]===a),o=two?13:0,ox=-dy/n*o,oy=dx/n*o,k=Math.min(dx?(w+3)/Math.abs(dx):9,dy?(h+3)/Math.abs(dy):9);
  s+=`<path d="M${f1(x+dx*k+ox)} ${f1(y+dy*k+oy)}L${f1(u-dx*k+ox)} ${f1(v-dy*k+oy)}" stroke="var(--ac)" stroke-width="2" marker-end="url(#${id})"/>`;
  const mx=(x+u)/2+ox,my=(y+v)/2+oy;lb+=dy===0?tx(mx,my+(two&&oy>0?17:-7),t,'middle',12,'ink',' class="hl"'):dx===0?tx(mx+(x>250||two&&ox<0?-8:8),my+4,t,x>250||two&&ox<0?'end':'start',12,'ink',' class="hl"'):tx(mx,my+4,t,'middle',12,'ink',' class="hl"')});
 for(const k in N){const[x,y]=P(k),t=N[k][2].split('/');s+=`<rect x="${x-w}" y="${y-h}" width="${w*2}" height="${h*2}" rx="5" fill="var(--tint)" stroke="var(--mu)"/>`+t.map((q,i)=>tx(x,y+5+(i-(t.length-1)/2)*17,q,'middle',i?12:14,i?'mu':'ink')).join('')}
 return svg(H,s+lb,l)}};
export const figs=(l,i)=>(l.F||[]).filter(f=>f.i===i).map(f=>`<figure class="fg"><h3>${esc(f.t)}</h3>${K[f.k](f.g,f.t+'。'+f.c)}<figcaption>${esc(f.c)}${f.sim?'<em>示意圖，不是實際數據。</em>':''}</figcaption></figure>`).join('');
