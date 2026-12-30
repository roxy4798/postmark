"""Duepost — a personal agent on a Sprite, run like a sorting office.

Design system (docs/DESIGN.md): postal-form discipline after Swiss Post /
Vignelli — one grid, tabular figures, flush-left, rulers instead of cards,
colour as identifier (stamp red = overdue, ink blue = due, pencil = waiting).
No webfonts, no images, no dependencies: Rp0 and instant on a Sprite.
"""
import html, hmac, json, os, secrets
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from engine import seed
from connector import Gateway

P = seed(); G = Gateway()
NAME = "Duepost"

CSS = """
:root{
 --paper:#ece3cd; --sheet:#fbf6e7; --sheet2:#f4ecd6; --ink:#1d2a44; --ink2:#43536e;
 --red:#b02a1e; --blue:#274b7a; --pencil:#6d6248; --rule:#c9b98f; --rule2:#a68f5c;
 --focus:#274b7a; --shadow:0 1px 0 rgba(29,42,68,.9),0 18px 34px -18px rgba(58,44,16,.45);
 --sans:"Avenir Next","Segoe UI",system-ui,-apple-system,Helvetica,Arial,sans-serif;
 --cond:"Avenir Next Condensed","Arial Narrow","Liberation Sans Narrow",var(--sans);
 --serif:"Iowan Old Style",Palatino,"Palatino Linotype",Georgia,serif;
 --mono:ui-monospace,"SF Mono","Cascadia Mono",Menlo,Consolas,monospace;
}
@media(prefers-color-scheme:dark){:root{
 --paper:#141b29; --sheet:#1c2638; --sheet2:#182233; --ink:#ece3cd; --ink2:#b9c2d4;
 --red:#e0685a; --blue:#8fb0dd; --pencil:#b3a888; --rule:#3a4763; --rule2:#55648a;
 --focus:#8fb0dd; --shadow:0 1px 0 rgba(0,0,0,.8),0 18px 34px -18px rgba(0,0,0,.8)}}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);
 font-variant-numeric:tabular-nums lining-nums;-webkit-font-smoothing:antialiased}
::selection{background:var(--red);color:var(--sheet)}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:var(--sheet);padding:10px 16px;z-index:9}
.skip:focus{left:0}
/* airmail edge: the one decorative stripe, kept thin and exact */
.airmail{height:10px;background:repeating-linear-gradient(45deg,var(--red) 0 14px,var(--sheet) 14px 28px,var(--blue) 28px 42px,var(--sheet) 42px 56px)}
.wrap{max-width:1280px;margin:auto;padding:0 24px}
/* ---- masthead: a postal form header, not a hero ---- */
header{padding:30px 0 0;display:grid;grid-template-columns:1fr auto;gap:28px;align-items:end}
.formline{font-family:var(--cond);letter-spacing:.22em;text-transform:uppercase;font-size:12px;color:var(--ink2);
 display:flex;gap:18px;flex-wrap:wrap;border-bottom:1px solid var(--rule2);padding-bottom:8px}
.formline b{color:var(--red);font-weight:700}
.brand{display:flex;gap:20px;align-items:center;margin-top:20px}
.logo{flex:none;width:74px;height:88px;position:relative}
.logo .perf{position:absolute;inset:0;background:var(--sheet);
 -webkit-mask:radial-gradient(circle 4.5px at 4.5px 4.5px,transparent 4px,#000 4.5px) -4.5px -4.5px/13px 13px;
 mask:radial-gradient(circle 4.5px at 4.5px 4.5px,transparent 4px,#000 4.5px) -4.5px -4.5px/13px 13px}
.logo .face{position:absolute;inset:9px;border:1.5px solid var(--blue);display:grid;place-items:center;
 font-family:var(--serif);font-size:44px;line-height:1;color:var(--blue)}
.logo .face i{font-style:normal;color:var(--red)}

h1{font-family:var(--serif);font-weight:500;font-size:clamp(46px,6vw,72px);line-height:.92;margin:0;letter-spacing:-.015em}
h1 em{font-style:italic;color:var(--red)}
.tag{font-family:var(--cond);text-transform:uppercase;letter-spacing:.3em;font-size:13px;color:var(--ink2);margin:10px 0 0}
.lede{max-width:62ch;font-size:16.5px;line-height:1.62;color:var(--ink2);margin:16px 0 0}
.lede b{color:var(--ink);font-weight:650}
/* cancellation mark: circle + waves, stamped in on load */
.cancel{position:relative;width:300px;height:150px;flex:none;align-self:center}
.cancel svg{width:100%;height:100%;overflow:visible}
.cancel .ring{fill:none;stroke:var(--blue);stroke-width:2.2;opacity:.85}
.cancel .ring2{fill:none;stroke:var(--blue);stroke-width:1;opacity:.7}
.cancel text{font-family:var(--mono);fill:var(--blue);letter-spacing:.14em}
.cancel .wave{fill:none;stroke:var(--blue);stroke-width:2.2;opacity:.75;stroke-linecap:round}
@keyframes stampin{0%{transform:rotate(-7deg) scale(1.55);opacity:0}55%{transform:rotate(-4deg) scale(.965);opacity:1}
 75%{transform:rotate(-4.6deg) scale(1.012)}100%{transform:rotate(-4.3deg) scale(1);opacity:1}}
.cancel{animation:stampin .45s cubic-bezier(.2,1.4,.3,1) .25s both;transform-origin:38% 50%}
/* ---- ledger: figures on rulers, tabular ---- */
.ledger{margin-top:26px;border-top:2.5px solid var(--ink);border-bottom:1px solid var(--ink);
 display:grid;grid-template-columns:repeat(6,1fr)}
.ledger div{padding:12px 14px 11px;border-left:1px solid var(--rule)}
.ledger div:first-child{border-left:0;padding-left:2px}
.ledger .n{font-family:var(--serif);font-size:34px;line-height:1;display:block}
.ledger .k{font-family:var(--cond);text-transform:uppercase;letter-spacing:.18em;font-size:11.5px;color:var(--ink2)}
.ledger .hot .n{color:var(--red)} .ledger .cool .n{color:var(--blue)}
/* ---- sorting desk ---- */
main{display:grid;grid-template-columns:252px minmax(0,1.5fr) minmax(0,1fr);gap:0;margin-top:0;
 border-bottom:1px solid var(--ink)}
.col{padding:22px 22px 30px}
.col+.col{border-left:1px solid var(--rule)}
h2.sec{font-family:var(--cond);text-transform:uppercase;letter-spacing:.24em;font-size:13px;margin:0 0 4px;
 display:flex;justify-content:space-between;align-items:baseline}
h2.sec span{color:var(--pencil);letter-spacing:.1em}
.rule{border-top:2px solid var(--ink);margin:8px 0 14px}
/* index cards */
.search{width:100%;padding:10px 12px;border:1px solid var(--rule2);background:var(--sheet);color:var(--ink);
 font-family:var(--mono);font-size:13.5px;margin-bottom:12px;border-radius:0}
.card{display:block;text-decoration:none;color:var(--ink);background:var(--sheet);border:1px solid var(--rule);
 border-left:4px solid var(--rule2);padding:11px 13px;margin-bottom:9px;position:relative;
 transition:transform .16s ease,border-color .16s ease}
.card:hover{transform:translateX(3px);border-color:var(--rule2)}
.card[aria-current=true]{border-left-color:var(--red);box-shadow:var(--shadow)}
.card .who{font-family:var(--serif);font-size:19px;line-height:1.15}
.card .meta{font-family:var(--mono);font-size:11.5px;color:var(--ink2);margin-top:4px;line-height:1.55}
.card .flag{position:absolute;top:10px;right:11px;font-family:var(--cond);font-size:10.5px;letter-spacing:.16em;
 text-transform:uppercase;padding:2px 7px;border:1px solid currentColor}
.flag.red{color:var(--red)} .flag.blue{color:var(--blue)} .flag.pen{color:var(--pencil)}
.hint{font-family:var(--mono);font-size:11.5px;color:var(--pencil);line-height:1.6}
kbd{border:1px solid var(--rule2);border-bottom-width:2px;padding:0 5px;font-family:var(--mono);font-size:11px;background:var(--sheet)}
/* letter sheet */
.sheet{background:var(--sheet);box-shadow:var(--shadow);padding:34px 40px 30px;position:relative;
 background-image:linear-gradient(var(--sheet),var(--sheet)),repeating-linear-gradient(var(--sheet) 0 31px,transparent 31px 32px)}
.sheet:before{content:"";position:absolute;left:26px;top:0;bottom:0;width:1px;background:var(--red);opacity:.45}
.sheet .head{font-family:var(--mono);font-size:12.5px;letter-spacing:.06em;color:var(--ink2);
 display:flex;flex-wrap:wrap;gap:6px 18px;border-bottom:1px solid var(--rule);padding-bottom:12px}
.sheet .head b{color:var(--ink)}
.denom{float:right;width:92px;height:110px;margin:0 0 12px 18px;position:relative;transform:rotate(2.5deg)}
.denom .perf{position:absolute;inset:0;background:var(--sheet2);
 -webkit-mask:radial-gradient(circle 4px at 4px 4px,transparent 3.5px,#000 4px) -4px -4px/12px 12px;
 mask:radial-gradient(circle 4px at 4px 4px,transparent 3.5px,#000 4px) -4px -4px/12px 12px}
.denom .face{position:absolute;inset:8px;border:1.5px solid var(--red);color:var(--red);display:grid;place-items:center;text-align:center}
.denom .face b{font-family:var(--serif);font-size:26px;display:block;font-weight:500;line-height:1}
.denom .face span{font-family:var(--cond);font-size:9.5px;letter-spacing:.24em;text-transform:uppercase}
.salut{font-family:var(--serif);font-size:30px;margin:20px 0 10px;font-weight:500}
.body{font-family:var(--serif);font-size:19px;line-height:1.68;max-width:56ch;margin:0}
.stamps{margin-top:24px;border-top:1px dotted var(--rule2);padding-top:16px;display:grid;gap:10px}
.stamp-line{display:grid;grid-template-columns:118px 1fr;gap:16px;align-items:baseline}
.stamp-line .when{font-family:var(--mono);font-size:12.5px;text-align:right}
.stamp-line .what{font-size:15.5px;line-height:1.55}
.stamp-line .what q{font-family:var(--serif);font-size:17px}
.when.late{color:var(--red);font-weight:700}.when.soon{color:var(--blue);font-weight:700}.when.none{color:var(--pencil)}
.q-line .when{color:var(--pencil)}
.quar{border:1.5px dashed var(--red);color:var(--red);padding:14px 16px;font-size:15.5px;line-height:1.6}
.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
button{font-family:var(--cond);text-transform:uppercase;letter-spacing:.14em;font-size:13.5px;font-weight:700;
 padding:13px 20px;min-height:48px;cursor:pointer;border-radius:0;border:1.5px solid var(--ink);
 background:var(--ink);color:var(--sheet);transition:transform .12s ease,background .12s ease}
button:hover{transform:translateY(-1px)}
button:active{transform:translateY(1px)}
button.blue{background:var(--blue);border-color:var(--blue);color:#fbf6e7}
button.red{background:var(--red);border-color:var(--red);color:#fbf6e7}
button.ghost{background:transparent;color:var(--ink)}
button:disabled{opacity:.55;cursor:wait;transform:none}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.out{display:none;margin-top:20px;background:var(--sheet2);border-left:5px solid var(--blue);
 padding:18px 20px;font-family:var(--serif);font-size:16.5px;line-height:1.65;white-space:pre-wrap}
.out.show{display:block;animation:slidein .28s ease both}
@keyframes slidein{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.out .copy{margin-top:14px}
/* pigeonholes */
.pile{margin-bottom:26px}
.pile h3{font-family:var(--cond);text-transform:uppercase;letter-spacing:.2em;font-size:13px;margin:0;
 display:flex;justify-content:space-between}
.pile .rule{margin:7px 0 0}
.pile.red h3{color:var(--red)} .pile.blue h3{color:var(--blue)} .pile.pen h3{color:var(--pencil)}
.slot{border-bottom:1px solid var(--rule);padding:12px 2px 11px}
.slot a{color:inherit;text-decoration:none}
.slot .top{display:flex;justify-content:space-between;gap:12px;align-items:baseline}
.slot .who{font-family:var(--serif);font-size:17.5px}
.slot .due{font-family:var(--mono);font-size:12px;white-space:nowrap}
.slot.red .due{color:var(--red);font-weight:700}.slot.blue .due{color:var(--blue);font-weight:700}
.slot q{display:block;font-family:var(--serif);font-size:16px;line-height:1.5;color:var(--ink2);margin-top:3px}
.empty{font-family:var(--mono);font-size:12.5px;color:var(--pencil);padding:12px 2px;border-bottom:1px solid var(--rule)}
/* due timeline */
.tline{margin:4px 0 26px}
.tline .track{position:relative;height:34px;border-bottom:2px solid var(--ink);margin-top:6px}
.tline .today{position:absolute;bottom:-2px;width:2px;height:16px;background:var(--ink)}
.tline .today span{position:absolute;bottom:18px;left:-16px;font-family:var(--cond);font-size:10.5px;letter-spacing:.18em}
.tline .pin{position:absolute;bottom:0;width:11px;height:11px;border-radius:50%;transform:translate(-50%,50%)}
.pin.late{background:var(--red)}.pin.soon{background:var(--blue)}
.tline .ends{display:flex;justify-content:space-between;font-family:var(--mono);font-size:11px;color:var(--pencil);margin-top:8px}
/* counter forms */
.counter{display:grid;grid-template-columns:1.25fr .8fr .8fr 1.15fr;gap:0;border-bottom:2.5px solid var(--ink)}
.counter .col{padding-top:24px}
.formno{font-family:var(--mono);font-size:11px;color:var(--pencil);letter-spacing:.1em}
label{display:block;font-family:var(--cond);text-transform:uppercase;letter-spacing:.16em;font-size:11.5px;color:var(--ink2);margin-top:14px}
input,textarea{min-height:48px;width:100%;margin-top:6px;padding:11px 12px;border:1px solid var(--rule2);border-radius:0;
 background:var(--sheet);color:var(--ink);font-family:var(--mono);font-size:14px}
textarea{font-family:var(--serif);font-size:16.5px;line-height:1.55;resize:vertical}
.note{font-size:14px;line-height:1.6;color:var(--ink2);margin:12px 0 0}
.note b{color:var(--ink)}
footer{padding:22px 0 40px;display:flex;flex-wrap:wrap;gap:8px 34px;font-family:var(--mono);font-size:12px;color:var(--pencil);line-height:1.7}
@media(max-width:1080px){
 main{grid-template-columns:224px 1fr}.piles{grid-column:1/-1;border-left:0;border-top:1px solid var(--rule);
  display:grid;grid-template-columns:1fr 1fr 1fr;gap:0 28px}
 .counter{grid-template-columns:1fr 1fr}.counter .col:nth-child(odd){border-left:0}
 .ledger{grid-template-columns:repeat(3,1fr)}.ledger div{border-top:1px solid var(--rule)}
 .cancel{display:none}header{grid-template-columns:1fr}}
@media(max-width:720px){
 .wrap{padding:0 16px}main{display:flex;flex-direction:column}
 .col{padding:20px 2px 26px}.col+.col{border-left:0;border-top:1px solid var(--rule)}
 .letter-col{order:-1}.piles{display:block}
 .counter{grid-template-columns:1fr}.counter .col{border-left:0}
 .sheet{padding:24px 16px 22px 22px}.sheet:before{left:10px}input,textarea,.search{font-size:16px}
 .brand{gap:14px}.logo{width:58px;height:70px}.logo .face{font-size:34px}
 .ledger{grid-template-columns:repeat(2,1fr)}.ledger .n{font-size:28px}
 .stamp-line{grid-template-columns:1fr;gap:2px}.stamp-line .when{text-align:left}
 .denom{width:76px;height:92px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
"""

