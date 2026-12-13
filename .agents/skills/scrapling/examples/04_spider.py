"""
Esempio 4: Python, Spider (framework di crawling automatico)

Scarica TUTTE le pagine di quotes.toscrape.com seguendo da solo i link "Next"
della paginazione, senza un ciclo scritto a mano sulle pagine.

Lo spider restituisce elementi strutturati (testo, autore e tag) e li esporta in JSON.

Ideale per: crawl di più pagine, scraping di un sito intero, tutto quello che
deve seguire la paginazione o i link su tante pagine.

Uscita:
  - statistiche dal vivo nel terminale durante il crawl
  - statistiche finali alla fine
  - quotes.json nella cartella corrente
"""

from scrapling.spiders import Spider, Response


class QuotesSpider(Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com/"]
    concurrent_requests = 5  # Scarica fino a 5 pagine alla volta

    async def parse(self, response: Response):
        # Estrae tutte le citazioni della pagina corrente
        for quote in response.css(".quote"):
            yield {
                "text": quote.css(".text::text").get(),
                "author": quote.css(".author::text").get(),
                "tags": quote.css(".tags .tag::text").getall(),
            }

        # Segue il pulsante "Next" verso la pagina successiva, se c'è
        next_page = response.css(".next a")
        if next_page:
            yield response.follow(next_page[0].attrib["href"])


if __name__ == "__main__":
    result = QuotesSpider().start()

    print(f"\n{'=' * 50}")
    print(f"Citazioni: {result.stats.items_scraped}")
    print(f"Richieste: {result.stats.requests_count}")
    print(f"Tempo    : {result.stats.elapsed_seconds:.2f} s")
    print(f"Velocità : {result.stats.requests_per_second:.2f} richieste/s")
    print(f"{'=' * 50}\n")

    for i, item in enumerate(result.items, 1):
        print(f"{i:>3}. [{item['author']}] {item['text']}")
        if item["tags"]:
            print(f"       Tag: {', '.join(item['tags'])}")

    # Esporta in JSON
    result.items.to_json("quotes.json", indent=True)
    print("\nEsportate in quotes.json")
