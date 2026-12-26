#!/usr/bin/env python3
"""Genera tutte le pagine da villa.toml e tools/content/*.py.

  python3 tools/build.py          (Python 3.11 o successivo, nient'altro da installare)
"""
import datetime, hashlib, html, json, re, sys, tomllib
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "content"))
import en, fr, de, it  # noqa: E402

V = tomllib.loads((ROOT / "villa.toml").read_text("utf-8"))
BASE = V["site_url"].rstrip("/") + "/"
C, H, P, L = V["contact"], V["house"], V["price"], V["legal"]
SEASONS, REVIEWS = V.get("season", []), V.get("review", [])
HIDDEN = {"privacy"} | (set() if V.get("sale_in_google") else {"sale"})
SALE, TODAY = V["sale_page"], datetime.date.today().isoformat()
WA = re.sub(r"\D", "", C["whatsapp"])
e = html.escape


def prepare(v, lang):
    """Fills in the guest limit; in French, keeps ? ! : ; with the word before."""
    if isinstance(v, str):
        v = v.replace("{n}", str(H["guests"])) if v not in KEEP else v
        return re.sub(r" ([?!:;»])", "\u00a0\\1", v) if lang == "fr" else v
    if isinstance(v, dict):
        return {k: prepare(x, lang) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [prepare(x, lang) for x in v]
    return v


RAW = [en.T, fr.T, de.T, it.T]
KEEP = {t[k] for t in RAW for k in ("day_n", "nights_n")}     # {n} is not the guest limit here
LANGS = [prepare(t, t["lang"]) for t in RAW]
EN = LANGS[0]
if V.get("name"):
    for t in LANGS:
        t["brand"] = V["name"]
        t["title"] = f'{t["title"].split(" | ")[0]} | {V["name"]}'


def stamp(path):
    """Changes with the file, so a browser never pairs a new page with an old stylesheet."""
    return f"{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]}"

# Photographs: file, width, height, webp widths.
PHOTOS = {"piscina-notte": (1600, 954, (800, 1600)), "villa-ulivi-mare": (1279, 860, (800, 1279))} | dict( horizon=(1490, 359, (800, 1490)),
              pool=(1134, 484, (567, 1134)), garden=(1448, 1086, (800, 1448)), terrace=(730, 341, (730,)),
              facade=(1448, 501, (800, 1448)), drive=(1086, 1217, (640, 1086)))
PHONE = {"piscina-notte": ("piscina-notte-mobile-853", 853, 834)} | dict(horizon=("horizon-tall-604", 604, 360),
             facade=("facade-tall-800", 800, 590))


def photo(t, up, name, sizes="100vw", eager=False, zoom=True, phone=True):
    w, h, widths = PHOTOS[name]
    src = f"{up}assets/images/"
    small = ""
    if phone and name in PHONE:
        f, pw, ph = PHONE[name]
        small = f'<source media="(max-width: 47.99rem) and (orientation: portrait)" type="image/webp" srcset="{src}{f}.webp" width="{pw}" height="{ph}">'
    webp = ", ".join(f"{src}{name}-{x}.webp {x}w" for x in widths)
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<picture{" data-photo" if zoom else ""}>{small}<source type="image/webp" srcset="{webp}" sizes="{sizes}">'
            f'<img src="{src}{name}.jpg" width="{w}" height="{h}" {load} alt="{e(t["alt"][name])}"></picture>')


def inline(t, a):
    """An amenity in the middle of a sentence."""
    s = t["am"][a]
    return s if t["lang"] == "de" or a in ("wifi", "smart_tv") else s[0].lower() + s[1:]


def euro(t, n):
    s = f"{n:,}"
    if t["lang"] == "en":
        return "€" + s
    return s.replace(",", "\u202f" if t["lang"] == "fr" else ".") + "\u00a0€"


def day_month(t, d):
    m = t["months"][d.month - 1]
    return f"{d.day}. {m}" if t["lang"] == "de" else f"{d.day} {m}"


def period(t, a, b):
    return f"{day_month(t, a)} – {day_month(t, b)} {b.year}" if a.year == b.year else f"{day_month(t, a)} {a.year} – {day_month(t, b)} {b.year}"


