# Il percorso disegnato

Un tragitto, una timeline o un diagramma che **si disegna da solo mentre il visitatore scorre**, con un segnalino che corre sulla linea e un numero che sale lì accanto. La traiettoria di SELENE resta fissata per 380svh mentre quattro tratte del volo dalla Terra alla Luna si disegnano una dopo l'altra e la distanza sale fino a 384.400 km.

## Markup

Disegna ogni tratta come un path a sé, con `pathLength="1"`: così ogni tratta usa il tratteggio nelle stesse unità 0–1, qualunque sia la sua lunghezza vera. Sotto c'è il fantasma tratteggiato e tenue dell'intero percorso.

```html
<section class="stage" id="route" style="height: 380svh" aria-labelledby="route-title">
  <div class="stage__pin">
    <h2 id="route-title">Four days, one line</h2>
    <p class="readout" aria-live="off">Distance flown <span class="km">0</span> km</p>

    <svg viewBox="0 0 1200 600" role="img" aria-label="The flight path, drawn in four legs.">
      <g class="ghost" fill="none" stroke="#fff" stroke-opacity="0.08" stroke-width="1.5" stroke-dasharray="3 6">
        <path d="M230 192 a128 128 0 1 1 -0.1 0" />
        <path d="M336 249 C 520 40, 820 70, 965 216" />
      </g>
      <g class="legs" fill="none" stroke-width="2" stroke-linecap="round">
        <path pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" stroke="var(--line)" d="M230 192 a128 128 0 1 1 -0.1 0" />
        <path pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" stroke="var(--accent)" d="M336 249 C 520 40, 820 70, 965 216" />
      </g>
      <g class="rider"><circle r="11" fill="var(--accent)" opacity="0.25" /><circle r="4.5" fill="#fff" /></g>
    </svg>

    <div class="step" aria-live="polite"><h3 class="step-title"></h3><p class="step-body"></p></div>
  </div>
</section>
```

## Guidalo

```js
import { drive } from './scroll-engine.js';
import { clamp, easeOutCubic, range } from './scroll-math.js';

const STEPS = [
  { title: 'Parking orbit', body: 'A lap and a bit around the Earth.' },
  { title: 'The coast', body: 'Three days across the dark.' },
];
const WINDOW = [0.06, 0.92];   // lascia un po' di scroll a ogni capo per arrivare e per andarsene
const DISTANCE = 384400;

const stage = document.querySelector('#route');
const legs = [...stage.querySelectorAll('.legs path')];
const rider = stage.querySelector('.rider');
const km = stage.querySelector('.km');
const stepTitle = stage.querySelector('.step-title');
const stepBody = stage.querySelector('.step-body');
let current = -1;

drive(stage, (p) => {
  const u = range(p, ...WINDOW) * legs.length;          // da 0 al numero di tratte
  const active = clamp(Math.floor(u), 0, legs.length - 1);

  legs.forEach((path, i) => {
    const k = easeOutCubic(clamp(u - i));               // ogni tratta si disegna nella sua fetta
    path.style.strokeDashoffset = String(1 - k);
    if (i === active) {
      // getTotalLength() è la lunghezza vera, qualunque cosa dica pathLength.
      const pt = path.getPointAtLength(path.getTotalLength() * k);
      rider.setAttribute('transform', `translate(${pt.x} ${pt.y})`);
    }
  });

  km.textContent = Math.round(easeOutCubic(clamp(u - 1)) * DISTANCE).toLocaleString('en-US');

  if (active !== current) {
    current = active;
    stepTitle.textContent = STEPS[active].title;
    stepBody.textContent = STEPS[active].body;
  }
});
```

```css
.readout { font-family: var(--font-mono); text-transform: uppercase; letter-spacing: 0.14em; }
.km { font-variant-numeric: tabular-nums; }
```

## Note

- Il contatore segue la tratta a cui appartiene (`u - 1` è la traversata), così il numero e la linea sono sempre d'accordo.
- Dai al contatore `aria-live="off"` (cambia a ogni frame) e alla didascalia del passo `aria-live="polite"` (cambia poche volte).
- Un indicatore dei passi (una fila di barrette, piene fino alla tratta attiva) fa capire al visitatore quanto manca. Coloralo con l'unico accento della pagina.
- Lo stesso pattern disegna una timeline di un processo, una catena di fornitura, una firma o una planimetria: qualsiasi cosa con un tracciato e un ordine.
- In una pagina in italiano il contatore usa `toLocaleString('it-IT')`.
