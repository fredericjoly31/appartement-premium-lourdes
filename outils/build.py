"""Génère tout le site dans site/ : accueil en 7 langues, pages dédiées, sitemap.xml et robots.txt.

Usage : python3 outils/build.py site

Les textes sont dans outils/textes/<langue>.py (un dictionnaire S par langue).
Pour modifier un texte : changez-le dans fr.py (et dans les autres langues), puis relancez ce script.
"""
import sys, os, json, html, importlib.util
from urllib.parse import quote

OUT = sys.argv[1] if len(sys.argv) > 1 else 'site'
HERE = os.path.dirname(os.path.abspath(__file__))

DOMAIN = 'https://appartement-premium-lourdes.netlify.app'
BRAND = 'Appartements Premium · Lourdes'
MAIL = 'frederic.joly@ethikk-immo.fr'
TEL = '+33615535199'
ADDRESS = '2 route de Pau, 65100 Lourdes'
ADDR_Q = quote(ADDRESS)
# Lien de réservation en ligne (Hostaway ou autre) : laissez vide tant qu'il n'existe pas.
RESERVATION = ''

LANGS = ['fr', 'en', 'es', 'it', 'de', 'ru', 'hi']
NAMES = {'fr': 'Français', 'en': 'English', 'es': 'Español', 'it': 'Italiano', 'de': 'Deutsch', 'ru': 'Русский', 'hi': 'हिन्दी'}
LOCALE = {'fr': 'fr_FR', 'en': 'en_GB', 'es': 'es_ES', 'it': 'it_IT', 'de': 'de_DE', 'ru': 'ru_RU', 'hi': 'hi_IN'}
HOME = {l: ('index.html' if l == 'fr' else f'{l}.html') for l in LANGS}

# Les 4 appartements : photos (fichier, type de légende), photo principale, note Airbnb.
APTS = [
  {'id': 1, 'cover': 'a1-02', 'rating': '4,87', 'reviews': 70,
   'photos': [('a1-08','sejour'),('a1-10','repas'),('a1-12','cuisine'),('a1-09','cuisine'),('a1-11','repas'),('a1-02','chambre'),
              ('a1-01','chambre'),('a1-03','detail'),('a1-05','chambre'),('a1-06','chambre'),('a1-04','sdb'),('a1-07','wc')]},
  {'id': 2, 'cover': 'a2-03', 'rating': '4,85', 'reviews': 73,
   'photos': [('a2-03','sejour'),('a2-04','sejour'),('a2-02','repas'),('a2-01','salon'),('a2-05','cuisine'),('a2-06','cuisine')]},
  {'id': 3, 'cover': 'a3-07', 'rating': '4,94', 'reviews': 83,
   'photos': [('a3-07','salon'),('a3-01','repasvue'),('a3-20','vue'),('a3-03','repasvue'),('a3-02','salon'),('a3-04','salon'),
              ('a3-05','cuisine'),('a3-06','cuisine'),('a3-08','vue'),('a3-09','chambrevue'),('a3-11','chambre'),('a3-10','sdb'),
              ('a3-12','chambre'),('a3-13','chambre'),('a3-17','chambre'),('a3-16','sdb'),('a3-18','sdb'),('a3-14','sdb'),('a3-15','sdb'),('a3-19','wc')]},
  {'id': 4, 'cover': 'a4-12', 'rating': '4,87', 'reviews': 91,
   'photos': [('a4-02','vue'),('a4-01','vue'),('a4-12','salon'),('a4-11','salon'),('a4-16','detail'),('a4-13','repas'),('a4-14','cuisine'),
              ('a4-15','cuisine'),('a4-03','chambre'),('a4-04','chambre'),('a4-05','sdb'),('a4-08','chambre'),('a4-06','chambre'),
              ('a4-07','chambre'),('a4-09','sdb'),('a4-17','chambre'),('a4-18','sdb'),('a4-19','sdb'),('a4-20','sdb'),('a4-10','wc')]},
]
PORTRAIT = {'a1-01','a1-03','a1-04','a1-07','a3-19','a4-04','a4-05','a4-06','a4-07','a4-09','a4-10','a4-11','a4-15','a4-16','a4-18','a4-19','a4-20'}
HERO = 'a3-08'      # la vue sur Lourdes et les Pyrénées
HERO_BG = 'a4-02'   # le château fort au petit matin (fond du haut de page)
ARCH = 'a3-01'      # le coin repas face à la vue

