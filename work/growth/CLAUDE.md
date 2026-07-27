# CLAUDE.md — work/growth/

Guida per lavorare in `work/growth/`. Il CLAUDE.md della root resta valido: questo aggiunge solo il contesto locale.

## Cos'è questa cartella

Lavoro del ruolo **growth** (da lug 2026, prima SEO). Focus: acquisizione paid mobile app + misurazione. Niente SEO qui — quello sta in `work/seo/`.

**Mercato: FRANCIA.** Tutto il lavoro app/attribution/paid in questa cartella è per papernest FR, non IT. Contraddice il default "mercato italiano" della root — non correggerlo, è voluto. Naming campagne negli esempi: `fr_elec_search`, `fr_gaz_adv+`, `brand_fr`, `fr_elec_meta`. Verticali: électricité / gaz / facture / devis. **La prosa resta in italiano** (lingua di lavoro), solo esempi e mercato sono FR.

## Struttura

| Path | Cos'è |
|---|---|
| `appsflyer/` | Docs attribution AppsFlyer: `appsflyer-attribution-recap-colleague.md` (recap canale-per-canale, come si aggancia af_id → ppn_id), `meeting-prodotto-checklist.md` (i 3 punti che dipendono da Prodotto/Dev: SDK, consent EEA/DMA, SKAdNetwork, setCustomerUserId) |
| `paid-profitability/` | Pipeline Python locale 00→03 su profittabilità paid iOS FR. Ha README + `references/input-contracts.md` + `openspec/` propri — leggerli prima di toccare |
| `ppc_weekly/` | Report settimanale PPC ("Executive Summary Growth — App EDL"): HTML + PPTX + PNG per settimana (W29, W30…) |
| `outputs/` | Deliverable condivisi (`growth-tracking-touchpoint.pptx`) |

## Stato corrente (2026-07-27)

Setup tracking AppsFlyer quasi chiuso:

- ✅ Integrazioni collegate lato dashboard AppsFlyer: **Google Ads, Apple Ads**. SDK e mapping utente lato app coperti dalla checklist prodotto.
- ⏳ **Meta**: unica integrazione ancora da collegare.
- ⏳ **Google Ads**: campagne in attesa di approvazione. Finché non approvano, niente traffico → niente dati.
- ⏳ **Secondo check end-to-end**: appena il traffico arriva, verificare che install/eventi/attribuzione risalgano davvero in AppsFlyer (Live Event Viewer, non solo config). È il gate: il primo check è "configurato", questo è "funziona".

Prossimi passi, **solo dopo** che il collegamento è completo e verificato:
1. Creare campagne in Google Ads.
2. Creare creative in Meta.

Non anticipare 1 e 2 finché il secondo check non è passato: campagne su tracking rotto = spend senza attribuzione.

## Regole di lavoro qui

- **Non ri-derivare le conclusioni EEA** (Google ODM inattivo, ICM non copre iOS EEA): valgono per la Francia come per l'Italia. Sono già chiuse.
- **Consent EEA/DMA è il punto critico**: senza consent signals inoltrati all'SDK, le integrazioni collegate girano a vuoto. Se un dubbio tocca l'attribuzione, controlla prima quello.
- **Modello dati** → ADR `vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md` (4 oggetti; osservato mai sulla stessa riga dello stimato). Revisione 2026-07-13: `media_source_raw` si preserva as-is anche vuoto/NULL, `media_source_normalized = COALESCE(NULLIF(raw,''),'organic')` è derivata, le invarianti testano il normalized. **Mai falsificare il raw.**
- L'ADR è ancora **Proposta**: il quiz gate vale per schema/ticket BigQuery, non blocca gli smoke test SDK.
- **Doc per il manager** (Celeste Principi, Google Docs): dire **"database"**, MAI "warehouse" (bocciato in 2 round). Il doc all-channels segue lo schema 9 step "from our slide" — non rinumerare gli step.
- Workflow round di commenti: export .docx da Google Docs → estrarre commenti da `word/comments.xml` → rispondere **inline nel testo** (non con commenti di risposta) → nuova versione `-vN.docx` pulita in Downloads.

## Comandi

```bash
cd work/growth/paid-profitability
python3 run_all.py --config .tmp/manifest.local.json   # pipeline end-to-end
python3 -m pytest tests/                               # test suite
```

Gli export sorgente stanno **fuori dal repo**; `.tmp/` sono checkpoint locali non committati. Solo `outputs/` è versionato ed è aggregate-only (passa uno scan PII) — non committare mai righe user-level.

## Gotchas

- `credit_used` e i dati Product/BI (role, outcomes) non arrivano ancora → la profittabilità full-funnel resta `measurement_blocked`. È atteso, non un bug da fixare.
- Apple `Installs (Total)` è una metrica di delivery nativa; il denominatore delle coorti sono i **paid install AppsFlyer**. I due numeri differiscono legittimamente — non riconciliarli a forza.
- File untracked solo-locali in `appsflyer/`: study-guide.html e i draft docx per il manager usano la semantica raw vecchia → **non committare**.
