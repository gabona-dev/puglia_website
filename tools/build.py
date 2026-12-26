"""Writes the HTML pages from the texts in tools/content/.

  python3 tools/build.py

Optional: the pages can also be edited by hand. But if you do both, this
script overwrites the hand-made changes.
"""
import json, re, sys
from html import escape as e
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent / 'content'))
from en import EN
from it import IT
from fr import FR
from de import DE

BASE = 'https://gabona-dev.github.io/website/'     # change this if the site moves
DATE = '2026-12-26'
LANGS = [EN, FR, DE, IT]
CODES = {'en': 'EN', 'fr': 'FR', 'de': 'DE', 'it': 'IT'}
SEA = [15.5, 18.5, 22, 25, 26, 24, 21.5]
AIR = [18.5, 22.9, 27.1, 29.5, 29.9, 26.4, 22.1]
MAX = 37                                           # right edge of the season chart

# name: (width, height, small width, (phone width, phone height) or None)
IMG = json.loads((ROOT / 'tools' / 'images.json').read_text())


def url(L, page):
    return BASE + L['dir'] + L['slug'][page]


def up(L):
    return '../' if L['dir'] else ''


def rel(L, M, page):
    """Link from any page in language L to a page in language M."""
    return (up(L) + M['dir'] if L is not M else '') + M['slug'][page] or './'


def picture(L, name, alt, sizes='100vw', extra='loading="lazy" decoding="async"', ind=8):
    i = IMG[name]; p = up(L) + 'assets/images/' + name
    out = ['<picture>']
    if i.get('phone'):
        w, h = i['phone']
        out.append(f'  <source media="(max-width: 47.99rem)" type="image/webp" srcset="{p}-mobile-{w}.webp" width="{w}" height="{h}">')
    srcset = ', '.join(f'{p}-{w}.webp {w}w' for w in i['widths'])
    out.append(f'  <source type="image/webp" srcset="{srcset}" sizes="{sizes}">')
    out.append(f'  <img src="{p}.jpg" width="{i["w"]}" height="{i["h"]}" {extra} alt="{e(alt)}">')
    out.append('</picture>')
    return ('\n' + ' ' * ind).join(out)


def head(L, page, title, desc, graph=None, robots='index, follow, max-image-preview:large'):
    u = up(L); indexed = page != 'privacy'
    alts = ''
    if indexed:
        alts = f'\n  <link rel="canonical" href="{url(L, page)}">\n'
        alts += ''.join(f'  <link rel="alternate" hreflang="{M["lang"]}" href="{url(M, page)}">\n' for M in LANGS)
        alts += f'  <link rel="alternate" hreflang="x-default" href="{url(EN, page)}">\n'
        alts += f'''
  <meta property="og:type" content="{'website' if page == 'home' else 'article'}">
  <meta property="og:site_name" content="{e(L['brand'])}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{url(L, page)}">
  <meta property="og:image" content="{BASE}assets/images/share.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{e(L['halt'])}">
  <meta property="og:locale" content="{L['locale']}">
''' + ''.join(f'  <meta property="og:locale:alternate" content="{M["locale"]}">\n' for M in LANGS if M is not L) + '  <meta name="twitter:card" content="summary_large_image">\n'
    ld = ''
    if graph:
        ld = '\n  <script type="application/ld+json">\n' + json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1) + '\n  </script>'
    d = f'\n  <meta name="description" content="{e(desc)}">' if desc else ''
    return f'''<!DOCTYPE html>
<html lang="{L['lang']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>{d}
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#02030a">
{alts}
  <link rel="icon" href="{u}assets/icons/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="{u}assets/fonts/roboto-serif-extended.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{u}css/styles.css">
  <link rel="stylesheet" href="{u}css/responsive.css">{ld}
</head>
'''


def lang_links(L, page, full=False):
    out = []
    for M in LANGS:
        cur = ' aria-current="true"' if M is L else ''
        text = M['label'] if full else CODES[M['lang']]
        lab = '' if full else f' aria-label="{M["label"]}"'
        out.append(f'<a href="{rel(L, M, page)}" lang="{M["lang"]}" hreflang="{M["lang"]}"{lab}{cur}>{text}</a>')
    return '\n      '.join(out)


