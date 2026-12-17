#!/usr/bin/env python3
"""Static site generator for momoves.com.au.
python3 build.py prod     -> dist/      clean URLs (/slug), for real hosting
python3 build.py preview  -> preview/   slug.html links, for the private preview
"""
import json, os, shutil, sys, html
from scenes import truck_loading, ute_delivery, packing
from content import BIZ, ICONS, SERVICES, SUBURBS as OLD, MORE, REGIONS, OLD_REGION, REVIEWS, PHOTOS, GALLERY
from PIL import Image
import math, re as _re
REG = {k: (n, t) for k, n, t in REGIONS}
def _slug(n): return _re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
SUBS = [dict(slug=s[0], name=s[1], pc=s[2], council=s[3], lat=s[4], lon=s[5], intro=s[7], tip=s[8], region=OLD_REGION[s[0]], old=True) for s in OLD]
for n, pc, c, r, la, lo, note in MORE:
    SUBS.append(dict(slug=_slug(n), name=n, pc=pc, council=c, lat=la, lon=lo, region=r, old=False,
        intro=f"Looking for removalists in {n}? {note} Mo Moves handles house moves, apartments, offices and furniture deliveries in {n} and right across Adelaide's {REG[r][0].lower()}.",
        tip=REG[r][1]))
def km(a, b):
    return math.hypot((a["lat"] - b["lat"]) * 111, (a["lon"] - b["lon"]) * 91.3)
BASE = SUBS[0]
for s in SUBS:
    s["near"] = sorted((x for x in SUBS if x is not s), key=lambda x: km(s, x))[:8]
    s["km"] = round(km(s, BASE))
SUBURBS = SUBS

MODE = sys.argv[1] if len(sys.argv) > 1 else "prod"
OUT = "dist" if MODE == "prod" else "preview"
SITE = BIZ["site"]
E = html.escape


def L(slug=""):
    if MODE == "prod":
        return "/" + slug
    return (slug or "index") + ".html"


def SL(s):
    return L("removalists-" + s["slug"])


def grouped(pc=False, cls="chip", ids=True, prefix="removalists-"):
    out = []
    for k, n, _ in REGIONS:
        items = sorted((s for s in SUBURBS if s["region"] == k), key=lambda s: s["name"])
        chips = "".join(f'<a class="{cls}" data-s="{s["slug"]}" href="{L(prefix + s["slug"])}">{E(s["name"])}{f" <small>{s[chr(112)+chr(99)]}</small>" if pc else ""}</a>' for s in items)
        out.append(f'<div class="rgroup" id="{"area-" + k if ids else ""}"><h3>{E(n)} <small>{len(items)}</small></h3><div class="chiplist">{chips}</div></div>')
    return "".join(out)


def A(path):  # asset path
    return ("/" if MODE == "prod" else "") + path


PHOTO_SIZES = {}


def make_photos():
    os.makedirs(os.path.join(OUT, "images"), exist_ok=True)
    for src, _ in set(PHOTOS.values()):
        im = Image.open(os.path.join("photos", src)).convert("RGB")
        stem = os.path.splitext(src)[0]
        for w in (640, 960, 1200):
            r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im
            r.save(os.path.join(OUT, "images", f"{stem}-{w}.webp"), "WEBP", quality=68, method=6)
        PHOTO_SIZES[src] = im.size
        tw, th = (im.width, round(im.width / 1.905)) if im.width / im.height < 1.905 else (round(im.height * 1.905), im.height)
        top = max(0, round((im.height - th) * .45))
        im.crop(((im.width - tw) // 2, top, (im.width - tw) // 2 + tw, top + th)).resize((1200, 630), Image.LANCZOS).save(os.path.join(OUT, "images", f"{stem}-og.jpg"), "JPEG", quality=82, optimize=True, progressive=True)


def img_url(key, kind="1200.webp"):
    stem = os.path.splitext(PHOTOS[key][0])[0]
    return f"{SITE}/images/{stem}-{kind}"


def photo(key, fallback, cls="photo", eager=False, sizes="(max-width: 1020px) 100vw, 50vw"):
    if key not in PHOTOS:
        return fallback()
    src, alt = PHOTOS[key]
    stem = os.path.splitext(src)[0]
    w, h = PHOTO_SIZES[src]
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img class="{cls}" src="{A("images/" + stem + "-1200.webp")}" srcset="{A("images/" + stem + "-640.webp")} 640w, {A("images/" + stem + "-960.webp")} 960w, {A("images/" + stem + "-1200.webp")} 1200w" '
            f'sizes="{sizes}" width="{w}" height="{h}" alt="{E(alt)}" {load}>')


def icon(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


TEL = f'tel:{BIZ["phone"]}'
QUOTE = "https://app.momoves.com.au/quote"
ADDR = f'{BIZ["street"]}, {BIZ["suburb"]} {BIZ["state"]} {BIZ["postcode"]}'

CSS = open("site.css").read()

# ---------- structured data ----------
def org_ld():
    return {
        "@context": "https://schema.org",
        "@type": "MovingCompany",
        "@id": SITE + "/#business",
        "name": BIZ["name"],
        "alternateName": [BIZ["legal"], "Mo Moves Adelaide", "Mo Moves Removalists"],
        "url": SITE + "/",
        "logo": {"@type": "ImageObject", "url": SITE + "/logo.png", "width": 192, "height": 192},
        "image": [img_url(k) for k in ("hero", "fleet_truck", "office-relocation-adelaide", "packing-services-adelaide")],
        "description": "Mo Moves is a removalist company in Adelaide, South Australia, offering house moves, office relocation, packing, furniture pickup and delivery, end of lease moves, furniture assembly and junk removal across metropolitan Adelaide since 2020.",
        "hasMap": "https://www.google.com/maps/search/?api=1&query=Mo+Moves+Windsor+Gardens+SA",
        "contactPoint": {"@type": "ContactPoint", "telephone": BIZ["phone"], "email": BIZ["email"], "contactType": "customer service", "areaServed": "AU-SA", "availableLanguage": "English"},
        "knowsAbout": ["House removals", "Office relocation", "Packing services", "Furniture delivery", "End of lease moving", "Furniture assembly", "Junk removal", "Rubbish removal", "Adelaide suburbs"],
        "potentialAction": {"@type": "ReserveAction", "target": "https://app.momoves.com.au/quote", "name": "Get a free moving quote"},
        "telephone": BIZ["phone"],
        "email": BIZ["email"],
        "slogan": "We Move It. No Worries",
        "foundingDate": BIZ["founded"],
        "priceRange": "$$",
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["suburb"],
                    "addressRegion": BIZ["state"], "postalCode": BIZ["postcode"], "addressCountry": "AU"},
        "geo": {"@type": "GeoCoordinates", "latitude": BIZ["lat"], "longitude": BIZ["lon"]},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "08:00", "closes": "21:00"}],
        "areaServed": [{"@type": "City", "name": "Adelaide"}] + [{"@type": "Place", "name": s["name"] + " SA " + s["pc"]} for s in SUBURBS],
        "sameAs": [BIZ["facebook"]],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Removalist services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["title"], "url": SITE + "/" + s["slug"]}} for s in SERVICES]},
    }


