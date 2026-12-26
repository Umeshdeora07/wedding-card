// writes the lettering of the hanging wedding boards as masks: red = raised gold letters, green = cream letters, blue = fine gold lines
const {chromium}=require('playwright');const fs=require('fs');const D=__dirname+'/';const F=D+'../fonts/';
const face=(n,f,w)=>fs.readdirSync(F).filter(q=>q.startsWith(f)&&q.endsWith('.woff2')).map(q=>`@font-face{font-family:'${n}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(F+q).toString('base64')}) format('woff2');${q.includes('deva')?'unicode-range:U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF;':''}}`).join('\n');
const css=[face('Rozha','RozhaOne',400),face('Yatra','YatraOne',400),face('Laila','Laila-500',500),face('Laila','Laila-700',700),face('Baloo','Baloo2-600',600),face('Baloo','Baloo2-800',800),face('Marc','Marcellus',400)].join('\n');
const L=(t,s,o={})=>({t,s,f:'Laila',w:700,c:'g',...o}),G=(t,s,o={})=>({t,s,f:'Rozha',w:400,c:'r',...o});
const B={
 n_en:[L('॥ श्री गणेशाय नमः ॥',46,{b:14,c:'r'}),G('Umesh',208,{lh:.90}),L('weds',66,{b:-4}),G('Taniya',208,{lh:.90,b:12}),{line:1,b:16},G('21 April 2027',84)],
 n_hi:[L('॥ श्री गणेशाय नमः ॥',46,{b:14,c:'r'}),G('उमेश',208,{lh:1.02}),L('संग',66,{b:10}),G('तानिया',208,{lh:1.06,b:8}),{line:1,b:16},G('21 अप्रैल 2027',88)],
 p_en:[G('Padharo Sa!',126,{lh:1.0,b:8}),L('A warm welcome to our home',49)],
 p_hi:[G('पधारो सा!',132,{lh:1.1,b:2}),L('परिवार भवन में आपका',50,{lh:1.25}),L('हार्दिक स्वागत है',50,{lh:1.25})],
 s_en:[L('“Look, I have decorated',56,{lh:1.25}),L('the whole house',56,{lh:1.25}),L('with flowers!”',56,{lh:1.25})],
 s_hi:[L('“देखिए, मैंने पूरा घर',62,{lh:1.35}),L('फूलों से सजाया है!”',62,{lh:1.35})],
 f1_en:[G('Paath',168,{lh:.98,b:4}),G('Friday, 16 April 2027',64,{b:16}),L('Prayers at home for a blessed start',42)],
 f1_hi:[G('पाठ',168,{lh:1.06,b:2}),G('शुक्रवार, 16 अप्रैल 2027',64,{b:10}),L('भगवान का नाम लेकर शुभ शुरुआत',45)],
 f2_en:[G('DJ Night',168,{lh:.98,b:4}),G('Monday, 19 April 2027',64,{b:16}),L('We will all dance together!',50)],
 f2_hi:[G('डीजे नाइट',160,{lh:1.10,b:2}),G('सोमवार, 19 अप्रैल 2027',64,{b:10}),L('हम सब मिलकर नाचेंगे!',50)],
 f3_en:[G('Bandoli',168,{lh:.98,b:4}),G('Tuesday, 20 April 2027',64,{b:16}),L('Dhol, dance and the groom’s ride',43)],
 f3_hi:[G('बंदोली',168,{lh:1.10,b:2}),G('मंगलवार, 20 अप्रैल 2027',64,{b:10}),L('ढोल बजेगा, दूल्हे की सवारी आएगी',44)],
 f4_en:[G('Barat',176,{lh:.98,b:4}),G('Wednesday, 21 April 2027',62,{b:16}),L('The wedding day',52)],
 f4_hi:[G('बारात',176,{lh:1.06,b:2}),G('बुधवार, 21 अप्रैल 2027',64,{b:10}),L('शादी का शुभ दिन',52)],
 f5_en:[G('Reception',126,{lh:.96}),G('& Dinner',104,{lh:.98,b:8}),G('Friday, 23 April 2027',64,{b:14}),L('Eat with us and bless the couple',43)],
 f5_hi:[G('रिसेप्शन और डिनर',108,{lh:1.18,b:4}),G('शुक्रवार, 23 अप्रैल 2027',64,{b:10}),L('साथ खाना, और जोड़े को आशीर्वाद',45)],
 z_en:[G('Umesh weds Taniya',86,{b:14}),{line:1,b:18},{row:['Paath','Fri, 16 April']},{row:['DJ Night','Mon, 19 April']},{row:['Bandoli','Tue, 20 April']},{row:['Barat','Wed, 21 April'],hot:1},{row:['Reception & Dinner','Fri, 23 April']},{line:1,b:16,m:14},G('2027',58,{b:4}),L('We will be waiting for you!',50)],
 z_hi:[G('उमेश संग तानिया',92,{lh:1.1,b:8}),{line:1,b:18},{row:['पाठ','शुक्र, 16 अप्रैल']},{row:['डीजे नाइट','सोम, 19 अप्रैल']},{row:['बंदोली','मंगल, 20 अप्रैल']},{row:['बारात','बुध, 21 अप्रैल'],hot:1},{row:['रिसेप्शन और डिनर','शुक्र, 23 अप्रैल']},{line:1,b:16,m:14},G('2027',58,{b:4}),L('पधारो म्हारे देस!',60)],
};
const pat=`<svg style="position:absolute;left:0;top:0;width:100%;height:100%"><defs><pattern id=q width="92" height="92" patternUnits="userSpaceOnUse"><g fill="#00f" fill-opacity=".55"><g id=u transform="translate(23 23)"><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(0)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(45)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(90)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(135)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(180)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(225)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(270)"/><ellipse cx="0" cy="-9" rx="3.6" ry="6.6" transform="rotate(315)"/><circle r="2.2" fill="#000"/></g><use href="#u" x="46" y="46"/></g></pattern></defs><rect width="100%" height="100%" fill="url(#q)"/></svg>`;const C={r:'#f00',g:'#0f0',b:'#00f'};
const el=q=>q.line?`<svg width="560" height="26" viewBox="0 0 560 26" style="display:block;margin:${q.m||4}px auto ${q.b||0}px"><path d="M0 13H236M324 13H560" stroke="#f00" stroke-width="3"/><path d="M280 1l12 12-12 12-12-12z" fill="#f00"/><circle cx="250" cy="13" r="5" fill="#f00"/><circle cx="310" cy="13" r="5" fill="#f00"/></svg>`:
 q.row?`<div style="display:flex;justify-content:space-between;align-items:baseline;width:836px;margin:0 auto;height:80px;white-space:nowrap;color:${q.hot?C.r:C.g};font:700 ${q.hot?53:48}px Laila"><span>${q.row[0]}</span><span style="flex:1;margin:0 16px;border-bottom:4px dotted ${q.hot?C.r:C.b};transform:translateY(-10px)"></span><span>${q.row[1]}</span></div>`:
 `<div style="font:${q.w} ${q.s}px '${q.f}','Rozha','Laila';line-height:${q.lh||1.15};color:${C[q.c]};margin-bottom:${q.b||0}px;white-space:nowrap">${q.t}</div>`;
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1000,height:1400},deviceScaleFactor:2});const only=process.argv.slice(2);const M={};
 for(const [k,v] of Object.entries(B)){if(only.length&&!only.includes(k))continue;
  await p.setContent(`<style>${css}*{box-sizing:border-box}body{margin:0;background:#000;-webkit-font-smoothing:antialiased}#b{position:relative;width:920px;text-align:center;padding:62px 40px 54px}#b>div,#b>svg:not(:first-child){position:relative;mix-blend-mode:screen}</style><div id=b>${pat}${v.map(el).join('')}</div>`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
  const e=await p.$('#b'),r=await p.evaluate(()=>{const b=document.getElementById('b').getBoundingClientRect();let m=0;for(const q of document.querySelectorAll('#b>div')){const g=document.createRange();g.selectNodeContents(q);m=Math.max(m,g.getBoundingClientRect().width)}return[b.width,b.height,m]});M[k]=r;await e.screenshot({path:D+k+'.png'})}
 let old={};try{old=JSON.parse(fs.readFileSync(D+'size.json'))}catch{};fs.writeFileSync(D+'size.json',JSON.stringify({...old,...M}));console.log(M);await b.close()})();
