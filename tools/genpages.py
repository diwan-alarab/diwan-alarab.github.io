#!/usr/bin/env python3
"""يولّد صفحة ثابتة لكل قصيدة في ديوان العرب، وفهرسًا لها، وخريطة الموقع.
التشغيل: python3 genpages.py /path/to/diwan-alarab.github.io
"""
import json, os, re, sys, html, collections, datetime

ROOT = sys.argv[1]
SITE = os.path.join(ROOT, 'diwan-alarab')
BASE = 'https://diwan-alarab.github.io/diwan-alarab/'
OUT = os.path.join(SITE, 'q')

lines = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read().split('\n')
def jsconst(name):
    for l in lines:
        if l.startswith('const ' + name + '='):
            return l[len('const ' + name + '='):].rstrip().rstrip(';')
    raise KeyError(name)
DATA = json.loads(jsconst('DATA'))
SHORT_RAW = jsconst('SHORT')
SHORT = dict(re.findall(r"'([^']+)':'([^']+)'", SHORT_RAW))
ORDERB = re.findall(r"'([^']+)'", jsconst('ORDERB'))

TX = {}
def poem(d):
    bk = d['bk']
    if bk not in TX:
        TX[bk] = json.load(open(os.path.join(SITE, 'tx-%s.json' % bk), encoding='utf-8'))
    return TX[bk][str(d.get('tk') or d['n'])]

DIAC = re.compile('[\u064b-\u0652\u0670\u0640]')
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def ar(x): return str(x).translate(AR)
def e(s): return html.escape(s, quote=True)
def plain(s): return DIAC.sub('', s)
def slug(d): return '%s-%s' % (d['bk'], str(d.get('tk') or d['n']).replace('_', '-'))
def ref(d): return ('تسلسل %s — %s' % (d['n'], d['r'])) if d.get('r') else 'رقم %s' % d['n']
def nbayt(n):
    if n == 1: return 'بيت واحد'
    if n == 2: return 'بيتان'
    r = n % 100
    w = ' أبيات' if 3 <= r <= 10 else (' بيتًا' if r >= 11 else ' بيت')
    if n > 100 and r in (1, 2): w = ' بيت'
    return ar(n) + w
def opening(d):
    a, _, b = d['m'].partition(' ... ')
    return a if re.sub(r'[\s.…]', '', plain(a)) else (b or a)

CSS = """:root{--bg:#f3ead6;--card:#fbf6ea;--ink:#2b2418;--mute:#7a6f5c;--line:#e2d4b6;--acc:#7b3f1d}
@media (prefers-color-scheme:dark){:root{--bg:#1b1813;--card:#24201a;--ink:#eee6d6;--mute:#a59a86;--line:#3a3328;--acc:#e0a36f}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Naskh Arabic",serif;line-height:1.7}
.w{max-width:820px;margin:auto;padding:16px}a{color:var(--acc)}
.top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--line);padding-bottom:8px;font-family:Amiri,serif}
.top .site{font-size:1.35rem;font-weight:700;text-decoration:none}
h1{font-family:Amiri,serif;font-size:1.45rem;margin:18px 0 2px;line-height:1.6}
.meta{color:var(--mute);font-size:.88rem}.ns{border:1px solid var(--line);border-radius:999px;padding:0 8px;margin-inline-start:6px;font-size:.78rem}
.open{display:inline-block;margin:12px 0;background:var(--acc);color:var(--bg);text-decoration:none;border-radius:999px;padding:5px 16px;font-size:.9rem}
.poem{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px}
.pt{font-family:Amiri,serif;text-align:center;color:var(--acc);margin-bottom:6px}
.v{display:grid;grid-template-columns:1.8em 1fr 1fr;gap:0 14px;font-family:Amiri,serif;font-size:1.13rem;line-height:1.95;padding:2px 0}
.v .no{color:var(--mute);font-size:.75em;padding-top:.35em}
@media (max-width:620px){.v{grid-template-columns:1.8em 1fr}.v .h2{grid-column:2;padding-inline-start:1.6em}}
h2{font-family:Amiri,serif;font-size:1.15rem;color:var(--acc);border-bottom:2px solid var(--acc);margin-top:26px}
ul.l{list-style:none;padding:0;margin:0}ul.l li{padding:5px 0;border-bottom:1px solid var(--line)}
ul.l a{font-family:Amiri,serif;font-size:1.05rem;text-decoration:none;color:var(--ink)}ul.l small{color:var(--mute);margin-inline-start:8px}
.foot{color:var(--mute);font-size:.8rem;text-align:center;margin:30px 0 10px}
"""
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Naskh+Arabic:wght@400;600&display=swap" rel="stylesheet">')
GC = '<script data-goatcounter="https://diwanalarab.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