THEMES = {
  'pele': {'photo': 'a3-03', 'gallery': ['a3-07', 'a1-08', 'a4-03', 'a3-09']},
  'grp':  {'photo': 'a3-01', 'gallery': ['a4-13', 'a3-02', 'a1-11', 'a4-12']},
  'fam':  {'photo': 'a3-20', 'gallery': ['a2-03', 'a3-12', 'a1-02', 'a4-02']},
}


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, os.path.join(HERE, 'textes', f'{lang}.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.S


T = {l: load(l) for l in LANGS}
SLUGS = {k: {l: T[l]['themes'][k]['slug'] for l in LANGS} for k in THEMES}
a = lambda s: html.escape(str(s), quote=True)


def mailto(subject):
    return f'mailto:{MAIL}?subject={quote(subject)}'


# ---------------------------------------------------------------- styles
BASE_CSS = """
:root{color-scheme:light;--bg:#f8f5ef;--ink:#1b1916;--soft:#6a6358;--green:#8a6a2e;--deep:#141311;--sky:#efe8da;--gent:#1b1916;--btnink:#f3e6c4;--clay:#b8913f;--panel:#f0ebe1;--line:#e3d9c6}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth;scroll-padding-top:72px}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16.5px/1.65 Jost,"Noto Sans Devanagari",system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Cormorant Garamond","Noto Serif Devanagari",Georgia,serif;font-weight:500;line-height:1.05;letter-spacing:-.01em;text-wrap:balance;margin:0;color:var(--ink)}
h2{font-size:clamp(36px,4.6vw,52px)}
h2::after{content:"";display:block;width:56px;height:2px;margin-top:14px;background:var(--clay);border-radius:2px}
p{margin:0 0 1em}
a{color:var(--gent)}
img,svg{max-width:100%}
.band{padding-block:clamp(36px,5vw,72px);padding-left:max(5vw,16px);padding-right:max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 26px;border-radius:999px;background:var(--gent);color:var(--btnink);font-weight:500;letter-spacing:.02em;text-decoration:none;white-space:nowrap;transition:transform .15s,background .15s;border:0;font-family:inherit;font-size:inherit;cursor:pointer}
.btn:hover{background:var(--deep);transform:translateY(-2px)}
.btn2{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 22px;border-radius:999px;border:1px solid var(--gent);background:transparent;color:var(--gent);font:inherit;font-weight:500;text-decoration:none;cursor:pointer}
.btn:focus-visible,.btn2:focus-visible,a:focus-visible,button:focus-visible{outline:3px solid var(--gent);outline-offset:3px}
.nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.nav .wrap{display:flex;flex-wrap:wrap;align-items:center;gap:8px 24px;padding:10px max(5vw,16px)}
.logo{font-family:"Cormorant Garamond",serif;font-style:italic;font-weight:600;font-size:24px;color:var(--green);text-decoration:none;margin-right:auto}
.nav nav.inline{display:flex;flex-wrap:wrap;gap:4px 18px}
.nav nav.inline a{color:var(--soft);text-decoration:none;font-weight:500;padding:8px 0}
.nav nav.inline a:hover{color:var(--ink)}
.menu{position:relative;display:none}
.menu summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;height:40px;padding:0 16px;border:1px solid var(--line);border-radius:999px;color:var(--green);font-weight:600;background:var(--bg)}
.menu summary::-webkit-details-marker{display:none}
.menu summary svg{width:18px;height:18px}
.menu[open] summary{background:var(--gent);color:var(--btnink)}
.menu nav{position:absolute;right:0;top:48px;min-width:250px;background:var(--bg);border:1px solid var(--line);border-radius:18px;box-shadow:0 12px 30px rgba(40,35,25,.18);padding:8px;display:flex;flex-direction:column;z-index:10}
.menu nav a{display:block;padding:11px 14px;border-radius:10px;color:var(--ink);text-decoration:none;font-weight:500}
.menu nav a:hover{background:var(--panel)}
@media(max-width:1439px){.nav nav.inline{display:none}.menu{display:block}}
.nav .btn{min-height:42px;padding:0 18px}
.lang-sel{height:40px;padding:0 28px 0 12px;border:1px solid var(--line);border-radius:999px;background:var(--bg) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M0 0l5 6 5-6z' fill='%238a6a2e'/%3E%3C/svg%3E") no-repeat right 11px center;color:var(--green);font:600 16px Jost,"Noto Sans Devanagari",system-ui,sans-serif;-webkit-appearance:none;appearance:none;flex:none;display:block}
footer{background:var(--deep);color:#d6cfc2;border-top:1px solid #3a342a;font-size:15px}
footer .wrap{display:flex;flex-wrap:wrap;justify-content:space-between;gap:16px 32px}
footer b{color:#e2c98f;font-family:"Cormorant Garamond",serif;font-style:italic;font-weight:600;font-size:22px}
footer a{color:#e2c98f}
footer ul{list-style:none;margin:6px 0 0;padding:0}
footer li{padding:3px 0}
footer .langs{display:flex;flex-wrap:wrap;gap:4px 14px;margin-top:10px}
footer .langs a{font-size:14px}
footer .langs a[aria-current]{color:#fff;text-decoration:none;font-weight:600}
.book-band{background:var(--deep);color:#f3ede2}
.book-band h2{color:#f3e6c4}
.book-band .wrap{display:grid;grid-template-columns:minmax(0,1.4fr) auto;gap:24px 48px;align-items:center}
.book-band p{color:#d6cfc2;font-size:17px;margin:12px 0 0}
.book-band .btn{background:#d9b968;color:#141311;min-height:56px;font-size:18px;padding:0 32px}
.book-band .btn:hover{background:#fff}
.bookc{display:flex;flex-wrap:wrap;gap:12px}
@media(max-width:700px){.book-band .wrap{grid-template-columns:minmax(0,1fr)}}
.facts{display:flex;flex-wrap:wrap;gap:10px;margin:0;padding:0;list-style:none}
.facts li{background:var(--bg);border:1px solid var(--line);border-radius:999px;padding:9px 18px;line-height:1.2;text-align:center}
.facts b{display:block;font-size:26px;font-family:"Cormorant Garamond",serif;font-weight:600;color:var(--green)}
.facts span{font-size:13.5px;color:var(--soft)}
.scene{display:block;width:calc(100% - 2*max(3vw,12px));max-width:1400px;margin:48px auto 0;height:auto;aspect-ratio:16/9;object-fit:cover;object-position:center 45%;border-radius:clamp(40px,7vw,110px) clamp(40px,7vw,110px) 24px 24px}
@media(max-width:700px){.scene{aspect-ratio:4/3}}
.box{background:var(--panel);border-radius:24px;padding:26px}
.box h3{font-size:28px;font-weight:600;margin-bottom:8px;color:var(--green)}
.sample{font-size:13px;color:var(--soft);margin:10px 0 0}
@media(max-width:600px){.menu summary span{display:none}.menu summary{padding:0 11px;width:42px;justify-content:center}.menu summary svg{width:20px;height:20px}.menu nav{position:fixed;left:12px;right:12px;top:62px;min-width:0;max-height:calc(100vh - 80px);overflow:auto}.logo{font-size:19px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;flex:1 1 auto}.nav .btn{min-height:40px;padding:0 16px;flex:none}.nav .wrap{flex-wrap:nowrap;gap:12px}.facts li{padding:7px 14px}.facts b{font-size:22px}}
.menu{flex:none}
@media(max-width:520px){.nav .btn.book{display:none}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
"""

HOME_CSS = """
.hero{background:linear-gradient(rgba(248,245,239,.62),rgba(248,245,239,.86) 55%,var(--bg) 96%),url(photos/""" + HERO_BG + """.jpg) center 40%/cover no-repeat;padding-bottom:0}
.hero h1 em{font-style:italic;color:var(--green)}
.hero .top{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:28px 56px;align-items:center}
.hero .facts{margin-top:24px}
.house{margin:0;position:relative}
.house img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;object-position:center 60%;border-radius:clamp(60px,14vw,220px) clamp(60px,14vw,220px) 28px 28px;box-shadow:0 30px 60px -28px rgba(31,43,37,.55)}
.house figcaption{position:absolute;left:18px;bottom:16px;background:rgba(12,18,15,.72);color:#fff;font-size:14px;padding:6px 12px;border-radius:999px}
@media(max-width:760px){.house{order:-1}.house img{aspect-ratio:1/1;object-position:center 62%}}
.hero h1{font-size:clamp(44px,6.2vw,76px);line-height:1}
.hero .lead{font-size:18px;color:var(--soft);max-width:34em;margin-top:16px}
.cta{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:20px}
.cta small{color:var(--soft);font-size:14px}
.scene-cap{position:relative;max-width:1240px;margin:-44px auto 0;padding:0 max(5vw,16px)}
.scene-cap span{display:inline-block;background:rgba(12,18,15,.72);color:#fff;font-size:14px;padding:6px 12px;border-radius:999px}
@media(max-width:760px){.hero .top{grid-template-columns:minmax(0,1fr)}}
@media(max-width:600px){.hero .lead{font-size:17px}.scene-cap{margin-top:-40px}.scene-cap span{font-size:13px}.cta .btn{flex:1 1 100%}}
.flat{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:32px 56px;align-items:start}
.arch{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:clamp(40px,8vw,110px) clamp(40px,8vw,110px) 20px 20px;margin-top:8px}
.flat .txt p{font-size:17px}
.eq{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 24px;margin:0;padding:0;list-style:none}
.eq li{display:flex;gap:12px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)}
.eq svg{flex:none;width:26px;height:26px;color:var(--green)}
@media(max-width:760px){.flat{grid-template-columns:minmax(0,1fr)}}
@media(max-width:420px){.eq{grid-template-columns:minmax(0,1fr)}}
.apts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;margin-top:30px}
.apt{background:var(--panel);border-radius:28px;overflow:hidden;display:flex;flex-direction:column}
.apt img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover}
.apt .in{padding:22px 26px 26px;display:flex;flex-direction:column;gap:10px;flex:1}
.apt .num{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:var(--clay);font-weight:600;margin:0}
.apt h3{font-size:32px;font-weight:600;color:var(--green)}
.apt .spec{display:flex;flex-wrap:wrap;gap:6px;margin:0;padding:0;list-style:none}
.apt .spec li{background:var(--bg);border-radius:999px;padding:4px 12px;font-size:14px}
.apt p{margin:0;color:var(--soft)}
.apt .note{font-size:14px;color:var(--ink)}
.apt .note b{color:var(--clay)}
.apt .acts2{display:flex;flex-wrap:wrap;gap:10px;margin-top:auto;padding-top:8px}
.apt .acts2 .btn,.apt .acts2 .btn2{min-height:44px}
.whole{margin-top:22px;display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:16px 24px;align-items:center;border:1px solid var(--line);border-radius:24px;padding:20px 26px}
.whole svg{width:44px;height:44px;color:var(--clay)}
.whole h3{font-size:26px;font-weight:600;color:var(--green);margin-bottom:4px}
.whole p{margin:0;color:var(--soft)}
@media(max-width:860px){.apts{grid-template-columns:minmax(0,1fr)}.whole{grid-template-columns:minmax(0,1fr)}}
.photos{background:var(--panel)}
.photos .head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:12px;margin-bottom:16px}
.filt{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
.filt button{min-height:42px;padding:0 18px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:inherit;font-weight:500;cursor:pointer}
.filt button[aria-pressed=true]{background:var(--gent);border-color:var(--gent);color:var(--btnink)}
.ctrl{display:flex;gap:8px}
.ctrl button{width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:var(--bg);color:var(--green);font-size:22px;cursor:pointer}
.strip{display:flex;gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px;scroll-padding-inline:6%}
.ph{flex:0 0 min(88%,900px);scroll-snap-align:center;margin:0}
.ph button{display:block;width:100%;padding:0;border:0;background:var(--line);cursor:zoom-in;border-radius:24px;overflow:hidden}
.ph img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover}
.ph img.v{object-fit:contain;background:#d9cfbf}
.ph figcaption{padding:10px 4px 0;font-family:"Cormorant Garamond",serif;font-style:italic;font-size:20px}
@media(max-width:600px){.ph{flex-basis:92%}.ph button{border-radius:18px}.ph figcaption{font-size:18px}.lb .bar{padding:0 8px}}
.lb{border:0;padding:0;background:transparent;max-width:min(1200px,96vw);width:100%}
.lb::backdrop{background:rgba(6,10,8,.9)}
.lb img{display:block;width:100%;max-height:80vh;object-fit:contain;border-radius:12px}
.lb .bar{display:flex;align-items:center;gap:10px;margin-top:10px;color:#fff}
.lb .bar p{margin:0 auto 0 0;font-weight:600}
.lb .bar button{width:46px;height:46px;border-radius:50%;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.08);color:#fff;font-size:20px;cursor:pointer}
.around{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:32px 56px}
.stops{list-style:none;margin:0;padding:0;position:relative}
.stops::before{content:"";position:absolute;left:11px;top:14px;bottom:14px;width:3px;background:var(--green);border-radius:2px}
.stops li{position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 16px;padding:12px 0 12px 40px;border-bottom:1px solid var(--line)}
.stops li::before{content:"";position:absolute;left:4px;top:18px;width:17px;height:17px;border-radius:50%;background:var(--bg);border:3px solid var(--clay)}
.stops b{font-weight:600}
.stops .t{white-space:nowrap;font-weight:600;color:var(--green)}
.stops .d{grid-column:1/-1;color:var(--soft);font-size:15px}
@media(max-width:760px){.around{grid-template-columns:minmax(0,1fr)}}
.outdoor{background:var(--panel)}
.outdoor .intro,.news .intro{font-size:17px;color:var(--soft);max-width:46em;margin:18px 0 0}
.actsg{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:16px;margin-top:26px}
.act{background:var(--bg);border-radius:22px;padding:20px 22px}
.act svg{width:38px;height:38px;color:var(--clay)}
.act h3{font-size:25px;font-weight:600;color:var(--green);margin:8px 0 6px}
.act p{margin:0;color:var(--soft);font-size:15.5px}
.mapw{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.4fr);gap:28px 48px;align-items:center}
.mtxt p{font-size:17px}
.addr{border-radius:18px;padding:16px 20px;border:1px solid var(--line)}
.addr b{font-family:"Cormorant Garamond",serif;font-size:24px;font-weight:600;color:var(--green)}
.mbtn{display:flex;flex-wrap:wrap;gap:10px}
.mapbox{position:relative;aspect-ratio:4/3;border-radius:clamp(40px,8vw,110px) clamp(40px,8vw,110px) 24px 24px;overflow:hidden;background:#e7dfd0}
.mapbox svg,.mapbox iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.mapbox text{font-family:Jost,system-ui,sans-serif;font-size:15px;fill:#26231e;paint-order:stroke;stroke:#f3ece0;stroke-width:4px}
@media(max-width:760px){.mapw{grid-template-columns:minmax(0,1fr)}}
.news{background:var(--panel)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:20px;margin-top:28px}
.card{background:var(--bg);border-radius:24px;padding:24px 26px;display:flex;flex-direction:column;gap:10px}
.card .meta{font-size:14px;color:var(--clay);font-weight:600;margin:0}
.card h3{font-size:28px;font-weight:600;color:var(--green)}
.card .sum{margin:0;color:var(--soft)}
.card details summary{cursor:pointer;font-weight:600;color:var(--gent);padding:8px 0;min-height:44px;display:flex;align-items:center}
.card details p{margin:0 0 12px}
.card .src{font-size:14px;color:var(--soft)}
.card .src a{overflow-wrap:anywhere}
.more{margin-top:20px}
.info{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.info .box p{margin:0;color:var(--soft)}
.info .box b{color:var(--ink)}
@media(max-width:860px){.info{grid-template-columns:minmax(0,1fr)}}
.ideas{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:18px;margin-top:24px}
.idea{display:block;background:var(--panel);border-radius:24px;overflow:hidden;color:var(--ink);text-decoration:none}
.idea img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover}
.idea div{padding:18px 22px 22px}
.idea h3{font-size:26px;font-weight:600;color:var(--green);margin-bottom:6px}
.idea p{margin:0 0 8px;color:var(--soft)}
.idea span{font-weight:600;color:var(--green)}
.idea:hover h3{text-decoration:underline}
.faq{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 24px;margin-top:24px}
.faq details{background:var(--panel);border-radius:18px;padding:4px 20px}
.faq summary{cursor:pointer;font-weight:600;padding:14px 0}
.faq details p{color:var(--soft);margin:0 0 16px}
@media(max-width:760px){.faq{grid-template-columns:minmax(0,1fr)}}
"""

PAGE_CSS = """
.hero{background:linear-gradient(var(--sky),var(--bg) 92%);padding-bottom:0}
.crumb{font-size:14px;color:var(--soft);margin-bottom:14px}
.crumb a{color:var(--soft)}
.hero h1{font-size:clamp(40px,5.8vw,70px);line-height:1;max-width:16em}
.hero h1 em{font-style:italic;color:var(--green)}
.lead{font-size:18px;color:var(--soft);max-width:40em;margin-top:16px}
.hero .facts{margin-top:18px}
.cta{margin-top:20px}
.why{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:18px;margin-top:28px}
.why div{background:var(--panel);border-radius:24px;padding:22px 24px}
.why h3{font-size:26px;font-weight:600;color:var(--green);margin-bottom:8px}
.why p{margin:0;color:var(--soft)}
.info{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:28px 56px;align-items:start}
.info .txt p{font-size:17px}
@media(max-width:800px){.info{grid-template-columns:minmax(0,1fr)}}
.gal{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.gal img{width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;border-radius:18px;display:block}
.faqb{background:var(--panel)}
.faqb .list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px 24px;margin-top:24px}
.faqb details{background:var(--bg);border-radius:18px;padding:4px 20px}
.faqb summary{cursor:pointer;font-weight:600;padding:14px 0}
.faqb details p{color:var(--soft);margin:0 0 16px}
@media(max-width:760px){.faqb .list{grid-template-columns:minmax(0,1fr)}}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Jost:wght@400;500;600&family=Noto+Sans+Devanagari:wght@400;500;600&family=Noto+Serif+Devanagari:wght@500;600&display=swap">')

BURGER = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'

ICO = {
 'wifi':'<path d="M2 9a15 15 0 0 1 22 0M5.5 12.5a10 10 0 0 1 15 0M9 16a5 5 0 0 1 8 0" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="13" cy="20" r="1.8" fill="currentColor"/>',
 'car':'<path d="M4 16l2-6h14l2 6v4H4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="8" cy="20" r="2" fill="currentColor"/><circle cx="18" cy="20" r="2" fill="currentColor"/>',
 'cook':'<rect x="4" y="6" width="18" height="16" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="11" r="2" fill="currentColor"/><circle cx="17" cy="11" r="2" fill="currentColor"/><path d="M8 17h10" stroke="currentColor" stroke-width="2"/>',
 'bed':'<path d="M3 20V8M3 15h20v5M23 15v-3a3 3 0 0 0-3-3h-8v6" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="7.5" cy="11.5" r="2" fill="currentColor"/>',
 'tv':'<rect x="3" y="5" width="20" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 22h8" stroke="currentColor" stroke-width="2"/>',
 'paw':'<circle cx="7" cy="10" r="2.2" fill="currentColor"/><circle cx="11" cy="6" r="2.2" fill="currentColor"/><circle cx="16" cy="6" r="2.2" fill="currentColor"/><circle cx="20" cy="10" r="2.2" fill="currentColor"/><path d="M13.5 12c-3 0-6 4-6 7 0 2 2 3 6 1.5 4 1.5 6 .5 6-1.5 0-3-3-7-6-7z" fill="currentColor"/>',
 'snow':'<path d="M13 3v20M4.3 8l17.4 10M4.3 18L21.7 8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 'dry':'<path d="M4 9a5 5 0 0 1 5-5h9v10H9a5 5 0 0 1-5-5zM13 14l-2 8h4l1-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
 'key':'<circle cx="8" cy="13" r="4.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12.5 13H23M19 13v4M22 13v3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 'towel':'<path d="M5 4h16v18H5z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M5 9h16M9 4v18" stroke="currentColor" stroke-width="2"/>',
 'baby':'<path d="M4 8h18v11H4zM4 13h18M8 8v11M13 8v11M18 8v11" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M4 22v-3M22 22v-3" stroke="currentColor" stroke-width="2"/>',
 'nosmoke':'<path d="M3 15h14v4H3zM19 15v4M22 15v4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 4l20 20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 'walk':'<circle cx="14" cy="4" r="2.2" fill="currentColor"/><path d="M13 8l-3 6 4 3v6M10 14l-3 8M13 8l4 4 4 1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
 'view':'<path d="M2 21l7-11 4 6 3-4 8 9z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="18" cy="6" r="2.5" fill="currentColor"/>',
}
EQ_ICONS = ['walk', 'wifi', 'cook', 'towel', 'tv', 'dry', 'snow', 'car', 'view', 'key', 'baby', 'paw', 'nosmoke']

ACT_ICO = [
 '<path d="M3 27l9-14 5 7 4-5 8 12z" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="21" cy="7" r="3" fill="none" stroke="currentColor" stroke-width="2"/>',
 '<path d="M6 28L26 4M12 26l2-6M20 16l4-2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><rect x="18" y="3" width="8" height="6" rx="1" transform="rotate(40 22 6)" fill="none" stroke="currentColor" stroke-width="2"/>',
 '<path d="M3 13l6-7 5 5 4-4 9 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M3 20c3 2 5 2 8 0s5-2 8 0 5 2 8 0M3 26c3 2 5 2 8 0s5-2 8 0 5 2 8 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 '<circle cx="8" cy="21" r="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="24" cy="21" r="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 21l5-9h7l4 9M13 12l3 9M18 8h4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
 '<path d="M3 18h26l-3 6H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M10 18l6-12M16 6l4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M3 28c3 1.5 5 1.5 8 0s5-1.5 8 0 5 1.5 8 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
 '<path d="M5 27l22-8M9 9a3 3 0 1 0 0-.1M10 13l6 4 4 6M10 13l-2 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
 '<path d="M4 12C8 4 24 4 28 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M4 12l12 10 12-10M10 10l6 12 6-12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="16" cy="25" r="2" fill="none" stroke="currentColor" stroke-width="2"/>',
 '<path d="M6 28V12l10-7 10 7v16M12 28v-9h8v9M3 14l13-9 13 9" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
]
HOUSE_ICO = '<svg viewBox="0 0 44 44" aria-hidden="true"><path d="M6 40V18L22 6l16 12v22M16 40V28h12v12M2 21L22 5l20 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def head(L, S, title, desc, canon, alts, image, extra_ld='', css=''):
    links = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="{DOMAIN}/{p}">' for l, p in alts.items())
    xdef = alts['fr']
    return f"""<!DOCTYPE html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{a(title)}</title>
<meta name="claude:search" content="Site vitrine de quatre appartements de location saisonnière à Lourdes, près du Sanctuaire. On y découvre chaque logement, une galerie de photos par appartement, les alentours, une carte, des actualités et des infos pratiques, avec contact direct pour réserver. Style élégant : fond crème, vert sauge profond, accents laiton, titres en serif, photos aux coins en arche. Disponible en 7 langues.">
<meta name="description" content="{a(desc)}">
<link rel="canonical" href="{DOMAIN}/{canon}">
{links}
<link rel="alternate" hreflang="x-default" href="{DOMAIN}/{xdef}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{LOCALE[L]}">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(desc)}">
<meta property="og:url" content="{DOMAIN}/{canon}">
<meta property="og:image" content="{DOMAIN}/photos/{image}.jpg">
{extra_ld}
{FONTS}
<style>{BASE_CSS}{css}</style>
</head>
<body>
"""


def nav(L, S, items, lang_opts, book_href):
    inline = ''.join(f'<a href="{h}">{t}</a>' for h, t in items)
    opts = ''.join(f'<option value="{p}"{" selected" if l == L else ""}>{NAMES[l]}</option>' for l, p in lang_opts.items())
    return f"""<header class="nav"><div class="wrap">
  <a class="logo" href="{HOME[L]}">{BRAND}</a>
  <nav class="inline" aria-label="Sections">{inline}</nav>
  <details class="menu" id="menu"><summary>{BURGER}<span>{S['ui']['menu']}</span></summary><nav aria-label="Sections">{inline}</nav></details>
  <select class="lang-sel" id="langSel" aria-label="{a(S['ui']['lang'])}" onchange="location.href=this.value">{opts}</select>
  <a class="btn book" href="{book_href}">{S['ui']['book']}</a>