def url(t, page):
    return BASE + t["dir"] + t["slug"][page]


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def wa_link(t, cls="link"):
    if not WA:
        return ""
    from urllib.parse import quote
    return f'<a class="{cls}" href="https://wa.me/{WA}?text={quote(t["js"]["hello"])}" target="_blank" rel="noopener">{e(t["whatsapp"])}</a>'


def shell(t, page, title, desc, body, graph, index=True, sticky=False):
    up = "../" if t["dir"] else ""
    home = "" if page == "home" else "./"
    alts = "".join(f'\n  <link rel="alternate" hreflang="{x["lang"]}" href="{url(x, page)}">' for x in LANGS)
    alts += f'\n  <link rel="alternate" hreflang="x-default" href="{url(EN, page)}">'
    seo = f'<link rel="canonical" href="{url(t, page)}">{alts}' if index else ""
    robots = "index, follow, max-image-preview:large" if index else "noindex, follow"

    def langs(full):
        return "".join(
            f'<a href="{up}{x["dir"]}{x["slug"][page] or ("" if x["dir"] or up else "./")}" lang="{x["lang"]}" hreflang="{x["lang"]}"'
            + ("" if full else f' aria-label="{x["label"]}"') + (' aria-current="true"' if x is t else "")
            + f'>{x["label"] if full else x["lang"].upper()}</a>' for x in LANGS)

    nav = "".join(f'<a href="{home}#{k}">{e(v)}</a>' for k, v in t["nav"].items())
    ask = f"{home}#contact"
    cin = f'<p>CIN {e(L["cin"])}</p>' if L["cin"] else ""
    bar = f'\n  <div class="ask-bar" data-ask-bar><a class="button" href="#contact">{e(t["cta"])}</a>{wa_link(t, "button button--line")}</div>' if sticky else ""
    header_cls = "header" if page == "home" else "header header--page"
    return f"""<!DOCTYPE html>
<html lang="{t['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#050812">
  {seo}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{e(t['brand'])}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url(t, page)}">
  <meta property="og:image" content="{BASE}assets/images/share.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(t['alt']['piscina-notte'])}">
  <meta property="og:locale" content="{t['locale']}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="{up}assets/icons/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{up}assets/fonts/roboto-serif-extended.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{up}{stamp("css/styles.css")}">
  {ld(graph) if graph else ''}
</head>
<body>
  <a class="skip" href="#main">{e(t['skip'])}</a>
  <header class="{header_cls}" data-header>
    <a class="wordmark" href="{home or '#top'}">{e(t['brand'])}</a>
    <nav class="nav" aria-label="{e(t['main'])}">{nav}</nav>
    <div class="langs" role="group" aria-label="{e(t['language'])}">{langs(False)}</div>
    <a class="button button--small" href="{ask}">{e(t['cta'])}</a>
    <button class="menu-button" type="button" aria-haspopup="dialog" data-menu-open>{e(t['menu'])}</button>
  </header>
  <dialog class="menu" aria-label="{e(t['menu'])}" data-menu>
    <div class="menu__top"><span class="wordmark">{e(t['brand'])}</span><button type="button" data-menu-close>{e(t['close'])}</button></div>
    <nav aria-label="{e(t['main'])}">{nav}<a href="{ask}">{e(t['cta'])}</a></nav>
    <div class="langs">{langs(True)}</div>
  </dialog>
  <main id="main">
{body}
  </main>{bar}
  <footer class="footer">
    <div><p class="footer__name">{e(t['brand'])}</p><p>{e(t['place'])}</p>{cin}</div>
    <ul><li><a href="{t['slug']['torre']}">{e(t['guide_torre'])}</a></li><li><a href="{t['slug']['week']}">{e(t['guide_week'])}</a></li><li><a href="{t['slug']['privacy']}">{e(t['privacy'])}</a></li></ul>
    <div class="langs">{langs(True)}</div>
  </footer>
  <script src="{up}{stamp("js/main.js")}" defer></script>
</body>
</html>
"""