def website_ld():
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Mo Moves",
            "alternateName": "Mo Moves Removalists Adelaide", "inLanguage": "en-AU", "publisher": {"@id": SITE + "/#business"}}


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + s} for i, (n, s) in enumerate(items)]}


def faq_ld(faqs):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]}


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"

# ---------- chrome ----------
def nav():
    svc = "".join(f'<a href="{L(s["slug"])}">{icon(s["icon"])}{E(s["short"])}</a>' for s in SERVICES)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{L()}" aria-label="Mo Moves home"><img src="{A('logo.webp')}" width="56" height="56" alt="Mo Moves Removalists and Movers logo"><span>Mo Moves<small>Removalists Adelaide</small></span></a>
<button class="burger" id="burger" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span><span></span></button>
<nav id="menu" class="menu" aria-label="Main">
<div class="dd"><a href="{L('removalists-services-adelaide')}">Services</a><div class="ddp">{svc}</div></div>
<a href="{L('removalists-adelaide-suburbs')}">Areas</a>
<a href="{L('about-mo-moves-adelaide-removalists')}">About</a>
<a href="{L('contact-adelaide-removalists')}">Contact</a>
<a class="btn ghost" href="{TEL}">{icon("phone")}{BIZ["phone_display"]}</a>
<a class="btn" href="{QUOTE}">Free quote</a>
</nav></div></header>'''


def footer():
    svc = "".join(f'<li><a href="{L(s["slug"])}">{E(s["short"])}</a></li>' for s in SERVICES)
    sub = "".join(f'<div><h4>{E(n)}</h4><p>' + " · ".join(f'<a href="{SL(s)}">{E(s["name"])}</a>' for s in sorted((s for s in SUBURBS if s["region"] == k), key=lambda s: s["name"])) + '</p></div>' for k, n, _ in REGIONS)
    return f'''<footer class="foot"><div class="wrap fgrid">
<div><a class="brand" href="{L()}"><img src="{A('logo.webp')}" width="72" height="72" alt="Mo Moves logo" loading="lazy"></a>
<p>Professional removalists and movers in Adelaide since {BIZ["founded"]}. We move it. No worries.</p>
<p>{icon("pin")}{E(ADDR)}<br>{icon("clock")}{BIZ["hours"]}<br>{icon("phone")}<a href="{TEL}">{BIZ["phone_display"]}</a><br>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></p>
<p><a href="{BIZ["facebook"]}" rel="noopener" target="_blank">Facebook</a></p></div>
<div><h3>Services</h3><ul>{svc}<li><a href="{L('removalists-services-adelaide')}">All services</a></li></ul></div>
<div class="fsub"><h3>Removalists by suburb</h3><div class="fregs">{sub}</div></div>
</div><div class="wrap legal"><span>&copy; <span id="yr">2026</span> Mo Moves. Fully licensed and insured removalists, Adelaide SA.</span><span><a href="{L('about-mo-moves-adelaide-removalists')}">About</a> · <a href="{L('contact-adelaide-removalists')}">Contact</a> · <a href="{A('sitemap.xml')}">Sitemap</a></span></div></footer>
<div class="mbar"><a href="{TEL}">{icon("phone")}Call now</a><a href="{QUOTE}" class="hot">Free quote</a></div>'''


HOT = open("hot.js").read() if MODE == "preview" else ""


def page(slug, title, desc, body, lds=(), search="", img="fleet_truck", lcp=False, name=None):
    canon = SITE + "/" + slug
    og = img_url(img, "og.jpg") if img in PHOTOS else SITE + "/og.png"
    ogalt = PHOTOS[img][1] if img in PHOTOS else "Mo Moves removalists Adelaide"
    pre = ""
    if lcp and img in PHOTOS:
        stem = os.path.splitext(PHOTOS[img][0])[0]
        pre = f'<link rel="preload" as="image" imagesrcset="{A("images/" + stem + "-640.webp")} 640w, {A("images/" + stem + "-960.webp")} 960w, {A("images/" + stem + "-1200.webp")} 1200w" imagesizes="(max-width: 1020px) 100vw, 50vw" fetchpriority="high">'
    webpage = {"@context": "https://schema.org", "@type": "WebPage", "@id": canon + "#webpage", "url": canon, "name": title, "description": desc,
               "inLanguage": "en-AU", "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#business"},
               "dateModified": "2026-12-17"}
    if img in PHOTOS:
        webpage["primaryImageOfPage"] = {"@type": "ImageObject", "url": img_url(img), "caption": PHOTOS[img][1]}
    lds = [webpage] + list(lds)
    return f'''<!DOCTYPE html>
<html lang="en-AU"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
{f'<meta name="claude:search" content="{E(search)}">' if MODE == "preview" and search else ""}
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0b4fa8">
<meta property="og:type" content="website"><meta property="og:site_name" content="Mo Moves">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{E(ogalt)}"><meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(title)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{og}">
<meta name="geo.region" content="AU-SA"><meta name="geo.placename" content="Adelaide">
<link rel="icon" href="{A('favicon.png')}" type="image/png"><link rel="apple-touch-icon" href="{A('apple-touch-icon.png')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{pre}
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,700;1,800&family=Barlow:wght@400;600;700&display=swap" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,700;1,800&family=Barlow:wght@400;600;700&display=swap"></noscript>
<style>{CSS}</style>
{''.join(ld(x) for x in lds)}
</head><body>
{nav()}
<main id="main">{body}</main>
{footer()}
<script src="{A('main.js')}" defer></script>
{HOT}
</body></html>'''

# ---------- shared blocks ----------
def crumbs(items):
    parts = [f'<a href="{L()}">Home</a>']
    for i, (n, s) in enumerate(items):
        parts.append(f'<span aria-current="page">{E(n)}</span>' if i == len(items) - 1 else f'<a href="{L(s)}">{E(n)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"


def trust():
    items = [("truck", '<b><span class="count" data-n="1000">1,000</span>+</b>', "successful moves"),
             ("star", "<b>5.0 stars</b>", "on Google reviews"),
             ("clock", "<b>7 days</b>", "8am to 9pm"),
             ("shield", "<b>Licensed</b>", "and fully insured")]
    return '<ul class="trust">' + "".join(f'<li>{icon(i)}<span>{a}<small>{b}</small></span></li>' for i, a, b in items) + "</ul>"


def service_cards(exclude=None):
    return '<div class="cards">' + "".join(
        f'<a class="card" href="{L(s["slug"])}">{icon(s["icon"], "ic big")}<h3>{E(s["short"])}</h3><p>{E(s["blurb"])}</p><span class="more">Learn more</span></a>'
        for s in SERVICES if s["slug"] != exclude) + "</div>"


def faq_block(faqs, heading="Frequently asked questions"):
    return f'<section class="band"><div class="wrap narrow"><h2>{E(heading)}</h2><div class="faq">' + "".join(
        f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in faqs) + "</div></div></section>"


def reviews(tag=""):
    rs = sorted(REVIEWS, key=lambda r: r[2] != tag) if tag else REVIEWS
    stars = '<span class="stars" role="img" aria-label="5 out of 5 stars">' + "".join(icon("star", "st") for _ in range(5)) + "</span>"
    cards = "".join(f'<figure class="rev">{stars}<blockquote>{E(t)}</blockquote><figcaption><b>{E(n)}</b>Google review</figcaption></figure>' for n, t, _ in rs)
    return f'''<section class="band revs"><div class="wrap"><div class="rhead"><div><h2>What our customers say</h2><p>{stars} <b>5.0 stars</b> from real Google reviews</p></div>