JS = """
const out=document.getElementById('out');let lastText='';
function show(t,copy){lastText=t;out.textContent=t;out.classList.add('show');
 if(copy){const b=document.createElement('button');b.className='ghost copy';b.textContent='Copy draft';
  b.onclick=()=>navigator.clipboard&&navigator.clipboard.writeText(lastText).then(()=>b.textContent='Copied');
  out.appendChild(document.createElement('br'));out.appendChild(b)}
 out.scrollIntoView({block:'nearest',behavior:'smooth'})}
async function call(path,body,fmt,reload,copy,btn){
 if(btn)btn.disabled=true;
 try{const key=(document.getElementById('owner')||{}).value||'';
  const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Postmark-Owner':key},
   body:JSON.stringify(body||{})});const d=await r.json();
  if(!r.ok){show('Duepost could not do that: '+(d.error||r.status));return}
  show(fmt(d),copy);if(reload)setTimeout(()=>location.reload(),1500);
 }catch(e){show('Duepost could not reach its own desk. Try again.')}
 finally{if(btn)btn.disabled=false}}
function draft(id,btn){call('/api/draft',{id},d=>d.draft?d.draft:('No draft. '+d.reason),false,true,btn)}
function proof(btn){call('/api/connector-proof',{repo:document.getElementById('repo').value},d=>d.connected?
 ('Connector proven live on '+d.repo+': the gateway answered and saw '+d.open_issues_seen+' open issue(s). The gateway holds the key; this Sprite sent no Authorization header and holds no key.'):
 ('Not proven yet, honestly. '+(d.note||'Grant the GitHub connector to this Sprite in Fly.')+' No key ever enters the Sprite, and no Authorization header is sent.'),false,false,btn)}
function importGh(btn){call('/api/import-github',{repo:document.getElementById('repo').value},
 d=>d.connected?('Fetched '+d.fetched+' open issue(s) through the connector: '+d.imported+' new letter(s) on the desk, '+d.duplicates+' already known.'):
 ('Could not fetch through the connector. '+(d.note||d.reason||'')),true,false,btn)}
function answered(id,btn){call('/api/answered',{id},()=>'Marked answered. It leaves the waiting pile.',true,false,btn)}
function undo(btn){call('/api/undo',{},d=>'Undone. The desk is back to '+d.letters+' letters.',true,false,btn)}
function forget(btn){const t=document.getElementById('forget').value.trim();
 if(!t){show('Write the words to forget first.');return}
 call('/api/forget',{term:t},d=>d.removed_sentences?
  ('Forgot '+d.removed_sentences+' sentence(s) holding those words. The rest of every letter stays word for word.'):
  'No sentence held those words. Nothing was forgotten.',true,false,btn)}
function preview(btn){call('/api/simulate',{sender:document.getElementById('sender').value,body:document.getElementById('body').value},
 d=>{const s=d.simulated;if(s.duplicate)return 'Already on the desk as '+s.id+'. Posting again changes nothing.';
 if(s.quarantined)return 'This would be quarantined: instruction-like mail is kept, stamped, and never acted on.';
 let t='Preview only, nothing saved.\\n';
 t+=s.promises.length?s.promises.map(p=>'Promise stamped: \\u201c'+p.text+'\\u201d'+(p.due?' due '+p.due:' (no due date found)')).join('\\n'):'No promise found in those words.';
 t+=s.questions.length?'\\nQuestion waiting: '+s.questions.join(' '):'';return t},false,false,btn)}
function post(btn){call('/api/receive',{sender:document.getElementById('sender').value,body:document.getElementById('body').value},
 d=>d.duplicate?('Already on the desk as '+d.id+'.'):('Posted as '+d.id+'. It is stamped and filed.'),true,false,btn)}
/* index filter + keyboard walk (j/k), the sorting-office way */
const q=document.getElementById('q');
if(q)q.addEventListener('input',()=>{const v=q.value.toLowerCase();
 document.querySelectorAll('.card').forEach(c=>c.style.display=c.textContent.toLowerCase().includes(v)?'':'none')});
document.addEventListener('click',e=>{const b=e.target.closest('[data-act]');if(!b)return;
 const a=b.dataset.act,id=b.dataset.id;
 ({draft:()=>draft(id,b),answered:()=>answered(id,b),proof:()=>proof(b),undo:()=>undo(b),
   preview:()=>preview(b),post:()=>post(b),forget:()=>forget(b),import:()=>importGh(b)})[a]();});
document.addEventListener('keydown',e=>{
 if(/INPUT|TEXTAREA/.test(document.activeElement.tagName))return;
 const cards=[...document.querySelectorAll('.card')].filter(c=>c.style.display!=='none');
 const i=cards.findIndex(c=>c.getAttribute('aria-current')==='true');
 if(e.key==='j'&&cards[i+1])location.href=cards[i+1].href;
 if(e.key==='k'&&cards[i-1])location.href=cards[i-1].href;});
"""

