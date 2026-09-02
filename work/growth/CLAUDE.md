# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Guida per lavorare in `work/growth/`. Il CLAUDE.md della root resta valido: questo aggiunge solo il contesto locale.

## Cos'è questa cartella

Lavoro del ruolo **growth** (da lug 2026, prima SEO). Focus: acquisizione paid dell'app **EDL** (état des lieux) + misurazione + materiale creativo/ASO. Niente SEO qui — quello sta in `work/seo/`.

**Mercato: FRANCIA.** Tutto in questa cartella è per papernest FR, non IT. Contraddice il default "mercato italiano" della root — non correggerlo, è voluto. Campagne reali: Apple Ads (iOS), Google Ads `EDL- IOS` / `EDL- Playstore`, Meta iOS/Android. **La prosa resta in italiano** (lingua di lavoro), solo esempi, copy e mercato sono FR.

## Struttura

| Path | Cos'è | Git |
|---|---|---|
| `paid-daily/` | **Progetto principale.** Pipeline Python 00→03 → dashboard HTML interattiva giorno × piattaforma × canale, live su Cloudflare Pages `paid-daily-edl-fr` dietro Access. Entry point: `paid-daily/CLAUDE.md` → `DASHBOARD.md` (memoria canonica: stato, source of truth, formule, debito). Aggiornamento = skill `skills/paid-daily-update/` (route 26 ROUTING.md) | tracked |
| `paid-profitability/` | Pipeline sorella per **coorte** iOS FR con verdetti `scale/test/hold`. Congelata dal 2026-07-28 (nessun commit dopo): `paid-daily` l'ha superata operativamente, ma non la sostituisce (§ sotto) | tracked |
| `appsflyer/` | Docs attribution: `appsflyer-attribution-recap-colleague.md` (recap canale-per-canale, af_id → ppn_id), `meeting-prodotto-checklist.md` (SDK, consent EEA/DMA, SKAdNetwork, setCustomerUserId) | tracked |
| `appsflyer/Appsflyer_docs/` | Generatori DOCX/SVG in Node (`build_*.js`, dep `docx`, `node_modules` committati). Ogni doc per il manager ha il suo script: per rigenerare un .docx si edita lo script, non il .docx. `node build_recap.js` dalla cartella | tracked |
| `appsflyer/export/` | Export CSV AppsFlyer grezzi (PII) | gitignored `.gitignore:40` |
| `app-needs/` | Materiale lancio/creative/ASO app EDL: deck python-pptx + checklist + pacchetto ASO (§ sotto) | **untracked** |
| `ppc_weekly/` | Report settimanale "Executive Summary Growth — App EDL" (§ sotto) | W29–W30 tracked, resto untracked |
| `outputs/` | Deliverable condivisi (`growth-tracking-touchpoint.pptx`, `edl-cost-per-inventory.html`, `edl-funnel-by-source.html`) | gitignored regola globale `outputs/` (`.gitignore:92`) |

## paid-daily — cosa sapere prima di entrare

Tutto il dettaglio vive in `paid-daily/CLAUDE.md`, `DASHBOARD.md`, `references/input-contracts.md`, `skills/paid-daily-update/SKILL.md`. Non duplicarlo qui. Decisioni storiche che spiegano il codice:

