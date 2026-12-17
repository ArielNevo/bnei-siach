#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""בונה את האתר אל site/. הרצה: python3 src/build.py"""
import html, json, re, sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from content import LENSES, SCENES, FILM, NEXT_FILMS, DEBATE
from films import FILMS, KEXTRA
BASE = 'https://arielnevo.github.io/bnei-siach/'
REPO = 'https://github.com/ArielNevo/bnei-siach'
SPEC = json.loads((ROOT / 'סרטים' / 'spec' / 'films.json').read_text(encoding='utf-8'))['films']
FILMS['K']['alts'] = [f[2] for f in FILM['frames'] if f[0]] + KEXTRA
SITE, OUT = ROOT / 'site', ROOT / 'art' / 'out'
data = json.loads((ROOT / 'src' / 'figures.json').read_text(encoding='utf-8'))
FIGS, TOPICS = data['figures'], data['topics']
F = {f['id']: f for f in FIGS}
NAME = 'בני שיח'
TAG = 'מרכז מבקרים וירטואלי'
e = lambda s: html.escape(str(s), quote=True)
def bidi(s):
    """שומר על כיוון תקין של לועזית בתוך עברית"""
    return re.sub(r"([A-Za-z][A-Za-z0-9 .,:;&'’\-–]*[A-Za-z0-9]|[A-Za-z])", r'<bdi lang="en">\1</bdi>', e(s).replace('&#x27;', "'"))

# ---------- תמונות ----------
(SITE / 'art').mkdir(parents=True, exist_ok=True)
SIZE = {}
for src in sorted(OUT.glob('*.png')):
    for suf, w in (('', 1200), ('-s', 560)):
        dst = SITE / 'art' / f'{src.stem}{suf}.webp'
        if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
            im = Image.open(src).convert('RGB'); im.thumbnail((w, w), Image.LANCZOS); im.save(dst, 'WEBP', quality=80, method=6)
    SIZE[src.stem] = Image.open(SITE / 'art' / f'{src.stem}.webp').size
def img(name, alt, up='', cls='', eager=False, sizes='(min-width:900px) 560px, 92vw'):
    if name not in SIZE: return f'<span class="noimg {cls}" role="img" aria-label="{e(alt)}"></span>'
    w, h = SIZE[name]
    return (f'<img class="{cls}" src="{up}art/{name}.webp" srcset="{up}art/{name}-s.webp 560w, {up}art/{name}.webp {w}w" sizes="{sizes}" '
            f'width="{w}" height="{h}" alt="{e(alt)}" {"fetchpriority=high" if eager else "loading=lazy"} decoding="async">')

# ---------- שלד ----------
NAV = [('index.html', 'פתיחה'), ('people.html', 'בני שיח'), ('scenes.html', 'סצנות מהחיים'), ('films.html', 'קולנוע'), ('upside-down.html', 'עולם הפוך'), ('about.html', 'על המרכז')]
MARK = '<svg class="mark" viewBox="0 0 44 36" aria-hidden="true"><circle cx="15" cy="18" r="12" fill="none" stroke="#e88d54" stroke-width="5"/><circle cx="29" cy="18" r="12" fill="none" stroke="#1f7d7c" stroke-width="5"/><path d="M22 8.3a12 12 0 0 1 0 19.4a12 12 0 0 1 0-19.4z" fill="#f4bf36"/></svg>'
DISP = '''<details class="disp"><summary>תצוגה</summary><div class="dpanel"><p id="d-size">גודל הכתב</p><div class="seg" role="group" aria-labelledby="d-size"><button type="button" data-size="0">רגיל</button><button type="button" data-size="1">גדול</button><button type="button" data-size="2">גדול מאוד</button></div><button type="button" class="tog" data-flag="hc">ניגודיות גבוהה</button><button type="button" class="tog" data-flag="calm">בלי תנועה</button></div></details>'''
TILES = [('DATA', 'מקורות', 'about.html#sources', 'כל ציטוט כאן מגיע עם מקור.'), ('INSIGHT', 'סצנות מהחיים', 'scenes.html', 'חמישה זוגות משקפיים לאותו רגע.'),
 ('DECISION', 'דיון בעולם הפוך', 'upside-down.html#debate', 'שלוש שאלות, ואתם מחליטים.'), ('IMPACT', 'בני שיח', 'people.html', 'שנים עשר אנשים ששינו משהו.')]