</div></header>
"""


def footer(L, S, lang_links, extra=''):
    cur = ' aria-current="page"'
    langs = ''.join(f'<a href="{p}" hreflang="{l}" lang="{l}"{cur if l == L else ""}>{NAMES[l]}</a>' for l, p in lang_links.items())
    return f"""<footer class="band" style="padding-block:28px"><div class="wrap">
  <div><b>{BRAND}</b><br>{S['ui']['foot']} · {a(ADDRESS)}<div class="langs" aria-label="{a(S['ui']['lang'])}">{langs}</div></div>
  {extra}
  <div>{S['ui']['contact']} : <a href="mailto:{MAIL}">{MAIL}</a><br><a href="tel:{TEL}">{S['ui']['tel']}</a></div>
</div></footer>
"""


def book_band(S, h, p, id_='reserver'):
    return f"""<section class="band book-band" id="{id_}"><div class="wrap">
  <div><h2>{h}</h2><p>{p}</p></div>
  <div class="bookc"><a class="btn" href="{mailto(S['ui']['mail_subject'])}">{S['ui']['mail']}</a><a class="btn" href="tel:{TEL}">{S['ui']['tel']}</a></div>
</div></section>
"""


MENU_JS = "<script>{const m=document.getElementById('menu');m.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{m.open=false}));document.addEventListener('click',e=>{if(m.open&&!m.contains(e.target))m.open=false})}</script>"


def map_svg(S):
    m = S['map_svg']
    return f"""<svg viewBox="0 0 600 450" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{a(m['aria'])}">
      <rect width="600" height="450" fill="#ebe3d3"/>
      <path d="M0 450 L90 370 L170 420 L260 340 L340 410 L440 330 L520 400 L600 340 V450Z" fill="#cdd6c3"/>
      <path d="M400 450 L490 310 L580 450Z M130 450 L210 350 L290 450Z" fill="#b7c4aa"/>
      <path d="M470 150 L515 75 L560 150Z" fill="#a7b699"/><path d="M515 75 L560 150 L525 150Z" fill="#94a586"/>
      <path d="M0 190 C80 200 150 250 230 245 C320 240 360 190 430 200 C500 210 560 260 600 270" stroke="#9cc3d5" stroke-width="12" fill="none" stroke-linecap="round"/>
      <path d="M120 120 C200 130 260 160 330 150" stroke="#fff" stroke-width="7" fill="none"/>
      <path d="M330 150 C380 140 420 120 470 110" stroke="#fff" stroke-width="7" fill="none"/>
      <path d="M200 132 C230 175 240 210 255 238" stroke="#d6c7ae" stroke-width="3" fill="none" stroke-dasharray="7 6"/>
      <circle cx="255" cy="240" r="9" fill="#5f594f"/><text x="150" y="285">{m['sanct']}</text>
      <circle cx="420" cy="60" r="8" fill="#5f594f"/><text x="434" y="64">{m['gare']}</text>
      <rect x="380" y="170" width="22" height="18" fill="#5f594f"/><text x="410" y="188">{m['chateau']}</text>
      <text x="480" y="66" dy="70">{m['jer']}</text>
      <text x="215" y="190" style="font-size:13px">{m['walk']}</text>
      <g transform="translate(200 132)">
        <circle r="34" fill="#a8803c" opacity=".2"/>
        <path d="M0 0 C-14 -18 -20 -28 -20 -38 A20 20 0 0 1 20 -38 C20 -28 14 -18 0 0Z" fill="#a8803c"/>
        <circle cy="-38" r="8" fill="#fbf8f2"/>
      </g>
      <text x="40" y="80" style="font-weight:600;font-size:16px">{m['house']}</text>
      <text x="40" y="100" style="font-size:13px">2 route de Pau</text>
    </svg>"""


# ---------------------------------------------------------------- accueil
def home(L):
    S = T[L]; U = S['ui']
    nav_items = [('#appartements', U['n_apts']), ('#photos', U['n_photos']), ('#alentours', U['n_around']), ('#activites', U['n_acts']),
                 ('#carte', U['n_map']), ('#sejours', U['n_ideas']), ('#actualites', U['n_news']), ('#infos', U['n_info']), ('#questions', U['n_faq'])]
    imgs = [f'{DOMAIN}/photos/{x}.jpg' for x in ('maison', HERO, ARCH, 'a4-12', 'a1-08')]
    ld = {
      '@context': 'https://schema.org', '@type': 'VacationRental', 'name': BRAND, 'telephone': '+33 6 15 53 51 99', 'email': MAIL,
      'description': S['ld_desc'], 'image': imgs, 'url': f'{DOMAIN}/{"" if L == "fr" else HOME[L]}',
      'address': {'@type': 'PostalAddress', 'streetAddress': '2 route de Pau', 'addressLocality': 'Lourdes', 'postalCode': '65100',
                  'addressRegion': 'Hautes-Pyrénées', 'addressCountry': 'FR'},
      'checkinTime': '17:00', 'checkoutTime': '10:00',
      'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': 4.88, 'bestRating': 5, 'reviewCount': 317},
      'containsPlace': [{'@type': 'Accommodation', 'name': ap['name'], 'additionalType': 'EntirePlace',
                         'occupancy': {'@type': 'QuantitativeValue', 'maxValue': ap['guests']},
                         'numberOfBedrooms': ap['rooms']} for ap in S['apts']],
    }
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
              'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in S['faq']]}
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (ld, faq_ld))
    canon = '' if L == 'fr' else HOME[L]
    alts = {l: ('' if l == 'fr' else HOME[l]) for l in LANGS}
    out = head(L, S, S['title'], S['desc'], canon, alts, 'maison', lds, HOME_CSS)
    out += nav(L, S, nav_items, HOME, '#reserver')

    facts = ''.join(f'<li><b>{v}</b><span>{t}</span></li>' for v, t in S['facts'])
    out += f"""
