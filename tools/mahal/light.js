/* The mirror wall. Thousands of small cut mirrors, each one curved like the real ones in a Sheesh Mahal,
   so each one shows its own tiny picture of the flame. Drawn with WebGL, no libraries. */
function mirrorWall(canvas){
const opt={alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'high-performance'};
let g=canvas.getContext('webgl2',opt);const two=!!g;
if(!g)g=canvas.getContext('webgl',opt);
if(!g)return null;
const ia=two?null:g.getExtension('ANGLE_instanced_arrays');
if(!two&&!ia)return null;
const divisor=(l,d)=>two?g.vertexAttribDivisor(l,d):ia.vertexAttribDivisorANGLE(l,d);
const many=(n,c)=>two?g.drawArraysInstanced(g.TRIANGLES,0,n,c):ia.drawArraysInstancedANGLE(g.TRIANGLES,0,n,c);

/* ---------- shaders ---------- */
const COMMON=`precision highp float;
uniform vec4 uV;        // width, height, device pixels per pixel, unit
uniform vec4 uL[2];     // the two flames: x, y, height over the wall, power
uniform vec3 uC[2];     // their colours
uniform vec3 uAmb,uSky; // light that is always there; what the mirrors see above them
uniform vec4 uWave;     // colour change: x, y, radius, softness
uniform vec4 uParty;    // disco: strength, turn, x, y
uniform float uT;
uniform vec3 uCam;      // the camera: the point it looks at, and zoom
vec4 lens(vec2 p){return vec4(((p-uCam.xy)*uCam.z/uV.xy+.5)*vec2(2.,-2.)+vec2(-1.,1.),0.,1.);}
`;
const LIGHT=`
float reach(vec4 L,float r2){float R=250.*uV.w;return L.w/(1.+r2/(R*R));}
// what one curved mirror shows of one flame; s is the slope of the glass at this point
vec3 inGlass(vec4 L,vec3 C,vec2 P,vec2 s,vec3 tint){
  vec3 l=vec3(L.xy-P,L.z);float r2=dot(l,l);l/=sqrt(r2);
  float f=reach(L,r2);
  vec2 q=s-l.xy/(1.+l.z);q.y=-q.y;
  float y=q.y*2.5+.1,e=q.x*q.x*46./max(1.2-y,.14)+y*y*1.5;
  float core=exp(-e*1.5),halo=exp(-dot(q,q)*8.);
  return (C*tint*(halo*1.05+.16*l.z)+mix(C*tint,vec3(1.,.97,.9),.72)*core*3.2)*f;
}
vec3 party(vec2 s){                       // coloured spotlights, only in the DJ room
  float a=uParty.y;vec3 c=vec3(0.);
  c+=vec3(1.,.16,.62)*exp(-14.*dot(s-.55*vec2(cos(a),sin(a*1.3)),s-.55*vec2(cos(a),sin(a*1.3))));
  c+=vec3(.12,.75,1.)*exp(-14.*dot(s-.55*vec2(cos(a+2.1),sin(a*.9+1.)),s-.55*vec2(cos(a+2.1),sin(a*.9+1.))));
  c+=vec3(.62,.3,1.)*exp(-14.*dot(s-.5*vec2(cos(4.2-a),sin(a*1.1+4.)),s-.5*vec2(cos(4.2-a),sin(a*1.1+4.))));
  return c*uParty.x;
}
`;
const VS_PIECE=`attribute vec2 aB;attribute vec4 s0,s1,s2,s3,m0,m1,i0;
uniform vec4 uX;                          // picture: x, y, scale, turn
uniform vec4 uPa[16],uPb[16];             // colours before and after the wave: r, g, b, kind
varying vec4 vA,vB,vC,vD;
vec2 cr(float k){return k<.5?s0.xy:k<1.5?s0.zw:k<2.5?s1.xy:k<3.5?s1.zw:k<4.5?s2.xy:k<5.5?s2.zw:k<6.5?s3.xy:s3.zw;}
void main(){
  float c0=cos(uX.w),n0=sin(uX.w);
  vec2 at=uX.xy+uX.z*(mat2(c0,n0,-n0,c0)*m0.xy);
  float past=uWave.z-distance(at,uWave.xy)-(i0.y-.5)*uWave.w;
  float w=clamp(past/uWave.w,0.,1.)*step(.001,uWave.z);          // 0 before the wave, 1 after it
  float turn=m1.z+w*3.14159;
  float cx=cos(turn),sz=m0.w*uX.z;
  float cs=max(abs(cx),.08);
  vec2 a=cr(aB.x)*sz,b=cr(aB.x>6.5?0.:aB.x+1.)*sz;
  a.x*=cs;b.x*=cs;
  vec2 e=b-a;vec2 n=normalize(vec2(e.y,-e.x)+1e-5);if(dot(n,a+b)<0.)n=-n;
  float h=max(dot(a,n),.01),rho=max(i0.w*sz,.5);
  float grow=1.+.8/rho;
  vec2 l=aB.y<.5?vec2(0.):(aB.y<1.5?a:b)*grow;
  float r=m0.z+uX.w,c=cos(r),s=sin(r);mat2 M=mat2(c,s,-s,c);
  vec2 pos=at+M*l;
  gl_Position=lens(pos);
  vec4 col=w<.5?uPa[int(i0.x+.5)]:uPb[int(i0.x+.5)];
  vA=vec4(pos,M*(l/rho));
  vB=vec4(aB.y<.5?h:h*(1.-grow),M*n,i0.y);
  vC=col;
  float side=sin(turn);
  vD=vec4(m1.xy+M*vec2(side*1.1,0.),m1.w,i0.z);
}`;
const FS_PIECE=COMMON+LIGHT+`varying vec4 vA,vB,vC,vD;
uniform vec3 uGround;
void main(){
  float a=clamp(vB.x*uV.z*uCam.z+.5,0.,1.);
  float rim=1.-smoothstep(0.,1.7*uV.w,vB.x);
  float kind=vC.w;vec3 tint=vC.rgb;
  float glass=step(kind,1.5),gold=step(1.5,kind)*step(kind,2.5),pearl=step(2.5,kind);
  float bend=mix(.95,.62,glass);
  vec2 s=vD.xy+vA.zw*bend+vB.yz*rim*.6;
  float up=clamp(.5-s.y*.62-s.x*.22,0.,1.);
  vec3 room=mix(uGround*(.30+.5*up)+uSky*.05,uSky*(.34+1.1*vB.w*vB.w)*(.55+.5*up),smoothstep(.38,.70,up));
  vec2 k=s-vec2(-.30,-.40);
  float win=smoothstep(.030,.004,dot(k,k))*(.35+.65*vB.w);
  vec3 c=tint*(room*(glass+gold*.9+pearl*.5)+uAmb*(.16*glass+.55*gold+.9*pearl))+uSky*win*(glass*.9+gold*.25);
  for(int i=0;i<2;i++){
    c+=inGlass(uL[i],uC[i],vA.xy,s,tint)*(glass+gold*.55+pearl*.18);
    vec3 l=vec3(uL[i].xy-vA.xy,uL[i].z);float r2=dot(l,l);l/=sqrt(r2);
    float f=reach(uL[i],r2),df=max(dot(normalize(vec3(s,1.)),l),0.);
    c+=tint*uC[i]*f*df*(gold*1.05+pearl*.95+glass*.10);
  }
  if(uParty.x>0.)c+=party(s*1.1)*(glass+gold*.4)*mix(vec3(1.),tint,.35);
  c*=mix(1.,.72,rim*(1.-glass*.6));
  c+=tint*vD.z;
  gl_FragColor=vec4(c*a,a);
}`;
/* star shaped glints on the mirrors that throw the flame straight at you */
const VS_GLINT=`attribute vec2 aB;attribute vec4 m0,m1,i0;uniform vec4 uX;uniform float uGl;varying vec3 vG;varying vec3 vK;
void main(){
  float c0=cos(uX.w),n0=sin(uX.w);vec2 at=uX.xy+uX.z*(mat2(c0,n0,-n0,c0)*m0.xy);
  float best=0.;vec3 col=vec3(0.);
  for(int i=0;i<2;i++){
    vec3 l=vec3(uL[i].xy-at,uL[i].z);float r2=dot(l,l);l/=sqrt(r2);
    vec2 q=m1.xy*1.25+vec2(sin(m1.z),0.)-l.xy/(1.+l.z);
    float R=230.*uV.w,p=exp(-dot(q,q)*210.)*uL[i].w/(1.+r2/(R*R));
    if(p>best){best=p;col=uC[i];}
  }
  float sz=(best-.16)*uGl*(.55+.75*i0.y);
  vec2 l=aB*(sz>0.?(7.+22.*sz)*uV.w:0.);
  gl_Position=lens(at+l);if(sz<=0.)gl_Position=vec4(9.,9.,0.,1.);
  vG=vec3(aB,min(sz*1.7,1.));vK=mix(col,vec3(1.),.55);
}`;
const FS_GLINT=`precision highp float;varying vec3 vG;varying vec3 vK;
void main(){vec2 p=abs(vG.xy);float d=length(p);
  float s=exp(-d*7.)*.9+exp(-p.x*26.)*exp(-p.y*3.6)*.8+exp(-p.y*26.)*exp(-p.x*3.6)*.8;
  gl_FragColor=vec4(vK*s*smoothstep(1.,.55,d)*vG.z,0.);}`;
const VS_FULL=`attribute vec2 aB;varying vec2 vU;void main(){vU=aB*.5+.5;gl_Position=vec4(aB,0.,1.);}`;
/* the plaster behind the mirrors, with the arched niche and the shadow of its edge */
const FS_WALL=COMMON+`varying vec2 vU;
uniform sampler2D uNoise,uNiche;uniform vec4 uGa,uGb,uHa,uHb;uniform vec2 uNr;   // outer and inner colour, before and after
float edge(vec2 P){vec2 q=P/uV.xy;return (texture2D(uNiche,q).r-.5)*uNr.x+240.*length(max(abs(q-.5)-.5,0.));}
void main(){
  vec2 P=(vec2(vU.x,1.-vU.y)-.5)*uV.xy/uCam.z+uCam.xy;float u=uV.w;
  float n=texture2D(uNoise,P/(210.*u)).r,n2=texture2D(uNoise,P/(47.*u)+.31).r;
  float d=edge(P),in_=smoothstep(.8,-.8,d);
  float w=step(.001,uWave.z)*smoothstep(-.5,.5,(uWave.z-distance(P,uWave.xy)-uWave.w*.5)/uWave.w+(n-.5)*.5);
  vec3 gr=mix(mix(uGa.rgb,uGb.rgb,w),mix(uHa.rgb,uHb.rgb,w),in_)*(.80+.26*n+.16*n2);
  vec3 c=gr*uAmb;
  float ao=mix(1.,.55+.45*smoothstep(0.,46.*u,-d),in_)*mix(.7+.3*smoothstep(0.,12.*u,d),1.,in_);
  c*=pow(vec3(ao),vec3(.78,1.,1.28));
  for(int i=0;i<2;i++){
    vec3 l=vec3(uL[i].xy-P,uL[i].z*.55);float r2=dot(l,l);l/=sqrt(r2);
    float R=175.*u,f=uL[i].w/(1.+r2/(R*R));
    float sh=mix(1.,smoothstep(3.*u,-7.*u,edge(P+(uL[i].xy-P)*.17)),in_*.8);
    c+=(gr*(.35+.65*l.z)*1.12+vec3(.13,.09,.05)*pow(l.z,3.5)*(1.-.8*gr.g))*uC[i]*f*sh;
  }
  if(uParty.x>0.){                                        // light thrown on the wall by the mirror ball
    vec2 q=P-uParty.zw;float r=length(q)/u,a=atan(q.y,q.x)*2.546+uParty.y*1.6,ring=log(r+30.)*5.2;
    float id=floor(ring);a+=mod(id,2.)*.5+uParty.y*.35*sin(id*2.1);
    vec2 k=vec2(fract(a)-.5,fract(ring)-.5);
    float spot=smoothstep(.30,.10,length(k*vec2(1.,.9)));
    float h=fract(sin(floor(a)*12.9+id*78.2)*43758.5);
    vec3 pc=h<.33?vec3(1.,.2,.62):h<.66?vec3(.2,.72,1.):vec3(.72,.42,1.);
    c+=pc*spot*uParty.x*.42*(.4+.6*h);
  }
  vec2 v=vU-.5;c*=1.-.55*dot(v,v);
  gl_FragColor=vec4(c,1.);
}`;
/* gold lines */
const VS_LINE=`attribute vec4 l0;attribute vec4 l1;uniform vec4 uX;uniform float uShow;varying vec4 vA;varying vec4 vS;
void main(){float c0=cos(uX.w),n0=sin(uX.w);mat2 M=mat2(c0,n0,-n0,c0);
  float hw=l1.x*uX.z+.7;vec2 n=M*l0.zw;vec2 pos=uX.xy+uX.z*(M*l0.xy)+n*hw*l1.y;
  gl_Position=lens(pos);
  vA=vec4(pos,n*l1.y);vS=vec4(l1.y*hw,hw-.7,l1.z,l1.w);}`;
const FS_LINE=COMMON+LIGHT+`varying vec4 vA,vS;uniform float uShow;uniform vec3 uGold;
void main(){
  float a=clamp((vS.y-abs(vS.x))*uV.z*uCam.z+.5,0.,1.)*smoothstep(0.,.03,uShow*1.04-vS.z);
  vec2 s=vA.zw*.95;float up=clamp(.5-s.y*.7-s.x*.25,0.,1.);
  vec3 c=uGold*(uSky*up*up*1.0+uAmb*.55);
  for(int i=0;i<2;i++){
    vec3 l=vec3(uL[i].xy-vA.xy,uL[i].z);float r2=dot(l,l);l/=sqrt(r2);
    float f=reach(uL[i],r2),df=max(dot(normalize(vec3(s,1.)),l),0.);
    vec2 q=s-l.xy/(1.+l.z);
    c+=(uGold*df*1.1+vec3(1.,.92,.7)*exp(-dot(q,q)*30.)*.9)*uC[i]*f;
  }
  float tip=smoothstep(.05,0.,abs(uShow*1.04-vS.z))*step(uShow,.999)*step(.001,uShow);
  c+=vec3(1.,.8,.45)*tip*1.6;
  gl_FragColor=vec4(c*a,a);
}`;
/* flames: x, y, size, power, lean, seed, colour */
const VS_FLAME=`attribute vec2 aB;attribute vec4 f0,f1;varying vec4 vF;varying vec3 vK;
void main(){vec2 q=vec2(aB.x*3.2,aB.y*2.7+.75);vec2 pos=f0.xy+vec2(q.x*.5,-q.y)*f0.z;
  gl_Position=lens(pos);vF=vec4(q,f1.xy);vK=vec3(f0.w,f1.z,f1.w);}`;
const FS_FLAME=COMMON+`varying vec4 vF;varying vec3 vK;uniform sampler2D uNoise;
void main(){
  float y=vF.y,yy=clamp(y,0.,1.);
  float wob=texture2D(uNoise,vec2(vF.w*.37+yy*.35-uT*.55,vF.w)).r-.5,wo2=texture2D(uNoise,vec2(vF.w*.71+yy*.9-uT*1.3,vF.w*.3+.5)).r-.5;
  float x=vF.x-(wob*1.1+wo2*.45)*yy*yy-vF.z*yy*yy*1.5;
  float tall=1.+wob*.28;y/=tall;yy=clamp(y,0.,1.);
  float w=.98*pow(yy+.03,.46)*pow(1.-yy,.86)+.0001;
  float d=abs(x)/w,in_=step(-.02,y)*step(y,1.);
  float body=smoothstep(1.,.45,d)*in_,core=smoothstep(.72,.05,d)*smoothstep(.02,.24,y)*smoothstep(1.,.45,y);
  vec3 warm=mix(vec3(1.,.56,.14),vec3(1.,.47,.26),vK.y),heart=mix(vec3(1.,.93,.70),vec3(1.,.90,.80),vK.y);
  vec3 c=mix(warm,heart,core)*body*(.85+.75*core);
  c=mix(c,vec3(.20,.32,.95)*body*.75,smoothstep(.20,.0,y)*.8);
  float r=length(vec2(vF.x*.62,vF.y-.42));
  float halo=(exp(-r*2.3)*.42+exp(-r*5.)*.35)*smoothstep(2.,1.1,r);
  c+=warm*halo*(1.+wob*.5);
  if(vK.z>0.){c=mix(vec3(1.,.42,.04),vec3(1.,.90,.52),core)*body+warm*halo*.22;gl_FragColor=vec4(c*vK.x,body*vK.x*vK.z);return;}   // in a bright room a flame has to cover what is behind it
  gl_FragColor=vec4(c*vK.x,clamp(body*1.1+exp(-r*3.4)*.30,0.,.92)*min(vK.x,1.));
}`;
const VS_PIC=`attribute vec2 aB;uniform vec4 uR;varying vec2 vU;
void main(){vU=vec2(aB.x*.5+.5,aB.y*.5+.5);vec2 pos=uR.xy+aB*uR.zw;gl_Position=lens(pos);}`;
const FS_PIC=`precision highp float;varying vec2 vU;uniform sampler2D uTex;uniform vec4 uTint;void main(){vec4 t=texture2D(uTex,vU);gl_FragColor=vec4(t.rgb*uTint.rgb,t.a)*uTint.a;}`;
/* words: gold leaf and ivory ink on the plaster, uncovered from left to right */
const FS_WORD=COMMON+`varying vec2 vU;varying vec2 vP;uniform sampler2D uTex;uniform vec4 uHow;   // shown, alpha, own light, sweep
void main(){
  vec4 t=texture2D(uTex,vU);float e=uHow.x*1.35-.2-vU.x-(vU.y-.5)*.06;float m=smoothstep(-.02,.14,e);
  vec3 c=t.rgb*uHow.z;
  for(int i=0;i<2;i++){vec3 l=vec3(uL[i].xy-vP,uL[i].z);float r2=dot(l,l);float R=260.*uV.w;c+=t.rgb*mix(vec3(.86),uC[i],.35)*(uL[i].w/(1.+r2/(R*R)))*.42*step(.7,uHow.z);}
  float edge=exp(-pow((e-.05)*16.,2.))*step(uHow.x,.999)+exp(-pow((vU.x+(vU.y-.5)*.12-uHow.w)*15.,2.))*.8;
  c+=(t.rgb*.8+vec3(.5,.38,.2)*t.a)*edge;
  gl_FragColor=vec4(c,t.a)*m*uHow.y;
}`;
const VS_WORD=`attribute vec2 aB;uniform vec4 uR;varying vec2 vU;varying vec2 vP;
void main(){vU=aB*.5+.5;vP=uR.xy+aB*uR.zw;gl_Position=lens(vP);}`;
/* sparks: x, y, size, strength, colour */
const VS_SPARK=`attribute vec2 aB;attribute vec4 f0,f1;varying vec2 vQ;varying vec3 vK;
void main(){vQ=aB;vK=f1.rgb*f0.w;gl_Position=lens(f0.xy+aB*f0.z);}`;
const FS_SPARK=`precision highp float;varying vec2 vQ;varying vec3 vK;
void main(){float d=length(vQ),e=(exp(-d*d*42.)*1.5+exp(-d*5.)*.55)*smoothstep(1.,.6,d);gl_FragColor=vec4(vK*e,min(max(vK.r,vK.g)*e*.9,.85));}`;
/* glow */
const FS_BRIGHT=`precision highp float;varying vec2 vU;uniform sampler2D uTex;uniform vec2 uPx;uniform float uCut;
void main(){vec3 c=(texture2D(uTex,vU+uPx*vec2(-1.,-1.)).rgb+texture2D(uTex,vU+uPx*vec2(1.,-1.)).rgb+texture2D(uTex,vU+uPx*vec2(-1.,1.)).rgb+texture2D(uTex,vU+uPx).rgb)*.25;c=min(c,vec3(2.2));
  float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(uCut,uCut+.42,m),1.);}`;
const FS_BLUR=`precision highp float;varying vec2 vU;uniform sampler2D uTex;uniform vec2 uPx;
void main(){vec3 c=texture2D(uTex,vU).rgb*.227;
  c+=(texture2D(uTex,vU+uPx*1.385).rgb+texture2D(uTex,vU-uPx*1.385).rgb)*.316;
  c+=(texture2D(uTex,vU+uPx*3.231).rgb+texture2D(uTex,vU-uPx*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}`;
const FS_SUM=`precision highp float;varying vec2 vU;uniform sampler2D uTex,uG1,uG2;uniform vec4 uK;uniform vec2 uFl,uAsp;
void main(){vec3 c=texture2D(uTex,vU).rgb+texture2D(uG1,vU).rgb*uK.x+texture2D(uG2,vU).rgb*uK.y;
  if(uK.z>0.){float r=length((vU-uFl)*uAsp);c=c*(1.+uK.z*1.5)+vec3(1.,.80,.50)*(exp(-r*r/(.012+.30*uK.z*uK.z))*2.4*uK.z+exp(-r*2.2)*1.1*uK.z*uK.z+.75*uK.z*uK.z*uK.z);}   // the light of the two flames as one
  float m=max(c.r,max(c.g,c.b)),k=m>.80?.80+.20*(1.-exp(-(m-.80)/.36)):m;                // bright colours roll off softly towards white
  c*=k/max(m,1e-4);float over=smoothstep(1.05,3.4,m);c=mix(c,vec3(1.,.95,.84)*k,over*.75);
  float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);
  gl_FragColor=vec4(c+(n-.5)/255.,1.);}`;

/* ---------- set-up, also run again if the phone takes the graphics away for a while ---------- */
const HEAD=COMMON.replace('precision highp float;','');
let P={},buf={},tex={},fb={},lost=false;
const lists={};                                                      // named groups of pieces and lines, kept to refill after a loss
function prog(vs,fs,at){
  const p=g.createProgram();
  for(const[t,s]of[[g.VERTEX_SHADER,(/uV|lens/.test(vs)?'precision highp float;'+HEAD:'precision highp float;')+vs],[g.FRAGMENT_SHADER,fs]]){
    const h=g.createShader(t);g.shaderSource(h,s);g.compileShader(h);
    if(!g.getShaderParameter(h,g.COMPILE_STATUS)&&!g.isContextLost())throw Error(g.getShaderInfoLog(h)+s.slice(0,200));g.attachShader(p,h)}
  at.forEach((n,i)=>g.bindAttribLocation(p,i,n));g.linkProgram(p);
  if(!g.getProgramParameter(p,g.LINK_STATUS)&&!g.isContextLost())throw Error(g.getProgramInfoLog(p));
  const u={};for(let i=0,n=g.getProgramParameter(p,g.ACTIVE_UNIFORMS);i<n;i++){const a=g.getActiveUniform(p,i),k=a.name.replace('[0]','');u[k]=g.getUniformLocation(p,a.name)}
  return{p,u};
}
const texture=(w,h,data,wrap,fmt=g.RGBA)=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);
  g.pixelStorei(g.UNPACK_ALIGNMENT,1);g.texImage2D(g.TEXTURE_2D,0,fmt,w,h,0,fmt,g.UNSIGNED_BYTE,data);
  for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,wrap||g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,wrap||g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);return t};