def header(L, page):
    home = '' if page == 'home' else './'
    cls = 'header' if page == 'home' else 'header header--solid header--static'
    nav = '\n      '.join(f'<a href="{home}#{i}">{n}</a>' for i, n in L['nav'])
    return f'''<body>
  <a class="skip" href="#main">{L['skip']}</a>

  <header class="{cls}" data-header>
    <a class="wordmark" href="{home or '#top'}">{L['brand']}</a>
    <nav class="nav" aria-label="{L['main']}">
      {nav}
    </nav>
    <div class="langs" role="group" aria-label="{L['langl']}">
      {lang_links(L, page)}
    </div>
    <a class="button button--small header__ask" href="{home}#contact">{L['ask']}</a>
    <button class="menu-button" type="button" aria-haspopup="dialog" data-menu-open>{L['menu']}</button>
  </header>

  <dialog class="menu" aria-label="{L['menu']}" data-menu>
    <div class="menu__top">
      <span class="wordmark">{L['brand']}</span>
      <button type="button" data-menu-close>{L['close']}</button>
    </div>
    <nav aria-label="{L['main']}">
      {nav}
      <a href="{home}#contact">{L['ask']}</a>
    </nav>
    <div class="langs">
      {lang_links(L, page, True)}
    </div>
  </dialog>
'''


def footer(L, page, scripts):
    links = [('guide', L['more'][0][1]), ('week', L['more'][1][1]), ('sale', L['forsale']), ('privacy', L['priv'])]
    li = '\n      '.join(f'<li><a href="{L["slug"][p]}">{t}</a></li>' for p, t in links)
    s = '\n'.join(f'  <script src="{up(L)}js/{x}.js" defer></script>' for x in scripts)
    viewer = '' if page != 'home' else f'''
  <dialog class="viewer" aria-label="{L['photo']}" data-viewer>
    <div class="viewer__bar">
      <p data-viewer-caption></p>
      <div>
        <button type="button" data-viewer-prev>{L['prev']}</button>
        <button type="button" data-viewer-next>{L['next']}</button>
        <button type="button" data-viewer-close>{L['close']}</button>
      </div>
    </div>
  </dialog>
'''
    return f'''
  <footer class="footer">
    <div>
      <p class="footer__name">{L['brand']}</p>
      <p>{L['foot']}</p>
      <!-- Tourist rental code (CIN): add it here as soon as you have it. -->
    </div>
    <ul>
      {li}
    </ul>
    <div class="langs">
      {lang_links(L, page, True)}
    </div>
  </footer>
{viewer}
{s}
</body>
</html>
'''


def season(L):
    pct = lambda v: f'{v / MAX * 100:.1f}%'
    num = lambda v: f'{v:g}'.replace('.', '.' if L is EN else ',')
    rows = ''.join(f'''
            <tr style="--sea: {pct(s)}; --air: {pct(a)}">
              <th scope="row">{m}</th>
              <td class="chart__sea">{num(s)}°</td>
              <td class="chart__air">{num(a)}°</td>
            </tr>''' for m, s, a in zip(L['months'], SEA, AIR))
    notes = '\n          '.join(f'<p><strong>{a}.</strong> {b}</p>' for a, b in L['snotes'])
    return f'''
    <!-- When to come -->
    <section class="season" id="{L['nav'][3][0]}">
      <div class="grid">
        <div class="season__text">
          <h2 class="display display--small">{L['set']}</h2>
          <p class="lead">{L['sel']}</p>
        </div>
        <table class="chart">
          <caption>{L['cap']}</caption>
          <thead>
            <tr><th scope="col">{L['mon']}</th><th scope="col" class="key key--sea">{L['sea']}</th><th scope="col" class="key key--air">{L['air']}</th></tr>
          </thead>
          <tbody>{rows}
          </tbody>
        </table>
        <div class="season__notes">
          {notes}
          <p class="hint"><a href="https://climatestotravel.com/climate/italy/salento">{L['srct']}</a></p>
        </div>
      </div>
    </section>
'''


