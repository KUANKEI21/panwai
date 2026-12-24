// 剖開的城市：價格是外牆上的數字，每上一堂拆開一塊外牆。十座樓，一堂課一間房
import{esc}from'./util.js';import{V,N,rnd,f,R,P,C,L,T,G,m,tb,bag}from'./rooms.js';
export const drawn=id=>Object.hasOwn(V,id);
const wallC=['#f3e3c6','#e6dcc8','#e4ddc4','#e2d6c8','#d3dae2','#d5e2e6','#cfe0de','#5a4c44','#e8d8bc','#cfcbe2'];
const room=(id,p)=>R(0,0,160,120,wallC[p])+(V[id]?V[id]():C(80,14,8,'#ffe9b0')+tb(56,48)+m(40,'#5b7a8f',{a:'f'})+m(122,'#a65b4b',{l:1}))+R(0,112,160,8,'#000','opacity=".28"');
/* 一格：open 0–1（捲閘升起多少）、done、cur */
const cell=(x,y,k,q,p)=>{const o=q.done?1:q.cur?Math.max(.16,q.open||0):0,h=120*(1-o),dark=p===7;return`<a href="#lesson/${q.id}" class="rm${q.done?' on':''}${q.cur?' cur':''}" aria-label="第 ${q.n} 堂 ${esc(q.q)}"><title>第 ${q.n} 堂　${esc(q.q)}</title><g transform="translate(${f(x)} ${f(y)}) scale(${k})"><svg width="160" height="120" viewBox="0 0 160 120" overflow="hidden">${o>0?room(q.id,p):''}<g class="sh" style="--h:${f(h)}px">${o<1?R(0,0,160,h,dark?'#6b5a4c':'#cfd3cc')+(o?'':`<g opacity="${dark?.4:.34}">${V[q.id]()}</g>`)+N(Math.ceil(h/8)).map(i=>R(0,i*8+6,160,1.6,'#000',`opacity="${dark?.28:.13}"`)).join('')+(o?R(0,h-6,160,6,dark?'#3a2f28':'#8f958e'):'')+(o<.5?R(o?56:4,o?h*.5-17:4,o?48:34,o?30:24,dark?'#3a2f28':'#f7f8f3','rx="2"')+T(o?80:21,o?h*.5-1.5:16.5,o?19:16,dark?'#f0c878':'#3b4a48',q.n):''):''}</g></svg>${q.cur?'<rect class="ring" x="-4" y="-4" width="168" height="128" fill="none" stroke="#ffcf3f" stroke-width="7"/>':''}</g></a>`};
/* 十座樓。rooms：每間房左上角；K 房間倍率；CUT 是剖面切到的牆，整站的招牌顏色 */
const CUT='#c8432b',CUT2='#9d3020';
export const PLACE=['街市大樓','屋邨天台','中央銀行','交易所','保險行','貨櫃碼頭','數據中心','礦場','舊報館','山頂天文台'],HOUR=['清晨六點','早上八點','早上十點','中午十二點','下午兩點','下午四點','傍晚六點','黃昏七點','晚上九點','深夜十二點'];
export const SKY=[['#f7c9a0','#fbe6c8'],['#a9d3e0','#e6f0e6'],['#8cc3da','#dceee8'],['#7db8d6','#d2e8ee'],['#8a9fae','#c9d3d4'],['#8fc0c4','#f0e2bc'],['#7d86b8','#f0b8a0'],['#c0708a','#f7b070'],['#2c3763','#6d5f8e'],['#141c40','#3d3f78']];
const grid=(n,c)=>N(n).map(i=>[i%c,Math.floor(i/c)]);
const B=[
 {c:5,n:13,row:[4,4,5]},{c:4},{c:5},{c:6},{c:3},{c:4},{c:3},{mine:1},{c:3},{c:3}];
