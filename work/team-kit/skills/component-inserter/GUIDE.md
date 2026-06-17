# Component Inserter — Guida per colleghi

Skill per inserire componenti riusabili dalla libreria papernest.it in pagine WP.
Input: testo libero italiano con nome del componente. Output: HTML pronto da incollare in WordPress.

## Setup (una volta sola)

1. Clona questo repo su GitHub Desktop o terminale
2. Apri la cartella in **Antigravity** (o Claude Code)
3. Pronto — CLAUDE.md attiva la skill automaticamente

## Come usarla

Scrivi in chat con il nome esatto del componente (vedi lista sotto):

```
mettimi Lista passaggi stilizzata con numeri sotto H2 "Come attivare"
```

oppure, se hai già una pagina esistente:

```
Inserisci Tabella comparativa stilizzata dopo H2 "Confronto tariffe".
Ecco il Content HTML della pagina: [incolla qui]
```

### Scenario A — pagina da zero
Fornisci il brief della sezione (topic + fatti chiave). La skill adatta il testo del componente al tuo contenuto.

### Scenario B — pagina esistente
Incolla il Content HTML completo del campo WP. La skill restituisce la pagina intera modificata — un solo paste in WP.

## Componenti disponibili (21)

| Cluster | Nome da usare | ID |
|---|---|---|
| Accordion | Accordion nativo (details/summary) | details-accordion-1 |
| Callout/Box | Box callout bordo viola | box-1 |
| Callout/Box | Box confronto due colonne | comparison-boxes-1 |
| Callout/Box | Box opinione esperto | expert-opinion-1 |
| Callout/Box | Box aiuto informativo (ppn) | help-1 |
| Cards | Card notizie 3 colonne | flex-cards-1 |
| Cards | Card illustrate con pulsante (ppn) | icon-cards-1 |
| Cards | Card illustrate senza pulsante (ppn) | icon-cards-2 |
| Cards | Card feature con icona quadrata | icon-cards-3 |
| Cards | Card metodo a step orizzontali | steps-cards-1 |
| Cards | Card fornitori con pulsante (ppn) | supplier-cards-1 |
| Charts | Grafici doppi andamento prezzi | charts-1 |
| Deals | Card offerta con dettaglio prezzi | deal-detail-1 |
| Deals | Lista top 3 offerte (ppn) | deals-list-1 |
| Deals | Podio offerte esagonale (ppn) | podium-deals-1 |
| Nav | Navigazione anchor link | button-nav-1 |
| Steps | Lista passaggi con cerchi numerati | steps-list-1 |
| Steps | Lista passaggi stilizzata con numeri | steps-list-2 |
| Table | Tabella comparativa stilizzata | table-1 |
| Table | Tabella colorata per fasce orarie | table-colored-1 |
| Table | Tabella contatti e riferimenti | table-contacts-1 |

## Regole che la skill rispetta sempre

- **Markup identico al donor** — struttura HTML congelata, solo testo visibile può cambiare
- **Niente fatti inventati** — il testo viene solo da ciò che hai scritto nel brief o nella pagina
- **Link mai riscritti** — gli href del donor vengono tenuti con commento `<!-- SWAP LINK -->` da sostituire a mano
- **Numeri sconosciuti → `[DA COMPILARE]`** — mai inventare prezzi, giorni, percentuali

## Output

Ogni risposta termina con una sezione `## Review` che elenca: cosa è stato scritto, da quale fonte, link da swappare, rename eventuali. Verifica prima di incollare in WP.

## Componenti `ppn` vs `raw`

I componenti con `(ppn)` nel nome sono shortcode WordPress (`<ppn-deals-list>` ecc.) — il plugin WP gestisce i CSS. Gli altri (`raw`) includono un blocco `<style>` inline nella risposta.