- **Sui canali paid comanda l'export nativo** (2026-07-29): Apple Ads / Google Ads / Meta sono fonte di verità per spend/impression/click/install; AppsFlyer sotto-attribuisce. `installs_source` lo dichiara riga per riga, `cpi_attributed_eur` resta come vista attribuzione. Organic, eventi, ricavi, crediti restano AppsFlyer. Flag `native_is_source_of_truth` (default `True` se assente).
- **Google Ads gira su entrambe le piattaforme** (2026-08-10, supera "tutto gads è Android" del 07-29). Export **per campagna, tre file per piattaforma**, stessa finestra; il classifier li abbina per totali e rifiuta un mismatch. Google resta piattaforma × giorno, non campagna × giorno.
- **Sorgenti manuali obsolete dal 2026-08-03**: il partners report giornaliero copre eventi e ricavi; resta solo `manual_cost` per Meta.
- **BigQuery inventory required dal 2026-08-25** (tabella `preprocessed_edl_inspection_reports`; inspection report = état des lieux = inventory). Dedup per `id`; owner contato una volta sulla prima firma `finalized`. Nessuna attribution key → i costi per inventory ignorano i filtri source/platform.
- **Grana eventi = activity date**, `roas_daily_activity` ≠ ROAS di coorte. Nessun verdetto.
- **`None` ≠ `0`**: `safe_div` ritorna `None` su denominatore zero; export assente = `not_available`, giorno vuoto = `no_activity`. Ogni fusione dedotta lascia un flag (vocabolario nel README).
- `media_source_raw` preservato verbatim, `channel_display` derivato. **Mai falsificare il raw.**
- Privacy gate: `privacy_scan` su ogni file scritto. Record user-level solo in `.tmp/`; export con PII in `~/paid-daily-exports/`, mai nel repo.
- Timezone non allineati (Apple/Google/widget AppsFlyer UTC; Partners iOS Europe/Paris, Android UTC): la pipeline segnala `timezone_mismatch`, non converte. È un'impostazione dell'app AppsFlyer, non del dialogo export.

## paid-profitability — architettura

Leggere `paid-profitability/README.md` + `references/input-contracts.md` + `references/output-schema.md` prima di toccare. Ragiona **per coorte** (iOS + FR + `reliable_tracking_start`) e produce verdetti per canale.

- **Tutta la logica sta in `paid_profitability.py`** (stdlib-only salvo openpyxl). `00_ingest.py` … `03_render.py` sono wrapper da 4 righe. Modificare la logica lì, non nei wrapper.
- **Checkpoint** `.tmp/0N_*.json`; **config** `--config .tmp/manifest.local.json` (copia di `config.example.json`) con path assoluti agli export fuori repo. Mai committare path assoluti o il manifest.
- **Semantica dei "vuoti"**: `safe_div` → `None` su denominatore 0, mai 0. `not_available` = export non fornito ≠ zero. `measurement_blocked` = manca un contratto di misura (`credit_used`). Ladder `verdict()`: `not_available` → `measurement_blocked` → `hold` → `test` → `scale`.
- **Ruolo mai inferito**: `agency|landlord|b2c` solo da Product/BI, altrimenti `unknown`. Vietato dedurlo da campagna/keyword/creative/comportamento.
- **Canali** da `channel()` su Media Source → `Apple Ads | Google App Campaigns | Meta`; il resto scartato.
- **Privacy gate** `privacy_scan()` su `outputs/` a fine render: `InputError` su `AppsFlyer ID`, `IDFA`, `advertising id`, `ip address`. Non aggirarlo.
- **Catalogo acquisti**: EUR 4.99 = 1 credito, 19.99 = 5. Prezzo fuori catalogo → crediti `None` + `catalogue_mismatch`.
- `change-quiz.md`, `implementation-notes.md`, `.codex/` sono throwaway locali (gitignore locale).

## app-needs — materiale creativo e ASO

Cartella **non versionata** (2026-09-02): decidere se committare docs + script (i `.pptx` pesanti e `assets/` no). Contiene:

- **Tre deck python-pptx** (venv locale `.venv`, python-pptx 1.0.2, gitignored): `build_edl_deck.py` → `EDL - Launch needs v2.pptx` (brief a Brand per store listing; buchi rosa = screenshot da mettere, lista in `PHOTO-CHECKLIST.md`); `build_creative_deck.py` → `EDL - Paid creative & store keywords.pptx` (strategia creative Meta/GAC/Apple + keyword store, ancorata a search terms Apple, asset report Google, Play Console); `build_meta_creatives_deck.py` → `EDL - Meta Creatives.pptx` (brief produzione Meta batch A: 5 concept, 1 esecuzione ciascuno, buchi `IMG-NN` in `IMAGE-BRIEF.md`). Per rigenerare si edita lo script, non il .pptx. I tre condividono token di layout copiati apposta (siblings, niente import).
- **Target B2B deciso 2026-08-12**: agences immobilières + administrateurs de biens. Supera il *bailleur privé* del primo giro; il copy C1–C5 del deck creative è ancora bailleur, quello Meta è B2B. Non riallineare senza chiedere.
- **Concept board** `EDL - Concept board agencies-landlords EN vN.pptx` (v10 = corrente, 2026-08-27): costruito con tooling pptx Codex (`.tmp/concept-board-vN/edit_board.mjs`, dep `@oai/artifact-tool`), non con python-pptx. Ogni versione = artefatto intero; nessuno script versionato. Le v2–v9 sono storia, si può tenere solo v10.
- `ASO-GOOGLE-PLAY-DEPLOY-FR.md` (2026-08-28): pacchetto deploy scheda Play FR (`com.papernest.edlbypapernest`) — sequenza baseline → titolo/descrizione/categoria → esperimento short description → screenshot. Niente keyword stuffing, niente "20 EDL gratuits" negli asset Play. `ASO NOTION/` = export Notion di riferimento.
- `advisor-prompt-feedback.md`: review del prompt advisor per il deck; `assets/app/` = screen reali dell'app + mock ad.

## ppc_weekly — report settimanale

Slide unica "Executive Summary Growth — App EDL", tabella canale × (Spend, Installs, Cost/install, Registrations, Cost/reg.) settimana vs precedente + status per canale + next steps. Tre generazioni di workflow, non unificarle retroattivamente:

1. **W29–W30**: HTML standalone 960×540 + PNG + PPTX, tracked.
2. **W31–W32**: `build_w31.py` / `build_w32.py` (python-pptx, venv `../app-needs/.venv/bin/python`), PPTX nativo editabile. Untracked.
3. **W33→**: si aggiorna la **slide 51 del deck master** in `~/Downloads/Weekly PPC - WNN 2026*.pptx` con la skill pptx; working dir `.tmp/wNN-update.*`, quiz `.tmp/wNN-change-quiz.md`. Niente nel repo: l'output vive in Downloads / drive condiviso.

Regole invarianti: numeri sempre da `paid-daily/outputs/daily_latest.csv` dello **stesso run** per entrambe le settimane (Google ristabilisce i costi a posteriori → la colonna "settimana scorsa" può differire dalla slide vecchia, ed è corretto così). Install = delivery nativa, registrazioni = utenti unici AppsFlyer su activity date. Meta fuori tabella finché in pausa. Giudicare Google Android su cost/registration, non cost/install (goal `sign_up` dal W32).

## Stato corrente (2026-09-02)

- Tracking chiuso: SDK, Apple Ads, Google Ads, Meta collegati; upload conversioni AppsFlyer → canale validati su tutti e tre (W32). Il secondo check end-to-end è passato.
- Canali live: **Apple Ads iOS** dal 13 mag (miglior funnel, budget-limited); **Google Ads Android** dal 27 lug (goal `sign_up` dal W32: meno install, il doppio di registrazioni); **Google Ads iOS** dal 27 lug ma **attribution rotta** (SKAdNetwork/consent: quasi 0 install attribuiti) → niente budget finché non si sistema; **Meta** iOS+Android dal 29 lug, in pausa dopo €141.72 iOS senza install attribuiti → riparte solo con le nuove creative (`app-needs/`).
- Ultimo run dashboard: 2026-08-31, dati fino al 2026-08-30. Debito aperto ordinato → `paid-daily/DASHBOARD.md § Debito aperto`.
- In corso: deck creative/ASO a Design (W32), pacchetto ASO Play FR pronto (2026-08-28).

## Regole di lavoro qui