<div class="rnav"><button type="button" class="rbtn" data-d="-1" aria-label="Previous reviews">&larr;</button><button type="button" class="rbtn" data-d="1" aria-label="Next reviews">&rarr;</button></div></div>
<div class="rtrack" tabindex="0" aria-label="Customer reviews">{cards}</div></div></section>'''


def gallery(heading="On the job with Mo Moves"):
    caps = {"fleet_truck": "Loading the truck", "furniture-assembly-adelaide": "Rebuilding furniture", "office-relocation-adelaide": "Office moves",
            "packing-services-adelaide": "Packing", "fleet_ute": "Ute deliveries", "junk-removal-adelaide": "Junk removal", "hero": "Moving day"}
    items = "".join(f'<figure>{photo(k, lambda: "", "photo", sizes="(max-width: 640px) 100vw, 33vw")}<figcaption>{caps.get(k, "")}</figcaption></figure>' for k in GALLERY if k in PHOTOS)
    return f'<section class="band gal"><div class="wrap"><div class="head"><h2>{E(heading)}</h2><p>Careful wrapping, strong straps and a friendly crew on every job.</p></div><div class="gallery">{items}</div></div></section>'


def facts():
    rows = [("Business", "Mo Moves, removalists and movers"), ("Based in", ADDR), ("Phone", BIZ["phone_display"]), ("Hours", "Monday to Sunday, 8am to 9pm"),
            ("Since", BIZ["founded"]), ("Moves completed", "More than 1,000"), ("Services", "House moves, office relocation, packing, furniture pickup and delivery, end of lease moves, furniture assembly, junk removal"),
            ("Areas", f"All of metropolitan Adelaide, {len(SUBURBS)} suburbs listed"), ("Google rating", "5.0 stars"), ("Insurance", "Fully licensed and insured")]
    return '<section class="band tint"><div class="wrap narrow"><h2>Mo Moves at a glance</h2><dl class="facts2">' + "".join(f"<div><dt>{a}</dt><dd>{E(b)}</dd></div>" for a, b in rows) + "</dl></div></section>"


def why():
    pts = [("clock", "Reliable and on time", "We turn up when we say we will, ready to work."),
           ("dollar", "Best price guarantee", "Clear, honest quotes with no hidden charges."),
           ("house", "Homes and businesses", "Experienced with residential and commercial moves."),
           ("truck", "1,000+ successful moves", "Thousands of items moved safely across Adelaide."),
           ("pin", "Local Adelaide specialists", "Based in Windsor Gardens. We know the streets."),
           ("shield", "Licensed and insured", "Your belongings are protected from door to door.")]
    return '<div class="why">' + "".join(f'<div>{icon(i, "ic big")}<h3>{a}</h3><p>{b}</p></div>' for i, a, b in pts) + "</div>"


def steps(items):
    return '<ol class="steps">' + "".join(f'<li><h3>{E(a)}</h3><p>{E(b)}</p></li>' for a, b in items) + "</ol>"


def quote_band(context=""):
    where = (" in " + E(context)) if context else ""
    st = [("1", "Tap the orange button", "It opens our simple quote form."), ("2", "Tell us what is moving", "Your suburbs, the date and what you have."), ("3", "We call you back", "With a clear price. No obligation.")]
    return f'''<section class="qband" id="quote"><div class="wrap qgrid">
<div class="qcopy"><h2>Get your free quote{where}</h2>
<p>It takes about 2 minutes. Or just give us a call. We answer 7 days a week, 8am to 9pm.</p>
<ol class="qsteps">{"".join(f"<li><b>{n}</b><span><strong>{a}</strong>{c}</span></li>" for n, a, c in st)}</ol>
<div class="ctas"><a class="btn big" href="{QUOTE}">Start my free quote</a><a class="btn big light" href="{TEL}">{icon("phone")}Call {BIZ["phone_display"]}</a></div>
<ul class="ticks">{"".join(f"<li>{icon('check')}{t}</li>" for t in ["Free, no-obligation quote", "No hidden charges", "Same-day moves when available"])}</ul></div>
<div class="qart">{hero_svg()}</div></div></section>'''


# ---------- illustrations ----------
def hero_svg():
    sky = "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{360 - y}"/>' for x, y, w in
                  [(20, 200, 40), (64, 170, 30), (98, 140, 26), (128, 185, 44), (176, 120, 22), (202, 150, 38), (244, 190, 30), (280, 165, 34), (318, 205, 40), (360, 178, 28), (392, 210, 36)])
    spokes = "".join(f'<line x1="0" y1="0" x2="{x}" y2="{y}"/>' for x, y in [(11, 0), (-5.5, 9.5), (-5.5, -9.5)])
    wheel = lambda cx: f'<g transform="translate({cx} 322)"><circle r="28" fill="#0d1626"/><g class="wheel"><circle r="13" fill="#d7deea"/><g stroke="#0d1626" stroke-width="3">{spokes}</g></g></g>'
    return f'''<svg class="hero-art" viewBox="0 0 640 400" role="img" aria-labelledby="ha">
