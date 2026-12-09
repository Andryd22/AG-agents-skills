# Pattern dello scroll

Codice funzionante per i momenti dello scroll su cui si basa la libreria, scritto a partire dal sorgente delle build gratuite. È JavaScript puro, così va in qualsiasi stack; ogni file dice cosa cambia in React o Next.js. Ogni pattern si appoggia a `engine.md`: leggi prima quello.

| Pattern | File | Usalo quando | Nella libreria |
| --- | --- | --- | --- |
| Un solo loop, scene fissate, beat come finestre | `engine.md` | Sempre, per tutto quello che lo scroll guida | SELENE, NAÏADE |
| Film a fotogrammi con rampe di velocità | `film.md` | Il visitatore deve far avanzare con la barra di scorrimento un movimento di camera, una rotazione o una rivelazione | NAÏADE |
| Scena a livelli ritagliata da un unico render | `layers.md` | Vuoi profondità da immagini fisse: una scena che si apre mentre scorri | Hero di SELENE |
| Percorso che si disegna da solo, con un segnalino e un contatore | `drawn.md` | Un tragitto, una timeline, un processo con un ordine | Traiettoria di SELENE |
| Rullo orizzontale con una linea di messa a fuoco | `reel.md` | 3–6 immagini o card da attraversare in sequenza | Diario di missione di SELENE |
| Wordmark adattato alla larghezza, titolo che si mette a fuoco, indicatori dal vivo, nav che si fonde con lo sfondo, la parola serif | `type.md` | Tipografia grande, aria da pannello di strumenti, una nav sopra sfondi che cambiano | SELENE, NAÏADE, Fluxora |
| Rivelazioni che non lasciano mai una pagina vuota | `reveals.md` | Ogni sezione fra le scene e sotto di esse | SELENE, NAÏADE |
| Hero con un video in loop e un'entrata in CSS | `video-hero.md` | Una schermata singola con un film d'atmosfera | Fluxora, Aurora, Monsoon, Glacier |

## Combinarli

Costruisci una pagina da **un momento dello scroll** (un film, una scena a livelli o un percorso disegnato) più un supporto discreto: rivelazioni per le sezioni sotto, un gioco tipografico, indicatori dal vivo se il marchio si presta a un'aria da strumento. Due scene pesanti possono stare nella stessa pagina se le separano sezioni normali, mai nello stesso viewport.

Una pagina lunga tipica, dall'alto in basso: una scena a livelli o un film (440–600svh), una sezione normale con rivelazioni, un percorso disegnato o un rullo (340–380svh), una sezione di card, una fascia di chiusura con un wordmark adattato alla larghezza.
