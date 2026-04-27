# Page Check Report

**URL**: https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-24
**Link pool version**: `data/link_pool.json` (674 entries, da `work/nrj0_17_04_export (1).csv`, ~7 giorni fa — fresh)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 7 medi | 5 bassi**

Score italiano: 3/5  |  Gulpease medio pagina: 56.1 (2/4 campioni OUT OF TARGET)  |  page_avg_ai: 0.0  |  page_avg_spam: 3.6

Pass 2 eseguiti: P1 si (tutti GREEN al pass 1), P2 no (2 critici + 3 medi al pass 1), P3 no, P4 no, P5 no.

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: Numero Verde Engie Energia: Tutti i contatti dell'assistenza di Engie | 69 | 11 | 0 | 15 | GREEN | kw_heavy:density=0.36 |
| H2 #1: I numeri verdi di Engie per parlare con un operatore | 52 | 10 | 0 | 0 | GREEN | — |
| H2 #2: Assistenza clienti luce e gas | 29 | 5 | 0 | 0 | GREEN | — |
| H2 #3: Altri contatti utili: email, area clienti e app | 47 | 8 | 0 | 0 | GREEN | — |
| H2 #4: Reclamo Engie: come inviarlo | 28 | 4 | 0 | 0 | GREEN | — |
| H2 #5: Recensioni sul servizio clienti | 31 | 4 | 0 | 0 | GREEN | — |
| H2 #6: FAQ | 3 | 1 | 0 | 10 | GREEN | too_short:3ch |

### Aggregates
- page_avg_ai: 0.0
- page_avg_spam: 3.6
- page_verdict: **GREEN**
- repeated_h2_starter: **null** (no pattern)

### Rewrite proposte
Nessun YELLOW/RED. Nessun rewrite obbligatorio.

### Pass 2 — documentato (pass 1 all-GREEN)

- **Filler subtle ricercati**: nessuna occorrenza di "strumento utile / guida completa / soluzione efficace" nelle H2.
- **Monotony rhythm**: lunghezze H2 (chars) = 52/29/47/28/31/3 → range ampio, nessun flat.
- **Topic drift H2 vs H1**: tutte coerenti con "numero verde + contatti + assistenza Engie". OK.
- **Osservazione pass 2 (Basso)**: H1 ha sia "Numero Verde Engie Energia" sia "contatti dell'assistenza di Engie" — la doppia menzione di "Engie" non e spam ma e ridondante (kw_heavy 0.36). Possibile alleggerimento.

### Findings strutturali

| # | Finding | Severita | Fix |
|---|---|---|---|
| H1 | H1 ripete "Engie" 2 volte (density 0.36) | Basso | Riformulare: "Numero verde Engie: tutti i contatti per l'assistenza clienti" |
| H2 | H3 "Area clienti Engie non funziona / App Engie non funziona / Aumento potenza Engie" presenti senza H2 di ombrello ("Articoli utili / Approfondimenti") — salto gerarchico | Medio | Aggiungere H2 "Approfondimenti su Engie" sopra gli H3 finali |

---

## 2. Fact-Check

