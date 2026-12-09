# Un prompt per un altro builder

Quando l'utente vuole, invece del codice, un prompt da incollare in Lovable, Bolt, v0, Cursor, Windsurf, Replit o in una nuova sessione di un agente di coding, il risultato è un **prompt di ricostruzione con il sorgente completo e il suo marchio già dentro**. Non la descrizione di una pagina, ma i file veri: riscritti dove vive il marchio e identici altrove. Un builder che riceve il sorgente esatto produce quel sorgente; uno che riceve una descrizione se ne inventa uno.

Il prompt resta in inglese come la build; i testi del sito vanno nella lingua del sito. Salvalo in `.scroll-studio/prompt-<marchio>.md`: contiene il sorgente di una build, quindi resta fuori da git come la build.

## Da una build della libreria

1. Scegli la build (`library.md`), scaricala e copiane il prompt intero.
2. Riscrivi al loro posto queste parti, e solo queste:
   - **La riga del titolo e "What this project is"**: il nuovo marchio, cosa mostra la pagina, i nuovi font e la nuova palette a parole.
   - **Il file dei contenuti** (`## File: src/content.ts` nella maggior parte delle build): ogni parola, con le stesse chiavi e la stessa forma, perché i componenti le leggono.
   - **Palette e font**: il blocco `@theme` o `:root` del foglio di stile, il `<link>` dei font in `index.html` e la riga dei font in "Tech stack". Tienili d'accordo fra loro.
   - **`index.html`**: `<title>`, descrizione, colore del tema.
   - **"Assets"**, se l'utente ha i suoi media: sostituisci il passo di download con i percorsi, le dimensioni e i formati esatti che i suoi file devono avere (`public/frames/d/f001.webp … f481.webp, 1600×900`). Altrimenti tieni il passo di download della libreria così com'è.
   - **`package.json`**: il campo `name`.
3. Lascia identico tutto il resto, byte per byte: "How the page works", "Reproduce this exactly", lo stack, ogni altro file, i commenti. Sono il motivo per cui funziona.
4. Controlla il risultato prima di consegnarlo:
   - cerca i nomi del vecchio marchio: non ne deve restare nessuno;
   - ogni sezione `## File:` ha ancora un recinto di codice che si apre e uno che si chiude;
   - il file dei contenuti ha le stesse chiavi di prima;
   - i font nominati nella riga dello stack, nel `<link>` e nel foglio di stile sono gli stessi.

## Note per i builder

| Builder | Cosa dire all'utente |
| --- | --- |
| Lovable | Lo stack della libreria (Vite, React, TypeScript, Tailwind v4) è quello di Lovable, quindi il prompt si incolla così com'è. Se prova ad aggiungere shadcn o altri pacchetti, lo ferma la riga "do not add packages" del prompt. |
| Bolt | Stesso stack. I builder nel browser potrebbero non riuscire a scaricare da soli l'archivio degli asset: scaricalo, scompattalo e carica i file in `public/` prima del primo avvio. |
| v0 | Tende a produrre Next.js. O gli chiedi di tenere il progetto in Vite, o accetti un porting in Next.js e controlli che il motore dello scroll sia ancora un solo loop in un client component. |
| Cursor, Windsurf, Antigravity, Claude Code, Codex | Incolla in una cartella vuota: scaricano gli asset e lanciano `npm` da soli. |
| Replit | Come Cursor. Controlla che il comando di avvio sia `npm run dev`. |

Se un builder tronca gli input lunghi, allega il prompt come file `.md` invece di incollarlo. Non accorciarlo: il punto è il sorgente completo.

## Da zero

Se nessuna build va bene e l'utente vuole comunque un prompt, costruisci prima la pagina (dai pattern e dallo stile della casa), falla girare e controllala. Poi scrivi il prompt **dal sorgente finito**, nello stesso ordine della libreria:

1. **What this project is**: un paragrafo che una persona riesce a immaginare.
2. **How the page works**: le tre o quattro idee portanti e i controlli che devono passare.
3. **Reproduce this exactly**: niente miglioramenti, niente sostituzioni, niente file in più.
4. **Tech stack**: esatto, con il `package.json` per intero.
5. **Assets**: cosa scaricare o fornire e dove va, mai in hotlink.
6. **Steps to build**.
7. **Sezioni `## File:`**: ogni file, identico, generato dai file veri invece che ribattuto.
8. **Design notes**: perché sono state fatte le scelte insolite.
