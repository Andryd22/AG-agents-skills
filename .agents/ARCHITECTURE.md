# Architettura dell'Antigravity Kit

> Agenti, skill e regole che trasformano Antigravity in una squadra di specialisti.

---

## 📋 Panoramica

L'Antigravity Kit è un sistema modulare fatto di:

- **12 agenti specialisti**: custom agent di Antigravity, eseguiti come subagent
- **33 skill**: conoscenze di dominio e slash command (`/kit-plan`, `/debug`, `/test`, ...)
- **2 regole**: `GEMINI.md` (sempre attiva) e `caveman-rules.md`

---

## 🏗️ Struttura delle cartelle

```plaintext
.agents/
├── ARCHITECTURE.md          # Questo file
├── agents/                  # 12 agenti specialisti (custom agent)
├── skills/                  # 33 skill (anche slash command)
├── rules/                   # GEMINI.md (sempre attiva), caveman-rules.md
├── scripts/                 # 3 comandi e un modulo comune
├── THIRD_PARTY_NOTICES.md   # Fonti e licenze delle parti di terzi
├── .markdownlint.jsonc      # Regole markdownlint per i file .md del kit
└── .ag-kit.json             # Manifest v2: hash per file, versione e origine
```

L'installer traccia ogni file con hash SHA-256: aggiorna o rimuove solo i file gestiti, conserva le aggiunte personali e si ferma sui conflitti. `--dry-run` mostra il piano; `--force` sostituisce i file in conflitto salvandoli in `.agents.backups/`; `--backup` conserva lì i file sostituiti anche senza conflitti (di norma non c'è backup); `restore <backup>` ripristina con controllo dei conflitti. Manifest legacy senza hash e vecchia `.agent/` non autorizzano cancellazioni per cartella.

---

## 🤖 Agenti (12)

Custom agent di Antigravity (`.agents/agents/<nome>.md`): il frontmatter fissa gli strumenti (con i nomi di Antigravity) e il modello (`inherit`); il corpo è il system prompt e nomina le skill dell'agente ("Le tue skill"). I custom agent ereditano tutte le skill del workspace, quindi il frontmatter non ha la chiave `skills`: i suoi percorsi verrebbero risolti dalla cartella dell'agente e fallirebbero per gli agenti fatti di un solo file. `GEMINI.md` fa passare ogni richiesta da `intelligent-routing` e delega con `invoke_subagent`; dove i custom agent non ci sono il file dell'agente viene letto e applicato direttamente.

| Agente | Ambito | Skill |
| --- | --- | --- |
| `orchestrator` | Coordinamento di più agenti | clean-code, parallel-agents, brainstorm, architecture, powershell-windows |
| `explorer-agent` | Analisi del codice | clean-code, architecture, brainstorm, debug |
| `frontend-specialist` | UI/UX web, prestazioni, SEO | clean-code, nextjs-react-expert, web-design-guidelines, tailwind-patterns, frontend-design, ui-ux-pro-max, scroll-film, scroll-studio |
| `backend-specialist` | API, database, revisione di sicurezza, deploy | clean-code, nodejs-best-practices, python-patterns, api-patterns, database-design, powershell-windows, rust-pro, scrapling |
| `api-designer` | Contratti API, OpenAPI | clean-code, api-patterns, nodejs-best-practices |
| `test-engineer` | Strategie di test, TDD | clean-code, test, webapp-testing |
| `qa-automation-engineer` | Test E2E, job di test in CI | clean-code, webapp-testing, test, web-design-guidelines |
| `debugger` | Analisi della causa radice | clean-code, debug |
| `ai-ml-engineer` | LLM, RAG, prompt; ML classico e data mining | clean-code, prompt-engineering, classic-ml, api-patterns, scrapling |
| `scroll-experience-architect` | Esperienze scroll 3D, cinematiche, video | three-js, scroll-film, scroll-world, scroll-studio |
| `latex-specialist` | LaTeX accademico, appunti, paper | clean-code, latex-tutor, latex-review |
| `documentation-writer` | Documentazione (solo su richiesta) | clean-code |

Non c'è un agente dedicato a sicurezza, prestazioni, SEO, database o DevOps: revisioni di sicurezza, schema e deploy spettano a `backend-specialist`, prestazioni web e SEO a `frontend-specialist`. Anche i piani non hanno un agente: li scrive la skill `kit-plan`, lanciata dall'agente di turno o dall'`orchestrator`.

---

## ⌨️ Comandi (11)