def esc(x): return html.escape(str(x))

def rel(due, today):
    """Exact human distance: '2 days late', 'due today', 'in 5 days'."""
    if not due: return ("no due date", "none")
    n = (date.fromisoformat(due) - today).days
    if n < 0: return (f"{-n} day{'s' if n != -1 else ''} late", "late")
    if n == 0: return ("due today", "soon")
    return (f"in {n} day{'s' if n != 1 else ''}", "soon")

LOGO = """<div class=logo aria-hidden=true><div class=perf></div>
<div class=face><span>D<i>.</i></span></div></div>"""

def cancel_svg(today):
    return f"""<div class=cancel aria-hidden=true><svg viewBox="0 0 300 150">
<circle class="ring" cx="78" cy="75" r="56"/><circle class="ring2" cx="78" cy="75" r="45"/>
<text x="78" y="58" text-anchor="middle" font-size="12">SPRITE POST</text>
<text x="78" y="80" text-anchor="middle" font-size="15" font-weight="bold">{esc(today)}</text>
<text x="78" y="100" text-anchor="middle" font-size="11">KEY OUTSIDE</text>
<path class="wave" d="M140 48 q14 -11 28 0 t28 0 t28 0 t28 0"/>
<path class="wave" d="M140 75 q14 -11 28 0 t28 0 t28 0 t28 0"/>
<path class="wave" d="M140 102 q14 -11 28 0 t28 0 t28 0 t28 0"/>
</svg></div>"""

