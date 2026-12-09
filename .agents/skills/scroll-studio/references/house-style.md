# Lo stile della casa di Scrolltide

I numeri di questo file sono misurati, non inventati: il 23 novembre 2026 Scrolltide ha letto il sorgente di tutte le 317 build pubblicate (155 template, 124 componenti, 24 sezioni, 14 schermate di UI) e ha contato cosa usano davvero. Dove una regola è una scelta della casa e non una misura, lo dice.

Usali come valori predefiniti per tutto quello che costruisci o cambi. La build della libreria da cui parti vale più di questo file: se il suo prompt fissa un valore di proposito, tienilo.

## L'idea

**Un momento dello scroll, media veri, un fondo tranquillo.** Ogni pagina è organizzata intorno a una sola cosa che succede perché il visitatore scorre: una camera si muove, dei livelli si aprono, un percorso si disegna, un rullo scorre di lato. Tutto il resto della pagina resta abbastanza fermo perché quella cosa si legga.

Dai un nome al momento in una frase prima di costruire ("scorrendo, la camera sale dalla piscina all'anello"). Se non ci riesci, la pagina non ne ha ancora uno.

## Fondo

Il colore della pagina è il palco su cui stanno i media, mai una decorazione.

- **Il fondo scuro è inchiostro, non nero.** Delle 61 build scure, 38 tingono di freddo il loro quasi-nero (`#04050a`, `#05070c`, `#07080b`, `#03060a`) e solo 5 usano il `#000000` puro.
- **Il fondo chiaro è carta, non bianco.** Delle 57 build chiare, 47 sono pietra calda (`#e9e1d3`, `#efe9df`, `#f2eee6`, `#ebe8e1`) e 1 usa il `#ffffff` puro.
- Scuro e chiaro sono quasi alla pari nella libreria (61 contro 57 build che fissano un colore di pagina), quindi scegli in base al marchio, non per abitudine.
- **Passa la mano con un raccordo.** Quando una scena fissata finisce, il suo ultimo livello porta sotto di sé un blocco pieno del colore della sezione successiva, così la scena sale via e la pagina continua senza giunture.
- Metti il fondo su `html` e `body` nella prima regola CSS, così niente lampeggia prima che venga dipinto.

## Accento

Regola della casa: **un solo colore d'accento per pagina.** Usalo sulle piccole parti che lavorano: un occhiello, un pallino di stato, una barra di avanzamento, la parola evidenziata, un anello di focus. Card e pannelli restano neutri, grafite sullo scuro o pietra sul chiaro, con un leggero riflesso interno. Dai la ricchezza ai media, non a velature di colore.

Non dare mai a ogni card o riquadro un suo bagliore colorato: una fila di bagliori arancio, viola e menta negli angoli sembra riempitivo generato. Non usare mai un gradiente dal viola al blu come immagine della pagina.

## Tipografia

Misurata sulle build che caricano web font:

| Ruolo | Cosa usa la libreria | Quota |
| --- | --- | --- |
| Testo e UI | Inter | 68% delle build |
| Display con carattere | Satoshi, Michroma, Bodoni Moda, Playfair Display, Archivo, Fraunces, Anton | varia con il marchio |
| La parola serif | Instrument Serif corsivo | 17% |
| Indicatori ed etichette | JetBrains Mono, Geist Mono, IBM Plex Mono, Martian Mono | 13% e oltre |

- **Una o due famiglie** nel 70% delle build. Tre quando sono display, testo e un mono per gli indicatori.
- **La parola serif.** In un titolo sans, componi in un serif corsivo la sola parola che fa il lavoro ("Non *macchine*", "un piccolo *teatro*"). Una parola, non una frase.
- **Le dimensioni display** sono fluide. I `clamp` più comuni: titoli di sezione `clamp(…, 5vw, 64px)`; hero da `clamp(…, 6vw, 80px)` a `clamp(…, 8vw, 104px)`.
- **Un wordmark che deve andare da bordo a bordo si dimensiona misurando, non con `vw`.** Misuralo a una dimensione di prova e scalalo al contenitore (`patterns/type.md`): con le larghezze di avanzamento dei font, le stime in `vw` sbordano o restano corte.
- **Spaziatura (tracking)**: corpo e UI `-0.01em`; display da `-0.02em` a `-0.04em`; etichette mono maiuscole `+0.08em`, `+0.14em`, `+0.16em` o `+0.2em`.
- **Interlinea**: display a `1`; display enormi da `0.9` a `0.95`; corpo da `1.5` a `1.6`.
- I numeri che cambiano (contatori, orologi, prezzi) hanno `font-variant-numeric: tabular-nums`.

## Forma

- **Le azioni sono pillole**: `border-radius: 999px` è di gran lunga il raggio più usato nella libreria.
- **Le card stanno a 28px.** È il secondo raggio più usato e la forma della casa per le card.
- **Le parti tecniche sono nette**: 2–6px per tag, cornici da HUD, fotogrammi e chip di dati.
- Dentro un contenitore arrotondato, il raggio di una forma interna è il raggio esterno meno lo spazio fra le due, oppure zero.

## Movimento

Movimento a tempo (entrate, hover, cambi di stato):

