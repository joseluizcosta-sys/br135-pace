const P="br135-pace-",C=P+"619019ccb3";
const F=["index.html","manifest.webmanifest","icon-180.png","icon-192.png","icon-512.png"];
self.addEventListener("install",e=>e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(f=>new Request(f,{cache:"reload"})))).then(()=>self.skipWaiting())));
// apaga só versões antigas deste app (o domínio é compartilhado com outros sites)
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith(P)&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
// página: tenta a rede por 3 s e cai na cópia salva; demais arquivos: cópia salva primeiro
self.addEventListener("fetch",e=>{const r=e.request;
  if(r.method!=="GET"||new URL(r.url).origin!==location.origin)return;
  if(r.mode==="navigate"){const saved=()=>caches.open(C).then(c=>c.match("index.html"));
    e.respondWith(new Promise(done=>{const t=setTimeout(()=>saved().then(x=>x&&done(x)),3000);
      fetch(r).then(async x=>{clearTimeout(t);done(x.ok?x:(await saved())||x);}).catch(async()=>{clearTimeout(t);done((await saved())||Response.error());});}));
  }else e.respondWith(caches.open(C).then(c=>c.match(r)).then(x=>x||fetch(r)));});
