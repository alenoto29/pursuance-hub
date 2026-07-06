# Cluster: numero-verde

Parte verticale della skill `creazione_articoli_da_brief` per pagine `/[fornitore]/numero-verde-contatti-assistenza/`.
Template HTML: `numero-verde.template.html` (gold-based; prefisso classi heatmap = nome fornitore, es. `geko-`).
Riferimenti di stile: `../URL esempio/` (enercom, futurenergy).
Paletti unique-content: vedi SKILL `unique-content` + `unique-content/numero-verde.md`.

## Scheletro pagina figlia (pattern stabile dalle gold)

Ordine tipico degli H2 (adattabile alla struttura M del brief, mai imposto):
1. **H1** — KW principale ("numero verde + contatti + assistenza + FORNITORE").
2. **Intro** — dà subito numero verde (fisso + mobile) e orari. 2-4 frasi.
3. **Contatti principali** — tabella (canale / numero / costo). Include WhatsApp, email, fax se presenti.
4. **Heatmap "quando conviene chiamare"** — nome H2 libero. Tabella fasce orarie traffic-light con livelli Ottimale/Dubbia/Moderata/Chiuso. Tempi di attesa SOLO se reali.
5. **Altri contatti** — autolettura, numeri secondari, PEC.
6. **Sito / area clienti / app** — cosa si fa online senza chiamare (risparmio tempo).
7. **Guasti ed emergenze** — sempre girati al distributore locale (TOV intermediario).
8. **PEC e sede legale / operativa** — riferimenti formali per reclami con valenza legale.
9. **Moduli utili in PDF** — link ai PDF ufficiali del fornitore (dal brief).
10. **Come fare reclamo senza chiamare** — modulo + PEC reclami + procedura sito.
11. **PAA come H3 sotto-domande** — i People Also Ask del brief diventano H3 (domande) con risposta in prosa sotto le sezioni pertinenti, non un blocco FAQ separato.

## Formato HTML (allineato alle pagine GOLD reali, rev. giu 2026)

Il template `numero-verde.template.html` è la fonte, calcato su Eni Plenitude / A2A / Toscana Energia. Regole non negoziabili:
- **Niente `<h1>` nell'HTML** → l'H1 va nel campo titolo WP, consegnato come nota a parte.
- **Niente wrapper Gutenberg** (`<!-- wp:* -->`) e **niente container** (no `fe-pillar-container`): sequenza piatta di `<h2>`/`<p>`/tabelle/componenti dentro un blocco "Custom HTML".
- **Struttura Q&A**: gli H2/H3 sono domande, risposte in prosa con link interni.
- **Tabelle** = pattern `table-container` con header `<th>` `background-color: #6C75F4; color: white` e celle `border: 1px solid #ddd`.
- **Box avvisi/tip** = `<ppn-help info-text='...HTML escapato...' color-background="main" color-text="font-c-global" disable-padding="">`.
- **App, PEC, email, sedi** → righe nella tabella "altri contatti", **mai** card `ppn-deals-list`.
- **Chiusura**: 3 `ppn-deal` correlati (pagine sorelle) → token CTA 1vs1 fornitori → `$IT_AI_disclaimer$`.

## Regole heatmap

- Fasce ~2h adattate agli orari reali del numero verde del fornitore (dal brief). Settimana intera Lun-Dom.
- Euristica call-center: lunedì mattina + rientro post-pausa più affollati; metà settimana / fine pomeriggio più liberi; fuori orario e weekend chiusi.
- Niente dati di traffico inventati: è una stima qualitativa, non un dato misurato.
- **Traffic-light** (come le gold): celle desktop bg `#CCFFCC` Ottimale / `#FFCCCC` Moderata / `#FFFFCC` Dubbia / `#C5C2C5` Chiuso; header desktop `#5A52FF`. Classi mobile `lvl-good/bad/mid/na`.
- **Prefisso classi = nome fornitore** (`geko-`, `eni-`, `a2a-`), non `nv-`, per evitare collisioni tra pagine.
- Desktop: tabella `border-spacing`; mobile: card radio-tabs no-JS. Wrapper `wrapper-tabella-<fornitore>`.

## Mapping brief -> sezioni (AGN come riferimento)

- Numero verde + orari + WhatsApp → Contatti principali (M6/N6).
- Subentro/voltura tempistiche → eventuale box dentro Contatti (M10/N10).
- PEC (energiaelettrica/metano/reclami) → Altri contatti (M18/N18).
- MyAgn / area clienti / sito ufficiale → Assistenza online (M26/N26).
- SOS GPL 800 327 327 / 800 257 257 → Guasti ed emergenze (M39/N39).
- Sedi (legale Volpiano + direzionale Genova + regionali) → Sede operativa e legale (M45/N45).
- Moduli PDF ufficiali → Moduli in PDF (M90/N90).
- Reclamo senza numero verde → sezione dedicata (M96/N96).

## Anti-pattern (da unique-content/numero-verde.md)

- Non replicare le pagine sportelli NRJ2 (rischio doorway spam su NRJ0).
- Non promettere procedure non documentate da fonte ufficiale.
- L'utente su una pagina "numero verde" spesso ha già provato a chiamare → dagli alternative/workaround, non solo il numero.

## Componenti PPN del cluster (da pagina Enercom pubblicata, confermati)

Generali (token, `ppn-intro`, CTA doppia, H2 con id, carousel correlati) → `../references/ppn-components.md`.
Specifici di numero-verde (snippet pronti nel template):
- **Card download app**: `ppn-deals-list` + 2 `ppn-deal` (Android/iOS), URL store REALI verificati, img store da cloudfront. Subito dopo: token `$IT_NRJ0_simulatore_bolletta_fullwidth$`.
- **Heatmap mobile**: componente radio-tabs (input + label `~` panels, zero JS) affiancato alla tabella desktop, switch via media query 767px. Scala monocromatica viola (`nv-hm-free/mid/busy/closed`), MAI verdi/gialli/rossi flat.
- **FAQ**: `<ppn-accordion title="domanda" as="h3">…</ppn-accordion>` per ogni PAA. Non usare `<details>` (era l'errore della v1).
- **Sportelli**: mappa Google iframe `https://www.google.com/maps?q=<Fornitore>+Point+Italia&output=embed` (h 450px, radius 12px) — questa è la risposta standard al dubbio "mappa o JS" dei brief.
- **Link interni provati in produzione**: `/luce-gas/contatore/gas/lettura/` (anchor tipo "autolettura del contatore") e `/luce-gas/distributori/` (anchor "distributori italiani") — buoni default per le sezioni autolettura e guasti.