def house_ld(t):
    d = {"@type": "House", "@id": BASE + "#villa", "name": t["brand"], "description": t["desc"], "url": url(t, "home"),
         "image": [f"{BASE}assets/images/{x}.jpg" for x in PHOTOS],
         "address": {"@type": "PostalAddress", "addressRegion": "Puglia", "addressCountry": "IT"},
         "occupancy": {"@type": "QuantitativeValue", "maxValue": H["guests"]},
         "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                            for n in [t["f"]["pool"]] + [t["am"][a] for a in H["amenities"]]]}
    if H["bedrooms"]: d["numberOfBedrooms"] = H["bedrooms"]
    if H["bathrooms"]: d["numberOfBathroomsTotal"] = H["bathrooms"]
    if H["size_m2"]: d["floorSize"] = {"@type": "QuantitativeValue", "value": H["size_m2"], "unitCode": "MTK"}
    return d


SEA = [(4, 15.5, 18.5), (5, 18.5, 22.9), (6, 22, 27.1), (7, 25, 29.5), (8, 26, 29.9), (9, 24, 26.4), (10, 21.5, 22.1)]


def home(t):
    up = "../" if t["dir"] else ""
    f, n = t["f"], H["guests"]
    num = lambda x: str(x) if t["lang"] == "en" else str(x).replace(".", ",")
    price = e(t["from_price"].format(p=euro(t, P["from_week"]))) if P["from_week"] else ""
    facts = [(f["guests"], t["f_upto"])]
    if H["bedrooms"]: facts.append((f["bedrooms"], H["bedrooms"]))
    if H["beds"]: facts.append((f["beds"], H["beds"]))
    if H["bathrooms"]: facts.append((f["bathrooms"], H["bathrooms"]))
    if H["size_m2"]: facts.append((f["size"], f'{H["size_m2"]} m²'))
    facts.append((f["pool"], H["pool"] + " m" if H["pool"] else t["f_pool"]))
    facts += [(f["floors"], t["f_one"]), (f["yours"], t["f_yours"])]
    facts = "".join(f"<div><dt>{e(a)}</dt><dd>{e(str(b))}</dd></div>" for a, b in facts)
    amen = ""
    if H["amenities"]:
        amen = f'<div class="amenities"><h3>{e(t["am_h"])}</h3><ul>' + "".join(f"<li>{e(t['am'][a])}</li>" for a in H["amenities"]) + "</ul></div>"
    shots = ["horizon", "pool", "garden", "terrace"]
    day = "".join(
        f'<article class="moment">{photo(t, up, s, "100vw" if i == 0 else "(min-width: 48rem) 33vw, 100vw")}'
        f"<div><h3>{e(a)}</h3><p><strong>{e(b)}.</strong> {e(c)}</p></div></article>"
        for i, (s, (a, b, c)) in enumerate(zip(shots, t["day"])))
    reviews = ""
    if REVIEWS:
        reviews = f'<section class="band reviews"><h2 class="display">{e(t["rev_h"])}</h2><div class="reviews__list">' + "".join(
            f'<figure><blockquote lang="{e(r["lang"])}"><p>{e(r["text"])}</p></blockquote><figcaption>{e(r["author"])}, {e(r["date"])}</figcaption></figure>'
            for r in REVIEWS) + "</div></section>"
    table = ""
    if SEASONS:
        rows = "".join(f'<tr><th scope="row">{period(t, s["from"], s["to"])}</th><td>{euro(t, s["week"])}</td><td>{e(t["nights_n"].format(n=s["min_nights"]))}</td></tr>'
                       for s in SEASONS)
        table = f'<table class="rates"><caption>{e(t["season_cap"])}</caption><thead><tr><th scope="col">{e(t["period"])}</th><th scope="col">{e(t["week"])}</th><th scope="col">{e(t["nights"])}</th></tr></thead><tbody>{rows}</tbody></table>'
    extras = ""
    if price: extras += f'<p class="price">{price}</p>'
    if P["min_nights"] and not SEASONS:
        extras += f'<p>{e(t["nights"])}: {e(t["nights_n"].format(n=P["min_nights"]))}</p>'
    if P["included"]:
        extras += f'<p>{e(t["inc"])} {e(", ".join(inline(t, a) for a in P["included"]))}.</p>'
    steps = "".join(f"<li><h3>{e(a)}</h3><p>{e(b)}</p></li>" for a, b in t["steps"])
    reply = f'<p>{e(t["reply"].format(h=C["reply_hours"]))}</p>' if C["reply_hours"] else ""
    links = {"Torre Guaceto": t["slug"]["torre"]}
    places = "".join(f'<li><h3>{f"<a href={chr(34)}{links[a]}{chr(34)}>{e(a)}</a>" if a in links else e(a)}</h3><p>{e(b)}</p></li>' for a, b in t["places"])
    chart = "".join(
        f'<tr><th scope="row">{t["months"][m-1]}</th><td class="sea"><i style="--v:{s/30:.2f}"></i><span>{num(s)}°</span></td>'
        f'<td class="air"><i style="--v:{a/30:.2f}"></i><span>{num(a)}°</span></td></tr>' for m, s, a in SEA)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in t["faq"])
    opt = f' <small>({e(t["optional"])})</small>'

    def field(i, label, typ, extra="", optional=False, wide=False):
        return (f'<div class="field{" field--wide" if wide else ""}"><label for="{i}">{e(label)}{opt if optional else ""}</label>'
                f'<input id="{i}" name="{i}" type="{typ}" {extra} aria-describedby="{i}-error"><p class="error" id="{i}-error" hidden></p></div>')

    about = ""
    if SALE:
        about = (f'<fieldset class="field--wide choices" data-about hidden><legend>{e(t["about"])}</legend>'
                 f'<label><input type="radio" name="about" value="stay" checked> {e(t["about_stay"])}</label>'
                 f'<label><input type="radio" name="about" value="purchase"> {e(t["about_buy"])}</label></fieldset>')
    closed = "" if C["form_endpoint"] or WA or C["email"] else f'<p class="field--wide notice">{e(t["closed"])}</p>'
    main_send = t["send"] if C["form_endpoint"] else t["send_wa"] if WA else t["send_mail"] if C["email"] else t["send"]
    second = f'<button class="button button--line" type="button" data-send-wa>{e(t["send_wa"])}</button>' if WA and C["form_endpoint"] else ""
    settings = json.dumps(dict(endpoint=C["form_endpoint"], whatsapp=WA, email=C["email"], text=t["js"],
                               labels={k: t[k] for k in ("arrival", "departure", "guests", "name", "email", "phone", "message")}),
                          ensure_ascii=False).replace("</", "<\\/")
    guests_attr = f'inputmode="numeric" min="1" max="{n}" step="1"'
    body = f"""
    <section class="hero" id="top" data-hero>
      <div class="hero__image">{photo(t, up, 'piscina-notte', eager=True, zoom=False)}</div>
      <h1>{e(t['h1'])}</h1>
      <div class="hero__sill">
        <div class="hero__text"><p>{e(t['hero'])}</p>{f'<p class="price">{price}</p>' if price else ''}</div>
        <form class="quick" action="#contact" data-quick>
          <div><label for="q-arrival">{e(t['arrival'])}</label><input id="q-arrival" type="date" data-copy-to="arrival"></div>
          <div><label for="q-departure">{e(t['departure'])}</label><input id="q-departure" type="date" data-copy-to="departure"></div>
          <div class="quick__guests"><label for="q-guests">{e(t['guests'])}</label><input id="q-guests" type="number" {guests_attr} data-copy-to="guests"></div>
          <button class="button" type="submit">{e(t['cta'])}</button>
        </form>
        <div class="hero__actions"><a class="button" href="#contact">{e(t['cta'])}</a>{wa_link(t)}</div>
      </div>
    </section>

    <section class="house" id="house">
      <div class="band split">
        <h2 class="display">{e(t['house_h'])}</h2>
        <div class="text"><p class="lead">{e(t['house_lead'])}</p><p>{e(t['house_p'])}</p></div>
      </div>
      <div class="house__photo">{photo(t, up, 'villa-ulivi-mare')}</div>
      <div class="band"><dl class="facts">{facts}</dl>{amen}</div>
      <!-- INTERNI: quando hai le foto, salvale in assets/images e aggiungile qui in tools/build.py -->
    </section>

    <section class="band day" id="day">
      <h2 class="display">{e(t['day_h'])}</h2>
      <div class="moments">{day}</div>
    </section>
    {reviews}
    <section class="booking" id="price">
      {photo(t, up, 'facade')}
      <div class="band">
        <div class="split"><h2 class="display">{e(t['price_h'])}</h2><div class="text"><p class="lead">{e(t['price_p'])}</p>{extras}</div></div>
        {table}
        <ol class="steps">{steps}</ol>
        <div class="booking__end"><a class="button" href="#contact">{e(t['cta'])}</a>{wa_link(t)}{reply}</div>
      </div>
    </section>

    <section class="band where" id="where">
      <div class="split"><h2 class="display">{e(t['where_h'])}</h2><p class="lead text">{e(t['where_p'])}</p></div>
      <ol class="route"><li>{e(t['airport'])}</li><li class="route__time">{e(t['min15'])}</li><li class="route__villa">{e(t['villa'])}</li><li class="route__time">{e(t['min15'])}</li><li>Ostuni</li></ol>
      <ul class="places">{places}</ul>
      <p><a class="link" href="{t['slug']['week']}">{e(t['guide_week'])}</a></p>
    </section>

    <section class="season" id="season">
      <div class="band split">
        <div class="text"><h2 class="display">{e(t['season_h'])}</h2><p class="lead">{e(t['season_p'])}</p></div>
        <div><table class="chart"><caption>{e(t['chart_cap'])}</caption><thead><tr><th scope="col">{e(t['month'])}</th><th scope="col">{e(t['sea'])}</th><th scope="col">{e(t['air'])}</th></tr></thead><tbody>{chart}</tbody></table>
        <p class="hint"><a href="https://climatestotravel.com/climate/italy/salento">{e(t['source'])}</a></p></div>
      </div>
    </section>

    <section class="band split" id="questions">
      <h2 class="display">{e(t['faq_h'])}</h2>
      <div class="faq">{faq}</div>
    </section>

    <section class="contact" id="contact" data-contact>
      <div class="band split">
        <div class="text"><h2 class="display">{e(t['form_h'])}</h2><p class="lead">{e(t['form_p'])}</p>{reply}<div class="contact__photo">{photo(t, up, 'drive', '(min-width: 64rem) 34vw, 1px')}</div></div>
        <form class="form" novalidate data-form>
          {closed}
          {about}
          {field('arrival', t['arrival'], 'date', optional=True)}
          {field('departure', t['departure'], 'date', optional=True)}
          {field('guests', t['guests'], 'number', guests_attr, optional=True, wide=True)}
          {field('name', t['name'], 'text', 'autocomplete="name" required maxlength="120"')}
          {field('email', t['email'], 'email', 'autocomplete="email" inputmode="email" required maxlength="160"')}
          {field('phone', t['phone'], 'tel', 'autocomplete="tel" maxlength="40"', optional=True, wide=True)}
          <div class="field field--wide"><label for="message">{e(t['message'])}{opt}</label><textarea id="message" name="message" rows="3" maxlength="4000" aria-describedby="message-hint"></textarea><p class="hint" id="message-hint">{e(t['message_hint'])}</p></div>
          <div class="trap" aria-hidden="true"><label for="company">{e(t['trap'])}</label><input id="company" name="_gotcha" type="text" tabindex="-1" autocomplete="off"></div>
          <div class="field--wide form__end">
            <div class="form__buttons"><button class="button" type="submit" data-submit>{e(main_send)}</button>{second}</div>
            <p class="hint">{e(t['privacy_note'])} <a href="{t['slug']['privacy']}">{e(t['privacy_link'])}</a></p>
            <div class="status" role="status" tabindex="-1" data-status hidden><p class="status__title"></p><p class="status__text"></p><button type="button" class="link" data-copy>{e(t['js']['copy'])}</button></div>
            <noscript><p>{e(t['nojs'])}</p></noscript>
          </div>
        </form>
      </div>
    </section>
    <dialog class="viewer" data-viewer><img alt=""><div class="viewer__bar"><p></p><div><button type="button" data-prev>{e(t['js']['prev'])}</button><button type="button" data-next>{e(t['js']['next'])}</button><button type="button" data-close>{e(t['close'])}</button></div></div></dialog>
    <script type="application/json" id="settings">{settings}</script>"""
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": EN["brand"], "alternateName": [x["brand"] for x in RAW]},
        {"@type": "WebPage", "url": url(t, "home"), "name": t["title"], "inLanguage": t["lang"], "dateModified": TODAY,
         "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": BASE + "#villa"}},
        house_ld(t),
        {"@type": "FAQPage", "inLanguage": t["lang"], "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}]}
    return shell(t, "home", t["title"], t["desc"], body, graph, sticky=True)


def article(t, page, title, desc, h1, lead, image, inner):
    up = "../" if t["dir"] else ""
    body = f"""
    <div class="band split page__intro"><h1 class="display">{e(h1)}</h1><p class="lead text">{e(lead)}</p></div>
    <div class="page__photo">{photo(t, up, image, eager=True, zoom=False)}</div>
    {inner}"""
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t["brand"], "item": url(t, "home")},
        {"@type": "ListItem", "position": 2, "name": title, "item": url(t, page)}]}
    node = {"@type": "WebPage" if page == "sale" else "Article", "headline": h1, "description": desc, "inLanguage": t["lang"],
            "url": url(t, page), "image": f"{BASE}assets/images/{image}.jpg", "dateModified": TODAY}
    if page != "sale":
        node["author"] = {"@type": "Organization", "name": t["brand"], "url": url(t, "home")}
    return shell(t, page, title, desc, body, {"@context": "https://schema.org", "@graph": [node, crumbs]}, index=page not in HIDDEN)


