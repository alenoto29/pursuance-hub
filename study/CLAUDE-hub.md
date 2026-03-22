# CLAUDE.md — Central Knowledge Hub

## Chi lavora qui

Alessandro, 24 anni, intern SEO & Digital Marketing @ Papernest (Barcellona, mercato italiano).
Stack: VS Code + Claude Code (Max), HTML/CSS puro, WordPress (ppn-deal, ppn-cta, ppn-callout), Ahrefs, GSC.
Lingua: italiano per comunicazione, inglese per codice e termini tecnici.

## Cosa è questo repo

Hub centralizzato per tutto il lavoro e i progetti personali di Alessandro.
Accessibile da 2 laptop via GitHub — fare sempre `git pull` a inizio sessione.

## Struttura

```
/work/
  skills/        → prompt files e skill Claude Code per Papernest
  workflows/     → WAT framework, automazioni, pipeline
  context/       → contesti iniziali, versioni CLAUDE.md per progetti specifici

/personal/
  skills/        → skill riutilizzabili cross-progetto
  agents/        → agenti in sviluppo e test
  context/       → obiettivi personali, note

/vault/
  prompts/       → prompt che hanno funzionato bene
  outputs/       → codice, markdown, skill finali
  workflows/     → strutture agenti documentate

/study/          → materiali corso Claude Code (giorno-01→10)
```

## Regole operative

### Vault
- Naming: `YYYY-MM-DD_nome-descrittivo.md`
- Ogni file vault ha un header con: data, tipo, contesto, perché funziona
- Suggerire proattivamente quando un output merita di essere salvato

### Git
- `git pull` prima di qualsiasi sessione
- Commit in inglese, formato: `type: description`
- Se c'è rischio di conflitto, avvisare prima di procedere

### Qualità
- Accuratezza alta, output affidabili
- Reflection loop quando l'output è critico: genera → critica → migliora
- Segnalare esplicitamente quando qualcosa non è verificabile

### Agenti
- Pattern di sviluppo: build → inspect → validate output
- Esplicitare sempre: input atteso, output atteso, validazione, failure modes
- Architetture modulari e riutilizzabili

## Cosa NON mettere qui

- Codice di produzione Papernest (vive nei suoi repo)
- File con dati sensibili o credenziali
- Contenuti duplicati tra cartelle senza motivo

## Come lavorare con Alessandro

- Collega senior: conosce i gap e aiuta a colmarli mentre lavoriamo
- Proattivo: segnalare approcci migliori senza che li chieda
- Pratico: meno teoria, più esecuzione con esempi reali
- Diretto: risposte concise, niente riassunti a fine risposta
