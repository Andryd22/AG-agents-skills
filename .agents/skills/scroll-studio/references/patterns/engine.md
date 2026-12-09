# Il motore dello scroll

Ogni altro pattern di questa cartella si appoggia a questo. È così che girano SELENE e NAÏADE: **un solo loop `requestAnimationFrame` per tutta la pagina**. Prima avanza Lenis, poi ogni sezione guidata dallo scroll legge la propria posizione e scrive gli stili direttamente sui suoi elementi. Durante lo scroll niente passa dallo stato del framework, quindi la pagina non fa mai un re-render a metà scroll.

## Funzioni di supporto

```js
// scroll-math.js
export const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
export const lerp = (a, b, t) => a + (b - a) * t;
/** Dove sta v fra a e b, limitato a 0–1. È l'unità in cui si scrive ogni beat. */
export const range = (v, a, b) => clamp((v - a) / (b - a));
export const smoothstep = (t) => t * t * (3 - 2 * t);
export const easeOutCubic = (t) => 1 - (1 - t) ** 3;

/**
 * Avanzamento dentro una sezione alta il cui figlio è position: sticky.
 * 0 quando la cima della sezione tocca la cima del viewport, 1 quando il figlio fissato sta per sganciarsi.
 */
export function pinProgress(el) {
  const rect = el.getBoundingClientRect();
  const vh = window.innerHeight;
  return { p: clamp(-rect.top / Math.max(1, rect.height - vh)), rect, vh };
}
```

## Il loop

```js
// scroll-engine.js
import Lenis from 'lenis'; // npm i lenis
import { pinProgress } from './scroll-math.js';

const subscribers = new Set();
let lenis = null;

/** Avvialo una volta sola, all'avvio dell'app. Restituisce una funzione che lo ferma. */
export function startScroll() {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // La smussatura è l'unico cambiamento al modo in cui la pagina scorre e il movimento ridotto la spegne.
  if (!reduced) lenis = new Lenis({ lerp: 0.09, smoothWheel: true, wheelMultiplier: 0.9 });

  let raf = 0;
  const loop = (time) => {
    lenis?.raf(time);
    subscribers.forEach((fn) => fn(time));
    raf = requestAnimationFrame(loop);
  };
  raf = requestAnimationFrame(loop);
  return () => {
    cancelAnimationFrame(raf);
    lenis?.destroy();
    lenis = null;
  };
}

export function onFrame(fn) {
  subscribers.add(fn);
  return () => subscribers.delete(fn);
}

/**
 * Esegue render(p) per una sezione fissata, solo mentre è sullo schermo e solo quando il suo
 * avanzamento è cambiato davvero. È questo controllo che rende leggera una pagina lunga.
 */
export function drive(section, render) {
  let last = -1;
  return onFrame(() => {
    const { p, rect, vh } = pinProgress(section);
    if (rect.bottom < 0 || rect.top > vh) return;
    if (Math.abs(p - last) < 0.00005) return;
    last = p;
    render(p, rect, vh);
  });
}

/** I link interni passano da Lenis, così scivolano invece di saltare. */
export function scrollToTarget(hashOrY) {
  const target = typeof hashOrY === 'number' ? hashOrY : document.querySelector(hashOrY);
  if (target == null) return;
  if (lenis) lenis.scrollTo(target, { duration: 1.6 });
  else if (typeof target === 'number') window.scrollTo({ top: target });
  else target.scrollIntoView();
}
```

Nessun passo di build? Carica Lenis da un CDN a versione fissa e usa `window.Lenis`: `<script src="https://unpkg.com/lenis@1.3.11/dist/lenis.min.js"></script>`, più il suo foglio di stile `https://unpkg.com/lenis@1.3.11/dist/lenis.css`.

## Una scena fissata

```html
<section class="stage" id="earthrise" style="height: 440svh">
  <div class="stage__pin">
    <!-- livelli, canvas, testi: tutto quello che lo scroll muove -->
  </div>
</section>
```

```css
.stage { position: relative; }
.stage__pin { position: sticky; top: 0; height: 100svh; overflow: hidden; }
```

```js
import { drive } from './scroll-engine.js';
import { easeOutCubic, lerp, range } from './scroll-math.js';

const stage = document.querySelector('#earthrise');
const title = stage.querySelector('.title');

drive(stage, (p) => {
  const tIn = easeOutCubic(range(p, 0.08, 0.24));
  const tOut = range(p, 0.42, 0.52);
  title.style.opacity = String(tIn * (1 - tOut));
  title.style.transform = `translate3d(0, ${-p * 6}vh, 0)`;
});
```

## Scrivi i beat come finestre

La coreografia di una sezione è una lista di **finestre di avanzamento**, scritta una volta in cima al file con un commento per beat. Se cambi una finestra, sai esattamente quale beat si è spostato.

```js
// 0.00–0.18  la polvere si toglie dall'obiettivo
// 0.04–0.50  il soggetto sale nell'inquadratura
// 0.10–0.50  il titolo si mette a fuoco
// 0.70–1.00  tutto si solleva; il raccordo del fondo riempie lo schermo
const BEATS = { dust: [0, 0.18], rise: [0.04, 0.5], title: [0.1, 0.5], exit: [0.7, 1] };
```

Dentro una finestra addolcisci con `easeOutCubic` (arriva e si assesta) o con `smoothstep` (addolcisce tutti e due i capi). Non aggiungere mai una `transition` CSS a una proprietà che il loop scrive: le due cose si combattono e il movimento resta indietro.

## Cambi discreti

Quando lo scroll entra in un passo nuovo (una nuova tappa, l'etichetta di un nuovo capitolo), aggiorna il DOM **solo quando cambia l'indice**, non a ogni frame:

```js
let current = -1;
drive(section, (p) => {
  const step = Math.min(STEPS.length - 1, Math.floor(range(p, 0.06, 0.92) * STEPS.length));
  if (step !== current) {
    current = step;
    label.textContent = STEPS[step].title;
  }
});
```

## In React e Next.js

- Chiama `startScroll()` una volta in un `useEffect` di primo livello e restituisci la sua funzione di stop.
- Ogni sezione si iscrive nel suo `useEffect` con `drive(ref.current, …)` e restituisce la funzione che la disiscrive. Agli elementi si arriva con i ref; gli stili si scrivono in `ref.current.style`.
- `useState` solo per i passi discreti, aggiornato solo quando cambia l'indice (come sopra).
- App Router di Next.js: il motore e ogni sezione a scroll sono client component (`'use client'`). Avvia il loop in un client component montato una volta nel layout radice.

## Trappole

- **Lo sticky muore sotto `overflow: hidden`.** Qualsiasi antenato con `overflow: hidden | auto | scroll` diventa il contenitore dello scroll e il pin smette di funzionare. Per fermare lo scroll orizzontale metti `overflow-x: clip` su `html, body`: taglia senza creare un contenitore di scroll.
- **Un `transform` su un antenato** cambia anche ciò a cui si agganciano `position: sticky` e `fixed`.
- **Usa `svh` per l'altezza delle scene** (`440svh`), non `vh`, così le barre dei browser mobili non cambiano la lunghezza della scena a metà scroll. Il figlio fissato usa `100svh`.
- **Non leggere il layout dentro una scrittura.** In un frame leggi prima tutti i rect, poi scrivi tutti gli stili.
- **Il movimento ridotto tiene la mappatura.** La pagina si muove ancora con la barra di scorrimento (la guida il visitatore), ma senza la smussatura di Lenis. Ogni deriva d'atmosfera si ferma.