<title id="ha">A Mo Moves removal truck driving through Adelaide</title>
<circle cx="535" cy="92" r="50" fill="#ffc21a"/>
<g class="cloud" fill="#fff" opacity=".9"><ellipse cx="120" cy="70" rx="46" ry="16"/><ellipse cx="150" cy="58" rx="28" ry="18"/></g>
<g class="cloud c2" fill="#fff" opacity=".75"><ellipse cx="380" cy="48" rx="36" ry="12"/><ellipse cx="400" cy="40" rx="20" ry="13"/></g>
<path d="M0 250 Q120 190 250 232 T520 214 T640 226 V360 H0Z" fill="#1d5fc4"/>
<g fill="#3c7fe2" opacity=".9">{sky}</g>
<path d="M0 290 Q160 262 330 286 T640 280 V360 H0Z" fill="#164fa6"/>
<rect y="345" width="640" height="55" fill="#0a2a5c"/>
<line class="dash" x1="0" y1="374" x2="640" y2="374" stroke="#fff" stroke-width="4" stroke-dasharray="30 26"/>
<g class="truck">
<g class="speed" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".7"><line x1="70" y1="215" x2="140" y2="215"/><line x1="96" y1="245" x2="150" y2="245"/><line x1="60" y1="275" x2="140" y2="275"/></g>
<rect x="168" y="166" width="266" height="144" rx="10" fill="#fff"/>
<rect x="168" y="262" width="266" height="16" fill="#ff8a00"/>
<text x="301" y="222" text-anchor="middle" font-family="Barlow Condensed,Arial Narrow,sans-serif" font-style="italic" font-weight="800" font-size="46" textLength="230" lengthAdjust="spacingAndGlyphs" fill="#0b4fa8">MO MOVES</text>
<text x="301" y="250" text-anchor="middle" font-family="Barlow,Arial,sans-serif" font-weight="700" font-size="15" fill="#0b4fa8">Removalists &amp; Movers</text>
<path d="M434 198h70l42 52v60H434z" fill="#ff8a00"/>
<path d="M448 211h50l30 38h-80z" fill="#bfe0ff"/>
<rect x="452" y="262" width="22" height="5" rx="2" fill="#a14f00"/>
<rect x="535" y="262" width="11" height="13" rx="2" fill="#fff6b0"/>
<rect x="160" y="304" width="392" height="16" rx="4" fill="#0a2a5c"/>
{wheel(232)}{wheel(486)}
</g></svg>'''


PROJ = dict(lon0=138.43, lon1=138.78, lat0=-34.69, lat1=-35.15, w=600, h=960)


def xy(lat, lon):
    p = PROJ
    return round((lon - p["lon0"]) / (p["lon1"] - p["lon0"]) * p["w"], 1), round((p["lat0"] - lat) / (p["lat0"] - p["lat1"]) * p["h"], 1)


def map_svg(active=None):
    coast = [(-34.69, 138.50), (-34.74, 138.492), (-34.78, 138.478), (-34.82, 138.482), (-34.845, 138.474), (-34.87, 138.484), (-34.90, 138.487), (-34.94, 138.497), (-34.975, 138.508), (-35.0, 138.513), (-35.035, 138.515), (-35.06, 138.505), (-35.09, 138.498), (-35.12, 138.48), (-35.15, 138.47)]
    pts = " ".join(f"{x},{y}" for x, y in (xy(a, b) for a, b in coast))
    sea = f'<polygon points="0,0 {pts} 0,960" fill="#bfe0ff"/>'
    hp = [(-34.69, 138.72), (-34.76, 138.735), (-34.80, 138.745), (-34.84, 138.722), (-34.87, 138.712), (-34.91, 138.694), (-34.95, 138.672), (-34.98, 138.640), (-35.01, 138.628), (-35.04, 138.612), (-35.07, 138.605), (-35.10, 138.585), (-35.15, 138.57)]
    hills = '<polygon points="' + " ".join(f"{x},{y}" for x, y in (xy(a, b) for a, b in hp)) + ' 600,960 600,0" fill="#dfe9d8"/>'
    dots = []
    for s in SUBURBS:
        x, y = xy(s["lat"], s["lon"])
        on = " on" if s["slug"] == active else ""
        base = " base" if s["slug"] == "windsor-gardens" else ""
        lx, anc = (x - 12, "end") if x > 430 else (x + 12, "start")
        dots.append(f'<a href="{SL(s)}" class="dot{on}{base}" data-s="{s["slug"]}" aria-label="Removalists {E(s["name"])}"><circle cx="{x}" cy="{y}" r="7"/><text x="{lx}" y="{y + 5}" text-anchor="{anc}">{E(s["name"])}</text></a>')
    return f'''<svg class="map" viewBox="0 0 600 960" role="img" aria-label="Map of Adelaide suburbs serviced by Mo Moves">
<rect width="600" height="960" fill="#f3f7fc"/>{hills}{sea}
<text x="20" y="900" class="lbl sea">Gulf St Vincent</text><text x="555" y="420" class="lbl hl" transform="rotate(80 555 420)">Adelaide Hills</text>
{''.join(dots)}</svg>'''


# ---------- pages ----------
def fleet():
    return f'''<section class="band"><div class="wrap"><div class="head"><h2>Big move or small job, we have the right vehicle</h2><p>From a full house to a single fridge, we send the right size vehicle so you only pay for what you need.</p></div>
<div class="fleet">
<a class="fcard" href="{L('home-moving-services-adelaide')}">{photo("fleet_truck", truck_loading, "photo wide")}<div><h3>Truck for house and office moves</h3><p>Furniture wrapped in blankets and strapped, loaded by a careful crew, and placed in the right rooms at your new home.</p><span class="more">House moves</span></div></a>
<a class="fcard" href="{L('furniture-delivery-adelaide')}">{photo("fleet_ute", ute_delivery, "photo wide")}<div><h3>Ute for small jobs and deliveries</h3><p>A fridge, a mattress, a Marketplace buy or a few boxes. Picked up and delivered fast, often on the same day.</p><span class="more">Furniture delivery</span></div></a>
</div></div></section>'''


def planner():
    return f'''<section class="planner" id="planner"><div class="wrap pgrid">
<div><h2>How long will my move take?</h2>
<p>Pick your move and get an instant estimate of the time and crew you will need. Your exact price comes with your free quote.</p>
<form id="est" class="est" onsubmit="return false">
<fieldset><legend>What are you moving?</legend><div class="chips">
{''.join(f'<label><input type="radio" name="type" id="t-{v}" value="{v}"{" checked" if v == "home" else ""}><span>{n}</span></label>' for v, n in [("home", "House"), ("apartment", "Apartment"), ("office", "Office"), ("items", "A few items")])}
</div></fieldset>
<label class="sel">Size<select id="size"></select></label>
<fieldset><legend>Extras</legend><div class="chips">
<label><input type="checkbox" id="x-sfrom"><span>Stairs at pickup</span></label>
<label><input type="checkbox" id="x-sto"><span>Stairs at drop-off</span></label>
<label><input type="checkbox" id="x-pack"><span>Packing help</span></label>
<label><input type="checkbox" id="x-asm"><span>Furniture assembly</span></label>
</div></fieldset></form></div>
<div class="result" aria-live="polite"><p class="rl">Estimated time</p><p class="rh" id="r-hours">3 to 5 hours</p>
<p class="rc" id="r-crew">{icon("truck")}Truck and crew of 2 movers</p>
<ul id="r-list" class="ticks"></ul>
<a class="btn wide" href="{QUOTE}" id="r-go">Get my exact price</a>
<p class="small">Estimate only, based on typical Adelaide moves. Packed and ready homes move faster.</p></div>
</div></section>'''


def home():
    faqs = [
        ("How much do removalists cost in Adelaide?", "The price depends on the size of your move, the distance and the access at both properties. Most moves are charged by the hour based on the crew and truck. Contact us for a free, no-obligation quote."),
        ("Do you move apartments and offices?", "Yes. We handle house moves, apartments, units, offices, small businesses and furniture deliveries."),
        ("Do you offer same-day moves?", "Yes, same-day and last-minute moves are available depending on our schedule. Call 0404 807 294."),
        ("Do you do junk removal?", "Yes. We take away old furniture, mattresses, fridges, appliances and household junk anywhere in Adelaide. Send a photo or call 0404 807 294 for a quick quote."),
        ("Can you move large furniture and heavy items?", "Yes. Beds, wardrobes, sofas, dining tables, fridges and other heavy items are moved safely."),
        ("Are your movers insured?", "Yes. Mo Moves is fully licensed and insured."),
        ("How early should I book?", "We recommend booking 3 to 7 days ahead, but we can often fit in same-day or last-minute moves."),
    ]
    chips = grouped()
    body = f'''<section class="hero"><div class="wrap hgrid">
<div class="hcopy"><p class="kick">{icon("pin")}Adelaide removalists since {BIZ["founded"]}</p>
<h1>Adelaide removalists you can trust</h1>
<p class="lead">House moves, furniture delivery, packing, office moves and junk removal anywhere in Adelaide. Friendly, careful movers and honest prices. Open 7 days, 8am to 9pm.</p>
<div class="ctas"><a class="btn big" href="{QUOTE}">Get a free quote</a><a class="btn big light" href="{TEL}">{icon("phone")}Call {BIZ["phone_display"]}</a></div>
</div>
<div class="hart">{photo("hero", truck_loading, eager=True)}</div></div>
<div class="wrap">{trust()}</div></section>

