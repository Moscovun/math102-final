// offline copy for the installed app. built by scripts/build.py, which fills in the version and the file lists
const V='math102-__V__',PAGES=__PAGES__,CORE=__CORE__,REST=__REST__;
const fill=async l=>{const c=await caches.open(V);for(const u of l)if(!await c.match(u))try{await c.add(new Request(u,{cache:'no-cache'}))}catch(e){}};
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(V).then(c=>c.addAll(CORE.map(u=>new Request(u,{cache:'no-cache'})))))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('math102-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('message',e=>{if(e.data==='all')e.waitUntil(fill(REST))});
// pages: the newest from the network, the saved copy when offline or slow. everything else: the saved copy first
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
 if(r.mode==='navigate'){const name=u.pathname.split('/').pop(),key=PAGES.includes(name)?name:'index.html',net=fetch(key,{cache:'no-cache'}).then(async x=>{if(!x.ok)throw 0;await(await caches.open(V)).put(key,x.clone());return x});e.waitUntil(net.catch(()=>{}));
  e.respondWith((async()=>{const old=await(await caches.open(V)).match(key);if(!old)return net;return Promise.race([net.catch(()=>old),new Promise(k=>setTimeout(()=>k(old),3500))])})());return}
 e.respondWith(caches.match(r,{ignoreSearch:true}).then(x=>x||fetch(r)))});
