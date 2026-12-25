/* The film. One lamp, two flames, a palace of mirrors: 100 beats a minute, every moment is worked out from the time alone,
   so any part can be drawn on its own. Change the words, dates and colours in the first block. */
const DAYS=[['Paath','Friday','16 April'],['DJ Night','Monday','19 April'],['Bandoli','Tuesday','20 April'],['Barat','Wednesday','21 April'],['Reception & Dinner','Friday','23 April']];
const ROOMS=[
 {n:'front',bars:4,pic:'names',wall:'#7b1230',niche:'#470a1e',glass:['#ea1a40','#ffa21f','#11a866'],sky:[1.42,1.36,1.36],amb:[.58,.48,.46],
  say:[[402,[['21 April 2027','title',27]],3.9],[486,[['They say one small lamp','body',19.5],['can light a whole Sheesh Mahal.','body',19.5]],.5,6.6]]},
 {n:'ganesh',bars:3,pic:'ganesh',wall:'#bb3c18',niche:'#84210d',glass:['#ffc23a','#fff4dc','#0b8f60'],sky:[1.12,1.06,1.02],amb:[.60,.50,.45],
  say:[[424,[['॥ श्री गणेशाय नमः ॥','hindi',27]],.7],[482,[['Every good thing','body',20],['begins with his name.','body',20]],1.3]]},
 {n:'peacocks',bars:4,pic:'peacocks',wall:'#0b6f52',niche:'#064031',glass:['#f03a7a','#ffc23a','#7fe0b0'],sky:[.68,.74,.74],amb:[.55,.56,.50],
  say:[[414,[['Ours is lit by two.','title',28]],1.5],[462,[['With the blessings of our elders,','body',17.5],['our families invite you','body',17.5],['to the wedding of','body',17.5]],3.0],[548,[['Umesh &  Taniya','title',27]],4.8],[584,[['Wednesday, 21 April 2027','date',18]],5.4]]},
 {n:'lotus',bars:3,pic:'lotus',day:0,wall:'#b8660c',niche:'#6f3a05',glass:['#e8306f','#fff4dc','#0f8f5c'],sky:[.78,.74,.66],amb:[.62,.55,.45],text:['The first lamp is for prayer.','Come and sit with us.']},
 {n:'ball',bars:3,pic:'ball',day:1,wall:'#3a2c9c',niche:'#1c1458',glass:['#ff3d9a','#38c8ff','#a46bff'],sky:[.72,.72,.98],amb:[.44,.40,.62],text:['Even a palace of mirrors','needs a disco ball.']},
 {n:'umbrella',bars:3,pic:'umbrella',day:2,wall:'#a81a5a',niche:'#6d0c3a',glass:['#ffb52e','#fff4dc','#1ab3a0'],sky:[.78,.70,.74],amb:[.60,.48,.52],text:['The umbrella goes up,','and the whole lane lights up.']},
 {n:'horse',bars:3,pic:'horse',day:3,wall:'#a01026',niche:'#610715',glass:['#ffb52e','#fff4dc','#0fa463'],sky:[.76,.72,.72],amb:[.58,.48,.46],text:['The mare is ready.','Are your dancing shoes?']},
 {n:'circles',bars:4,pic:'circles',wall:'#4d0d33',niche:'#260619',glass:['#d8274f','#e8952a','#7a4fd0'],sky:[.36,.33,.38],amb:[.36,.28,.32],
  say:[[416,[['Seven Circles','title',30]],.6]]},
 {n:'chandelier',bars:3,pic:'chandelier',day:4,wall:'#e6cfa4',niche:'#f8ebd2',glass:['#c51234','#0b8a58','#0a7462'],sky:[.86,.87,.95],amb:[1.22,1.19,1.13],day2:1,text:['Every light on, all our people','in one room. Come hungry.']},
 {n:'last',bars:7,pic:'names',wall:'#7b1230',niche:'#470a1e',glass:['#ea1a40','#ffa21f','#11a866'],sky:[1.42,1.38,1.36],amb:[.62,.51,.48],
  say:[[398,[['We are two small flames.','title',19.5],['You are our thousand mirrors.','title',19.5]],.8,7.0],[474,[['हम दो दीये,','hindi',25],['आप हमारा शीश महल','hindi',25]],2.2,7.0]]}];
const NIGHT={wall:'#1d2a55',niche:'#121a38',glass:['#b02a5c','#c08a3a','#1f8f80'],sky:[.98,1.12,1.50],amb:[.62,.70,.98]};
const SWARA=['सा','रे','ग','म','प','ध','नि'];

