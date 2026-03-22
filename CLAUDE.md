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
  skills/        → skill riutilizzabili cross-progetto (include skill-builder: meta-skill per creare altre skill)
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

### Prompt Optimizer (globale)
- OGNI prompt complesso di Alessandro passa prima per `personal/skills/prompt-optimizer/SKILL.md`
- L'optimizer analizza, fa domande se servono, poi produce il prompt ottimizzato per il destinatario
- Se il prompt è già chiaro e completo, lo passa subito senza domande

### Skill (approccio spec-driven)
- Le skill sono SPEC: l'agente le legge e sa esattamente cosa fare
- Per creare una nuova skill: leggere prima `personal/skills/skill-builder/SKILL.md` e seguire il processo
- Per migliorare una skill con contenuti esterni (video, articoli): usare la modalità IMPROVE dello skill-builder — analizza, riporta, chiede conferma, poi applica
- Ogni skill DEVE avere: Intent (obiettivo misurabile + trade-off), Test Prompt (behavioral, non processuali), Validazione nel workflow
- Ogni skill vive nella cartella del progetto che serve (es. `work/scheda-offerta/skills/`)
- Skill riutilizzabili cross-progetto vanno in `personal/skills/`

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
