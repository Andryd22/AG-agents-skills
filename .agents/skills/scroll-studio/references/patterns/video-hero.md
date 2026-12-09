# L'hero con un video in loop

La pagina più semplice della libreria: un solo film in loop a tutto schermo dietro un hero, il testo ancorato a una parte tranquilla dell'inquadratura, un'entrata scaglionata. Aurora, Monsoon, Glacier e Fluxora hanno questa forma (Fluxora fa l'entrata in CSS puro, come qui sotto); Visor invece tiene il suo film in una cornice 16:9 arrotondata. Usalo quando la pagina è una schermata sola, o quando il film fa da atmosfera e non è qualcosa che il visitatore guida (per un film guidato dal visitatore vedi `film.md`).

## Markup

```html
<section class="hero">
  <video class="hero__film" autoplay muted loop playsinline preload="auto" poster="/media/hero-poster.webp" aria-hidden="true">
    <source src="/media/hero.webm" type="video/webm" />
    <source src="/media/hero.mp4" type="video/mp4" />
  </video>
  <div class="hero__copy">
    <p class="hero__note rise" style="--d: 0.1s">Two commissions open this winter</p>
    <h1 class="hero__title rise" style="--d: 0.2s">Technology crafted for all.<br />Not <em class="serif">machines</em>.</h1>
    <p class="hero__sub rise" style="--d: 0.35s">…</p>
    <div class="hero__cta rise" style="--d: 0.5s"><a class="btn" href="#contact">Book a call</a></div>
  </div>
</section>
```

## Il film appare quando può partire

Parti con il video invisibile sopra il colore di fondo e fallo apparire quando può davvero partire, così il primo paint non è mai un riquadro nero o un fotogramma caricato a metà.

```css
.hero { position: relative; min-height: 100svh; overflow: clip; background: var(--ground); }
.hero__film { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; opacity: 0; transition: opacity 0.9s cubic-bezier(0.16, 1, 0.3, 1); }
.hero__film.is-ready { opacity: 1; }
.hero__copy { position: relative; z-index: 1; }
```

```js
const film = document.querySelector('.hero__film');
const ready = () => film.classList.add('is-ready');
if (film.readyState >= 3) ready();
else film.addEventListener('canplay', ready, { once: true });
```

## L'entrata

Un solo keyframe, scaglionato con un ritardo per blocco. Nessuna libreria di animazione.

```css
@keyframes rise {
  from { opacity: 0; transform: translate3d(0, 18px, 0); }
  to { opacity: 1; transform: none; }
}
.rise { animation: rise 0.8s cubic-bezier(0.16, 1, 0.3, 1) both; animation-delay: var(--d, 0s); }
@media (prefers-reduced-motion: reduce) {
  .rise { animation: none; }
  .hero__film { transition: none; }
}
```

## Codifica il loop

```bash
# H.264, senza audio, avvio veloce, 1080p
ffmpeg -i in.mp4 -an -vf "scale=1920:-2" -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart public/media/hero.mp4
# WebM VP9, di solito più leggero
ffmpeg -i in.mp4 -an -vf "scale=1920:-2" -c:v libvpx-vp9 -b:v 0 -crf 34 -row-mt 1 public/media/hero.webm
# Poster dal primo fotogramma
ffmpeg -i public/media/hero.mp4 -frames:v 1 -c:v libwebp -quality 80 public/media/hero-poster.webp
```

Tieni il loop di un hero sotto i 6 MB circa. Se il primo e l'ultimo fotogramma non coincidono, taglia il loop dove coincidono, oppure riproduci la clip in avanti e poi al contrario e codifica quella.

## Leggibilità sopra il film

Scegli o genera un film con una zona tranquilla dove il testo può stare per tutto il loop e ancoralo lì. Sposta il film (`object-position`) prima di scurirlo. Se il testo combatte ancora con l'immagine, usa un'ombra morbida sul testo (`0 2px 18px rgb(0 0 0 / 0.4)`) o un gradiente solo sotto il testo, mai un velo scuro uniforme su tutto il film.