const W=540,H=960,u=W/390,BEAT=.6,BAR=2.4,Q=new URLSearchParams(location.search),DPR=+Q.get('dpr')||2;
const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,k)=>a+(b-a)*k,soft=x=>{x=clamp(x);return x*x*(3-2*x)},soft5=x=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10)},off=x=>1-(1-clamp(x))**3;
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255),mix3=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k)),hash=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)};
let at0=0;for(const r of ROOMS){r.t=at0;at0+=r.bars*BAR;r.end=at0}
const END=at0,REST=1.2,LIT=6*BEAT+.05;                          // the lamp catches fire on the sixth beat
const CX=W/2,PY=238*u,SILL=648*u;
const wall=mirrorWall(document.getElementById('c'));wall.size(W,H,DPR,u);
const A=archShape(CX,169*u,64*u,(64+166)*u,SILL),MORE=250*u;
{const R=room(wall,A,W,H,u,MORE);                       // tiny mirrors all over the back of the niche too
 const S=setter(),st=33*u;for(let j=0;j<40;j++)for(let i=-6;i<=6;i++){const x=CX+(i+(j&1?.5:0))*st,y=80*u+j*st*.5;if(y>SILL-14*u||Math.abs(x-CX)>158*u)continue;let near=1e9;for(let k=0;k<A.line.length;k+=2)near=Math.min(near,Math.hypot(A.line[k]-x,A.line[k+1]-y));
   const up=y<A.spring&&Math.hypot((x-CX)/(169*u),(y-A.spring)/(166*u))>.93;if(near<11*u||up||y>348*u&&y<612*u)continue;S.put(x,y,0,'kite',(j%2?1.5:2.1)*u,(j%2?1.5:2.1)*u,0,.5)}
 fill(wall,'dust',S.out);wall.setNiche(nicheMap(A,W,H));wall.setLamp(lampPicture());fill(wall,'room',R.pieces);wall.lines('room',R.lines)}
const palette=r=>{const c=h=>[...hex(h).map(v=>v**1.25),1];return new Float32Array([[.93,.96,1,0],[1,.76,.36,0],c(r.glass[0]),c(r.glass[1]),c(r.glass[2]),[.98,.70,.31,2],[1,.94,.82,3],[.15,.05,.12,1],[.93,.05,.17,1],[1,.20,.50,1],[.03,.62,.36,1],[0,.56,.62,1],[.10,.24,.92,1],[.52,.24,.86,1],[1,.52,.05,1],[.58,.86,.98,1]].flat())};
/* the DJ room changes colour on every bar */
const DISCO=[{wall:'#8f1d78',niche:'#430c40',glass:['#39d0ff','#ffd23a','#ff4fa8'],sky:[.92,.72,.92],amb:[.58,.40,.56]},{wall:'#1d57b4',niche:'#0b2560',glass:['#ff3d9a','#5ff0ff','#ffd23a'],sky:[.70,.80,1.0],amb:[.40,.46,.64]}];
[NIGHT,...ROOMS,...DISCO].forEach(r=>{r.pal=palette(r);r.ga=[...hex(r.wall),1];r.ha=[...hex(r.niche),1]});