const plan=(i,n)=>{const W=176,H=138;if(B[i].mine)return{cells:N(n).map(k=>{const l=k>>1,s=k%2;return[s?1000+(l%2?44:0):440-(l%2?44:0),396+l*150]}),x0:380,x1:1220,top:360,bot:396+Math.ceil(n/2)*150};
 const c=B[i].c,rows=B[i].row||(()=>{const r=[];let q=n;while(q>0){r.unshift(Math.min(c,q));q-=c}return r})();const h=rows.length*H,bot=i===2?860:800,top=bot-h,w=c*W,x0=800-w/2,cells=[];let k=0;rows.forEach((m0,ri)=>{const x=800-m0*W/2;for(let j=0;j<m0;j++)cells.push([x+j*W+8,top+ri*H+9])});return{cells,x0,x1:x0+w,top,bot,rows,W,H}};
export const VB=(i,n)=>{const p=plan(i,n);return B[i].mine?[0,0,1600,p.bot+60]:[0,Math.min(0,p.top-190),1600,900-Math.min(0,p.top-190)]};
export const at=(i,n,k)=>{const c=plan(i,n).cells[k];return[c[0]+80,c[1]+60]};
const cloud=(x,y,k,o=.8)=>P(`M${x} ${y}q${8*k}-${16*k} ${28*k}-${12*k} ${10*k}-${22*k} ${38*k}-${8*k} ${26*k}-${4*k} ${28*k} ${20*k}Z`,'#fff',`opacity="${o}"`);
let uid=0;
/* 畫一座樓。q：每堂 {id,n,q,done,cur,open}；price：外牆上的真實報價 */
export function tower(i,q,price){const p=plan(i,q.length),u='c'+(++uid),r=rnd(50+i*7),[vx,vy,vw,vh]=VB(i,q.length),gy=p.bot;let s=`<defs>${G(u+'s',...SKY[i])}${G(u+'g','#8b9088','#6d736c')}${G(u+'k','#7a5a48','#4b372e')}</defs>`+R(-400,vy-400,2400,gy-vy+420,`url(#${u}s)`);
 if(i===8||i===9)s+=N(70).map(()=>C(r()*1600,vy+r()*460,1+r()*1.5,'#fff','opacity=".8"')).join('')+C(1330,vy+170,46,'#f7efd2');else if(i===7)s+=C(1290,250,70,'#fff0c4');else s+=C(i<2?1300:1180-i*60,vy+150,48,'#fff8dc')+cloud(i?120:20,vy+(i?170:60),2)+cloud(1080,vy+250,1.6,.6);
 // 遠處的城市，淡色
 let x=-60;if(!B[i].mine)while(x<1700){const w=60+r()*90,h=90+r()*260;s+=R(x,gy-h,w,h+10,SKY[i][0],'opacity=".55"');x+=w+r()*20}
 const cells=q.map((e,k)=>cell(...p.cells[k],1,e,i)).join('');
 if(B[i].mine){s+=P('M-400 330 60 250 340 330 640 280 980 330 1300 240 2000 330V420H-400Z','#8a5a66')+R(-400,330,2400,1400,`url(#${u}k)`)+P('M-400 330H2000V350Q1400 372 800 350T-400 352Z','#6f7a48')+N(44).map(()=>{const a=r()*1600,b=400+r()*700,k=8+r()*18;return P(`M${f(a)} ${f(b)}l${f(k)}-${f(k*.6)} ${f(k)} ${f(k*.7)}-${f(k*.8)} ${f(k*.7)}Z`,r()>.8?'#e9a43c':'#3d2c25',`opacity="${r()>.5?.7:.4}"`)}).join('');
  s+=R(776,330,48,gy-330,'#241a17')+L(`M788 120V${gy-40}M812 120V${gy-40}`,'#8f8478',2.4)+R(764,gy-90,72,60,'#d9a03c')+R(772,gy-82,56,34,'#3a2f28')+m(800,'#5b8aa8',{y:gy-32,s:.9,h:'#e9b43c'});
  p.cells.forEach(([cx,cy])=>{const l=cx<800;s+=R(l?cx+160:824,cy+82,l?776-cx-160:cx-824,38,'#241a17')+R(l?cx+160:824,cy+116,l?776-cx-160:cx-824,5,CUT)+R(cx-9,cy-9,178,138,CUT)});
  s+=L('M700 332 780 90M900 332 820 90M720 270H880M742 210H858M720 270 858 210M880 270 742 210',CUT2,11)+C(800,96,36,'none',`stroke="${CUT}" stroke-width="9"`)+C(800,96,7,CUT2)+R(1000,262,190,70,'#e8dcc0')+P('M984 264 1095 214 1206 264Z',CUT2)+N(4).map(k=>R(1018+k*42,282,24,24,'#ffd98a')).join('')+bag(620,332,2)+bag(580,332,1.6);return wrap(s+cells,[vx,vy,vw,vh])}
 // 地面以下
 s+=R(-400,gy,2400,500,`url(#${u}g)`)+R(-400,gy,2400,9,'#d8d6c8');if(i===2)s+=R(-400,722,p.x0+400-6,200,'#8a7a5c')+R(p.x1+6,722,1200,200,'#8a7a5c')+R(-400,716,p.x0+400-6,9,'#d8d6c8')+R(p.x1+6,716,1200,9,'#d8d6c8');
 // 剖面：樓板和牆塗實
 let yy=p.top;(p.rows||[]).forEach(c=>{const w=c*p.W;s+=R(800-w/2-10,yy-9,w+20,p.H+18,CUT);yy+=p.H});
 const tw=p.rows[0]*p.W,l=800-tw/2-10,rr=800+tw/2+10,t=p.top-9,wd=rr-l;
 s+=[()=>P(`M${l-30} ${t}Q${l+wd/2} ${t-190} ${rr+30} ${t}Z`,CUT)+P(`M${l+6} ${t}Q${l+wd/2} ${t-152} ${rr-6} ${t}Z`,'#bfe0de')+N(7).map(k=>L(`M${l+wd*(k+1)/8} ${t}V${t-[42,64,74,77,74,64,42][k]}`,CUT2,5)).join(''),
  ()=>N(3).map(k=>R(l+30+k*wd/3,t-60,70,60,'#9aa7a4')+L(`M${l+60+k*wd/3} ${t-60}v-40m-16 10h32`,'#5e6a68',4)).join('')+L(`M${l+110} ${t-30}Q${800} ${t-8} ${rr-60} ${t-30}`,'#5e6a68',2)+N(9).map(k=>P(`M${l+140+k*50} ${t-24}h24v26h-24Z`,['#e0a83c','#fff','#5b8aa8'][k%3])).join(''),
  ()=>P(`M${l-40} ${t}L800 ${t-130} ${rr+40} ${t}Z`,CUT)+P(`M${l+40} ${t-10}L800 ${t-106} ${rr-40} ${t-10}Z`,'#f0e6d0')+C(800,t-46,30,CUT2)+T(800,t-45,34,'#f7d778','圓')+R(796,t-196,7,70,'#5e6a68')+P(`M803 ${t-194}h66l-14 18 14 18h-66Z`,'#2f7a6a')+[l-34,rr+6].map(a=>R(a,t+10,28,704-t,'#f0e6d0')+N(3).map(k=>R(a+5+k*8,t+22,3,680-t,'#cbbf9f')).join('')+R(a-6,t,40,14,'#e0d3b4')+R(a-6,700,40,18,'#e0d3b4')).join(''),
  ()=>P(`M${l-20} ${t}V${t-50}H${rr+20}V${t}Z`,CUT)+N(12).map(k=>L(`M${l+30+k*wd/12} ${t-12}V${t-40}`,k%3?'#ffd98a':'#8fe0b0',9)).join(''),
  ()=>P(`M${l-60} ${t}Q800 ${t-230} ${rr+60} ${t}Q${rr-10} ${t-24} ${800+wd/4} ${t}Q800 ${t-26} ${800-wd/4} ${t}Q${l+10} ${t-24} ${l-60} ${t}Z`,'#2f5d73')+R(796,t-150,8,24,'#2a2320'),
  ()=>L(`M${rr+90} ${gy}V${t-140}M${l-120} ${t-140}H${rr+190}M${rr+90} ${t-190}L${l-110} ${t-140}M${rr+90} ${t-190}L${rr+180} ${t-140}`,'#e0a83c',14)+L(`M${l+80} ${t-134}V${t-30}`,'#5e6a68',4)+R(l+30,t-34,100,34,'#5b8aa8'),
  ()=>N(3).map(k=>R(l+20+k*wd/3,t-54,wd/3-50,54,'#5e6a88')+C(l+wd/6+k*wd/3-6,t-28,17,'#3a4260')).join(''),()=>'',
  ()=>P(`M${l-16} ${t}V${t-34}H${rr+16}V${t}Z`,CUT)+R(700,t-118,200,84,'#f0e6d0')+T(800,t-75,44,'#1c2b2a','日報'),
  ()=>P(`M${l-10} ${t}A${wd/2+10} ${wd/2+10} 0 0 1 ${rr+10} ${t}Z`,'#e8e4f0')+P(`M790 ${t-wd/2-6}h70l-20 ${wd/2}h-60Z`,'#1c2348')+`<g transform="rotate(28 830 ${t-150})">${R(812,t-330,40,200,'#e0a83c','rx="4"')}</g>`][i]();
 if(i===0){const w=(p.x1-p.x0+60)/10;s+=cells;s+='';const y=p.top+2*p.H-22;s+=N(10).map(k=>P(`M${p.x0-30+k*w} ${y}h${w}v20q${-w/2} 14 ${-w} 0Z`,k%2?'#fff3e0':'#2f7a6a')).join('')+R(p.x0-30,y-5,w*10,6,'#1f5648')}else s+=cells;
 // 外牆上的數字
 if(price)s+=`<g transform="translate(${p.x1+(p.rows.at(-1)<p.rows[0]?0:0)+64} ${gy-330})" pointer-events="none">${R(-54,44,60,9,'#5e6a68')}${R(-54,170,60,9,'#5e6a68')}${R(6,0,176,216,'#13322f','rx="4"')}${R(14,8,160,200,'none','stroke="#ffcf3f" stroke-width="2.5"')}${T(94,48,26,'#f7f8f3',price[0])}${T(94,112,price[1].length>7?34:42,'#ffcf3f',price[1])}${T(94,168,26,price[2][0]==='-'||price[2][0]==='−'?'#ff9d86':'#8fe0b0',price[2])}</g>`;
 // 街上的人
 if(i!==2)s+=[p.x0-190,p.x0-120,p.x1+60].map((a,k)=>m(a,['#2f5d73','#a65b4b','#6b7f55'][k],{y:gy+34,s:1.5,l:k===2})).join('');else s+=[p.x0-190,p.x0-110].map((a,k)=>m(a,['#2f3a4a','#a65b4b'][k],{y:720,s:1.5})).join('');
 return wrap(s,[vx,vy,vw,vh])}
const wrap=(s,vb)=>({s,vb});
export const svg=(t,cam,alt='',par='xMidYMid slice')=>`<svg class="cut" viewBox="${(cam||t.vb).map(v=>Math.round(v)).join(' ')}" preserveAspectRatio="${par}" role="img" aria-label="${esc(alt)}">${t.s}</svg>`;

export const roomPic=(id,p,cls='')=>`<svg class="cut rp ${cls}" viewBox="0 0 160 120" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${room(id,p)}</svg>`;
export const span=(i,n)=>{const p=plan(i,n),v=VB(i,n);return B[i].mine?[330,0,950,v[3]]:[p.x0-150,p.top-230,p.x1-p.x0+430,p.bot-p.top+330]};