def stay(t):
    price = f'<p class="price">{e(t["from_price"].format(p=euro(t, P["from_week"])))}</p>' if P["from_week"] else ""
    return (f'<section class="stay"><div class="band split"><h2 class="display">{e(t["stay_h"])}</h2><div class="text"><p class="lead">{e(t["stay_p"])}</p>{price}'
            f'<div class="booking__end"><a class="button" href="./#contact">{e(t["cta"])}</a>{wa_link(t)}</div></div></div></section>')


def sections(items):
    return "".join(f"<h2>{e(a)}</h2>{b}" for a, b in items)


def torre(t):
    inner = f'<div class="band prose">{sections(t["torre"])}<p><a class="link" href="{t["slug"]["week"]}">{e(t["guide_week"])}</a></p></div>' + stay(t)
    return article(t, "torre", t["torre_t"], t["torre_d"], t["torre_h"], t["torre_lead"], "horizon", inner)


def week(t):
    days = "".join(f'<li><p>{e(t["day_n"].format(n=i))}</p><div><h2>{e(a)}</h2><p>{e(b)}</p></div></li>' for i, (a, b) in enumerate(t["week_days"], 1))
    inner = (f'<ol class="band week">{days}</ol><div class="band prose">{sections(t["week_more"])}'
             f'<p><a class="link" href="{t["slug"]["torre"]}">{e(t["guide_torre"])}</a></p></div>' + stay(t))
    return article(t, "week", t["week_t"], t["week_d"], t["week_h"], t["week_lead"], "garden", inner)