T4 = ('Ar', 'Iel', 'Ne', 'vo')
def logo(up='', big=False):
    svg = (ROOT / 'src' / 'logo.svg').read_text(encoding='utf-8')
    for k, (n, name, href, txt) in enumerate(TILES, 1):
        svg = svg.replace(f'@A{k}@', f'<a class="tl" href="{up}{href}" aria-label="{T4[k-1]} {n}: {name}" data-say="{txt}" data-k="{k}">').replace(f'@B{k}@', '</a>')
    return f'<div class="anl{" big" if big else ""}" data-logo>{svg}<p class="say" data-say-box aria-hidden="true">הלוגו של אריאל נבו. כל אריח פותח חדר במרכז.</p></div>'
def page(fn, title, desc, body, up='', active=None, share='hero'):
    nav = ''.join(f'<a href="{up}{h}"{" aria-current=page" if (active or fn) == h else ""}>{t}</a>' for h, t in NAV)
    full = f'{title} | {NAME}' if fn != 'index.html' else f'{NAME} | {TAG}'
    doc = f'''<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE}{"" if fn == "index.html" else fn}">
<meta name="theme-color" content="#fbf9f4">
<meta property="og:type" content="website"><meta property="og:locale" content="he_IL">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{BASE}art/share.jpg"><meta property="og:url" content="{BASE}{"" if fn == "index.html" else fn}"><meta name="twitter:card" content="summary_large_image"><meta name="author" content="ד״ר אריאל נבו">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; object-src 'none'; base-uri 'self'">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="preload" href="{up}fonts/heebo-hebrew-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}style.css">
<script src="{up}js.js"></script>
<script src="{up}app.js" defer></script>
</head>
<body>
<a class="skip" href="#main">דילוג לתוכן</a>
<header class="top"><div class="wrap">
<a class="brand" href="{up}index.html">{MARK}<span><b>{NAME}</b><small>{TAG}</small></span></a>
<nav aria-label="ניווט ראשי">{nav}</nav>
{DISP}
</div></header>
<main id="main" tabindex="-1">
{body}
</main>
<footer><div class="wrap foot">
{logo(up) if fn != 'about.html' else ''}
<div><p class="by">האתר הופק על ידי <b>ד״ר אריאל נבו</b></p>
<p>הציטוטים אמיתיים, ולכל אחד צמוד מקור. האיורים והסרטים נוצרו בסיוע בינה מלאכותית ואינם דיוקנאות.</p>
<p><a href="{up}about.html">איך זה נעשה</a> · <a href="{up}accessibility.html">נגישות</a> · <a href="{REPO}/issues/new">לכתוב לנו</a></p></div>
</div></footer>
</body></html>'''
    p = SITE / fn; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(doc, encoding='utf-8')