def page(sel_id=None, nonce=''):
    b = P.board(); today = date.fromisoformat(b["today"]); letters = P.letters
    sel = next((l for l in letters if l["id"] == sel_id), letters[0] if letters else None)

    def flag(l):
        if l["quarantined"]: return "<span class='flag red'>Quarantine</span>"
        dues = [p["due"] for p in l["promises"] if p["due"]]
        if any(d < b["today"] for d in dues): return "<span class='flag red'>Overdue</span>"
        if l["questions"] and not l["answered"]: return "<span class='flag pen'>Waiting</span>"
        if dues: return "<span class='flag blue'>Due</span>"
        return "<span class='flag pen'>Keepsake</span>"

    cards = "".join(
        f"<a class=card href='/?id={l['id']}' aria-current='{'true' if sel and l['id']==sel['id'] else 'false'}'>"
        f"{flag(l)}<span class=who>{esc(l['sender'])}</span>"
        f"<div class=meta>{l['id']} · {l['received']} · {esc(l['source'])}<br>"
        + ("instruction-like, held" if l["quarantined"] else
           f"{len(l['promises'])} promise{'s' if len(l['promises'])!=1 else ''} · "
           f"{len(l['questions'])} question{'s' if len(l['questions'])!=1 else ''}"
           + (" · answered" if l["answered"] else ""))
        + "</div></a>" for l in letters)

    def slots(items, cls):
        if not items: return "<div class=empty>Nothing here. The pile is clear.</div>"
        out = ""
        for x in items:
            label, _ = rel(x["due"], today)
            out += (f"<div class='slot {cls}'><a href='/?id={x['letter']}'>"
                    f"<span class=top><span class=who>{esc(x['sender'])}</span>"
                    f"<span class=due>{label} · {x['due']}</span></span>"
                    f"<q>{esc(x['text'])}</q></a></div>")
        return out

    waiting = "".join(
        f"<div class='slot pen'><a href='/?id={x['letter']}'><span class=top>"
        f"<span class=who>{esc(x['sender'])}</span><span class=due>waiting</span></span>"
        + "".join(f"<q>{esc(q)}</q>" for q in x["questions"]) + "</a></div>"
        for x in b["waiting"]) or "<div class=empty>No questions waiting.</div>"

    # due timeline: pins from earliest due to latest due, today ruled
    dues = sorted([x["due"] for x in b["overdue"] + b["due_soon"]])
    if dues:
        lo = min(date.fromisoformat(dues[0]), today); hi = max(date.fromisoformat(dues[-1]), today)
        span = max((hi - lo).days, 1)
        pins = "".join(
            f"<span class='pin {'late' if d < b['today'] else 'soon'}' "
            f"style='left:{(date.fromisoformat(d)-lo).days/span*100:.1f}%' title='due {d}'></span>" for d in dues)
        tline = (f"<div class=tline><h3 style='font-family:var(--cond);text-transform:uppercase;"
                 f"letter-spacing:.2em;font-size:13px;margin:0'>Due line</h3>"
                 f"<div class=track>{pins}<span class=today style='left:{(today-lo).days/span*100:.1f}%'>"
                 f"<span>TODAY</span></span></div>"
                 f"<div class=ends><span>{lo.isoformat()}</span><span>{hi.isoformat()}</span></div></div>")
    else:
        tline = ""

    if sel:
        if sel["quarantined"]:
            stamps = ("<div class=quar><b>Quarantined.</b> Instruction-like mail is kept and "
                      "stamped, never acted on, never drafted from.</div>")
            denom = "<b>HELD</b><span>quarantine</span>"
        else:
            lines = ""
            for p in sel["promises"]:
                label, cls = rel(p["due"], today)
                lines += (f"<div class=stamp-line><span class='when {cls}'>{label}"
                          f"{'<br>'+p['due'] if p['due'] else ''}</span>"
                          f"<span class=what>Promise stamped: <q>{esc(p['text'])}</q></span></div>")
            for q in sel["questions"]:
                lines += (f"<div class='stamp-line q-line'><span class='when none'>"
                          f"{'answered' if sel['answered'] else 'waiting'}</span>"
                          f"<span class=what>Question: <q>{esc(q)}</q></span></div>")
            stamps = lines or ("<div class=stamp-line><span class='when none'>keepsake</span>"
                               "<span class=what>Kept word for word. No promise, no question.</span></div>")
            n = len(sel["promises"])
            denom = f"<b>{n}</b><span>promise{'s' if n != 1 else ''}<br>stamped</span>"
        letter_html = f"""
<section class="col letter-col" aria-label="Selected letter"><div class=sheet>
<div class=denom aria-hidden=true><div class=perf></div><div class=face><div>{denom}</div></div></div>
<div class=head><span><b>{sel['id']}</b></span><span>FROM <b>{esc(sel['sender'].upper())}</b></span>
<span>{sel['received']}</span><span>VIA {esc(sel['source'].upper())}</span></div>
<p class=salut>Dear friend,</p>
<p class=body>{esc(sel['body'])}</p>
<div class=stamps>{stamps}</div>
<div class=actions>
<button class=red data-act="draft" data-id="{sel['id']}">Draft my reply</button>
<button class=blue data-act="proof">Prove connector</button>
<button class=ghost data-act="answered" data-id="{sel['id']}">Mark answered</button>
<button class=ghost data-act="undo">Undo last change</button>
</div>
<div class=out id=out aria-live=polite></div>
<div style="margin-top:26px;border-top:1px solid var(--rule);padding-top:12px;font-family:var(--mono);font-size:11.5px;color:var(--pencil);line-height:1.7">
FILED {sel['id']} · WORDS KEPT EXACT · LOG CHAIN {'INTACT' if b['log_ok'] else 'BROKEN'}<br>
Duepost drafts, you send. Nothing leaves this desk on its own.</div>
</div></section>"""
    else:
        letter_html = ("<section class='col letter-col'><div class=sheet><p class=salut>No letters yet.</p>"
                       "<div class=out id=out aria-live=polite></div></div></section>")

    quar = "".join(f"<div class='slot red'><span class=top><span class=who>{esc(q['sender'])}</span>"
                   f"<span class=due>{q['id']} · {q['received']}</span></span></div>"
                   for q in b["quarantined_letters"]) or "<div class=empty>Drawer empty.</div>"

    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<meta name=description content="Duepost: a personal agent on a Fly Sprite that stamps every promise in your letters and GitHub issues with its due date, in the sender's exact words.">