def form(L):
    f = L['f']

    def field(i, attrs, cls='field', stay=False, hint=None):
        d = ' data-stay-only' if stay else ''
        h = f'\n            <p class="hint" id="{i}-hint">{hint}</p>' if hint else ''
        by = f'{i}-error' + (f' {i}-hint' if hint else '')
        lab = {'arrival': 'arr', 'departure': 'dep'}.get(i, i)
        return f'''
          <div class="{cls}"{d}>
            <label for="{i}">{f[lab]}</label>
            <input id="{i}" {attrs} aria-describedby="{by}">
            <p class="error" id="{i}-error" hidden></p>{h}
          </div>'''
    return f'''        <form class="form" method="post" novalidate data-form>
          <fieldset class="field field--wide choices">
            <legend>{f['type']}</legend>
            <label><input id="type-stay" type="radio" name="enquiry_type" value="Private stay" checked> {f['stay']}</label>
            <label><input id="type-purchase" type="radio" name="enquiry_type" value="Property purchase"> {f['buy']}</label>
            <label><input id="type-general" type="radio" name="enquiry_type" value="General information"> {f['gen']}</label>
          </fieldset>
{field('arrival', 'name="arrival" type="date"', stay=True, hint=f['hint'])}{field('departure', 'name="departure" type="date"', stay=True)}{field('guests', 'name="guests" type="number" inputmode="numeric" min="1" max="30" step="1"', stay=True)}{field('country', 'name="country" type="text" autocomplete="country-name" required maxlength="80"')}{field('name', 'name="name" type="text" autocomplete="name" required maxlength="120"')}{field('email', 'name="email" type="email" autocomplete="email" inputmode="email" required maxlength="160"')}{field('phone', 'name="phone" type="tel" autocomplete="tel" maxlength="40"', cls='field field--wide')}

          <div class="field field--wide">
            <label for="message">{f['msg']}</label>
            <textarea id="message" name="message" rows="4" required maxlength="4000" aria-describedby="message-error message-hint"></textarea>
            <p class="error" id="message-error" hidden></p>
            <p class="hint" id="message-hint">{f['mhint']}</p>
          </div>

          <!-- Spam trap: people never see this field. -->
          <div class="trap" aria-hidden="true">
            <label for="website">Leave this field empty</label>
            <input id="website" name="_gotcha" type="text" tabindex="-1" autocomplete="off">
          </div>

          <div class="field field--wide consent">
            <input id="consent" name="privacy_consent" type="checkbox" value="yes" required aria-describedby="consent-error">
            <label for="consent">{f['c1']}<a href="{L['slug']['privacy']}" target="_blank" rel="noopener">{f['c2']}</a> {f['c3']}</label>
            <p class="error" id="consent-error" hidden></p>
          </div>

          <div class="field--wide">
            <div class="form__send">
              <button class="button" type="submit" data-submit>{f['send']}</button>
              <a class="link" data-whatsapp hidden>{f['wa']}</a>
            </div>
            <div class="status" role="status" tabindex="-1" data-status hidden>
              <p class="status__title" data-status-title></p>
              <p data-status-text></p>
              <p class="status__tools" data-status-tools>
                <button type="button" class="link" data-copy>{f['copy']}</button>
                <a class="link" data-mailto hidden>{f['mail']}</a>
              </p>
            </div>
            <noscript><p>{f['nojs']}</p></noscript>
          </div>
        </form>'''


def house_data(L):
    names = {'en': ('Private pool', 'Garden'), 'it': ('Piscina privata', 'Giardino'), 'fr': ('Piscine privée', 'Jardin'), 'de': ('Privater Pool', 'Garten')}[L['lang']]
    return {'@type': 'House', '@id': BASE + '#villa', 'name': L['brand'], 'description': L['desc'], 'url': url(L, 'home'),
            'image': [f'{BASE}assets/images/{x}.jpg' for x in ('piscina-notte', 'villa-ulivi-mare', 'villa-piscina', 'giardino-tramonto', 'villa-notte')],
            'address': {'@type': 'PostalAddress', 'addressRegion': 'Puglia', 'addressCountry': 'IT'},
            'occupancy': {'@type': 'QuantitativeValue', 'maxValue': 10},
            'amenityFeature': [{'@type': 'LocationFeatureSpecification', 'name': n, 'value': True} for n in names]}


