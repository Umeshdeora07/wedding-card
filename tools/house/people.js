// faceless cartoon people, like paper puppets. Feet at (0,0), about 140 units tall. They are nobody in particular.
const SK=['#e8b083','#d99a68','#c98656','#f2c39a'],HC='#33211f';
const limb=(g,p,w,c)=>{const d=p.length>2?`M${p[0]}Q${p[1]} ${p[2]}`:`M${p[0]}L${p[1]}`;ln(g,d,INK,w+2.3);ln(g,d,c,w)};
const buti=(g,x,y,r,c)=>{g.fillStyle=c;for(let i=0;i<4;i++){g.beginPath();g.ellipse(x+Math.cos(i*1.571)*r*.7,y+Math.sin(i*1.571)*r*.7,r*.55,r*.28,i*1.571,0,7);g.fill()}};
const scatter=(g,x,y,w,h,st,r,c)=>{for(let j=0;j*st<h;j++)for(let i=0;i*st<w;i++)buti(g,x+i*st+(j%2)*st/2,y+j*st,r,c)};
// arm: S shoulder, E elbow, H hand; cut = how far the sleeve goes (0 none, 1 wrist)
const arm=(g,S,E,H,o)=>{const sk=o.skin,c=o.sleeve,cut=o.cut??1,w=o.aw||7,Q=t=>[0,1].map(i=>(1-t)*(1-t)*S[i]+2*t*(1-t)*E[i]+t*t*H[i]),t0=cut*.7,m=Q(t0),e1=[0,1].map(i=>E[i]+(H[i]-E[i])*t0);limb(g,[m,e1,H],w*.82,sk);sh(g,oval(H[0],H[1],3.5,3.9),sk,{line:1.1});
 if(cut>0){const q=t=>[0,1].map(i=>(1-t)*(1-t)*S[i]+2*t*(1-t)*E[i]+t*t*H[i]),n=12,p=[];for(let i=0;i<=n;i++)p.push(q(cut*.93*i/n));const d='M'+p.map(a=>a.map(v=>v.toFixed(2)).join(' ')).join('L');g.save();g.lineCap=cut>.7?'butt':'round';ln(g,d,INK,w+2.4);ln(g,d,c,w);const e=p[n],f=p[n-1],a=Math.atan2(e[1]-f[1],e[0]-f[0]);at(g,e[0],e[1],g=>{sh(g,box(-2.6,-w/2-.9,3.4,w+1.8,.8),o.c3||'#ffd36b',{line:.9})},a);g.restore()}
 if(o.bangles){const L=Math.hypot(H[0]-S[0],H[1]-S[1])+10;for(let i=0;i<5;i++){const t=1-(5+i*1.9)/Math.max(L,24),a=Q(t),b=Q(t+.04);at(g,a[0],a[1],g=>ln(g,'M0-3.4V3.4',i%2?'#ffd36b':'#d8324f',1.6),Math.atan2(b[1]-a[1],b[0]-a[0]))}}};