def sale(t):
    inner = f'<div class="band prose">{sections(t["sale"])}<p><a class="button" href="./?about=purchase#contact">{e(t["sale_cta"])}</a></p></div>'
    return article(t, "sale", t["sale_t"], t["sale_d"], t["sale_h"], t["sale_lead"], "villa-ulivi-mare", inner)


def privacy(t):
    """Leaves out any sentence whose detail is missing from villa.toml: no placeholders in public."""
    vals = dict(owner=L["owner"], address=L["address"], provider=L["form_provider"], retention=L["retention"],
                email=L["privacy_email"] or C["email"] or t["priv_form"])
    inner = ""
    for title, text in t["priv"]:
        # A full stop followed by a capital ends a sentence; "Art. 6 Abs. 1 lit. b" and "Inc." do not.
        parts = re.split(r"(?<=[^.]{12}\.) (?=[A-ZÀÉ])", text)
        text = " ".join(x for x in parts if all(vals[k] for k in re.findall(r"{(\w+)}", x)))
        if "{owner}" in parts[0] and not (vals["owner"] and vals["address"]):
            continue
        if text:
            inner += f"<h2>{e(title)}</h2><p>{e(text.format(**vals))}</p>"
    body = f'<div class="band prose policy"><h1 class="display">{e(t["privacy_link"])}</h1><p>{e(t["priv_updated"])}: {e(L["policy_date"] or TODAY)}</p>{inner}</div>'
    return shell(t, "privacy", f'{t["privacy_link"]} | {t["brand"]}', t["privacy_note"], body, None, index=False)