def home(L):
    n = [i for i, _ in L['nav']]; u = up(L); im = u + 'assets/images/'
    graph = [
        {'@type': 'WebSite', '@id': BASE + '#website', 'url': BASE, 'name': EN['brand'], 'alternateName': [M['brand'] for M in LANGS[1:]], 'inLanguage': [M['lang'] for M in LANGS]},
        {'@type': 'WebPage', '@id': url(L, 'home') + '#page', 'url': url(L, 'home'), 'name': L['title'], 'description': L['desc'], 'inLanguage': L['lang'], 'dateModified': DATE, 'isPartOf': {'@id': BASE + '#website'}, 'about': {'@id': BASE + '#villa'}},
        house_data(L),
        {'@type': 'FAQPage', '@id': url(L, 'home') + '#questions', 'inLanguage': L['lang'], 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in L['qa']]}]
    photos = ['ulivi-adriatico', 'villa-piscina', 'giardino-tramonto', 'viale-ulivi']
    tabs = '\n          '.join(f'<a href="#{d[0]}">{d[1]}</a>' for d in L['day'])
    chapters = ''
    for i, d in enumerate(L['day']):
        link = f'\n              <p><a class="link" href="{L["slug"]["guide"]}">{d[4]}</a></p>' if d[4] else ''
        chapters += f'''
        <article class="moment moment--{i + 1}" id="{d[0]}" data-chapter>
          <figure class="moment__photo" data-photo>
            {picture(L, photos[i], d[5], ind=12)}
          </figure>
          <div class="moment__text">
            <h3>{d[1]}</h3>
            <div>
              <h4>{d[2]}</h4>
              <p>{d[3]}</p>{link}
            </div>
          </div>
        </article>'''
    facts = '\n          '.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in L['facts'])
    essay = '\n        '.join(f'<p><strong>{a}</strong> {b}</p>' for a, b in L['essay'])
    qa = '\n          '.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in L['qa'])
    more = '\n        '.join(f'<a class="link" href="{L["slug"][p]}">{t}</a>' for p, t in L['more'])
    a, b, c = L['line']; h = IMG['piscina-notte']; pw, ph = h['phone']
    body = f'''
  <main id="main">

    <!-- Cover -->
    <section class="hero" id="top" data-hero>
      <picture class="hero__image">
        <source media="(max-width: 47.99rem) and (orientation: portrait)" type="image/webp" srcset="{im}piscina-notte-mobile-{pw}.webp" width="{pw}" height="{ph}">
        <source type="image/webp" srcset="{', '.join(f'{im}piscina-notte-{w}.webp {w}w' for w in h['widths'])}" sizes="100vw">
        <img src="{im}piscina-notte.jpg" width="{h['w']}" height="{h['h']}" fetchpriority="high" alt="{e(L['halt'])}">
      </picture>
      <h1 class="hero__title">{L['h1']}</h1>
      <div class="hero__sill">
        <div>
          <p>{L['hsub']}</p>
          <p class="hero__near">{L['hnear']}</p>
        </div>
        <div class="hero__actions">
          <a class="button" href="#contact" data-enquiry="stay">{L['ask']}</a>
          <a class="link" href="#{n[0]}">{L['cta2']}</a>
        </div>
      </div>
    </section>

    <!-- The house -->
    <section class="house" id="{n[0]}">
      <h2 class="house__title">{L['vt']}</h2>
      <div class="grid">
        <figure class="plate" data-plate data-photo>
          {picture(L, 'villa-ulivi-mare', L['valt'], '(min-width: 64rem) 66vw, 100vw', ind=10)}
        </figure>
        <p class="lead">{L['v1']}</p>
        <div class="house__text">
          <p>{L['v2']}</p>
          <p>{L['v3']}</p>
        </div>
        <dl class="facts">
          {facts}
          <!-- Add what guests ask first, as soon as you can confirm it: bedrooms, bathrooms,
               pool size, air conditioning, Wi-Fi. Copy one of the lines above for each. -->
        </dl>
      </div>
    </section>

    <!--
      INTERIORS: ready for your photographs. Save one as assets/images/interior.jpg
      (about 1600 px wide), remove the two comment markers and describe the room in the alt text.
    <figure class="plate" data-plate data-photo>
      <img src="{im}interior.jpg" width="1600" height="1067" loading="lazy" decoding="async" alt="">
    </figure>
    -->

    <!-- The day, in four moments -->
    <section class="day" id="{n[1]}">
      <div class="day__intro grid">
        <h2 class="display">{L['dt']}</h2>
        <p class="lead">{L['dl']}</p>
      </div>
      <div data-stage>
        <nav class="tabs" aria-label="{e(L['dt'])}" data-tabs>
          {tabs}
        </nav>{chapters}
      </div>
    </section>

    <!-- Where -->
    <section class="where" id="{n[2]}">
      <div class="grid where__intro">
        <h2 class="display">{L['wt']}</h2>
        <p class="lead">{L['wl']}</p>
      </div>
      <div class="route">
        <p class="route__stop">{a}</p>
        <p class="route__time">{L['mins']}</p>
        <p class="route__stop route__stop--villa">{b}</p>
        <p class="route__time">{L['mins']}</p>
        <p class="route__stop">{c}</p>
        <p class="route__near"><a href="{L['slug']['guide']}">{L['near']}</a></p>
      </div>
      <div class="essay">
        {essay}
      </div>
      <p class="where__more">
        {more}
      </p>
    </section>
{season(L)}
    <!-- The stay -->
    <section class="stays">
      <figure class="plate" data-plate data-photo>
        {picture(L, 'villa-notte', L['falt'], ind=8)}
      </figure>
      <div class="grid">
        <h2 class="display">{L['st']}</h2>
        <div class="stays__text">
          <p class="lead">{L['sl']}</p>
          <p>{L['sp']}</p>
          <a class="button" href="#contact" data-enquiry="stay">{L['ask']}</a>
        </div>
      </div>
    </section>

    <!-- Questions -->
    <section class="questions" id="{n[4]}">
      <div class="grid">
        <h2 class="display display--small">{L['qt']}</h2>
        <div class="questions__list">
          {qa}
        </div>
      </div>
    </section>

    <!-- Enquiries -->
    <section class="enquire" id="contact" data-contact>
      <div class="grid">
        <div class="enquire__intro">
          <h2 class="display">{L['ct']}</h2>
          <p class="lead">{L['cl']}</p>
          <p>{L['cp']}</p>
        </div>
{form(L)}
      </div>
    </section>
  </main>

  <p class="ask-bar" data-ask-bar><a class="button" href="#contact" data-enquiry="stay">{L['ask']}</a></p>
'''
    return head(L, 'home', L['title'], L['desc'], graph) + header(L, 'home') + body + footer(L, 'home', ['config', 'messages', 'main', 'animations', 'day', 'gallery', 'contact'])