{fleet()}

{planner()}

<section class="band"><div class="wrap"><div class="head"><h2>Moving services for every job</h2><p>From a single sofa to a whole office, one call sorts it out.</p></div>{service_cards()}</div></section>

{reviews()}
<section class="band blue"><div class="wrap"><div class="head"><h2>How it works</h2><p>Three simple steps from first call to final box.</p></div>
{steps([("Get a free quote", "Call 0404 807 294 or send the form. Tell us what is moving and where."), ("We plan your move", "We match the right crew and truck to your move and lock in a time that suits you."), ("We move you stress-free", "We wrap, load, move and place everything, then rebuild your furniture.")])}</div></section>

<section class="band"><div class="wrap"><div class="head"><h2>Why Adelaide chooses Mo Moves</h2><p>A local crew that has completed more than 1,000 moves since {BIZ["founded"]}.</p></div>{why()}</div></section>

<section class="band tint"><div class="wrap agrid">
<div><h2>Removalists across Adelaide</h2><p>Based in Windsor Gardens, we move homes and businesses right across metropolitan Adelaide, from Golden Grove to Glenelg. Find your suburb:</p>
<label class="search">{icon("pin")}<input id="subq" type="search" placeholder="Search your suburb" aria-label="Search your suburb"></label>
<div id="chiplist" class="rgroups">{chips}</div>
<p class="small">Not listed? We cover all of metropolitan Adelaide. <a href="{QUOTE}">Ask us</a>.</p></div>
<div class="mapbox">{map_svg()}</div></div></section>

{gallery()}
{facts()}
{faq_block(faqs)}
{quote_band()}'''
    return page("", "Removalists Adelaide | Mo Moves | House & Office Movers",
                "Trusted Adelaide removalists for house moves, office relocation, packing, furniture delivery and junk removal. 5.0 on Google. Open 7 days: 0404 807 294.",
                body, [website_ld(), org_ld(), faq_ld(faqs)],
                "A website for an Adelaide removalist company, with an animated moving truck, a move time estimator, a clickable suburb map and a quote form. Blue, white and orange brand colours. Also called a movers website or removals landing page.", img="hero", lcp=True)


def service_page(s):
    others = [x for x in SERVICES if x["slug"] != s["slug"]]
    side = "".join(f'<li><a href="{L(x["slug"])}">{icon(x["icon"])}{E(x["short"])}</a></li>' for x in others)
    junk = s["slug"] == "junk-removal-adelaide"
    subs = grouped(ids=False, prefix="junk-removal-" if junk else "removalists-")
    body = f'''<section class="phero"><div class="wrap phgrid"><div>{crumbs([("Services", "removalists-services-adelaide"), (s["short"], s["slug"])])}
<h1>{E(s["h1"])}</h1>{''.join(f"<p class='lead'>{E(p)}</p>" if i == 0 else f"<p>{E(p)}</p>" for i, p in enumerate(s["intro"]))}
<div class="ctas"><a class="btn big" href="{QUOTE}">Get a free quote</a><a class="btn big light" href="{TEL}">{icon("phone")}{BIZ["phone_display"]}</a></div></div>
<div class="sart">{photo(s["slug"], {"furniture-delivery-adelaide": ute_delivery, "furniture-assembly-adelaide": ute_delivery, "junk-removal-adelaide": ute_delivery, "packing-services-adelaide": packing}.get(s["slug"], truck_loading), eager=True, sizes="(max-width: 1020px) 100vw, 40vw")}</div></div><div class="wrap">{trust()}</div></section>
<section class="band"><div class="wrap split"><div>
<h2>What is included</h2><ul class="ticks big">{''.join(f"<li>{icon('check')}{E(t)}</li>" for t in s["included"])}</ul>
{''.join(f"<h2>{E(h)}</h2><p>{E(p)}</p>" for h, p in s["body"])}
</div><aside class="side"><h3>Other services</h3><ul>{side}</ul><a class="btn wide" href="{QUOTE}">Get a free quote</a><p class="small">{icon("clock")}{BIZ["hours"]}</p></aside></div></section>
<section class="band blue"><div class="wrap"><div class="head"><h2>How it works</h2></div>{steps(s["steps"])}</div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Why choose Mo Moves?</h2></div>{why()}</div></section>
{reviews({"furniture-delivery-adelaide": "furniture", "end-of-lease-removal-adelaide": "lease", "furniture-assembly-adelaide": "furniture"}.get(s["slug"], ""))}
{faq_block(s["faqs"])}
<section class="band tint"><div class="wrap"><h2>{"Junk removal by suburb" if junk else E(s["short"]) + " across Adelaide"}</h2><div class="rgroups">{subs}</div></div></section>
{quote_band()}'''
    return page(s["slug"], f'{s["title"]} | Mo Moves', s["meta"], body,
                [crumbs_ld([("Home", ""), ("Services", "removalists-services-adelaide"), (s["short"], s["slug"])]), faq_ld(s["faqs"]),
                 {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "serviceType": s["short"], "description": s["meta"],
                  "provider": {"@id": SITE + "/#business"}, "areaServed": {"@type": "City", "name": "Adelaide"}, "url": SITE + "/" + s["slug"],
                  **({"image": img_url(s["slug"])} if s["slug"] in PHOTOS else {})}], img=s["slug"], lcp=True)


def suburb_page(s):
    slug, name, pc, council, intro, tip = s["slug"], s["name"], s["pc"], s["council"], s["intro"], s["tip"]
    rname = REG[s["region"]][0]
    nlinks = [f'<a class="chip" href="{SL(x)}">{E(x["name"])}</a>' for x in s["near"]]
    dist = "Our home base" if s["km"] < 1 else f'About {s["km"]} km'
    faqs = [
        (f"How much do removalists in {name} cost?", f"It depends on the size of your move, how far you are going and the access at both properties. Call 0404 807 294 or send the form for a free quote for your {name} move."),
        (f"Do you do same-day moves in {name}?", "Yes, when we have a crew available. " + ("Our base is in Windsor Gardens, so we can often get to you quickly." if s["km"] <= 5 else "Call us as early as possible on the day.")),
        (f"Can you move apartments and units with stairs in {name}?", "Yes. Our crew is experienced with stairs, lifts and limited access."),
        (f"Do you do junk removal in {name}?", f"Yes. We take away old furniture, mattresses, appliances and household junk in {name}. Send a photo or call 0404 807 294 for a quick quote."),
        ("Are your removalists insured?", "Yes. Mo Moves is fully licensed and insured."),
    ]
    svc = "".join(f'<a class="mini" href="{L(x["slug"])}">{icon(x["icon"])}<span><b>{E(x["short"])}</b>{E(x["blurb"])}</span></a>' for x in SERVICES)
    body = f'''<section class="phero"><div class="wrap phgrid"><div>{crumbs([("Areas", "removalists-adelaide-suburbs"), (name, "removalists-" + slug)])}
