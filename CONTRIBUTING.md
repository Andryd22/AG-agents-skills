# Contribuire al kit

## Prima di cominciare

Servono Node.js 22 o successivo, Python 3.11 o successivo e PyYAML (`pip install pyyaml`). PyMuPDF è facoltativo: senza, il test delle slide viene saltato.

## Convenzioni

- Testi in italiano; nomi di file, agenti, skill e variabili in inglese.
- Nel Markdown un paragrafo sta su una riga sola.
- Una skill è `.agents/skills/<nome>/SKILL.md`, sotto le 500 righe: i dettagli vanno in `references/`. La `description` dice cosa fa e **quando usarla** ("Usala quando..."). La guida con due esempi è in [docs/CREARE-SKILL.md](docs/CREARE-SKILL.md).
- Un agente è `.agents/agents/<nome>.md`: ha la riga di annuncio 🤖, la riga "📚 Le tue skill" e una voce nella tabella di `intelligent-routing`.
- Uno script esce con 0 se il controllo passa, non si applica o è saltato, con 1 se trova un errore certo. Quello che va valutato nel contesto è un avviso, non un errore. Ogni script nuovo o corretto ha un test in `tests/`, con un caso giusto e uno sbagliato.
- Materiale di altri progetti: aggiungi la licenza nella skill e la fonte in [`.agents/THIRD_PARTY_NOTICES.md`](.agents/THIRD_PARTY_NOTICES.md).

## Controlli

```bash
npm test
```

```bash
npm run validate
```

```bash
npx --yes markdownlint-cli2@0.25.0 "**/*.md"
```

Il validatore controlla frontmatter, riferimenti, link, conteggi, CSV, sintassi degli script e installazione. Gli stessi controlli girano nella CI su Windows e Linux.

## Pubblicare una versione

1. Aggiorna la versione in `package.json` e `package-lock.json` e aggiungi la voce in `CHANGELOG.md`, con quello che cambia per chi usa il kit.
2. Unisci in `main` quando la CI è verde: `update` installa quello che c'è in `main`.
3. Crea il tag `vX.Y.Z`. Con il tag si può installare una versione precisa: `npx github:Andryd22/AG-agents-skills#vX.Y.Z init`.