<title>Duepost — every promise, postmarked</title><link rel=icon href="/favicon.svg"><style>{CSS}</style></head><body>
<a class=skip href="#desk">Skip to the desk</a>
<div class=airmail></div>
<div class=wrap>
<header><div>
<div class=formline><span>Form <b>DP-1</b></span><span>Sorting office</span><span>Sprite post</span><span>{esc(b['today'])}</span></div>
<div class=brand>{LOGO}<div><h1>Due<em>post</em></h1>
<p class=tag>Every promise, postmarked</p></div></div>
<p class=lede>A personal agent on your Sprite, run like a small sorting office.
Letters and GitHub issues come in; <b>every promise is stamped with its due date
in the sender's exact words</b>, questions wait in one pile, instruction-like
mail is quarantined, and replies are drafted for you to send through a Sprites
connector. <b>The key never enters the Sprite.</b></p>
</div>{cancel_svg(b['today'])}</header>

<div class=ledger role=region aria-label="Desk totals">
<div class=hot><span class=n>{len(b['overdue'])}</span><span class=k>Overdue</span></div>
<div class=cool><span class=n>{len(b['due_soon'])}</span><span class=k>Due in 7 days</span></div>
<div><span class=n>{len(b['waiting'])}</span><span class=k>Waiting for you</span></div>
<div class=hot><span class=n>{b['quarantined']}</span><span class=k>Quarantined</span></div>
<div><span class=n>{b['letters']}</span><span class=k>Letters on desk</span></div>
<div><span class=n>{'✓' if b['log_ok'] else '✗'}</span><span class=k>Log chain {'intact' if b['log_ok'] else 'broken'}</span></div>
</div>