/* ---- the pictures, in pixels of the screen */
const SIZE={names:304,ganesh:300,peacocks:304,lotus:300,ball:268,umbrella:300,horse:298,circles:300,chandelier:300};
const cut=m=>{const b=Uint8Array.from(atob(m.d),c=>c.charCodeAt(0)),v=new DataView(b.buffer),o=[];for(let i=0;i<m.n;i++){const p=i*23,q=v.getUint8(p+4)/2/127,c=[];for(let k=0;k<8;k++)c.push([v.getInt8(p+7+k*2)*q,v.getInt8(p+8+k*2)*q]);o.push({x:v.getInt16(p,true)/40,y:v.getInt16(p+2,true)/40,v:c,col:v.getUint8(p+5),part:v.getUint8(p+6)})}return o};
const blank=n=>({n,x:new Float32Array(n),y:new Float32Array(n),z:new Float32Array(n),sx:new Float32Array(n),sy:new Float32Array(n),k:new Float32Array(n).fill(1),dim:new Float32Array(n).fill(1),glow:new Float32Array(n),S:new Float32Array(n*16),col:new Uint8Array(n),part:new Uint8Array(n),rho:new Float32Array(n),order:null});
const GROUND=435;                                      // in the horse picture everything below this line is the ground
const PIC={};let seed=77;const rnd=()=>(seed=seed*48271%2147483647)/2147483647;
for(const n of['names','ganesh','peacocks','lotus','horse','circles']){
  const p=cut(MOSAIC[n]),o=blank(p.length),k=SIZE[n]*u/1000;
  p.forEach((q,i)=>{o.x[i]=CX+q.x*k;o.y[i]=PY+q.y*k;let r=0;q.v.forEach(([a,b],j)=>{o.S[i*16+j*2]=a*k;o.S[i*16+j*2+1]=b*k;r+=Math.hypot(a,b)*k/8});o.rho[i]=r;o.col[i]=q.col;o.part[i]=q.part;o.sx[i]=(rnd()-.5)*.44;o.sy[i]=(rnd()-.5)*.44});
  const low=l=>n=='horse'&&Math.min(...l.filter((_,i)=>i&&!(i%2)))>GROUND,gold=l=>({w:l[0]*k,p:l.slice(1).map((v,i)=>i%2?PY+v*k:CX+v*k)});
  wall.group('w-'+n,0);wall.lines('w-'+n,MOSAIC[n].l.filter(l=>!low(l)).map(gold));if(n=='horse'){wall.group('ground',0);wall.lines('ground',MOSAIC[n].l.filter(low).map(gold))}
  PIC[n]={o,at:()=>o};
}
const dhol=cut(MOSAIC.dhol||{n:0,d:''}).map(p=>({...p,tx:rnd()-.5,ty:rnd()-.5}));
for(const[n,make,turn]of[['ball',mirrorBall,1.25],['umbrella',()=>umbrella(dhol),.75],['chandelier',chandelier,.42]]){
  const s=make(),o=blank(s.T.length),k=SIZE[n]*u/1000;s.T.forEach((t,i)=>{o.col[i]=t.col});o.order=Uint16Array.from(s.T,(_,i)=>i);let last=-1;
  PIC[n]={o,s,spin:t=>t*turn,at(t){if(last===t)return o;last=t;s.pose(t*turn,o,s.hide);for(let i=0;i<o.n;i++){o.x[i]=CX+o.x[i]*k;o.y[i]=PY+o.y[i]*k;let r=0;for(let j=0;j<16;j+=2){o.S[i*16+j]*=k;o.S[i*16+j+1]*=k;r+=Math.hypot(s.T[i].v[j/2][0],s.T[i].v[j/2][1])*k/8}o.rho[i]=r}
    const z=o.z;o.order.sort((a,b)=>z[a]-z[b]);return o}};
}
const NMAX=Math.max(...Object.values(PIC).map(p=>p.o.n));wall.group('pic',NMAX);
/* who flies where: both pictures are sorted round the middle, so the whole swarm turns together */
const FLY=ROOMS.map((r,k)=>{if(!k)return null;const a=PIC[ROOMS[k-1].pic].at(r.t),b=PIC[r.pic].at(r.t),n=Math.max(a.n,b.n);
  const sort=o=>Array.from({length:o.n},(_,i)=>i).sort((i,j)=>Math.atan2(o.y[i]-PY,o.x[i]-CX)-Math.atan2(o.y[j]-PY,o.x[j]-CX)),spread=s=>{const m=new Int32Array(n).fill(-1);s.forEach((v,j)=>m[Math.floor(j*n/s.length)]=v);return m};
  return{n,a:spread(sort(a)),b:spread(sort(b))}});
const FLIGHT=1.62,BEFORE=.62;

/* ---- words */
const FONT={title:'900 $px "Elsie Swash Caps"',body:'500 $px Alegreya',date:'700 $px Alegreya',hindi:'400 $px "Rozha One"'};
function ink(text,style,size,bright){
  const px=size*u*DPR,c=document.createElement('canvas'),x=c.getContext('2d'),f=FONT[style].replace('$',px);x.font=f;const w=Math.ceil(x.measureText(text).width+px*.9),h=Math.ceil(px*1.75);
  c.width=w;c.height=h;x.font=f;x.textAlign='center';x.textBaseline='middle';const g=x.createLinearGradient(0,h*.24,0,h*.76);
  const gold=style=='title'||style=='hindi';(bright?(gold?['#b3142f','#7a0c22']:['#4a0b1c','#4a0b1c']):gold?['#fff0c4','#f3b14a']:['#fff5e2','#fbe6c6']).forEach((q,i)=>g.addColorStop(i,q));
  if(!bright){x.shadowColor='rgba(28,0,10,.75)';x.shadowBlur=px*.28}x.fillStyle=g;x.fillText(text,w/2,h/2);if(!bright){x.shadowBlur=px*.10;x.fillText(text,w/2,h/2)}
  return{c,w:w/DPR,h:h/DPR};
}
const SAY=[];                                          // {c,w,h,x,y,on,off}
const put=(text,style,size,y,on,end,bright,x=CX)=>{const i=ink(text,style,size,bright);SAY.push({...i,x,y:y*u,on,off:end,bright,own:bright?.6:style=='title'||style=='hindi'?.92:.96});return SAY[SAY.length-1]};
function words(){
  for(const r of ROOMS){const b=r.day2;
    if(r.day!=null){const[a,d,m]=DAYS[r.day];put(a,'title',a.length>12?28:33,422,r.t+.55,r.end-.55,b);put(`${d}, ${m}`,'date',20,461,r.t+.85,r.end-.5,b);r.text.forEach((s,i)=>put(s,'body',19.5,506+i*25,r.t+1.25+i*.25,r.end-.45,b))}
    for(const[y,rows,on,end]of r.say||[])rows.forEach(([s,st,size],i)=>put(s,st,size,y+i*(st=='title'?30:st=='hindi'?36:24.5),r.t+on+i*.28,end?r.t+end:r.end-.5,b))}
  // seven notes, one for each circle, then the last line
  const c=ROOMS.find(r=>r.n=='circles');SWARA.forEach((s,i)=>{put(s,'hindi',22,466,c.t+(1+i*2)*BEAT,c.end-.35,0,CX+(i-3)*38*u).note=1});put('Two flames become one light.','body',20,512,c.t+9*BEAT,c.end-.35);
  // the last page: all five days
  const l=ROOMS[ROOMS.length-1],t0=l.t+7.5;put('Keep these days for us','title',22,356,t0,1e9);
  DAYS.forEach(([a,d,m],i)=>{const y=396+i*33,p=put(a,'date',19,y,t0+.3+i*.22,1e9),q=put(`${d.slice(0,3)}, ${m}`,'body',18.5,y,t0+.4+i*.22,1e9);p.x=CX-142*u+p.w/2-19*u*.45;q.x=CX+142*u-q.w/2+18.5*u*.45});
  put('2027','title',22,396+5*33+4,t0+1.6,1e9);
}

