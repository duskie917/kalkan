#!/usr/bin/env python3
"""Builds site/index.html: the designed page (tools/site-design.html) + the real Kalkan engine.

  npm run build:site            # writes site/index.html

The engine is bundled from src/web/browser.ts, so the site always runs the same rules as the bot.
"""
import pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
s = (ROOT / "tools/site-design.html").read_text(encoding="utf-8")
engine = subprocess.run(
    ["node_modules/.bin/esbuild", "src/web/browser.ts", "--bundle", "--minify", "--format=iife", "--target=es2020", "--charset=utf8",
     "--alias:node:crypto=./src/web/crypto-stub.ts"],
    cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8").stdout

BOT = "https://t.me/kalkan_check_bot"
REPO = "https://github.com/duskie917/kalkan"


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n < 1 or (count and n != count):
        sys.exit(f"expected {count} occurrence(s), found {n}: {old[:90]!r}")
    s = s.replace(old, new)


# ---------------------------------------------------------------- head
rep("<title>Калкан — макет сайта</title>",
    "<title>Калкан — проверка на мошенничество</title>\n"
    '<meta name="description" content="Калкан — антифрод-помощник для Кыргызстана: проверка сообщений, ссылок и номеров, семейный режим, кыргызский и русский языки.">')
rep("</head>", """<style>
.hero .txt{position:relative;z-index:2}
.hero h1{text-shadow:0 2px 26px rgba(3,11,23,.75)}
.hero p{background:rgba(3,11,23,.62);backdrop-filter:blur(10px);border-radius:16px;padding:14px 18px;margin-left:-18px;color:#C6D3E3}
#check h2,#check .lead,#family h2,#family .lead{text-shadow:0 2px 18px rgba(3,11,23,.9)}
.score{font-size:13px;color:var(--mute);margin:-12px 0 16px}
.scheme{margin:14px 0 0;font-size:15px}
.urg{margin:18px 0 0;padding:16px 18px;border-radius:18px;background:rgba(228,87,46,.12);border:1px solid rgba(228,87,46,.35)}
.urg b{display:block;margin:6px 0 2px}.urg ul{margin:4px 0 0;padding-left:20px}
details.more{margin-top:18px;border-top:1px solid var(--line);padding-top:14px}
details.more summary{cursor:pointer;font-weight:600;min-height:32px}
details.more ul{margin:6px 0 12px;padding-left:20px;color:#C6D3E3}
details.more p{color:#C6D3E3;margin:8px 0}
details.more h4{margin:12px 0 0;font-size:14px;color:var(--mute);font-weight:600}
.rnote{font-size:12px;color:var(--mute);margin:16px 0 0}
#tabbot{padding:22px 0 6px;text-align:center}
#family{padding:110px 0 90px}
#family h2{font-size:clamp(30px,4.2vw,50px);font-weight:900;max-width:820px}
#family .lead{color:var(--mute);margin:14px 0 34px;max-width:660px;font-size:18px}
.fam{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:28px;align-items:center}
.fsteps{display:grid;gap:16px}
.fsteps>div{display:flex;gap:16px;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:20px 22px;backdrop-filter:blur(14px)}
.fsteps b.n{flex:none;width:34px;height:34px;border-radius:50%;background:var(--gold);color:#061224;font:800 15px/34px Montserrat,sans-serif;text-align:center}
.fsteps h3{font-size:18px}.fsteps p{margin:6px 0 0;color:var(--mute)}
.phone{background:linear-gradient(180deg,#0B1D36,#071629);border:1px solid var(--line);border-radius:36px;padding:26px 22px 30px;box-shadow:0 30px 80px rgba(0,0,0,.45)}
.phone .ttl{font-size:13px;color:var(--mute);margin:0 0 14px;text-align:center}
.ntf{background:rgba(255,255,255,.96);color:#0B1D36;border-radius:20px;padding:16px 18px;font-size:15px;line-height:1.45}
.ntf .hd{display:flex;justify-content:space-between;font-size:13px;color:#5B6B80;margin-bottom:6px}
.ntf .hd b{color:#0B3A6B}
.phone .sm{font-size:13px;color:var(--mute);margin:14px 4px 0;text-align:center}
#stage{transition:opacity .5s}
@media(max-width:860px){body[data-sec=check] #stage,body[data-sec=family] #stage,body[data-sec=how] #stage{opacity:.12}.fam{grid-template-columns:minmax(0,1fr)}.hero p{margin-left:0}#family{padding:80px 0 60px}}
</style>
</head>""")

# ---------------------------------------------------------------- nav + links
rep('<a href="#check" data-i="nav_check"></a><a href="#how" data-i="nav_how"></a>',
    '<a href="#check" data-i="nav_check"></a><a href="#family" data-i="nav_family"></a><a href="#how" data-i="nav_how"></a>')
rep('<a class="pill" href="#" data-i="cta_bot"></a>',
    f'<a class="pill" href="{BOT}" target="_blank" rel="noopener" data-i="cta_bot"></a>', 2)
rep('<a class="pill ghost" href="#" data-i="cta_ig"></a>',
    '<a class="pill ghost" href="kalkan-stage1.pdf" target="_blank" rel="noopener" data-i="cta_pdf"></a>')
rep('<a href="#" data-i="about"></a>',
    f'<a href="{REPO}" target="_blank" rel="noopener" data-i="about"></a>')

# ---------------------------------------------------------------- check form: screenshot/file tabs
rep('<p class="small" style="margin:20px 0 0" data-i="examples"></p>',
    f'<div id="tabbot" hidden><p data-i="tabbot"></p><a class="pill" href="{BOT}" target="_blank" rel="noopener" data-i="cta_bot"></a></div>\n'
    '<p class="small exl" style="margin:20px 0 0" data-i="examples"></p>')

# ---------------------------------------------------------------- family section
rep('<section id="how" aria-labelledby="hw">', """<section id="family" aria-labelledby="fm">
<div class="wrap">
<h2 class="rv" id="fm" data-i="fam_title"></h2>
<p class="rv lead" data-i="fam_lead"></p>
<div class="fam">
<div class="rv fsteps">
<div><b class="n">1</b><div><h3 data-i="f1t"></h3><p data-i="f1p"></p></div></div>
<div><b class="n">2</b><div><h3 data-i="f2t"></h3><p data-i="f2p"></p></div></div>
<div><b class="n">3</b><div><h3 data-i="f3t"></h3><p data-i="f3p"></p></div></div>
</div>
<div class="rv phone">
<p class="ttl" data-i="fam_phone"></p>
<div class="ntf" id="ntf" aria-live="polite"></div>
<p class="sm" data-i="fam_note"></p>
</div>
</div>
</div>
</section>


<section id="how" aria-labelledby="hw">""")
rep('const secs=[["levers","nav_signs"],["check","nav_check"],["how","nav_how"]];',
    'const secs=[["levers","nav_signs"],["check","nav_check"],["family","nav_family"],["how","nav_how"]];')
rep('document.querySelectorAll(".links a").forEach(a=>a.classList.toggle', 'document.body.dataset.sec=cur;document.querySelectorAll(".links a").forEach(a=>a.classList.toggle')

# ---------------------------------------------------------------- texts
import re
i = s.index('proto:["')
j = s.index('\n', i)
s = s[:i] + ('proto:["Текшерүү ушул браузерде 20 схема боюнча жүрөт: текст эч жакка жөнөтүлбөйт.",'
             '"Проверка идёт прямо в вашем браузере по базе из 20 схем: текст никуда не отправляется.",'
             '"The check runs in your browser against 20 known schemes: your text is not sent anywhere."],') + s[j:]
i = s.index('priv:["')
j = s.index('\n', i)
s = s[:i] + ('priv:["Сайтта текшерүү сиздин браузерде жүрөт, текст серверге жөнөтүлбөйт. Telegram-бот текшерилген билдирүүлөрдүн текстин базага жазбайт, жыйынтыгын гана сактайт. Скриншоттон коддорду жана документтерди алып салыңыз.",'
             '"На сайте проверка идёт в вашем браузере, текст не уходит на сервер. Telegram-бот не записывает тексты проверок в базу, только итог. Перед отправкой уберите со скриншотов коды и документы.",'
             '"On this site the check runs in your browser and your text never reaches a server. The Telegram bot does not store the text you check, only the result. Remove codes and documents from screenshots before sending."],') + s[j:]
rep('cta_ig:["Instagram","Instagram","Instagram"],', '')
rep('about:["Долбоор жөнүндө","О проекте","About the project"]\n};', '''about:["Долбоор жөнүндө","О проекте","About the project"],
nav_family:["Үй-бүлө","Семья","Family"],
cta_pdf:["Презентация (PDF)","Презентация (PDF)","Presentation (PDF)"],
label_link:["Шилтеме","Ссылка","Link"],ph_link:["Шектүү шилтемени коюңуз","Вставьте подозрительную ссылку","Paste a suspicious link"],
tabbot:["Файлдарды Telegram-бот текшерет. Скриншоттогу текстти көчүрүп, «Текст» бөлүмүнө коюңуз.","Файлы проверяет Telegram-бот. Текст со скриншота перепишите во вкладку «Текст».","The Telegram bot checks files. For a screenshot, copy its text into the Text tab."],
risk:["Тобокелдик","Риск","Risk"],scheme:["Схемага окшош","Похоже на схему","Looks like this scheme"],
now:["Азыр жасаңыз","Сделайте сейчас","Do this now"],more:["Толук талдоо","Подробный разбор","Full breakdown"],
m_sum:["Эмнеге","Почему","Why"],m_int:["Максаты эмне болушу мүмкүн","Что может быть целью","What they may be after"],m_mis:["Билдирүүдө эмне жетишпейт","Чего не хватает в сообщении","What the message leaves out"],m_ver:["Өзүңүз текшериңиз","Что проверить самостоятельно","Check for yourself"],m_url:["Ачпаңыз","Не открывайте","Do not open"],
rnote:["Талдоо азырынча орус тилинде. Кыргызча котормосу даярдалууда.","","The analysis is in Russian for now."],
nogua:["тааныш схема табылган жок, бул коопсуз дегенди билдирбейт","знакомая схема не найдена, это не значит «безопасно»","no known scheme found, which does not mean safe"],
fam_title:["Жакындарыңызды чогуу коргойбуз","Защищаем не только вас, но и близких","Protect your family, not just yourself"],
fam_lead:["Апаңыз же чоң атаңыз шектүү билдирүүнү ботко жөнөтсө, сизге дароо кабар келет. Акча которулганга чейин чалып үлгүрөсүз.","Если мама или дедушка перешлёт боту опасное сообщение, вам сразу придёт сигнал. Вы успеете позвонить до того, как деньги уйдут.","If your mum or grandad forwards a dangerous message to the bot, you get an alert at once, in time to call before any money moves."],
f1t:["Жакыныңызды чакырыңыз","Пригласите близкого","Invite a relative"],f1p:["Ботто /family буйругун басып, шилтемени жөнөтүңүз. Ал шилтемени ачып, Start басат.","В боте нажмите /family и отправьте ссылку. Близкий открывает её и нажимает Start.","Tap /family in the bot and send the link. Your relative opens it and taps Start."],
f2t:["Ал шектүү билдирүүнү жөнөтөт","Он пересылает подозрительное","They forward anything suspicious"],f2p:["Кадимкидей эле ботко жөнөтөт. Эч нерсе жүктөөнүн кереги жок.","Просто пересылает боту, как обычное сообщение. Устанавливать ничего не нужно.","They just forward it to the bot like any message. Nothing to install."],
f3t:["Сизге дароо кабар келет","Вам сразу приходит сигнал","You get an alert at once"],f3p:["Схеманын аты жана эмне кылуу керектиги көрсөтүлөт. Билдирүүнүн тексти сизге берилбейт.","С названием схемы и советом, что делать. Текст сообщения вам не передаётся.","With the scheme name and what to do. The message text is not passed on to you."],
fam_phone:["Сиздин телефон","Ваш телефон","Your phone"],fam_note:["Жогоруда билдирүү текшериңиз, бул жерде жакыныңыздын эскертүүсү чыгат.","Проверьте сообщение выше, и здесь появится такое же уведомление.","Check a message above and the matching alert appears here."],
n_now:["азыр","сейчас","now"],n_who:["Апаңыз","Мама","Mum"],n_did:["шектүү билдирүүнү текшерди.","только что проверила подозрительное сообщение.","just checked a suspicious message."],n_call:["Чалып, акча которулбаганын жана код айтылбаганын текшериңиз.","Позвоните и убедитесь, что деньги не переведены и код не назван.","Call and make sure no money was sent and no code was shared."],
n_quiet:["Эскертүү жок: билдирүүдө алдамчылыктын ачык белгилери табылган жок.","Уведомления нет: явных признаков мошенничества не найдено.","No alert: no clear signs of fraud were found."]
};''')

rep('"Билдирүүнү, шилтемени, скриншотту же файлды кошуңуз. ', '"Билдирүүнү же шилтемени коюңуз. ')
rep('"Вставьте сообщение, ссылку, скриншот или файл. ', '"Вставьте сообщение или ссылку. ')
rep('"Paste a message, link, screenshot or file. ', '"Paste a message or a link. ')

# ---------------------------------------------------------------- the four levers = the four stages of the engine
i = s.index('const LEV=[')
j = s.index('const EX=[', i)
s = s[:i] + '''const LEV=[
{id:"trust",n:["Ишеним","Доверие","Trust"],q:["«Бул банктын коопсуздук кызматы»","«Это служба безопасности банка»","“This is your bank’s security team”"]},
{id:"bait",n:["Коркутуу же пайда","Страх или выгода","Fear or gain"],q:["«Картаңыздан акча уурдалып жатат»","«С вашей карты крадут деньги»","“Money is being stolen from your card”"]},
{id:"urgency",n:["Шаштыруу жана сыр","Спешка и тайна","Urgency and secrecy"],q:["«Дароо, эч кимге айтпаңыз»","«Срочно, никому не говорите»","“Right now, don’t tell anyone”"]},
{id:"action",n:["Кооптуу өтүнүч","Опасная просьба","Risky request"],q:["«SMSтеги кодду айтыңыз»","«Назовите код из SMS»","“Read me the code from the SMS”"]}];
''' + s[j:]

# Kalkan never tells people a message is fine: only that no clear signs were found
rep('b:["Кадимки билдирүүгө окшош","Похоже на обычное сообщение","Looks ordinary"]', 'b:["Ырастай албайм","Не могу подтвердить","Cannot confirm"]')
rep('c:"#4FC38A",bg:"rgba(79,195,138,.14)"', 'c:"#9DB0C7",bg:"rgba(157,176,199,.14)"')

# ---------------------------------------------------------------- analysis: the real engine
i = s.index('function analyse(txt)')
j = s.index('$(".lang").addEventListener("click"', i)
s = s[:i] + r'''const LVMAP={danger:0,suspicious:1,no_signs:2};
async function analyse(txt){const v=await window.Kalkan.check({text:txt});
 const sents=txt.split(/(?<=[.!?…])\s+/);const q=v.level==="no_signs"?"":(sents.find(x=>/код|sms|смс|срочн|перевед|паспорт|ссылк|тез|дароо|кодду|code|urgent|transfer/i.test(x))||sents[0]||"").trim();
 return {v,lvl:LVMAP[v.level],q}}
const li=(arr)=>`<ul>${arr.map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
function show(r,anim=true){last=r;const {v}=r,lv=LV[r.lvl],k=r.lvl===0?"hi":r.lvl===1?"mid":"lo",R=v.reasoning;
 const on=new Set(R.chain.map(c=>c.stage));
 const name=v.schemeId!=="none"&&v.level!=="no_signs"?window.Kalkan.schemeName(v.schemeId):"";
 const advice=v.advice.length?v.advice:TODO[k].map(s=>s[L]);
 const bad=[...v.urls.filter(u=>u.score>=35).map(u=>u.host),...v.phones.filter(p=>p.score>=35).map(p=>window.Kalkan.formatPhone(p.normalized))];
 let more=`<h4>${T.m_sum[L]}</h4><p>${esc(R.summary)}</p>`;
 if(R.intent.length)more+=`<h4>${T.m_int[L]}</h4>${li(R.intent.map(x=>x.goal.charAt(0).toUpperCase()+x.goal.slice(1)+". "+x.harm))}`;
 if(R.missing.length)more+=`<h4>${T.m_mis[L]}</h4>${li(R.missing)}`;
 if(R.verify.length)more+=`<h4>${T.m_ver[L]}</h4>${li(R.verify)}`;
 if(bad.length)more+=`<h4>${T.m_url[L]}</h4>${li(bad)}`;
 $("#res").innerHTML=`<p class="small" style="margin:0 0 12px">${T.res[L]}</p>
 <div class="fade"><span class="badge" style="background:${lv.bg};color:${lv.c}">${lv.b[L]}</span></div>
 ${name?`<p class="scheme fade">${T.scheme[L]}: <b>${esc(name)}</b></p>`:""}
 <div class="meter">${[0,1,2,3].map(j=>`<i style="background:${j<lv.k?lv.c:""}"></i>`).join("")}</div>
 <p class="score">${T.risk[L]}: ${v.score}/100${v.level==="no_signs"?" · "+T.nogua[L]:""}</p>
 ${r.q?`<div class="quote fade"><b>«${esc(r.q.length>120?r.q.slice(0,118)+"…":r.q)}»</b></div>`:""}
 ${v.urgent.length?`<div class="urg fade"><strong>${T.now[L]}</strong>${v.urgent.map(u=>`<b>${esc(u.title)}</b>${li(u.steps)}`).join("")}</div>`:""}
 <h3>${T.found[L]}</h3><div class="chips">${LEV.map(x=>`<span class="chip" data-h="${on.has(x.id)}">${x.n[L]}</span>`).join("")}</div>
 <h3>${T.todo[L]}</h3><ol class="steps fade">${advice.map((s,j)=>`<li data-n="${j+1}"><span>${esc(s)}</span></li>`).join("")}</ol>
 <details class="more"><summary>${T.more[L]}</summary>${more}</details>
 ${T.rnote[L]?`<p class="rnote">${T.rnote[L]}</p>`:""}`;
 const fades=[...document.querySelectorAll("#res .fade")],chips=[...document.querySelectorAll("#res .chip")];
 const d=anim?1:0;fades.forEach((f,j)=>setTimeout(()=>f.classList.add("in"),d*(80+j*320)));
 chips.forEach((c,j)=>setTimeout(()=>{if(c.dataset.h==="true")c.classList.add("on")},d*(500+j*260)));
 family(r,name);
 if(anim)window.KS.react(lv.c,r.lvl,r.q)}
function family(r,name){const h=`<div class="hd"><b>Калкан</b><span>${T.n_now[L]}</span></div>`;
 if(r&&r.lvl===2){$("#ntf").innerHTML=h+esc(T.n_quiet[L]);return}
 const lvl=r?r.lvl:0,sc=r?name:window.Kalkan.schemeName("bank_security_call")||"";
 $("#ntf").innerHTML=`${h}⚠️ <b>${T.n_who[L]}</b> ${T.n_did[L]}<br>${LV[lvl].b[L]}${sc?`. ${T.scheme[L]}: <b>${esc(sc)}</b>`:""}.<br><br>${T.n_call[L]}`}
function applyTab(){const bot=tab>=2;$("#tabbot").hidden=!bot;["#msg","label.l",".go",".exl","#ex"].forEach(q=>{const e=$("#form "+q)||$(q);if(e)e.style.display=bot?"none":""});
 $("label.l").textContent=(tab===1?T.label_link:T.label)[L];$("#msg").placeholder=(tab===1?T.ph_link:T.ph)[L]}
''' + s[j:]
rep('last?show(last,false):empty();', 'applyTab();last?show(last,false):(empty(),family(null));')
rep('if(b){$("#msg").value=EX[+b.dataset.e].t[L];$("#msg").focus()}', 'if(b){if(tab){tab=0;lang(L)}$("#msg").value=EX[+b.dataset.e].t[L];$("#msg").focus()}')
rep('show(analyse(t))});', 'analyse(t).then(r=>show(r))});')

# ---------------------------------------------------------------- engine bundle before the page script
rep('<script>\n{\n/* ---------- i18n ---------- */', '<script>' + engine + '</script>\n<script>\n{\n/* ---------- i18n ---------- */')

(ROOT / "site/index.html").write_text(s, encoding="utf-8")
print("site/index.html", len(s) // 1024, "KB")
