# A Villa in Puglia

A static website in HTML, CSS and plain JavaScript. No framework, no build step, no cookies and nothing loaded from other companies' servers.

To look at it on your computer, run `python3 -m http.server` in this folder and open `http://localhost:8000`.

## Files

```
index.html, torre-guaceto.html, puglia-itinerary.html, villa-for-sale.html, privacy.html
fr/  de/  it/           the same five pages in French, German and Italian
404.html                shown for wrong addresses
css/styles.css          colours, type and every section, written for phones
css/responsive.css      changes for larger screens
js/config.js            settings: form address, contact email, WhatsApp
js/messages.js          form and viewer messages, in four languages
js/main.js              header, menu, phone button, language offer
js/day.js               the four moments of the day
js/animations.js        the opening movement of the photographs
js/gallery.js           full-screen photograph viewer
js/contact.js           form checks and sending
assets/                 photographs, fonts (open licence, included), icon
tools/content/          all the texts, one file per language
tools/build.py          optional: writes the pages from those texts
tools/prepare-images.py optional: prepares new photographs
robots.txt, sitemap.xml for search engines
```

## The design in brief

- **Purpose.** Holiday rental to an international audience. The home page has one request, "Ask for your dates", in the blue of the lit pool, and that blue is used for little else. The sale has its own page, so that guests are not left wondering whether the house will still be there in August.
- **Position.** A contemporary house on one level, in an area of restored trulli and masserie, halfway between the airport and Ostuni and near Torre Guaceto.
- **Lines.** The house is one long horizontal line, so the site is built from horizontal bands, a wide low serif and no rounded corners.
- **Colours** are variables at the top of `css/styles.css`.

## Replacing photographs

**Simplest way:** keep the same file names and shapes, and overwrite the files in `assets/images`. Each photograph has one `.jpg` (also used by the full-screen viewer) and one or more `.webp` versions, where the number is the width in pixels.

**With the helper:** name your originals `poolnight`, `facade`, `garden`, `pool`, `drive` and `horizon` (`.jpg` or `.png`), put them in one folder outside this project, then:

```
pip install pillow
python tools/prepare-images.py path/to/that/folder
```

It writes every crop and size, and removes GPS data. The crops are listed at the top of the script. Larger originals also give larger files, for example `piscina-notte-2400.webp`: add them to the matching `srcset` in the pages. If the shape of a picture changes, update its `width` and `height`. If the subject changes, update its `alt` text in both languages.

| Original | Used for | Best photograph |
|---|---|---|
| poolnight | cover, link preview | the lit pool and terrace at night, with open sky at the top right for the headline |
| facade | full-width picture after the house section | the full width of the house at night |
| horizon | the house, morning, Torre Guaceto guide | house, olive trees and sea from above |
| pool | afternoon, private sale | house and pool from above |
| garden | evening | sunset from the garden |
| drive | night | the lit drive |

An interiors block is ready in every home page: search for `INTERIORS`. Upload only the web versions of the photographs to this repository, never the originals.

## Updating the text

Two ways. Choose one and stay with it, because the second overwrites the first.

- **By hand:** edit the HTML pages directly, and repeat the change in each language.
- **With the script:** edit the texts in `tools/content/en.py`, `fr.py`, `de.py` and `it.py`, then run `python3 tools/build.py`. It rewrites every page, the sitemap, and the links between languages. Nothing to install.

**Facts about the house.** Guests ask first about bedrooms, bathrooms, air conditioning, Wi-Fi and pool size. Add them to `facts` as soon as they are confirmed.

**Adding a language:** copy `tools/content/en.py` to a new file, translate it, change `lang`, `dir`, `locale`, `label` and `slug`, add it to `LANGS`, `CODES` and the `names` list in `tools/build.py`, add a block to `js/messages.js` and a line to `offers` in `js/main.js`.

## Turning on email

A static website cannot send email by itself. Until a service is connected, the form tells visitors that nothing was sent. It never shows a false confirmation.

**With Formspree**

1. Create an account at formspree.io and a new form that delivers to your address.
2. Copy its address, which looks like `https://formspree.io/f/abcdwxyz`.
3. Paste it into `js/config.js`:
   ```js
   enquiryEndpoint: 'https://formspree.io/f/abcdwxyz',
   ```
4. Publish, send yourself a test enquiry and confirm that it arrives. Check the spam folder too.
5. In Formspree, restrict the form to your domain and turn on spam filtering. Name Formspree in the privacy policy.

The form address is public by design. Never put a password or secret key in `config.js`.

**With your own endpoint** (Cloudflare Worker, Netlify or AWS function): use its address in the same place. It receives a `POST` with form data and must answer with a 2xx status only when the email has been accepted, must allow your domain through CORS, and must check every field again on the server.

Fields sent: `enquiry_type`, `arrival`, `departure`, `guests`, `country`, `name`, `email`, `phone`, `message`, `privacy_consent`, `language`, `_subject`, and `_gotcha`. The last is a hidden spam trap that must be empty.

`contactEmail` in `config.js` is optional. If set, visitors are offered it when sending fails. It also becomes visible to spammers. `whatsapp` works the same way: set it and a WhatsApp link appears next to the send button.

## Publishing on GitHub Pages

1. On github.com choose **New repository**. A public repository works on the free plan.
2. Choose **uploading an existing file**, drag in everything inside this folder (not the folder itself) and choose **Commit changes**. `index.html` must be at the top level.
3. Open **Settings**, then **Pages**. Under **Source** choose **Deploy from a branch**, then branch `main` and folder `/ (root)`, and save.
4. After a minute or two the address appears on that page.
5. For your own domain, enter it under **Custom domain**, follow GitHub's DNS instructions and tick **Enforce HTTPS**.

A public repository is visible to everyone, including its history.

## Search engines

| Page | English | French | German | Italian |
|---|---|---|---|---|
| Home | private villa with pool Puglia, villa near Ostuni sleeps 10 | location villa piscine privée Pouilles, Ostuni | Ferienvilla / Villa mit privatem Pool Apulien, Ostuni | villa con piscina Ostuni, Torre Guaceto |
| Torre Guaceto | Torre Guaceto beaches, how to visit | Torre Guaceto plages, accès | Torre Guaceto Strand, Anfahrt | Torre Guaceto spiagge, parcheggio |
| Itinerary | Puglia itinerary 7 days | itinéraire Pouilles 7 jours | Apulien Reiseroute 7 Tage | itinerario Puglia 7 giorni |
| Sale | villa for sale Puglia | villa à vendre Pouilles | Villa kaufen Apulien | villa in vendita Ostuni |

These themes come from reading competing pages, not from search volume data. After publishing, add the site to Google Search Console, submit `sitemap.xml`, and adjust to the searches that really bring visitors.

- Each language has its own pages, linked with `hreflang`. If the address of the site changes, change `BASE` in `tools/build.py` and run it.
- `robots.txt` only works at the top of a domain, so it has no effect at `name.github.io/website/`. With your own domain it does.
- Update the flight routes each spring. Those in the texts are from 2026.
- Check the Torre Guaceto guide against the reserve's official website before each season.
- The structured data contains only confirmed facts. Do not add coordinates or a street address.
