# Integrazione con lo scroll

## Un solo driver: timeline con ScrollTrigger + scrub

Lo ScrollTrigger va **sulla timeline**: così lo scrub la muove e la ammorbidisce. Non spostarla a mano con `onUpdate: (self) => timeline.progress(self.progress)`: `self.progress` è il valore grezzo dello scroll e lo smoothing di `scrub: 1` si perde.

```js
gsap.registerPlugin(ScrollTrigger);

// fissa (pin) uno stage alto 100vh mentre lo scroll guida la timeline della scena
const timeline = gsap.timeline({
  defaults: { ease: 'none' },
  scrollTrigger: {
    trigger: '.stage',
    start: 'top top',
    end: '+=200%',
    scrub: 1,               // 1 s di recupero morbido; true = aggancio rigido
    pin: true,
  },
});
timeline.to(sections.hero.position, { y: -6 }, 0)
        .to(camera.position, { z: 4, y: 2 }, 0.4);
```

Regola: lo scrub è l'UNICO driver dell'animazione. Nessun secondo ciclo rAF sugli stessi oggetti.

## Disegnare la scena

GSAP cambia i valori, ma Three.js mostra qualcosa solo quando chiami `renderer.render`. Usa il ticker di GSAP, che è già il ciclo della pagina, e disegna solo se qualcosa è cambiato:

```js
let dirty = true;                                   // primo disegno subito, prima di ogni scroll
const requestRender = () => { dirty = true; };
timeline.eventCallback('onUpdate', requestRender);
addEventListener('resize', requestRender);

const draw = () => {
  if (!dirty) return;
  dirty = false;
  renderer.render(scene, camera);
};
gsap.ticker.add(draw);
```

- Chiama `requestRender` anche quando finisce di caricarsi una texture o un modello (`new THREE.TextureLoader().load(url, requestRender)`).
- Se qualcosa si muove sempre (particelle, shader con il tempo), togli il controllo su `dirty` e disegna a ogni tick.
- Allo smontaggio: `gsap.ticker.remove(draw)`, `timeline.scrollTrigger.kill()`, `timeline.kill()`.

## Livelli di parallasse (senza pin)

```js
document.querySelectorAll('[data-speed]').forEach((el) => {
  gsap.to(el, {
    yPercent: () => (el.dataset.speed - 1) * 100,
    ease: 'none',
    scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true },
  });
});
```

## Camera guidata dall'avanzamento (scroll nativo, senza pin)

```js
const tl = gsap.timeline({
  scrollTrigger: { trigger: '#story', start: 'top bottom', end: 'bottom top', scrub: true },
});
tl.fromTo(camera.position, { z: 12 }, { z: 2 })
  .fromTo(camera.rotation, { x: -0.15 }, { x: 0 }, 0);
tl.eventCallback('onUpdate', requestRender);
```

## Scroll morbido con Lenis (facoltativo)

L'integrazione documentata da Lenis, la stessa di `scroll-film/references/engine.md`: il ticker di GSAP guida Lenis, quindi c'è un solo ciclo e niente `scrollerProxy`.

```js
const lenis = new Lenis({ smoothWheel: true });   // senza Lenis togli anche le righe che lo usano
lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
```

## Pausa quando la scheda è nascosta

```js
document.addEventListener('visibilitychange', () => {
  const hidden = document.hidden;
  if (hidden) lenis?.stop(); else lenis?.start();
  gsap.globalTimeline.timeScale(hidden ? 0 : 1);
});
```

## Trappole

- `scrub: true` segue ogni scatto della rotella: con una camera in movimento usa `scrub: 1`
- Una costante usata prima di essere dichiarata (la timeline dentro lo ScrollTrigger che la crea) dà `Cannot access … before initialization`
- Spazio del pin: il pin sposta il layout — se lo spazio lo gestisci tu, usa `pinSpacing: false` e un padding manuale
- Le trasformazioni della camera litigano con le trasformazioni CSS sullo stesso elemento: mai entrambe
