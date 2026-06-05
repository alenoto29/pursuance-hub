**SUPERSEDED** — vedi spec nuove nel redesign 2026-06-05 (ADR: vault/decisions/2026-06-05_report-writer-pipeline-redesign.md)
# Spec — report-deep-draft (stage 3)

## ADDED Requirements

### Requirement: Brief contract validation and pick resolution
La skill SHALL leggere il **Brief consultant** (`papers-references/<TOPIC>/brief.md`) e
validarne il contratto PRIMA di procedere: Topic framing, Angle A/B, tabella 10 analisi,
Recommended combo. Campo mancante o tabella malformata SHALL fermare l'esecuzione (STOP).
Il **pick** di Alessandro (1 angolo + 3-4 analisi) SHALL arrivare dai trigger args; se assente,
la skill SHALL usare la "Recommended combo" del brief come default.

#### Scenario: Brief valido + pick esplicito
- **WHEN** parte `report-draft <topic> | angle: A | analyses: 1,3,5,7` con brief completo
- **THEN** la skill seleziona l'angolo A e le righe 1,3,5,7 della tabella analisi e procede

#### Scenario: Pick assente
- **WHEN** il trigger non specifica angolo/analisi
- **THEN** la skill usa la Recommended combo del brief come pick di default

#### Scenario: Brief malformato
- **WHEN** la tabella 10 analisi è mancante o priva di colonne richieste
- **THEN** la skill si ferma (STOP) con messaggio sul campo mancante, senza produrre draft

### Requirement: Deterministic number computation
La skill SHALL calcolare i numeri delle analisi scelte ESCLUSIVAMENTE tramite tool Python
deterministici (`tools/`) che fetchano i feed open reali e applicano il metodo. Nessun
numero nel draft SHALL provenire da ragionamento LLM. Opus SHALL scrivere solo la narrativa
attorno ai numeri prodotti dai tool. Stesso input SHALL produrre gli stessi numeri.

#### Scenario: Numero da tool, non da modello
- **WHEN** un'analisi richiede "variazione % prezzo gas YoY da feed GME"
- **THEN** il numero è prodotto dal tool compute sul raw scaricato; Opus lo cita ma non lo
  ricalcola né lo stima a mente

#### Scenario: Raw tracciabile
- **WHEN** un tool fetcha un feed open
- **THEN** salva il raw in `<TOPIC>/.tmp/` per tracciabilità e ricalcolo

### Requirement: Infeasible analysis flagging
La skill SHALL gestire le analisi non calcolabili con un flag esplicito invece di un numero.
Se un'analisi scelta usa un metodo non implementato dai tool (es. `hard`: event study,
GARCH) o un feed non raggiungibile, la skill SHALL inserire `[DA CALCOLARE: motivo]` al posto
del numero. La skill NON SHALL mai sostituirlo con un numero inventato o stimato.

#### Scenario: Metodo hard non implementato
- **WHEN** un'analisi richiede un event study non coperto dai tool MVP
- **THEN** la riga riporta `[DA CALCOLARE: event study non implementato]` e la questione
  entra nelle domande dell'appendice

#### Scenario: Feed non raggiungibile
- **WHEN** l'endpoint del feed open fallisce il fetch
- **THEN** la skill fa fail-soft con `[DA CALCOLARE: feed non raggiungibile]`, mai crash
  silenzioso né numero finto

### Requirement: Draft 1 docx with full report proposal
La skill SHALL produrre `<TOPIC>/draft1.docx`: proposta dell'intero report (struttura +
narrativa) costruita sull'angolo scelto, con i numeri veri calcolati integrati nel testo.
Il docx in questo stage NON SHALL contenere grafici (sono stage 4).

#### Scenario: Draft 1 prodotto
- **WHEN** numeri calcolati e narrativa scritta
- **THEN** esiste `<TOPIC>/draft1.docx` con la proposta dell'intero report e i numeri integrati

### Requirement: Feedback gate contract
Il `draft1.docx` SHALL terminare con un'appendice "Domande per continuare" + "Commenti
finali". Dopo che Alessandro risponde in chat, la skill SHALL trascrivere risposte e commenti
**verbatim** in `<TOPIC>/feedback/draft1.md` come input per lo stage 4. NON SHALL parafrasare
le risposte.

#### Scenario: Appendice presente nel draft 1
- **WHEN** il draft 1 è generato
- **THEN** in fondo al docx ci sono le sezioni "Domande per continuare" e "Commenti finali"

#### Scenario: Trascrizione feedback
- **WHEN** Alessandro risponde alle domande in chat
- **THEN** la skill scrive `<TOPIC>/feedback/draft1.md` con le risposte verbatim + commenti
