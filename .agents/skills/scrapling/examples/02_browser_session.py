"""
Esempio 2: Python, StealthySession (automazione del browser con Playwright, visibile)

Scarica tutte le 10 pagine di quotes.toscrape.com con una sessione del browser persistente.
La finestra del browser resta aperta per tutte le richieste, così si lavora più in fretta.

Ideale per: pagine piene di JavaScript, SPA, siti che caricano il contenuto in modo dinamico.

Imposta headless=True per tenere nascosto il browser.
Imposta disable_resources=True per non caricare immagini e font e andare più veloce.
"""

from scrapling.fetchers import StealthySession

all_quotes = []

with StealthySession(headless=False, disable_resources=True) as session:
    for i in range(1, 11):
        page = session.fetch(f"https://quotes.toscrape.com/page/{i}/")
        quotes = page.css(".quote .text::text").getall()
        all_quotes.extend(quotes)
        print(f"Pagina {i}: {len(quotes)} citazioni (stato {page.status})")

print(f"\nTotale: {len(all_quotes)} citazioni\n")
for i, quote in enumerate(all_quotes, 1):
    print(f"{i:>3}. {quote}")
