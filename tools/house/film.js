// Saves part of the story as a video without sound: node film.js <page address> <from s> <to s> <out.mp4> [width height scale]
// Every frame is drawn for its exact moment, so parts can be made side by side and joined.
const {chromium}=require('playwright'),{spawn}=require('child_process'),FPS=30;
(async()=>{const[url,a,z,out,W=360,H=640,S=3]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:+S});p.on('pageerror',e=>{console.log(e.message);process.exit(1)});
await p.goto(url);await p.evaluate(async()=>{window.show=await film()});const s=await p.context().newCDPSession(p);
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',out],{stdio:['pipe','inherit','inherit']});
const t0=Date.now(),n0=Math.round(a*FPS),n1=Math.round(z*FPS);for(let n=n0;n<n1;n++){await p.evaluate(t=>{show(t);return new Promise(r=>requestAnimationFrame(()=>r()))},n/FPS);const{data}=await s.send('Page.captureScreenshot',{format:'jpeg',quality:96});if(!f.stdin.write(Buffer.from(data,'base64')))await new Promise(r=>f.stdin.once('drain',r));if((n-n0)%100==0)console.log(out.split('/').pop(),n-n0,'of',n1-n0,((Date.now()-t0)/1000).toFixed(0)+' s')}
f.stdin.end();await new Promise(r=>f.on('close',r));await b.close();console.log('done',out)})()
