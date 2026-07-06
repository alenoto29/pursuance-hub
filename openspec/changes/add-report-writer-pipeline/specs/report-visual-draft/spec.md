**SUPERSEDED** — vedi spec nuove nel redesign 2026-06-05 (ADR: vault/decisions/2026-06-05_report-writer-pipeline-redesign.md)
# Spec — report-visual-draft (stage 4)

## ADDED Requirements

### Requirement: Consume draft 1 plus feedback
La skill SHALL leggere `<TOPIC>/draft1.docx` (o il suo contenuto sorgente) e
`<TOPIC>/feedback/draft1.md`, e applicare le risposte/commenti di Alessandro al contenuto
prima di produrre il draft 2. Se il feedback file manca, la skill SHALL fermarsi (STOP).

#### Scenario: Feedback applicato
- **WHEN** `feedback/draft1.md` indica "taglia l'analisi 5, espandi l'angolo regionale"
- **THEN** il draft 2 rimuove l'analisi 5 e amplia la sezione regionale

#### Scenario: Feedback mancante
- **WHEN** non esiste `<TOPIC>/feedback/draft1.md`
- **THEN** la skill si ferma (STOP), perché lo stage 4 dipende dal gate dello stage 3

### Requirement: Branded charts embedded, no new invented numbers
La skill SHALL generare grafici con tool `tools/` matplotlib (palette/font papernest) e
embeddarli come PNG nel docx via `python-docx`. I grafici SHALL visualizzare SOLO i numeri
già calcolati allo stage 3 (o ricalcolati dagli stessi tool deterministici); NON SHALL
introdurre numeri nuovi non calcolati. Opzionalmente SHALL emettere i dati del grafico come
CSV/JSON sidecar in `<TOPIC>/charts/`.

#### Scenario: Grafico da numeri calcolati
- **WHEN** lo stage 3 ha prodotto la serie "prezzo gas mensile 2024-2026"
- **THEN** la skill genera un PNG branded di quella serie e lo embedda nel draft 2

#### Scenario: Nessun numero nuovo dal grafico
- **WHEN** un grafico richiederebbe un dato non calcolato allo stage 3
- **THEN** la skill non inventa il dato: o lo calcola con un tool deterministico, o flagga
  `[DA CALCOLARE]` e omette il grafico

### Requirement: Italian proofreader gate
Il contenuto testuale del draft 2 SHALL passare il gate `italian-proofreader`
(`work/seo/team-kit/skills/italian-proofreader/`): registro "tu", accenti, no doppi spazi,
grammatica. Il draft 2 NON SHALL essere consegnato se il gate fallisce senza fix.

#### Scenario: Gate proofreader eseguito
- **WHEN** la narrativa del draft 2 è pronta
- **THEN** la skill esegue `italian-proofreader` e applica i fix prima di salvare il docx

### Requirement: Draft 2 docx with updated feedback gate
La skill SHALL produrre `<TOPIC>/draft2.docx` con grafici embeddati + testo proofread, e SHALL
terminare con appendice "Domande per continuare" + "Commenti finali" aggiornata. Dopo la
risposta di Alessandro, SHALL trascrivere verbatim in `<TOPIC>/feedback/draft2.md`.

#### Scenario: Draft 2 prodotto con appendice
- **WHEN** grafici embeddati e proofreader passato
- **THEN** esiste `<TOPIC>/draft2.docx` con i grafici e l'appendice domande/commenti

#### Scenario: Trascrizione feedback draft 2
- **WHEN** Alessandro risponde alle domande dello stage 4
- **THEN** la skill scrive `<TOPIC>/feedback/draft2.md` verbatim per lo stage 5