# ---------- רכיבים ----------
GL = '<svg viewBox="0 0 48 20" aria-hidden="true"><g fill="var(--c)" fill-opacity=".22" stroke="var(--c)" stroke-width="2.6"><circle cx="13" cy="11" r="7.6"/><circle cx="35" cy="11" r="7.6"/></g><path d="M20.6 10q3.4-3 6.8 0M5.4 9L1 6M42.6 9L47 6" fill="none" stroke="var(--c)" stroke-width="2.6" stroke-linecap="round"/></svg>'
def glasses(fid, up='', head='h2'):
    s = SCENES[fid]; key = {'in': 'inn'}
    btn = ''.join(f'<button type="button" style="--c:{c}" data-lens="{k}" aria-pressed="{"true" if i == 0 else "false"}">{GL}<span>{n}</span></button>' for i, (k, n, q, c) in enumerate(LENSES))
    txt = ''.join(f'<div class="lens{" on" if k == "med" else ""}" data-for="{k}" style="--c:{c}"><p class="lq">{q}</p><p class="la">{e(s[key.get(k, k)])}</p></div>' for k, n, q, c in LENSES)
    return f'''<section class="scene" data-scene id="scene-{fid}" aria-labelledby="t-{fid}">
<div class="pic">{img(fid + '-day', s['alt'], up)}</div>
<div class="txt"><{head} id="t-{fid}">{e(s['title'])}</{head}><p class="who">{e(s['who'])}</p><p class="story">{e(s['text'])}</p>
<div class="specs" role="group" aria-label="באילו משקפיים להסתכל על הסצנה">{btn}</div>
<div class="lenses" aria-live="polite">{txt}</div></div></section>'''
def life(f, up='', head='h2', more=False):
    s = f['scene']
    link = f'<p><a class="btn" href="{up}people/{f["id"]}.html">לשיחה עם {e(f["short"])}</a></p>' if more else ''
    return f'''<section class="scene flip" aria-labelledby="l-{f['id']}">
<div class="pic">{img(f['id'], s['alt'], up)}</div>
<div class="txt"><{head} id="l-{f['id']}">{e(s['title'])}</{head}><p class="who">{bidi(s['when'])}</p><p class="story">{bidi(s['text'])}</p>
<p class="src">מקור: <a href="{e(s['url'])}">{bidi(s['source'])}</a></p>{link}</div></section>'''
def quote(q, f, up='', face=False):
    orig = f'<details class="orig"><summary>במקור</summary><p lang="{q["lang"]}" dir="ltr">{e(q["original"])}</p></details>' if q.get('original') else ''
    sec = ' (דרך מקור משני)' if q.get('verified') == 'secondary' else ''
    who = f'<p class="qn"><a href="{up}people/{f["id"]}.html">{e(f["name"])}</a></p>' if face else ''
    ctx = f'<p class="ctx">{e(q["ctx"])}</p>' if q.get('ctx') else ''
    return f'<blockquote>{who}<p>{e(q["he"])}</p>{ctx}<footer><a href="{e(q["url"])}">{bidi(q["source"])}</a>{sec}</footer>{orig}</blockquote>'
def card(f, up=''):
    return f'''<a class="person" href="{up}people/{f['id']}.html">{img(f['id'], '', up, sizes='(min-width:900px) 380px, 92vw')}<span class="pt"><b>{e(f['name'])}</b><span>{e(f['line'])}</span></span></a>'''

# ---------- סרטים ----------
VID = SITE / 'films'
def mins(p):
    import subprocess
    if not p.exists(): return ''
    t = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout or 0)
    return f'{int(t // 60)}:{int(t % 60):02}'
DUR = {k: mins(VID / f'{m["slug"]}.mp4') for k, m in FILMS.items()}
def player(k, up='', head='h2', links=True):
    m, sp = FILMS[k], SPEC[k]; s = m['slug']
    shots = ''.join(f'<li><p class="see">{e(a)}</p><p class="hear">{e(x["line"])}</p></li>' for a, x in zip(m['alts'], sp['shots']))
    end = f'<li><p class="see">כרטיס סיום על רקע כהה.</p><p class="hear">{e(sp["problem"])}. {e(sp["line"])}</p></li>' if sp['problem'] else ''
    foot = f'<p class="note">{e(sp["foot"])}</p>' if sp['foot'] else ''
    ln = f'<p><a class="btn" href="{up}people/{m["fig"]}.html">לשיחה עם {e(F[m["fig"]]["short"])}</a></p>' if links and m.get('fig') else ''
    sub = f'<p class="sub">{e(m["sub"])}</p>' if m['sub'] else ''
    return f'''<section class="cine" id="film-{s}" aria-labelledby="f-{s}"><{head} id="f-{s}">{e(m['title'])}</{head}>{sub}
<video controls preload="none" playsinline width="1920" height="1080" poster="{up}films/{s}.webp" aria-labelledby="f-{s}"><source src="{up}films/{s}.mp4" type="video/mp4"><track kind="captions" srclang="he" label="עברית" src="{up}films/{s}.vtt" default><a href="{up}films/{s}.mp4">להורדת הסרט</a></video>
<div class="under"><details class="script"><summary>הטקסט המלא ותיאור התמונות</summary><ol>{shots}{end}</ol>{foot}</details>{ln}</div></section>'''
def tcard(k, up=''):
    m = FILMS[k]; s = m['slug']; pg = 'upside-down.html' if k == 'K' else 'films.html'
    return f'''<a class="person tick" href="{up}{pg}#film-{s}"><img src="{up}films/{s}.webp" alt="" width="1280" height="720" loading="lazy" decoding="async"><span class="pt"><b>{e(m['title'])}</b><span>{e(m.get('who') or 'סרט מהעולם ההפוך')}{' · ' + DUR[k] if DUR[k] else ''}</span></span></a>'''

