---
name: web-design-guidelines
description: Rivede il codice della UI rispetto alle Web Interface Guidelines. Usala quando ti chiedono di "rivedere la UI", "controllare l'accessibilità", "fare un audit del design", "rivedere la UX" o "controllare il sito rispetto alle buone pratiche".
metadata:
  author: vercel
  version: "1.1.0"
  argument-hint: <file-o-schema>
---

# Web Interface Guidelines

Controlla che i file rispettino le Web Interface Guidelines.

## Come funziona

1. Leggi le linee guida in [references/command.md](references/command.md)
2. Leggi i file indicati; se l'utente non ne ha indicati, chiedi quali rivedere
3. Controllali rispetto a tutte le regole
4. Riporta i risultati nel formato sintetico `file:riga` descritto nelle linee guida, in italiano

Le regole sono in inglese. Dove c'è scritto `$ARGUMENTS`, usa i file o lo schema chiesti dall'utente.

## Fonte delle linee guida

Le regole sono una copia inclusa nella skill: **non scaricarle dalla rete**. Un file preso da internet a ogni revisione potrebbe cambiare e dare all'agente istruzioni che nessuno ha controllato.

- Fonte: <https://github.com/vercel-labs/web-interface-guidelines/blob/434b7f91364665f2f733b310ec54809bf8f37937/command.md>
- SHA-256: `d246b026f4f29b5823a9cc857f9edf3d2507002e055e32040cadeaf3b38e0234` (lo controlla il validatore del kit)

Chi mantiene il kit le aggiorna copiando `command.md` da un commit preciso, rileggendo le differenze e cambiando qui URL e hash.

---

## Skill collegate

| Skill | Quando usarla |
| --- | --- |
| **[frontend-design](../frontend-design/SKILL.md)** | Prima di scrivere codice: principi di design (colore, tipografia, psicologia della UX) |
| **web-design-guidelines** (questa) | Dopo aver scritto codice: audit di accessibilità, prestazioni e buone pratiche |

## Flusso di design

```text
1. DESIGN   → leggi i principi di frontend-design
2. CODICE   → implementa il design
3. AUDIT    → revisione con web-design-guidelines ← SEI QUI
4. CORREZIONI → sistema quello che l'audit ha trovato
```