| # | Claim | Fonte verifica | Stato | Note |
|---|---|---|---|---|
| 1 | Numero verde 800.422.422 (fisso, lun-sab 08-20) per assistenza clienti domestici | `engie.it/contatti/casa/` | ✓ Confermato | Match esatto numero + fascia oraria |
| 2 | 02.395688 (cellulare, lun-sab 08-20) | `engie.it/contatti/casa/` | ✓ Confermato | Match esatto |
| 3 | WhatsApp +39 320.204.1412 | `engie.it/contatti/casa/` | ✓ Confermato | Match esatto |
| 4 | 800.901.199 (business P.IVA, lun-ven 09-18) | Engie contatti (non raggiunto live) | ⚠ Non confermato | **DA VERIFICARE** su engie.it/contatti/business-enti/ |
| 5 | 02.82950863 (business P.IVA cellulare, lun-ven 09-18) | idem | ⚠ Non confermato | **DA VERIFICARE** |
| 6 | 800.844.022 riportato due volte con orari diversi: "Assistenza clienti condomini (lun-ven 09-18)" nella prima tabella **e** "guasto caldaia/scaldabagno H24 7gg/7" nel paragrafo sotto H3 guasti | Engie public info generica | ✗ Errato | **Critico — incoerenza interna**: lo stesso numero non puo essere "lun-ven 09-18" E "H24/7". Uno dei due e sbagliato. Correggere dopo verifica. Il numero condomini corretto storicamente e 800.901.199 o linea dedicata; il pronto intervento caldaie solitamente ha numero a se (800.171.212 compare nella stessa pagina come caldaie) → **doppia incoerenza** |
| 7 | 800.171.212 per guasti caldaie/climatizzatori installati da Engie (24/7) | Engie public info | ⚠ Non confermato | DA VERIFICARE vs fonte ufficiale |
| 8 | 02.3290.3200 fax reclami | Engie public info | ⚠ Non confermato | DA VERIFICARE |
| 9 | Indirizzo postale "ENGIE Italia S.p.A., Milano Cordusio - Casella Postale n. 242, 20123 Milano" | Engie public info | ⚠ Non confermato | DA VERIFICARE |
| 10 | Email `clienti.casa@engie.com` e `reclami.casa@engie.com` | Engie public info | ⚠ Non confermato | DA VERIFICARE — la notazione `clienti.casa@` e inusuale per dominio aziendale |
| 11 | Orari Papernest riportati in CTA: "lun-ven 9:00-20:00 + sab 9:00-17:00" | `papernest.it/contact/` live | ✗ Errato | **Critico — orari papernest sbagliati**. Live: consulenti "lun-ven 9-20 + sab 9-**17:30**"; servizio clienti "lun-gio 8:30-21 / ven 8:30-19 / sab 9:30-17:30". La pagina indica 17:00 al sabato invece di 17:30 |
| 12 | "Più di 1 Milione di clienti si rivolgono a noi!" | Non datato, non fontato | ⚠ Non confermato | Claim numerico senza fonte — Medio |
| 13 | "Papernest e partner diretto di Engie. 4,8/5 su Trustpilot" (annuncio) | Trustpilot papernest | ⚠ Non confermato | DA VERIFICARE rating attuale e claim "partner diretto" |
| 14 | "0,11 €/kWh" prezzo indicativo tariffe fisse Engie, FAQ | casa.engie.it/luce-e-gas/luce (404 al fetch) | ⚠ Non confermato | Senza fonte + senza data esplicita → Medio minimo per prezzo energia |
| 15 | "Attiva gratis un'offerta in 5 minuti" | Claim marketing | ⚠ Non confermato | DA VERIFICARE vs realta processo attivazione Papernest |

### Pass 2 — non richiesto
Pass 1 ha gia prodotto 2 finding Critici (riga 6, 11) + 5 Medi. Pass 2 obbligatorio solo se 0 finding.

---

## 3. Qualita Italiano

### Metriche quantitative (campionate su 4 paragrafi)

| Metrica | Valore | Benchmark | Stato |
|---|---|---|---|
| Gulpease — intro | 52.9 | 55-70 | ⚠ OUT (hard) |
| Gulpease — H2 assistenza | 60.1 | 55-70 | ✓ OK |
| Gulpease — H3 guasti | 59.3 | 55-70 | ✓ OK |
| Gulpease — FAQ prezzo | 52.0 | 55-70 | ⚠ OUT (hard) |
| **Gulpease medio pagina** | **56.1** | 55-70 | ✓ al limite |
| Avg word length | 5.18 | 4.5-5.2 | ✓ |
| Avg sentence length | 17.3 | 15-22 | ✓ |
| Registro | tu | tu | ✓ (coerente) |

### Grammatica — pass dedicato

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| G1 | "è importante contattare il distributore locale di zona, **il solo autorizzato**" — apposizione un po' forzata, ma corretta; nessun errore vero | H3 guasti | — | — (OK) |
| G2 | Nessun errore di concordanza, congiuntivo, reggenza o articolo rilevato sui campioni analizzati | — | — | — |

### Sintassi — pass dedicato

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| S1 | "Engie mette a disposizione diversi canali di supporto, tra cui numero verde, chat e area clienti, per assistere i clienti su operazioni come la voltura, l'autolettura, i guasti e altro." — 37 parole, 3 incisi consecutivi, "e altro" chiusura debole | Intro sotto H1 | Basso | Spezzare in 2 frasi: "Engie mette a disposizione numero verde, chat e area clienti. Puoi usarli per voltura, autolettura, segnalazione guasti e altre operazioni." |
| S2 | "I numeri verdi di Engie per parlare con un operatore" (H2) seguito da "Per ricevere assistenza diretta da un operatore Engie, puoi utilizzare **il seguente** numero verde" — ma sotto la tabella elenca **6 numeri**, non uno | H2 #1 prima della tabella | Medio | Cambiare singolare → plurale: "puoi utilizzare i seguenti numeri verdi, a seconda del tipo di utenza" |
| S3 | Intro claim "Ogni servizio ha orari e contatti specifici per un'assistenza rapida ed efficiente" — frase AI-like vuota di contenuto (filler) | Intro | Basso | Tagliare o sostituire con dato concreto ("L'assistenza domestici risponde dal lunedi al sabato, 8-20") |

