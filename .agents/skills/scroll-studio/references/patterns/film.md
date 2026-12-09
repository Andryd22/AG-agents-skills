# Il film a scroll

Un film che il visitatore fa avanzare con la barra di scorrimento: un movimento di camera, un prodotto che ruota, una rivelazione. È tutta la pagina di NAÏADE; 62 build della libreria usano una sequenza di fotogrammi.

**Fotogrammi, non `<video>`.** Lo scrub di un video vuol dire scrivere `currentTime` a ogni tick e il browser risponde con seek asincroni che saltano o si accumulano quando lo scroll è veloce. Un fotogramma decodificato è un indice di un array e un solo `drawImage`. Se ricodifichi i fotogrammi come video, lo scrub diventa una poltiglia.

## 1. Prepara i fotogrammi

Parti da un'unica ripresa continua, generata o filmata: nessun taglio, un movimento lento, il soggetto sempre nell'inquadratura. Da 12 a 20 secondi a 24 fps danno da 290 a 480 fotogrammi, l'intervallo delle build della libreria.

Crea le cartelle `public/frames/d` e `public/frames/m`, poi:

```bash
# d = taglio orizzontale, largo 1600
ffmpeg -i film.mp4 -vf "fps=24,scale=1600:-2" -c:v libwebp -quality 72 -compression_level 6 -f image2 public/frames/d/f%03d.webp

# m = taglio verticale per i telefoni: una finestra 9:16 intorno al soggetto (0.5 = al centro), larga 720
ffmpeg -i film.mp4 -vf "fps=24,crop=ih*9/16:ih:(iw-ih*9/16)*0.5:0,scale=720:-2" -c:v libwebp -quality 70 -compression_level 6 -f image2 public/frames/m/f%03d.webp
```

Punta a 15–40 KB per fotogramma. Se il taglio verticale perde il soggetto a metà, taglia `m` con un ritaglio che si muove oppure fai il render del film due volte, una per formato.

## 2. Carica dal grossolano al fine

Carica prima i fotogrammi prioritari (quelli delle soste), poi uno ogni 32, uno ogni 16 e così via, sei alla volta: così chi scorre veloce ha sempre un vicino da mostrare. Tieni degli `HTMLImageElement`, non degli `ImageBitmap`: una bitmap tiene in memoria i suoi pixel decodificati (circa 5,8 MB a 1600×900) e 480 bitmap fanno crashare un telefono.

```js
// frames.js
export const FPS = 24;

export function frameUrl(set, i) {
  return `/frames/${set}/f${String(i + 1).padStart(3, '0')}.webp`;
}

function loadOrder(count, priority) {
  const seen = new Set();
  const order = [];
  const push = (i) => {
    if (i < 0 || i >= count || seen.has(i)) return;
    seen.add(i);
    order.push(i);
  };
  priority.forEach(push);
  for (let stride = 32; stride >= 1; stride /= 2) for (let i = 0; i < count; i += stride) push(i);
  push(count - 1);
  return order;
}

function loadOne(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.decoding = 'async';
    img.onerror = () => reject(new Error(`Failed to load ${src}`));
    img.src = src;
    img.decode().then(() => resolve(img), () => (img.complete ? resolve(img) : (img.onload = () => resolve(img))));
  });
}

/** Carica la serie dal grossolano al fine. onFrame(i, img) scatta all'arrivo di ogni fotogramma. Restituisce cancel(). */
export function loadFrames(set, count, priority, onFrame) {
  const queue = loadOrder(count, priority);
  let cancelled = false;
  const worker = async () => {
    while (!cancelled && queue.length) {
      const i = queue.shift();
      try {
        const img = await loadOne(frameUrl(set, i));
        if (!cancelled) onFrame(i, img);
      } catch {
        // Un fotogramma mancante vuol dire solo che si dipinge il suo vicino.
      }
    }
  };
  // Prima il primo fotogramma da solo, così si dipinge prima che altro gli faccia concorrenza.
  const first = queue.shift();
  loadOne(frameUrl(set, first))
    .then((img) => !cancelled && onFrame(first, img))
    .catch(() => {})
    .finally(() => {
      for (let k = 0; k < 6; k++) worker();
    });
  return () => (cancelled = true);
}
```

## 3. Dipingi il fotogramma più vicino, ritagliato intorno al soggetto

```js
// film.js
import { clamp } from './scroll-math.js';

export function nearest(frames, i) {
  if (frames[i]) return frames[i];
  for (let d = 1; d < frames.length; d++) {
    if (frames[i - d]) return frames[i - d];
    if (frames[i + d]) return frames[i + d];
  }
  return null;
}

/** Come object-fit: cover, ma tiene in vista il punto focale (fx, fy come frazioni 0–1 dell'immagine). */
export function drawCover(ctx, img, w, h, fx = 0.5, fy = 0.5) {
  const s = Math.max(w / img.naturalWidth, h / img.naturalHeight);
  const dw = img.naturalWidth * s;
  const dh = img.naturalHeight * s;
  const dx = clamp(w / 2 - fx * dw, w - dw, 0);
  const dy = clamp(h / 2 - fy * dh, h - dh, 0);
  ctx.drawImage(img, dx, dy, dw, dh);
}

export function sizeCanvas(canvas) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(canvas.clientWidth * dpr);
  canvas.height = Math.round(canvas.clientHeight * dpr);
}
```