def head(title, desc, url, extra=''):
    return ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s">'
            '<meta property="og:type" content="article"><meta property="og:site_name" content="ديوان العرب">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">'
            '<meta property="og:image" content="%sicon-512.png"><meta name="theme-color" content="#7b3f1d">'
            '<link rel="icon" href="../icon-192.png">%s<link rel="stylesheet" href="s.css">%s</head><body><div class="w">'
            '<div class="top"><a class="site" href="../">ديوان العرب</a><a href="./">فهرس القصائد</a></div>'
            ) % (e(title), e(desc), url, e(title), e(desc), url, BASE, FONTS, extra)

def tail():
    return ('<div class="foot">ديوان العرب — مختارات الشعر الجاهلي من أمهات الكتب، مشكولة مشروحة. '
            '<a href="../">افتح الموقع</a></div></div>%s</body></html>' % GC)

os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.html'): os.remove(os.path.join(OUT, f))
open(os.path.join(OUT, 's.css'), 'w', encoding='utf-8').write(CSS)

byPoet = collections.defaultdict(list)
for d in DATA:
    if d.get('t'): byPoet[d['pc']].append(d)
for p in byPoet: byPoet[p].sort(key=lambda d: -d['c'])

pages = []
for d in DATA:
    if not d.get('t'): continue
    P = poem(d); s = slug(d); url = BASE + 'q/' + s + '.html'
    m1, _, m2 = d['m'].partition(' ... ')
    book = d['b']
    title = '%s — %s | ديوان العرب' % (plain(opening(d)).strip(), d['p'])
    desc = 'قصيدة %s في %s (%s، %s)، مطلعها: %s %s. نصها كاملًا مشكولًا مع شرح ألفاظها.' % (
        d['p'], book, ref(d), nbayt(len(P['v'])), plain(m1).strip(), plain(m2).strip())
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "genre": "شعر جاهلي", "inLanguage": "ar",
          "name": plain(opening(d)).strip(), "author": {"@type": "Person", "name": d['p']},
          "isPartOf": {"@type": "Book", "name": book}, "url": url}
    h = [head(title, desc, url, '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False))]
    h.append('<h1>%s<br>%s</h1>' % (e(m1), e(m2)))
    h.append('<div class="meta"><a href="./#%s">%s</a> — %s، %s — %s%s</div>' % (
        e(d['pc']), e(d['p']), e(book), e(ar(ref(d))), nbayt(len(P['v'])), '<span class="ns">منسوبة</span>' if d.get('ns') else ''))
    h.append('<a class="open" href="../#k=%s">افتحها في ديوان العرب بشرح ألفاظها ↩</a>' % e(d['bk'] + '/' + str(d.get('tk') or d['n'])))
    h.append('<div class="poem">')
    if P.get('t'): h.append('<div class="pt">%s</div>' % e(P['t']))
    for i, v in enumerate(P['v']):
        h.append('<div class="v"><span class="no">%s</span><span class="h1">%s</span><span class="h2">%s</span></div>' % (
            ar(i + 1), e(v[0]), e(v[1] if len(v) > 1 else '')))
    h.append('</div>')
    others = [o for o in byPoet[d['pc']] if o is not d][:30]
    if others:
        h.append('<h2>من شعر %s أيضًا</h2><ul class="l">' % e(d['pc']))
        for o in others:
            h.append('<li><a href="%s.html">%s</a><small>%s — %s</small></li>' % (
                slug(o), e(opening(o)), e(SHORT.get(o['b'], o['b'])), nbayt(o['c'])))
        h.append('</ul>')
    h.append(tail())
    open(os.path.join(OUT, s + '.html'), 'w', encoding='utf-8').write(''.join(h))
    pages.append(s)

# الفهرس: الشعراء مرتبون بمجموع الأبيات
poets = sorted(byPoet, key=lambda p: -sum(d['c'] for d in byPoet[p]))
n = len(pages)
h = [head('فهرس قصائد ديوان العرب — %s قصيدة جاهلية' % ar(n),
          'فهرس %s قصيدة جاهلية من المعلقات والمفضليات والأصمعيات والجمهرة ومختارات ابن الشجري والدواوين، مرتبة بشعرائها، كل قصيدة بنصها الكامل مشكولًا.' % ar(n),
          BASE + 'q/')]
h.append('<h1>فهرس القصائد</h1><div class="meta">%s قصيدة لـ%s شاعرًا، مرتبون بمجموع أبياتهم.</div>' % (ar(n), ar(len(poets))))
for p in poets:
    L = byPoet[p]
    h.append('<h2 id="%s">%s <small style="font-size:.75rem;color:var(--mute)">%s قصيدة</small></h2><ul class="l">' % (e(p), e(p), ar(len(L))))
    for d in L:
        h.append('<li><a href="%s.html">%s</a><small>%s — %s</small></li>' % (
            slug(d), e(opening(d)), e(SHORT.get(d['b'], d['b'])), nbayt(d['c'])))
    h.append('</ul>')
h.append(tail())
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(''.join(h))

today = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in [BASE, BASE + 'q/'] + [BASE + 'q/' + s + '.html' for s in pages]:
    sm.append('<url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, today))
sm.append('</urlset>')
open(os.path.join(SITE, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm))
open(os.path.join(ROOT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n' % BASE)
print('pages', n, 'poets', len(poets))
