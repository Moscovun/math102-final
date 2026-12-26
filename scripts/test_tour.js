// usage: node scripts/test_tour.js OUT_DIR   walks the first-visit tour in both languages on three screen sizes
const {chromium}=require('playwright'),path=require('path'),out=process.argv[2],root='file://'+path.join(__dirname,'..')+'/';
const run=async(b,f,name,w,h)=>{const bad=[],c=await b.newContext({viewport:{width:w,height:h},isMobile:w<700,hasTouch:w<700}),p=await c.newPage();p.on('pageerror',e=>bad.push(e.message));
 const open=()=>p.evaluate(()=>document.getElementById('tour').open);
 await p.goto(root+f+'#olds/252');await p.waitForSelector('#tour[open]');const n=await p.evaluate(()=>TR.length);
 for(let i=0;i<n;i++){let r;
  // the page scrolls to each stop: on a busy machine give it time to settle, but a stop that never settles is a fault
  for(let t=0;t<6;t++){await p.waitForTimeout(t?700:1150);
  r=await p.evaluate(i=>{const g=s=>{const e=document.querySelector(s);return e&&e.getBoundingClientRect()},c=g('.tc'),o=g('.hole'),t=TR[i][1]&&g(TR[i][1]);return {now:[...document.querySelectorAll('.td i')].findIndex(e=>e.className.includes('now')),out:c.left<0||c.right>innerWidth||c.top<0||c.bottom>innerHeight,miss:!!TR[i][1]&&!(t&&t.width),
   hit:!!t&&!(c.bottom<=o.top+1||c.top>=o.bottom-1),off:!!t&&(o.left>t.right||o.right<t.left||o.top>t.bottom||o.bottom<t.top||o.top<0||o.bottom>innerHeight),ar:document.documentElement.lang==='en'&&/[\u0600-\u06ff]/.test(document.querySelector('.tc').innerText),wide:document.documentElement.scrollWidth>innerWidth}},i);
  if(r.now===i&&!(r.out||r.miss||r.hit||r.off||r.ar||r.wide))break}
  if(r.now!==i||r.out||r.miss||r.hit||r.off||r.ar||r.wide)bad.push([i,JSON.stringify(r)]);
  await p.screenshot({path:`${out}/tour-${name}-${String(i).padStart(2,'0')}.png`});
  if(i<n-1)await p.click('[data-w=n]')}
 await p.click('[data-w=x]');if(await open()||!p.url().endsWith('#olds/252'))bad.push('finish');
 await p.reload();await p.waitForTimeout(200);if(await open())bad.push('shows twice');
 await p.goto(root+f+'#home');await p.waitForSelector('[data-tour]');await p.click('[data-tour]');if(!await open())bad.push('replay');
 await p.keyboard.press('Escape');await p.waitForTimeout(100);if(await open())bad.push('escape');
 await p.click('[data-tour]');for(let i=1;i<n;i++)await p.click('[data-w=n]');await p.click('[data-w=n]');await p.waitForSelector('#run .q');if(await open())bad.push('first question');
 console.log(name,'stops',n,'bad',bad);await c.close()};
(async()=>{const b=await chromium.launch();await Promise.all([['index.html','ar-d',1360,900],['index.html','ar-m',390,844],['index.html','ar-s',350,640],['en.html','en-d',1360,900],['en.html','en-m',390,844],['en.html','en-s',350,640],['major1.html','m1-m',390,844],['major1-en.html','m1-en-s',350,640],['major1.html','m1-d',1360,900],['major2.html','m2-m',390,844],['major2-en.html','m2-en-d',1360,900]].map(a=>run(b,...a)));await b.close()})();
