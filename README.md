# Villa Aura

Il sito di https://villaaura.uk in inglese, francese, tedesco e italiano. Nessun framework, nessun cookie.

## Pubblicare

Carica **il contenuto** di questa cartella nella radice del repository `puglia_website`, compreso il file `CNAME`: senza quello il dominio si scollega.

## Modificare

1. Compila `villa.toml` (contatti, camere, servizi, prezzi, CIN, recensioni). Quello che resta vuoto non compare.
2. Lancia lo script, con Python 3.11 o successivo:
   ```bash
   python3 tools/build.py
   ```
3. Carica di nuovo tutto. Non modificare gli `.html` a mano: lo script li riscrive.

Lo script aggiunge a CSS e JavaScript un codice che cambia a ogni modifica (`styles.css?v=...`). Serve a impedire che il browser unisca una pagina nuova a uno stile vecchio.

## Ricevere le richieste

In `[contact]` basta uno dei tre:

| Impostazione | Cosa succede quando l'ospite invia |
|---|---|
| `whatsapp` | si apre WhatsApp con il messaggio già scritto |
| `form_endpoint` | la richiesta arriva via email (per esempio con Formspree); il tuo indirizzo non compare |
| `email` | si apre la posta dell'ospite; l'indirizzo è pubblico |

Finché sono tutti vuoti, il sito avvisa che le richieste non sono ancora aperte.

## File

```
villa.toml               dati della casa
tools/content/*.py       testi, uno per lingua
tools/build.py           genera le pagine
tools/prepare-images.py  prepara nuove foto (richiede Pillow)
css/styles.css           aspetto
js/main.js               menu, foto, modulo
```

La pagina di vendita non è collegata alle pagine di affitto, per non allarmare gli ospiti. Si toglie con `sale_page = false`, cancellando poi i file `villa-for-sale.html`, `villa-a-vendre.html`, `villa-kaufen.html` e `villa-in-vendita.html` dal repository.
