# Esempi di Scrapling

Questi esempi fanno scraping di [quotes.toscrape.com](https://quotes.toscrape.com), un sito fatto apposta per esercitarsi. Mostrano sessioni HTTP, sessioni con il browser e spider.

Il sito di prova ha **100 citazioni su 10 pagine**. Ogni esempio segue la paginazione per raccoglierle tutte.

## Per cominciare

Controlla che Scrapling sia installato:

```bash
pip install "scrapling[all]>=0.5.3"
scrapling install
```

## Esempi

| File | Strumento | Tipo | Ideale per |
| --- | --- | --- | --- |
| `01_fetcher_session.py` | `FetcherSession` | Python, HTTP persistente | API, scraping veloce di più pagine |
| `02_browser_session.py` | `StealthySession` | Python, automazione del browser | Pagine dinamiche e SPA |
| `03_stealthy_session.py` | `StealthySession` | Python, browser stealth | Cloudflare, aggirare il fingerprinting |
| `04_spider.py` | `Spider` | Python, crawling automatico | Crawl di più pagine, scraping di un sito intero |

## Quando salire di livello

Parti dall'opzione più veloce e leggera e passa alla successiva solo se serve:

```text
get / FetcherSession
  └─ Se servono JavaScript o la gestione degli anti-bot → fetch / StealthySession
       └─ Se le pagine sono tante → Spider
```
