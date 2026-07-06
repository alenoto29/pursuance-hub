# ADR: Conversion Harness Core Deterministico

## Status

Accepted - 2026-06-26

## Context

Serve un nuovo funnel per landing papernest.it: upload bolletta, analisi targettizzata, raccomandazione offerta partner, raccolta lead e invio automatico email.

Il sistema dovra supportare luce, gas e dual. L'obiettivo finale e coprire qualsiasi bolletta italiana, ma il primo step deve restare verificabile e non dipendere da interpretazioni libere del modello.

## Decision

Costruiamo `work/seo/conversion-harness` come tool separato con core deterministico.

Il core accetta solo:

- `bill_input.json`
- `offer_catalog.csv`
- `lead_input.json`

Il core produce:

- `recommendation_output.json`
- `lead_export.csv`

OCR, LLM, n8n, UI e Salesforce sono adapter esterni al core.

## Rationale

- Il ranking offerte e i risparmi hanno impatto commerciale e compliance: devono essere auditabili.
- L'OCR su bollette italiane sara progressivo: serve fallback, non promessa di copertura totale immediata.
- Il template dashboard fisso riduce instabilita e rende piu semplice l'embed su WordPress.
- n8n e adatto come primo layer di automazione email/Ops perche gia familiare, ma non deve diventare fonte della logica.

## Alternatives Considered

### LLM Agent End-to-End

Rejected. Troppo fragile per numeri, ranking, compliance e debugging.

### OCR nel Browser

Deferred. Riduce backend load, ma complica performance mobile, privacy, supporto PDF/foto e controllo versioni modello.

### Salesforce API Subito

Deferred. Per MVP basta CSV/export/webhook. L'API diretta e una decisione piu rigida e dipende da Ops.

## Consequences

Positive:

- Core testabile senza UI.
- Ogni canale usa lo stesso output contract.
- Cambiare OCR o LLM non rompe ranking e lead export.

Negative:

- Serve step di normalizzazione offerte Ops.
- Prima release non promette copertura universale senza fallback.
- La UI finale richiedera un secondo passaggio con design-system Papernest.

## Review Triggers

- TR resta sotto 10% dopo test landing.
- Più del 25% degli upload finisce in fallback.
- Ops richiede integrazione Salesforce diretta.
- Le offerte partner cambiano formato piu di 1 volta al mese.
