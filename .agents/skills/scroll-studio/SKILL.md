---
name: scroll-studio
description: Costruisce landing page, hero e sezioni con un momento guidato dallo scroll (un film a fotogrammi che avanza con la barra di scorrimento, una scena a livelli che si apre, un percorso che si disegna da solo, un rullo che scorre di lato) partendo dal sorgente completo di una build Scrolltide già pubblicata, nello stile della casa di Scrolltide, e le controlla con screenshot in più punti dello scroll su desktop e telefono. Scrive anche prompt con il sorgente completo per Lovable, Bolt, v0 e Cursor. Usala per una landing page o un hero che deve colpire allo scroll, per rifare una pagina che sembra un template, per un prompt da dare a un builder AI e quando l'utente lancia /scroll-studio.
license: MIT, vedi LICENSE.txt
metadata:
  author: scrolltide
  source: https://github.com/scrolltide/ai-studio-skill
---

# /scroll-studio

Quasi tutte le pagine fatte con l'AI scorrono come un documento: sezioni impilate, elementi che compaiono in dissolvenza. Le pagine che restano in mente hanno **un momento che lo scroll mette in scena**: una camera che si muove mentre scorri, una scena che si apre, un percorso che si disegna. Questa skill costruisce pagine così partendo dal **sorgente completo di una build Scrolltide vera e già pubblicata**, non da una sua descrizione: la fa girare, la rende dell'utente e la controlla in più punti dello scroll, non solo in cima.

Leggi in quest'ordine e solo quello che serve al passo: questo file → `references/library.md` → la build che scegli → `references/house-style.md` prima di cambiare il look → un pattern di `references/patterns/` se ti serve → `references/checks.md` quando controlli.

## 1. Fissa il brief

Decidi in fretta e scrivi in una riga cosa hai deciso, invece di fare un giro di domande:

- **Chi e cosa**: l'attività o la persona e il visitatore che la pagina deve conquistare.
- **Il momento dello scroll**, in una frase: "scorrendo, la camera passa dalla vetrina all'orologio sul bancone". Se il brief non ne ha uno, proponilo tu.
- **Atmosfera** in tre parole.
- **Dove va**:
  - un progetto esistente (un `package.json`, un framework): costruisci lì dentro, con il suo stack;
  - nessun progetto e Node disponibile: un progetto nuovo Vite + React, come le build della libreria;
  - nessun passo di build voluto, o niente Node: un solo `index.html` autosufficiente fatto con i pattern;
  - un prompt per un altro builder: segui `references/handoff.md` invece di costruire.
- **Ambito**: una pagina intera, a meno che l'utente non abbia chiesto solo un hero o una sezione.

Chiedi solo quello che non puoi inventare e senza cui non puoi andare avanti, per esempio il nome vero di un'attività vera. Non inventare mai prezzi, recensioni o numeri di clienti di un'azienda reale: usa un segnaposto riconoscibile.

## 2. Scegli la build di partenza

Apri `references/library.md` e scegli la build con il momento dello scroll e la forma più vicini al brief: l'argomento conta meno di tutto. Scaricala in `.scroll-studio/` nella radice del progetto con il comando che trovi lì, aggiungi `.scroll-studio/` al `.gitignore` del progetto e leggila tutta. Le build non sono nel kit: la loro licenza permette di usarle per i siti dell'utente e dei suoi clienti, non di ridistribuirle.

Se nessuna build va bene (un sito di documentazione, una dashboard, un momento dello scroll che nessuna ha), parti da `references/patterns/INDEX.md` e `references/house-style.md`. Se la pagina chiede un mondo 3D in WebGL o un film generato da un modello video, il lavoro è di `three-js`, `scroll-film` o `scroll-world`.

Di' all'utente in una riga da quale build parti e perché, poi vai avanti.

## 3. Fai girare prima la base

Il prompt di una build chiede di ricostruirla esattamente. Fallo per primo: è la strada più veloce verso una pagina che funziona già e quello che si rompe dopo è di sicuro una modifica tua.