<h1>Removalists {E(name)}</h1>
<p class="lead">{E(intro)}</p>
<p>House moves, apartments, offices, packing, furniture delivery and junk removal in {E(name)} SA {pc} and the surrounding {E(council)} area.</p>
<div class="ctas"><a class="btn big" href="{QUOTE}">Get a free {E(name)} quote</a><a class="btn big light" href="{TEL}">{icon("phone")}{BIZ["phone_display"]}</a></div></div>
<div class="mapbox small">{map_svg(slug)}</div></div><div class="wrap">{trust()}</div></section>
<section class="band"><div class="wrap split"><div>
<h2>Moving services in {E(name)}</h2><div class="minis">{svc}</div>
<div class="tip">{icon("pin", "ic big")}<div><h3>Local tip for {E(name)} moves</h3><p>{E(tip)}</p></div></div>
</div><aside class="side"><h3>{E(name)} at a glance</h3><ul class="facts"><li><b>Postcode</b>{pc}</li><li><b>Area</b>{E(rname)}</li><li><b>Council</b>{E(council)}</li><li><b>From our base</b>{dist}</li><li><b>Hours</b>7 days, 8am to 9pm</li></ul><a class="btn wide" href="{QUOTE}">Get a free quote</a></aside></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Why {E(name)} locals choose Mo Moves</h2></div>{why()}</div></section>
<section class="band tint"><div class="wrap"><h2>Servicing {E(name)} and nearby suburbs</h2><div class="chiplist">{"".join(nlinks)}</div>
<p><a href="{L('removalists-adelaide-suburbs')}#area-{s["region"]}">See all {E(rname.lower())} we service</a> · <a href="{L('removalists-adelaide-suburbs')}">All Adelaide suburbs</a></p>
<p class="small">{icon("trash")}Clearing out before you move? See <a href="{L("junk-removal-" + slug)}">junk removal in {E(name)}</a>.</p></div></section>
{reviews()}
{gallery(f"Moving homes and businesses like yours in {name}")}
{faq_block(faqs)}
{quote_band(name)}'''
    return page("removalists-" + slug, f"Removalists {name} SA {pc} | Mo Moves",
                f"Local removalists in {name} SA {pc}. House, apartment and office moves, packing, furniture delivery and junk removal. Call 0404 807 294.",
                body, [crumbs_ld([("Home", ""), ("Areas", "removalists-adelaide-suburbs"), (name, "removalists-" + slug)]), faq_ld(faqs),
                 {"@context": "https://schema.org", "@type": "Service", "name": f"Removalists {name}", "serviceType": "Removalist", "provider": {"@id": SITE + "/#business"},
                  "areaServed": {"@type": "Place", "name": f"{name} SA {pc}", "address": {"@type": "PostalAddress", "addressLocality": name, "addressRegion": "SA", "postalCode": pc, "addressCountry": "AU"},
                                 "geo": {"@type": "GeoCoordinates", "latitude": s["lat"], "longitude": s["lon"]}}, "url": SITE + "/removalists-" + slug}])


JUNK_TIPS = {
    "city": "Apartments and terraces often mean stairs, lifts and tight street parking. Tell us about lift bookings or loading zones and we will plan the pickup around them.",
    "ne": "Big blocks in the north-east often mean full garages and garden sheds. We can clear a whole shed or garage in one visit, including old tools, bikes and broken furniture.",
    "east": "Character homes often have narrow side paths, steps and tidy gardens. Our crew carries bulky items out carefully without damaging walls, floors or plants.",
    "north": "Moving out of a rental or cleaning up after a renovation? We take the lot in one trip, from old couches and mattresses to boxes and broken appliances.",
    "west": "Coastal homes and holiday rentals collect broken outdoor furniture, old mattresses and worn-out appliances. We clear them quickly, before a sale or between tenants.",
    "isouth": "Older homes and narrow side streets mean careful loading. We plan where to park and carry heavy items out without scuffing walls or door frames.",
    "south": "Hilly blocks and steep driveways are no problem. Our crew carries heavy items up or down the slope and loads them for you.",
}


def junk_page(s):
    slug, name, pc, council = s["slug"], s["name"], s["pc"], s["council"]
    rname = REG[s["region"]][0]
    dist = "Our home base" if s["km"] < 1 else f'About {s["km"]} km'
    near = [x for x in s["near"]][:8]
    take = ["Old couches, beds and mattresses", "Fridges, washing machines and old appliances", "Wardrobes, tables and broken furniture",
            "Garage, shed and spare room clean-outs", "Boxes, bags and household clutter", "Moving-out and end of lease leftovers"]
    note = s["intro"].split("? ", 1)[1].split(" Mo Moves handles")[0] if not s["old"] else s["intro"].split(". ")[0] + "."
    faqs = [
        (f"Do you do junk removal in {name}?", f"Yes. Mo Moves removes old furniture, mattresses, appliances and household junk in {name} SA {pc}, 7 days a week from 8am to 9pm."),
        (f"How much does junk removal cost in {name}?", "It depends on how much there is and how easy it is to reach. Send a photo or call 0404 807 294 for a free, no-obligation quote."),
        (f"Can you pick up junk in {name} today?", ("Often, yes. Our base in Windsor Gardens is close by, so same-day pickups are usually possible." if s["km"] <= 6 else "Often, yes, when a crew is free. Call early in the day for the best chance of a same-day pickup.")),
        ("Do I need to carry the junk out to the street?", "No. Our crew carries everything out from inside the house, garage, shed or backyard and loads it for you."),
        ("What can't you take?", "We do not take hazardous waste such as asbestos, chemicals, paint, gas bottles or medical waste."),
    ]
    nlinks = "".join(f'<a class="chip" href="{L("junk-removal-" + x["slug"])}">Junk removal {E(x["name"])}</a>' for x in near)
    body = f'''<section class="phero"><div class="wrap phgrid"><div>{crumbs([("Services", "removalists-services-adelaide"), ("Junk removal", "junk-removal-adelaide"), (name, "junk-removal-" + slug)])}