### Ortografia — pass dedicato

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| O1 | "H24 - 7 giorni su 7" — tipograficamente accettabile ma poco naturale in italiano informativo | H3 guasti | Basso | "attivo 24 ore su 24, 7 giorni su 7" |
| O2 | Numero scritto con formati incoerenti nella pagina: "800.422.422" (puntato) nella tabella, "800 422 422" (spaziato) possibile altrove — verificare coerenza completa | Tabelle | Basso | Uniformare a un unico formato (es. sempre `800 422 422`) |

### Coerenza (registro + tono + topic + lessico)

| # | Problema | Posizione | Severita | Fix |
|---|---|---|---|---|
| C1 | Mix "tu" (coerente, OK) con frase marketing "Più di 1 Milione di clienti si rivolgono a noi!" — tono marketing aggressivo dentro pagina informativa | CTA box | Medio | Riformulare sobriamente: "Oltre 1 milione di clienti ci ha scelti" o rimuovere |
| C2 | "le migliori offerte per te" (ultimo CTA) — superlativo generico senza supporto | CTA finale | Basso | "Confronta le offerte luce e gas adatte alle tue esigenze" |
| C3 | "Annuncio: Papernest è partner diretto di Engie" — "annuncio" inizio frase e atipico come apertura editoriale | Header CTA area | Basso | Rimuovere "Annuncio:" o sostituire con "Papernest e partner diretto di Engie" |
| C4 | Lessico alterna "numero verde" / "numero verde dedicato" / "assistenza clienti" / "servizio clienti" / "operatore" senza coerenza fissa | Varie | Basso | Definire terminologia base (es. "numero verde" per il contatto, "servizio clienti" per il reparto) |

### Score Pilastro 3: **3/5**
Motivazione (pesata): grammatica 30% OK (nessun errore) + sintassi 25% media (una frase problematica S2 = Medio + 2 Bassi) + registro 15% OK + coerenza 15% sotto media (C1 marketing + C4 lessicale) + ritmo 15% OK ma Gulpease al limite inferiore con 2 campioni fuori.
→ Risultato netto: 3/5 "accettabile ma meccanico, correzioni medie".

### Pass 2 — non richiesto
Pilastro ha 1 Medio + 5 Bassi al pass 1.

---

## 4. Internal Linking

### Summary
- **Total internal in-body links: 19** (target >= 10 ✓) — 9 in tabelle contenuto, 1 in paragrafo FAQ (bolletta), 6 "altri numeri verdi suggeriti" (box correlato), 3 "Articoli utili" in coda
- Count status: **OK (19/10)** — over target
- Broken: **0** (tutti i 18 href verificati presenti in `link_pool.json` ✓)
- Weak anchor match: 2 (stimato con fingerprint ratio)
- Generic anchors: 1
- Link density: 19 / ~1000 parole body = ~1.9 link/100 parole → OK (range 1-3)

### Findings per-link

