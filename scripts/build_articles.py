"""Статті на сайті: articles-src/*.md → articles/<slug>/ + список articles/ (і links/ — те саме).

Порядок читання = ORDER нижче. Наступна відкривається, коли попередню дочитали (до кінця сторінки
і не менше половини розрахункового часу читання), і не більше LIMIT статей на день. Прогрес — у браузері.
Попап «Підтримати автора» — після прочитання статей 1, 4, 7, 10…
"""
import html, json, re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
SRC = SITE / "articles-src"
ORDER = ["01-144-roky", "12-jomo", "02-ne-zatulyaj-sonce", "03-pofarbuj-parkan", "04-sim-rivniv", "05-shchob-nihto",
         "06-bez-anestezii", "07-sim-vidsotkiv", "08-labrador", "09-bazova-komplektaciya",
         "11-shahy-1", "10-shahy-2"]
LIMIT = 999  # денного ліміту немає (плутав людей)
WPM = 180  # середня швидкість читання українського тексту, слів за хвилину
JAR = "https://send.monobank.ua/jar/ee17e4b4M"
IG = "https://www.instagram.com/tolu.omis/"
MONTHS = ["січня", "лютого", "березня", "квітня", "травня", "червня", "липня", "серпня", "вересня",
          "жовтня", "листопада", "грудня"]


def load(slug):
    raw = (SRC / f"{slug}.md").read_text(encoding="utf-8")
    _, fm, body = raw.split("---", 2)
    meta = dict(l.split(": ", 1) for l in fm.strip().splitlines())
    paras = [p.strip() for p in body.strip().split("\n\n") if p.strip()]
    words = sum(len(p.split()) for p in paras)
    meta.update(slug=slug, url=slug.split("-", 1)[1], paras=paras, words=words,
                minutes={1: 2, 2: 3}.get(max(1, round(words / WPM)), max(1, round(words / WPM))))  # короткі — з запасом
    return meta


def para(p):
    """Текст абзацу з підтримкою посилань [текст](https://…)."""
    out = html.escape(p)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
                  lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>', out)