const hdr=two&&(g.getExtension('EXT_color_buffer_float')||g.getExtension('EXT_color_buffer_half_float'));      // room for light brighter than white
const target=(w,h)=>{const t=texture(w,h,null),f=g.createFramebuffer();if(hdr)g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,w,h,0,g.RGBA,g.HALF_FLOAT,null);g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);return{t,f,w,h}};
function noise(){                                                    // soft noise that repeats
  const n=128,o=new Float32Array(n*n);let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
  for(const[c,a]of[[4,.5],[8,.28],[16,.15],[32,.07]]){const r=Array.from({length:c*c},rnd),s=n/c;
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){const X=x/s,Y=y/s,i=X|0,j=Y|0,f=X-i,h=Y-j,u=f*f*(3-2*f),v=h*h*(3-2*h),q=(a,b)=>r[(b%c)*c+a%c];
      o[y*n+x]+=a*((q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v)}}
  return texture(n,n,Uint8Array.from(o,v=>v*255),g.REPEAT,g.LUMINANCE);
}
let W=1,H=1,dpr=1,unit=1,niche=null,lamp=null;
function start(){
  P={piece:prog(VS_PIECE,FS_PIECE,['aB','s0','s1','s2','s3','m0','m1','i0']),glint:prog(VS_GLINT,FS_GLINT,['aB','m0','m1','i0']),
    wall:prog(VS_FULL,FS_WALL,['aB']),line:prog(VS_LINE,FS_LINE,['l0','l1']),flame:prog(VS_FLAME,FS_FLAME,['aB','f0','f1']),pic:prog(VS_PIC,FS_PIC,['aB']),word:prog(VS_WORD,FS_WORD,['aB']),spark:prog(VS_SPARK,FS_SPARK,['aB','f0','f1']),
    bright:prog(VS_FULL,FS_BRIGHT,['aB']),blur:prog(VS_FULL,FS_BLUR,['aB']),sum:prog(VS_FULL,FS_SUM,['aB'])};
  const fan=[];for(let k=0;k<8;k++)fan.push(k,0,k,1,k,2);
  buf={fan:make(new Float32Array(fan)),quad:make(new Float32Array([-1,-1,1,-1,-1,1,-1,1,1,-1,1,1])),flame:g.createBuffer()};
  tex={noise:noise(),niche:niche?texture(niche.w,niche.h,niche.d,0,g.LUMINANCE):texture(1,1,new Uint8Array([255]),0,g.LUMINANCE),lamp:null};
  if(lamp)setLamp(lamp);
  g.disable(g.DEPTH_TEST);g.enable(g.BLEND);
  for(const k in lists){const l=lists[k];l.b=null;l.dirty=3;l.lb=null}
  targets();
}
const make=d=>{const b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,d,g.STATIC_DRAW);return b};
function targets(){
  for(const k in fb){g.deleteFramebuffer(fb[k].f);g.deleteTexture(fb[k].t)}
  const w=canvas.width,h=canvas.height,q=(n)=>[Math.max(2,Math.round(w/n)),Math.max(2,Math.round(h/n))];
  const s=Math.max(2,Math.round(4*dpr/2));
  fb={main:target(w,h),a:target(...q(s)),b:target(...q(s)),c:target(...q(s*4)),d:target(...q(s*4))};
}
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();lost=true});
canvas.addEventListener('webglcontextrestored',()=>{lost=false;fb={};start()});

