# Giochi tipografici

Cinque pattern tipografici su cui la libreria si appoggia. Nessuno ha bisogno di una libreria.

## Un wordmark che entra esatto

Una sola riga che va da bordo a bordo a ogni larghezza (i wordmark di chiusura di SELENE e NAÏADE). Non tirare a indovinare un valore in `vw`: le larghezze di avanzamento cambiano da font a font, quindi la stima sborda su uno schermo e resta corta su un altro. Misura a una dimensione di prova e scala al contenitore.

```js
/** el: inline-block, white-space: nowrap, dentro il contenitore che deve coprire. */
export function fitText(el) {
  const parent = el.parentElement;
  const PROBE = 100;
  const fit = () => {
    el.style.fontSize = `${PROBE}px`;
    const cs = getComputedStyle(parent);
    const available = parent.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    // offsetWidth è il box di layout, che le trasformazioni sulle singole lettere non toccano (scrollWidth sì).
    const natural = el.offsetWidth;
    if (natural > 0) el.style.fontSize = `${(PROBE * available) / natural}px`;
  };
  fit();
  document.fonts?.ready.then(fit); // riadatta quando arriva il web font: ha metriche diverse
  const ro = new ResizeObserver(fit);
  ro.observe(parent);
  return () => ro.disconnect();
}
```

```css
.wordmark { display: inline-block; white-space: nowrap; line-height: 0.8; letter-spacing: -0.04em; }
```

I wordmark molto spaziati portano la spaziatura anche dopo l'ultima lettera. Recuperala con un `margin-right` negativo uguale alla spaziatura (`margin-right: -0.24em` per `letter-spacing: 0.24em`), così la riga sembra centrata.

## Un titolo che si mette a fuoco

In una scena fissata un titolo può arrivare stringendo la spaziatura e perdendo la sfocatura quando lo scroll lo raggiunge: `letter-spacing` da `0.6em` a `0.24em`, `blur` da 10px a 0, in una finestra come `[0.08, 0.24]`. Il codice è in `layers.md`. Togli il filtro quando arriva a 0 (`filter = ''`), così il browser smette di comporlo.

## Indicatori dal vivo

Piccoli numeri mono che cambiano con lo scroll o con l'orologio danno alla pagina un'aria da strumento: un orologio di missione, un'elevazione, la distanza percorsa, un'ora locale, un conto alla rovescia verso una data.

```js
import { drive } from './scroll-engine.js';
import { easeOutCubic, range } from './scroll-math.js';

// Orologio di missione guidato dall'avanzamento dello scroll: da 0 a 1 va da T+ 00:00:00 a T+ 01:30:00
const hms = (s) => [s / 3600, (s % 3600) / 60, s % 60].map((v) => String(Math.floor(v)).padStart(2, '0')).join(':');
drive(stage, (p) => {
  clock.textContent = `T+ ${hms(p * 5400)}`;
  // L'elevazione segue la stessa finestra in cui sale il soggetto, così il numero e l'immagine sono d'accordo.
  elev.textContent = `${(easeOutCubic(range(p, 0.04, 0.5)) * 12.4).toFixed(1)}°`;
});

// Ora locale, una volta al minuto
const local = () => (timeEl.textContent = new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Lisbon' }) + ' in Lisbon');
local();
setInterval(local, 60_000);
```

```css
.hud { font-family: var(--font-mono); font-size: 0.625rem; letter-spacing: 0.14em; text-transform: uppercase; opacity: 0.75; font-variant-numeric: tabular-nums; }
```

Segna con `aria-hidden="true"` gli indicatori che cambiano a ogni frame: sono grana, non contenuto.

## Un solo colore per la nav su qualsiasi sfondo

Una nav che un momento sta su un film scuro e quello dopo su una card avorio non ha bisogno di cambiare colore nel codice. Falla bianca e fondila con lo sfondo:

```css
.nav { position: fixed; inset: 0 0 auto; z-index: 50; color: #fff; mix-blend-mode: difference; }
```

Si legge bianca sullo scuro e quasi nera sul chiaro. Tieni trasparente lo sfondo della nav: anche un riempimento si fonderebbe. Controlla che la CTA dentro la nav si legga ancora; se no, dalle un livello suo che non si fonde.

## La parola serif

In un titolo sans, l'unica parola che fa il lavoro va in un serif corsivo, alla stessa dimensione, spesso nel colore d'accento o in una tinta più morbida del colore del testo:

```html
<h1>Technology crafted for all.<br />Not <em class="serif">machines</em>.</h1>
```

```css
.serif { font-family: 'Instrument Serif', serif; font-style: italic; font-weight: 400; letter-spacing: -0.01em; }
```

Una parola per titolo: con due smette di essere enfasi.