Skill scritte per essere chiamate per nome. Antigravity le carica anche da solo quando la richiesta corrisponde alla loro descrizione.

| Comando | Descrizione |
| --- | --- |
| `/brainstorm` | Socratic Gate ed esplorazione delle opzioni |
| `/kit-plan` | Piano in `docs/PLAN-{slug}.md`, senza codice |
| `/orchestrate` | Coordinamento di più agenti |
| `/debug` | Indagine sistematica sui bug |
| `/test` | Genera ed esegue i test |
| `/status` | Stato del progetto: stack, git, piani aperti |
| `/caveman` | Risposte asciutte (on, off, lite, full, ultra) |
| `/ui-ux-pro-max` | Design con il database di stili cercabile |
| `/latex` | Appunti LaTeX: prepara il corso, capitolo da un PDF, figure in un capitolo, revisione |
| `/scroll-film` | Siti animati a scorrimento (scroll film) |
| `/scroll-studio` | Landing page e hero allo scroll partendo da una build Scrolltide, con screenshot ai checkpoint |

Funziona anche `/classic-ml`: è una skill di conoscenza (sotto) con un nome da comando. Per un'esperienza che unisce più tecniche di scroll c'è l'agente `scroll-experience-architect`.

---

## 🧩 Skill (33)

I 11 comandi qui sopra più 22 moduli di conoscenza, che gli agenti leggono quando il loro corpo li nomina o che Antigravity sceglie dalla descrizione.

### Base

| Skill | Descrizione |
| --- | --- |
| `intelligent-routing` | Sceglie gli agenti giusti e passa loro il lavoro |
| `clean-code` | Regole di scrittura del codice (globali) |
| `parallel-agents` | Schemi per coordinare più agenti |

### Frontend e UI

| Skill | Descrizione |
| --- | --- |
| `nextjs-react-expert` | Ottimizzazione delle prestazioni React e Next.js (regole Vercel) |
| `web-design-guidelines` | Audit di UI web: accessibilità, UX, prestazioni |
| `tailwind-patterns` | Utility di Tailwind CSS v4 |
| `frontend-design` | Pattern UI/UX, design system |

### Esperienze scroll

| Skill | Descrizione |
| --- | --- |
| `three-js` | Scene Three.js/WebGL guidate dallo scroll: scena, camera, scroll, prestazioni |
| `scroll-world` | Landing page "volo attraverso il mondo" da video pre-renderizzati |

### Backend e API

| Skill | Descrizione |
| --- | --- |
| `api-patterns` | REST, GraphQL, tRPC |
| `nodejs-best-practices` | Node.js: async, moduli |
| `python-patterns` | Standard Python, FastAPI |
| `scrapling` | Scraping e crawling di siti con Scrapling (Python), anche con protezioni anti-bot |
| `rust-pro` | Rust moderno asincrono, sistemi |
| `database-design` | Schema, indici, ORM |
| `powershell-windows` | Trappole di PowerShell su Windows |

### Test

| Skill | Descrizione |
| --- | --- |
| `webapp-testing` | E2E, Playwright |

### AI e dati

| Skill | Descrizione |
| --- | --- |
| `prompt-engineering` | Prompt per LLM, RAG, progettazione |
| `classic-ml` | Data mining e ML classico con pandas e scikit-learn |

### Accademico

| Skill | Descrizione |
| --- | --- |
| `latex-tutor` | Capitoli LaTeX in stile libro dalle slide, con figure ritagliate e diagrammi TikZ |
| `latex-review` | Controllo e revisione di un progetto LaTeX |

### Architettura

| Skill | Descrizione |
| --- | --- |
| `architecture` | Progettazione di sistemi, ADR |

---

## 🎯 Come si carica una skill

```plaintext
Richiesta → corrispondenza con la descrizione (o /nome) → legge SKILL.md
                                                             ↓
                                                     legge references/
                                                             ↓
                                                    esegue scripts/
```

### Struttura di una skill

```plaintext
nome-skill/
├── SKILL.md           # (Obbligatorio) Metadati e istruzioni, sotto le 500 righe
├── scripts/           # (Facoltativo) Script Python/Bash/JS
├── references/        # (Facoltativo) Modelli, documentazione
└── data/, assets/     # (Facoltativo) File di dati, immagini
```

`SKILL.md` segue la spec Agent Skills: `name` è uguale al nome della cartella (lettere minuscole, cifre, trattini), `description` dice cosa fa la skill e quando usarla.