def crumbs(L, page, name):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': L['brand'], 'item': url(L, 'home')},
        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': url(L, page)}]}


def stay_band(L):
    t, p = L['stay']
    return f'''
    <section class="stays stays--plain">
      <div class="grid">
        <h2 class="display display--small">{t}</h2>
        <div class="stays__text">
          <p class="lead">{p}</p>
          <a class="button" href="./#contact">{L['ask']}</a>
        </div>
      </div>
    </section>
  </main>
'''


def intro(d):
    return f'''
    <div class="guide__intro grid">
      <h1 class="display">{d['h1']}</h1>
      <p class="lead">{d['lead']}</p>
    </div>'''


def article(L, page, d, image, about):
    return [{'@type': 'Article', 'headline': d['h1'], 'description': d['desc'], 'inLanguage': L['lang'], 'mainEntityOfPage': url(L, page),
             'image': f'{BASE}assets/images/{image}.jpg', 'datePublished': DATE, 'dateModified': DATE,
             'author': {'@type': 'Organization', 'name': L['brand'], 'url': url(L, 'home')}, 'about': about}, crumbs(L, page, d['h1'])]


def guide(L):
    g = L['g']
    sec = '\n'.join(f'      <h2>{a}</h2>\n      {b}' for a, b in g['sec'])
    src = '\n        '.join(f'<li><a href="{h}">{t}</a></li>' for t, h in g['srcs'])
    about = {'@type': 'TouristAttraction', 'name': 'Riserva naturale di Torre Guaceto', 'url': 'https://www.riservaditorreguaceto.it/'}
    return head(L, 'guide', g['title'], g['desc'], article(L, 'guide', g, 'ulivi-adriatico', about)) + header(L, 'guide') + f'''
  <main id="main">{intro(g)}
    <figure class="guide__photo">
      {picture(L, 'ulivi-adriatico', L['day'][0][5], extra='fetchpriority="high"', ind=6)}
      <figcaption>{g['cap']}</figcaption>
    </figure>
    <div class="prose">
{sec}
      <p><a class="link" href="{L['slug']['week']}">{L['more'][1][1]}</a></p>
      <h2>{L['src']}</h2>
      <ul>
        {src}
      </ul>
      <p class="hint">{L['upd']}</p>
    </div>{stay_band(L)}''' + footer(L, 'guide', ['main'])


def week(L):
    w = L['week']
    days = ''
    for a, t, p in w['days']:
        link = ''
        if t == 'Torre Guaceto':
            link = f'\n          <p><a class="link" href="{L["slug"]["guide"]}">{L["more"][0][1]}</a></p>'
        days += f'''
      <li>
        <p class="week__day">{a}</p>
        <div>
          <h2>{t}</h2>
          <p>{p}</p>{link}
        </div>
      </li>'''
    about = {'@type': 'TouristDestination', 'name': 'Puglia'}
    return head(L, 'week', w['title'], w['desc'], article(L, 'week', w, 'giardino-tramonto', about)) + header(L, 'week') + f'''
  <main id="main">{intro(w)}
    <figure class="guide__photo">
      {picture(L, 'giardino-tramonto', L['day'][2][5], extra='fetchpriority="high"', ind=6)}
    </figure>
    <ol class="week">{days}
    </ol>
    <div class="prose">
      <h2>{w['tip']}</h2>
      <p>{w['tipp']}</p>
      <h2>{w['when']}</h2>
      <p>{w['whenp']}</p>
      <p class="hint">{L['upd']}</p>
    </div>{stay_band(L)}''' + footer(L, 'week', ['main'])