const headOf=(g,o)=>{const sk=o.skin,y=-48;
 sh(g,'M-3.8-39V-27Q0-22.500 3.800-27V-39Z',dk(sk,.12),{line:1.2});for(const s of[-1,1])if(!/veil|turban/.test(o.hair)||o.hair=='turban')sh(g,oval(s*10,y+.5,2,3),sk,{line:1});
 sh(g,'M-10-51C-10.500-63.500 10.500-63.500 10-51C10-42 5.500-35.200 0-35.200C-5.500-35.200-10-42-10-51Z',lg(g,-10,0,10,0,lt(sk,.22),sk,dk(sk,.07)),{line:1.4,in:g=>{for(const s of[-1,1])soft(g,s*6,-43.5,4,'#ef7a6a77')}});
 const h=o.hc||HC;
 if(o.hair=='short')sh(g,'M-10.700-47C-13-65-1-66 5-63.500C13-62 12.400-54 10.700-47C10-53 7.500-57.500 3-57.500C-2-57.500-8-57-10.700-47Z',lg(g,-10,-64,10,-50,lt(h,.16),h),{line:1.2});
 if(o.hair=='bald')sh(g,'M-10.700-46C-13-56-10.500-58-9.500-57C-9-53-10-50-10.700-46ZM10.700-46C13-56 10.500-58 9.500-57C9-53 10-50 10.700-46Z',o.hc||'#d9d4cc',{line:1});
 if(/bun|long|braid|kid/.test(o.hair)){sh(g,'M-11-45C-13.500-63-5-64.500 0-64.500C5-64.500 13.500-63 11-45C10-53 6-58 0-59.500C-6-58-10-53-11-45Z',lg(g,-10,-64,10,-50,lt(h,.18),h),{line:1.2});ln(g,'M0-64V-59.500',sk,1)}
 if(o.hair=='veil'){sh(g,'M-10.500-47C-12-61-5-62 0-62C5-62 12-61 10.500-47C9.500-54 6-57.500 0-59C-6-57.500-9.500-54-10.500-47Z',h,{line:1.1});sh(g,'M-12.500-34C-17-54-12-68.500 0-68.500C12-68.500 17-54 12.500-34C13-50 9-61.500 0-61.500C-9-61.500-13-50-12.500-34Z',lg(g,-14,0,14,0,lt(o.veil,.18),o.veil,dk(o.veil,.12)),{line:1.4});ln(g,'M-12.200-35C-13.500-52-9-62 0-62C9-62 13.500-52 12.200-35',o.c3||'#ffd36b',1.8)}
 if(o.hair=='turban'){const t=o.turb||'#d8324f';sh(g,'M-13-51C-16.500-68-6-73 3-71.500C13-70.500 16-61 13-51C7-57.500-7-57.500-13-51Z',lg(g,-13,-70,13,-52,lt(t,.25),t,dk(t,.15)),{line:1.5,in:g=>{for(let i=0;i<6;i++)ln(g,`M${-17+i*5} -48Q${-4+i*4} ${-60-i} ${9+i*4} -74`,i%2?lt(t,.4)+'cc':dk(t,.2)+'aa',1.5)}});ln(g,'M-13-51.200C-7-57.500 7-57.500 13-51.200',o.c3||'#ffd36b',2);
  if(o.kalgi){sh(g,'M2-64Q-1-80 7-84Q8-74 5-64Z','#fff3d6',{line:1.1});sh(g,oval(3.5,-63,3.4,3.8),'#2f9c8c',{line:1.1});sh(g,oval(3.5,-63,1.4),'#ffd36b',{line:.6})}}
 if(o.stache)sh(g,'M0-42.500C-3-45-6-43.500-8.500-45.500C-7.500-41-3-40 0-41.300C3-40 7.500-41 8.500-45.500C6-43.500 3-45 0-42.500Z',h,{line:.6});
 if(o.beard)sh(g,'M-10-49C-10.500-40-6-33.500 0-33.500C6-33.500 10.500-40 10-49C8.500-44 5-43.500 0-43.500C-5-43.500-8.500-44-10-49Z',h,{line:1});
 if(o.bindi){g.fillStyle='#d11f3c';g.beginPath();g.arc(0,-52.5,1.15,0,7);g.fill()}
 if(o.tikka){ln(g,'M0-60V-55.500','#e9b84a',1);sh(g,oval(0,-54.4,1.9),'#ffd36b',{line:.7})}
 if(o.jhumka)for(const s of[-1,1]){sh(g,`M${s*10-2.200} -41a2.200 2.600 0 0 1 4.400 0Z`,'#ffd36b',{line:.7});sh(g,oval(s*10,-44.6,1.3),'#ffd36b',{line:.6})}
 if(o.tilak)ln(g,'M0-56V-51','#d11f3c',1.6)};
const backOf=(g,o)=>{const h=o.hc||HC;if(o.hair=='bun'){sh(g,oval(0,-65,7,5.6),h,{line:1.2});if(o.gajra!==0)for(let i=0;i<9;i++){const a=Math.PI+i/8*Math.PI;sh(g,oval(Math.cos(a)*7.4,-63+Math.sin(a)*6,1.9),'#fffaf0',{line:.6,ink:'#c9a98f'})}}
 if(o.hair=='long')sh(g,'M-11.500-50C-13-66 13-66 11.500-50C13-38 15-26 12-12H-12C-15-26-13-38-11.500-50Z',lg(g,0,-60,0,-12,lt(h,.1),h),{line:1.3});
 if(o.hair=='kid'){for(const s of[-1,1])sh(g,oval(s*11.5,-60,4.2,5),h,{line:1.1})}
 if(o.hair=='veil')sh(g,`M0-68.500C-15-68.500-17-50-17-36C-18-20-21-6-24 ${o.vl||30}Q-12 ${(o.vl||30)+5} 0 ${(o.vl||30)}Q12 ${(o.vl||30)+5} 24 ${o.vl||30}C21-6 18-20 17-36C17-50 15-68.500 0-68.500Z`,lg(g,-20,0,20,0,o.veil,dk(o.veil,.16)),{line:1.4,in:g=>scatter(g,-24,-60,50,110,9,1.7,(o.c3||'#ffd36b')+'cc')})};