# ---------- פתיחה ----------
chips = ''.join(f'<button type="button" data-topic="{t["id"]}" aria-pressed="{"true" if i == 0 else "false"}">{e(t["q"])}</button>' for i, t in enumerate(TOPICS))
panels = ''
for t in TOPICS:
    cols = ''
    for fid, n in t['answers']:
        f = F[fid]; cols += f'<div class="ans">{img(fid, "", "", "ava", sizes="96px")}{quote(f["quotes"][n], f, "", True)}</div>'
    panels += f'<div class="answers{"" if panels else " on"}" data-for="{t["id"]}"><h3 class="sr">{e(t["q"])}</h3>{cols}</div>'
page('index.html', NAME, 'שנים עשר אנשים עם מוגבלות שהשפיעו על העולם עונים על שאלות מהחיים, במילים שלהם. מרכז מבקרים וירטואלי לכולם.', f'''
<section class="hero"><div class="wrap">
<div><h1>בואו לשבת עם אנשים ששינו משהו</h1>
<p class="lead">שנים עשר אנשים עם מוגבלות, ממשה רבנו ועד סטיבי וונדר. שואלים שאלה, והם עונים במילים שלהם.</p>
<p class="cta"><a class="btn main" href="#ask">לשאול שאלה</a><a class="btn" href="#start">פעם ראשונה כאן?</a></p></div>
<div class="heropic">{img('hero', 'שולחן עגול ועליו כינור, רגליים תותבות, שופרת שמיעה, מכחולים ודף ברייל. סביבו כיסא, כיסא גלגלים ומקום פנוי.', eager=True, sizes='(min-width:900px) 620px, 94vw')}</div>
</div></section>
<section class="wrap block" id="ask"><h2>מה הייתם שואלים?</h2>
<div class="chips" role="group" aria-label="בחירת שאלה">{chips}</div>
<div data-topics aria-live="polite">{panels}</div></section>
<section class="band" id="start"><div class="wrap block"><h2>ככה נכנסים</h2><p class="sub">דקה אחת, ואתם מכירים את המקום.</p><div class="start"><div>{player('W', head='h3').replace('<h3 id="f-welcome">', '<h3 class="sr" id="f-welcome">')}</div>
<div class="routes"><h3>כמה זמן יש לכם?</h3>
<div class="route"><b>חמש דקות</b><p>צפו ב<a href="films.html#film-moses">סרט על משה</a> ושאלו את בני השיח <a href="#ask">שאלה אחת</a>.</p></div>
<div class="route"><b>רבע שעה</b><p>בחרו <a href="people.html">אדם אחד</a> לשיחה, והחליפו משקפיים ב<a href="scenes.html">סצנה אחת</a>.</p></div>
<div class="route"><b>שיעור או ערב משפחתי</b><p>צפו יחד ב<a href="upside-down.html">עולם הפוך</a>, והתווכחו על <a href="upside-down.html#debate">שלוש שאלות</a>.</p></div></div></div></div></section>
<section class="wrap block"><h2>קולנוע</h2><p class="sub">סרטים קצרים ומצחיקים על אנשים רציניים.</p><div class="people">{''.join(tcard(k) for k in 'MRJ')}</div></section>
<section class="wrap block"><h2>מי יושב סביב השולחן</h2><div class="people">{''.join(card(f) for f in FIGS)}</div></section>
<section class="band"><div class="wrap block"><h2>אותו רגע, משקפיים אחרים</h2>
<p class="sub">סצנה מהיום אפשר לראות בכמה דרכים. החליפו משקפיים.</p>{glasses('beethoven', head='h3')}
<p class="more"><a class="btn" href="scenes.html">לכל הסצנות</a></p></div></section>
<section class="wrap block"><div class="promo"><div>{img(FILM['frames'][0][0], FILM['frames'][0][2])}</div><div><h2>ועכשיו הפוך</h2>
<p>בית קפה שכולם מגיעים אליו בכיסא גלגלים. ואז נכנס דני, שהולך על שתי רגליים ושכח להביא כיסא מהבית.</p><p><a class="btn main" href="upside-down.html">לעולם ההפוך</a></p></div></div></section>''')

