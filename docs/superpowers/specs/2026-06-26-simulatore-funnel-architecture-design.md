# Simulatore Funnel — Architecture Design (DRAFT)

- **Date:** 2026-06-26
- **Status:** 🟡 DRAFT — awaiting 2 decisions from Alessandro (see § Open Decisions). Do NOT implement.
- **Method:** superpowers:brainstorming + opsx:explore + grill-me
- **Related:** `work/war-room-action-plan-analysis.html` (Thread 🅰), memory `acquisition-brainstorm-202606`, `work/landing-risparmio/`, `work/high-energy-funnel/`, `work/compara_podi/`, `work/costanti/`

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

## Open Decisions (block locking this design)

1. **⛔ Scope — A or B?** A = simulatore (ship next week, reuse 80%, new work = contract-close). B = unified "carica bolletta" infra (elegant, misses deadline, front-loads existing/deferred parts). **Recommendation: A.**
2. **⛔ `/admin` dependency — known or unknown?** Is lead creation a webhook (≈1wk) or a proprietary CRM black box (≈2mo)? Resolve via Chrome DevTools → Network on `compara-energia.it/it/cambio` final step, or by asking product directly. This single fact sizes the project.

## Next step after decisions

- If A + spike approved → run the `/it/cambio` network spike, then lock design + open OpenSpec proposal.
- If B → re-scope; justify missing the next-week deadline before proceeding.
