"""
Esempio 3: Python, StealthySession (browser stealth con Patchright, visibile)

Scarica tutte le 10 pagine di quotes.toscrape.com con una sessione persistente del browser stealth.
Supera da solo le protezioni anti-bot (Cloudflare Turnstile, fingerprinting e così via).

Ideale per: siti molto protetti, pagine dietro Cloudflare, siti che riconoscono Playwright.

Imposta headless=True per tenere nascosto il browser.
Aggiungi solve_cloudflare=True per risolvere da solo le sfide di Cloudflare.
"""

from scrapling.fetchers import StealthySession

all_quotes = []

with StealthySession(headless=False) as session:
    for i in range(1, 11):
        page = session.fetch(f"https://quotes.toscrape.com/page/{i}/")
        quotes = page.css(".quote .text::text").getall()
        all_quotes.extend(quotes)
        print(f"Pagina {i}: {len(quotes)} citazioni (stato {page.status})")

print(f"\nTotale: {len(all_quotes)} citazioni\n")
for i, quote in enumerate(all_quotes, 1):
    print(f"{i:>3}. {quote}")
