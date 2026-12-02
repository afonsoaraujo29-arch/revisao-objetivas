"""Gera docs/ (PWA) a partir de conteudo/*.html. Uso: python build.py"""
import re,glob,hashlib,json,html,pathlib,datetime,struct,zlib
R=pathlib.Path(__file__).parent; D=R/'docs'
secs=[];nav=[];i=0
for f in sorted(glob.glob(str(R/'conteudo'/'*.html'))):
    s=pathlib.Path(f).read_text(encoding='utf-8'); sid=pathlib.Path(f).stem
    m=re.search(r'<h2>(.*?)</h2>',s); title=m[1] if m else 'Abertura'
    subs=[]
    def h3(m):
        global i; i+=1; subs.append(f'<a class="s" href="#t{i}">{m[1]}</a>'); return f'<h3 id="t{i}">{m[1]}</h3>'
    s=re.sub(r'<h3>(.*?)</h3>',h3,s)
    secs.append(f'<section id="{sid}">{s}</section>')
    nav.append(f'<details><summary><a href="#{sid}">{title}</a></summary>{"".join(subs)}</details>')
CSS='''*{box-sizing:border-box}html{scroll-behavior:auto}body{margin:0;font:17px/1.6 "Trebuchet MS",system-ui,sans-serif;color:#1c2430;background:#fff}
header{position:sticky;top:0;z-index:3;display:flex;gap:8px;padding:8px;background:#1f4e79}
button,input{font:inherit;border:0;border-radius:6px;padding:6px 12px}input{flex:1;min-width:0}
nav{position:fixed;top:54px;bottom:0;left:0;width:300px;overflow:auto;background:#f2f6fc;border-right:1px solid #b4c7e7;padding:10px;font-size:15px;z-index:2}
nav a{color:#1f4e79;text-decoration:none}nav .s{display:block;padding:5px 0 5px 16px}summary{padding:6px 0;font-weight:bold}
main{margin-left:300px;padding:12px 24px 60px;max-width:1260px}
h2{background:#1f4e79;color:#fff;text-align:center;border-radius:6px;padding:8px;font-size:1.2rem;scroll-margin-top:62px}
h3{color:#2e74b5;border-bottom:1px solid #b4c7e7;font-size:1.1rem;margin-top:1.8em;scroll-margin-top:62px}
p{margin:.55em 0;white-space:pre-wrap;overflow-wrap:break-word}.c{text-align:center}
.mono{font:13.5px/1.45 Consolas,monospace;margin:0;overflow-x:auto;overflow-wrap:normal}
.box{background:#f2f6fc;border:1px solid #b4c7e7;border-radius:8px;padding:6px 14px;margin:12px 0;overflow-x:auto}
.tw{overflow-x:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.4}
td,th{border:1px solid #b4c7e7;padding:7px 9px;vertical-align:top}th{background:#1f4e79}th p{margin:0}td p{margin:.2em 0}img{max-width:100%;height:auto}
.off{display:none!important}
@media(max-width:850px){nav{display:none;width:100%}body.menu nav{display:block}main{margin:0;padding:8px 12px 60px}table{min-width:560px;font-size:14px}}'''
JS='''const q=document.getElementById('q'),n=document.querySelector('nav');
const norm=s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
document.getElementById('m').onclick=()=>{if(innerWidth>850){n.classList.toggle('off');document.querySelector('main').style.marginLeft=n.classList.contains('off')?'0':''}else document.body.classList.toggle('menu')};
n.onclick=e=>{if(e.target.tagName==='A')document.body.classList.remove('menu')};
q.oninput=()=>{const t=norm(q.value.trim());document.querySelectorAll('section').forEach(s=>{
const g=[[]];[...s.children].forEach(c=>{if(c.tagName==='H3'||c.tagName==='H2')g.push([]);g[g.length-1].push(c)});let any=false;
g.forEach(b=>{const ok=!t||norm(b.map(x=>x.textContent).join(' ')).includes(t);any=any||(ok&&b.length>0);b.forEach(x=>x.classList.toggle('off',!ok))});
const h=s.querySelector('h2');if(h&&any)h.classList.remove('off');s.classList.toggle('off',!any)})};
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js');'''
page=f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Revisão Objetivas TJ</title><meta name="theme-color" content="#1f4e79"><link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png"><style>{CSS}</style></head><body>
<header><button id="m">☰</button><input id="q" type="search" placeholder="Buscar no resumo"></header><nav>{"".join(nav)}</nav>
<main>{"".join(secs)}<p><small>Atualizado em {datetime.date.today():%d/%m/%Y}</small></p></main><script>{JS}</script></body></html>'''
(D/'index.html').write_text(page,encoding='utf-8')
def png(n):
    def px(x,y):
        u,v=x/n,y/n
        paper=.25<u<.75 and .18<v<.82
        line=paper and .33<u<.67 and any(a<v<a+.045 for a in(.30,.43,.56,.69))
        return (31,78,121) if line or not paper else (255,255,255)
    raw=b''.join(b'\0'+bytes(c for x in range(n) for c in px(x,y)) for y in range(n))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,9))+ch(b'IEND',b'')
for n in(180,192,512):(D/f'icon-{n}.png').write_bytes(png(n))
(D/'manifest.webmanifest').write_text(json.dumps({"name":"Revisão Objetivas TJ","short_name":"Revisão TJ","start_url":"./","scope":"./","display":"standalone","background_color":"#ffffff","theme_color":"#1f4e79","icons":[{"src":f"icon-{n}.png","sizes":f"{n}x{n}","type":"image/png"} for n in(192,512)]},ensure_ascii=False),encoding='utf-8')
files=['index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png']+sorted('img/'+p.name for p in (D/'img').iterdir())
ver=hashlib.sha1(b''.join((D/f).read_bytes() for f in files)).hexdigest()[:10]
(D/'sw.js').write_text(f'''const C="revisao-{ver}",A={json.dumps(["./"]+files)};
self.addEventListener("install",e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(A.map(u=>new Request(u,{{cache:"reload"}})))));self.skipWaiting()}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith("revisao-")&&x!==C).map(x=>caches.delete(x)))));self.clients.claim()}});
self.addEventListener("fetch",e=>{{if(e.request.method!=="GET")return;e.respondWith(fetch(e.request).catch(()=>caches.match(e.request,{{ignoreSearch:true}})))}});
''',encoding='utf-8')
print('ok',ver,len(secs),'secoes',i,'topicos',len(page),'bytes')
