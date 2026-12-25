// small drawing kit for the cartoon house. Units are the same as in house/index.html.
const INK='#55302a';let seed=7;
const rr=(a=1,b)=>{seed=seed*16807%2147483647;const r=seed/2147483647;return b===undefined?r*a:a+r*(b-a)};
const pick=a=>a[rr(a.length)|0];
const cv=(w,h,s=2)=>{const c=document.createElement('canvas');c.width=Math.round(w*s);c.height=Math.round(h*s);const g=c.getContext('2d');g.scale(s,s);g.lineJoin=g.lineCap='round';g.W=w;g.H=h;return g};
const at=(g,x,y,f,r=0,sx=1,sy=sx)=>{g.save();g.translate(x,y);if(r)g.rotate(r);g.scale(sx,sy);f(g);g.restore()};
const pth=d=>typeof d=='string'?new Path2D(d):d;
const stops=(q,c)=>{c.forEach((k,i)=>q.addColorStop(Array.isArray(k)?k[0]:i/(c.length-1),Array.isArray(k)?k[1]:k));return q};
const lg=(g,x0,y0,x1,y1,...c)=>stops(g.createLinearGradient(x0,y0,x1,y1),c);
const rg=(g,x,y,r,...c)=>stops(g.createRadialGradient(x,y,0,x,y,r),c);
// shape: fill, then paint inside it (clipped), then its outline
const sh=(g,d,fill,o={})=>{const p=pth(d);if(fill){g.fillStyle=fill;g.fill(p)}if(o.in){g.save();g.clip(p);o.in(g);g.restore()}if(o.line!==0){g.strokeStyle=o.ink||INK;g.lineWidth=o.line||1.6;g.stroke(p)}return p};
const ln=(g,d,c=INK,w=1.6)=>{g.strokeStyle=c;g.lineWidth=w;g.stroke(pth(d))};
const box=(x,y,w,h,r=0)=>{const p=new Path2D();r?p.roundRect(x,y,w,h,r):p.rect(x,y,w,h);return p};
const poly=(...a)=>{const p=new Path2D();a.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath();return p};
const oval=(x,y,a,b=a,r=0)=>{const p=new Path2D();p.ellipse(x,y,a,b,r,0,7);return p};
const mix=(a,b,t)=>{const h=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)),x=h(a),y=h(b);return'#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')};
const dk=(c,t=.25)=>mix(c,'#3a1430',t),lt=(c,t=.3)=>mix(c,'#fff6dc',t);
const soft=(g,x,y,r,c,op='source-over',ry=r)=>{g.save();g.globalCompositeOperation=op;g.translate(x,y);g.scale(1,ry/r);g.fillStyle=rg(g,0,0,r,c,c.slice(0,7)+'00');g.fillRect(-r,-r,2*r,2*r);g.restore()};
// marigolds
const MG=['#f59a14','#f7b21c','#ef7d12'],MY=['#ffd23a','#ffc21f','#fbdc62'],MW=['#fff4dc','#ffe9c4'],MP=['#ec4f86','#f27aa4','#d93a72'];
const bloom=(g,x,y,r,cs=MG)=>{const c=pick(cs),n=9,a0=rr(6);g.save();g.translate(x,y);g.rotate(a0);g.fillStyle=dk(c,.34);g.beginPath();for(let i=0;i<=n;i++){const a=i/n*6.283;g.arc(Math.cos(a)*r*.72,Math.sin(a)*r*.72,r*.36,a-1.5,a+1.5)}g.fill();
 g.fillStyle=c;g.beginPath();for(let i=0;i<=n;i++){const a=i/n*6.283+.35;g.arc(Math.cos(a)*r*.52,Math.sin(a)*r*.52,r*.33,a-1.5,a+1.5)}g.fill();g.rotate(-a0);g.fillStyle=lt(c,.42);g.beginPath();for(let i=0;i<=6;i++){const a=i/6*6.283;g.arc(-r*.1+Math.cos(a)*r*.24,-r*.12+Math.sin(a)*r*.24,r*.19,a-1.5,a+1.5)}g.fill();g.restore()};
