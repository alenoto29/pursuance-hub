# CLAUDE.md — paid-daily

Istruzioni locali per `work/growth/paid-daily/`. Restano valide anche le regole di
`../CLAUDE.md` e del `CLAUDE.md` root.

## Cos'è il progetto

Dashboard giornaliera standalone per Paid EDL Francia. La pipeline genera un unico
HTML interattivo, senza backend e senza asset esterni. La versione condivisibile è
pubblicata su Cloudflare Pages e protetta con Cloudflare Access + One-time PIN.

Leggere **sempre** `DASHBOARD.md` prima di modificare codice, dati o copy. È la
memoria canonica richiesta da Alessandro per obiettivi, stato, source of truth,
formule e limiti. Leggere anche `references/input-contracts.md` per gli schemi.

## Aggiornare la dashboard

**La procedura completa vive nella skill
[`skills/paid-daily-update/SKILL.md`](skills/paid-daily-update/SKILL.md)** — è la
fonte autorevole per tutto il giro: quali export servono, come vengono
classificati, pipeline, deploy e gate Access. Non duplicarla qui.

Alessandro scarica gli export in `~/Downloads` (lista:
[`skills/paid-daily-update/references/export-checklist.md`](skills/paid-daily-update/references/export-checklist.md))
e invoca la skill. Il deploy su `paid-daily-edl-fr` è parte del flusso normale,
non richiede una frase di autorizzazione separata.

## Dove si modifica cosa

- `paid_daily.py`, funzione `build_dashboard()` → HTML statico, struttura, CSS e
  badge `Last updated / Data through` (deriva da `run_date` e `date_end`).
- `dashboard.js` → grafici, filtri, aggregazioni e interazioni; viene inlinato
  nell'HTML durante il render.
- `.tmp/manifest.local.json` → generato dalla skill, non si scrive a mano.
- `outputs/dashboard.html` → output generato: non è una sorgente e non va
  modificato direttamente.
- `.tmp/cloudflare-upload/index.html` → copia di deploy, **identica** all'output.
  Se diverge, qualcosa l'ha patchata: indagare.
- `static/cohort.html` → snapshot BigQuery mantenuto manualmente; la pipeline lo
  copia invariato in `outputs/cohort.html`, ma non ne aggiorna dati o data.

## Gotchas

- Non caricare direttamente il file sul Desktop: la fonte è la pipeline locale.
- Non editare `outputs/dashboard.html`: verrà sovrascritto al run successivo.
- `.tmp/`, `outputs/`, `.wrangler/` ed export sorgente sono locali/gitignored:
  non committarli.
- Export con colonne identificative (email, nome, indirizzo, AppsFlyer ID) stanno
  **fuori dal repo**, in `~/paid-daily-exports/`. Nel repo solo aggregati.
- Non modificare o aggiungere a Git screenshot e altri file untracked preesistenti.
- Il dominio principale protetto non basta: anche ogni URL hash deve restituire
  `302` verso Access.
