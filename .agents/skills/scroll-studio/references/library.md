# Le build gratuite

Nove build della libreria Scrolltide, ognuna il **sorgente completo di un progetto vero già pubblicato** scritto come un unico prompt di ricostruzione: cos'è la pagina, quali parti sono portanti, lo stack esatto, ogni file parola per parola e dove scaricare gli asset. Leggi per intero quella che scegli prima di scrivere codice.

Scegli prima per **momento dello scroll e forma della pagina**, per ultimo per argomento. Ognuna si può rivestire per un'altra attività: il movimento di camera di NAÏADE funziona per un orologio, un'auto o un edificio tanto quanto per un gioiello.

| File | Build | Il momento dello scroll | Forma | Ideale per |
| --- | --- | --- | --- | --- |
| `naiade.md` | NAÏADE · landing | Un film di 481 fotogrammi che avanza con la barra di scorrimento: un unico movimento di camera da un campo largo a tre primissimi piani dei prodotti, una card che arriva su ogni sosta, poi un riavvolgimento veloce | Lunga scena fissata + foglio di chiusura + cassetto della borsa | Prodotti di lusso, e-commerce, qualsiasi pagina con 2–4 prodotti di punta |
| `selene.md` | SELENE · landing | Sei livelli ritagliati da un unico render si aprono mentre scorri: la polvere si dirada e la Terra sorge sopra la Luna; poi un percorso si disegna da solo e un rullo di immagini scorre di lato | Hero a livelli + percorso disegnato + rullo orizzontale + card + lista d'attesa | Viaggi, lanci, spedizioni, qualsiasi storia raccontata a tappe |
| `otis.md` | Otis · hero | Non è scroll: afferri un volto da cartone animato e lo tiri come una caramella mou (mesh WebGL2, rilascio a molla, 14 espressioni) | Una schermata, interruttore chiaro/scuro | Portfolio personale, lavori di personaggi o illustrazione, marchi giocosi |
| `visor.md` | Visor · hero | Un film in loop in una cornice 16:9 arrotondata, testo gigante diviso intorno alla testa di chi indossa il visore, tre card a ventaglio sotto | Pagina chiara, nav su una riga sua | Prodotto hardware, lancio di un dispositivo, una pagina chiara |
| `fluxora.md` | Fluxora · hero di landing | Film d'atmosfera in loop (un visore luminoso) dietro un titolo su quattro righe con una sola parola in serif corsivo | Schermata singola scura color brace, card di statistiche in vetro | Agenzia, studio, consulenza |
| `aurora.md` | Aurora · hero | Film d'atmosfera in loop, testo ancorato in basso a sinistra, badge di fiducia con avatar | Schermata singola scura, accento verde | SaaS, studio di design, un hero per i primi cinque secondi |
| `monsoon.md` | Monsoon · hero | Film in loop luminoso e nebbioso, testo scuro su chiaro, nav a pillola smerigliata, striscia di loghi | Schermata singola chiara | SaaS operativo o B2B che deve trasmettere calma |
| `glacier.md` | Glacier · hero | Film a tutto schermo con un layout centrato da manifesto di mostra e un dock di icone in vetro sospeso | Schermata singola centrata, display serif | Eventi, mostre, cultura, lanci premium |
| `drop-a-line.md` | Drop a Line · sezione footer | Un pannello scuro di luce che deriva su un gradiente WebGL a mesh, accanto a una colonna di contatti, una parola gigante misurata, una modalità di ispezione | Una fascia aggiunta a una pagina esistente | Chiudere qualsiasi pagina: contatti, newsletter, saluto dello studio |

## Cosa serve a ognuna