<h1>Junk removal {E(name)}</h1>
<p class="lead">Need old furniture, a mattress or a pile of clutter gone from your {E(name)} property? Mo Moves picks it up, loads it and takes it away, so you do not need to hire a skip bin.</p>
<p>{E(note)} We clear homes, units, garages and offices across {E(name)} SA {pc} and the wider {E(council)} area.</p>
<div class="ctas"><a class="btn big" href="{QUOTE}">Get a free quote</a><a class="btn big light" href="{TEL}">{icon("phone")}Call {BIZ["phone_display"]}</a></div></div>
<div class="sart">{photo("junk-removal-adelaide", ute_delivery, sizes="(max-width: 1020px) 100vw, 40vw")}</div></div><div class="wrap">{trust()}</div></section>
<section class="band"><div class="wrap split"><div>
<h2>What we take away in {E(name)}</h2><ul class="ticks big">{"".join(f"<li>{icon('check')}{t}</li>" for t in take)}</ul>
<div class="tip">{icon("pin", "ic big")}<div><h3>Junk removal tip for {E(name)}</h3><p>{E(JUNK_TIPS[s["region"]])}</p></div></div>
<h2>Moving as well?</h2><p>If you are moving house in {E(name)}, we can take away the things you do not want on the same day. See our <a href="{SL(s)}">removalists in {E(name)}</a> page.</p>
</div><aside class="side"><h3>{E(name)} at a glance</h3><ul class="facts"><li><b>Postcode</b>{pc}</li><li><b>Area</b>{E(rname)}</li><li><b>Council</b>{E(council)}</li><li><b>From our base</b>{dist}</li><li><b>Hours</b>7 days, 8am to 9pm</li></ul><a class="btn wide" href="{QUOTE}">Get a free quote</a></aside></div></section>
<section class="band blue"><div class="wrap"><div class="head"><h2>How junk removal works</h2></div>{steps([("Send a photo or call", "Tell us what needs to go. A photo helps us quote fast."), ("Get a clear price", "Based on how much there is and how easy it is to reach."), ("We load it up", "Our crew carries everything out and loads it."), ("Gone for good", "Taken to recycling and waste facilities.")])}</div></section>
<section class="band tint"><div class="wrap"><h2>Junk removal near {E(name)}</h2><div class="chiplist">{nlinks}</div>
<p><a href="{L('junk-removal-adelaide')}">Junk removal across Adelaide</a> · <a href="{SL(s)}">Removalists {E(name)}</a></p></div></section>
{reviews("furniture")}
{faq_block(faqs)}
{quote_band(name)}'''
    return page("junk-removal-" + slug, f"Junk Removal {name} SA {pc} | Mo Moves",
                f"Junk removal in {name} SA {pc}. Old furniture, mattresses, fridges and clutter loaded and taken away. Open 7 days. Call 0404 807 294.",
                body, [crumbs_ld([("Home", ""), ("Services", "removalists-services-adelaide"), ("Junk removal", "junk-removal-adelaide"), (name, "junk-removal-" + slug)]), faq_ld(faqs),
                 {"@context": "https://schema.org", "@type": "Service", "name": f"Junk removal {name}", "serviceType": "Junk removal", "provider": {"@id": SITE + "/#business"},
                  "areaServed": {"@type": "Place", "name": f"{name} SA {pc}", "address": {"@type": "PostalAddress", "addressLocality": name, "addressRegion": "SA", "postalCode": pc, "addressCountry": "AU"},
                                 "geo": {"@type": "GeoCoordinates", "latitude": s["lat"], "longitude": s["lon"]}},
                  "image": img_url("junk-removal-adelaide"), "url": SITE + "/junk-removal-" + slug}], img="junk-removal-adelaide")


def services_hub():
    body = f'''<section class="phero"><div class="wrap">{crumbs([("Services", "removalists-services-adelaide")])}
<h1>Removalist services in Adelaide</h1><p class="lead">Since {BIZ["founded"]}, Mo Moves has completed more than 1,000 moves across Adelaide. Whatever you need moved, we have a service for it, with the same focus on punctuality, care and honest pricing.</p></div><div class="wrap">{trust()}</div></section>
<section class="band"><div class="wrap">{service_cards()}</div></section>
<section class="band blue"><div class="wrap"><div class="head"><h2>How it works</h2></div>{steps([("Get a free quote", "Call or send the form with your move details."), ("We plan your move", "The right crew and truck, at a time that suits you."), ("We move you stress-free", "Wrapped, loaded, moved and placed with care.")])}</div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Why choose Mo Moves?</h2></div>{why()}</div></section>
{reviews()}
{quote_band()}'''
    return page("removalists-services-adelaide", "Removalist Services Adelaide | House, Office & Packing",
                "All Mo Moves removalist services in Adelaide: house moves, office relocation, packing, furniture delivery, end of lease and furniture assembly. Free quote.",
                body, [crumbs_ld([("Home", ""), ("Services", "removalists-services-adelaide")])])


def suburbs_hub():
    chips = grouped(pc=True)
    body = f'''<section class="phero"><div class="wrap">{crumbs([("Areas", "removalists-adelaide-suburbs")])}
<h1>Removalists across Adelaide suburbs</h1><p class="lead">From our base in Windsor Gardens, Mo Moves services all of metropolitan Adelaide, with a local page for {len(SUBURBS)} suburbs from Elizabeth to Morphett Vale and Semaphore to Burnside. Our crews know local streets, parking and access, which keeps every move quick and safe.</p></div></section>
<section class="band"><div class="wrap agrid"><div><h2>Find your suburb</h2><div class="scroll rjump">{"".join(f'<a href="#area-{k}">{E(n)}</a>' for k, n, _ in REGIONS)}</div>
<label class="search">{icon("pin")}<input id="subq" type="search" placeholder="Search your suburb" aria-label="Search your suburb"></label>
<div id="chiplist" class="rgroups">{chips}</div><p class="small">Your suburb not listed? We cover all of metropolitan Adelaide. <a href="{QUOTE}">Ask us</a>.</p></div>
<div class="mapbox">{map_svg()}</div></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Services available in every suburb</h2></div>{service_cards()}</div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Why choose our local Adelaide movers?</h2></div>{why()}</div></section>
{reviews()}
{quote_band()}'''
    return page("removalists-adelaide-suburbs", "Removalists Adelaide Suburbs | Local Movers | Mo Moves",
                "Local removalists in 118 Adelaide suburbs, from Elizabeth to Morphett Vale and Semaphore to Burnside. Find your suburb and get a free quote.",
                body, [crumbs_ld([("Home", ""), ("Areas", "removalists-adelaide-suburbs")])])


def about():
    body = f'''<section class="phero"><div class="wrap phgrid"><div>{crumbs([("About", "about-mo-moves-adelaide-removalists")])}
<h1>About Mo Moves, Adelaide removalists</h1>
<p class="lead">Mo Moves is a local Adelaide removalist company. Since {BIZ["founded"]} we have helped more than 1,000 customers move homes, apartments and offices across the city.</p>
<p>Our goal is simple: safe, reliable and stress-free moves for every customer, at a fair price with no hidden charges. We move it. No worries.</p></div>
<div class="badge logo"><img src="{A('logo.webp')}" width="192" height="192" alt="Mo Moves Removalists and Movers logo"></div></div><div class="wrap">{trust()}</div></section>
<section class="band"><div class="wrap split"><div>
<h2>A local crew based in Windsor Gardens</h2><p>We are based on Pitman Road in Windsor Gardens, in Adelaide's north-east. From there we move people right across metropolitan Adelaide, from Salisbury and Golden Grove in the north to Glenelg and Marion in the south.</p>
<h2>What we do</h2><p>We move houses, units and apartments, relocate offices and small businesses, pack, deliver furniture, help tenants at the end of a lease, take apart and rebuild furniture, and take away junk and unwanted items. You deal with the same friendly team from your first call to the last box.</p>
<h2>How we work</h2><ul class="ticks big">{''.join(f"<li>{icon('check')}{t}</li>" for t in ["We turn up on time and ready to work", "Every piece of furniture is wrapped and protected", "Clear quotes with no hidden charges", "Fully licensed and insured", "Open 7 days, 8am to 9pm"])}</ul>
</div><aside class="side"><h3>Our services</h3><ul>{''.join(f'<li><a href="{L(x["slug"])}">{icon(x["icon"])}{E(x["short"])}</a></li>' for x in SERVICES)}</ul></aside></div></section>
<section class="band"><div class="wrap"><div class="head"><h2>Why choose Mo Moves?</h2></div>{why()}</div></section>
{gallery()}
{facts()}
{reviews()}
{quote_band()}'''
    return page("about-mo-moves-adelaide-removalists", "About Mo Moves | Trusted Adelaide Removalists Since 2020",
                "Mo Moves is a local Adelaide removalist company based in Windsor Gardens. 1,000+ moves since 2020, fully licensed and insured, open 7 days.",
                body, [crumbs_ld([("Home", ""), ("About", "about-mo-moves-adelaide-removalists")]), org_ld()])


def contact():
    maps = "https://www.google.com/maps/search/?api=1&query=" + "Pitman+Road+Windsor+Gardens+SA+5087"
    body = f'''<section class="phero"><div class="wrap">{crumbs([("Contact", "contact-adelaide-removalists")])}
