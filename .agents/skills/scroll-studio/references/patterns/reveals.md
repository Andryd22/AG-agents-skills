# Rivelazioni

L'entrata discreta di tutto quello che sta sotto e fra le scene fissate. Segna un elemento con `data-reveal`: la prima volta che si vede prende `.is-in` e il CSS fa il resto.

## Visibile senza JavaScript

Nascondi gli elementi da rivelare solo dopo che lo script è partito. Metti questo per primo nell'`<head>`, prima di qualsiasi foglio di stile:

```html
<script>document.documentElement.classList.add('js')</script>
```

```css
.js [data-reveal] {
  opacity: 0;
  transform: translate3d(0, 24px, 0);
  transition: opacity 0.8s cubic-bezier(0.16, 1, 0.3, 1), transform 0.8s cubic-bezier(0.16, 1, 0.3, 1);
  transition-delay: calc(var(--i, 0) * 70ms);
}
.js [data-reveal].is-in { opacity: 1; transform: none; }
@media (prefers-reduced-motion: reduce) {
  .js [data-reveal] { opacity: 1; transform: none; transition: none; }
}
```

Scagliona gli elementi fratelli con un indice: `<li data-reveal style="--i: 2">`.

## L'observer

```js
/** Osserva i [data-reveal] dentro root, compresi quelli aggiunti dopo. Restituisce stop(). */
export function watchReveals(root = document) {
  if (!('IntersectionObserver' in window)) {
    // Niente observer, niente elementi nascosti: mostra tutto subito.
    root.querySelectorAll('[data-reveal]').forEach((el) => el.classList.add('is-in'));
    return () => {};
  }
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        if (!e.isIntersecting) continue;
        e.target.classList.add('is-in');
        io.unobserve(e.target); // una volta sola; non si ripete tornando su
      }
    },
    { rootMargin: '0px 0px -10% 0px' },
  );
  const watch = () => root.querySelectorAll('[data-reveal]:not(.is-in)').forEach((el) => io.observe(el));
  watch();
  // Prende anche quello che viene renderizzato dopo (routing lato client, sezioni lazy, hot reload).
  const mo = new MutationObserver(watch);
  mo.observe(root === document ? document.body : root, { childList: true, subtree: true });
  return () => {
    mo.disconnect();
    io.disconnect();
  };
}
```

In React dai a ogni sezione il suo `watchReveals(ref.current)` in un `useEffect`, così una sezione che si monta tardi non resta mai nascosta.

## Note

- Se l'elemento ha anche un transform all'hover, libera il transform quando l'entrata finisce: la regola `.is-in` imposta `transform: none`, quindi le regole di hover sull'elemento stesso valgono ancora.
- Gli elementi dentro una scena fissata non usano le rivelazioni: li guida l'avanzamento della scena.
- Se lo script si rompe prima che parta `watchReveals`, la classe `js` c'è già e gli elementi restano nascosti. Carica presto il codice delle rivelazioni, oppure aggiungi un ripiego di 2 secondi che segna `.is-in` su tutti.
