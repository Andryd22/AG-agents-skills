# Principi del rate limiting

> Proteggi l'API da abusi e sovraccarichi.

## Perché limitare

```text
Proteggi da:
├── Attacchi a forza bruta
├── Esaurimento delle risorse
├── Costi fuori controllo (se paghi a consumo)
└── Uso sleale
```

## Scelta della strategia

| Tipo | Come funziona | Quando |
| --- | --- | --- |
| **Token bucket** | Permette picchi, si ricarica nel tempo | La maggior parte delle API |
| **Finestra scorrevole** | Distribuzione uniforme | Limiti rigidi |
| **Finestra fissa** | Semplici contatori per finestra | Esigenze di base |

## Header della risposta

```text
Metti negli header:
├── RateLimit-Policy: "default";q=100;w=60 (100 richieste ogni 60 secondi)
├── RateLimit: "default";r=73;t=18 (73 rimaste, si azzera tra 18 secondi)
├── Retry-After: 18 insieme alla risposta 429, quando il limite è superato
└── X-RateLimit-Limit / -Remaining / -Reset solo se i client li usano già
```

`RateLimit` e `RateLimit-Policy` vengono da una bozza IETF, non ancora uno standard: scrivi nella documentazione dell'API quale formato usi.
