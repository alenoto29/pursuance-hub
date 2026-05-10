---
data: 2026-04-27
tipo: proposta-progetto + diagnosi problem-solver
contesto: weekly Papernest 2026-04-28, cluster Compara sotto responsabilità Alessandro, threat AI Overviews su numero verde, business non converte malgrado SEO ↑
perche-funziona: diagnosi root-cause (intent mismatch mid-funnel KW vs bottom-funnel CTA) + piano 3-short+2-long con KPI killable + sinergia con progetti già live (no scope creep)
---

# Compara → PP Bridge — Proposta + Diagnosi

## Diagnosi (problem-solver)

**Tipo problema**: wicked-leaning. Sintomo tame (stage funnel chiaro: click ok → form/call ko), causa multi-asse senza GA per discriminare.

**Causa radice**: mismatch funnel-stage tra intent KW Compara (mid-funnel: comparison shopping) e CTA pagina (bottom-funnel: chiama subito). Pagina Compara forza utente da "sto valutando" a "chiamo ora" senza ponte intermedio. Numero-verde converte perché KW (`numero verde [brand]`, `attiva luce`) ha intent transazionale — utente già pronto. Compara KW (`migliori offerte`, `X vs Y`) è information-stage.

**Bias rilevati**:
- Manager substitution: "rendi simulatore più figo" = fix UX surface, non root cause
- Anchoring numero-verde: "funziona là, copiamolo qua" — utenti diversi
- Sunk cost x-or-y / spec_offerte_ready / verticali / recensioni
- WYSIATI: zero GA = diagnosi non verificabile empiricamente

**Reframe**: smetti di misurare Compara su C2PP diretto. Misuralo su C2Lead-Mid + Lead-Mid→PP entro 14/30 gg. Compara non DEVE convertire PP direttamente — deve generare lead mid-funnel + nurture.

---

## Proposta 3 short + 2 long

### SHORT-TERM (0-90 gg)

**S1 — Compara Bridge Pilot** (core)
- 2 pagine pilot (1 comparatore + 1 x-or-y top-traffic)
- CTA secondaria mail-capture "ricevi offerta personalizzata via mail"
- Nurture 5-mail (giorno 0/2/5/10/14, ultimo = push numero verde)
- Effort: codex 20gg + Alessandro orchestrate/copy
- KPI: C2Lead-Mid > 3%, Lead-Mid→PP > 8% a 30gg

**S2 — Simulatore-as-Mail-Gate** (copre ask manager)
- Simulatore output preview parziale + gate "PDF completo + offerta matchata via mail"
- Effort: codex 15gg + Alessandro UX/template
- KPI: simulatore-completion-rate, mail-from-simulator volume, lead score

**S3 — Trust Layer Sprint** (1 settimana, leverage progetti live)
- Aggrega output recensioni-sentiment + sentiment-energia su pagine Compara
- Review badge, social proof count, risk-reversal copy CTA
- Effort: codex 5gg + Alessandro copy
- KPI: bounce ↓, form-start ↑

### LONG-TERM (3-12 mesi)

**L1 — Retargeting Compara → Numero-Verde**
- Pixel Meta + Google Ads su Compara cluster
- Audience custom: visitatori Compara non convertiti
- Ads KW transazionali numero-verde retargettati su quell'audience
- Vincolo: budget paid ads (ask manager Phase 2)
- KPI: ROAS, cost-per-PP da retargeting

**L2 — CRM Nurture Engine + Lead Scoring**
- Lead mid-funnel (S1+S2) → CRM con segmentazione comportamentale
- Intent score = f(pages, simulatore, mail open/click, depth)
- Trigger handoff call center quando score > soglia
- KPI: MPP-attribuito-Compara, lead-score→PP correlation
- Effort: 6-12 mesi, richiede ownership CRM interno

---

## Kill list (cosa NON fare)

- Nuove schede offerta (scope creep, spec_offerte_ready già produce)
- Refactor cosmetico template Compara (sintomo, non causa)
- A/B test colori/microcopy (marginale)
- Espansione KW Compara (input ok, manca conversion)
- Dashboard custom interna (vanity engineering — basta GA + Looker)

## Repurpose progetti live

| Live | Nuovo ruolo |
|---|---|
| x-or-y | Pilot #2 S1 |
| spec_offerte_ready | Feeder content + nuovo CTA pattern |
| recensioni / sentiment-energia | Data source S3 |
| pag-verticali-offerte | Wave-2 Bridge (mese 3-4) |

---

## Sequenza priorità

1. Settimana 0: GA access (precondition non negoziabile)
2. Settimane 1-4: S1 lancio
3. Settimane 2-5 (parallelo): S2 (codex lavora mentre Alessandro copy S1)
4. Settimana 5: S3 sprint
5. Settimane 6-12: misura + iterate, scale a 5 pagine
6. Mese 4-6: L1 setup
7. Mese 6-12: L2 rollout

---

## Pitch verbale weekly (5 bullet, 3-5 min)

1. **Diagnosi**: Compara porta traffico ma non PP. Ipotesi: intent mismatch KW (mid-funnel) vs CTA (bottom-funnel). Numero-verde converte perché KW già transazionale.
2. **Constraint**: senza GA navighiamo al buio. Step zero: accesso GA + eventi su Compara.
3. **Tesi**: Compara non deve convertire PP direttamente. Generare lead mid-funnel via mail capture → nurture → poi PP. Test 2 pagine pilot.
4. **30/60/90**: 30gg setup + lancio, 60gg misura + iterate, 90gg scale.
5. **Ask**: GA access, ownership cluster, collega codex part-time, KPI redefinition (C2Lead-Mid + MPP-Compara oltre a PP/C2PP).

## Risposte obiezioni

- "Simulatore figo?" → "Sì, dentro Phase 1 (S2)"
- "Perché mail se c'è numero verde?" → "Numero verde converte chi è pronto. Mail cattura chi sarà pronto tra 2 settimane. Oggi quei lead si perdono."
- "Quanto costa?" → "Zero budget esterno fase short. Codex + GA + mail provider già usati."
- "Rischio?" → "Pilot 2 pagine, killable a 60gg con KPI esplicito"

## Bias da governare in weekly

- Manager dice "simulatore figo" → non discutere il "no", riformula come parte di Phase 1
- Tentazione difendere progetti live → non oggi, prima vinci con Bridge
- GA non negoziabile: se manager non lo dà, progetto non parte. Ferma lì.

---

## Baseline (per confronto a 90gg)

- C2PP Compara cluster pre-Bridge: TBD (richiede GA)
- PP volume Compara cluster pre-Bridge: TBD
- Traffic organico Compara cluster: TBD (Ahrefs export prima del weekly)
- MPP attribuiti Compara: TBD (richiede CRM access)

→ Compilare quando dati accessibili. Se a 90gg delta non visibile, kill o pivot esplicito.