| Build | Stack | Asset da scaricare | Dimensione del prompt |
| --- | --- | --- | --- |
| NAÏADE | Vite 6, React 19, TS, Tailwind v4, Lenis | 965 file, ~17 MB (fotogrammi in due tagli + immagini fisse) | 75 KB |
| SELENE | Vite 6, React 19, TS, Tailwind v4, Lenis | 17 file, ~3 MB (sei livelli in due tagli + immagini fisse) | 62 KB |
| Otis | Vite 6, React 19, TS, Tailwind v4, WebGL2 puro | 14 ritagli del volto, ~2,5 MB | 59 KB |
| Visor | Vite 6, React 19, TS, Tailwind v4, Motion, lucide-react | un video per l'hero | 56 KB |
| Fluxora | Vite, React 19 (JSX), CSS semplice, nessuna libreria di animazione | un video per l'hero, ~11 MB | 46 KB |
| Aurora | Vite, React 19, TS, Tailwind v4, framer-motion | un video per l'hero | 15 KB |
| Monsoon | Vite, React 19, TS, Tailwind v4, framer-motion | un video per l'hero | 14 KB |
| Glacier | Vite, React 19, TS, Tailwind v4, framer-motion | un video per l'hero | 19 KB |
| Drop a Line | React 19, TS, Tailwind v4, WebGL2 puro (va in Vite o Next.js) | nessuno | 81 KB |

## Scaricare una build

Le build non sono nel kit: la loro licenza (<https://www.scrolltide.co/terms>) permette di usarle per i siti dell'utente e dei suoi clienti ma non di ridistribuirle. Scarica quella scelta nella cartella `.scroll-studio/` del progetto, che resta fuori da git:

```powershell
curl.exe -fsSL --create-dirs -o .scroll-studio/naiade.md https://raw.githubusercontent.com/scrolltide/ai-studio-skill/c8f31ea93ee21ffc1531f7acdcc9a76d9775f062/skills/scrolltide-ai-studio/library/naiade.md
```

Al posto di `naiade.md`, in tutti e due i punti, metti il file della build scelta (prima colonna della prima tabella). In bash usa `curl` invece di `curl.exe`; senza terminale leggi l'URL con lo strumento per gli URL. L'URL punta a un commit fissato del repository di Scrolltide, lo stesso da cui viene questo indice, quindi il file è proprio quello descritto qui.

## Usare una build

- **Il prompt dice "reproduce exactly".** È così che ottieni una base che funziona: costruiscila prima così com'è scritta, avviala, poi fai le tue modifiche sopra (vedi `SKILL.md`). Non improvvisare la base.
- **Gli asset si scaricano, mai in hotlink.** Ogni prompt dà un URL di download per i suoi media. Scaricali una volta in `public/`; quell'URL non deve comparire nel progetto finito.
- **Ogni parola sta in un solo file dei contenuti** nella maggior parte delle build (`src/content.ts`) e la palette sta in un solo blocco `@theme` o `:root`. Il rebrand comincia da lì.
- **La sezione "How the page works" di ogni prompt elenca cosa è portante.** Tieni quelle parti quando cambi il marchio.
- Marchi, persone, prodotti e prezzi di queste build sono inventati. Sostituiscili prima di pubblicare.
- Il prompt è in inglese: tienilo come riferimento e scrivi i testi del sito nella lingua del sito.

## Da dove vengono

Ogni file è un elemento gratuito della libreria Scrolltide, con la sua pagina:

| Build | Pagina |
| --- | --- |
| NAÏADE | <https://www.scrolltide.co/templates/naiade> |
| SELENE | <https://www.scrolltide.co/templates/selene> |
| Otis | <https://www.scrolltide.co/templates/otis> |
| Visor | <https://www.scrolltide.co/templates/visor> |
| Fluxora | <https://www.scrolltide.co/templates/fluxora> |
| Aurora | <https://www.scrolltide.co/templates/aurora> |
| Monsoon | <https://www.scrolltide.co/templates/monsoon> |
| Glacier | <https://www.scrolltide.co/templates/glacier> |
| Drop a Line | <https://www.scrolltide.co/sections#s-drop-a-line> |