/* ---- the two lamps: place, flame, bowl. y and x in units, x from the middle */
const TAU=Math.PI*2;
const LAMP={
 front:t=>{const a=clamp((t-4.6)/5)*TAU*.92,k=soft((t-4.5)/1.6);return[[mix(0,-150*Math.sin(a),k),mix(634,240+150*Math.cos(a)*1.02,soft((t-4.5)/1.5)),1,1],[0,634,0,0]]},
 ganesh:t=>{const a=-t/7.2*TAU*2+.6;return[[-126*Math.sin(-a),240+124*Math.cos(-a),1,1],[0,634,0,0]]},
 peacocks:t=>{const s=soft((t-2.0)/1.7),b=Math.sin(t*.9)*16;return[[mix(mix(-60,-31,soft((t+.2)/1.2)),-147,s),mix(mix(560,598,soft((t+.2)/1.3)),300+b,s),1,1],[mix(31,147,s),mix(634,300+b,s),soft((t-1.35)/.45),soft((t+.3)/.6)]]},
 lotus:t=>[[0,184+Math.sin(t*1.6)*3,1,1],[0,634,1,1]],
 ball:t=>{const a=t/BAR*TAU;return[[150*Math.cos(a),236+70*Math.sin(a*2),0,0],[-150*Math.cos(a),236-70*Math.sin(a*2),0,0]]},
 umbrella:t=>{const b=Math.abs(Math.sin(t/BEAT*Math.PI))*9;return[[-146,352-b,1,1],[146,352-b,1,1]]},
 horse:t=>{const b=Math.abs(Math.sin(t/BEAT*Math.PI))*10;return[[-112,152-b,1,1],[147,300-b,1,1]]},
 circles:t=>{const k=clamp((t-BEAT)/(14*BEAT)),n=k*7,ring=7-Math.min(6,Math.floor(n))-soft((n%1-.72)/.28)*(n<7?1:0),r=(k>=1?0:Math.max(0,132+(ring-1)*54))*.3,a=n*TAU-Math.PI/2,j=soft((t-14.2*BEAT)/(.8*BEAT));
   const rr=mix(k<=0?137:r,0,j);return[[rr*Math.cos(a),238+rr*Math.sin(a),1,0],[-rr*Math.cos(a),238-rr*Math.sin(a),1,0]]},
 chandelier:t=>[[-70+Math.sin(t)*30,170,0,0],[70+Math.sin(t)*30,250,0,0]],
 last:t=>[[-34,634,1,1],[34,634,1,1]]};
/* where the light on the mirrors comes from, when it is not the lamps */
const KEY={last:t=>{const a=t/9.6*TAU+1;return[[150*Math.cos(a),240+120*Math.sin(a),.46],[-150*Math.cos(a),240-120*Math.sin(a),.46]]},chandelier:t=>[[-90+Math.sin(t*.8)*50,190,.30],[90-Math.sin(t*.8)*50,240,.30]]};
const HUE={ball:t=>[[1,.22,.62],[.18,.70,1]],chandelier:()=>[[1,.84,.60],[1,.88,.68]]};
const roomAt=t=>{let k=ROOMS.length-1;while(k&&t<ROOMS[k].t)k--;return k};
/* every change of colour starts somewhere and runs over the wall like a ring in water */
const EV=[{t:0,a:NIGHT,b:NIGHT},{t:LIT+.25,a:NIGHT,b:ROOMS[0],x:CX,y:SILL-30*u}];
ROOMS.forEach((r,k)=>{if(k)EV.push({t:r.t-(r.n=='chandelier'?.34:.12),fast:r.n=='chandelier',a:EV[EV.length-1].b,b:r,at:r.n=='chandelier'||r.n=='ball'?null:1});if(r.n=='ball')DISCO.forEach((d,i)=>EV.push({t:r.t+(i+1)*BAR-.04,a:i?DISCO[i-1]:r,b:d,fast:1}))});
function lampsAt(t){
  const k=roomAt(t),r=ROOMS[k],f=(q,x)=>LAMP[q.n](x-q.t),now=f(r,t);let a=now;
  const next=ROOMS[k+1],j=next?soft5((t-next.t+.45)/1.1):0,p=ROOMS[k-1],i=p?soft5((t-r.t+.45)/1.1):1,blend=(x,y,m)=>x.map((l,n)=>l.map((v,q)=>mix(v,y[n][q],m)));
  if(next&&j>0)a=blend(now,f(next,t),j);else if(p&&i<1)a=blend(f(p,t),now,i);
  a=a.map(l=>[...l]);if(t<LIT+.6)a[0][2]*=soft((t-LIT)/.6);
  return a.map(([x,y,p,b])=>({x:CX+x*u,y:y*u,p,b}));
}