- **Non ri-derivare le conclusioni EEA** (Google ODM inattivo, ICM non copre iOS EEA): chiuse, valgono per FR come per IT.
- **Consent EEA/DMA è il punto critico**: senza consent signals all'SDK le integrazioni girano a vuoto. Dubbio sull'attribuzione → controllare prima quello. Il caso Google iOS attuale è di questa famiglia.
- **Modello dati AppsFlyer** → ADR `vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md` (4 oggetti; osservato mai sulla stessa riga dello stimato; `media_source_normalized = COALESCE(NULLIF(raw,''),'organic')`). **Esiste solo sul branch `feature/attribution-flows`** (commit `aa8f8979`, `8b263537`), mai mergiato in main: su main non lo trovi. Stato ADR: Proposta.
- **Doc per il manager** (Celeste Principi, Google Docs): dire **"database"**, MAI "warehouse" (bocciato in 2 round). Schema 9 step "from our slide" — non rinumerare.
- Round di commenti: export .docx da Google Docs → commenti da `word/comments.xml` → rispondere **inline nel testo** → nuova `-vN.docx` pulita in Downloads.
- Fine change non banale → quiz throwaway (`.tmp/*-change-quiz.md`, `change-quiz.md`), come da root CLAUDE.md § Comprensione. Non committare.

## Comandi

```bash
cd work/growth/paid-daily
python3 skills/paid-daily-update/scripts/classify_exports.py --from ~/Downloads   # export → manifest (skill paid-daily-update)
python3 -m pytest tests/                               # 60 test, dalla root del progetto
python3 run_all.py --config .tmp/manifest.local.json   # pipeline end-to-end 00→03
```

```bash
cd work/growth/paid-profitability
python3 run_all.py --config .tmp/manifest.local.json   # pipeline end-to-end 00→03
python3 00_ingest.py --config .tmp/manifest.local.json # singolo stage (legge il .tmp/ precedente)
python3 -m pytest tests/                               # 8 test, dalla root del progetto
```

```bash
cd work/growth/app-needs && .venv/bin/python build_meta_creatives_deck.py   # idem build_edl_deck.py, build_creative_deck.py
cd work/growth/ppc_weekly && ../app-needs/.venv/bin/python build_w32.py
```

Export sorgente **fuori dal repo** (`~/paid-daily-exports/`); `.tmp/`, `outputs/`, `.wrangler/` checkpoint/artefatti locali non committati.

## Gotchas

- `python3 tests/test_pipeline.py` **fallisce** (`ModuleNotFoundError`): i test importano il modulo dalla root del progetto. Usare `python3 -m pytest tests/` da `paid-daily/` o `paid-profitability/`.
- Workbook Apple (paid-profitability) → richiede `openpyxl` e il foglio esatto `Export report - Manual`; senza, `InputError`.
- `credit_used` e i dati Product/BI (role, outcomes) non arrivano ancora → profittabilità full-funnel resta `measurement_blocked`. Atteso, non bug.
- Apple `Installs (Total)` è delivery nativa; in paid-profitability il denominatore coorte sono i **paid install AppsFlyer**. Differiscono legittimamente — non riconciliare a forza. (In paid-daily invece comanda il nativo: due progetti, due convenzioni, entrambe dichiarate.)
- Google `Conversions` **non sono install** (su Android includono in-app action). Parser usa `Installs` o l'intero da `Cost / Install`.
- **Niente in `work/growth/` è sincronizzato tra laptop a parte docs e codice**: `outputs/`, `.tmp/`, `.wrangler/`, export, `app-needs/`, `ppc_weekly/` W31+ sono locali o untracked. Non contarci per la sync.
- `work/growth/.wrangler/` alla root è residuo di un `wrangler` lanciato dalla cartella sbagliata: gitignorato solo `paid-daily/.wrangler/`. Non committare, cancellabile.
- `paid-daily/config.example.json` ha `date_end` 2026-07-28: è solo esempio, il manifest reale lo genera la skill (`run_date` = oggi, `date_end` = ieri).
- Parser Apple **duplicato** tra `paid-daily` e `paid-profitability` (scelta consapevole). Cambia il formato export → toccare entrambi.
- `appsflyer/flows/` contiene solo `__pycache__` orfano; i sorgenti (`check_invariants.py`, `generate_flows_html.py`) stanno sul branch `feature/attribution-flows`. Non trattarlo come progetto vivo su main.
- Screenshot `.png` sciolti in `work/growth/` e `ppc_weekly/` sono input locali dei report: non committarli, non cancellarli senza chiedere.
