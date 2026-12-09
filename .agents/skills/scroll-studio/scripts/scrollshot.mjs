#!/usr/bin/env node
// scrollshot: fotografa una pagina ai checkpoint dello scroll, su un desktop e su un telefono, e scrive
// un report di QA, così una pagina guidata dallo scroll si controlla dove cambia davvero, non solo in cima.
// Adattato da scrolltide/ai-studio-skill (MIT, vedi LICENSE.txt della skill).
//
//   node scrollshot.mjs <url | pagina.html | cartella> [cartella-output] [opzioni]
//
//   url           un server di sviluppo avviato o una pagina online, es. http://localhost:5173
//   pagina.html   un file singolo; la sua cartella viene servita su una porta locale
//   cartella      l'output di una build (dist/, build/, out/); servito su una porta locale
//   cartella-output  dove scrivere screenshot e report (predefinita: .scroll-studio/shots)
//
//   --stops 0,25,50,75,100   checkpoint, in % dell'altezza scorrevole
//   --wait 900               ms per far assestare la pagina a ogni checkpoint
//   --settle 1500            ms di attesa dopo il caricamento, prima del primo checkpoint (entrate, preloader)
//   --only desktop|mobile    un solo viewport invece di tutti e due
//   --reduced                fa anche un giro con prefers-reduced-motion: reduce
//
// Serve Playwright, nel progetto o globale:
//   npm i -D playwright
//   npx playwright install chromium
// Con il solo playwright-core installato usa un Chrome o un Edge già installato.
//
// Esce con 1 quando trova qualcosa di bloccante (errori della pagina, richieste fallite, immagini
// rotte, scroll orizzontale), così uno script può fermarsi lì.
import { createHash } from 'node:crypto';
import { createReadStream, existsSync, mkdirSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { basename, dirname, extname, join, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';

const argv = process.argv.slice(2);
const flag = (name, fallback) => {
  const i = argv.indexOf(`--${name}`);
  return i === -1 ? fallback : argv[i + 1];
};
const SWITCHES = new Set(['--reduced']); // flag senza valore
const positional = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && argv[i - 1].startsWith('--') && !SWITCHES.has(argv[i - 1])));
const target = positional[0];
if (!target) {
  console.log(readUsage());
  process.exit(2);
}
const outDir = resolve(positional[1] ?? join('.scroll-studio', 'shots'));
const stops = flag('stops', '0,25,50,75,100').split(',').map(Number).filter((n) => n >= 0 && n <= 100);
const wait = Number(flag('wait', 900));
const settle = Number(flag('settle', 1500));
const only = flag('only', '');
const reduced = argv.includes('--reduced');

const VIEWS = [
  { name: 'desktop', viewport: { width: 1440, height: 900 }, isMobile: false, hasTouch: false },
  { name: 'mobile', viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true },
].filter((v) => !only || v.name === only);

function readUsage() {
  return 'uso: node scrollshot.mjs <url | pagina.html | cartella> [cartella-output] [--stops 0,25,50,75,100] [--wait 900] [--settle 1500] [--only desktop|mobile] [--reduced]';
}

/* ------------------------------------------------------------ playwright */

async function loadChromium() {
  // Cerca prima nel progetto controllato, poi dove sta questo script.
  const bases = [join(process.cwd(), 'noop.js'), import.meta.url];
  for (const base of bases) {
    for (const name of ['playwright', 'playwright-core']) {
      try {
        const mod = await import(pathToFileURL(createRequire(base).resolve(name)).href);
        const chromium = mod.chromium ?? mod.default?.chromium;
        if (chromium) return chromium;
      } catch {}
    }
  }
  return null;
}

async function launch(chromium) {
  const attempts = [{}, { channel: 'chrome' }, { channel: 'msedge' }];
  let last;
  for (const opts of attempts) {
    try {
      return await chromium.launch(opts);
    } catch (e) {
      last = e;
    }
  }
  throw last;
}

/* ------------------------------------------------------------ server statico */

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.map': 'application/json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
  '.avif': 'image/avif', '.gif': 'image/gif', '.ico': 'image/x-icon', '.mp4': 'video/mp4',
  '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2', '.woff': 'font/woff',
  '.ttf': 'font/ttf', '.otf': 'font/otf', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json',
  '.hdr': 'application/octet-stream', '.ktx2': 'image/ktx2', '.wasm': 'application/wasm', '.txt': 'text/plain',
};

