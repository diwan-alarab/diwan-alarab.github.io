// ديوان العرب — يعمل بلا إنترنت بعد أول فتح
const V='diwan-v10';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','apple-180.png',"tx-asm.json","tx-hud.json","tx-iq.json","tx-jam.json","tx-mu.json","tx-muf.json","tx-shj.json","tx-six.json","tx-tar.json","tx-lab.json","tx-ash.json"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  // الخطوط: من الذاكرة أولًا
  if(u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com'){
    e.respondWith(caches.open(V+'-fonts').then(c=>c.match(r).then(m=>m||fetch(r).then(res=>{c.put(r,res.clone());return res}))));return}
  if(u.origin!==location.origin)return;
  // ملفات الموقع: تُعرض من الذاكرة فورًا وتُحدَّث في الخلفية، فيظهر الجديد في الفتح التالي
  e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true}).then(m=>{
    const net=fetch(r).then(res=>{if(res.ok)c.put(r,res.clone());return res}).catch(()=>m);
    return m||net})));
});
