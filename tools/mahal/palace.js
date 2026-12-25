/* Builds the room around the picture for any screen: a cusped arch like the ones in Amer, rows of mirror inlay, a lattice of flowers. */
const SHAPE={                                          // one cut piece: 8 corners, pointing right
  bead:[[1,0],[.71,.71],[0,1],[-.71,.71],[-1,0],[-.71,-.71],[0,-1],[.71,-.71]],
  petal:[[1,0],[.46,.60],[-.18,.92],[-.72,.66],[-1,0],[-.72,-.66],[-.18,-.92],[.46,-.60]],
  leaf:[[1,0],[.52,.58],[0,.80],[-.52,.58],[-1,0],[-.52,-.58],[0,-.80],[.52,-.58]],
  kite:[[1,0],[.5,.5],[0,1],[-.5,.5],[-1,0],[-.5,-.5],[0,-1],[.5,-.5]],
  box:[[1,0],[1,1],[0,1],[-1,1],[-1,0],[-1,-1],[0,-1],[1,-1]],
  drop:[[1,0],[.30,.36],[-.30,.78],[-.82,.58],[-1,0],[-.82,-.58],[-.30,-.78],[.30,-.36]]};
/* a list of pieces being put on a wall */
function setter(){
  const out=[];let r=9;const rnd=()=>(r=r*48271%2147483647)/2147483647;
  const put=(x,y,turn,shape,a,b,col,tilt=.2)=>out.push({x,y,turn,v:SHAPE[shape].map(([p,q])=>[p*a,q*b]),col,tilt,r:rnd(),q:rnd(),tx:rnd()-.5,ty:rnd()-.5});
  const quad=(p,col,gap=.6,tilt=.2)=>{                // four corners, cut a little smaller so the plaster shows between
    const cx=(p[0][0]+p[1][0]+p[2][0]+p[3][0])/4,cy=(p[0][1]+p[1][1]+p[2][1]+p[3][1])/4,v=[];
    for(let i=0;i<4;i++){const a=p[i],b=p[(i+1)%4];for(const q of[a,[(a[0]+b[0])/2,(a[1]+b[1])/2]]){const x=q[0]-cx,y=q[1]-cy,l=Math.hypot(x,y)||1,k=Math.max(.3,1-gap/l);v.push([x*k,y*k])}}
    out.push({x:cx,y:cy,turn:0,v,col,tilt,r:rnd(),q:rnd(),tx:rnd()-.5,ty:rnd()-.5})};
  const flower=(x,y,R,n,col,mid,turn=0,fat=1)=>{for(let i=0;i<n;i++){const a=turn+i/n*6.2832;put(x+Math.cos(a)*R*.60,y+Math.sin(a)*R*.60,a,'petal',R*.40,R*1.75/n*fat,Array.isArray(col)?col[i%col.length]:col)}put(x,y,0,'bead',R*.17,R*.17,mid)};
  return{out,put,quad,flower,rnd};
}
/* fill a group of the light engine from a list */
function fill(wall,name,out){
  const l=wall.group(name,out.length);
  out.forEach((p,i)=>{let rho=0;p.v.forEach(([x,y],k)=>{l.S[i*16+k*2]=x;l.S[i*16+k*2+1]=y;rho+=Math.hypot(x,y)/8});
    l.M.set([p.x,p.y,p.turn,1,p.tx*p.tilt*2,p.ty*p.tilt*2,0,p.glow||0],i*8);l.I.set([p.col,p.r,p.q,rho],i*4)});
  return l;
}
/* the arch: nine round cusps rising to a point. Returns the cusps as arcs and the whole edge as one line */
function archShape(cx,half,top,spring,base){
  const h=spring-top,P=[[-1,0],[-1,.60],[-.58,.86],[0,1]],bez=t=>{const s=1-t;return[0,1].map(i=>s*s*s*P[0][i]+3*s*s*t*P[1][i]+3*s*t*t*P[2][i]+t*t*t*P[3][i])};
  const pts=[];let L=[0];for(let i=0;i<=200;i++){const[x,y]=bez(i/200);pts.push([x*half,-y*h]);if(i)L.push(L[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]))}
  const at=s=>{let i=1;while(i<200&&L[i]<s)i++;const f=(s-L[i-1])/(L[i]-L[i-1]);return[pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f,pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f]};
  const total=L[200],one=total/4.72,cusp=[0,1,2,3,4].map(i=>at(i*one)).concat([[0,-h]]);
  const arcs=[];
  for(let i=0;i<5;i++){const a=cusp[i],b=cusp[i+1],c=Math.hypot(b[0]-a[0],b[1]-a[1]),s=c*(i<4?.30:.20),r=(c*c/4+s*s)/(2*s);
    const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,nx=(b[1]-a[1])/c,ny=-(b[0]-a[0])/c;     // outward: up and left
    const ox=mx-nx*(r-s),oy=my-ny*(r-s);let t0=Math.atan2(a[1]-oy,a[0]-ox),t1=Math.atan2(b[1]-oy,b[0]-ox);while(t1<t0)t1+=6.2832;
    if(t1-t0>3.6){t1-=6.2832}
    arcs.push({x:ox,y:oy,r,t0,t1})}
  const right=arcs.map(a=>({x:-a.x,y:a.y,r:a.r,t0:Math.PI-a.t1,t1:Math.PI-a.t0})).reverse(),all=[...arcs,...right].map(a=>({...a,x:a.x+cx,y:a.y+spring}));
  const line=[cx-half,base];const n0=6;for(let i=1;i<=n0;i++)line.push(cx-half,base+(spring-base)*i/n0);
  all.forEach(a=>{for(let i=1;i<=14;i++){const t=a.t0+(a.t1-a.t0)*i/14;line.push(a.x+Math.cos(t)*a.r,a.y+Math.sin(t)*a.r)}});
  for(let i=1;i<=n0;i++)line.push(cx+half,spring+(base-spring)*i/n0);
  return{arcs:all,line,cusps:cusp.slice(1,5).flatMap(c=>[[cx+c[0],spring+c[1]],[cx-c[0],spring+c[1]]]),cx,half,top,spring,base};
}
/* where an arc grown by d meets its neighbours */
function grown(A,d){
  const n=A.arcs.length;
  const meet=(a,b,px,py)=>{const D=Math.hypot(b.x-a.x,b.y-a.y),ra=a.r+d,rb=b.r+d,k=(D*D+ra*ra-rb*rb)/(2*D),h=Math.sqrt(Math.max(ra*ra-k*k,0)),ux=(b.x-a.x)/D,uy=(b.y-a.y)/D;
    const q=[1,-1].map(s=>[a.x+ux*k-uy*h*s,a.y+uy*k+ux*h*s]);return Math.hypot(q[0][0]-px,q[0][1]-py)<Math.hypot(q[1][0]-px,q[1][1]-py)?q[0]:q[1]};
  return A.arcs.map((a,i)=>{
    let t0=a.t0,t1=a.t1;const r=a.r+d;
    const ang=(p,near)=>{let t=Math.atan2(p[1]-a.y,p[0]-a.x);while(t<near-3.1416)t+=6.2832;while(t>near+3.1416)t-=6.2832;return t};
    const end=t=>[a.x+Math.cos(t)*a.r,a.y+Math.sin(t)*a.r];
    if(i>0)t0=ang(meet(a,A.arcs[i-1],...end(a.t0)),t0);else if(i===0){const x=A.cx-A.half-d,c=(x-a.x)/r;if(Math.abs(c)<1){const s=Math.sqrt(1-c*c)*r;const y=[a.y-s,a.y+s].sort((p,q)=>Math.abs(p-A.spring)-Math.abs(q-A.spring))[0];t0=ang([x,y],t0)}}
    if(i<n-1)t1=ang(meet(a,A.arcs[i+1],...end(a.t1)),t1);else if(i===n-1){const x=A.cx+A.half+d,c=(x-a.x)/r;if(Math.abs(c)<1){const s=Math.sqrt(1-c*c)*r;const y=[a.y-s,a.y+s].sort((p,q)=>Math.abs(p-A.spring)-Math.abs(q-A.spring))[0];t1=ang([x,y],t1)}}
    return{x:a.x,y:a.y,r,t0,t1}});
}
const arcPoint=(a,t,r=a.r)=>[a.x+Math.cos(t)*r,a.y+Math.sin(t)*r];
/* the line of the arch grown by d, with its straight sides */
function grownLine(A,d){
  const g=grown(A,d),o=[];const a0=arcPoint(g[0],g[0].t0),a1=arcPoint(g[g.length-1],g[g.length-1].t1);
  for(let i=0;i<=6;i++)o.push(A.cx-A.half-d,A.base+(a0[1]-A.base)*i/6);
  g.forEach((a,i)=>{for(let k=i?1:0;k<=12;k++)o.push(...arcPoint(a,a.t0+(a.t1-a.t0)*k/12))});
  for(let i=0;i<=6;i++)o.push(A.cx+A.half+d,a1[1]+(A.base-a1[1])*i/6);
  return o;
}
/* distance from every point of a small grid to the arch edge, for its shadow */
function nicheMap(A,W,H){
  const w=Math.min(256,Math.round(W/3)),h=Math.min(320,Math.round(H/3)),r=140,d=new Uint8Array(w*h),L=A.line,n=L.length/2;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const px=(x+.5)/w*W,py=(y+.5)/h*H;let m=1e9,in_=false;
    for(let i=0;i<n;i++){const j=(i+1)%n,ax=L[i*2],ay=L[i*2+1],bx=L[j*2],by=L[j*2+1],dx=bx-ax,dy=by-ay,k=Math.max(0,Math.min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy||1))),ex=px-ax-dx*k,ey=py-ay-dy*k;m=Math.min(m,ex*ex+ey*ey);
      if((ay>py)!==(by>py)&&px<(bx-ax)*(py-ay)/(by-ay)+ax)in_=!in_}
    d[y*w+x]=Math.max(0,Math.min(255,127.5+(in_?-1:1)*Math.sqrt(m)/r*255))}
  return{w,h,d,r};
}
/* the room: colours 0 mirror, 1 gold mirror, 2 and 3 the glass of this room, 4 leaves, 5 gold, 6 pearl */
function room(wall,A,W,H,u,more=0){                      // more: how far the wall goes on past the screen
  const S=setter(),L=[];
  // rows that follow the arch
  const row=(d0,d1,step,col,shape)=>{
    const g=grown(A,(d0+d1)/2),add=(p0,p1,q0,q1,i)=>{const c=Array.isArray(col)?col[i%col.length]:col;
      if(!shape)S.quad([p0,p1,q1,q0],c,.55*u);
      else{const m=[(p0[0]+p1[0]+q0[0]+q1[0])/4,(p0[1]+p1[1]+q0[1]+q1[1])/4],t=Math.atan2(p1[1]-p0[1],p1[0]-p0[0]);S.put(m[0],m[1],t,shape,Math.hypot(p1[0]-p0[0],p1[1]-p0[1])*.46,(d1-d0)*.5,c)}};
    let k=0;const y0=arcPoint(g[0],g[0].t0)[1],y1=arcPoint(g[g.length-1],g[g.length-1].t1)[1];
    const side=(x0,x1,ya,yb)=>{const n=Math.max(1,Math.round(Math.abs(yb-ya)/step));for(let i=0;i<n;i++){const a=ya+(yb-ya)*i/n,b=ya+(yb-ya)*(i+1)/n;add([x0,a],[x0,b],[x1,a],[x1,b],k++)}};
    side(A.cx-A.half-d0,A.cx-A.half-d1,A.base,y0);
    g.forEach((a,i)=>{const n=Math.max(2,Math.round((a.t1-a.t0)*a.r/step)),r0=A.arcs[i].r+d0,r1=A.arcs[i].r+d1;for(let j=0;j<n;j++){const s=a.t0+(a.t1-a.t0)*j/n,t=a.t0+(a.t1-a.t0)*(j+1)/n;add(arcPoint(a,s,r0),arcPoint(a,t,r0),arcPoint(a,s,r1),arcPoint(a,t,r1),k++)}});
    side(A.cx+A.half+d0,A.cx+A.half+d1,y1,A.base);
  };
  const gold=(d,w)=>L.push({w,p:grownLine(A,d)});
  L.push({w:1.5*u,p:A.line});
  row(3.2*u,11.2*u,9.4*u,0);gold(13*u,.75*u);row(14.8*u,20.6*u,8.2*u,[2,1],'kite');gold(22.4*u,1*u);
  A.cusps.forEach(([x,y])=>{const a=Math.atan2(A.spring+(A.spring-A.top)*.15-y,A.cx-x);S.put(x+Math.cos(a)*6.5*u,y+Math.sin(a)*6.5*u,a+3.1416,'drop',5.2*u,3.3*u,2)});
  // the sill under the arch
  const sill=A.base+1.5*u,x0=Math.max(-10-more,A.cx-A.half-34*u),x1=Math.min(W+10+more,A.cx+A.half+34*u);
  for(const[d,w]of[[0,1.3],[12.6,.75]])L.push({w:w*u,p:[x0,sill+d*u,(x0+x1)/2,sill+d*u,x1,sill+d*u]});
  {const n=Math.round((x1-x0)/(13*u)/2)*2+1,st=(x1-x0)/n;for(let i=0;i<n;i++)S.put(x0+(i+.5)*st,sill+6.3*u,i%2?1.5708:0,i%2?'kite':'leaf',i%2?4*u:6*u,i%2?3.2*u:3.4*u,i%2?1:0)}
  // the crown on top of the arch
  const T=grownLine(A,22.4*u),ty=Math.min(...T.filter((_,i)=>i%2));
  S.put(A.cx,ty-9*u,-1.5708,'petal',8*u,5*u,2);S.put(A.cx-9*u,ty-5*u,-2.5,'petal',7*u,3.6*u,1);S.put(A.cx+9*u,ty-5*u,-.64,'petal',7*u,3.6*u,1);S.put(A.cx,ty-19.5*u,0,'bead',2.3*u,2.3*u,0);
  // far from the arch: a lattice of flowers
  const E=A.line,far=(x,y)=>{if(y>A.base)return 999;if(y>A.spring)return Math.abs(x-A.cx)-A.half;let m=1e9;for(let i=0;i<E.length;i+=2)m=Math.min(m,(E[i]-x)**2+(E[i+1]-y)**2);return Math.sqrt(m)};
  const st=78*u,nx=Math.ceil((W/2+more)/st)+1,ny=Math.ceil((H+more)/(st*.5))+1,up=Math.ceil(more/(st*.5));
  for(let j=-1-up;j<ny;j++)for(let i=-nx;i<=nx;i++){
    const x=A.cx+(i+(j&1?.5:0))*st,y=A.top-6*u+(j-1)*st*.5,q=far(x,y);
    if(x<-st*.4-more||x>W+st*.4+more||y<-st*.4-more||y>H+st*.4+more)continue;
    const inside=Math.abs(x-A.cx)<A.half&&y>A.top&&y<A.base;
    if(q>22.4*u+21*u&&!inside&&!(y>A.base-10*u&&y<A.base+36*u&&x>x0-20*u&&x<x1+20*u)){
      S.flower(x,y,17*u,8,[2,0],1,.3927);
      for(let k=0;k<4;k++){const a=.7854+k*1.5708;S.put(x+Math.cos(a)*24*u,y+Math.sin(a)*24*u,a,'leaf',6.6*u,3.1*u,4)}
      for(let k=0;k<2;k++){const a=k*3.1416;S.put(x+Math.cos(a)*(st*.5),y+Math.sin(a)*(st*.5),0,'kite',3.4*u,3.4*u,0)}
    }else if(q>22.4*u+5*u&&!inside&&!(y>A.base-10*u&&y<A.base+30*u))S.put(x,y,0,'kite',3.4*u,3.4*u,0);
  }
  return{pieces:S.out,lines:L};
}
/* the lamp: a small brass diya, drawn once */
function lampPicture(){
  const c=document.createElement('canvas');c.width=360;c.height=200;const x=c.getContext('2d');x.translate(180,64);
  const bowl=new Path2D('M-150 -6C-150 14 -118 40 -96 58C-74 78 -44 92 0 92C44 92 74 78 96 58C118 40 150 14 150 -6C120 12 60 20 0 20C-60 20 -120 12 -150 -6Z');
  let g=x.createLinearGradient(0,-10,0,96);g.addColorStop(0,'#ffd98a');g.addColorStop(.25,'#c98a35');g.addColorStop(.7,'#7a3f16');g.addColorStop(1,'#3b1809');
  x.fillStyle=g;x.fill(bowl);
  x.save();x.clip(bowl);g=x.createRadialGradient(-52,34,4,-52,34,70);g.addColorStop(0,'rgba(255,226,150,.75)');g.addColorStop(1,'rgba(255,200,110,0)');x.fillStyle=g;x.fillRect(-160,-20,320,130);x.restore();
  x.beginPath();x.ellipse(0,-6,150,26,0,0,7);g=x.createLinearGradient(0,-32,0,20);g.addColorStop(0,'#8a4d1b');g.addColorStop(1,'#ffe3a0');x.fillStyle=g;x.fill();
  x.beginPath();x.ellipse(0,-7,134,19,0,0,7);g=x.createRadialGradient(0,-10,6,0,-6,130);g.addColorStop(0,'#fff1b8');g.addColorStop(.3,'#f2b04a');g.addColorStop(1,'#6d2f0e');x.fillStyle=g;x.fill();
  for(let i=-4;i<=4;i++){const a=i/4.6*1.25,X=Math.sin(a)*112,Y=44-Math.abs(i)*3.4+Math.cos(a)*8;x.beginPath();x.ellipse(X,Y,9*Math.cos(a)+2,9,0,0,7);x.fillStyle='#4a1d09';x.fill();x.beginPath();x.ellipse(X,Y,6.4*Math.cos(a)+1.6,6.4,0,0,7);x.fillStyle=i%2?'#e8f3f5':'#ff5f7c';x.fill();x.beginPath();x.arc(X-2,Y-2.4,2,0,7);x.fillStyle='#fff';x.fill()}
  x.beginPath();x.moveTo(-5,-8);x.quadraticCurveTo(-4,-34,0,-44);x.quadraticCurveTo(5,-32,6,-8);x.fillStyle='#f7ead0';x.fill();x.beginPath();x.ellipse(0,-42,4,6,0,0,7);x.fillStyle='#3a1508';x.fill();
  return c;
}