const torso=(g,o)=>{const c=o.c1;
 if(o.top=='choli'){sh(g,'M-9.500-11C-8.500-5-9 0-10 4H10C9 0 8.500-5 9.500-11Z',o.skin,{line:1.2});sh(g,'M-12-26.500C-7-30 7-30 12-26.500C13.500-20 11-14 10-8.500Q0-6 -10-8.500C-11-14-13.500-20-12-26.500Z',lg(g,-12,0,12,0,lt(o.ch||c,.15),o.ch||c,dk(o.ch||c,.15)),{line:1.4});sh(g,'M-6.500-28.600Q0-17 6.500-28.600Q0-26.500-6.500-28.600Z',o.skin,{line:.9})}
 else{sh(g,'M-14-26.500C-8-30.500 8-30.500 14-26.500C17-18 14.500-8 15 6H-15C-14.500-8-17-18-14-26.500Z',lg(g,-14,0,14,0,lt(c,.18),c,dk(c,.14)),{line:0,in:o.top=='sherwani'?g=>scatter(g,-14,-26,30,36,6,1.1,(o.c3||'#ffd36b')+'cc'):0});ln(g,'M-15 6C-14.500-8-17-18-14-26.500C-8-30.500 8-30.500 14-26.500C17-18 14.500-8 15 6',INK,1.5);
  if(o.vest)sh(g,'M-13.500-26.800C-10-29.500-6-29.500-4-28L-1.500 7H-15C-14.500-8-17-18-13.500-26.800ZM13.500-26.800C10-29.500 6-29.500 4-28L1.500 7H15C14.500-8 17-18 13.500-26.800Z',lg(g,-14,0,14,0,lt(o.vest,.15),o.vest,dk(o.vest,.15)),{line:1.3});
  sh(g,'M-5.500-29.500Q0-24.500 5.500-29.500L4.600-31.500Q0-28.500-4.600-31.500Z',o.c3||lt(c,.4),{line:1});ln(g,'M0-26V6',o.c3||dk(c,.3),1.3);for(let i=0;i<4;i++){g.fillStyle='#fff3cf';g.beginPath();g.arc(0,-21+i*6.5,1.05,0,7);g.fill()}}};
// lower halves, drawn with the feet at y=0 and the waist at about -78 (or -27 when seated)
const LOW={
 kurta(g,o){const p=o.c2||'#fff4e0',L=o.legs||[[-6.5,-2],[6.5,-2]];for(const[i,s]of[[0,-1],[1,1]]){limb(g,[[s*5.5,-52],[s*6.500,-26],[L[i][0],L[i][1]-4]],8.6,p);sh(g,`M${L[i][0]-5.500} ${L[i][1]-3.5}q5.500-4 9.500 0l1.500 4.300h-12.500z`,o.shoe||'#9c4a2a',{line:1.1})}
  const c=o.c1,l=o.len||-38;sh(g,`M-15-74C-15.500-60-17.500-50-19 ${l}Q0 ${l+6} 19 ${l}C17.500-50 15.500-60 15-74Z`,lg(g,-18,0,18,0,lt(c,.18),c,dk(c,.16)),{line:1.5,in:g=>{if(o.top=='sherwani')scatter(g,-18,-74,40,40,6,1.1,(o.c3||'#ffd36b')+'cc');g.fillStyle=(o.c3||lt(c,.35));g.fillRect(-24,l-2.500,48,3.2)}});ln(g,`M0-76V${l+2}`,o.c3||dk(c,.25),1.2);ln(g,`M-9-60Q-10-50-11 ${l-3}M9-60Q10-50 11 ${l-3}`,dk(c,.25)+'aa',1.1)},
 sari(g,o){const c=o.c1;for(const s of[-1,1])sh(g,`M${s*7-5} -1.500q5-4 9 0v2.500h-9z`,o.skin,{line:1});sh(g,'M-10.500-78C-15-58-19-26-20.500-2Q0 3.500 20.500-2C19-26 15-58 10.500-78Z',lg(g,-20,0,20,0,lt(c,.2),c,dk(c,.18)),{line:1.5,in:g=>{scatter(g,-20,-70,42,58,8,1.4,(o.c3||'#ffd36b')+'bb');g.fillStyle=o.c3||'#ffd36b';g.fillRect(-24,-10.500,48,8);g.fillStyle=dk(o.c2||c,.1);g.fillRect(-24,-8.200,48,3)}});for(let i=-2;i<3;i++)ln(g,`M${i*1.500} -74Q${i*2.300} -40 ${i*3.300} -1`,dk(c,.32)+'99',1.1)},
 lehenga(g,o){const c=o.c2||o.c1,w=o.flare||36;sh(g,`M-10-78C-16-60-${w-4}-22-${w} -3Q0 6 ${w}-3C${w-4}-22 16-60 10-78Z`,lg(g,-w,0,w,0,lt(c,.2),c,dk(c,.2)),{line:1.6,in:g=>{for(let i=-5;i<6;i++)ln(g,`M${i*1.600} -78Q${i*4} -40 ${i*w/5} 4`,dk(c,.25)+'77',1.1);scatter(g,-w,-66,w*2,40,9,1.6,(o.c3||'#ffd36b')+'dd');g.fillStyle=o.c3||'#ffd36b';for(const[y,h]of[[-22,2],[-9,7]]){g.beginPath();g.ellipse(0,y-20,w*1.25,26,0,.1,3.04);g.lineWidth=h;g.strokeStyle=o.c3||'#ffd36b';g.stroke()}for(let i=-6;i<=6;i++)buti(g,i*w/6.2,-10+3.600*(1-(i/6)**2),2.3,'#fff6dc')}})},
 sit(g,o){const c=o.sitc||o.c2||'#fff4e0';sh(g,'M-33-5C-36-17-17-29 0-29C17-29 36-17 33-5C22 3-22 3-33-5Z',lg(g,-30,-20,30,0,lt(c,.15),c,dk(c,.14)),{line:1.5,in:g=>{if(o.sp)scatter(g,-34,-26,70,30,8,1.4,(o.c3||'#ffd36b')+'bb')}});ln(g,'M-22-4C-14-15 2-14 10-6M22-4C14-15-2-14-10-6',dk(c,.3)+'aa',1.3);if(o.c3&&o.sp)ln(g,'M-32-6C-20 1.500 20 1.500 32-6',o.c3,2.6)}};