---

## 📊 Script

### Script master (3 comandi e un modulo comune)

| Script | Scopo | Quando |
| --- | --- | --- |
| `checklist.py` | Schema, test, UX, struttura LaTeX se presente (+ smoke test con `--url`) | Durante lo sviluppo, prima del commit |
| `verify_all.py` | Controlli di base + API, accessibilità, smoke test con URL | Prima di un rilascio |
| `session_manager.py` | Stato del progetto: stack, LaTeX, git, piani (`/status`) | Quando serve |
| `check_support.py` | Esecuzione, raccolta degli output e stati comuni alle suite | Importato dai due comandi di verifica |

```bash
# Controllo rapido durante lo sviluppo
python .agents/scripts/checklist.py .

# Verifica completa prima del deploy
python .agents/scripts/verify_all.py . --url http://localhost:3000
```

Gli script di audit saltano `node_modules/`, le cartelle di build, `.agents/` e i backup del kit. Le suite distinguono `passed`, `failed`, `skipped`, `not_applicable`; uscite 0 (successo), 1 (errore), 2 (incompleto). `--json` include output ed errori. Un progetto vuoto non supera la verifica. La struttura LaTeX non equivale alla compilazione e un audit statico non sostituisce test funzionali o verifiche ML.

### Script delle skill

| Skill | Script | Scopo |
| --- | --- | --- |
| `api-patterns` | `api_validator.py` | Errori nelle specifiche OpenAPI, avvisi sugli endpoint |
| `database-design` | `schema_validator.py` | Chiavi, indici e nomi negli schema Prisma (avvisi); Drizzle è rilevato ma segnalato come non verificato |
| `frontend-design` | `ux_audit.py`, `markup.py` | Focus, immagini, movimento, struttura; lo stile dà solo avvisi. `markup.py` legge i tag per i due audit |
| `frontend-design` | `accessibility_checker.py` | Difetti di accessibilità certi (errori) e probabili (avvisi) |
| `nextjs-react-expert` | `react_performance_checker.py` | Suggerimenti statici sulle prestazioni React |
| `test` | `test_runner.py` | Esegue la suite di test del progetto |
| `latex-tutor` | `slides.py` | Testo e immagini delle slide e ritagli delle figure dai PDF delle lezioni; pagine delle figure nel PDF compilato |
| `latex-review` | `check_project.py` | Label, riferimenti, immagini, segnaposto e convenzioni di un progetto LaTeX |
| `webapp-testing` | `playwright_runner.py` | Smoke test di un URL in esecuzione (`skipped` senza Playwright) |
| `ui-ux-pro-max` | `search.py`, `core.py`, `design_system.py` | Cercano nel database di design in `data/` |
| `scroll-film` | `assemble.sh`, `chain-step.sh` | Montaggio della catena di video (bash, ffmpeg ≥ 5.1) |
| `scroll-film` | `verify.js` | Screenshot e test di jank (puppeteer-core) |
| `scroll-studio` | `scrollshot.mjs` | Screenshot ai checkpoint dello scroll su desktop e telefono e report di QA (Playwright) |

In `scroll-world/references/` ci sono anche `knockout.py` (rimozione dello sfondo) e `scrub-engine.js` (il motore di scrub).

---

## 📊 Numeri

| Voce | Valore |
| --- | --- |
| **Agenti** | 12 |
| **Skill** | 33 (11 comandi) |
| **Regole** | 2 |
| **Script** | 3 comandi master + 1 modulo comune + 17 nelle skill |

I numeri li controlla `.github/scripts/validate_kit.py` nella CI.

---

## 🔗 Riferimento rapido

| Serve | Agente | Skill |
| --- | --- | --- |
| App web | `frontend-specialist` | nextjs-react-expert, frontend-design |
| API | `backend-specialist` | api-patterns, nodejs-best-practices |
| Database | `backend-specialist` | database-design |
| Scraping | `backend-specialist` | scrapling |
| Test | `test-engineer` | test, webapp-testing |
| E2E | `qa-automation-engineer` | webapp-testing |
| Debug | `debugger` | debug |
| Piano | nessuno | kit-plan, brainstorm |
| AI / LLM | `ai-ml-engineer` | prompt-engineering |
| ML / dati | `ai-ml-engineer` | classic-ml |
| Scroll / 3D | `scroll-experience-architect` | three-js, scroll-film, scroll-world, scroll-studio |
| LaTeX | `latex-specialist` | latex-tutor, latex-review |