| Uso | Curva | Perché |
| --- | --- | --- |
| Entrate e rivelazioni | `cubic-bezier(0.16, 1, 0.3, 1)` | La curva più usata nella libreria (52 build) |
| Entrate più morbide | `cubic-bezier(0.22, 1, 0.36, 1)` | La seconda più usata (44) |
| Scatti, interruttori, spunte | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Molla che va oltre e torna (27) |
| Cambi di tappa e di card | `cubic-bezier(0.2, 0.7, 0.1, 1)` | Assestamento rapido (27) |
| Fogli e cambi di stato | `cubic-bezier(0.65, 0, 0.35, 1)` | Simmetrica in entrata e in uscita (13) |

Durate, dalla più frequente: **200 ms** per gli hover; **250–400 ms** per gli stati della UI; **600–800 ms** per le entrate; **1,2–1,6 s** per le grandi rivelazioni e l'uscita dei preloader.

Il movimento guidato dallo scroll è diverso: non ha durata. È **aritmetica sull'avanzamento dello scroll**: ogni beat è un intervallo di avanzamento, addolcito con `easeOutCubic` o `smoothstep` dentro il suo intervallo (`patterns/engine.md`). Non mettere mai una transizione CSS su una proprietà che lo scroll scrive a ogni frame.

## Scroll

- **Un solo loop rAF guida la pagina.** Il 63% delle build fa girare un suo loop `requestAnimationFrame`; le build a scroll fanno avanzare Lenis da lì (`lerp: 0.09`) e lasciano che ogni sezione legga il proprio avanzamento e scriva gli stili direttamente. Lo scroll non passa mai dallo stato del framework. ScrollTrigger compare nell'1% delle build e `useScroll` di Motion nel 2%: qui lo scroll non si fa così.
- **Lunghezza delle scene**: un film a scroll completo dura quasi sempre **600vh** (50 build). Un singolo beat fissato dura **200–450vh** (l'hero di SELENE 440, la sua traiettoria 380, il suo rullo 340). Usa `svh` per l'altezza delle scene, così le barre dei browser mobili non ridimensionano la scena a metà scroll.
- **Fotogrammi, non video, per lo scrub.** 62 build fanno lo scrub di una sequenza di fotogrammi su canvas, 13 di un `<video>`. Scrivere `currentTime` a ogni tick produce seek asincroni che saltano con lo scroll veloce; un fotogramma decodificato è un indice di un array (`patterns/film.md`).
- **Rampe di velocità nei film lunghi.** Mappa l'avanzamento dello scroll sul tempo del film con una curva monotona: i tratti piatti si fermano sui beat che contano, quelli ripidi viaggiano.
- **Una sola cosa pesante per viewport.** Un film a fotogrammi, una scena WebGL o una scena a livelli, non due insieme.

## Media

- **Scarica, mai in hotlink.** Ogni asset sta nel `public/` del progetto e viaggia con lui. L'URL di download di una build della libreria non deve comparire nel codice finito.
- **Due tagli di tutto quello che riempie lo schermo**: `d` (orizzontale) e `m` (verticale), scambiati con `<picture>` o in base alle proporzioni, così i telefoni hanno una composizione e non un ritaglio.
- **I livelli si ritagliano da un unico render**, così hanno tutti lo stesso taglio e restano allineati a ogni viewport (`patterns/layers.md`).
- **WebP per fotogrammi e livelli; MP4 H.264 più WebM VP9 per i video in loop**, con un poster.
- Le immagini generate vanno bene. Se il marchio è reale, dillo sulla pagina.

## Testi

- **Tutti i testi in un solo file dei contenuti** (`src/content.ts` nelle build della libreria), così un rebrand tocca un file solo.
- **Numeri precisi con le unità** dicono più degli aggettivi: "384.400 km", "481 fotogrammi", "Due commissioni aperte quest'inverno".
- **Gli indicatori dal vivo** danno grana alla pagina: un orologio di missione, un'elevazione in gradi, un'ora locale, un conto alla rovescia. Mono, piccoli, spaziati, con opacità ridotta.
- I titoli sono brevi, con un a capo dove il pensiero si spezza. I pulsanti dicono cosa succede ("Prenota un posto", "Richiedi un preventivo").
- Marchi e prodotti inventati vanno bene per una demo: segnali come segnaposto nel file dei contenuti. Non inventare mai prezzi, recensioni o numeri di clienti di un'azienda reale.

## Sempre

- `prefers-reduced-motion` rispettato (lo fa il 75% delle build; tutto il lavoro nuovo deve farlo). Con questa preferenza: niente scroll smussato, le mappature dello scroll restano ma senza smussatura, i loop d'atmosfera si fermano, ogni entrata mostra il suo stato finale.
- Effetti solo da puntatore spenti con `(hover: none)`.
- Ogni rivelazione si vede anche senza JavaScript: nascondi gli elementi da rivelare solo quando su `<html>` c'è la classe `js`.
- Niente scroll orizzontale a 390, 768, 1280 o 1920 di larghezza.
- Un `<title>` vero, testo alternativo sulle immagini che contano, `aria-hidden` sui livelli decorativi, focus visibile.

## Mai

- Bagliori arcobaleno sulle card, glassmorphism sopra glassmorphism, blob come immagine.
- Due librerie di scroll, o una libreria di animazione sopra un loop scritto a mano.
- Una scena fissata che dirotta lo scroll: la smussatura di Lenis è l'unico cambiamento al modo in cui la pagina scorre.
- Riquadri segnaposto o rettangoli grigi dove dovrebbero esserci i media. Senza media, costruisci una pagina guidata dalla tipografia.
- Hero con una foto stock e un velo scuro sopra per rendere leggibile il testo.