# ---------- בני שיח ----------
page('people.html', 'בני שיח', 'שנים עשר אנשים עם מוגבלות שהשפיעו על העולם. בוחרים עם מי לשוחח.', f'''
<section class="wrap block first"><h1>בני שיח</h1><p class="lead">בחרו עם מי לשוחח. בכל שיחה יש סצנה מהחיים שלהם, תשובות במילים שלהם, וסצנה דומה מהיום.</p>
<div class="people">{''.join(card(f) for f in FIGS)}</div></section>''')
for i, f in enumerate(FIGS):
    nx = FIGS[(i + 1) % len(FIGS)]
    qa = ''.join(f'<details class="qa"{" open" if k == 0 else ""}><summary>{e(q["q"])}</summary>{quote(q, f, "../")}</details>' for k, q in enumerate(f['quotes']))
    fk = next((k for k, m in FILMS.items() if m.get('fig') == f['id']), None)
    film = f'<section class="wrap block">{player(fk, "../", links=False)}</section>' if fk else ''
    page(f'people/{f["id"]}.html', f['name'], f'{f["name"]}: {f["line"]}. סצנה מהחיים ותשובות במילים שלהם, עם מקורות.', f'''
<section class="wrap block first"><p class="back"><a href="../people.html">כל בני השיח</a></p>
<h1>{e(f['name'])}</h1><p class="lead">{e(f['line'])}</p>
<p class="meta">{e(f['years'])} · {e(f['disability'])}</p>
{life(f, '../')}</section>
{film}<section class="band"><div class="wrap block talk"><h2>שאלו את {e(f['short'])}</h2>
<p class="sub">{"התשובות הן פסוקים מהתורה, כלשונם." if f["id"] == "moses" else "התשובות הן ציטוטים. התרגום לעברית נעשה לאתר."}</p>{qa}</div></section>
<section class="wrap block facts"><div><h2>מי עזר, ואיך</h2><p>{bidi(f['helped'])}</p></div><div><h2>מה היה מורכב</h2><p>{bidi(f['complicated'])}</p><p class="src"><a href="{e(f['csrc'])}">מקור</a></p></div></section>
<section class="wrap block"><h2>ומה קורה היום?</h2><p class="sub">סצנה מומצאת, מהסוג שקורה. החליפו משקפיים.</p>{glasses(f['id'], '../', 'h3')}</section>
<section class="wrap nextp"><a class="btn main" href="{nx['id']}.html">לשיחה הבאה: {e(nx['name'])}</a></section>''', '../', 'people.html')

# ---------- סצנות ----------
pairs = ''.join(f'<article class="pair">{glasses(f["id"])}{life(f, more=True, head="h3")}</article>' for f in FIGS)
page('scenes.html', 'סצנות מהחיים', 'סצנה מהיום לצד סצנה מחייה של דמות משפיעה, וחמישה זוגות משקפיים להסתכל דרכם על מוגבלות.', f'''
<section class="wrap block first"><h1>סצנות מהחיים</h1><p class="lead">מהי מוגבלות? תלוי דרך אילו משקפיים מסתכלים. כל סצנה מהיום מופיעה ליד רגע מחייו של אחד מבני השיח.</p></section>
<div class="wrap">{pairs}</div>''')