<section class="band hero" id="haut">
  <div class="wrap"><div class="top">
    <div class="intro"><h1>{S['h1']}</h1><p class="lead">{S['lead']}</p>
      <ul class="facts">{facts}</ul>
      <div class="cta"><a class="btn book" href="#reserver">{S['cta']}</a><small>{S['cta_small']}</small></div></div>
    <figure class="house"><img src="photos/maison.jpg" alt="{a(S['house_alt'])}" width="1102" height="1427" fetchpriority="high"><figcaption>{S['house_cap']}</figcaption></figure>
  </div></div>
  <img class="scene" src="photos/{HERO}.jpg" alt="{a(S['hero_alt'])}" width="1024" height="768">
  <div class="scene-cap"><span>{S['hero_cap']}</span></div>
</section>
"""
    # Les appartements
    cards = ''
    for ap, info in zip(APTS, S['apts']):
        spec = ''.join(f'<li>{x}</li>' for x in info['spec'])
        subj = f"{U['mail_subject']} – {info['name']}"
        cards += f"""<article class="apt" id="appart{ap['id']}">
    <img src="photos/{ap['cover']}.jpg" alt="{a(info['name'])}" loading="lazy" width="1024" height="768">
    <div class="in"><p class="num">{U['apt']} {ap['id']}</p><h3>{info['name']}</h3>
      <ul class="spec">{spec}</ul><p>{info['text']}</p>
      <p class="note"><b>★ {ap['rating'] if L == 'fr' else ap['rating'].replace(',', '.')}</b> · {ap['reviews']} {U['reviews']}{(' · ' + info['badge']) if info.get('badge') else ''}</p>
      <div class="acts2"><button class="btn2" type="button" data-show="{ap['id']}">{U['see_photos']}</button><a class="btn book" href="{mailto(subj)}">{U['ask']}</a></div></div>
  </article>"""
    eq = ''.join(f'<li><svg viewBox="0 0 26 26" aria-hidden="true">{ICO[i]}</svg>{t}</li>' for i, t in zip(EQ_ICONS, S['eq']))
    paras = ''.join(f'<p>{p}</p>' for p in S['apts_p'])
    out += f"""
