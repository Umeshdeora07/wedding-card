/* Things that really turn: a mirror ball, a royal umbrella, a chandelier. Each one is a set of flat pieces placed in space.
   Every frame they are turned, put in order of depth and drawn as they would look from the front. */
const MIRROR=0,GOLD=1,GLASS1=2,GLASS2=3,LEAF=4,RELIEF=5,PEARL=6,DARK=7,RUBY=8,PINK=9,EMERALD=10,TEAL=11,SAPPHIRE=12,VIOLET=13,SAFFRON=14,AQUA=15;
function space(tilt,far=1900,rough=.16){
  const T=[];let seed=5;const rnd=()=>(seed=seed*48271%2147483647)/2147483647,jig=k=>(rnd()-.5)*k;
  // a piece at radius r, height y, angle a; w and h are half sizes; its face looks outward nr and down ny
  const put=(shape,r,y,a,w,h,nr,ny,col,turn=0,part=0)=>{const l=Math.hypot(nr,ny)||1,c=Math.cos(turn),s=Math.sin(turn);
    T.push({r,y,a,nr:nr/l,ny:ny/l,col,part,v:SHAPE[shape].map(([p,q])=>[(p*c*w-q*s*h),(p*s*w+q*c*h)]),jx:jig(rough),jy:jig(rough),face:0,q:rnd()})};
  const face=(shape,x,y,z,w,h,col,turn=0)=>{put(shape,z,y,0,w,h,1,0,col,turn);const t=T[T.length-1];t.face=1;t.x=x};
  const ct=Math.cos(-tilt),st=Math.sin(-tilt);
  function pose(spin,o,hideBack){
    const n=T.length;
    for(let i=0;i<n;i++){const t=T[i],a=t.a+spin,ca=t.face?1:Math.cos(a),sa=t.face?0:Math.sin(a);
      const X=t.face?t.x:t.r*sa,Y=t.y,Z=t.r*ca;                                       // middle
      const nx=t.nr*sa,ny=t.ny,nz=t.nr*ca,ux=-t.ny*sa,uy=t.nr,uz=-t.ny*ca;            // face, and its own "down"
      const NY=t.face?0:ny*ct-nz*st,NZ=t.face?1:ny*st+nz*ct,NX=t.face?0:nx;
      const y0=Y*ct-Z*st,z0=Y*st+Z*ct,f=far/(far-z0),cx=X*f,cy=y0*f;
      o.x[i]=cx;o.y[i]=cy;o.z[i]=z0;
      for(let k=0;k<8;k++){const[p,q]=t.v[k];const x=X+ca*p+ux*q,y=Y+uy*q,z=Z-sa*p+uz*q,yy=t.face?y0+q:y*ct-z*st,zz=t.face?z0:y*st+z*ct,g=far/(far-zz);o.S[i*16+k*2]=x*g-cx;o.S[i*16+k*2+1]=yy*g-cy}
      const back=NZ<.03,gone=t.part&&z0<-10;const zc=Math.max(Math.abs(NZ),.3),sg=back?-1:1;
      o.sx[i]=Math.max(-1.6,Math.min(1.6,sg*NX/zc+t.jx));o.sy[i]=Math.max(-1.6,Math.min(1.6,sg*NY/zc+t.jy));
      o.k[i]=gone||back&&hideBack?0:1;o.dim[i]=back?.55:1;
    }
  }
  return{T,put,face,pose,rnd};
}
const RING=Math.PI*2;
function mirrorBall(){
  const s=space(.16),R=335,rows=17;
  for(let j=0;j<rows;j++){const la=(j-(rows-1)/2)/(rows)*Math.PI*.985,r=R*Math.cos(la),y=R*Math.sin(la),n=Math.max(5,Math.round(RING*r/49)),w=RING*r/n*.46,h=R*Math.PI/rows*.445,belt=j==8;
    for(let i=0;i<n;i++)s.put('box',r,y,(i+(j%2)*.5)/n*RING,w,h,Math.cos(la),Math.sin(la),belt?(i%2?PINK:GOLD):MIRROR)}
  for(let i=0;i<7;i++)s.face('bead',0,-R-20-i*22,0,i?6.5:15,i?8.5:12,GOLD);
  return{...s,hide:true};
}
function umbrella(extra){
  const s=space(.13,1900,.05),R=425,top=-385,rim=-105,h=rim-top,G=16;
  for(let j=1;j<=8;j++){const t=(j-.45)/8*1.5,r=R*Math.sin(t)/Math.sin(1.5),y=rim-h*Math.cos(t)+h*Math.cos(1.5),n=j<2?G:j<5?G*2:G*3,w=RING*r/n*.455,hh=h*1.18/8*.60;
    for(let i=0;i<n;i++){const g=Math.floor(i/(n/G)),k=n/G,mid=k==3&&i%3==1;s.put('box',r,y,(i+.5)/n*RING,w,hh,Math.sin(t)*h,-Math.cos(t)*R,j==8?GOLD:j==6&&mid?MIRROR:j==4&&k==2?(g%2?RUBY:SAFFRON):g%2?SAFFRON:RUBY)}}
  const N=G*3;for(let i=0;i<N;i++){const a=(i+.5)/N*RING;s.put('drop',R+4,rim+32,a,23,13,1,.05,i%3==1?PEARL:GOLD,-1.5708);if(i%3==1)s.put('bead',R+4,rim+64,a,7.5,7.5,1,0,PINK)}
  for(let i=0;i<G;i++){const a=i/G*RING,m=i%2?7:4;for(let k=0;k<m;k++)s.put('bead',R-3,rim+34+k*25,a,12,12,1,0,k==m-1?MIRROR:k%2?PEARL:SAFFRON);s.put('drop',R-3,rim+42+m*25,a,20,11,1,0,EMERALD,-1.5708)}
  s.face('bead',0,top-6,90,19,13,GOLD);s.face('bead',0,top-28,90,12,12,RUBY);s.face('drop',0,top-56,90,20,9,GOLD,1.5708);
  for(let i=0;i<20;i++)s.face('box',0,rim+10+i*25,0,7,11,i%2?GOLD:PEARL);
  for(const p of extra){s.face('box',p.x,p.y+300,60,1,1,p.col);const t=s.T[s.T.length-1];t.v=p.v;t.jx=p.tx*.44;t.jy=p.ty*.44}
  return{...s,hide:false};
}
function chandelier(){
  const s=space(.10),candles=[],M=14;
  const tier=(r,y,n,c,big)=>{for(let i=0;i<n;i++){const a=(i+.5)/n*RING;s.put('box',r,y,a,RING*r/n*.45,10,1,-.12,i%2?GOLD:MIRROR);s.put('drop',r,y+38*big,a,24*big,9.5*big,1,.1,[MIRROR,AQUA,MIRROR,RUBY][i%4],-1.5708);if(i%2)s.put('bead',r,y+72*big,a,8,8,1,0,GOLD)}
    for(let i=0;i<c;i++){const a=(i+.25)/c*RING;s.put('box',r+4,y-19,a,14,6,1,-.5,GOLD);s.put('box',r+4,y-45,a,6.5,20,1,0,PEARL);candles.push({r:r+4,y:y-68,a,s:big})}};
  const rope=(r0,y0,r1,y1,sag,n,m,c)=>{for(let j=0;j<m;j++)for(let i=0;i<n;i++){const t=(i+.5)/n,r=r0+(r1-r0)*t,y=y0+(y1-y0)*t+Math.sin(Math.PI*t)*sag;s.put('bead',r,y,j/m*RING,9.5,9.5,1,-.3,c[i%c.length],0,1)}};
  rope(40,-330,205,-150,46,12,8,[MIRROR,GOLD]);rope(205,-140,425,60,62,15,M,[MIRROR,AQUA]);rope(420,80,24,300,52,22,M,[MIRROR,GOLD,MIRROR,RUBY]);
  tier(210,-140,26,8,.82);tier(430,70,50,M,1);
  for(let i=0;i<10;i++)s.put('leaf',52,-352,i/10*RING,24,12,1,-.2,GOLD,1.5708);
  for(const[y,w,h,c]of[[-440,7,9,GOLD],[-418,7,9,GOLD],[-396,14,11,GOLD],[-290,20,24,RUBY],[-248,12,12,GOLD],[-212,17,20,MIRROR],[-176,11,11,GOLD],[-60,24,28,EMERALD],[-14,13,13,GOLD],[28,20,22,MIRROR],[318,26,24,RUBY],[352,12,12,GOLD]])s.face('bead',0,y,0,w,h,c);s.face('drop',0,388,0,28,12,MIRROR,-1.5708);
  return{...s,hide:false,candles};
}
