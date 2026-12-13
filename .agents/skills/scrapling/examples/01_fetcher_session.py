"""
Esempio 1: Python, FetcherSession (sessione HTTP persistente con l'impronta TLS di Chrome)

Scarica tutte le 10 pagine di quotes.toscrape.com con una sola sessione HTTP.
Non avvia nessun browser: è veloce e leggero.

Ideale per: siti statici o quasi, API, pagine che non hanno bisogno di JavaScript.
"""

from scrapling.fetchers import FetcherSession

all_quotes = []

with FetcherSession(impersonate="chrome") as session:
    for i in range(1, 11):
        page = session.get(
            f"https://quotes.toscrape.com/page/{i}/",
            stealthy_headers=True,
        )
        quotes = page.css(".quote .text::text").getall()
        all_quotes.extend(quotes)
        print(f"Pagina {i}: {len(quotes)} citazioni (stato {page.status})")

print(f"\nTotale: {len(all_quotes)} citazioni\n")
for i, quote in enumerate(all_quotes, 1):
    print(f"{i:>3}. {quote}")