<section class="band" id="appartements"><div class="wrap">
  <div class="flat">
    <div class="txt"><h2>{S['h2_apts']}</h2><div style="margin-top:18px">{paras}</div>
      <img class="arch" src="photos/{ARCH}.jpg" alt="{a(S['arch_alt'])}" loading="lazy"></div>
    <div class="box"><h3>{U['eq']}</h3><ul class="eq">{eq}</ul></div>
  </div>
  <div class="apts">{cards}</div>
  <div class="whole">{HOUSE_ICO}<div><h3>{S['whole_h']}</h3><p>{S['whole_p']}</p></div><a class="btn" href="{mailto(S['whole_subject'])}">{U['ask']}</a></div>
</div></section>
"""
    # Photos
    filt = f'<button type="button" data-f="0" aria-pressed="true">{U["all"]}</button>' + ''.join(
        f'<button type="button" data-f="{ap["id"]}" aria-pressed="false">{info["short"]}</button>' for ap, info in zip(APTS, S['apts']))
    out += f"""
<section class="band photos" id="photos"><div class="wrap">
  <div class="head"><h2>{S['h2_photos']}</h2>
    <div class="ctrl"><button id="prev" aria-label="{a(U['prev'])}">‹</button><button id="next" aria-label="{a(U['next'])}">›</button></div></div>
  <div class="filt" role="group" aria-label="{a(S['h2_photos'])}">{filt}</div>
  <div class="strip" id="strip" tabindex="0" aria-label="{a(U['gallery'])}"></div>
  <dialog class="lb" id="lb" aria-label="{a(U['zoomed'])}"><img id="lbImg" alt="">
    <div class="bar"><p id="lbCap"></p><button id="lbPrev" aria-label="{a(U['prev'])}">‹</button><button id="lbNext" aria-label="{a(U['next'])}">›</button><button id="lbClose" aria-label="{a(U['close'])}">×</button></div></dialog>