| # | Anchor | Target | Match fingerprint | Verdict | Action |
|---|---|---|---|---|---|
| 1 | "Voltura" | `/engie/voltura/` | 1.0 (voltura) | OK | — |
| 2 | "Subentro" | `/trasloco/subentro-contatore/` | 1.0 | OK | — |
| 3 | "contatore" | `/engie/aumento-potenza/` | 0.5 (match parziale: il link suggerisce "aumento potenza" ma anchor dice "contatore") | Medio | Anchor fuorviante: il contesto e "installazione di un nuovo contatore" ma il target parla di aumento potenza. Sostituire con link ad `/allacciamento-contatore/` (presente nel pool) o cambiare anchor a "aumento potenza del contatore" |
| 4 | "Disdetta" | `/engie/disdetta-contratto/` | 1.0 | OK | — |
| 5 | "Autolettura" | `/engie/autolettura/` | 1.0 | OK | — |
| 6 | "bollette stimate" | `/luce-gas/bolletta/morosita/` | 0.0 (morosita ≠ bollette stimate) | Medio | Anchor **deceptive**: linka a morosita ma parla di bollette stimate. Sostituire con link a pagina bolletta generale `/luce-gas/bolletta/luce/` o togliere il link |
| 7 | "Area Clienti Engie" | `/engie/area-clienti/` | 1.0 | OK | — |
| 8 | "App Engie" | `/engie/app/` | 1.0 | OK | — |
| 9 | "bolletta" | `/luce-gas/bolletta/luce/` | 1.0 | OK | — |
| 10 | "Contatti Italgas" | `/distributori/italgas/numero-verde-contatti-assistenza/` | 1.0 | OK | — |
| 11 | "Contatti Optima" | `/optima/servizio-clienti/` | 1.0 | OK | — |
| 12 | "Contatti Illumia" | `/illumia/numero-verde-contatti-assistenza/` | 1.0 | OK | — |
| 13 | "Contatti Egea" | `/egea/numero-verde-contatti-assistenza/` | 1.0 | OK | — |
| 14 | "Contatti Union Gas e Luce" | `/union-gas-e-luce/numero-verde/` | 1.0 | OK | — |
| 15 | "Contatti Vivigas Energia" | `/vivi-energia/numero-verde/` | 0.7 | OK | Nota: anchor dice "Vivigas Energia" ma URL e `/vivi-energia/`. Coerente con il pool (title = "Vivigas Energia"). |
| 16 | "Contatti Domestika" | `/domestika-energia/` | 1.0 | OK — ma e link **trasversale non di assistenza**: il target `/domestika-energia/` e la pagina fornitore generica, non una pagina numero verde | Basso | Valutare target piu specifico se esiste (nessun `/domestika-energia/numero-verde/` nel pool) |
| 17 | "Area clienti Engie non funziona" | `/engie/area-clienti/non-funziona/` | 1.0 | OK | — |
| 18 | "App Engie non funziona" | `/engie/app/non-funziona/` | 1.0 | OK | — |
| 19 | "Aumento potenza Engie" | `/engie/aumento-potenza/` | 1.0 | OK — ma duplica il target del link #3 | Basso | Target linkato 2 volte (#3 e #19). Ridondanza. Il #3 era gia sbagliato come anchor: ri-puntandolo corregge anche la ridondanza |

### Missed opportunities prioritarie (non obbligatorie — count >= 10)

Proposte di upgrade/aggiunta (target 5 minimi dal workflow):

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| M1 | "recensioni Engie" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/recensioni/ | 1.0 | H2 "Recensioni sul servizio clienti" — paragrafo intro, prima frase ("Di seguito trovi alcune opinioni dei clienti..."). Anchor naturale: "opinioni e **recensioni Engie** complete" |
| M2 | "offerte Engie" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/ | 1.0 | FAQ "Quanto costa 1 kW Engie?" — frase "Il costo della materia prima energia varia in base **all'offerta scelta**" → "all'offerta scelta (vedi tutte le **offerte Engie**)" |
| M3 | "PuntoFisso 12M" (esempio offerta fissa) | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/puntofisso-12m/ | 1.0 | FAQ prezzo — stessa frase: "alcune tariffe fisse di ENGIE, come **PuntoFisso 12M**, applicano prezzi indicativi..." |
| M4 | "codice POD" | https://www.papernest.it/luce-gas/contatore/luce/pod/ | 1.0 | Sezione "Reclamo Engie" — bullet "Codice alfanumerico POD (per luce) o PDR (per gas)" — linkare "codice alfanumerico POD" |
| M5 | "cambio fornitore luce e gas" | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 1.0 | Recensione "Giuseppe" — la frase "ho cambiato gestore per un'offerta più vantaggiosa" si presta ad anchor contestuale. Alternativa: aggiungere riga in H2 "Assistenza clienti luce e gas" con bullet "**Cambio fornitore** (con chiamata di supporto da Papernest)" |
| M6 | "Engie luce e gas: offerte e fornitore" | https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/ | 1.0 | Intro sotto H1 — prima frase ("Engie mette a disposizione...") → linkare la prima menzione "Engie" alla pagina hub fornitore |
| M7 | "trasloco utenze luce e gas" | https://www.papernest.it/luce-gas/trasloco/ | 1.0 | H2 "Assistenza clienti luce e gas" — bullet "Subentro: riattivazione di un contatore disattivato" ha gia link subentro; aggiungere nello stesso paragrafo trailing: "Per i traslochi completi leggi la guida al **trasloco utenze**" |

### Cannibalization flags
Nessun rischio rilevato. La pagina `/engie/` hub e la pagina `/engie/numero-verde-contatti-assistenza/` hanno intent diversi (fornitore vs contatti); la condivisione di "engie" + "contatti" in title e intenzionale e complementare.

### Pass 2 — non richiesto (count >= 10 + 2 Medi trovati al pass 1)

---

## 5. CTA Consistency

