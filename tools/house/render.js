// node render.js            draws every picture of the house card into house/assets and updates the map in house/index.html
// node render.js house ...  draws only the named pictures, one file each, into the folder given by OUT (for a look)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),url='file://'+path.join(__dirname,'art.html'),page=path.join(__dirname,'../../house/index.html'),dir=process.env.OUT||path.join(__dirname,'../../house/assets');fs.mkdirSync(dir,{recursive:true});
const open=async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(url);await p.evaluate(()=>Promise.all([document.fonts.ready,...[...document.fonts].map(f=>f.load().catch(()=>{}))]));return p};
const first=await open(),want=process.argv.slice(2),ext=t=>t=='image/jpeg'?'.jpg':'.webp';let jobs;
if(want.length)jobs=(await first.evaluate('Object.keys(out)')).filter(n=>want.some(w=>w.endsWith('*')?n.startsWith(w.slice(0,-1)):n==w)).map(n=>[n,`run('${n}')`]);
else{const map=await first.evaluate('mapOf()'),files=[...new Set(Object.values(map).map(m=>m[0]))];jobs=files.map(f=>{const m=f.match(/^(street|inside|people|props)-(\d+)$/);return[f,m?`sheet('${m[1]}',${m[2]})`:`run('${f}')`]});
 const kinds=await first.evaluate(()=>Object.fromEntries(ALONE.map(n=>[n,out[n].type||'']))),pic=Object.fromEntries(files.map(f=>[f,f+ext(kinds[f])]));
 if(fs.existsSync(page)){const h=fs.readFileSync(page,'utf8');fs.writeFileSync(page,h.replace(/\/\*ART\*\/[\s\S]*?\/\*END\*\//,()=>`/*ART*/const FILES=${JSON.stringify(pic)},ART=${JSON.stringify(map)};/*END*/`))}fs.writeFileSync(path.join(process.env.TMP_MAP||'/tmp','art-map.json'),JSON.stringify({pic,map}))}
const work=async p=>{let n;while(n=jobs.shift()){const d=await p.evaluate(n[1]),m=d.match(/^data:image\/(\w+);base64,(.*)$/s),f=path.join(dir,n[0]+(m[1]=='jpeg'?'.jpg':'.webp'));fs.writeFileSync(f,Buffer.from(m[2],'base64'));console.log(n[0],Math.round(fs.statSync(f).size/1024)+' KB')}};
await Promise.all([work(first),work(await open()),work(await open()),work(await open())]);await b.close()})()