</div></section>
"""
    stops = ''.join(f'<li><b>{n}</b><span class="t">{t}</span><span class="d">{d}</span></li>' for n, t, d in S['stops'])
    out += f"""
<section class="band" id="alentours"><div class="wrap around">
  <div><h2>{S['h2_around']}</h2>{''.join(f'<p style="font-size:17px;margin-top:18px">{p}</p>' if i == 0 else f'<p style="font-size:17px">{p}</p>' for i, p in enumerate(S['around_p']))}
    <p class="sample">{S['around_note']}</p></div>
  <ol class="stops">{stops}</ol>
</div></section>
"""
    acts = ''.join(f'<div class="act"><svg viewBox="0 0 32 32" aria-hidden="true">{ACT_ICO[i]}</svg><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(S['acts']))
    out += f"""
<section class="band outdoor" id="activites"><div class="wrap">
  <h2>{S['h2_acts']}</h2><p class="intro">{S['acts_intro']}</p>
  <div class="actsg">{acts}</div>
  <p class="sample" style="margin-top:16px">{S['acts_note']}</p>
</div></section>
"""
    out += f"""
<section class="band" id="carte"><div class="wrap mapw">
  <div class="mtxt"><h2>{U['n_map']}</h2><p style="margin-top:18px">{S['map_p']}</p>
    <p class="addr"><b>2 route de Pau</b><br>65100 Lourdes</p>
    <div class="mbtn"><a class="btn" href="https://www.google.com/maps/search/?api=1&amp;query={ADDR_Q}" rel="noopener" target="_blank">{U['gmaps']}</a>
      <a class="btn2" href="https://www.google.com/maps/dir/?api=1&amp;destination={ADDR_Q}" rel="noopener" target="_blank">{U['route']}</a></div></div>
  <div class="mapbox" id="mapbox" data-title="{a(S['map_svg']['aria'])}">{map_svg(S)}</div>
