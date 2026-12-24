---
name: status
description: 'Mostra lo stato verificabile del progetto: stack, documenti LaTeX, git, piani in docs/ con le attività aperte. Usala quando l''utente lancia /status o chiede a che punto è il progetto.'
---

# /status - Stato del progetto

La richiesta è il testo che segue `/status`.

## Procedura

1. Lancia lo script, che legge i file di configurazione, git e i piani `docs/PLAN-*.md`:

   ```bash
   python .agents/scripts/session_manager.py status
   ```

2. Riporta il risultato in poche righe. Se c'è un piano, di' qual è la prossima attività aperta.
3. Aggiungi quello che sai dalla conversazione (lavoro in corso, decisioni in sospeso), tenendolo distinto da quello che risulta dai file.

Lo script non sa cosa stanno facendo gli agenti: non inventare percentuali o stati di avanzamento. `session_manager.py info` dà gli stessi dati in JSON.

## Esempio di output

```text
=== Stato del progetto ===

📁 Progetto: negozio 1.4.0
📂 Percorso: C:\progetti\negozio
🔧 Stack: Node.js, Next.js, React, Tailwind CSS, Prisma, TypeScript
📄 File: 214
🌿 Git: ramo carrello, 2 nuovi, 5 modificati, 0 eliminati da salvare
   Ultimo commit: 3f2a9c1 feat: aggiunge il carrello

📋 docs/PLAN-carrello.md: 4 fatti, 2 da fare
   • Test del pagamento
   • Email di conferma
```
