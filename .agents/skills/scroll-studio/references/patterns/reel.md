# Il rullo orizzontale

Lo scroll verticale fa scorrere di lato una fila di riquadri mentre la sezione è fissata. Il riquadro più vicino a una linea di messa a fuoco è nitido e a grandezza piena; gli altri si attenuano e si rimpiccioliscono con la distanza; ogni immagine scivola dentro la sua cornice mentre passa. Il diario di missione di SELENE fa scorrere quattro immagini su 340svh.

## Markup

```html
<section class="stage" id="log" style="height: 340svh" aria-labelledby="log-title">
  <div class="stage__pin reel">
    <div class="reel__intro">
      <p class="eyebrow">Mission log</p>
      <h2 id="log-title">Four days in four frames</h2>
      <p class="reel__count" aria-hidden="true"><span class="now">01</span> / 04 <span class="bar"><span></span></span></p>
    </div>
    <ol class="reel__track">
      <li class="reel__card">
        <figure>
          <div class="reel__frame"><img src="/media/launch.webp" alt="Launch: the stack clears the tower." width="840" height="1120" loading="lazy" decoding="async" /></div>
          <figcaption>01 · Launch</figcaption>
        </figure>
      </li>
      <!-- … -->
    </ol>
  </div>
</section>
```

```css
.reel { display: flex; align-items: center; }
.reel__intro { flex: none; width: 32vw; padding-left: 6vw; padding-right: 2.5rem; position: relative; z-index: 1; }
.reel__track { display: flex; gap: 1.75rem; will-change: transform; list-style: none; margin: 0; padding: 0; }
.reel__card { flex: none; width: clamp(16rem, 24vw, 23rem); transform-origin: bottom; }
.reel__frame { aspect-ratio: 3 / 4; overflow: hidden; border-radius: 6px; }
.reel__frame img { width: 100%; height: 100%; object-fit: cover; will-change: transform; }
.bar { display: inline-block; position: relative; width: 8rem; height: 1px; background: rgb(255 255 255 / 0.15); vertical-align: middle; }
.bar > span { position: absolute; inset: 0; background: var(--accent); transform-origin: left; transform: scaleX(0); }
@media (max-width: 767px) {
  .reel { flex-direction: column; align-items: stretch; justify-content: center; }
  .reel__intro { width: auto; padding: 0 1rem; }
  .reel__track { margin-top: 2rem; padding-left: 1rem; gap: 1.25rem; }
  .reel__card { width: 70vw; }
}
```

## Guidalo

```js
import { drive } from './scroll-engine.js';
import { clamp, range } from './scroll-math.js';

const stage = document.querySelector('#log');
const track = stage.querySelector('.reel__track');
const cards = [...stage.querySelectorAll('.reel__card')];
const imgs = cards.map((c) => c.querySelector('img'));
const bar = stage.querySelector('.bar > span');
const now = stage.querySelector('.now');
const FOCUS = 0.62; // linea di messa a fuoco, come frazione della larghezza del viewport (a destra del centro)

drive(stage, (p) => {
  const vw = innerWidth;
  const k = range(p, 0.04, 0.96);
  // offsetLeft è la posizione di layout senza trasformazioni, quindi resta stabile mentre la traccia si muove.
  const travel = Math.max(0, track.offsetLeft + track.scrollWidth - vw * 0.94);
  track.style.transform = `translate3d(${-k * travel}px, 0, 0)`;

  let nearest = 0;
  let best = Infinity;
  const rects = cards.map((c) => c.getBoundingClientRect()); // prima leggi tutto, poi scrivi
  rects.forEach((r, i) => {
    const off = (r.left + r.width / 2 - vw * FOCUS) / vw;
    const a = clamp(Math.abs(off) * 1.6);
    cards[i].style.opacity = String(1 - a * 0.55);
    cards[i].style.transform = `scale(${1 - a * 0.07})`;
    imgs[i].style.transform = `translate3d(${off * -60}px, 0, 0) scale(1.15)`; // l'immagine scivola nella sua cornice
    if (Math.abs(off) < best) {
      best = Math.abs(off);
      nearest = i;
    }
  });
  bar.style.transform = `scaleX(${k})`;
  now.textContent = String(nearest + 1).padStart(2, '0');
});
```

## Note

- La lunghezza della sezione decide la velocità: circa 80–90svh di scroll per card dà un passo tranquillo. Quattro card su 340svh è il passo di SELENE.
- Lo `scale(1.15)` su ogni immagine le dà spazio per scivolare senza mostrare un bordo.
- Un `alt` vero su ogni immagine: sono contenuto, non decorazione.
- Movimento ridotto: lo scorrimento resta (è la barra di scorrimento), lo scivolamento interno può andare.
- Chi usa la tastiera o uno screen reader trova una normale lista ordinata; niente nel rullo richiede un puntatore.
