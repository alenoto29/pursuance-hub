**SUPERSEDED** — vedi spec nuove nel redesign 2026-06-05 (ADR: vault/decisions/2026-06-05_report-writer-pipeline-redesign.md)
# Spec — report-final-draft (stage 5)

## ADDED Requirements

### Requirement: Consume draft 2 plus final feedback
La skill SHALL leggere `<TOPIC>/draft2.docx` e `<TOPIC>/feedback/draft2.md`, e applicare i
commenti finali di Alessandro prima di produrre il draft finale. Se il feedback file manca,
la skill SHALL fermarsi (STOP).

#### Scenario: Commenti finali applicati
- **WHEN** `feedback/draft2.md` chiede modifiche finali di taglio/wording
- **THEN** il draft 3 le incorpora

#### Scenario: Feedback finale mancante
- **WHEN** non esiste `<TOPIC>/feedback/draft2.md`
- **THEN** la skill si ferma (STOP)

### Requirement: Clean deliverable without appendix
La skill SHALL produrre `<TOPIC>/report-final.docx` come deliverable pulito: il report
completo SENZA l'appendice "Domande per continuare"/"Commenti finali". L'appendice SHALL
essere rimossa nel draft finale.

#### Scenario: Nessuna appendice nel finale
- **WHEN** il draft finale è generato
- **THEN** `report-final.docx` non contiene sezioni domande/commenti — solo il report

### Requirement: Final proofreader gate
Il draft finale SHALL ri-passare il gate `italian-proofreader` come ultimo controllo
linguistico. Il deliverable NON SHALL essere dichiarato finale se il gate fallisce senza fix.

#### Scenario: Gate finale eseguito
- **WHEN** il contenuto del draft 3 è assemblato
- **THEN** la skill esegue `italian-proofreader` un'ultima volta e applica i fix prima di
  salvare `report-final.docx`

### Requirement: Numbers integrity preserved end-to-end
Il draft finale NON SHALL contenere flag `[DA CALCOLARE]` non risolti senza che siano stati
esplicitamente accettati come tali nel feedback. Ogni numero nel deliverable SHALL essere
tracciabile a un tool compute deterministico, mai a ragionamento LLM.

#### Scenario: Flag residuo segnalato
- **WHEN** un `[DA CALCOLARE]` dello stage 3-4 non è stato risolto
- **THEN** la skill lo segnala prima di finalizzare; non lo rimuove silenziosamente né lo
  riempie con un numero inventato
