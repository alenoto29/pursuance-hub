# Design: add-switch-funnel-landing

## Context

Il funnel di acquisizione IT oggi si chiude solo via call center. Il design architetturale è lockato in `docs/superpowers/specs/2026-06-26-simulatore-funnel-architecture-design.md` (decision log grill-me 2026-07-02). Asset riusabili:

- `work/seo/conversion-harness/` — motore deterministico bolletta→ranking→lead, con `scripts/normalize_ops_offers.py` che normalizza il CSV Ops (`Italy O&R __ Ops offers overview - Energy.csv`) in `offer_catalog.from_ops.csv` (B2C, partner flag, prezzi effettivi, assunzioni PUN/PSV). Testato.
- `work/seo/landing-risparmio/cta-simulatore.html` — quiz 5 step self-contained per WP: pattern radio-gate CSS, auto-advance, fallback bundle, vincoli WP validati in produzione.
- `work/seo/landing-risparmio/design-system/` — token CSS papernest + gate ppn-design-system.

Vincoli WP papernest (non negoziabili, da `work/seo/landing-risparmio/CLAUDE.md`): zero plugin installabili, JS wrappato in `setTimeout(fn,300)`+try/catch, nessun handler inline, radio gate dentro wrapper `<div>`, selettore `~` solo tra sibling diretti.

## Goals / Non-Goals

**Goals:**
- Landing funnel completa come HTML unico incollabile in blocco Gutenberg, responsive mobile/desktop
- User path: bivio intake → consumi → offerte ranked sui SUOI consumi → 3 step dati contratto → submit stub
- Massimizzare completion rate: one-tap auto-advance per le scelte, form raggruppati per i campi digitati, progress bar persistente
- Tutto il CSS passa il gate ppn-design-system

**Non-Goals:**
- OCR engine (dropzone stub only; fase 2)
- Invio dati reale: endpoint lead `/admin`, e-sign, callback dispatch (fase 2, apre con spike `/it/cambio`)
- Calcolatore codice fiscale completo (fase 2; v1 = solo checksum)
- Aggiornamento prezzi runtime (Sheet live-fetch): catalogo baked a build time
- WhatsApp / Bill Intelligence (progetto separato)

## Decisions

### D1 — Home: `work/seo/conversion-harness/landing/`
Il funnel È il canale dichiarato del harness ("landing embeddabile su papernest.it"); dati, schemi e ranking vivono già lì. Alternativa scartata: estendere `landing-risparmio` (pagina live diversa, rischio regressioni e collisione classi `.ckq-`).

### D2 — Deliverable: HTML unico, prefisso classi nuovo (`swf-`)
Pattern `codice_testo.html`: un file da incollare come blocco/costante WP. Prefisso `swf-` (switch-funnel) per coesistenza sicura con quiz `.ckq-` su altre pagine. Alternativa scartata: plugin PHP (high-energy-funnel) — vietato su WP papernest.

### D3 — Catalogo offerte baked-in a build time
`normalize_ops_offers.py` → `offer_catalog.from_ops.csv` → script di build inietta il JSON (solo B2C, `is_currently_available=Yes`) in un `<script>` inline. Ranking client-side deterministico: costo annuo stimato = consumi reali user × prezzo unitario effettivo + quota fissa (stessa semantica del harness — i numeri non li decide un LLM). Alternative scartate: CSV ONR raw (matrice scoring non parsabile), Google Sheet live (dipendenza runtime + doppio allineamento manuale).

### D4 — UX ibrido tap+form
Scelte discrete = una per schermata, tap → auto-advance (zero bottone "avanti"). Campi digitati = raggruppati per step logico (consumi/spesa in 1 schermata; dati contratto nei 3 step numerati). Il costo per schermata conta più del numero di schermate. Progress bar persistente + back sempre disponibile.

### D5 — Submit stub uniforme
Tutti i punti di uscita dati (lead finale, callback, upload bolletta) condividono lo stesso stub: validazione client-side completa, stato "ricevuto" simulato, nessuna richiesta di rete. Confine netto per fase 2: si sostituisce solo lo stub. **Vincolo GDPR**: IBAN/documenti mai verso Google Apps Script/Sheet — se in fase 2 non c'è endpoint serio, il submit resta stub.

### D6 — Codice fiscale: checksum only
Validazione formale (16 char, pattern, carattere di controllo) in ~30 righe JS senza dati esterni. Calcolatore completo richiederebbe tabella codici catastali ~8k comuni (~100KB+ inline) — rimandato a fase 2 quando esisterà un posto migliore del payload Gutenberg.

### D7 — CTA sticky: tel: reale + callback stub
Barra persistente (bottom su mobile, floating su desktop): link `tel:` reale (unica CTA già convertente oggi) + "Ti richiamiamo" → mini-form nome+telefono su stub D5.

### D8 — Zero carattere `$` in tutto il bundle
Scoperto in produzione (/luce-gas/test-5/, 2026-07-02): il sistema costanti WP papernest interpreta le coppie `$...$` come placeholder e inghiotte il testo in mezzo — `var $$` diventava `var  =` → SyntaxError → funnel morto. Vincolo: nessun `$` nel file (helper JS rinominati `byId`/`qsa`, regex senza anchor di coda sostituito da length-check, commenti riformulati). `build_catalog.py` fallisce se il catalogo contiene `$`.

### D9 — Transizione "stiamo calcolando"
Tra il form consumi e le offerte: schermata spinner ~2s con 3 step progressivi (analisi profilo → confronto partner → selezione). Percezione di calcolo accurato (pattern spinner 600ms del cta-simulatore, esteso). Il ranking è già pronto prima della transizione; la schermata è solo percettiva e non è raggiungibile col back.

## Risks / Trade-offs

- [Catalogo stale: prezzi cambiano, HTML resta] → il build script stampa data snapshot nel bundle; disclaimer "stima indicativa" (nota compliance già nel catalogo harness); refresh = rigenera + reincolla costante
- [Payload HTML unico pesante (CSS+JS+catalogo)] → budget: catalogo filtrato B2C-only (~30 offerte), no librerie, no font esterni; verifica peso in QA
- [Utenti completano il funnel ma il lead non va da nessuna parte (stub)] → v1 non pubblicata come pagina indicizzata di acquisizione; è struttura per validazione interna/demo finché fase 2 non aggancia l'endpoint. Nessun dark pattern: lo stato finale non promette attivazione avvenuta
- [Collisione CSS/JS con blocchi WP esistenti] → prefisso `swf-` ovunque, nessun selettore generico, ID univoci; check in landing-validator-style QA
- [Wording legale offerte] → MAI "offerta migliore"; usare "offerta adattata al tuo profilo" (vincolo compliance già attivo su landing-risparmio)
- [Assunzione campi step 1 (nome/cognome + indirizzo fornitura) non confermata contro landing paid] → costruire con quei campi, flag in tasks per verifica con Alessandro prima del freeze

## Migration Plan

1. Build → `landing/dist/switch-funnel.html` (o singolo file sorgente se il build non serve)
2. Deploy = incolla in blocco Gutenberg HTML su pagina WP dedicata (manuale, come le altre landing)
3. Rollback = svuota il blocco. Nessun dato persistito, nessuna migrazione

## Open Questions

- Numero telefono e orari per la CTA `tel:` (da Alessandro prima del deploy)
- Campi esatti step 1 della landing paid (conferma assunzione)
- URL/slug pagina WP di destinazione