/* ---------- pieces ---------- */
/* a group holds n pieces: S = 8 corners, M = x,y,turn,size,slopex,slopey,flip,glow, I = colour, random, random, radius */
function group(name,n){return lists[name]={n,max:n,S:new Float32Array(n*16),M:new Float32Array(n*8),I:new Float32Array(n*4),dirty:3,b:null,lines:null,lb:null,ln:0}}
function lines(name,rows){                                           // rows: [halfwidth, x,y, x,y, ...] or {w,p,closed,from,to}
  const l=lists[name],o=[];
  for(const r of rows){const p=r.p,n=p.length/2;if(n<2)continue;let L=0;const len=[0];for(let i=1;i<n;i++)len.push(L+=Math.hypot(p[i*2]-p[i*2-2],p[i*2+1]-p[i*2-1]));
    const V=[];for(let i=0;i<n;i++){let a=i?i-1:(r.closed?n-2:0),b=i<n-1?i+1:(r.closed?1:n-1);let dx=p[b*2]-p[a*2],dy=p[b*2+1]-p[a*2+1];const k=Math.hypot(dx,dy)||1;dx/=k;dy/=k;V.push([p[i*2],p[i*2+1],dy,-dx,(r.from||0)+len[i]/L*((r.to||1)-(r.from||0))])}
    for(let i=0;i<n-1;i++){const a=V[i],b=V[i+1],w=typeof r.w=='function'?[r.w(i/(n-1)),r.w((i+1)/(n-1))]:[r.w,r.w];const q=(v,s,h)=>o.push(v[0],v[1],v[2],v[3],h,s,v[4],0);
      q(a,-1,w[0]);q(a,1,w[0]);q(b,-1,w[1]);q(b,-1,w[1]);q(a,1,w[0]);q(b,1,w[1])}}
  l.lines=new Float32Array(o);l.ln=o.length/8;l.lb=null;
}
function upload(l){
  if(!l.b){l.b=[g.createBuffer(),g.createBuffer(),g.createBuffer()];l.dirty=3}
  if(l.dirty&2){g.bindBuffer(g.ARRAY_BUFFER,l.b[0]);g.bufferData(g.ARRAY_BUFFER,l.S,g.DYNAMIC_DRAW);g.bindBuffer(g.ARRAY_BUFFER,l.b[2]);g.bufferData(g.ARRAY_BUFFER,l.I,g.DYNAMIC_DRAW)}
  if(l.dirty&1){g.bindBuffer(g.ARRAY_BUFFER,l.b[1]);g.bufferData(g.ARRAY_BUFFER,l.M,g.DYNAMIC_DRAW)}
  l.dirty=0;
}
let on=0;
const attr=(i,b,n,st,of,d)=>{g.bindBuffer(g.ARRAY_BUFFER,b);g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,g.FLOAT,false,st*4,of*4);divisor(i,d);on=Math.max(on,i+1)};
const only=n=>{for(let i=n;i<on;i++){g.disableVertexAttribArray(i);divisor(i,0)}on=n};
function common(p,s){
  const u=p.u;g.useProgram(p.p);
  u.uV&&g.uniform4f(u.uV,W,H,dpr,unit);
  u.uL&&g.uniform4fv(u.uL,s.L);u.uC&&g.uniform3fv(u.uC,s.C);
  u.uAmb&&g.uniform3fv(u.uAmb,s.amb);u.uSky&&g.uniform3fv(u.uSky,s.sky);
  u.uWave&&g.uniform4fv(u.uWave,s.wave);u.uParty&&g.uniform4fv(u.uParty,s.party);
  u.uT&&g.uniform1f(u.uT,s.t);const c=s.cam||[W/2,H/2,1];u.uCam&&g.uniform3f(u.uCam,c[0],c[1],c[2]);
}
const bindTex=(u,i,t)=>{g.activeTexture(g.TEXTURE0+i);g.bindTexture(g.TEXTURE_2D,t);g.uniform1i(u,i)};
function pieces(s,name,x,pa,pb,ground){
  const l=lists[name];if(!l||!l.n)return;upload(l);const p=P.piece;common(p,s);
  g.uniform4fv(p.u.uX,x);g.uniform4fv(p.u.uPa,pa);g.uniform4fv(p.u.uPb,pb);g.uniform3fv(p.u.uGround,ground);
  g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
  attr(0,buf.fan,2,2,0,0);for(let i=0;i<4;i++)attr(1+i,l.b[0],4,16,i*4,1);attr(5,l.b[1],4,8,0,1);attr(6,l.b[1],4,8,4,1);attr(7,l.b[2],4,4,0,1);only(8);
  many(24,l.n);
}
function glints(s,name,x,k){
  const l=lists[name];if(!l||!l.n||k<=0)return;const p=P.glint;common(p,s);g.uniform4fv(p.u.uX,x);g.uniform1f(p.u.uGl,k);
  g.blendFunc(g.ONE,g.ONE);attr(0,buf.quad,2,2,0,0);attr(1,l.b[1],4,8,0,1);attr(2,l.b[1],4,8,4,1);attr(3,l.b[2],4,4,0,1);only(4);many(6,l.n);
}
function goldLines(s,name,x,show){
  const l=lists[name];if(!l||!l.lines||!l.ln||show<=0)return;if(!l.lb)l.lb=make(l.lines);
  const p=P.line;common(p,s);g.uniform4fv(p.u.uX,x);g.uniform1f(p.u.uShow,show);g.uniform3fv(p.u.uGold,s.gold);
  g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);attr(0,l.lb,4,8,0,0);attr(1,l.lb,4,8,4,0);only(2);g.drawArrays(g.TRIANGLES,0,l.ln);
}
function flames(s,list){
  if(!list.length)return;const d=new Float32Array(list.length*8);list.forEach((f,i)=>d.set([f.x,f.y,f.s,f.p,f.lean||0,f.seed||0,f.hue||0,f.solid||0],i*8));
  g.bindBuffer(g.ARRAY_BUFFER,buf.flame);g.bufferData(g.ARRAY_BUFFER,d,g.DYNAMIC_DRAW);
  const p=P.flame;common(p,s);bindTex(p.u.uNoise,0,tex.noise);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
  attr(0,buf.quad,2,2,0,0);attr(1,buf.flame,4,8,0,1);attr(2,buf.flame,4,8,4,1);only(3);many(6,list.length);
}
function lamps(s,list){
  if(!tex.lamp)return;const p=P.pic;common(p,s);bindTex(p.u.uTex,0,tex.lamp);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);attr(0,buf.quad,2,2,0,0);only(1);
  for(const l of list){g.uniform4f(p.u.uR,l.x,l.y,l.w,l.h);g.uniform4f(p.u.uTint,l.r,l.g,l.b,l.a);g.drawArrays(g.TRIANGLES,0,6)}
}
function sparks(s,list){
  if(!list.length)return;const d=new Float32Array(list.length*8);list.forEach((f,i)=>d.set(f,i*8));
  g.bindBuffer(g.ARRAY_BUFFER,buf.flame);g.bufferData(g.ARRAY_BUFFER,d,g.DYNAMIC_DRAW);const p=P.spark;common(p,s);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);
  attr(0,buf.quad,2,2,0,0);attr(1,buf.flame,4,8,0,1);attr(2,buf.flame,4,8,4,1);only(3);many(6,list.length);
}
/* a word is a canvas with its place: {c, x, y, w, h, show, a, light, sweep} */
const inks=new Map();
function words(s,list){
  const p=P.word;common(p,s);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);attr(0,buf.quad,2,2,0,0);only(1);
  for(const l of list){if(l.show<=0||l.a<=0)continue;let t=inks.get(l.c);
    if(!t){t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,l.c);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
      for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);inks.set(l.c,t)}
    bindTex(p.u.uTex,0,t);g.uniform4f(p.u.uR,l.x,l.y,l.w/2,l.h/2);g.uniform4f(p.u.uHow,l.show,l.a,l.light,l.sweep??-9);g.drawArrays(g.TRIANGLES,0,6)}
}
let cutAt=.62;
const pass=(p,to,src,x,y)=>{g.bindFramebuffer(g.FRAMEBUFFER,to?to.f:null);g.viewport(0,0,to?to.w:canvas.width,to?to.h:canvas.height);g.useProgram(p.p);bindTex(p.u.uTex,0,src);p.u.uPx&&g.uniform2f(p.u.uPx,x,y);p.u.uCut&&g.uniform1f(p.u.uCut,cutAt);attr(0,buf.quad,2,2,0,0);only(1);g.drawArrays(g.TRIANGLES,0,6)};
function draw(s){
  if(lost||g.isContextLost())return false;
  const M=fb.main;g.bindFramebuffer(g.FRAMEBUFFER,s.glow>0?M.f:null);g.viewport(0,0,canvas.width,canvas.height);
  let p=P.wall;common(p,s);g.disable(g.BLEND);bindTex(p.u.uNoise,0,tex.noise);bindTex(p.u.uNiche,1,tex.niche);
  g.uniform4fv(p.u.uGa,s.ga);g.uniform4fv(p.u.uGb,s.gb);g.uniform4fv(p.u.uHa,s.ha);g.uniform4fv(p.u.uHb,s.hb);g.uniform2f(p.u.uNr,niche?niche.r:1,0);
  attr(0,buf.quad,2,2,0,0);only(1);g.drawArrays(g.TRIANGLES,0,6);
  g.enable(g.BLEND);g.activeTexture(g.TEXTURE0);
  cutAt=s.cut||.62;s.paint();
  if(s.glow>0){
    g.disable(g.BLEND);const{a,b,c,d}=fb;
    pass(P.bright,a,M.t,1/M.w,1/M.h);pass(P.blur,b,a.t,1/a.w,0);pass(P.blur,a,b.t,0,1/a.h);
    pass(P.blur,c,a.t,1/a.w,1/a.h);pass(P.blur,d,c.t,1/c.w,0);pass(P.blur,c,d.t,0,1/c.h);
    p=P.sum;g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,canvas.width,canvas.height);g.useProgram(p.p);
    bindTex(p.u.uTex,0,M.t);bindTex(p.u.uG1,1,a.t);bindTex(p.u.uG2,2,c.t);g.uniform4f(p.u.uK,s.glow,s.glow*1.15,s.flash||0,0);const fl=s.flashAt||[W/2,H/2],cm=s.cam||[W/2,H/2,1];g.uniform2f(p.u.uFl,(fl[0]-cm[0])*cm[2]/W+.5,.5-(fl[1]-cm[1])*cm[2]/H);g.uniform2f(p.u.uAsp,1,H/W);
    attr(0,buf.quad,2,2,0,0);only(1);g.drawArrays(g.TRIANGLES,0,6);g.activeTexture(g.TEXTURE0);
  }
  return true;
}
function setLamp(c){lamp=c;if(tex.lamp)g.deleteTexture(tex.lamp);const t=tex.lamp=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,c);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);
  for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v)}
function setNiche(n){niche=n;if(tex.niche)g.deleteTexture(tex.niche);tex.niche=texture(n.w,n.h,n.d,0,g.LUMINANCE)}
function size(w,h,r,u){W=w;H=h;dpr=r;unit=u;canvas.width=Math.round(w*r);canvas.height=Math.round(h*r);if(!lost)targets()}
start();
return{group,lines,draw,pieces,glints,goldLines,flames,sparks,words,lamps,setLamp,setNiche,size,lists,get lost(){return lost},gl:g};
}