def write(path, text):
    (ROOT / path).parent.mkdir(exist_ok=True)
    (ROOT / path).write_text(re.sub(r"\n[ \t]*(?=\n)", "", text), "utf-8")


PAGES = dict(home=home, torre=torre, week=week, privacy=privacy, **({"sale": sale} if SALE else {}))
for t in LANGS:
    for page, make in PAGES.items():
        write(t["dir"] + (t["slug"][page] or "index.html"), make(t))
    if not SALE:
        (ROOT / t["dir"] / t["slug"]["sale"]).unlink(missing_ok=True)

nf = shell(EN, "privacy", f'{EN["nf_h"]} | {EN["brand"]}', EN["nf_p"],
           '<div class="band prose policy">' + "".join(f'<h{1 if x is EN else 2} lang="{x["lang"]}">{e(x["nf_h"])} <a href="{x["dir"] or "./"}">{e(x["nf_p"])}</a></h{1 if x is EN else 2}>' for x in LANGS) + "</div>",
           None, index=False)
# In a 404 every address must be absolute, and the language links go to the home pages.
nf = nf.replace("<head>", f'<head>\n  <base href="{BASE}">', 1).replace('href="#main"', f'href="{BASE}404.html#main"')
for x in LANGS:
    nf = nf.replace(f'href="{x["dir"]}{x["slug"]["privacy"]}" lang=', f'href="{x["dir"] or "./"}" lang=')