</div></section>
"""
    out += f"""
<section class="band news" id="actualites"><div class="wrap">
  <h2>{S['h2_news']}</h2><p class="intro">{S['news_intro']}</p>
  <div class="cards" id="news"></div>
  <div class="more" id="moreWrap" hidden><button class="btn2" id="more">{U['older']}</button></div>
</div></section>
"""
    info = ''.join(f'<div class="box"><h3>{h}</h3><p>{p}</p></div>' for h, p in S['info'])
    out += f"""
<section class="band" id="infos"><div class="wrap">
  <h2 style="margin-bottom:20px">{U['n_info']}</h2><div class="info">{info}</div>
</div></section>
"""
    ideas = ''.join(f'<a class="idea" href="{SLUGS[k][L]}"><img src="photos/{THEMES[k]["photo"]}.jpg" alt="" loading="lazy"><div><h3>{S["themes"][k]["menu"]}</h3><p>{S["themes"][k]["card"]}</p><span>{U["discover"]} →</span></div></a>' for k in THEMES)
    out += f"""
<section class="band" id="sejours" style="padding-top:0"><div class="wrap">
  <h2>{U['n_ideas']}</h2><div class="ideas">{ideas}</div>
</div></section>
"""
    faq = ''.join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q, r in S['faq'])
    out += f"""
<section class="band" id="questions" style="padding-top:0"><div class="wrap">
  <h2>{U['faq']}</h2><div class="faq">{faq}</div>
