# pursuance-hub

Hub di lavoro Alessandro (intern SEO & Digital Marketing @ Papernest). Glossario unico dominio energia retail italiano + SEO Papernest + pipeline skill-driven.

Fonte autorevole quando termini divergono tra CLAUDE.md di progetti diversi.

## Lingua — Dominio energia

**Fornitore**:
Operatore energetico che vende contratti luce e/o gas al cliente finale (Enel, Eni Plenitude, Iren, Edison, A2A, Sorgenia, Octopus, ...).
_Avoid_: operatore (ambiguo con "operatore di rete"), supplier, provider, compagnia.

**Offerta**:
Singolo contratto commercializzato da un Fornitore, identificato da codice ARERA univoco. Caratterizzato da pricing fisso o variabile, durata, condizioni.
_Avoid_: tariffa (è una componente dell'offerta), piano, contratto (è ciò che firma il cliente).

**Pricing fisso**:
Prezzo della componente energia bloccato per durata contrattuale (tipicamente 12-24 mesi). Snapshot ARERA F0.
_Avoid_: fisso (senza qualificatore), bloccato, locked.

**Pricing variabile**:
Prezzo indicizzato a PUN (energia) o PSV (gas) + spread fisso + componenti CCV/PCV. Formula `F1 + PUN + CCV` per energia.
_Avoid_: indicizzato, variabile (senza qualificatore), mercato.

**Costanti**:
Snapshot bisettimanale prezzi ARERA in formato CSV per WordPress. Output skill `costanti-updater` consumando snapshot in `work/arera/<date>/` (formato canonical `YYYY-MM-DD`; legacy `DD-M-YYYY` auto-normalizzato dalla pipeline).
_Avoid_: prezzi, tariffe, snapshot (è il sorgente, non l'output).

**Mercato libero / Mercato tutelato**:
Mercato libero = competizione tra fornitori, prezzi liberi. Mercato tutelato = regime ARERA, in dismissione (gas chiuso 2024, luce vulnerabili residui).
_Avoid_: free market, regulated (italiano è canonical).

## Lingua — SEO Papernest

**Scheda offerta**:
Pagina WordPress che descrive UNA singola Offerta di UN singolo Fornitore. Output skill `offer-page-generator`. URL pattern `/offerte-luce/<fornitore>/<slug-offerta>/`.
_Avoid_: pagina offerta (ambiguo con verticale), tariff page, deal page.

**Pagina offerte fornitore**:
Pagina WordPress aggregata dedicata alle Offerte di UN singolo Fornitore, con sezioni per pricing fisso/variabile, card delle Offerte e rimandi alle relative Schede offerta. Esempio: `/luce-gas/fornitori-energia-elettrica/octopus-energy/offerte/`.
_Avoid_: Scheda offerta (è una singola Offerta), Pagina verticale (raggruppa più Fornitori), Podio.

**Pagina verticale**:
Pagina aggregata che raggruppa N Fornitori per una verticale specifica (es. `/offerte-luce-prezzo-fisso/`, `/migliori-fornitori-gas/`). Template 10 blocchi (vedi `project_pag_verticali_offerte`).
_Avoid_: hub, landing, category page.

**Pagina x-or-y**:
Pagina di confronto 1-vs-1 tra due Fornitori (es. `enel-vs-iren-luce/`). Skill `xy-page-builder`. NON un Podio. Live sotto `/luce-gas/compara/<a>-o-<b>/` o `/luce-gas/compara/meglio-<a>-<b>/`.
_Avoid_: comparison page, versus, confronto (troppo generico).

**Pagina compara**:
Termine ombrello per qualsiasi pagina sotto `/luce-gas/compara/`. Tre sotto-tipi (`compara_type` nel cluster `entity`):
- `xy` — **Pagina x-or-y** (slug con `-o-` o prefisso `meglio-`)
- `verticale` — **Pagina verticale** sotto `/compara/` (slug `offerte-*`)
- `special` — classifiche, simulatori, comparativi tematici non riconducibili agli altri due (`classifica-recensioni-fornitori`, `simulatore-bolletta-luce-gas`, `migliori-servizi-clienti-fornitori`, ...)
_Avoid_: trattare le 51 madri di `/compara/` come entità uniformi.

**Podio**:
Top 3 Fornitori curati a mano dentro una Pagina verticale, con logo + nome + prezzo. Posizioni 1/2/3 sostituibili. Enel = caso speciale (no-logo per regole brand).
_Avoid_: cluster (è altro concetto), top 3, ranking, classifica.

**Cluster**:
Gruppo di 6 card tematiche dentro una Pagina verticale (blocco 4 del template). NON un Podio.
_Avoid_: podio, gruppo card.

**Sibling**:
4 URL figli per ogni Fornitore in `fornitori-vert` (es. `/luce/`, `/gas/`, `/luce-e-gas/`, `/contatti/`). Pilot A2A 16/16 PASS.
_Avoid_: child page, subpagina.

**Off-page**:
Categoria SEO. Articoli giornalistici fuori-dominio con backlink a papernest.it (whale outreach).
_Avoid_: link building (ambiguo), backlinking.

**Outreach**:
Atto pratico di pitchare a giornalisti/publisher. Skill `outreach-planner` (live dashboard Fly.io).
_Avoid_: PR, contatto (troppo generico).

**Whale**:
Skill specifica `whale-offpage-seo` che genera articolo DOCX con introduzione fissa Teresa Monaco + delimitatori INIZIO/FINE. Sotto-categoria di Off-page.
_Avoid_: usare "whale" come sinonimo di off-page generico.

**Internal linking database**:
File `work/internal-linking-database.md` (664 pagine, agg. 2026-04-17) — fonte autorevole anchor + URL papernest.it per link interni in qualsiasi contenuto generato.
_Avoid_: link pool (è altro file, `work/spec_offerte_ready/references/link_pool.md`, scope diverso).

**Lexicon**:
File markdown (`lexicon-common.md`, `lexicon-xy.md`, `lexicon-pvo.md`) dentro `content-dedup-cluster-kit` con sinonimi tematici energia per diversificare testo duplicato. Pattern strati = `common` (sinonimi base condivisi) + delta specializzato per sub-skill. Consumato da `lexicon_suggester.py` quando dedup rileva N-grammi ripetuti.
_Avoid_: dictionary, glossario (è CONTEXT.md), thesaurus.

**Openers**:
File markdown (`openers-common.md`, `openers-xy.md`, `openers-pvo.md`) con aperture H2 alternative per evitare pattern templated. Bootstrap iniziale da `work/team-kit/skills/page-checker/references/italian-exemplars.md`.
_Avoid_: H2 templates, intro patterns.

**Page Checker text-only**:
Variante rate-limit conscious di `page-checker` per uso dentro `content-dedup-cluster-kit`. Solo controlli locali deterministici: heading quality + spam/AI detection + qualità italiano via LanguageTool. NO fetch HTTP, NO LLM call, NO ref MD caricata in contesto Claude.
_Avoid_: page-checker (è skill standalone diversa, con 3 pilastri inclusi fact-check via fetch).

## Lingua — Skill / Architettura

**Skill**:
Spec markdown eseguibile (Intent → Gotchas → Runtime Rules → Test Prompt → Input → Workflow → Output → QA Gates). Cartella con SKILL.md + opzionali scripts/references/examples.
_Avoid_: agent, prompt, tool (tool è altro: script Python deterministico).

**Tool**:
Script Python deterministico chiamato da una Skill. Esempio: `contract-checks/check_link_pool.py`.
_Avoid_: skill, script (generico).

**Pipeline**:
Catena di skill/tool sequenziali con `.tmp/` come checkpoint. Script prefisso numerico `00_*.py` → `09_*.py`.
_Avoid_: workflow (riservato a `vault/workflows/`), chain.

**Output Contract**:
Schema fissato dell'output di una skill consumato da skill downstream. Obbligatorio in pipeline L4.
_Avoid_: interface, schema (generico).

**Vault**:
Directory `vault/` per output salvati. Sottocartelle: `prompts/`, `workflows/`, `outputs/`, `decisions/` (ADR). Naming `YYYY-MM-DD_<slug>.md`.
_Avoid_: archive, storage.

## Relazioni

- Un **Fornitore** ha 0..N **Offerte**
- Un'**Offerta** è descritta da 0..1 **Scheda offerta**
- Un **Fornitore** può avere 0..1 **Pagina offerte fornitore** che aggrega le sue Offerte principali
- Una **Pagina verticale** include 1 **Podio** + N **Cluster** + N riferimenti a **Fornitori**
- Una **Pagina x-or-y** confronta esattamente 2 **Fornitori** (non è un Podio)
- Un **Fornitore** ha 4 **Sibling** in `fornitori-vert`
- Le **Costanti** alimentano sia **Scheda offerta** sia **Pagina verticale** (componente prezzo)
- Una **Skill** produce un **Output Contract** consumato da skill downstream
- **Off-page** ⊃ **Whale** (sotto-categoria)

## Example dialogue

> **Dev:** "Quando aggiungo una nuova **Offerta** al **Fornitore** A2A, devo aggiornare anche il **Podio** della **Pagina verticale** `/offerte-luce-prezzo-fisso/`?"
> **Domain expert:** "No — il **Podio** è curato editorialmente. Nuova **Offerta** entra solo se il team la promuove. La **Scheda offerta** invece deve esistere prima del **Podio**, perché il **Podio** linka alla **Scheda**."
>
> **Dev:** "E le **Costanti**? Quando entra una nuova **Offerta** a **Pricing variabile**, devo rigenerare il CSV?"
> **Domain expert:** "Le **Costanti** sono mensili da snapshot ARERA. La nuova **Offerta** eredita le **Costanti** del mese di lancio, non viceversa."

## Flagged ambiguities

- "pagina" usata per Scheda offerta, Pagina verticale, Pagina x-or-y — risolto: tre concetti distinti, mai abbreviare in "pagina" senza qualificatore.
- "fornitore" e "operatore" usati intercambiabilmente — risolto: **Fornitore** è canonical. "Operatore" riservato a "operatore di rete" (distribuzione).
- "podio" e "cluster" confusi in passato — risolto: **Podio** = top 3 curati, **Cluster** = 6 card tematiche. Mai sinonimi.
- "off-page" usato come sinonimo di "whale" — risolto: **Whale** ⊂ **Off-page**, non equivalenti.
- "costanti" e "prezzi" — risolto: **Costanti** è output CSV WP, "prezzi" è il dato dentro snapshot ARERA.