write("404.html", nf)

urls = "".join(
    f"  <url><loc>{url(t, p)}</loc><lastmod>{TODAY}</lastmod>"
    + "".join(f'<xhtml:link rel="alternate" hreflang="{x["lang"]}" href="{url(x, p)}"/>' for x in LANGS)
    + f'<xhtml:link rel="alternate" hreflang="x-default" href="{url(EN, p)}"/></url>\n'
    for p in PAGES if p not in HIDDEN for t in LANGS)
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n")
host = BASE.split("/")[2]
if BASE == f"https://{host}/" and not host.endswith("github.io"):
    write("CNAME", host + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")

blocking, useful = [], []
if not (C["form_endpoint"] or WA or C["email"]): blocking.append("contact: nessun contatto attivo, il sito NON può ricevere richieste")
if not L["cin"]: blocking.append("legal.cin: manca il codice CIN")
if not all(L[k] for k in ("owner", "address", "privacy_email", "retention", "policy_date")): blocking.append("legal: informativa privacy incompleta")
if C["form_endpoint"] and not L["form_provider"]: blocking.append("legal.form_provider: indica chi recapita il modulo")
if not H["bedrooms"] or not H["bathrooms"]: useful.append("house: camere e bagni")
if not H["amenities"]: useful.append("house.amenities: servizi (aria condizionata, Wi-Fi...)")
if not P["from_week"] and not SEASONS: useful.append("price: almeno il prezzo di partenza")
if not REVIEWS: useful.append("review: recensioni vere")
print(f"Scritte {len(PAGES) * 4 + 1} pagine per {BASE}")
if blocking: print("\nDA COMPLETARE PRIMA DI PUBBLICARE\n  - " + "\n  - ".join(blocking))
if useful: print("\nFA AFFITTARE DI PIÙ\n  - " + "\n  - ".join(useful))