def date_ua(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


CSS = """
:root{--bg:#F6F2EA;--bg2:#EDE7DC;--ink:#1C1A17;--mute:#6B655C;--line:#DDD5C7;--acc:#C86A3B;--acc-d:#A9552B;
--disp:Lora,Georgia,serif;--body:Onest,system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 var(--body);-webkit-font-smoothing:antialiased;min-height:100vh}
a{color:inherit;text-decoration:none}
main{max-width:640px;margin:0 auto;padding:40px 20px 72px}
#snow{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:2}
main{position:relative;z-index:1}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
.prog{color:var(--mute);font-size:14px;margin:0 0 14px}
.list{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.it{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:16px 18px;border:1px solid var(--line);border-radius:14px;background:var(--bg);transition:background .15s,border-color .15s}
a.it:hover{background:var(--bg2)}
.it b{display:block;font:600 19px/1.3 var(--disp);letter-spacing:-.01em}
.it small{display:block;color:var(--mute);font-size:14px;margin-top:3px}
.it .ic{flex:none;color:var(--mute);font-size:15px}
.it.now{border-color:var(--acc)}.it.now .ic{color:var(--acc);font-weight:600}
.it.lock{opacity:.55}.it.lock b{font-weight:500}
.back{display:inline-block;color:var(--mute);font-size:15px;margin-bottom:28px}
.back:hover{color:var(--ink)}
article h1{font:600 clamp(32px,7vw,46px)/1.1 var(--disp);letter-spacing:-.02em;margin:0 0 12px}
.by{color:var(--mute);font-size:14px;margin:0 0 30px}.by a{border-bottom:1px solid var(--line)}
.cover{display:block;width:100%;height:auto;border-radius:12px;margin:0 0 30px}
.txt p{font:400 19px/1.72 var(--disp);margin:0 0 1.05em;max-width:62ch}
.txt a{color:var(--acc);border-bottom:1px solid currentColor}
#end{height:1px}
.next{margin-top:44px;padding-top:24px;border-top:1px solid var(--line)}
.next p{color:var(--mute);margin:0 0 12px}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--acc);color:#fff;border-radius:12px;padding:14px 20px;font-weight:600}
.btn:hover{background:var(--acc-d)}
.lockscr{text-align:center;padding:70px 0}.lockscr p{color:var(--mute)}.lockscr b{display:block;font:600 24px/1.3 var(--disp);color:var(--ink);margin:12px 0 22px}
.pop{position:fixed;left:50%;bottom:16px;transform:translate(-50%,140%);width:min(560px,calc(100% - 24px));background:#1C1A17;color:#F6F2EA;border-radius:16px;padding:18px 48px 18px 20px;box-shadow:0 12px 40px rgba(0,0,0,.25);transition:transform .45s cubic-bezier(.2,.8,.2,1);z-index:9}
.pop.on{transform:translate(-50%,0)}
.pop p{margin:0 0 12px;font-size:16px}
.pop .btn{background:#F2CF6B;color:#1C1A17;padding:11px 16px}.pop .btn:hover{background:#E8C055}
.pop .x{position:absolute;top:8px;right:8px;width:36px;height:36px;border:0;background:transparent;color:#F6F2EA;font-size:22px;cursor:pointer;opacity:.7}
.pop .x:hover{opacity:1}
@media (prefers-reduced-motion:reduce){.pop{transition:none}}
"""

HEAD = """<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="https://toluomis.shop/{og}"><meta property="og:type" content="article">
<link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;1,400&family=Onest:wght@400;500;600&display=swap" rel="stylesheet">
<style>{css}</style></head><body><main>
"""

SNOW = """<canvas id="snow" aria-hidden="true"></canvas><script>
/* «Сніг» з літер. Перше торкання сторінки — вибух літер; «Наступна» — вибух із кнопки, потім перехід;
   торкання повз кнопки й посилання — маленька хвиля літер. Вимикається при «зменшити рух». */
(()=>{if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;
const C=document.getElementById("snow"),X=C.getContext("2d"),
A="абвгґдеєжзиіїйклмнопрстуфхцчшщьюяabcdefghijklmnopqrstuvwxyz",R=()=>A[Math.random()*A.length|0];
let W,H,D,F=[],B=[],Wv=[];
function size(){D=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;C.width=W*D;C.height=H*D;X.setTransform(D,0,0,D,0,0)}
function mk(top){const z=Math.random();return{c:R(),x:Math.random()*W,y:top?-30:Math.random()*H,
  s:14+z*14,v:10+z*16,a:.16+z*.18,r:Math.random()*6.3,vr:(Math.random()-.5)*.4,p:Math.random()*6.3,w:.4+Math.random()*.8}}
size();const N=Math.round(Math.min(46,Math.max(18,W*H/26000)));for(let i=0;i<N;i++)F.push(mk(false));
addEventListener("resize",size);
/* вибух: літери летять від точки, гальмують і стають звичайним снігом */
function burst(x,y,n){for(let i=0;i<n;i++){const an=Math.random()*6.283,sp=180+Math.random()*420,f=mk(false);
  Object.assign(f,{x,y,vx:Math.cos(an)*sp,vy:Math.sin(an)*sp-120,vr:(Math.random()-.5)*6,a:.22+Math.random()*.2});B.push(f)}}
/* хвиля: кільце літер розходиться від точки і зникає */
function wave(x,y){const n=14,o=Math.random()*6.283;Wv.push({x,y,t:0,ch:Array.from({length:n},(_,i)=>({c:R(),an:o+i*6.283/n}))})}
window.x37burst=burst;
let first=true,lastW=0;
addEventListener("pointerdown",e=>{const hit=e.target.closest("a,button,input,label,.pop");
  if(first){first=false;burst(e.clientX,e.clientY,36);return}
  if(!hit&&performance.now()-lastW>500){lastW=performance.now();wave(e.clientX,e.clientY)}},{passive:true});
document.addEventListener("click",e=>{const a=e.target.closest(".next a.btn");if(!a||e.metaKey||e.ctrlKey)return;
  e.preventDefault();const r=a.getBoundingClientRect();burst(r.left+r.width/2,r.top+r.height/2,44);
  setTimeout(()=>{location.href=a.href},650)});
function draw(f){X.save();X.translate(f.x,f.y);X.rotate(f.r);X.globalAlpha=f.a;X.font=`500 ${f.s}px Lora, Georgia, serif`;X.fillText(f.c,0,0);X.restore()}
let t0=performance.now();
function fr(t){const dt=Math.min(.05,(t-t0)/1000);t0=t;X.clearRect(0,0,W,H);X.fillStyle="#1C1A17";
  for(const f of F){f.y+=f.v*dt;f.p+=dt*f.w;f.x+=Math.sin(f.p)*6*dt;f.r+=f.vr*dt;if(f.y>H+30)Object.assign(f,mk(true));draw(f)}
  for(let i=B.length-1;i>=0;i--){const f=B[i],k=Math.pow(.06,dt);f.vx*=k;f.vy=f.vy*k+260*dt;f.x+=f.vx*dt;f.y+=f.vy*dt;f.r+=f.vr*dt;f.vr*=k;
    if(Math.hypot(f.vx,f.vy-f.v)<30){f.vr=(Math.random()-.5)*.4;B.splice(i,1);if(F.length<N+60)F.push(f)}else draw(f)}
  if(F.length>N)for(let i=F.length-1;i>=N;i--)if(F[i].y>H+20)F.splice(i,1);
  for(let i=Wv.length-1;i>=0;i--){const w=Wv[i];w.t+=dt;const k=w.t/.8;if(k>=1){Wv.splice(i,1);continue}
    const rad=10+k*70;X.save();X.globalAlpha=(1-k)*.45;X.font="500 13px Lora, Georgia, serif";X.textAlign="center";X.textBaseline="middle";
    for(const c of w.ch)X.fillText(c.c,w.x+Math.cos(c.an)*rad,w.y+Math.sin(c.an)*rad);
    if(k>.25){const r2=10+(k-.25)*60;X.globalAlpha=(1-k)*.25;for(const c of w.ch)X.fillText(c.c,w.x+Math.cos(c.an+.22)*r2,w.y+Math.sin(c.an+.22)*r2)}
    X.restore()}
  requestAnimationFrame(fr)}
requestAnimationFrame(fr)})();
</script>"""


def gate_js(items):
    data = [{"s": a["url"], "t": a["title"], "w": a["words"], "m": a["minutes"]} for a in items]
    return f"""<script>
const ORDER={json.dumps(data, ensure_ascii=False)},LIMIT={LIMIT},JAR={json.dumps(JAR)},KEY="x37_reads_v1";
function st(){{try{{return JSON.parse(localStorage.getItem(KEY))||{{read:{{}},pop:{{}}}}}}catch(e){{return{{read:{{}},pop:{{}}}}}}}}
function save(s){{try{{localStorage.setItem(KEY,JSON.stringify(s))}}catch(e){{}}}}
function day(t){{const d=new Date(t);return d.getFullYear()+"-"+d.getMonth()+"-"+d.getDate()}}
function todayCount(s){{const t=day(Date.now());return Object.values(s.read).filter(x=>day(x)===t).length}}
/* стан статті i: read | open | wait (ліміт на сьогодні) | lock */
function state(s,i){{if(s.read[ORDER[i].s])return"read";for(let k=0;k<i;k++)if(!s.read[ORDER[k].s])return"lock";
  return todayCount(s)>=LIMIT?"wait":"open"}}
</script>"""


def list_page(items, out):
    head = HEAD.format(title="Статті · Толу Омис", desc="Міні-есе Толу Омиса: думки про звички, гроші, стосунки й сенс.",
                       og="img/og.jpg", css=CSS)
    body = ('<h1 class="sr">Статті</h1><p class="prog" id="prog"></p><ul class="list" id="list"></ul>'
            '<noscript><ul class="list">' + "".join(f'<li><a class="it" href="/articles/{a["url"]}/"><span><b>{html.escape(a["title"])}</b></span></a></li>' for a in items[:1]) + "</ul></noscript>")
    js = gate_js(items) + """<script>
const s=st(),L=document.getElementById("list");let n=0;
L.innerHTML=ORDER.map((a,i)=>{const k=state(s,i);if(k==="read")n++;
  const min=a.m+" хв читання";
  if(k==="read")return `<li><a class="it" href="/articles/${a.s}/"><span><b>${a.t}</b><small>${min}</small></span><span class="ic">✓</span></a></li>`;
  if(k==="open")return `<li><a class="it now" href="/articles/${a.s}/"><span><b>${a.t}</b><small>${min}</small></span><span class="ic">читати →</span></a></li>`;
  if(k==="wait")return `<li><div class="it lock"><span><b>${a.t}</b><small>${min} · відкриється завтра</small></span><span class="ic">🔒</span></div></li>`;
  return `<li><a class="it lock" href="/articles/${a.s}/"><span><b>${a.t}</b><small>${min}</small></span><span class="ic">🔒</span></a></li>`}).join("");
document.getElementById("prog").textContent=n?`Прочитано: ${n}. Наступні відкриваються по одній.`:`Статті відкриваються по одній, як дочитаєш попередню.`;
</script>"""
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(head + body + "</main>" + SNOW + js + "</body></html>\n", encoding="utf-8")


def article_page(items, i):
    a = items[i]
    desc = html.escape(a["paras"][0][:150])
    head = HEAD.format(title=html.escape(a["title"]) + " · Толу Омис", desc=desc,
                       og=a.get("cover", "img/og.jpg").lstrip("/"), css=CSS)
    cover = f'<img class="cover" src="/{a["cover"].lstrip("/")}" alt="">' if a.get("cover") else ""
    body = (f'<a class="back" href="/articles/">← Статті</a><div id="lockscr" hidden></div><article id="art">'
            f'<h1>{html.escape(a["title"])}</h1><p class="by"><a href="{IG}">Tolu O.</a> · {date_ua(a["date"])} · {a["minutes"]} хв читання</p>{cover}'
            '<div class="txt">' + "".join(f"<p>{para(p)}</p>" for p in a["paras"]) + '</div><div id="end"></div>'
            '<div class="next" id="next"></div></article>'
            f'<div class="pop" id="pop" role="dialog" aria-label="Підтримати автора"><button class="x" id="popx" aria-label="Закрити">×</button>'
            f'<p>Якщо текст зачепив, можна підтримати автора 🖤</p><a class="btn" href="{JAR}" target="_blank" rel="noopener">Підтримати автора</a></div>')
    js = gate_js(items) + f"""<script>
const I={i},s=st(),me=ORDER[I],k=state(s,I),$=id=>document.getElementById(id);
if(k==="lock"||k==="wait"){{
  let p=0;while(p<ORDER.length&&s.read[ORDER[p].s])p++;
  $("art").hidden=true;const L=$("lockscr");L.hidden=false;L.className="lockscr";
  L.innerHTML=k==="wait"?`<p>На сьогодні це все: ${{LIMIT}} статті за день.</p><b>Ця відкриється завтра.</b><a class="btn" href="/articles/">До списку</a>`
   :`<p>Ця стаття відкриється, коли дочитаєш попередні.</p><b>Зараз черга «${{ORDER[p].t}}»</b><a class="btn" href="/articles/${{ORDER[p].s}}/">Читати</a>`;
}}else{{
  const need=0; /* наступна відкривається, щойно людина дійшла до кінця статті */let seen=0,last=Date.now(),atEnd=false,done=!!s.read[me.s];
  function nextBlock(){{const N=$("next"),nx=ORDER[I+1];
    if(!done){{N.innerHTML=nx?`<p>Догорни до кінця, і відкриється наступна.</p>`:"";return}}
    if(!nx){{N.innerHTML=`<p>Поки що це всі статті. Нова з'явиться скоро.</p><a class="btn" href="/articles/">До списку</a>`;return}}
    const k2=state(st(),I+1);
    N.innerHTML=k2==="wait"?`<p>Наступна, «${{nx.t}}», відкриється завтра: не більше ${{LIMIT}} статей на день.</p><a class="btn" href="/articles/">До списку</a>`
      :`<p>Наступна</p><a class="btn" href="/articles/${{nx.s}}/">${{nx.t}} →</a>`}}
  function tick(){{const now=Date.now();if(!document.hidden)seen+=now-last;last=now;
    if(!done&&atEnd&&seen>=need){{const S=st();S.read[me.s]=Date.now();save(S);done=true;nextBlock();pop()}}}}
  function pop(){{if(I%3!==0)return;const S=st();if(S.pop[me.s])return;S.pop[me.s]=1;save(S);
    setTimeout(()=>$("pop").classList.add("on"),1200)}}
  $("popx").onclick=()=>$("pop").classList.remove("on");
  new IntersectionObserver(e=>{{if(e[0].isIntersecting){{atEnd=true;tick()}}}}).observe($("end"));
  document.addEventListener("visibilitychange",()=>{{last=Date.now()}});
  setInterval(tick,1000);nextBlock();
}}
</script>"""
    out = SITE / "articles" / a["url"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(head + body + "</main>" + SNOW + js + "</body></html>\n", encoding="utf-8")


if __name__ == "__main__":
    items = [load(s) for s in ORDER if (SRC / f"{s}.md").exists()]
    for i in range(len(items)):
        article_page(items, i)
    list_page(items, SITE / "articles")
    list_page(items, SITE / "links")
    print(len(items), "articles:", ", ".join(a["url"] for a in items))
