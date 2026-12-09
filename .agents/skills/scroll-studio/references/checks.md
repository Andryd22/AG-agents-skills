# Controllare la pagina

Una pagina a scroll può essere perfetta in cima e rotta tre schermate più giù. Controllala dove cambia: lancia lo script dei checkpoint, poi guarda ogni immagine che scatta.

```powershell
# un server di sviluppo avviato
node .agents/skills/scroll-studio/scripts/scrollshot.mjs http://localhost:5173 .scroll-studio/shots
# l'output di una build, servito dallo script
node .agents/skills/scroll-studio/scripts/scrollshot.mjs dist .scroll-studio/shots --reduced
# un file singolo
node .agents/skills/scroll-studio/scripts/scrollshot.mjs index.html .scroll-studio/shots
```

Lancialo dalla cartella del progetto, così trova il Playwright del progetto (se manca: `npm i -D playwright`, poi `npx playwright install chromium`). Senza la cartella di output scrive in `.scroll-studio/shots`. Salva `desktop-first-paint.png`, `desktop-000.png` … `desktop-100.png`, `mobile-000.png` … `mobile-100.png` e `report.json`; con `--reduced` aggiunge `reduced-000.png`, `reduced-050.png` e `reduced-100.png`, con il movimento ridotto. Alla fine stampa cosa blocca. I film lunghi vogliono più checkpoint: `--stops 0,10,20,30,40,50,60,70,80,90,100`.

Nessun browser disponibile? Dillo chiaramente e controlla il codice con gli elenchi qui sotto. Non dire mai che una pagina è stata controllata a vista se non lo è stata.

## 1. Cosa blocca: correggi tutto

Lo script ne segnala quasi tutti:

- Errori di script, errori in console, richieste fallite, errori HTTP, immagini rotte.
- Un video che non è mai diventato riproducibile.
- La pagina scorre di lato a una delle due larghezze.
- L'`<h1>` che ripiega su un font di sistema perché il web font non si è caricato.
- Un primo paint che lampeggia bianco su una pagina scura (nessun colore di fondo su `html` o `body`).
- `npm run build` (e `npm run lint`, se la build ce l'ha) che non finisce senza errori.
- Testo segnaposto rimasto ("Lorem", "Your headline", "Feature 1") o il marchio inventato della build ancora visibile da qualche parte.
- Un URL di download della libreria nel codice finito (il report elenca i media serviti da altri host).

## 2. Lo scroll: guarda ogni checkpoint

Apri gli screenshot in ordine, prima desktop poi telefono, e rispondi per ognuno:

- **Qualcosa è cambiato dal checkpoint precedente?** Il report segna i vicini identici. Dentro una scena fissata vuol dire che la scena è bloccata: la sezione non si fissa, il loop non gira o i fotogrammi non si sono caricati.
- **Il soggetto è nell'inquadratura?** Soprattutto negli screenshot da telefono: il taglio verticale, il punto focale e `object-position` servono a questo.
- **Ogni riga visibile si legge?** Sopra il film o i livelli, a tutte e due le larghezze. Niente tagliato dal viewport o dal riquadro fissato.
- **Le soste tengono?** Dove un testo o una card appartiene a un beat, almeno un checkpoint deve coglierlo tutto dentro. Se nessuno lo fa, aggiungi checkpoint dentro quella finestra (`--stops 30,33,36`) e guarda di nuovo.
- **La scena passa la mano senza strappi?** Dopo la fine di una scena fissata non ci sono fasce vuote, giunture o salti di colore. Il raccordo (`house-style.md`) deve avere già il colore della sezione successiva.
- **Movimento ridotto (`reduced-*.png`)**: si vede ogni blocco che deve vedersi; niente aspetta un'entrata che non parte mai.

Correggi tutto quello che non va a un checkpoint qualsiasi.

## 3. Lo stile della casa: correggi i tre scostamenti peggiori

Confronta la pagina con `house-style.md` e correggi le **tre** cose che lo tradiscono di più, quelle che un visitatore noterebbe per prime. I colpevoli tipici, dal più frequente:

1. Più di un colore d'accento, o bagliori colorati sulle card.
2. Titoli troppo piccoli o troppo spaziati: sotto le gamme dei `clamp` o con la spaziatura lasciata a `0`.
3. Un fondo `#000` o `#fff` puro dove la build aveva un inchiostro o una carta tinti.
4. Due cose che si muovono per attirare l'attenzione nello stesso viewport.
5. Easing predefinito (`ease`, `linear`) sulle entrate invece delle curve della casa.
6. Testo vago dove un numero o un nome preciso farebbe il lavoro.

## 4. Rifai gli screenshot

Rilancia lo script dopo le correzioni e guarda di nuovo. Un altro giro è normale. Se dopo quello qualcosa blocca ancora, di' esattamente cosa e perché invece di girare in tondo. Se qualcosa non si può correggere da qui (nessun media adatto, un font che l'utente deve acquistare), di' all'utente cosa lo risolverebbe.

## Cosa riportare

- Quali checkpoint hai guardato e quali due screenshot, uno desktop e uno da telefono, mostrano meglio il momento dello scroll.
- Cosa ha segnalato lo script e cosa hai cambiato per ogni punto.
- Cosa non hai potuto controllare e perché.
