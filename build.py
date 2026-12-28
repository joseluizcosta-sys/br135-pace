"""Monta a versão web (PWA offline) a partir do app de pace.
Uso: python3 build.py  (depois de rodar build_app.py); em seguida commit + push."""
import os,hashlib
H=os.path.dirname(os.path.abspath(__file__))
t=open(os.path.expanduser('~/Downloads/BR135 data/Claude outputs/BR135_pace_app.html'),encoding='utf-8').read()
def s(o,n):
    global t
    assert t.count(o)==1,(t.count(o),o);t=t.replace(o,n)
s('</head>','''<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#0e1116">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="BR135">
<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">
</head>''')
s('<div class="wrap">','<div class="wrap">\n <div class="hint" id="offline" style="margin:0 2px 10px">⏳ Preparando o uso sem internet…</div>')
s('</body>','''<script>
(()=>{const el=document.getElementById("offline"),ok=()=>{el.textContent="✅ Pronto para usar sem internet neste aparelho";};
if(!("serviceWorker" in navigator)){el.textContent="⚠️ Este navegador não guarda o app para uso sem internet";return;}
navigator.serviceWorker.register("sw.js").catch(()=>{if(!navigator.serviceWorker.controller)el.textContent="⚠️ Ainda não está salvo para uso sem internet: abra de novo com sinal";});
navigator.serviceWorker.ready.then(async()=>{if(await caches.match("index.html"))ok();});})();
</script></body>''')
open(H+'/index.html','w',encoding='utf-8').write(t)
v=hashlib.sha256(t.encode()).hexdigest()[:10]
open(H+'/sw.js','w').write('''const P="br135-pace-",C=P+"%s";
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
'''%v)
print('ok',v)
