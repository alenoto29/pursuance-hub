## Context

Stage 1-2 della pipeline report off-page esistono: l'idea (umana) e l'advisor
`report-consultant` che emette un **Brief consultant** (`papers-references/<TOPIC>/brief.md`)
= 2 angoli + 10 analisi feasible, ognuna `feed open × metodo paper-grade`. Il brief per
principio NON calcola numeri. Manca lo stage 3-5 che produce il **Report** vero.

Decisioni prese in sessione grilling-with-docs (2026-06-01), CONTEXT.md aggiornato inline.
Vincoli di repo rilevanti: iron rule **"mai inventare numeri"**; pattern skill = SPEC +
tool Python deterministico; Output Contract obbligatorio tra skill in pipeline; gate umano
nelle orchestrazioni L4; `.tmp/` come checkpoint non committato.

## Goals / Non-Goals

**Goals:**
- Coprire stage 3→5: dal brief + pick di Alessandro al Report `.docx` finale.
- 3 skill peer (una per stage), ognuna con un solo job chiaro + Output Contract esplicito.
- Numeri **reali e tracciabili**, calcolati deterministicamente, mai asseriti dall'LLM.
- Gate human-in-the-loop ri-eseguibile (feedback file-based, non solo chat).
- Grafici di qualità embeddati nel docx.

**Non-Goals:**
- Pubblicazione web del report (HTML su `papernest.it/report/`) — fuori scope; il
  deliverable di questa pipeline è `.docx`. Sidecar dati per Flourish è opzionale, non
  obbligatorio.
- Modificare `report-consultant`/papers-references (resta advisor puro, letto read-only).
- Implementare TUTTI i metodi econometrici del toolkit. MVP calcola i metodi feasible
  (descrittivi / indici / variazioni / pass-through semplice); i metodi `hard` (event study,
  GARCH) non implementati vengono **flaggati**, non finti.
- Outreach (scoperta giornalisti / invio) — è `PR/` e `outreach-*`, downstream.

## Decisions

### D1 — Numeri calcolati da Python deterministico, mai da LLM
Lo stage 3 fetcha i feed open (ARERA/ISTAT/GME/Terna/Eurostat via `tools/`) e calcola le
analisi scelte con codice deterministico. Opus scrive solo la **narrativa attorno** ai
numeri prodotti dai tool. Nessun numero nel docx può provenire da ragionamento LLM.
- **Perché (vs LLM che "calcola"):** un LLM che calcola = un LLM che inventa, e viola
  direttamente l'iron rule del repo "mai inventare numeri". È la stessa logica dello
  scoring deterministico di `PR/` (LLM gate, non boost). Questa è la decisione hard-to-
  reverse + surprising del change: risolve la tensione apparente "ma report-consultant non
  calcola i numeri" → giusto, li calcola lo **stage successivo**, e li calcola un tool, non
  il modello.
- **Alternativa scartata:** lasciare i numeri come placeholder TODO manuali (draft = solo
  outline). Scartata: la pipeline non produrrebbe mai "il numero che nessun altro ha", che è
  tutto il valore. (grilling Q1 = hybrid)
- **Analisi non calcolabile** → riga flaggata `[DA CALCOLARE: metodo X non implementato]` nel
  draft, mai un numero finto. Il flag entra anche nelle domande dell'appendice.

### D2 — Progetto standalone `report-writer/`, separato dall'advisor
`report-consultant`/papers-references = advisor (suggerisce analisi). `report-writer` =
writer (consuma brief + calcola + scrive). Concern diversi → progetti separati.
- **Alternativa scartata:** mettere le 3 skill dentro `papers-references/skills/`. Scartata:
  mischia "suggerisce" e "esegue+calcola" nello stesso dir. (grilling Q2)

