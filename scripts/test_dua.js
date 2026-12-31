// usage: node scripts/test_dua.js OUT_DIR   the once-a-day prayer reminder: when it opens, how it closes, that it fits
const {chromium}=require('playwright'),out=process.argv[2],fs=require('fs'),path=require('path');
// over http, because Chromium can drop localStorage when a file:// page reloads
const srv=require('http').createServer((q,a)=>{const f=path.join(__dirname,'..',path.normalize(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{a.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css'}[path.extname(f)]||'application/octet-stream'});a.end(d)})});
(async()=>{await new Promise(r=>srv.listen(0,'127.0.0.1',r));const b=await chromium.launch(),bad=[];await Promise.all([['index',390,844,0],['index',350,640,1],['en',390,844,1],['major1',820,1180,0],['major2-en',1360,900,0],['index',844,390,0]].map(async([f,w,h,night],n)=>{
 const ok=(t,v)=>{if(!v)bad.push(f+' '+w+' '+t)},U=`http://127.0.0.1:${srv.address().port}/${f}.html`,fresh=async o=>{const c=await b.newContext({viewport:{width:w,height:h}});await c.addInitScript(o=>{if(o&&!localStorage.getItem('math102_opt'))localStorage.setItem('math102_opt',JSON.stringify(o))},o);const p=await c.newPage();p.on('pageerror',e=>bad.push(f+' '+e.message));return p},open=p=>p.evaluate(()=>document.getElementById('dua').open);
 let p=await fresh({tour:1,night});await p.goto(U+'#home');await p.waitForTimeout(500);ok('opens',await open(p));
 const x=await p.locator('#dua').boundingBox();ok('fits',x.x>=0&&x.y>=0&&x.x+x.width<=w&&x.y+x.height<=h&&await p.evaluate(()=>{const g=document.getElementById('dua');return g.scrollHeight<=g.clientHeight+1}));
 await p.screenshot({path:`${out}/dua-${n}.png`});await p.click('.dub');await p.screenshot({path:`${out}/dua-${n}b.png`});await p.waitForTimeout(1300);ok('closes after the tick',!await open(p));
 await p.reload();await p.waitForTimeout(200);ok('once a day',!await open(p));
 await p.evaluate(()=>{O.du=Date.now()-864e5;put('opt',O)});await p.reload();await p.waitForTimeout(200);ok('next day',await open(p));await p.keyboard.press('Escape');ok('escape',!await open(p));
 await p.evaluate(()=>{O.du=0;put('opt',O)});await p.reload();await p.waitForTimeout(500);await p.mouse.click(4,4);ok('tap outside',!await open(p));
 await p.evaluate(()=>{O.du=0;put('opt',O)});await p.goto(U+'#mock');await p.click('#mg');await p.waitForSelector('#run .q');await p.reload();await p.waitForSelector('#run .q');await p.waitForTimeout(200);ok('not during a test',!await open(p));
 p=await fresh(0);await p.goto(U+'#home');await p.waitForTimeout(400);ok('first visit is the tour only',!await open(p)&&await p.evaluate(()=>document.getElementById('tour').open))}));
 console.log('dua bad',JSON.stringify(bad));await b.close();srv.close();process.exit(bad.length?1:0)})();
