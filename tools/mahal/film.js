// Draws the Sheesh Mahal film picture by picture and saves it as one video without sound.
//   node film.js <address of film.html> <out.mp4> [from s] [to s] [parts] [scale]
// Every picture is drawn for its exact moment, so parts are made side by side (each with the same amount of work) and joined.
const {chromium}=require('playwright'),{spawn}=require('child_process'),fs=require('fs'),FPS=30;
const run=(cmd,args)=>new Promise((ok,no)=>spawn(cmd,args,{stdio:'inherit'}).on('close',c=>c?no(new Error(cmd+' ended with '+c)):ok()));
const start=async(url,scale)=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:540,height:960}});
  p.on('pageerror',e=>{console.log('page error',e.stack);process.exit(1)});await p.goto(url+'?dpr='+scale);return{b,p,info:await p.evaluate(()=>film())}};
const part=async(url,out,a,z,scale)=>{const{b,p}=await start(url,scale),t0=Date.now();
  const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-crf','9','-threads','2',out],{stdio:['pipe','inherit','inherit']});
  for(let n=a;n<z;n++){const u=await p.evaluate(t=>shot(t,.97,1),n/FPS);if(!f.stdin.write(Buffer.from(u.slice(u.indexOf(',')+1),'base64')))await new Promise(r=>f.stdin.once('drain',r));if((n-a)%60==0)console.log(out.split('/').pop(),n-a,'of',z-a,((Date.now()-t0)/1000).toFixed(0)+' s')}
  const bad=await p.evaluate(()=>wall.gl.getError());f.stdin.end();await new Promise(r=>f.on('close',r));await b.close();console.log('done',out,((Date.now()-t0)/1000).toFixed(0)+' s','gl',bad)};
(async()=>{const v=process.argv.slice(2);if(v[0]=='part')return part(v[1],v[2],+v[3],+v[4],v[5]);
  const[url,out,from=0,to=0,parts=4,scale=2]=v,{b,p,info}=await start(url,1),n0=Math.round(from*FPS),n1=Math.round((+to||info.end)*FPS);
  const work=await p.evaluate(([a,z,r])=>{const w=[];for(let n=a;n<z;n++)w.push(busy(n/r)+.35);return w},[n0,n1,FPS]);await b.close();
  const sum=work.reduce((a,b)=>a+b,0),cut=[n0];let x=0;work.forEach((w,i)=>{x+=w;if(cut.length<+parts&&x>=sum*cut.length/parts)cut.push(n0+i+1)});cut.push(n1);
  const names=cut.slice(1).map((_,i)=>out.replace(/\.mp4$/,'.'+i+'.mp4'));console.log('pictures',n1-n0,'parts',cut.join(' '));
  await Promise.all(names.map((n,i)=>run(process.execPath,[__filename,'part',url,n,cut[i],cut[i+1],scale])));
  fs.writeFileSync(out+'.txt',names.map(n=>`file '${n}'\n`).join(''));await run('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',out+'.txt','-c','copy',out]);[out+'.txt',...names].forEach(n=>fs.unlinkSync(n));console.log('film',out)})().catch(e=>{console.log(e.message);process.exit(1)});