# ---------- עולם הפוך ----------
nf = ''.join(f'<article class="soon">{img(n["img"], n["alt"])}<h3>{e(n["title"])}</h3><p>{e(n["text"])}</p></article>' for n in NEXT_FILMS)
db = ''.join(f'<article class="debate"><h3>{e(q)}</h3><div class="sides"><p>{e(a)}</p><p>{e(b)}</p></div><p class="think">{e(c)}</p></article>' for q, a, b, c in DEBATE)
page('upside-down.html', 'עולם הפוך', 'מה קורה כשכולם בכיסא גלגלים ומי שעומד צריך לבקש התאמות? סרטונים הומוריסטיים ודיון.', f'''
<section class="wrap block first"><h1>עולם הפוך</h1><p class="lead">בעולם הזה רוב האנשים משתמשים בכיסא גלגלים, והאדריכלים חשבו עליהם. מי שעומד צריך להסתדר.</p>
{player('K')}</section>
<section class="band" id="debate"><div class="wrap block"><h2>מה דעתכם?</h2><p class="sub">שלוש שאלות לדיון בבית, בכיתה או בצוות. לכל אחת שתי תשובות סבירות.</p><div class="debates">{db}</div></div></section>
<section class="wrap block"><h2>רעיונות לסרטים הבאים</h2><div class="soons">{nf}</div></section>
<section class="wrap block prose"><h2>מאיפה הרעיון</h2><p>העולם ההפוך נולד בהצגה ״נא לשבת״, שד״ר אריאל נבו הפיק ושיחק בה עם חברים, ורבים מהם בני נוער שמשתמשים בכיסא גלגלים. באחת הסצנות היה בית קפה בלי כיסאות, כי ההנחה הייתה שכל לקוח מגיע עם כיסא מהבית.</p></section>''')

page('films.html', 'קולנוע', 'סרטים קצרים והומוריסטיים על משה רבנו, רב ששת וג׳ודי יומן, עם כתוביות ותיאור תמונות מלא.', f'''
<section class="wrap block first"><h1>קולנוע</h1><p class="lead">שלושה סרטים על אנשים שמישהו חשב שהם לא מתאימים לתפקיד. אצל משה זה היה הוא עצמו.</p></section>
<div class="wrap cines">{''.join(player(k) for k in 'MRJ')}</div>
<section class="band"><div class="wrap block promo"><div><img src="films/chair.webp" alt="" width="1280" height="720" loading="lazy"></div><div><h2>שכחת להביא כיסא</h2><p>סרט אחד מצולם בעולם שבו כולם בכיסאות גלגלים, ורק דני עומד.</p><p><a class="btn main" href="upside-down.html#film-chair">לסרט בעולם ההפוך</a></p></div></div></section>''')