### D3 — Tre skill peer + `tools/` condivisi
Una skill per stage (`report-deep-draft`, `report-visual-draft`, `report-final-draft`),
perché tra ogni stage c'è un **gate umano** (Alessandro legge, commenta) → confine naturale.
La macchina condivisa (feed fetch, compute, docx writer, chart gen, brand style) vive in
`report-writer/tools/` + `references/`, consumata da tutte e 3 → zero duplicazione.
- **Confine per stage (value-add):** S3 = struttura + numeri veri (lavoro pesante);
  S4 = grafici + qualità lingua (proofreader); S5 = incorpora feedback finale + pulizia +
  gate proofreader finale. (grilling: "una skill per punto")

### D4 — Gate file-based: appendice docx + `feedback/draftN.md`
Draft 1-2 `.docx` finiscono con appendice **"Domande per continuare"** + **"Commenti finali"**
(Alessandro le vede leggendo il deliverable). Alessandro risponde in chat come prompt →
Claude **trascrive** risposte+commenti in `<TOPIC>/feedback/draftN.md` (contratto machine-
friendly + traccia decisioni). La skill N+1 legge quel file come input. Draft 3 finale =
SENZA appendice (deliverable pulito).
- **Perché (vs solo chat):** skill ri-eseguibile da sola, decisioni tracciate tra i draft,
  coerente col pattern Output Contract. Conversazionale per l'umano, file per la macchina.
  (grilling Q3)

### D5 — Grafici matplotlib PNG branded, embeddati nel docx
Tool `tools/` matplotlib con palette/font papernest → PNG; `python-docx` li embedda come
immagini. Opzionale: emette i dati del grafico come CSV/JSON sidecar per riuso Flourish web.
- **Perché (vs Flourish/plotly):** Flourish è web/interattivo, export manuale, non embedda
  pulito in docx, serve account; plotly+kaleido = dep extra senza guadagno sul branding.
  matplotlib = deterministico, zero servizi, pieno controllo brand. (grilling Q4)

### D6 — Pick di Alessandro via trigger args, default = Recommended combo
Input stage 3 = path al brief + angolo scelto + ids analisi scelte (es.
`report-draft <topic> | angle: A | analyses: 1,3,5,7`). Se non specificato → default alla
"Recommended combo" del brief. La tabella 10-analisi del brief è il contratto machine-
friendly da cui si pescano le righe per id.

## Risks / Trade-offs

- **Compute econometrico è il lavoro più rischioso** → MVP scope ristretto ai metodi feasible
  (descrittivi/indici/pass-through), `hard` flaggati. Validare i tool compute con un report
  reale pilota prima di dichiarare "done".
- **Feed open instabili/rate-limited** (endpoint ARERA/GME cambiano) → ogni fetch tool salva
  raw in `<TOPIC>/.tmp/`, fail-soft con flag "feed non raggiungibile, numero da calcolare",
  mai crash silenzioso né numero finto.
- **Skill 3 fa due cose (calcola + scrive)** → confine chiaro: i numeri SOLO dai tool, Opus
  scrive solo prosa. Se la skill cresce troppo, candidato a split futuro (data-step a sé).
- **Trascrizione chat→feedback file è manuale (Claude)** → rischio drift se Claude riassume
  male. Mitigazione: trascrivere verbatim la risposta di Alessandro, non parafrasare.
- **Dipendenza cross-progetto sul brief** → se il formato `brief.md` cambia, stage 3 si rompe.
  Mitigazione: stage 3 valida il contratto brief PRIMA di partire (campo/tabella mancante →
  STOP), come già prescritto in `report-consultant` § Output Contract.

## Migration Plan

Greenfield: nessuna migrazione. Scaffolding nuovo dir `report-writer/`. Rollout per stage
(3 → 4 → 5), ognuno validato su un TOPIC pilota reale (candidato: riusare un brief già
esistente, es. `war-energy` o `poverta-energetica`, già in papers-references). Rollback =
rimuovere il dir, nessun impatto su advisor/outreach.

## Open Questions

- Docx tool: `python-docx` assunto (standard, come whale). Confermare se whale usa altro per
  riuso codice.
- Brand style grafici: palette/font papernest da centralizzare in `references/brand.py` —
  sorgente colori da design-system?
- TOPIC pilota per validare il compute: quale brief reale usiamo come primo end-to-end?