### Intent H1
- H1: "Numero Verde Engie Energia: Tutti i contatti dell'assistenza di Engie"
- Primary intent: **Informare** (contatti + assistenza Engie), secondario **Attivare** (CTA papernest)

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| 1 | "Chiama senza impegno" | btn/call header | Top | nessun numero visibile nell'estrazione |
| 2 | "Attiva gratis un'offerta in 5 minuti" | btn | Top header | nessun URL estratto (funnel interno) |
| 3 | "Hai bisogno di aiuto con Engie? Contatta i nostri esperti Papernest!" + orari "lun-ven 9-20, sab 9-17" | CTA box con orari | Early body (sotto intro) | nessun numero visibile |
| 4 | "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" | btn CTA finale | Bottom | nessun URL visibile |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Orari CTA sbagliati**: la CTA box dice "sab 9:00-17:00", il contact page live dice "sab 9:30-17:30" (consulenti) / "sab 9:30-17:30" (servizio clienti) | **Critico** | Aggiornare a "lun-ven 9:00-20:00 e sabato 9:30-17:30" (fascia consulenti Papernest) |
| C2 | CTA "Risparmia in bolletta! Attiva con Papernest le migliori offerte per te!" — "migliori" + "per te" e superlativo marketing su pagina che e **informativa** (numero verde Engie). Mismatch intent | Medio | Riformulare: "Confronta le offerte luce e gas con Papernest" (coerente con intent informativo → soft CTA) |
| C3 | CTA #1 "Chiama senza impegno" senza numero visibile e senza orari accanto | Medio | Mostrare numero Papernest e orari consulenti accanto al bottone |
| C4 | CTA #3 "Contatta i nostri esperti Papernest!" — punto esclamativo + tono marketing in contesto informativo | Basso | "Contatta i consulenti Papernest" (piatto, coerente con registro) |
| C5 | Claim "Annuncio: Papernest è partner diretto di Engie. 4,8/5 su Trustpilot" senza data del rating | Medio | Aggiungere data/snapshot del rating (es. "4,8/5 — aprile 2026") o link a profilo Trustpilot |
| C6 | CTA density: 4 CTA, tutte verso attivazione Papernest, zero CTA di supporto informativo (es. "scarica lista numeri in PDF" o "vai all'area clienti Engie") → over-sollecitazione commerciale su pagina informativa | Basso | Ridurre a 2 CTA commerciali e tenere la CTA box informativa "Contatta i consulenti Papernest" come unica CTA di contatto |

### Verdict: Misaligned ⚠ (per orari sbagliati + tono marketing)

### Pass 2 — non richiesto (gia 1 critico + 2 medi + 2 bassi al pass 1)

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico]** Correggere incoerenza interna sul numero **800.844.022**: in tabella "Altri numeri" e "condomini lun-ven 09-18", poche righe dopo nel paragrafo guasti e "caldaia H24 7gg/7". Uno dei due e errato — verificare su fonte Engie ufficiale e uniformare. Probabile fix: caldaie = `800.171.212` (gia presente), condomini = numero separato.
2. **[Critico]** Correggere **orari Papernest** nella CTA box: `sabato 9:00-17:00` → `9:30-17:30` (fascia consulenti come su `papernest.it/contact/`). Stesso errore riportato nella memoria storica (2026-04).
3. **[Medio]** Fixare 2 link interni con anchor deceptive: (a) anchor "contatore" → target aumento-potenza/ — riscrivere anchor o ri-puntare ad allacciamento-contatore; (b) anchor "bollette stimate" → target morosita/ — cambiare target a `/luce-gas/bolletta/luce/` (il tema "bollette stimate" non e "morosita").
4. **[Medio]** Aggiungere 5 link interni strategici mancanti (M1-M5 della sezione 4): recensioni Engie, offerte Engie, PuntoFisso 12M (in FAQ prezzo, come esempio concreto e per dare data), codice POD, cambio fornitore. Bonus SEO + riduce il rischio del prezzo "0,11 €/kWh" non datato (se linkato a offerta, la data si legge dalla offer page).
5. **[Medio]** Aggiungere **data esplicita** al claim "0,11 €/kWh" nella FAQ (es. "prezzi validi ad aprile 2026") e sistemare H2 mancante "Approfondimenti" sopra gli H3 finali "Area clienti Engie non funziona / App Engie / Aumento potenza" (ora sono H3 orfani senza H2).

---

*Report generato 2026-04-24 — skill page-checker v2, 5 pilastri. Pass 2 non applicato dove pass 1 ha gia prodotto finding.*