<h1>Contact Mo Moves, Adelaide removalists</h1><p class="lead">Call, text, email or send the form. We answer 7 days a week, 8am to 9pm.</p></div></section>
<section class="band"><div class="wrap contacts">
<a class="ccard" href="{TEL}">{icon("phone", "ic big")}<h2>Call or text</h2><p>{BIZ["phone_display"]}</p></a>
<a class="ccard" href="mailto:{BIZ["email"]}">{icon("mail", "ic big")}<h2>Email</h2><p>{BIZ["email"]}</p></a>
<a class="ccard" href="{maps}" rel="noopener" target="_blank">{icon("pin", "ic big")}<h2>Find us</h2><p>{E(ADDR)}</p></a>
<div class="ccard">{icon("clock", "ic big")}<h2>Hours</h2><p>Monday to Sunday<br>8am to 9pm</p></div>
</div></section>
{quote_band()}'''
    return page("contact-adelaide-removalists", "Contact Mo Moves | Adelaide Removalists | 0404 807 294",
                "Contact Mo Moves removalists in Adelaide. Call 0404 807 294 or get a free quote online. Pitman Road, Windsor Gardens SA 5087. Open 7 days, 8am to 9pm.",
                body, [crumbs_ld([("Home", ""), ("Contact", "contact-adelaide-removalists")]), org_ld()])


def notfound():
    body = f'''<section class="phero"><div class="wrap"><h1>That page has moved</h1><p class="lead">Sorry, we could not find that page. Try one of these instead.</p>
<div class="ctas"><a class="btn big" href="{L()}">Home</a><a class="btn big light" href="{L('removalists-services-adelaide')}">Services</a><a class="btn big light" href="{TEL}">Call {BIZ["phone_display"]}</a></div></div></section>'''
    return page("404", "Page not found | Mo Moves", "Page not found.", body).replace('<meta name="robots" content="index,follow,max-image-preview:large">', '<meta name="robots" content="noindex">')


# ---------- write ----------
def write(name, content):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(content)


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
make_photos()
pages = {"index": home(), "removalists-services-adelaide": services_hub(), "removalists-adelaide-suburbs": suburbs_hub(),
         "about-mo-moves-adelaide-removalists": about(), "contact-adelaide-removalists": contact()}
for s in SERVICES:
    pages[s["slug"]] = service_page(s)
for s in SUBURBS:
    pages["removalists-" + s["slug"]] = suburb_page(s)
    pages["junk-removal-" + s["slug"]] = junk_page(s)
for k, v in pages.items():
    write(k + ".html", v)
write("404.html", notfound())
for f in ["logo.webp", "logo.png", "favicon.png", "apple-touch-icon.png", "og.png", "main.js"]:
    shutil.copy(f, OUT)

PAGE_IMG = {"index": "hero", **{s["slug"]: s["slug"] for s in SERVICES if s["slug"] in PHOTOS}}


def sm_url(k):
    loc = f"{SITE}/{'' if k == 'index' else k}"
    pr = "1.0" if k == "index" else "0.9" if any(s["slug"] == k for s in SERVICES) else "0.8" if not k.startswith("removalists-") or k.endswith("adelaide") else "0.6"
    im = ""
    if k.startswith("junk-removal-") and k != "junk-removal-adelaide":
        pr = "0.6"
        im = f"<image:image><image:loc>{img_url('junk-removal-adelaide')}</image:loc></image:image>"
    if k in PAGE_IMG:
        key = PAGE_IMG[k]
        im = f"<image:image><image:loc>{img_url(key)}</image:loc></image:image>"
    return f"<url><loc>{loc}</loc><lastmod>2026-12-17</lastmod><priority>{pr}</priority>{im}</url>"


write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + "".join(sm_url(k) for k in pages) + "</urlset>")
bots = ["Googlebot", "Bingbot", "Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Applebot", "Applebot-Extended", "DuckAssistBot", "meta-externalagent"]
write("robots.txt", "# Search engines and AI assistants are welcome\n" + "".join(f"User-agent: {x}\n" for x in bots) + "Allow: /\n\nUser-agent: *\nAllow: /\nDisallow: /404\n\nSitemap: " + SITE + "/sitemap.xml\n")
svc_lines = "\n".join(f"- [{s['title']}]({SITE}/{s['slug']}): {s['blurb']}" for s in SERVICES)
faq_lines = "\n\n".join(f"**{q}**\n{a}" for s in SERVICES[:1] for q, a in s["faqs"])
reg_lines = "\n".join(f"- {n}: " + ", ".join(f"[{s['name']}]({SITE}/removalists-{s['slug']})" for s in sorted((s for s in SUBURBS if s['region'] == k), key=lambda s: s['name'])) for k, n, _ in REGIONS)
write("llms.txt", f"""# Mo Moves

> Mo Moves is a removalist company in Adelaide, South Australia. Since 2020 it has completed more than 1,000 house moves, office relocations, packing jobs, furniture deliveries and junk removals across metropolitan Adelaide. It is fully licensed and insured, open 7 days from 8am to 9pm, and rated 5.0 stars on Google.

## Key facts
- Name: Mo Moves (Mo Moves Removalists & Movers)
- Address: {ADDR}, Australia
- Phone: {BIZ['phone_display']} (+61 404 807 294)
- Email: {BIZ['email']}
- Hours: Monday to Sunday, 8am to 9pm
- Founded: {BIZ['founded']}
- Service area: all of metropolitan Adelaide, from Elizabeth in the north to Morphett Vale in the south
- Free quote: https://app.momoves.com.au/quote
- Pricing: quoted per job, usually charged by the hour based on crew size and truck. Quotes are free with no hidden charges.
- Booking: 3 to 7 days ahead is recommended; same-day moves when a crew is available

## Services
{svc_lines}

## Main pages
- [Home]({SITE}/)
- [All services]({SITE}/removalists-services-adelaide)
- [All suburbs]({SITE}/removalists-adelaide-suburbs)
- [About Mo Moves]({SITE}/about-mo-moves-adelaide-removalists)
- [Contact]({SITE}/contact-adelaide-removalists)

## Suburbs served (removalists)
{reg_lines}

## Junk removal by suburb
Every suburb above also has a junk removal page at {SITE}/junk-removal-<suburb>, for example [Junk removal Glenelg]({SITE}/junk-removal-glenelg) and [Junk removal Modbury]({SITE}/junk-removal-modbury). Main page: [Junk removal Adelaide]({SITE}/junk-removal-adelaide).

## Common questions
{faq_lines}
""")
if MODE == "prod":
    shutil.copy("htaccess", os.path.join(OUT, ".htaccess"))
print(f"built {len(pages)} pages into {OUT}/")