# ---------- על המרכז ----------
rows = ''.join(f'<li><a href="{e(u)}">{bidi(t)}</a></li>' for t, u in data['about_sources'])
page('about.html', 'על המרכז', 'איך נבנה מרכז המבקרים, מה אמיתי ומה מומצא, ומה עוד חסר.', f'''
<section class="wrap block first"><div class="abtop"><div class="prose"><h1>על המרכז</h1>
<p class="lead">המרכז מיועד לכולם, עם מוגבלות ובלי. המטרה היא להכיר אנשים דרך מה שעשו ומה שאמרו, ולדבר על מוגבלות בלי מבוכה.</p>
<p>האתר הופק על ידי ד״ר אריאל נבו.</p></div>{logo(big=True)}</div></section>
<section class="wrap block prose" id="sources">
<h2>מה אמיתי כאן</h2><p>הציטוטים של בני השיח נלקחו מנאומים, ספרים, מכתבים וראיונות, ולצד כל אחד יש קישור. אף דמות לא ״מדברת״ כאן באמצעות בינה מלאכותית. התרגומים לעברית נעשו לאתר, ואפשר לפתוח את המקור.</p>
<h2>מה מומצא</h2><p>הסצנות מהיום והסרטים הם סיפורת. האנשים שבהם אינם קיימים. גם דברי ״מבפנים״ נכתבו לאתר. הם עוד לא עברו עריכה של אנשים עם אותה מוגבלות, ונשמח <a href="{REPO}/issues/new">לתיקונים</a>.</p>
<h2>הסרטים</h2><p>שלושת הסרטים בקולנוע נשענים על מקורות: ספר שמות, מסכת ברכות והרצאה של ג׳ודי יומן. ההומור והתמונות שלנו. המספר מדבר בשיבוט של קולו של אריאל נבו, והתמונות נוצרו בבינה מלאכותית. אף דמות לא מדברת בקול מלאכותי משלה.</p>
<h2>האיורים</h2><p>האיורים נוצרו בבינה מלאכותית. הם מתארים רגע ולא פנים של אדם, ולכן אינם דיוקנאות.</p>
<h2>למה משקפיים</h2><p>הרעיון לקוח מספר שאריאל נבו כותב על יהדות ומוגבלות. אותו אדם ואותו רגע נראים אחרת לפי השאלה ששואלים: מה לא תקין בגוף, או מה לא בנוי נכון מסביב.</p>
<h2>ציטוטים שלא תמצאו כאן</h2><p>משפטים מפורסמים רבים מיוחסים לבני השיח בלי מקור. השארנו אותם בחוץ. בין הבדיקות:</p><ul>{rows}</ul></section>''')
page('accessibility.html', 'נגישות', 'מה נעשה להנגשת האתר, מה נבדק ומה עוד לא.', f'''
<section class="wrap block first prose"><h1>הצהרת נגישות</h1><p class="lead">היעד של האתר הוא התקן הישראלי 5568 והנחיות WCAG 2.2 ברמה AA. עודכן בדצמבר 2026.</p>
<h2>מה יש באתר</h2><ul><li>כל הפעולות אפשריות במקלדת, והמיקום מסומן.</li><li>לכל איור שמספר משהו יש תיאור.</li><li>לכל סרט יש כתוביות בעברית, וגם טקסט מלא עם תיאור של כל תמונה.</li><li>שום סרט לא מתחיל לבד.</li><li>בכפתור ״תצוגה״ אפשר להגדיל את הכתב, להגביר ניגודיות ולעצור תנועה. הבחירה נשמרת במכשיר שלכם בלבד.</li></ul>
<h2>מה נבדק</h2><p>בדיקה אוטומטית של כל העמודים בכלי axe, מעבר במקלדת, הגדלה, ותצוגה בטלפון ובמחשב.</p>
<h2>מה עוד חסר</h2><ul><li>תרגום לשפת סימנים ישראלית.</li><li>גרסה בפישוט לשוני.</li><li>תיאור קולי בתוך הסרטים. בינתיים יש תיאור כתוב.</li><li>בדיקה עם משתמשי קורא מסך ועם אנשים עם מוגבלויות שונות.</li></ul>
<h2>נתקלתם בבעיה?</h2><p><a href="{REPO}/issues/new">כתבו לנו</a> באיזה עמוד זה קרה ומה ניסיתם לעשות. הפנייה נפתחת באתר GitHub, דורשת חשבון שם, וגלויה לכולם.</p></section>''')
page('404.html', 'הדף לא נמצא', 'הדף לא נמצא.', '''<section class="wrap block first"><h1>הכיסא הזה ריק</h1><p class="lead">לא מצאנו את הדף שחיפשתם.</p><p><a class="btn main" href="/bnei-siach/index.html">חזרה לפתיחה</a></p></section>''', '/bnei-siach/')
pages = [p.relative_to(SITE).as_posix() for p in sorted(SITE.rglob('*.html')) if p.name != '404.html']
(SITE / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{BASE}{"" if p == "index.html" else p}</loc></url>' for p in pages) + '</urlset>\n', encoding='utf-8')
(SITE / 'favicon.svg').write_text(MARK.replace('class="mark" viewBox="0 0 44 36"', 'xmlns="http://www.w3.org/2000/svg" viewBox="0 -4 44 44"'), encoding='utf-8')
if (OUT / 'hero.png').exists():
    im = Image.open(OUT / 'hero.png').convert('RGB'); w, h = im.size; nh = int(w * 630 / 1200); t = (h - nh) // 2
    im.crop((0, t, w, t + nh)).resize((1200, 630), Image.LANCZOS).save(SITE / 'art' / 'share.jpg', quality=84)
for n in ('style.css', 'app.js'): (SITE / n).write_text((ROOT / 'src' / n).read_text(encoding='utf-8'), encoding='utf-8')
(SITE / 'js.js').write_text("document.documentElement.classList.add('js');\ntry{const s=JSON.parse(localStorage.getItem('bnei-siach')||'{}'),c=document.documentElement.classList;if(s.size)c.add('s'+s.size);if(s.hc)c.add('hc');if(s.calm)c.add('calm')}catch(e){}\n", encoding='utf-8')
print('built', len(list(SITE.rglob('*.html'))), 'pages')