const leaf=(g,x,y,l,a,c='#5f9a3c')=>at(g,x,y,g=>sh(g,`M0 0C${l*.3} ${-l*.28} ${l*.75} ${-l*.22} ${l} 0C${l*.75} ${l*.22} ${l*.3} ${l*.28} 0 0Z`,lg(g,0,-l*.2,0,l*.2,lt(c,.25),c,dk(c,.2)),{line:l*.035,ink:dk(c,.5)}),a);
// a rope of flowers along any path; cs(i) gives each flower its colours
const rope=(g,d,r,cs=()=>MG,gap=1.18)=>{const e=document.createElementNS('http://www.w3.org/2000/svg','path');e.setAttribute('d',d);const L=e.getTotalLength(),n=Math.max(2,Math.round(L/(r*gap)));for(let i=0;i<=n;i++){const q=e.getPointAtLength(L*i/n);bloom(g,q.x,q.y,r*rr(.92,1.06),cs(i,n))}};
const swag=(g,x0,y0,x1,y1,sag,r,cs)=>rope(g,`M${x0} ${y0}Q${(x0+x1)/2} ${(y0+y1)/2+sag*2} ${x1} ${y1}`,r,cs);
const strand=(g,x,y,l,r,cs=i=>i%6>3?MY:MG)=>{rope(g,`M${x} ${y}V${y+l}`,r,cs);for(const a of[-.5,0,.5])leaf(g,x,y+l+r*.4,r*3,Math.PI/2+a);bloom(g,x,y+l+r*.6,r*1.15,MP)};
const glow=(g,x,y,r,c='#ffd98a')=>{soft(g,x,y,r*5,c+'66','screen');soft(g,x,y,r*2.2,c+'dd','screen');g.fillStyle='#fffbe8';g.beginPath();g.arc(x,y,r*.75,0,7);g.fill()};
const bulbs=(g,d,gap,r,cs=['#ffd98a'])=>{const e=document.createElementNS('http://www.w3.org/2000/svg','path');e.setAttribute('d',d);const L=e.getTotalLength(),n=Math.round(L/gap);for(let i=0;i<=n;i++){const q=e.getPointAtLength(L*i/n);glow(g,q.x,q.y,r,cs[i%cs.length])}};
const diya=(g,x,y,s=1,lit=1)=>at(g,x,y,g=>{sh(g,'M-13-6Q0 3 13-6Q12 7 0 8Q-12 7-13-6Z',lg(g,-12,0,12,0,'#e08a4a','#b8562c','#8d3b22'),{line:1.1});sh(g,oval(0,-6,13,3.4),'#6e2c1a',{line:1.1});g.fillStyle='#ffe3a0';for(let i=-2;i<3;i++){g.beginPath();g.arc(i*4.4,1.8-Math.abs(i)*.9,1,0,7);g.fill()}if(lit){soft(g,0,-15,30,'#ffcf6a99','screen');sh(g,'M0-28C6-19 6-9 0-7C-6-9-6-19 0-28Z',lg(g,0,-28,0,-7,'#ffb02e','#ff8a1f'),{line:0});sh(g,'M0-20C3-14 3-9 0-8C-3-9-3-14 0-20Z','#fff3b0',{line:0})}},0,s);
const out={};// name -> {w,h,s,draw,type,q}
const pic=(name,w,h,s,draw,o={})=>{out[name]={w,h,s,draw,...o}};
const run=name=>{const o=out[name];seed=[...name].reduce((a,c)=>a*31+c.charCodeAt(0)|0,17)&0xffffff||7;const g=cv(o.w,o.h,o.s);if(o.fill){g.fillStyle=o.fill;g.fillRect(0,0,o.w,o.h)}o.draw(g);return g.canvas.toDataURL(o.type||'image/webp',o.q||.84)};