LOW.ride=(g,o)=>{const p=o.c2||'#fff4e0',c=o.c1;limb(g,[[4,-76],[26,-62],[18,-30]],10,p);sh(g,'M10-33q8-2 11 1l11 5q2 4-3 5h-18z',o.shoe||'#c98a2c',{line:1.2});sh(g,'M-15-82C-18-66-14-56-6-52C8-50 22-54 24-62C20-72 16-78 15-82Z',lg(g,-15,0,22,0,lt(c,.18),c,dk(c,.14)),{line:1.4,in:g=>scatter(g,-18,-84,46,40,6,1.1,(o.c3||'#ffd36b')+'cc')})};
const person=(g,o)=>{o={skin:SK[0],hair:'short',low:'kurta',top:'kurta',c1:'#f0a93c',...o};o.sleeve=o.sleeve||(o.top=='choli'?(o.ch||o.c1):o.c1);const wy=o.low=='sit'?-26:-78,A={...o,sleeve:o.sleeve,cut:o.cut??(o.top=='choli'?.42:1)};
 at(g,0,wy,g=>{at(g,0,0,g=>backOf(g,o),o.tilt||0);for(const k of['L','R'])if(o[k]&&o[k][2]=='b')arm(g,[k=='L'?-12:12,-24],o[k][0],o[k][1],A)});
 LOW[o.low](g,o);
 at(g,0,wy,g=>{torso(g,o);
  if(o.pallu)sh(g,'M-10.500 2C-6-8 3-20 6-29.500L13-27.500C14-16 11-2 9 6Q0 9-10.500 2Z',lg(g,-10,0,12,0,lt(o.pallu,.18),o.pallu,dk(o.pallu,.15)),{line:1.3,in:g=>{scatter(g,-10,-26,26,34,7,1.2,(o.c3||'#ffd36b')+'cc')}}),ln(g,'M-10.500 2C-6-8 3-20 6-29.500',o.c3||'#ffd36b',2);
  if(o.stole){const l=o.sl||34;sh(g,`M-13-27C-9-30-6-30-4-28C-7-12-8 ${l*.25} -9 ${l}L-17 ${l-1}C-16 ${l*.3} -17-12-13-27Z`,lg(g,-16,0,-4,0,lt(o.stole,.2),o.stole),{line:1.3,in:g=>{g.fillStyle='#ffd36b';g.fillRect(-20,l-7,16,3)}})}
  if(o.neck)for(let i=0;i<3;i++)ln(g,`M${-6-i} -28Q0 ${-20+i*4.500} ${6+i} -28`,i==1?'#fff6dc':'#f0b840',i==1?1.500:2);
  if(o.mala)rope(g,'M-8-28C-9-10-5 6 0 8C5 6 9-10 8-28',2.7,i=>i%5<2?MW:MP,1.2);
  headOf(g,o);if(o.extra)o.extra(g);for(const k of['L','R'])if(o[k]&&o[k][2]!='b')arm(g,[k=='L'?-12:12,-24],o[k][0],o[k][1],A);if(o.over)o.over(g)},o.tilt||0)};