<main id=desk>
<nav class=col aria-label="Letters">
<h2 class=sec>The desk <span>{b['letters']} filed</span></h2><div class=rule></div>
<input class=search id=q type=search placeholder="Filter sender, word, date…" aria-label="Filter letters">
{cards}
<p class=hint>Pick a card; its stamps are on the sheet.<br>
Walk the desk with <kbd>j</kbd> and <kbd>k</kbd>.</p>
</nav>
{letter_html}
<aside class="col piles" aria-label="Piles">
{tline}
<div class="pile red"><h3>Overdue <span>{len(b['overdue'])}</span></h3><div class=rule></div>{slots(b['overdue'],'red')}</div>
<div class="pile blue"><h3>Due within seven days <span>{len(b['due_soon'])}</span></h3><div class=rule></div>{slots(b['due_soon'],'blue')}</div>
<div class="pile pen"><h3>Waiting for your words <span>{len(b['waiting'])}</span></h3><div class=rule></div>{waiting}</div>
</aside>
</main>

<section class=counter aria-label="Counter forms">
<div class=col><span class=formno>FORM DP-2</span>
<h2 class=sec>Mail Duepost a letter</h2><div class=rule></div>
<label>From<input id=sender value="Alex" autocomplete=off></label>
<label>Letter<textarea id=body rows=4>I will send the photos tomorrow. Did the parcel arrive?</textarea></label>
<div class=actions style="margin-top:14px">
<button class=ghost data-act="preview">Preview stamps</button>
<button class=red data-act="post">Post it</button></div>
<p class=note>Preview first: the stamps are shown before anything is filed.</p></div>