</div></section>
"""
    out += book_band(S, S['book_h'], S['book_p'])
    out += footer(L, S, HOME)

    photos = [[ap['id'], f, S['apts'][ap['id'] - 1]['short'] + ' · ' + S['cap'][t], 1 if f in PORTRAIT else 0] for ap in APTS for f, t in ap['photos']]
    out += f"""<script>
{{
  const RESERVATION = {json.dumps(RESERVATION)};
  if (RESERVATION) for (const x of document.querySelectorAll('a.book')) {{ x.href = RESERVATION; x.target = '_blank'; x.rel = 'noopener'; }}
  const PH = {json.dumps(photos, ensure_ascii=False)};
  let list = PH, cur = 0;
  const strip = document.getElementById('strip');
  const draw = () => {{ strip.innerHTML = list.map(([, f, t, v], i) => `<figure class="ph"><button data-i="${{i}}" aria-label="${{t}}"><img src="photos/${{f}}.jpg" alt="${{t}}" loading="lazy" width="1024" height="768"${{v ? ' class="v"' : ''}}></button><figcaption>${{t}}</figcaption></figure>`).join(''); strip.scrollLeft = 0; }};
  const filt = id => {{ list = id ? PH.filter(p => p[0] === id) : PH; document.querySelectorAll('.filt button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.f === id))); draw(); }};
  document.querySelectorAll('.filt button').forEach(b => b.addEventListener('click', () => filt(+b.dataset.f)));
  document.querySelectorAll('[data-show]').forEach(b => b.addEventListener('click', () => {{ filt(+b.dataset.show); document.getElementById('photos').scrollIntoView({{behavior: 'smooth'}}); }}));
  draw();
  const lb = document.getElementById('lb'), lbImg = document.getElementById('lbImg'), lbCap = document.getElementById('lbCap');
  const show = i => {{ cur = (i + list.length) % list.length; lbImg.src = `photos/${{list[cur][1]}}.jpg`; lbImg.alt = list[cur][2]; lbCap.textContent = `${{list[cur][2]}} · ${{cur + 1}}/${{list.length}}`; }};
  strip.addEventListener('click', e => {{ const b = e.target.closest('button[data-i]'); if (!b) return; show(+b.dataset.i); try {{ lb.showModal(); }} catch (_) {{ lb.setAttribute('open', ''); }} }});
  document.getElementById('lbPrev').addEventListener('click', () => show(cur - 1));
  document.getElementById('lbNext').addEventListener('click', () => show(cur + 1));
  document.getElementById('lbClose').addEventListener('click', () => lb.close());
  lb.addEventListener('click', e => {{ if (e.target === lb) lb.close(); }});
  lb.addEventListener('keydown', e => {{ if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); }});
  const step = d => {{ const f = strip.querySelector('.ph'); strip.scrollBy({{ left: d * (f ? f.offsetWidth + 16 : 300), behavior: 'smooth' }}); }};
  document.getElementById('prev').addEventListener('click', () => step(-1));
  document.getElementById('next').addEventListener('click', () => step(1));
  strip.addEventListener('keydown', e => {{ if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); }});
  const mb = document.getElementById('mapbox');
  if (/^https?:$/.test(location.protocol) && !/claude/i.test(location.hostname)) {{
    const f = document.createElement('iframe');
    f.src = 'https://www.google.com/maps?q={ADDR_Q}&output=embed';
    f.title = mb.dataset.title; f.loading = 'lazy'; f.referrerPolicy = 'no-referrer-when-downgrade'; mb.appendChild(f);
  }}
  const menu = document.getElementById('menu');
  menu.querySelectorAll('a').forEach(x => x.addEventListener('click', () => {{ menu.open = false; }}));
  document.addEventListener('click', e => {{ if (menu.open && !menu.contains(e.target)) menu.open = false; }});
  const L = {json.dumps(L)};
  const TX = {json.dumps(S['news_ui'], ensure_ascii=False)};
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));
  const newsEl = document.getElementById('news');
  let all = [], shown = 4;
  const fmt = d => {{ const [y, m, dd] = String(d).split('-').map(Number); try {{ return new Date(y, m - 1, dd).toLocaleDateString(TX.loc, {{day: 'numeric', month: 'long', year: 'numeric'}}); }} catch (_) {{ return esc(d); }} }};
  const safe = u => /^https?:\\/\\//.test(u) ? esc(u) : '#';
  const card = x => {{ const t = x[L] || x.en || x.fr || {{}};
    return `<article class="card"><p class="meta">${{esc(fmt(x.date))}} · ${{esc(x.place)}}</p><h3>${{esc(t.title)}}</h3><p class="sum">${{esc(t.summary)}}</p><details><summary>${{TX.read}}</summary>${{(t.body || []).map(p => `<p>${{esc(p)}}</p>`).join('')}}${{(x.sources || []).length ? `<p class="src">${{TX.src}} : ${{x.sources.map(s => `<a href="${{safe(s.url)}}" rel="noopener">${{esc(s.label)}}</a>`).join(' · ')}}</p>` : ''}}</details></article>`; }};
  const renderNews = () => {{ newsEl.innerHTML = all.length ? all.slice(0, shown).map(card).join('') : `<p>${{TX.empty}}</p>`; document.getElementById('moreWrap').hidden = all.length <= shown; }};
  document.getElementById('more').addEventListener('click', () => {{ shown += 4; renderNews(); }});
  fetch('news.json', {{cache: 'no-cache'}}).then(r => r.json()).then(d => {{ all = (d.articles || []).slice().sort((p, q) => String(q.date).localeCompare(String(p.date))); renderNews(); }}).catch(() => {{ newsEl.innerHTML = `<p>${{TX.empty}}</p>`; }});
}}
</script>
</body>
</html>
"""
    return out


# ---------------------------------------------------------------- pages dédiées
def page(L, k):
    S = T[L]; U = S['ui']; P = S['themes'][k]; th = THEMES[k]
    alts = SLUGS[k]
    crumb_ld = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': U['home'], 'item': f'{DOMAIN}/{"" if L == "fr" else HOME[L]}'},
        {'@type': 'ListItem', 'position': 2, 'name': P['menu'], 'item': f'{DOMAIN}/{alts[L]}'}]}
    faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage',
              'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': r}} for q, r in P['faq']]}
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (faq_ld, crumb_ld))
    out = head(L, S, P['title'], P['desc'], alts[L], alts, th['photo'], lds, PAGE_CSS)
    h = HOME[L]
    items = [(f'{h}#appartements', U['n_apts']), (f'{h}#photos', U['n_photos']), (f'{h}#activites', U['n_acts']), (f'{h}#carte', U['n_map']),
             (f'{h}#sejours', U['n_ideas']), (f'{h}#actualites', U['n_news']), (f'{h}#infos', U['n_info'])]
    out += nav(L, S, items, alts, '#contact')
    facts = ''.join(f'<li><b>{v}</b><span>{t}</span></li>' for v, t in S['facts'][:4])
    why = ''.join(f'<div><h3>{t}</h3><p>{d}</p></div>' for t, d in P['why'])
    info = ''.join(f'<p>{p}</p>' for p in P['info'])
    gal = ''.join(f'<img src="photos/{g}.jpg" alt="{a(U["gallery"])}" loading="lazy" width="1024" height="768">' for g in th['gallery'])
    faq = ''.join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q, r in P['faq'])
    out += f"""
<section class="band hero">
  <div class="wrap">
    <p class="crumb"><a href="{h}">{U['home']}</a> › {P['menu']}</p>
    <h1>{P['h1']}</h1><p class="lead">{P['lead']}</p>
    <ul class="facts">{facts}</ul>
    <div class="cta"><a class="btn" href="#contact">{U['ask']}</a></div>
  </div>
  <img class="scene" src="photos/{th['photo']}.jpg" alt="{a(P['menu'] + ' – ' + BRAND)}" width="1024" height="768">
</section>

<section class="band"><div class="wrap"><h2>{P['why_h']}</h2><div class="why">{why}</div></div></section>

<section class="band" style="padding-top:0"><div class="wrap info">
  <div class="txt"><h2>{P['info_h']}</h2><div style="margin-top:18px">{info}</div><a class="btn2" href="{h}#appartements">{U['see_apts']}</a></div>
  <div class="gal">{gal}</div>
</div></section>

<section class="band faqb"><div class="wrap"><h2>{U['faq']}</h2><div class="list">{faq}</div></div></section>
"""
    out += book_band(S, U['contact_h'], S['book_p'], 'contact')
    others = ''.join(f'<li><a href="{SLUGS[o][L]}">{S["themes"][o]["menu"]}</a></li>' for o in THEMES if o != k)
    extra = f'<div>{U["n_ideas"]}<ul>{others}<li><a href="{h}">{U["home"]}</a></li></ul></div>'
    out += footer(L, S, alts, extra)
    out += MENU_JS + '\n</body>\n</html>\n'
    return out


def sitemap():
    groups = [{l: ('' if l == 'fr' else HOME[l]) for l in LANGS}] + [SLUGS[k] for k in THEMES]
    o = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for g in groups:
        for l, p in g.items():
            o.append(f'  <url><loc>{DOMAIN}/{p}</loc><changefreq>weekly</changefreq>')
            o += [f'    <xhtml:link rel="alternate" hreflang="{l2}" href="{DOMAIN}/{p2}"/>' for l2, p2 in g.items()]
            o.append('  </url>')
    o.append('</urlset>')
    return '\n'.join(o) + '\n'


if __name__ == '__main__':
    n = 0
    for L in LANGS:
        open(os.path.join(OUT, HOME[L]), 'w', encoding='utf-8').write(home(L)); n += 1
        for k in THEMES:
            open(os.path.join(OUT, SLUGS[k][L]), 'w', encoding='utf-8').write(page(L, k)); n += 1
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sitemap())
    open(os.path.join(OUT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    print(n, 'pages générées dans', OUT)