- Crea lo scheletro del progetto, scrivi ogni file parola per parola, scarica gli asset in `public/` come dice il prompt, installa con il suo `package.json` e avvia la pagina. `npm run build` (e `npm run lint`, dove c'è) deve finire senza errori.
- L'URL di download degli asset serve a scaricarli una volta: non deve comparire in nessun file che scrivi.
- **Dentro un progetto esistente** porta solo quello che serve: copia così come sono le cartelle `lib/` e `hooks/` della build, tieni un solo loop dello scroll (se il progetto usa già Lenis o un suo loop, guida le sezioni da quello) e metti gli asset nel suo `public/`. In Next.js i componenti dello scroll sono client component (`'use client'`). Con Tailwind v3 sposta i token `@theme` della build nella configurazione oppure limita il CSS della build alle sue sezioni.
- **Con un file solo** ricostruisci il momento dello scroll dai pattern, in HTML, CSS e JS semplici, con Lenis caricato da un CDN a versione fissa.

Guarda la base una volta (un giro veloce di `scripts/scrollshot.mjs` o un browser) prima di cambiare qualcosa.

## 4. Rendila dell'utente

Tieni la struttura, il momento dello scroll, i tempi e il livello di dettaglio. Cambia tutto quello che la rende la pagina di qualcun altro:

- **Testi**: riscrivi da capo il file dei contenuti (titolo, sottotitolo, nav, CTA, card, indicatori, footer). Il concreto batte l'ingegnoso: un numero con l'unità, un luogo vero, una promessa vera. Tieni le chiavi e la forma del file, perché i componenti le leggono.
- **Look**: palette e font nel loro unico blocco, seguendo `references/house-style.md`: un solo accento, un fondo tinto, le gamme dei caratteri e le curve della casa.
- **Media**, in quest'ordine:
  1. le foto, i filmati o i render dell'utente;
  2. generati, se hai uno strumento per immagini o video: crea i fotogrammi, i livelli o il loop che il pattern chiede (`references/patterns/film.md`, `layers.md`, `video-hero.md`), sia in orizzontale sia in verticale;
  3. gli asset della build come segnaposto, dicendo chiaramente che lo sono;
  4. nessuno: una pagina guidata dalla tipografia. Mai riquadri grigi al posto dei media.
- **Beat**: se i media nuovi hanno momenti diversi, riscrivi per loro le finestre e i beat (i passaggi della coreografia) della build. Tieni tutto quello che la sua sezione "How the page works" chiama portante.
- **Taglia** le sezioni che il brief non chiede e non aggiungerne di non richieste.

## 5. Controllala lungo tutto lo scroll

Segui `references/checks.md`: lancia `scripts/scrollshot.mjs`, apri e guarda ogni checkpoint su desktop e telefono, correggi tutto quello che blocca o non va a un checkpoint, poi i tre scostamenti peggiori dallo stile della casa. Infine rifai gli screenshot una volta. Se non puoi fare screenshot dillo: non dichiarare mai un controllo visivo che non hai fatto.

## 6. Consegna

- Dove sono i file e come si avvia la pagina (`npm install`, poi `npm run dev`).
- Tre screenshot: la cima su desktop, il checkpoint desktop in cui il momento dello scroll è al culmine e uno da telefono.
- Due righe: la build da cui sei partito e cosa hai cambiato.
- Cosa sostituire prima di pubblicare: i media segnaposto, i dati inventati e ogni modulo senza un backend dietro (i moduli delle build sono solo front-end).

## Altre richieste

- **"Migliora la mia pagina"**: prima lancia lo script dei checkpoint sulla pagina. Trova il suo momento dello scroll, o scopri che non ce l'ha. Ricostruisci la parte più debole intorno a un pattern o a una build e mostra il prima e il dopo.
- **"Aggiungi una sezione"**: riusa i token e la tipografia della pagina; un pattern per sezione.
- **"Costruisci SELENE così com'è"**: costruiscila esattamente, controllala e consegnala. Niente rebrand.

## File

- `references/library.md`: le nove build gratuite, il momento dello scroll di ognuna, cosa serve e come scaricarle.
- `references/house-style.md`: il look, misurato su 317 build Scrolltide.
- `references/patterns/`: i pattern dello scroll con il codice, a partire da `INDEX.md`.
- `references/checks.md`: come si controlla una pagina a scroll e cosa riportare.
- `references/handoff.md`: prompt con il sorgente completo per Lovable, Bolt, v0, Cursor e altri.
- `scripts/scrollshot.mjs`: screenshot ai checkpoint su desktop e telefono, più un report di QA.