function serve(root) {
  const base = resolve(root);
  const server = createServer((req, res) => {
    const path = decodeURIComponent(new URL(req.url, 'http://local').pathname);
    let file = resolve(base, '.' + path);
    if (file !== base && !file.startsWith(base + sep)) return res.writeHead(403).end();
    if (existsSync(file) && statSync(file).isDirectory()) file = join(file, 'index.html');
    // Le rotte lato client (senza estensione) ripiegano sulla shell dell'app; un asset mancante resta un 404.
    if (!existsSync(file) && !extname(path)) file = join(base, 'index.html');
    if (!existsSync(file)) return res.writeHead(404).end();
    const size = statSync(file).size;
    const type = TYPES[extname(file).toLowerCase()] ?? 'application/octet-stream';
    const range = /bytes=(\d*)-(\d*)/.exec(req.headers.range ?? '');
    if (range) {
      const start = range[1] ? Number(range[1]) : 0;
      const end = range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
      res.writeHead(206, { 'Content-Type': type, 'Content-Length': end - start + 1, 'Content-Range': `bytes ${start}-${end}/${size}`, 'Accept-Ranges': 'bytes' });
      return createReadStream(file, { start, end }).pipe(res);
    }
    res.writeHead(200, { 'Content-Type': type, 'Content-Length': size, 'Accept-Ranges': 'bytes' });
    createReadStream(file).pipe(res);
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

async function resolveTarget(t) {
  if (/^https?:\/\//.test(t)) return { url: t, server: null };
  const p = resolve(t);
  if (!existsSync(p)) throw new Error(`non trovato: ${t}`);
  const isDir = statSync(p).isDirectory();
  const server = await serve(isDir ? p : dirname(p));
  const { port } = server.address();
  return { url: `http://127.0.0.1:${port}/${isDir ? '' : encodeURIComponent(basename(p))}`, server };
}

/* ------------------------------------------------------------ sonde nella pagina */

const pad = (n) => String(n).padStart(3, '0');
const sha = (buf) => createHash('sha1').update(buf).digest('hex');
const pause = (ms) => new Promise((r) => setTimeout(r, ms));

async function scrollTo(page, y) {
  // Ci arriva mezzo schermo alla volta, due frame per passo, così tutto quello che lo scroll guida
  // (un film a fotogrammi, un percorso disegnato, un contatore) vede le posizioni intermedie come in una visita vera.
  await page.evaluate(async (to) => {
    const from = window.scrollY;
    const steps = Math.max(1, Math.min(60, Math.ceil(Math.abs(to - from) / (innerHeight * 0.5))));
    for (let i = 1; i <= steps; i++) {
      window.scrollTo(0, from + ((to - from) * i) / steps);
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }
  }, y);
}

const PROBE_SIDEWAYS = () => {
  const y = window.scrollY;
  window.scrollTo(99999, y);
  const canScrollX = window.scrollX > 0;
  window.scrollTo(0, y);
  if (!canScrollX) return { sideways: false, culprits: [] };
  const vw = document.documentElement.clientWidth;
  const clips = (el) => {
    for (let a = el.parentElement; a && a !== document.body && a !== document.documentElement; a = a.parentElement) {
      const o = getComputedStyle(a).overflowX;
      if (o !== 'visible') return true;
    }
    return false;
  };
  const describe = (el) => el.tagName.toLowerCase() + (el.id ? `#${el.id}` : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const culprits = [...document.querySelectorAll('body *')]
    .filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.right > vw + 1 && getComputedStyle(el).position !== 'fixed' && !clips(el);
    })
    .slice(0, 6)
    .map((el) => `${describe(el)} (bordo destro a ${Math.round(el.getBoundingClientRect().right)}px su ${vw}px)`);
  return { sideways: true, culprits };
};

const PROBE_PAGE = () => {
  const family = (f) => f.family.replace(/["']/g, '');
  const loadedFonts = [...new Set([...document.fonts].filter((f) => f.status === 'loaded').map(family))];
  const declaredFonts = new Set([...document.fonts].map(family));
  const h1 = document.querySelector('h1');
  const h1Font = h1 ? getComputedStyle(h1).fontFamily.split(',')[0].replace(/["']/g, '').trim() : null;
  const generic = ['serif', 'sans-serif', 'monospace', 'system-ui', 'cursive', 'fantasy', 'ui-sans-serif', 'ui-serif', 'ui-monospace', '-apple-system', 'BlinkMacSystemFont'];
  return {
    title: document.title,
    screens: +(document.documentElement.scrollHeight / innerHeight).toFixed(1),
    ground: { html: getComputedStyle(document.documentElement).backgroundColor, body: getComputedStyle(document.body).backgroundColor },
    loadedFonts,
    h1: h1
      ? {
          text: h1.textContent.trim().replace(/\s+/g, ' ').slice(0, 80),
          font: h1Font,
          // declared = la pagina lo carica come web font; un font di sistema non è mai dichiarato.
          fontDeclared: declaredFonts.has(h1Font),
          fontLoaded: generic.includes(h1Font) || loadedFonts.includes(h1Font),
        }
      : null,
    videos: [...document.querySelectorAll('video')].map((v) => ({ src: (v.currentSrc || v.src || '').slice(-90), readyState: v.readyState, paused: v.paused, error: v.error ? v.error.code : null })),
    brokenImages: [...document.images].filter((i) => i.complete && i.naturalWidth === 0 && (i.currentSrc || i.src)).map((i) => (i.currentSrc || i.src).slice(-120)),
    reducedMotionRules: [...document.styleSheets].some((s) => {
      try {
        return [...s.cssRules].some((r) => r.media && /prefers-reduced-motion/.test(r.media.mediaText));
      } catch {
        return false;
      }
    }),
  };
};

/* ------------------------------------------------------------ un viewport */

async function run(browser, url, view, { stopsFor, motion, label }) {
  const context = await browser.newContext({
    viewport: view.viewport, isMobile: view.isMobile, hasTouch: view.hasTouch,
    deviceScaleFactor: 1, reducedMotion: motion,
  });
  const page = await context.newPage();
  const log = { consoleErrors: [], pageErrors: [], failedRequests: [], abortedRequests: 0, httpErrors: [], requests: [] };
  // Il browser chiede /favicon.ico da solo; una pagina che non ce l'ha non è rotta.
  const favicon = (u) => /\/favicon\.ico(\?|$)/.test(u ?? '');
  page.on('console', (m) => m.type() === 'error' && !favicon(m.location()?.url) && log.consoleErrors.push(m.text().slice(0, 300)));
  page.on('pageerror', (e) => log.pageErrors.push(String(e.message).slice(0, 300)));
  page.on('requestfailed', (r) => {
    const why = r.failure()?.errorText ?? 'failed';
    // Gli elementi media annullano di continuo le loro richieste a intervalli: non è un errore.
    if (why.includes('ERR_ABORTED')) log.abortedRequests++;
    else if (!favicon(r.url())) log.failedRequests.push(`${why} ${r.url().slice(0, 160)}`);
  });
  page.on('response', (r) => r.status() >= 400 && !favicon(r.url()) && log.httpErrors.push(`${r.status()} ${r.url().slice(0, 160)}`));
  page.on('request', (r) => log.requests.push({ url: r.url(), type: r.resourceType() }));

  const shots = [];
  await page.goto(url, { waitUntil: 'commit', timeout: 45000 });
  if (view.name === 'desktop' && motion === 'no-preference') {
    await pause(350);
    const file = join(outDir, 'desktop-first-paint.png');
    await page.screenshot({ path: file }).catch(() => {});
    shots.push({ stop: 'first paint', file });
  }
  await page.waitForLoadState('load', { timeout: 45000 }).catch(() => {});
  await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
  await page.evaluate(() => document.fonts?.ready).catch(() => {});
  await pause(settle);

  const max = await page.evaluate(() => Math.max(0, document.documentElement.scrollHeight - innerHeight));
  // Una pagina di una sola schermata ha un checkpoint; fotografarla cinque volte sembrerebbe solo "bloccata".
  const checkpoints = max < 10 ? [0] : stopsFor;
  let previous = null;
  for (const s of checkpoints) {
    const y = Math.round((max * s) / 100);
    await scrollTo(page, y);
    await pause(wait);
    const at = await page.evaluate(() => window.scrollY);
    const file = join(outDir, `${label}-${pad(s)}.png`);
    const buf = await page.screenshot({ path: file });
    const hash = sha(buf);
    shots.push({ stop: `${s}%`, file, scrollY: at, reached: Math.abs(at - y) <= Math.max(4, max * 0.01), sameAsPrevious: previous !== null && hash === previous });
    previous = hash;
  }

  const sideways = await page.evaluate(PROBE_SIDEWAYS);
  const probe = await page.evaluate(PROBE_PAGE);
  const origin = new URL(page.url()).origin;
  const foreignMedia = {};
  for (const r of log.requests) {
    if (r.type !== 'image' && r.type !== 'media') continue;
    let host;
    try {
      const u = new URL(r.url);
      if (u.protocol === 'data:' || u.protocol === 'blob:' || u.origin === origin) continue;
      host = u.host;
    } catch {
      continue;
    }
    foreignMedia[host] = (foreignMedia[host] ?? 0) + 1;
  }
  await context.close();
  delete log.requests;
  return { viewport: `${view.viewport.width}x${view.viewport.height}`, motion, shots, sideways, ...probe, foreignMedia, ...log };
}

/* ------------------------------------------------------------ avvio */

const chromium = await loadChromium();
if (!chromium) {
  console.error('Playwright non è installato. Nella cartella del progetto lancia:\n  npm i -D playwright\n  npx playwright install chromium');
  process.exit(2);
}
mkdirSync(outDir, { recursive: true });
const { url, server } = await resolveTarget(target);
let browser;
try {
  browser = await launch(chromium);
} catch (e) {
  console.error(`Impossibile avviare un browser (${String(e.message).split('\n')[0]}).\nLancia: npx playwright install chromium`);
  server?.close();
  process.exit(2);
}

const report = { target, url, at: new Date().toISOString(), stops, views: {} };
try {
  for (const view of VIEWS) report.views[view.name] = await run(browser, url, view, { stopsFor: stops, motion: 'no-preference', label: view.name });
  if (reduced) report.views.reduced = await run(browser, url, VIEWS[0], { stopsFor: [0, 50, 100], motion: 'reduce', label: 'reduced' });
} finally {
  await browser.close();
  server?.close();
}
writeFileSync(join(outDir, 'report.json'), JSON.stringify(report, null, 2));

/* ------------------------------------------------------------ riepilogo */

const blocking = [];
const notes = [];
for (const [name, v] of Object.entries(report.views)) {
  const tag = `[${name}]`;
  if (v.pageErrors.length) blocking.push(`${tag} errori di script (${v.pageErrors.length}): ${v.pageErrors[0]}`);
  if (v.consoleErrors.length) blocking.push(`${tag} errori in console (${v.consoleErrors.length}): ${v.consoleErrors[0]}`);
  if (v.failedRequests.length) blocking.push(`${tag} richieste fallite (${v.failedRequests.length}): ${v.failedRequests[0]}`);
  if (v.httpErrors.length) blocking.push(`${tag} errori HTTP (${v.httpErrors.length}): ${v.httpErrors[0]}`);
  if (v.brokenImages.length) blocking.push(`${tag} immagini rotte (${v.brokenImages.length}): ${v.brokenImages[0]}`);
  if (v.sideways.sideways) blocking.push(`${tag} la pagina scorre di lato; le parti più larghe: ${v.sideways.culprits.join('; ') || 'sconosciute'}`);
  for (const vid of v.videos) if (vid.error !== null || vid.readyState < 2) blocking.push(`${tag} video non riproducibile (readyState ${vid.readyState}, errore ${vid.error}): ${vid.src}`);
  if (v.h1 && !v.h1.fontLoaded && v.h1.fontDeclared) blocking.push(`${tag} il web font dell'h1 "${v.h1.font}" non si è mai caricato: si vede un font di riserva`);
  else if (v.h1 && !v.h1.fontLoaded) notes.push(`${tag} l'h1 chiede "${v.h1.font}", che non è un web font caricato: va bene se è un font di sistema, altrimenti manca il link del font`);
  if (!v.h1) notes.push(`${tag} nessun <h1> nella pagina`);
  const same = v.shots.filter((s) => s.sameAsPrevious).map((s) => s.stop);
  if (same.length) notes.push(`${tag} identico al checkpoint precedente a ${same.join(', ')}: una scena che dovrebbe muoversi potrebbe essere bloccata`);
  const missed = v.shots.filter((s) => s.reached === false).map((s) => s.stop);
  if (missed.length) notes.push(`${tag} impossibile scorrere fino a ${missed.join(', ')} (qualcosa blocca la posizione dello scroll)`);
  const hosts = Object.entries(v.foreignMedia);
  if (hosts.length) notes.push(`${tag} immagini o video da altri host: ${hosts.map(([h, n]) => `${h} (${n})`).join(', ')}. Servi dal progetto tutto quello che non sta sul tuo CDN.`);
  if (/rgba\(0, 0, 0, 0\)|transparent/.test(v.ground.html) && /rgba\(0, 0, 0, 0\)|transparent/.test(v.ground.body)) notes.push(`${tag} nessun colore di fondo su html o body: il primo paint è bianco`);
  if (name !== 'reduced' && !v.reducedMotionRules) notes.push(`${tag} nessuna regola prefers-reduced-motion nei fogli di stile (potrebbe stare negli script)`);
}

const d = report.views.desktop ?? report.views.mobile;
console.log(`\nscrollshot  ${url}`);
if (d) console.log(`titolo "${d.title}"  ·  schermate in altezza: ${d.screens}  ·  h1 "${d.h1?.text ?? '-'}" in ${d.h1?.font ?? '-'}`);
console.log(`\nscreenshot in ${outDir}`);
for (const [name, v] of Object.entries(report.views)) console.log(`  ${name.padEnd(8)} ${v.shots.map((s) => basename(s.file)).join('  ')}`);
console.log(blocking.length ? `\nBLOCCANTI (${blocking.length})\n  ${blocking.join('\n  ')}` : '\nniente di bloccante');
if (notes.length) console.log(`\nnote\n  ${notes.join('\n  ')}`);
console.log(`\nreport completo: ${join(outDir, 'report.json')}\nOra apri gli screenshot e guardali.`);
process.exit(blocking.length ? 1 : 0);