<div class=col><span class=formno>FORM DP-3</span>
<h2 class=sec>Forget one sentence</h2><div class=rule></div>
<label>Words to forget<input id=forget placeholder="Lantern Street" autocomplete=off></label>
<div class=actions style="margin-top:14px"><button class=blue data-act="forget">Forget it</button></div>
<p class=note>Only sentences holding those words go. The rest stays <b>word for word</b>, and undo brings it back.</p></div>

<div class=col><span class=formno>DRAWER DP-4</span>
<h2 class=sec>Quarantine</h2><div class=rule></div>
{quar}
<p class=note>Kept, stamped, <b>never acted on</b>, never drafted from.</p></div>

<div class=col><span class=formno>FORM DP-5</span>
<h2 class=sec>GitHub via connector</h2><div class=rule></div>
<label>Repository<input id=repo placeholder="owner/name" value="" autocomplete=off></label>
<div class=actions style="margin-top:14px">
<button class=blue data-act="import">Fetch open issues</button>
<button class=ghost data-act="proof">Prove connector</button></div>
<label>Owner key, only if the Sprite sets one
<input id=owner type=password autocomplete=off placeholder="leave empty for the public demo"></label>
<p class=note>Issues arrive as letters through the Sprites gateway. <b>The key stays
outside this machine</b>; no Authorization header is ever sent. Nothing is summarised away.</p></div>
</section>