/* ---- one moment of the film */
const I0=[0,0,1,0];
function frame(t){
  const k=roomAt(t),r=ROOMS[k],lt=t-r.t,ev=EV.reduce((m,e)=>e.t<=t?e:m),w=soft((t-ev.t)/(ev.fast?.7:1.5));
  const ll=lampsAt(t),beat=(t/BEAT)%1,thump=beat<.1?soft(beat/.1):Math.exp(-(beat-.1)*5.5),L=[],C=[],flick=i=>1+.07*Math.sin(t*13+i*2)+.05*Math.sin(t*23.7+i);
  const party=k==4?soft(lt/.8)*soft((r.end-t)/.35):0;
  // where the light on the mirrors comes from in room n; between two rooms it glides
  const lit=(n,l,i)=>{const q=ROOMS[Math.max(n,0)],v=KEY[q.n]&&KEY[q.n](t-q.t)[i];return{x:v?CX+v[0]*u:l.x,y:v?v[1]*u:l.y-18*u,p:v?v[2]:Math.max(l.p,n==4?1:0),r:n==4?90:128,c:HUE[q.n]?HUE[q.n](t-q.t)[i]:i?[1,.80,.60]:[1,.84,.55]}};
  const m=k?soft(lt/(k==4?.45:1)):1;
  ll.forEach((l,i)=>{const a=lit(k-1,l,i),b=lit(k,l,i);L.push(mix(a.x,b.x,m),mix(a.y,b.y,m),mix(a.r,b.r,m)*u,mix(a.p,b.p,m)*flick(i));C.push(...mix3(a.c,b.c,m))});const both=L[3]+L[7],q=1.12*(both>1?mix(1,1.42/both,clamp(both-1)):1);L[3]*=q;L[7]*=q;
  // camera: a slow push in, a pull back at the end, a pulse on the beat in the DJ room
  const near=n=>{const q=ROOMS[n],x=t-q.t,d=q.end-q.t;return n==0?mix(.64,1,soft5(x/5.6))+.012*soft((x-5.6)/4):n==7?1+.05*soft(x/8):n==9?mix(1,.93,soft((x-12.5)/4.5)):1+.022*clamp(x/d,0,1.2)};
  let z=near(k),cy=k?H/2:mix(H*.455,H/2,soft5(t/5.6));const nx=ROOMS[k+1],jn=nx?soft5((t-nx.t+.5)/1.3):0;if(jn>0)z=mix(z,near(k+1),jn);else if(k&&lt<.8)z=mix(near(k-1),z,soft5((lt+.5)/1.3));
  if(k==4)z+=.016*thump*soft((r.end-t)/.3);
  const amb=mix3(ev.a.amb,ev.b.amb,w),sky=mix3(ev.a.sky,ev.b.sky,w),flash=k==8?Math.exp(-lt*2.6):k==7?soft((lt-14.3*BEAT)/(1.7*BEAT))**2:0;
  const ivory=k==8?1:k==9?1-soft(lt/1.3):0;               // in the bright room only the lamps glow, not the wall
  const s={t,L,C,amb,sky,wave:[ev.x??(ev.at?lampsAt(ev.t)[0].x:CX),ev.y??(ev.at?lampsAt(ev.t)[0].y:PY),ev.t?(t-ev.t)*(ev.fast?1050:620)*u+1:0,110*u],party:[party,t*1.5,CX,PY],gold:[1.1,.80,.40],
    ga:ev.a.ga,gb:ev.b.ga,ha:ev.a.ha,hb:ev.b.ha,glow:mix(.50,.34,ivory),cut:mix(.72,1.55,ivory),flash,flashAt:[CX,PY],cam:[CX,cy,z],paint(){scene(this,t,k,r,lt,ll,ev,thump)}};
  return wall.draw(s);
}
const ALL=[];
function scene(s,t,k,r,lt,ll,ev,thump){
  const pa=ev.a.pal,pb=ev.b.pal,ground=mix3(ev.a.ha.slice(0,3),ev.b.ha.slice(0,3),soft((t-ev.t)/1.2));
  wall.goldLines(s,'room',I0,1);wall.pieces(s,'dust',I0,pa,pb,ground);wall.pieces(s,'room',I0,pa,pb,mix3(ev.a.ga.slice(0,3),ev.b.ga.slice(0,3),soft((t-ev.t)/1.2)));
  // the picture, standing still or on its way to the next one
  const next=ROOMS[k+1],going=next&&t>next.t-BEFORE,coming=k&&t<r.t-BEFORE+FLIGHT,X=[0,0,1,0];
  const wire=(n,x,show)=>{if(MOSAIC[n]&&show>0){wall.goldLines(s,'w-'+n,x,show);if(n=='horse')wall.goldLines(s,'ground',I0,show)}};
  // a horse trots, the names move up for the dates
  const move=(px,py,z,turn,dx,dy)=>{const c=Math.cos(turn),q=Math.sin(turn);return[px+dx-z*(c*px-q*py),py+dy-z*(q*px+c*py),z,turn]};
  let still=X;if(r.n=='horse'){const e=soft((lt-1.02)/.5)*soft((r.end-t-.64)/.3),h=lt/BEAT;still=move(CX,PY+140*u,1,Math.sin(h*Math.PI)*.028*e,0,-Math.abs(Math.sin(h*Math.PI))*7*u*e)}
  if(r.n=='last'){const e=soft((lt-7.0)/1.1);still=move(CX,PY,mix(1,.80,e),0,0,-38*u*e)}
  const l=wall.lists.pic;l.dirty=3;let n=0;
  const write=(i,x,y,turn,size,sx,sy,flip,glow,col,q1,q2,rho)=>{const m=i*8;l.M[m]=x;l.M[m+1]=y;l.M[m+2]=turn;l.M[m+3]=size;l.M[m+4]=sx;l.M[m+5]=sy;l.M[m+6]=flip;l.M[m+7]=glow;const c=i*4;l.I[c]=col;l.I[c+1]=q1;l.I[c+2]=q2;l.I[c+3]=rho};
  const shine=(w,o,i)=>{let g=(o.dim[i]-1)*.12;if(w.n=='circles'&&o.part[i]){const f=o.part[i],from=BEAT+(7-f)*2*BEAT,a=((Math.atan2(o.y[i]-PY,o.x[i]-CX)+Math.PI/2)/Math.PI%1+1)%1,p=t-w.t-from-a*BEAT;if(p>0)g=.30+.75*Math.exp(-p*3.4)+.05*Math.sin(t*5+i)}
    if(w.n=='ball')g+=.10*thump;return g};
  const sway=(o,i)=>[o.sx[i]+Math.sin(t*1.1+hash(i)*40)*.035,o.sy[i]+Math.cos(t*.9+hash(i+.37)*40)*.035],rank=o=>{const v=new Float32Array(o.n);for(let j=0;j<o.n;j++)v[o.order?o.order[j]:j]=j/o.n;return v};
  if(going||coming){
    const f=FLY[going?k+1:k],T0=ROOMS[going?k+1:k].t-BEFORE,a=PIC[ROOMS[going?k:k-1].pic].at(t),b=PIC[ROOMS[going?k+1:k].pic].at(t),lx=ll[0].x,ly=ll[0].y,p=(t-T0);
    const ra_=ROOMS[going?k:k-1],rb_=ROOMS[going?k+1:k];wire(ra_.pic,X,1-p/.35);wire(rb_.pic,X,(p-1.04)/.56);n=f.n;
    // every piece leaves exactly as it stood and arrives exactly as it will stand
    const za=rank(a),zb=rank(b),way=[];
    for(let i=0;i<n;i++){const ia=f.a[i],ib=f.b[i],h1=hash(i),h2=hash(i+.37),h3=hash(i+.71),A0=ia<0?[0,0]:sway(a,ia),B0=ib<0?[0,0]:sway(b,ib);
      const xa=ia<0?lx:a.x[ia],ya=ia<0?ly:a.y[ia],xb=ib<0?lx:b.x[ib],yb=ib<0?ly:b.y[ib],ka=ia<0?0:a.k[ia],kb=ib<0?0:b.k[ib];
      const ra=Math.hypot(xa-CX,ya-PY),rb=Math.hypot(xb-CX,yb-PY),aa=Math.atan2(ya-PY,xa-CX);const ab=Math.atan2(yb-PY,xb-CX);
      const d=.26*h1+.24*(1-clamp(ra/(160*u))),e=soft5((p-d)/(FLIGHT-.5)),arc=Math.sin(Math.PI*e);
      const da=((ab-aa)%TAU+TAU*1.5)%TAU-Math.PI,q=aa+da*e+arc*(1.1+h2*.9),R=mix(ra,rb,e)+arc*(34+120*h3)*u*(h2>.5?1:.55);
      const x=CX+Math.cos(q)*R,y=PY+Math.sin(q)*R*(1+.06*arc),half=e>.5,o=half?b:a,j=half?ib:ia;
      way.push([mix(ia<0?.5:za[ia],ib<0?.5:zb[ib],e),ia,ib,e,x,y,arc*(h1-.5)*5,mix(ka,kb,e)*(1+arc*(.25+.9*h3*h3)),mix(A0[0],B0[0],e),mix(A0[1],B0[1],e),e*Math.PI*(2+Math.floor(h2*3)),arc*.10+mix(ia<0?0:shine(ra_,a,ia),ib<0?0:shine(rb_,b,ib),e),j<0?(half?a.col[ia]:b.col[ib]):o.col[j],mix(hash(ia<0?i:ia),hash(ib<0?i:ib),e),mix(hash((ia<0?i:ia)+.37),hash((ib<0?i:ib)+.37),e),mix(ia<0?b.rho[ib]:a.rho[ia],ib<0?a.rho[ia]:b.rho[ib],e)])}
    way.sort((p,q)=>p[0]-q[0]).forEach(([,ia,ib,e,...v],w)=>{for(let c=0;c<16;c++)l.S[w*16+c]=mix(ia<0?b.S[ib*16+c]:a.S[ia*16+c],ib<0?a.S[ia*16+c]:b.S[ib*16+c],e);write(w,...v)});
  }else{
    const o=PIC[r.pic].at(t);n=o.n;wire(r.pic,still,1);const rides=r.n=='horse',gy=PY+GROUND*SIZE.horse*u/1000,c0=still[2]*Math.cos(still[3]),n0=still[2]*Math.sin(still[3]);
    for(let s_=0;s_<n;s_++){const i=o.order?o.order[s_]:s_,q=sway(o,i);for(let c=0;c<16;c++)l.S[s_*16+c]=o.S[i*16+c];
      const px=o.x[i],py=o.y[i],up=rides&&py<gy;write(s_,up?still[0]+c0*px-n0*py:px,up?still[1]+n0*px+c0*py:py,up?still[3]:0,o.k[i],q[0],q[1],0,shine(r,o,i),o.col[i],hash(i),hash(i+.37),o.rho[i])}
    if(rides)still=X;
  }
  l.n=n;const x=going||coming?X:still;wall.pieces(s,'pic',x,pb,pb,ground);
  const tw=t<LIT?.0:1;wall.glints(s,'dust',I0,tw*.7);wall.glints(s,'room',I0,tw);wall.glints(s,'pic',x,tw);
  // words
  const list=[];for(const q of SAY){if(t<q.on||t>q.off+.4)continue;list.push({...q,show:soft((t-q.on)/.95),a:1-soft((t-q.off)/.4),light:(q.bright?.69:q.own)*(q.note?.8+1.2*Math.exp(-(t-q.on)*2.6):1)*(t<LIT?.80:1),sweep:t<LIT||q.bright?-9:((t*.42+q.y/H)%2.4)-.5})}
  wall.words(s,list);
  // lamps, flames, little lights on the arch
  const F=[],B=[];ll.forEach((l,i)=>{const S=(i?31:33)*u*(l.b>.02?1:.86);if(l.b>.02)B.push({x:l.x,y:l.y+S*.30,w:S*1.05,h:S*.583,r:mix(.42,1,l.p),g:mix(.46,1,l.p),b:mix(.72,1,l.p),a:l.b});
    if(l.p>.01){const v=(lampsAt(t+.02)[i].x-lampsAt(t-.02)[i].x)/.04/(300*u);F.push({x:l.x,y:l.y+S*.10,s:S*(.35+.65*l.p),p:l.p,lean:clamp(-v,-1.2,1.2),seed:.3+i*.37,hue:i})}});
  const row=(q,n)=>clamp((t-ROOMS[5].t-.6-n*.3)/.25)*(1-soft((t-ROOMS[7].t+.3)/.5))+clamp((t-ROOMS[8].t-.2-n*.05)/.3);
  A.cusps.forEach(([x,y],i)=>{const n=x<CX?7-Math.floor(i/2)*2:8-Math.floor(i/2)*2,p=row(i,n*.5);if(p>0){const d=[Math.sign(CX-x)*7*u,13*u];F.push({x:x+d[0],y:y+d[1],s:12*u,p:p*.85,lean:0,seed:i*.13+.05,hue:i%2,solid:k==8?.9:0})}});
  const c=PIC.chandelier;if(k>=7&&t>ROOMS[8].t+.7&&t<ROOMS[8].end-.35){const a=soft((t-ROOMS[8].t-.7)/.6)*soft((ROOMS[8].end-.35-t)/.3),z=SIZE.chandelier*u/1000,ct=Math.cos(-.10),st=Math.sin(-.10);for(const q of c.s.candles){const g=q.a+c.spin(t),X=q.r*Math.sin(g),Z=q.r*Math.cos(g),y0=q.y*ct-Z*st,z0=q.y*st+Z*ct,f=1900/(1900-z0);F.push({x:CX+X*f*z,y:PY+y0*f*z,s:15*u*q.s*f,p:a*(Z<0?.75:1),lean:0,seed:q.a*.31,hue:0,solid:.92})}}
  if(k==7){const f=soft((lt-.5)/.8)*(1-soft((lt-15.2*BEAT)/.3));for(const[dx,dy,z,q]of[[-9,8,27,.1],[9,8,25,.5],[0,13,42,.8]])F.push({x:CX+dx*u,y:PY+dy*u,s:z*u*(1+.45*soft((lt-10*BEAT)/2.4)),p:f*.95,lean:0,seed:q,hue:0})}
  wall.lamps(s,B);wall.flames(s,F);
  // sparks: the first one that lights the lamp, embers, the trails of the seven circles
  const K=[];const dot=(x,y,z,p,c)=>{if(p>.004)K.push([x,y,z,p,...c,0])};
  if(t>1.7&&t<LIT+.3){const e=t=>{const q=clamp((t-1.7)/(LIT-1.7)),v=q*q*(3-2*q);return[CX+Math.sin(v*9)*(1-v)*120*u+(1-v)*70*u,mix(-30*u,624*u,v**1.15)]};for(let i=0;i<26;i++){const q=t-i*.022;if(q<1.7||q>LIT)continue;const[x,y]=e(q);dot(x+(hash(i+t*3)-.5)*i*.35*u,y,(i?13-i*.3:30)*u,(i?.42:1.2)*(1-i/26),[1,.86,.6])}}
  if(k==2&&lt>.75&&lt<1.75){const a=ll[0],b=ll[1];for(let i=0;i<22;i++){const q=(lt-.95-i*.016)/.42;if(q<0||q>1)continue;const e=q*q*(3-2*q);dot(mix(a.x,b.x,e)+(hash(i*3+t)-.5)*i*.25*u,mix(a.y-20*u,b.y-16*u,e)-Math.sin(q*Math.PI)*46*u,(i?11-i*.35:22)*u,(i?.5:1.3)*(1-i/24),[1,.86,.55])}
    if(lt>1.36)for(let i=0;i<18;i++){const e=(lt-1.36)/.5,g=hash(i+40)*TAU,d=off(e)*(10+34*hash(i+9))*u;if(e<1)dot(b.x+Math.cos(g)*d,b.y-18*u-Math.abs(Math.sin(g))*d,5.5*u,(1-e)*.9,[1,.74,.34])}}
  if(t>LIT&&t<LIT+1.1)for(let i=0;i<26;i++){const e=(t-LIT)/1.1,a=hash(i)*TAU,d=off(e)*(20+70*hash(i+9))*u;dot(CX+Math.cos(a)*d,624*u-Math.abs(Math.sin(a))*d+e*e*30*u,7*u,(1-e)*.9,[1,.72,.3])}
  if(t>LIT+.6)ll.forEach((l,i)=>{if(l.p<.5)return;for(let j=0;j<9;j++){const life=1.5,q=t/life+j/9+i*.4,n=Math.floor(q),e=q-n,b=lampsAt(t-e*life)[i];if(b.p<.5)continue;const h=hash(n*7+j*3+i);dot(b.x+(h-.5)*26*u*e+Math.sin(e*6+h*9)*5*u,b.y-(10+62*e*(.6+h))*u,3.4*u,(1-e)*e*2.6*l.p,[1,.66,.28])}});
  if(k==7&&lt>BEAT)for(let j=0;j<30;j++){const q=lampsAt(t-j*.014);q.forEach((l,i)=>dot(l.x,l.y-8*u,(15-j*.36)*u,.30*(1-j/30)*l.p,i?[1,.5,.4]:[1,.72,.34]))}
  if(k==8&&lt<2.2)for(let i=0;i<70;i++){const a=hash(i)*TAU,v=(90+260*hash(i+3))*u,d=v*off(lt/2)*1.0,e=lt/2.2;dot(CX+Math.cos(a)*d,PY+Math.sin(a)*d+90*u*e*e,(4+5*hash(i+5))*u,(1-e)*1.0,[1,.80,.42])}
  wall.sparks(s,K);
}
const film=async()=>{await Promise.all(['900 30px "Elsie Swash Caps"','500 20px Alegreya','700 20px Alegreya'].map(f=>document.fonts.load(f,'Umesh 27')).concat(document.fonts.load('400 20px "Rozha One"','शीश महल')));words();return{end:END+REST,rooms:ROOMS.map(r=>[r.n,r.t,r.end])}};
/* how fast things move decides how many moments are laid over each other for one picture */
const busy=t=>{let n=1;ROOMS.forEach((r,k)=>{if(k&&t>r.t-BEFORE-.02&&t<r.t-BEFORE+FLIGHT+.02)n=8;if(r.n=='circles'&&t>r.t&&t<r.end-.5)n=3});if(t>1.6&&t<LIT+.1)n=3;return n};
const film2=document.createElement('canvas'),ctx2=film2.getContext('2d');
/* draws one moment and gives it back as a picture */
const shot=(t,q=.96,blur=0)=>{const c=document.getElementById('c'),n=blur?busy(t):1;if(n==1){frame(t);return c.toDataURL('image/jpeg',q)}
  film2.width=c.width;film2.height=c.height;for(let i=0;i<n;i++){frame(t+i/n*.55/30);ctx2.globalAlpha=1/(i+1);ctx2.drawImage(c,0,0)}return film2.toDataURL('image/jpeg',q)};
