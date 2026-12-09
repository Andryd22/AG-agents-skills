# La scena a livelli

Profondità senza film e senza WebGL: **un unico render tagliato a livelli**, impilati e fissati, ognuno mosso dallo scroll alla sua velocità. L'hero di SELENE ha sei livelli (cielo, Terra, paesaggio lunare, bordo del cratere, astronauta, suolo) su 440svh: la Terra sale da dietro l'orizzonte mentre il primo piano sale e le passa davanti.

## 1. Ritaglia i livelli da un'unica immagine

- Parti da **un** render largo (quello di SELENE è 2688×1520). Ogni livello ha la stessa dimensione di quella tela, con tutto trasparente tranne il suo elemento. Siccome condividono un'unica inquadratura, restano allineati a ogni viewport.
- Ordine dal lontano al vicino: fondale, soggetto, piano intermedio, cornice o primo piano, figura, suolo.
- Fai una serie verticale (`m/`) da un render verticale o da un ritaglio ricomposto, e una serie orizzontale (`d/`).
- WebP con canale alfa. Il livello più lontano può essere lossy e leggero; quelli vicini portano il dettaglio.

## 2. Impilali con un solo ritaglio condiviso

```html
<section class="stage" id="rise" style="height: 440svh">
  <div class="stage__pin">
    <div class="layer" data-layer="sky"><picture>
      <source media="(max-width: 767px)" srcset="/layers/m/sky.webp" />
      <img src="/layers/d/sky.webp" alt="" aria-hidden="true" fetchpriority="high" decoding="async" />
    </picture></div>
    <div class="layer" data-layer="subject">…</div>
    <div class="layer" data-layer="midground">…</div>

    <h1 class="stage-title">Watch the Earth rise</h1> <!-- sta fra i livelli intermedi e quelli vicini -->

    <div class="layer" data-layer="foreground">…</div>
    <div class="layer" data-layer="ground">…<div class="apron"></div></div>
  </div>
</section>
```

```css
.layer { position: absolute; inset: 0; will-change: transform; }
/* Un solo ritaglio per tutti i livelli, o a qualche viewport si separano. */
.layer img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 58% 50%; }
@media (min-width: 768px) { .layer img { object-position: center; } }
/* Il suolo porta un blocco del colore della sezione successiva: quando sale riempie lo
   schermo e passa la mano direttamente alla pagina sotto. */
.apron { position: absolute; left: 0; right: 0; top: 100%; height: 110vh; background: var(--ground); }
```

Metti il titolo **dentro la pila**, fra i livelli intermedi e quelli vicini, così il primo piano gli passa davanti. Questa sola scelta è gran parte di quello che fa leggere la scena come uno spazio invece che come un'immagine.

## 3. Muovi piano il lontano e veloce il vicino

```js
import { drive } from './scroll-engine.js';
import { clamp, easeOutCubic, lerp, range } from './scroll-math.js';

const stage = document.querySelector('#rise');
const L = Object.fromEntries([...stage.querySelectorAll('[data-layer]')].map((el) => [el.dataset.layer, el]));
const title = stage.querySelector('.stage-title');

const set = (name, y, scale = 1, opacity = 1) => {
  const el = L[name];
  el.style.transform = `translate3d(0, ${y}vh, 0) scale(${scale})`;
  el.style.opacity = String(opacity);
};

drive(stage, (p) => {
  const settle = easeOutCubic(range(p, 0, 0.5));
  const exit = range(p, 0.7, 1);

  set('sky', lerp(0, -6, p), lerp(1.14, 1, settle));                 // si muove appena, si assesta partendo da 1.14
  const rise = easeOutCubic(range(p, 0.04, 0.5));
  set('subject', lerp(34, 0, rise) - exit * 12, lerp(0.92, 1, rise)); // sale al suo posto
  set('midground', lerp(9, 0, settle) - exit * 26);
  const rim = easeOutCubic(range(p, 0.28, 0.58));
  set('foreground', -exit * 44, lerp(1.6, 1, rim), rim);              // si stringe intorno alla vista
  const up = easeOutCubic(range(p, 0.34, 0.6));
  set('ground', lerp(36, 0, up) - exit * 78);                         // il più vicino, il più veloce in uscita

  const tIn = easeOutCubic(range(p, 0.08, 0.24));
  title.style.opacity = String(tIn * (1 - range(p, 0.42, 0.52)));
  title.style.letterSpacing = `${lerp(0.6, 0.24, tIn)}em`;            // la spaziatura si chiude mentre il titolo si mette a fuoco
  title.style.filter = tIn < 0.99 ? `blur(${(1 - tIn) * 10}px)` : '';
});
```

I moltiplicatori di uscita crescono dal lontano al vicino (12, 26, 44, 78): all'uscita i livelli vicini se ne vanno più in fretta, così la scena si inclina e si allontana invece di scivolare via come un unico foglio.

## Note

- Le unità sono `vh`, così il movimento scala con lo schermo. Tieni lo spostamento di ogni livello dentro il suo margine trasparente, altrimenti se ne vede il bordo.
- `will-change: transform` solo sui livelli, mai sulla sezione.
- Movimento ridotto: tieni la mappatura (la guida la barra di scorrimento) ma salta ogni deriva d'atmosfera che andrebbe da sola, come la polvere o un lento galleggiare.
- I livelli decorativi hanno `alt=""` e `aria-hidden="true"`; la sezione ha un `aria-label`.