// a few ready poses: [elbow, hand]
const PO={down:s=>[[s*17,-10],[s*15,3]],wave:s=>[[s*25,-20],[s*24,-44],'b'],up:s=>[[s*24,-34],[s*17,-58],'b'],hip:s=>[[s*25,-10],[s*12,-2]],pray:s=>[[s*17,-6],[s*1.800,-17]],hold:s=>[[s*17,-7],[s*9,-9]],out:s=>[[s*23,-16],[s*32,-26],'b'],dance:s=>[[s*26,-26],[s*20,-50],'b']};
const lady=(x,y,o)=>g=>at(g,x,y,g=>person(g,{low:'sari',top:'choli',hair:'bun',bindi:1,jhumka:1,bangles:1,neck:1,pallu:o.c1,...o}),o.r||0,o.s||1);
const gent=(x,y,o)=>g=>at(g,x,y,g=>person(g,{low:'kurta',top:'kurta',hair:'short',...o}),o.r||0,o.s||1);
pic('zz-cast',900,330,2,g=>{g.fillStyle='#f6e6c8';g.fillRect(0,0,900,330);const P=PO;
 lady(50,150,{c1:'#e8447a',c3:'#ffd36b',ch:'#7c2d8a',L:P.wave(-1),R:P.down(1)})(g);lady(130,150,{c1:'#2f9c8c',ch:'#f0a93c',skin:SK[1],L:P.pray(-1),R:P.pray(1)})(g);
 gent(205,150,{c1:'#5b7fd6',c2:'#fff4e0',L:P.up(-1),R:P.hip(1)})(g);gent(280,150,{c1:'#fff1d0',vest:'#8c2f45',stache:1,hair:'turban',turb:'#f08a24',skin:SK[1],L:P.down(-1),R:P.wave(1)})(g);
 at(g,365,150,g=>person(g,{low:'lehenga',top:'choli',hair:'long',c1:'#d8324f',ch:'#f0a93c',c2:'#e8447a',bangles:1,jhumka:1,tikka:1,L:P.dance(-1),R:P.hip(1)}));
 at(g,470,150,g=>person(g,{low:'lehenga',top:'choli',hair:'veil',veil:'#d8324f',c1:'#b3243c',c2:'#c22442',bangles:1,jhumka:1,tikka:1,bindi:1,neck:1,flare:40,mala:1,L:P.pray(-1),R:P.pray(1)}));
 at(g,565,150,g=>person(g,{low:'kurta',top:'sherwani',hair:'turban',turb:'#d8324f',kalgi:1,c1:'#f7e3b4',c2:'#c22442',c3:'#d9a441',stole:'#c22442',mala:1,L:P.pray(-1),R:P.pray(1)}));
 at(g,650,150,g=>person(g,{low:'sit',c1:'#ff9f3c',c2:'#fff4e0',hair:'bald',tilak:1,skin:SK[1],L:P.hold(-1),R:P.hold(1)}));at(g,735,150,g=>person(g,{low:'sit',top:'choli',hair:'bun',c1:'#e8447a',sitc:'#e8447a',sp:1,pallu:'#e8447a',ch:'#5b2a86',bangles:1,bindi:1,neck:1,jhumka:1,L:P.pray(-1),R:P.pray(1)}));
 at(g,820,150,g=>person(g,{low:'lehenga',top:'choli',hair:'kid',c1:'#8a5fd6',c2:'#f7b21c',c3:'#fff',flare:30,bangles:1,L:P.wave(-1),R:P.down(1)}),0,.68);
 gent(60,315,{c1:'#7c3f9a',c3:'#ffd36b',L:P.dance(-1),R:P.out(1)})(g);gent(150,315,{c1:'#2f8f6a',beard:1,skin:SK[2],L:P.out(-1),R:P.up(1)})(g);lady(240,315,{c1:'#f08a24',ch:'#c22442',skin:SK[2],hair:'bun',hc:'#cfc9c4',L:P.hold(-1),R:P.hold(1)})(g);});