## 4. Mappa lo scroll sul tempo del film, con rampe di velocità

Una retta dall'avanzamento al fotogramma fa durare ogni parte del film la stessa quantità di scroll. Un film si legge meglio quando **si ferma** sui beat che contano e **viaggia** fra l'uno e l'altro. Scrivi i beat come coppie `[avanzamento, secondi del film]` e interpolale con una cubica monotona: addolcisce ogni rampa e non fa mai tornare indietro il film mentre il visitatore scorre in avanti.

```js
// time-remap.js: cubica monotona (Fritsch–Carlson) che passa per i beat [u, secondi]
export function createRemap(beats) {
  const n = beats.length;
  const xs = beats.map((b) => b[0]);
  const ys = beats.map((b) => b[1]);
  const d = [];
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  const m = new Array(n);
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) {
      m[i] = m[i + 1] = 0;
      continue;
    }
    const a = m[i] / d[i];
    const b = m[i + 1] / d[i];
    const s = a * a + b * b;
    if (s > 9) {
      const t = 3 / Math.sqrt(s);
      m[i] = t * a * d[i];
      m[i + 1] = t * b * d[i];
    }
  }
  return (u) => {
    const x = Math.min(xs[n - 1], Math.max(xs[0], u));
    let i = 0;
    while (i < n - 2 && x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i];
    const t = (x - xs[i]) / h;
    const t2 = t * t;
    const t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}
```

Una coppia piatta (`[0.39, 10]` dopo `[0.25, 10]`) è una sosta: il film si ferma al secondo 10 mentre il visitatore scorre da `0.25` a `0.39`. È lì che sta una card prodotto o una riga di testo.

## 5. Collega tutto

```html
<section class="stage" id="film" style="height: 600svh">
  <div class="stage__pin">
    <canvas class="film" aria-hidden="true"></canvas>
    <!-- testi e card che arrivano sulle soste -->
  </div>
</section>
```

```css
.film { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
```

```js
import { drive } from './scroll-engine.js';
import { FPS, loadFrames } from './frames.js';
import { drawCover, nearest, sizeCanvas } from './film.js';
import { createRemap } from './time-remap.js';

const COUNT = 481;
const BEATS = [
  [0, 0],
  [0.06, 0],   // l'hero resta fermo mentre il suo testo esce
  [0.17, 5],   // viaggio
  [0.25, 10],  // spinta veloce in avanti
  [0.39, 10],  // sosta: card 01
  [0.73, 20],  // viaggio
  [0.87, 20],  // sosta: card 02
  [1, 20],
];
const at = createRemap(BEATS);

const stage = document.querySelector('#film');
const canvas = stage.querySelector('.film');
const ctx = canvas.getContext('2d');
const set = innerWidth / innerHeight < 0.8 ? 'm' : 'd';
const frames = new Array(COUNT);
let lastIndex = -1;

const paint = (i) => {
  const img = nearest(frames, i);
  if (!img) return;
  drawCover(ctx, img, canvas.width, canvas.height);
};

sizeCanvas(canvas);
new ResizeObserver(() => {
  sizeCanvas(canvas);
  paint(Math.max(0, lastIndex));
}).observe(canvas);

loadFrames(set, COUNT, [0], (i, img) => {
  frames[i] = img;
  if (i === lastIndex || lastIndex === -1) paint(Math.max(0, lastIndex));
});

drive(stage, (p) => {
  lastIndex = Math.min(COUNT - 1, Math.round(at(p) * FPS));
  paint(lastIndex);
});
```

## 6. Tieni ferma la pagina finché il film non può fare lo scrub

Togli il preloader quando si è decodificato un **campione distribuito** di fotogrammi (uno ogni 16, per esempio, cioè circa 30 su tutto il film), non l'intera sequenza. Rinuncia dopo 6 secondi invece di tenere in ostaggio una connessione lenta. Tieni dipinto il primo fotogramma dietro il preloader, così quando lo togli appare un'immagine.

## Tieni il soggetto in vista

Quando un testo o una card occupano parte dello schermo, segui nel tempo dove sta il soggetto nell'inquadratura con dei keyframe `[secondi, fx, fy]`, interpolali e passali a `drawCover`. Sui telefoni la stessa traccia guida il taglio verticale. È così che NAÏADE tiene il gioiello in vista accanto a ogni card prodotto.

## Controlli

- Scorri veloce dall'alto in basso: nessun fotogramma vuoto, nessun lampo di un fotogramma sbagliato.
- Scorri lentamente in ogni sosta: il film si ferma mentre il testo è sullo schermo.
- Limita la rete a Fast 3G: il preloader si toglie entro 6 secondi e lo scrub funziona ancora.
- Su un telefono si carica la serie `m`, non la `d`.
