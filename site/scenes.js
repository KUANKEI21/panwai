// 十部課程，十塊儀表。全部由程式畫線，顏色跟該部的 --ac
const W=1200,H=500,L=(d,w=2,o=1,c='var(--ac)',x='')=>`<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" opacity="${o}" stroke-linejoin="round" ${x}/>`,F=(d,o=1,c='var(--ac)')=>`<path d="${d}" fill="${c}" opacity="${o}"/>`,C=(x,y,r,o=1,c='var(--ac)')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" opacity="${o}"/>`,O=(x,y,r,w=2,o=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="var(--ac)" stroke-width="${w}" opacity="${o}"/>`;
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647,N=n=>[...Array(n).keys()],curve=(f,a=0,b=W,s=8)=>'M'+N(Math.floor((b-a)/s)+1).map(i=>{const x=a+i*s;return`${x} ${f(x).toFixed(1)}`}).join('L');
const grid=L(N(25).map(i=>`M${i*50} 0V${H}`).join('')+N(10).map(i=>`M0 ${i*50+25}H${W}`).join(''),1,.5,'var(--ln)');
const S=[
// 供求交叉與掛單簿
()=>{const r=rnd(11);return L('M430 60Q700 250 1130 440',5)+L('M430 440Q760 270 1130 60',5,.55)+C(772,262,11,1,'var(--ink)')+L('M772 262H400M772 262V470',2,.6,'var(--ink)','stroke-dasharray="6 8"')+N(22).map(i=>{const w=40+r()*(i<11?i+3:25-i)*18;return F(`M0 ${30+i*20}h${w.toFixed(0)}v12h-${w.toFixed(0)}z`,i<11?.4:Math.max(.12,.75-(i-11)*.07))}).join('')},
// 城市天際線＝產出
()=>{const r=rnd(5);return N(40).map(i=>{const x=i*30,h=70+130*Math.sin(i/6.4)**2+r()*130+i*3;return F(`M${x} ${H}V${(H-h).toFixed(0)}h24V${H}z`,.14+r()*.2)+N(Math.floor(h/22)).map(k=>r()>.55?F(`M${x+5} ${(H-h+10+k*22).toFixed(0)}h5v8h-5zM${x+14} ${(H-h+10+k*22).toFixed(0)}h5v8h-5z`,.9):'').join('')}).join('')+L(curve(x=>300-x*.13-34*Math.sin(x/95)),4)},
// 央行向外擴散的錢
()=>{const r=rnd(23);let s=N(7).map(i=>O(700,250,50+i*62,i?1.5:4,1-i*.12)).join('')+C(700,250,18);for(let i=0;i<46;i++){const a=r()*6.283,k=1+Math.floor(r()*6),d=50+k*62,x=700+d*Math.cos(a),y=250+d*Math.sin(a),e=d-62;s+=L(`M${x.toFixed(0)} ${y.toFixed(0)}L${(700+e*Math.cos(a+.16)).toFixed(0)} ${(250+e*Math.sin(a+.16)).toFixed(0)}`,1.5,.6)+C(x.toFixed(0),y.toFixed(0),3+r()*5,.9)}return s},
// 一疊收益率曲線
()=>N(17).map(i=>{const b=470-i*22,k=i/16;return`<path d="${curve(x=>b-(150*(1-Math.exp(-x/260))*(1-k*.9)+34*Math.sin(x/170+i*.5)*k+70*Math.exp(-(((x-420-i*16)/110)**2))*k),0,W,15)}V${b+30}H0Z" fill="var(--bg)" stroke="var(--ac)" stroke-width="2.2" opacity="${(1-k*.65).toFixed(2)}"/>`}).reverse().join(''),
// 常態分布與厚尾
()=>{const r=rnd(77);let s='';for(let i=0;i<61;i++){const z=(i-30)/8.5,n=Math.round(21*Math.exp(-z*z/2)+(Math.abs(z)>2.4&&r()>.62?1+r()*2:0));for(let k=0;k<n;k++)s+=C(90+i*17,460-k*19,Math.abs(z)>2.4?7:5.5,Math.abs(z)>2.4?1:.28+.5*Math.abs(z)/2.4,Math.abs(z)>2.4?'var(--dn)':'var(--ac)')}return s+L(curve(x=>468-410*Math.exp(-(((x-600)/144.5)**2)/2)),2.5,.8,'var(--ink)')},
// 點陣地球與航線
()=>{let s='';for(let a=-80;a<=80;a+=8){const R=Math.cos(a*Math.PI/180);for(let b=-90;b<=90;b+=8/Math.max(R,.2)){const x=780+300*R*Math.sin(b*Math.PI/180),y=270-300*Math.sin(a*Math.PI/180),q=Math.sin(a/19+1)*Math.cos(b/23)+Math.sin(b/14+a/31);if(y<H+6)s+=C(x.toFixed(0),y.toFixed(0),q>.1?4.2:1.5,q>.1?.95:.4)}}return s+[[560,200,930,140],[640,380,1010,300],[600,120,860,400],[700,90,1040,220]].map(([a,b,c,d])=>L(`M${a} ${b}Q${(a+c)/2} ${Math.min(b,d)-130} ${c} ${d}`,2.5,1,'var(--ink)')+C(a,b,6,1,'var(--ink)')+C(c,d,6,1,'var(--ink)')).join('')},
// 晶片與走線
()=>{let s='';N(15).forEach(i=>{const p=130+i*17,k=70+Math.abs(7-i)*22;s+=L(`M560 ${p}H${560-k}L${560-k-60} ${p+(i-7)*11}H0`,2,.35+(i%3)*.25)+L(`M840 ${p}H${840+k}L${840+k+60} ${p+(i-7)*11}H${W}`,2,.35+((i+1)%3)*.25);if(i%3==0)s+=C(560-k-60,p+(i-7)*11,6)+C(840+k+60,p+(i-7)*11,6);const q=580+i*17.3;s+=L(`M${q} 110V${0}M${q} 390V${H}`,2,.3+(i%4)*.18)});return s+`<path d="M560 110H840V390H560Z" fill="var(--bg)" stroke="var(--ac)" stroke-width="4"/>`+N(64).map(i=>F(`M${584+(i%8)*30} ${134+Math.floor(i/8)*30}h22v22h-22z`,.15+((i*37)%17)/20)).join('')},
// 區塊鏈
()=>{const r=rnd(41);return N(6).map(i=>{const x=30+i*200,y=190+34*Math.sin(i*1.25),g=.35+i*.13;return(i<5?L(`M${x+130} ${y+65}H${x+160}V${(190+34*Math.sin((i+1)*1.25)+65).toFixed(0)}H${x+200}`,4,g):'')+`<path d="M${x} ${y+18}L${x+18} ${y}H${x+130}V${y+112}L${x+112} ${y+130}H${x}Z" fill="var(--bg)" stroke="var(--ac)" stroke-width="3.5" opacity="${g}"/>`+N(25).map(k=>r()>.42?F(`M${x+22+(k%5)*18} ${(y+22+Math.floor(k/5)*18).toFixed(0)}h13v13h-13z`,g):'').join('')}).join('')+N(70).map(()=>F(`M${(r()*W).toFixed(0)} ${(r()>.5?r()*130:380+r()*110).toFixed(0)}h${(6+r()*30).toFixed(0)}v3h-30z`,.35)).join('')},
// 一百年的升與崩
()=>{const r=rnd(9);let y=440,s='M0 440',m='';const crash={24:120,46:80,58:70,76:130,92:95,104:60};for(let i=1;i<=120;i++){const d=crash[i];if(d){m+=L(`M${i*10-10} ${y.toFixed(0)}V20`,1.5,.7,'var(--dn)','stroke-dasharray="4 7"')+C(i*10-10,y.toFixed(0),8,1,'var(--dn)');y+=d}else y-=6.6+(r()-.5)*15;y=Math.max(40,Math.min(460,y));s+=`L${i*10} ${y.toFixed(0)}`}return F(s+`V${H}H0Z`,.12)+L(s,4)+m},
// 長短周期疊加
()=>[[900,150,5,1],[330,70,3,.75],[130,34,2,.55],[52,14,1.5,.45]].map(([p,a,w,o])=>L(curve(x=>250-a*Math.sin(x/p*6.283+1)),w,o)).join('')+L(curve(x=>250-150*Math.sin(x/900*6.283+1)-70*Math.sin(x/330*6.283+1)*.8-34*Math.sin(x/130*6.283+1)*.8,0,W,5),4,1,'var(--ink)')
];
export const scene=(i,cls='',pos='xMidYMid')=>`<svg class="sc ${cls}" viewBox="0 0 ${W} ${H}" preserveAspectRatio="${pos} slice" aria-hidden="true">${grid}${S[i%S.length]()}</svg>`;
export const PLACE=['MICRO','MACRO','MONEY','ASSETS','RISK','GLOBAL','TECH','CRYPTO','HISTORY','CYCLES'];
