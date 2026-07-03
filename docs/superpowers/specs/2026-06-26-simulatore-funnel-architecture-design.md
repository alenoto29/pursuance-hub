# Simulatore Funnel — Architecture Design (LOCKED)

- **Date:** 2026-06-26 · locked 2026-07-02
- **Status:** 🟢 LOCKED — open decisions resolved via grill-me 2026-07-02 (see § Decision log 2026-07-02). Implementation via OpenSpec change `add-switch-funnel-landing`.
- **Method:** superpowers:brainstorming + opsx:explore + grill-me
- **Related:** `work/war-room-action-plan-analysis.html` (Thread 🅰), memory `acquisition-brainstorm-202606`, `work/conversion-harness/` (home implementazione), `work/landing-risparmio/`, `work/high-energy-funnel/`, `work/compara_podi/`, `work/costanti/`

## Problem

Make IT market profitable by converting clients **without the call center** (transformation rate is the proven leak — war-room §4, CSV #6/#7/#9). Manager's Thread 🅰: a **simulatore** that signs a contract end-to-end digitally → drops a lead in `/admin` → expert sends the contract by email. **No call.**

## Key finding (the reconciliation)

The original `/goal` prompt merged **two manager-separated projects**:

| | `/goal` prompt | war-room doc (authoritative, today) |
|---|---|---|
| Channels | WhatsApp + web landing + email landing | one simulatore engine, embedded N surfaces |
| WhatsApp | central | **separate project** ("whatsapp-bot era altro / Bill Intelligence"; #6 = "chatbot, no whatsapp") |
| OCR bill.pdf | core of MVP | **deferred** ("OCR solo dopo che funziona") |
| Conversion | "dashboard that converts" | self-serve → **digital contract sign** → lead in `/admin` → expert emails contract |
| Hard part | OCR / local model / GDPR | the `/admin` lead-creation dependency + e-sign/compliance |

The `/goal` pipeline (OCR → JSON → offers.md + soul.md → 2×.py → Ollama → dashboard → 3 channels) mostly rebuilds what exists or front-loads deferred work, and ignores the only genuinely new part: the **contract-close last mile**.

## Architecture (recommended: Option A — simulatore only)

```
ALREADY BUILT — reuse, do not rebuild
  5-step data collection   → cta-simulatore.html / landing-risparmio / high-energy-funnel
  offer matching           → compara_podi/build_best_offers.py + costanti/lib
                             (thin wrapper needed: score offers for USER's real kWh/Smc,
                              not the fixed 200 kWh / 80 Smc catalog assumption)
  ARERA data source        → work/arera/<date>/  (canonical YYYY-MM-DD)
  design gate              → ppn-design-system (mandatory for any HTML/CSS)

THE ACTUAL NEW PROJECT — all risk lives here
  ① digital contract close   (e-signature flow)
  ② create lead in /admin     (reverse-eng compara-energia.it/it/cambio → ONE ask to product)
  ③ consent / GDPR / e-sign legal surface
  ④ embeddable widget         (iframe/script, Tier-1 co-branded)

DEFERRED (NOT MVP, per Alessandro's own analysis): OCR · reviews · X-vs-Y
SEPARATE PROJECT: WhatsApp "Bill Intelligence" guardian
```

The minimal v1 = reuse the `cta-simulatore` front-end and **replace its `tel:` CTA with ①+②**. That is the whole build.

## Decision sheet (resolved against the war-room doc)

| # | Branch | Resolution | Status |
|---|---|---|---|
| 1 | Scope: simulatore vs unified infra | **Simulatore only** | ⛔ needs Alessandro (A/B) |
| 2 | WhatsApp in scope? | **No** — separate project | recommended |
| 3 | OCR / bill.pdf intake | **Deferred**; manual 5-step v1 | recommended |
| 4 | Conversion mechanism | self-serve → digital contract → lead `/admin` → expert emails; no call | recommended |
| 5 | offers.md / soul.md / 2×.py / Ollama | **Drop for v1** (offer-match exists; LLM-clean = YAGNI) | recommended |
| 6 | What to build | thin slice: reuse front-end, swap `tel:` → e-sign + create-lead | — |
| 7 | `/admin` lead creation | reverse-eng `/it/cambio`; webhook ≈ 1wk, proprietary CRM ≈ 2mo | ⛔ needs Alessandro |
| 8 | Channels / embed order | papernest.it → immobiliare/relocation → condominio → bank (faro, 6–12mo) | recommended |

## Grounded constraints

- **Ollama "local" is a myth here.** Installed models `minimax/glm/deepseek/kimi` are `:cloud` (data leaves). Only `gemma4:e4b` is truly local. Moot for MVP (OCR deferred) but kills the privacy story when OCR ships.
- **Blind spot (war-room §4):** the leak is the funnel *bottom* (conversion), not the top. Building intake/OCR/dashboard polishes the top while the number-mover (contract close) waits — priority inversion. Same trap flagged in the Bill Intelligence grill (R7).
- **No baseline metric** in the plan: no starting conversion rate / CAC / cost-per-contract. Without it, success is unprovable in September.

## Open Decisions — RESOLVED 2026-07-02

1. **Scope → A (simulatore).** Confermato da Alessandro via grill-me: v1 = landing funnel end-to-end su Gutenberg, struttura UI completa.
2. **`/admin` dependency → deferred con stub.** V1 non invia dati (submit stub). Lo spike `/it/cambio` (Network tab sulla landing paid — chiede gli stessi campi step 1-3) resta il primo task di fase 2 e dimensiona l'endpoint lead.

## Decision log 2026-07-02 (grill-me)

| # | Decisione | Lock |
|---|---|---|
| 1 | V1 = struttura UI completa, **submit stub**. Endpoint reale = fase 2 (spike `/it/cambio`) | ✅ |
| 2 | Bivio OCR/manuale presente nella UI; path OCR = dropzone **stub** che degrada al manuale. Zero engine v1 | ✅ |
| 3 | Offerte = catalogo harness **baked-in**: `normalize_ops_offers.py` → `offer_catalog.from_ops.csv` (B2C) → bundle JS inline. Ranking client-side deterministico sui consumi reali | ✅ |
| 4 | Home = **`work/conversion-harness/landing/`**. Output = HTML unico per blocco Gutenberg (pattern `codice_testo.html`), prefisso classi nuovo (no collisioni `.ckq-`) | ✅ |
| 5 | UX = **ibrido tap+form**: scelte one-tap auto-advance, campi digitati raggruppati (consumi 1 schermata; dati sensibili nei 3 step numerati intestatario → IBAN → documenti), progress bar persistente | ✅ |
| 6 | Codice fiscale: v1 = **validazione checksum** client-side (~30 righe JS); calcolatore completo (tabella ~8k comuni catastali) = fase 2 | ✅ |
| 7 | CTA sticky sempre visibile: **tel: reale + callback stub** (mini-form nome+telefono, stesso stub lead) | ✅ |

**Funnel v1:** hero+bivio → consumi (tap: tipo/casa/persone/uso; form: spesa+regione+fornitore) → offerte (ranking client-side) → step 1 intestatario → step 2 IBAN → step 3 documenti+CF → submit stub. Sticky call/callback su tutto.

**Vincoli hard:** gate ppn-design-system obbligatorio; vincoli WP landing-risparmio (JS `setTimeout`+try/catch, no handler inline, zero plugin, prefissi classi, radio gate in wrapper); `ui-ux-pro-max` + `work/ux-guidelines/ux-principles.json` come reference UX senza sovrascrivere token papernest.

**GDPR flag (fase 2):** IBAN + documenti MAI verso Google Apps Script / Sheet. Endpoint lead serio con basi legali, o niente submit.

**Assunzione residua:** step 1 include anche nome/cognome intestatario + indirizzo fornitura (i due toggle da soli non identificano). Da confermare sui campi esatti della landing paid.

## Next step

OpenSpec change `add-switch-funnel-landing` in `work/conversion-harness/` → implementazione v1. Fase 2 apre con lo spike `/it/cambio`.