<footer>
<span>Seed letters are labelled examples, dated around {esc(b['today'])}.</span>
<span>Connector proof is honest locally: not-connected until granted in a real Sprite.</span>
<span>Deterministic stamps, no model calls, no cost. Duepost drafts; you send.</span>
</footer>
</div>
<script nonce="{nonce}">{JS}</script></body></html>"""

FAVICON = (b"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 116'>"
 b"<rect x='6' y='6' width='88' height='104' fill='#fbf6e7' stroke='#274b7a' stroke-width='4' stroke-dasharray='7 6'/>"
 b"<text x='50' y='76' text-anchor='middle' font-family='Georgia,serif' font-size='58' fill='#274b7a'>D<tspan fill='#b02a1e'>.</tspan></text></svg>")

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _headers(self, code, ctype, n, nonce=''):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(n))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy",
            ("default-src 'self'; script-src 'nonce-%s'; style-src 'unsafe-inline'; " % nonce)
            + "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
    def send_json(self, obj, code=200):
        data = json.dumps(obj).encode(); self._headers(code, "application/json", len(data)); self.wfile.write(data)
    def do_GET(self):
        u = urlparse(self.path); p = u.path
        with P.lock:
            if p == "/":
                sel = (parse_qs(u.query).get("id") or [None])[0]
                nonce = secrets.token_urlsafe(16); data = page(sel, nonce).encode(); self._headers(200, "text/html; charset=utf-8", len(data), nonce); self.wfile.write(data)
            elif p == "/api/board": self.send_json(P.board())
            elif p == "/api/letters": self.send_json({"letters": P.letters})
            elif p == "/health": self.send_json({"ok": True, "agent": "duepost", "letters": len(P.letters), "log_ok": P.verify_log()})
            elif p == "/favicon.svg":
                self._headers(200, "image/svg+xml", len(FAVICON)); self.wfile.write(FAVICON)
            else: self.send_json({"error": "not found"}, 404)
    def do_POST(self):
        p = urlparse(self.path).path
        origin = self.headers.get("Origin") or ""
        if origin and urlparse(origin).netloc != (self.headers.get("Host") or ""):
            return self.send_json({"error": "cross-origin post refused"}, 403)
        owner_token = os.environ.get("POSTMARK_OWNER_TOKEN", "")
        if owner_token and p in ("/api/receive", "/api/forget", "/api/answered", "/api/undo", "/api/import-github"):
            if not hmac.compare_digest(self.headers.get("X-Postmark-Owner") or "", owner_token):
                return self.send_json({"error": "owner key required on this Sprite"}, 403)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 65536: return self.send_json({"error": "too large"}, 400)
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict): raise ValueError("object required")
            with P.lock:
                if p == "/api/receive": self.send_json(P.receive(body.get("sender", ""), body.get("body", "")), 201)
                elif p == "/api/draft": self.send_json(P.draft_reply(body.get("id", "")))
                elif p == "/api/forget": self.send_json(P.forget(body.get("term", "")))
                elif p == "/api/simulate": self.send_json(P.simulate(body.get("sender", ""), body.get("body", "")))
                elif p == "/api/answered": self.send_json(P.mark_answered(body.get("id", "")))
                elif p == "/api/undo": self.send_json(P.undo())
                elif p == "/api/connector-proof": self.send_json(G.proof(body.get("repo", "")))
                elif p == "/api/import-github":
                    out = G.list_issues(body.get("repo", ""))
                    if not out.get("connected"):
                        self.send_json({"connected": False, "note": out.get("reason") or out.get("note") or "connector not proven"})
                    else:
                        issues = out["body"] if isinstance(out.get("body"), list) else []
                        imported = duplicates = 0
                        for it in issues:
                            if not isinstance(it, dict) or "pull_request" in it: continue
                            sender = (it.get("user") or {}).get("login") or "github"
                            text = (it.get("title") or "") + ". " + (it.get("body") or "")
                            r = P.receive(str(sender)[:80], text.strip() or "(empty issue)", source="github-issue")
                            if r.get("duplicate"): duplicates += 1
                            else: imported += 1
                        self.send_json({"connected": True, "fetched": len(issues),
                                        "imported": imported, "duplicates": duplicates})
                else: self.send_json({"error": "not found"}, 404)
        except KeyError as e: self.send_json({"error": f"unknown letter {e}"}, 404)
        except Exception as e: self.send_json({"error": str(e)}, 400)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
