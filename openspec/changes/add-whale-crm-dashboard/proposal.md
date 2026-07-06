# Add WHALE CRM dashboard

## Why

`work/seo/new-off-page/` sta diventando il nuovo workspace operativo off-page con due progetti
paralleli: **PR** e **WHALE**. Oggi esiste gia' una dashboard outreach in
`work/seo/new-off-page/outreach-publishers/`, ma e' centrata sul DB giornalisti/publisher e
sul workflow outreach-planner. Non esiste ancora una vista CRM per monitorare il progetto
WHALE come insieme di campagne, report prodotti, destinatari, invii, risposte, placement,
metriche e storico.

Il bisogno operativo e' diverso dal semplice elenco contatti: chi gestisce off-page deve
poter partire da un progetto, entrare nelle campagne, vedere cosa e' stato prodotto, a chi
e' stato mandato, quali risultati ha generato, quali report sono nello storico, e filtrare
questi dati senza competenze tecniche.

Vincoli emersi dal grilling (2026-05-29):
- **Manual-first**: Alessandro deve poter aggiornare i dati importando CSV/report, senza
  dover costruire subito automazioni o integrazioni Gmail/Ahrefs.
- **WHALE first**: la navigazione deve prevedere PR + WHALE, ma l'implementazione iniziale
  SHALL rendere completa solo la sezione WHALE.
- **Non rompere il sistema live**: `outreach-publishers` su Fly.io e la PR engine restano
  operativi; questa change non deve accoppiarsi a loro in modo fragile.
- **CRM non-expert**: l'interfaccia deve funzionare per una persona Papernest che monitora
  off-page, non solo per chi conosce file CSV o pipeline.
- **Twenty come reference, non fork automatico**: Twenty e' utile per modello CRM, oggetti,
  viste, navigazione e dashboard. Pero' le sue app sono alpha e i dashboard beta; adottare
  o forkare Twenty direttamente e' una decisione hard-to-reverse da validare prima.

## What Changes

- Nuova capability OpenSpec `offpage-dashboard` per una dashboard CRM di `work/seo/new-off-page/`.
- Dashboard divisa a livello di prodotto in due sezioni principali:
  - `PR` placeholder/entry point, con rinvio alla PR engine esistente.
  - `WHALE` sezione implementata in questa change.
- Modello dati WHALE normalizzato attorno a:
  - `Project`
  - `Campaign`
  - `Report`
  - `Publisher`
  - `Contact`
  - `OutreachSend`
  - `Placement`
  - `MetricSnapshot`
  - `ImportBatch`
- Import manuale da CSV come primo canale di aggiornamento, con preview, validazione,
  dedup, mapping colonne e storico batch.
- UI navigabile a livelli:
  - overview progetto
  - lista campagne
  - dettaglio campagna
  - dettaglio report
  - dettaglio publisher/contact
  - storico import/report
- Analytics e grafici filtrabili per periodo, campagna, report, publisher, stato, mercato,
  topic, DR/tier e outcome.
- Twenty evaluation spike obbligatorio prima di scegliere tra:
  1. riuso dello stack Flask/SQLite + vanilla dashboard esistente;
  2. custom React/TypeScript locale ispirato a Twenty;
  3. Twenty app/self-host vero.

## Impact

- Affected specs: `offpage-dashboard` (nuova capability).
- Affected code planned:
  - nuovo workspace dashboard sotto `work/seo/new-off-page/` o `work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/`
    dopo decisione tecnica;
  - eventuali parser/importer CSV in `work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/tools/`;
  - eventuale data store locale SQLite per WHALE;
  - UI dashboard nuova o estensione controllata della dashboard esistente.
- Read-only references:
  - `work/seo/new-off-page/outreach-publishers/` per pattern dashboard/API e dati storici;
  - `work/seo/new-off-page/OFFPAGE-SKILLS/PR/` per separazione di progetto e naming;
  - Twenty docs/repo come benchmark CRM.
- NON affected in questa proposal:
  - deploy live `papernest-outreach.fly.dev`;
  - PR journalist discovery engine;
  - automazioni email/Gmail;
  - Ahrefs API o scraping automatico KPI esterni.

## Open Questions

- Quali CSV WHALE saranno la fonte iniziale canonica? La cartella `work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/`
  oggi e' vuota, quindi la fase 1 deve includere raccolta campioni reali.
- I placement/backlink saranno inseriti manualmente o importati da Ahrefs/GSC in una fase
  successiva?
- La dashboard deve essere locale-only per Alessandro o pensata gia' per condivisione team?