def sale(L):
    s = L['sale']
    sec = '\n'.join(f'        <h2>{a}</h2>\n        <p>{b}</p>' for a, b in s['sec'])
    graph = [{'@type': 'WebPage', 'url': url(L, 'sale'), 'name': s['title'], 'description': s['desc'], 'inLanguage': L['lang'], 'about': {'@id': BASE + '#villa'}}, house_data(L), crumbs(L, 'sale', s['title'])]
    return head(L, 'sale', s['title'], s['desc'], graph) + header(L, 'sale') + f'''
  <main id="main" class="sale">{intro(s)}
    <figure class="guide__photo">
      {picture(L, 'villa-piscina', L['day'][1][5], extra='fetchpriority="high"', ind=6)}
    </figure>
    <div class="grid sale__body">
      <figure>
        {picture(L, 'piscina-ghiaia', L['day'][1][5], '(min-width: 64rem) 45vw, 100vw', ind=8)}
      </figure>
      <div class="prose">
{sec}
        <p class="sale__cta"><a class="button" href="./?about=purchase#contact">{s['cta']}</a></p>
      </div>
    </div>
  </main>
''' + footer(L, 'sale', ['main'])


def privacy(L):
    p = L['policy']
    sec = '\n'.join(f'    <h2>{a}</h2>\n    <p>{b}</p>' for a, b in p[1:])
    return head(L, 'privacy', p[0][0] + ' | ' + L['brand'], '', None, 'noindex, follow') + f'''<!-- TEMPLATE. Fill in every [bracketed] item and have it checked by a professional before going live. -->
''' + header(L, 'privacy') + f'''
  <main id="main" class="policy">
    <h1 class="display display--small">{p[0][0]}</h1>
    <p>{p[0][1]}</p>
{sec}
  </main>
''' + footer(L, 'privacy', ['main'])


PAGES = {'home': home, 'guide': guide, 'week': week, 'sale': sale, 'privacy': privacy}

for L in LANGS:
    (ROOT / L['dir']).mkdir(exist_ok=True)
    for page, make in PAGES.items():
        (ROOT / L['dir'] / (L['slug'][page] or 'index.html')).write_text(make(L), encoding='utf-8')

# Page shown for wrong addresses. GitHub Pages serves it at any depth, hence <base>.
p404 = head(EN, 'privacy', 'Page not found | ' + EN['brand'], '', None, 'noindex').replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n  <base href="{BASE}">')
(ROOT / '404.html').write_text(p404 + f'''<body>
  <main class="policy">
    <h1 class="display display--small">This page is not here.</h1>
    <p>The villa is.</p>
    <p class="langs">{' '.join(f'<a href="{M["dir"] or "./"}" lang="{M["lang"]}">{M["label"]}</a>' for M in LANGS)}</p>
  </main>
</body>
</html>
''', encoding='utf-8')

pictures = {'home': ('piscina-notte', 'villa-ulivi-mare', 'villa-piscina', 'giardino-tramonto', 'viale-ulivi', 'villa-notte'), 'guide': ('ulivi-adriatico',), 'week': ('giardino-tramonto',), 'sale': ('villa-piscina', 'piscina-ghiaia')}
x = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
for page, ims in pictures.items():
    for L in LANGS:
        x += f'  <url>\n    <loc>{url(L, page)}</loc>\n    <lastmod>{DATE}</lastmod>\n'
        x += ''.join(f'    <xhtml:link rel="alternate" hreflang="{M["lang"]}" href="{url(M, page)}"/>\n' for M in LANGS)
        x += f'    <xhtml:link rel="alternate" hreflang="x-default" href="{url(EN, page)}"/>\n'
        x += ''.join(f'    <image:image><image:loc>{BASE}assets/images/{i}.jpg</image:loc></image:image>\n' for i in ims) + '  </url>\n'
(ROOT / 'sitemap.xml').write_text(x + '</urlset>\n', encoding='utf-8')
(ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n')
print('written', len(LANGS) * len(PAGES), 'pages')
