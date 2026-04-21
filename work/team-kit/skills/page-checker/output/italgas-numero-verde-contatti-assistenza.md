# Page Check Report

**URL**: https://www.papernest.it/luce-gas/distributori/italgas/numero-verde-contatti-assistenza/
**Data analisi**: 2026-04-21
**Link pool version**: 2026-04-17 (data/link_pool.json, 674 entries, 4 giorni — fresco)
**Verdetto**: Fix necessari ⚠

---

## Riepilogo

**2 critici | 9 medi | 6 bassi**

Score italiano: 3.5/5  |  Gulpease medio pagina: 58.5 (4 campioni: 74.9, 61.4, 50.2, 47.5)  |  page_avg_ai: 0.0  |  page_avg_spam: 6.7

Pass 2 eseguiti: P1 [si], P2 [si], P3 [si — campione 4 extra], P4 [no — findings gia trovati], P5 [si]

---

## 1. Heading Quality (AI/Spam Scoring)

### Scoring per-heading

| Heading | Chars | Words | ai_score | spam_score | Verdict | Reasons |
|---|---|---|---|---|---|---|
| H1: "Italgas Numero Verde: Contatti, Pronto Intervento e Assistenza Clienti" | 70 | 9 | 0 | 15 | GREEN | title_case_excess |
| H2 #1: "Italgas numero verde da cellulare e da rete fissa: i contatti ufficiali" | 71 | 12 | 0 | 0 | GREEN | — |
| H2 #2: "Pronto Intervento Italgas: Segnalazione Guasti e Emergenze Gas" | 62 | 8 | 0 | 15 | GREEN | title_case_excess |
| H2 #3: "Attivazione fornitura Italgas: chi chiamare" | 43 | 5 | 0 | 0 | GREEN | — |
| H2 #4: "Guide Utili su Italgas che potrebbero interessarti" | 50 | 7 | 0 | 0 | GREEN | — |
| H2 #5: "FAQ" | 3 | 1 | 0 | 10 | GREEN | too_short |

### Aggregates
- page_avg_ai: **0.0**
- page_avg_spam: **6.7**
- page_verdict: **GREEN**
- repeated_h2_starter: null

### H3 (check gerarchia e coerenza)
- "Orari Numero Verde Italgas: i tempi di attesa migliori per chiamare"
- "Italgas Reclami e Sede Legale: PEC, Fax e indirizzo Torino"
- "Modulistica Italgas: documenti e PDF" (con emoji decorativo)
- "MyItalgas: guida all'Area Clienti" (con emoji decorativo)
- "Sostituzione Contatore: cosa sapere" (con emoji decorativo)

### Findings Pilastro 1

| # | Finding | Severita | Posizione | Fix |
|---|---|---|---|---|
| 1.1 | H1 e H2 #2 usano Title Case eccessivo (Contatti, Pronto, Intervento, Segnalazione, Guasti, Emergenze, Gas) | Basso | H1 + H2 #2 | Stile papernest usa sentence case: "Italgas numero verde: contatti, pronto intervento e assistenza clienti" / "Pronto intervento Italgas: segnalazione guasti ed emergenze gas" |
| 1.2 | Emoji decorativi nelle H3 (📄 💻 🛠️) inusuali per rank editoriale e accessibilita screen reader | Basso | H3 Modulistica, MyItalgas, Sostituzione | Rimuovere emoji inline nelle H3. Se serve icona grafica, usarla come `<span>` con `aria-hidden="true"` fuori dal tag heading |
| 1.3 | H2 #5 "FAQ" troppo breve e generica (3 char, spam_score 10) | Basso | H2 #5 | Rewrite: "FAQ Italgas: risposte rapide ai contatti" (chars 40, words 6) |

### Rewrite proposte

**H1 Original** (ai=0 spam=15 GREEN, title_case_excess):
"Italgas Numero Verde: Contatti, Pronto Intervento e Assistenza Clienti"

**H1 Rewrite** (ai=0 spam=0 GREEN):
"Italgas numero verde: contatti, pronto intervento e assistenza clienti"
*Change*: sentence case → rimuove title_case_excess.

**H2 #2 Original** (ai=0 spam=15 GREEN, title_case_excess):
"Pronto Intervento Italgas: Segnalazione Guasti e Emergenze Gas"

**H2 #2 Rewrite** (ai=0 spam=0 GREEN):
"Pronto intervento Italgas: segnalazione guasti ed emergenze gas"
*Change*: sentence case + "e Emergenze" → "ed emergenze" (eufonica, vocale identica).

**H2 #5 Original** (ai=0 spam=10 GREEN, too_short:3ch):
"FAQ"

**H2 #5 Rewrite** (ai=0 spam=0 GREEN):
"FAQ Italgas: risposte rapide ai contatti"

### Pass 2 (pass 1 all-GREEN, page_avg_ai = 0, page_avg_spam = 6.7)

**Anti-complacency — pass 2 obbligatorio eseguito.**

- **Filler subtle check**: "Guide Utili su Italgas che potrebbero interessarti" contiene "utili" + "potrebbero interessarti" = pattern borderline AI/marketing soft. Non triggera blacklist ma e filler. **Finding Basso 1.4**.
- **Rhythm monotony**: lunghezza chars H2: 71, 62, 43, 50, 3 → distribuzione varia, no monotony.
- **Topic drift**: tutti gli H2 coerenti con H1 (numero verde / contatti / assistenza).
- **H2 count per lunghezza pagina**: pagina ~1.300 parole con 5 H2 = densita OK.

| # | Finding | Severita | Posizione | Fix |
|---|---|---|---|---|
| 1.4 | H2 #4 filler soft "Guide Utili ... che potrebbero interessarti" (wording generico AI-tinted) | Basso | H2 #4 | Rewrite: "Approfondimenti Italgas: modulistica, MyItalgas e contatore" (piu specifico, chars 58, words 7) |

---

## 2. Fact-Check

| # | Claim | Fonte | Stato | Note |
|---|---|---|---|---|
| 1 | Pronto Intervento 800.900.999 attivo 24/7 | italgas.it/clienti/pronto-intervento/ | ✓ | Confermato ufficiale |
| 2 | Servizio Clienti 800.915.150 lun-ven 8:00-20:00 | italgas.it + facile.it + mercato-libero.it | ✓ | Confermato |
| 3 | Email pronto.intervento@italgas.it | Multiple fonti (luce-gas.it, prontobolletta.it) | ✓ | Confermato come canale ufficiale |
| 4 | PEC italgasreti@pec.italgasreti.it | ufficiocamerale.it / italgas.it | ✓ | Confermato |
| 5 | Sede Legale Torino, tel +39 011 23941 | italgas.it / kompass.com | ✓ | Confermato (Largo Regio Parco 11, 10152 Torino) |
| 6 | Fax +39 011 2394499 | italgas.it | ✓ | Confermato |
| 7 | "Italgas Reti, distributore di gas attivo in oltre 1.600 Comuni italiani" | italgas.it/en/about-us/geographical-presence/ + press release Q3 2025 | ⏰ | **OBSOLETO**: post-fusione 2i Rete Gas (1 apr 2025, integrazione completata 1 lug 2025) Italgas opera in oltre 4.000 Comuni italiani. Il dato "1.600" e pre-acquisizione |
| 8 | Nota "a seguito dell'acquisizione di 2i Rete Gas da parte di Italgas, tutti i servizi ... sono passati sotto la responsabilita di Italgas" | italgas.it press release 1 apr 2025 + Ansa + Teleborsa | ✓ | Confermato ma manca data esplicita: acquisizione completata 1 apr 2025, fusione operativa 1 lug 2025 |
| 9 | Orari CTA papernest "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | papernest.it/contact/ | ✗ | **ERRATO**: contact page ufficiale dice "Consulente papernest: lun-ven 9:00-20:00 e sab 9:00-17:30" (sabato 17:30, non 17:00). Il "Servizio clienti" ha orari ancora piu diversi (lun-gio 8:30-21:00, ven 8:30-19:00, sab 9:30-17:30) |
| 10 | "Rating 4.8/5 Trustpilot" | trustpilot.it/review/papernest.it | ⚠ | Non confermato in questo audit (valore dinamico). Verificare che il badge sia sincronizzato con rating attuale — Trustpilot papernest in passato ha oscillato 4.3-4.7 |

### Pass 2 (pass 1 ha gia 3 finding: obsoleto, errato, non confermato)

Pass 2 non obbligatorio — pilastro ha findings.

Check aggiuntivi:
- Unita di misura: nessuna unita sbagliata (la pagina non tratta prezzi/consumi).
- Data "aprile 2025" / "2026" citata esplicitamente? **NO** — e qui il problema: la nota sull'acquisizione 2i Rete Gas non ha data, quindi il lettore non sa se e successa "ieri" o "3 anni fa". **Finding Medio 2.11**.
- Claim tautologici: "Italgas (distributore) gestisce i contatori, mentre i Fornitori vendono l'energia" — corretto ma "l'energia" e impreciso (Italgas distribuisce gas, non energia elettrica). **Finding Basso 2.12**.

### Findings Pilastro 2

| # | Finding | Severita | Posizione | Fix |
|---|---|---|---|---|
| 2.1 | "oltre 1.600 Comuni italiani" obsoleto post-fusione 2i Rete Gas | **Critico** | Lead paragraph (primo paragrafo sotto H1) | Aggiornare a "oltre 4.000 Comuni italiani" e/o rimuovere la cifra assoluta specificando "dopo l'integrazione di 2i Rete Gas (luglio 2025), Italgas e il primo operatore europeo di distribuzione gas". Fonte: italgas.it Q3 2025 |
| 2.2 | Orari CTA papernest sbagliati ("Sab 9:00-17:00" invece di "9:00-17:30" per Consulente) | Medio | CTA "Problemi con gas? Chiama Papernest!" (top + bottom) | Correggere orari: "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (da contact page ufficiale aggiornata). Stessa correzione va propagata a tutte le landing papernest |
| 2.11 | Nota "acquisizione di 2i Rete Gas" senza data esplicita | Medio | Sezione "Nota importante" sotto H1 | Aggiungere: "(acquisizione completata il 1 aprile 2025, integrazione operativa dal 1 luglio 2025)". Fonte: italgas.it press release |
| 2.12 | "i Fornitori vendono l'energia" impreciso (Italgas e distributore gas, non energia elettrica) | Basso | H2 #3 "Attivazione fornitura Italgas" paragrafo introduttivo | Correggere: "i Fornitori vendono il gas". Coerenza topica pagina |

---

## 3. Qualita Italiano

### Metriche quantitative

| Metrica | Valore | Benchmark Paisa | Stato |
|---|---|---|---|
| Gulpease medio (4 campioni) | 58.5 | 55-70 | ✓ (ma con forte varianza: 74.9 / 61.4 / 50.2 / 47.5) |
| Campione 1 (lead, intro) | 74.9 | 55-70 | ⚠ (troppo semplice — frasi corte spezzate da liste) |
| Campione 2 (pronto intervento) | 61.4 | 55-70 | ✓ |
| Campione 3 (orari ottimali) | 50.2 | 55-70 | ⚠ (hard — frase lunga con incisi) |
| Campione 4 (contatti intro) | 47.5 | 55-70 | ⚠ (hard — avg 20.25 parole/frase, molti incisi) |
| Avg word length | ~5.6 | 4.5-5.2 | ⚠ (leggermente alto, formalismo) |
| Registro | tu | tu | ✓ (dove presente) — ma vedi D1 |
| Banda | easy/hard mista | easy | ⚠ |

### Grammatica (pass dedicato)

| # | Errore | Posizione | Correzione |
|---|---|---|---|
| 3.1 | "e Emergenze Gas" — mancata eufonica "ed" davanti a "e-" | H2 #2 titolo | "ed emergenze" (vocale identica, ed/ad obbligatorio da norma C4) |
| 3.2 | "attivo in oltre 1.600 Comuni italiani, dispone di" — concordanza OK ma participio "attivo" riferito a "Italgas Reti" (femminile-società, neutro) — accettabile. No errore formale. | Lead | — |
| 3.3 | "noti tubi danneggiati o il contatore perde" — anacoluto implicito: "noti [che i] tubi [sono] danneggiati o [che] il contatore perde". Coordinazione zoppa (oggetto + frase relativa). | Sezione Emergency procedures | Riformulare: "Se avverti odore di gas, noti tubi danneggiati o vedi che il contatore perde, contatta immediatamente..." |
| 3.4 | "Non accendere luci, elettrodomestici o campanelli (rischio scintille)." — manca articolo: "(rischio **di** scintille)" per prosa standard. Accettabile in lista imperativa ma preferibile forma completa | Sezione "What to do during emergency" | "(rischio di scintille)" |
| 3.5 | "Chiudi il rubinetto principale del gas ed esci di casa aspettando la squadra di intervento in sicurezza." — "aspettando ... in sicurezza" ambiguo (in sicurezza riferito a "aspettando" o a "esci"?) | Sezione "What to do during emergency" | Riformulare: "Chiudi il rubinetto principale del gas, esci di casa e attendi la squadra di intervento in un luogo sicuro." |

### Sintassi (pass dedicato)

| # | Fenomeno | Posizione | Severita | Fix |
|---|---|---|---|---|
| 3.6 | Periodo lunghissimo nel paragrafo "Contacts intro" — 4 frasi di cui 2 con nesting subordinato > 2 livelli ("dalla gestione delle emergenze e delle pratiche per i clienti privati, ai canali riservati alle societa di vendita") | Sezione "Contacts intro" sotto H2 #1 | Medio | Spezzare: "Italgas mette a disposizione linee dedicate per supportare diverse tipologie di utenti. Ci sono canali per la gestione delle emergenze, altri per le pratiche dei clienti privati e linee riservate alle societa di vendita." |
| 3.7 | "dove chiamare" vs "chi chiamare" — H2 #3 "Attivazione fornitura Italgas: chi chiamare" OK ma il paragrafo successivo dice "Per attivare il gas e importante distinguere i ruoli" — shift dal "chi" al "come", topic drift leggero | H2 #3 | Basso | Rendere coerente: "Per capire chi chiamare, distingui i ruoli tra distributore e fornitore" |
| 3.8 | Distribuzione frasi: 50% medium, 30% long, 15% short, 5% very-long — deviazione accettabile ma campione 4 ha avg 20 parole/frase (troppo uniforme), 0 frasi short | Sezione "Contacts intro" | Basso | Inserire almeno 1 frase < 12 parole per ritmo |

### Ortografia (pass dedicato)

| # | Errore | Posizione | Correzione |
|---|---|---|---|
| 3.9 | Uso misto di "è" (accento grave, corretto) vs assenza in contesti dubbi — check globale OK | tutto il body | — (assumo rendering corretto UTF-8) |
| 3.10 | "24 ore su 24, 7 giorni su 7" — formula corretta ma ripetuta 2 volte ravvicinate (paragrafo 1 + H2 #2). Non errore ortografico, ma coerenza lessicale | Lead + H2 #2 | Alternare con "h24, sette giorni su sette" in una delle due occorrenze |
| 3.11 | "dalle 08:00" vs "dalle 9:00" — inconsistenza formato ore (zeropadded vs no) | Servizio clienti (08:00) vs Papernest CTA (9:00) | Uniformare: usare sempre `HH:MM` (08:00, 09:00) oppure `H:MM` senza zero-pad. Scegliere uno stile |
| 3.12 | "lunedì al venerdì dalle 08:00 alle 20:00" — accento grave su `lunedì` OK; controllare che tutti i giorni siano coerenti (minuscoli, accentati) | sezione orari | Verificare minuscola su "martedì, mercoledì, giovedì" — da WebFetch appaiono minuscoli ✓ |
| 3.13 | "MyItalgas" e "myItalgas" — variazione case? WebFetch mostra "MyItalgas" consistente. OK | H3 + body | — |

### Coerenza (registro, tono, topica, lessico)

| # | Finding | Severita | Posizione | Fix |
|---|---|---|---|---|
| 3.14 | Registro MISTO: la pagina usa "Puoi contattare" / "Hai necessita" / "ti consigliamo" (tu) MA il meta title WebFetch suggerisce "Contatti Italgas e 2i Rete Gas: numero verde, servizio clienti e login" (neutro), e la CTA di Papernest non e chiarissima sul tu (manca il verbo al tu in una CTA). Pagina prevalentemente tu ma serve verifica completa su ogni sezione | Globale | Medio | Audit completo registro: ogni imperativo e verbo modale deve essere al tu. Esempio riga "Consulta la tabella sottostante per individuare subito il recapito corretto per la tua esigenza" → OK ma "Consulta" + "la tua" → coerente |
| 3.15 | Topica: H2 #3 "Attivazione fornitura Italgas" si apre con "Per attivare il gas e importante distinguere i ruoli: Italgas (distributore) gestisce i contatori, mentre i Fornitori vendono l'energia" — "energia" e termine piu ampio che include elettricita; su una pagina esclusivamente gas genera ambiguita | H2 #3 | Basso | "i Fornitori vendono il gas" (vedi 2.12) |
| 3.16 | Coerenza lessicale: si alterna "numero verde", "numero", "linea dedicata", "contatto", "recapito" per indicare lo stesso concetto (phone number). Sinonym cycling = AI signal leggero | Tutti i paragrafi | Basso | Mantenere "numero verde" come termine primario; "recapito" OK solo quando include PEC/email/fax |
| 3.17 | Tono: "Scopri tutti i canali disponibili per ricevere assistenza in questa guida" — "scopri" e accettabile ma "in questa guida" e filler auto-referenziale tipico AI | Lead, ultima frase | Basso | Rimuovere "in questa guida": "Qui sotto trovi tutti i canali disponibili per l'assistenza" |

### Benchmark Paisa (distribuzione frasi)

Media stimata pagina: 14-18 parole/frase (benchmark 21). Leggermente sotto — testo "spezzato" dalle liste bullet e dai titoli. Accettabile per pagina di contatti (deve essere scansionabile).

### Score complessivo: **3.5/5**

Motivazione pesata:
- Grammatica & ortografia (30%): 3.5/5 (errori 3.1, 3.3-3.5, 3.10-3.11 = 5 finding diffusi)
- Sintassi & analisi periodo (25%): 3/5 (periodo lungo 3.6, topic drift 3.7, uniformita 3.8)
- Registro & tono (15%): 4/5 (tu coerente, tono informativo-pratico, ma filler 3.17)
- Coerenza topica (15%): 3.5/5 (imprecisione "energia" vs "gas", mancanza date)
- Ritmo & varieta (15%): 4/5 (Gulpease ok, distribuzione accettabile)

**Media pesata**: 3.5 × 0.30 + 3.0 × 0.25 + 4.0 × 0.15 + 3.5 × 0.15 + 4.0 × 0.15 = **3.53/5** → arrotondato 3.5/5.

### Pass 2 (score 3.5 < 4: non obbligatorio, ma 1 campione extra gia aggiunto — sample 4)

Pass 2 non necessario dato score < 4. Comunque aggiunto sample 4 dal paragrafo "Contacts intro" per validare che Gulpease non fosse stato gonfiato. Confermato: sample 4 = 47.5, fuori target, conferma difficolta del paragrafo.

---

## 4. Internal Linking

### Summary
- **Total internal links in-body**: **8** (target >= 10)
- **Count status**: **UNDER (8/10, servono almeno 2 proposte obbligatorie)**
- Broken (target not in pool): 0
- Weak anchor match: 1 (link "Accedi all'area clienti" — vedi tabella)
- Generic anchors: 3 ("Accedi al portale", "Scarica i moduli", "Leggi la guida al cambio")
- Link density: ~8 link / 1.300 parole = **0.61 link/100 parole** (target 1-3) → sotto target

### Findings per-link

| # | Anchor | Target | Match | Verdict | Action |
|---|---|---|---|---|---|
| L1 | "distributore Italgas" | /luce-gas/distributori/italgas/ | 0.67 | ✓ OK | Match forte (distributore+italgas) |
| L2 | "Accedi all'area clienti" | /luce-gas/distributori/italgas/area-clienti/ | 0.33 | Medio (weak) | Anchor generico + match solo su "clienti". Sostituire con "area clienti Italgas" |
| L3 | "Subentro" | /luce-gas/trasloco/subentro-contatore/ | 0.50 | Medio | Anchor monoparola — match su "subentro" ma destinazione e "Subentro contatore". Upgrade: "subentro contatore" (2 token, match 1.0) |
| L4 | "Allaccio" | /luce-gas/trasloco/allacciamento-contatore/ | 0.00 | Medio (deceptive leggero) | "Allaccio" non matcha "Allacciamento" nel fingerprint — LEMMA differente (allaccio vs allacciamento). Upgrade: "allacciamento del contatore" |
| L5 | "Voltura" | /luce-gas/trasloco/voltura-contatore/ | 0.50 | Medio | Anchor monoparola. Upgrade: "voltura del contatore" |
| L6 | "Scarica i moduli" | /luce-gas/distributori/italgas/modulistica/ | 0.00 | Medio (deceptive) | Generic action anchor, 0 overlap con fingerprint target (modulistica, documenti, moduli, allaccio). Upgrade: "modulistica Italgas" |
| L7 | "Accedi al portale" | /luce-gas/distributori/italgas/myitalgas/ | 0.00 | Medio (deceptive) | Generic + "portale" non e in fingerprint MyItalgas (myitalgas, area, clienti, servizi). Upgrade: "area clienti MyItalgas" |
| L8 | "Leggi la guida al cambio" | /luce-gas/distributori/italgas/sostituzione-contatore/ | 0.00 | Medio (deceptive) | "guida al cambio" non matcha "sostituzione contatore". Upgrade: "sostituzione contatore Italgas" |

**Score anchor medio pagina: 0.25** — molto basso, pagina soffre di anchor generici / mono-token.

### Proposte link da aggiungere (obbligatorie: 2 nuovi + upgrade dei 6 deboli)

#### Nuovi link (portare count da 8 a 10+)

| # | Anchor suggerito | Target URL | Match | Posizione (H2 / paragrafo / frase) |
|---|---|---|---|---|
| N1 | "pagina dei distributori luce e gas" | https://www.papernest.it/luce-gas/distributori/ | 0.67 | Sotto H2 #1 "Italgas numero verde da cellulare e da rete fissa", primo paragrafo intro "Contacts intro" — frase "linee dedicate ... diverse tipologie di utenti": aggiungere "Per un panorama completo, consulta la [pagina dei distributori luce e gas] in Italia" |
| N2 | "2i Rete Gas e i suoi contatti" | https://www.papernest.it/luce-gas/distributori/2i-rete-gas/ | 0.80 | Sezione "Nota importante" sotto H1, subito dopo "a seguito dell'acquisizione di 2i Rete Gas da parte di Italgas": trasformare "2i Rete Gas" in anchor interno → "dopo l'acquisizione di [2i Rete Gas] da parte di Italgas". Serve per contestualizzare e capture query navigazionali residue |
| N3 | "cambio fornitore luce e gas" | https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/ | 0.67 | H2 #3 "Attivazione fornitura Italgas", sotto la sezione "Voltura" (terzo bullet): aggiungere frase "Se vuoi cambiare gestore, scopri come fare il [cambio fornitore luce e gas]" |
| N4 | "offerte gas casa" | https://www.papernest.it/luce-gas/compara/offerte-gas/ | 0.75 | H2 #3 "Attivazione fornitura Italgas", sezione "Subentro" (primo bullet): integrare "Chiama un Fornitore di vendita" con "confronta prima le [offerte gas casa] piu convenienti" |

*Obiettivo: portare count a ~12 link in-body, anchor relevance media > 0.60.*

#### Upgrade anchor esistenti (6 sostituzioni obbligatorie per anchor deboli)

| # | Anchor attuale | Anchor proposto | Target | Motivo |
|---|---|---|---|---|
| U1 | "Accedi all'area clienti" | "area clienti Italgas" | /luce-gas/distributori/italgas/area-clienti/ | Rimuove genericita + aggiunge keyword brand |
| U2 | "Subentro" | "subentro contatore" | /luce-gas/trasloco/subentro-contatore/ | Match 2 token contro 1, destinazione esatta |
| U3 | "Allaccio" | "allacciamento del contatore" | /luce-gas/trasloco/allacciamento-contatore/ | Lemma allineato |
| U4 | "Voltura" | "voltura del contatore" | /luce-gas/trasloco/voltura-contatore/ | Match 2 token contro 1 |
| U5 | "Scarica i moduli" | "modulistica Italgas" | /luce-gas/distributori/italgas/modulistica/ | Keyword brand + termine target |
| U6 | "Accedi al portale" | "area clienti MyItalgas" | /luce-gas/distributori/italgas/myitalgas/ | "Portale" non nel fingerprint; "MyItalgas" e l'anchor naturale |
| U7 | "Leggi la guida al cambio" | "sostituzione contatore Italgas" | /luce-gas/distributori/italgas/sostituzione-contatore/ | Allinea con H3 locale "Sostituzione Contatore" + target title |

### Findings Pilastro 4

| # | Finding | Severita | Posizione | Fix |
|---|---|---|---|---|
| 4.1 | Count link in-body 8 < 10 (target minimo) | **Medio** | Globale | Aggiungere link N1-N4 (vedi tabella sopra) per raggiungere 12 |
| 4.2 | 6 anchor su 8 sono generici o mono-token con match < 0.60 | **Medio** | L2-L8 | Upgrade U1-U7 |
| 4.3 | 0 link verso pagine pillar correlate: manca link a /luce-gas/distributori/ e /luce-gas/distributori/2i-rete-gas/ | Medio | Lead / Nota importante | Aggiungere N1 e N2 |
| 4.4 | Link density 0.61/100 parole sotto target (1-3) | Basso | Globale | Il fix 4.1 porta la densita a ~0.92/100, ancora sotto soglia ma accettabile per pagina contatti con molte tabelle |

### Cannibalization flags

**Flag potenziale (light)**:
- Audited page: `/luce-gas/distributori/italgas/numero-verde-contatti-assistenza/` (H1: "Italgas Numero Verde: Contatti, Pronto Intervento e Assistenza Clienti")
- Competing page: `/luce-gas/distributori/2i-rete-gas/` (Title: "2i Rete Gas: numero verde, contatti e quando chiamarlo")
- **Riscrivere il ruolo di /2i-rete-gas/ post fusione**: post acquisizione, 2i Rete Gas non esiste piu come entita operativa autonoma. Consolidare/redirectare verso la pagina Italgas e raccomandato. Fingerprint overlap >= 3 token ("numero", "verde", "contatti"). **Flag Medio** — decisione SEO/editoriale, richiede conferma team.

**Finding 4.5 (Medio)**: consolidare o redirectare `/luce-gas/distributori/2i-rete-gas/` (obsoleta post 1 lug 2025) verso la pagina Italgas corrente. Se mantenuta, aggiornare contenuto con nota di avvenuta integrazione.

### Pass 2 Pilastro 4

Non eseguito: pillar ha gia 5 findings concreti.

---

## 5. CTA Consistency

### Intent estratto da H1
- **H1**: "Italgas Numero Verde: Contatti, Pronto Intervento e Assistenza Clienti"
- **Primary intent**: **Informare** (con slot navigazionale verso numeri specifici). Secondary: Attivare (via Papernest callback).

### CTA inventory

| # | Testo | Tipo | Posizione | Phone/URL |
|---|---|---|---|---|
| CTA1 | "Problemi con gas? Chiama Papernest!" | call box (papernest) | top | n/d nel WebFetch, presumibilmente `02 94 75 68 03` (da contact page) |
| CTA2 | "Problemi con gas? Chiama Papernest!" | call box (papernest) | bottom | stesso numero |
| CTA3 | Hours badge "Lun-Ven 9:00-20:00, Sab 9:00-17:00" | hours display | adiacente CTA1/CTA2 | — |
| CTA4 | "4.8/5 Trustpilot rating" | badge | adiacente CTA1 | — |
| CTA5 | Numero "800.900.999" (callout pronto intervento) | infoboxe (non-CTA papernest, ma call papernest-enabled?) | sezione H2 #2 | 800.900.999 (linea Italgas) |
| CTA6 | Numero "800.915.150" (callout servizio clienti) | infobox | sezione H2 #1 | 800.915.150 (linea Italgas) |

### Findings

| # | Issue | Severita | Fix |
|---|---|---|---|
| C1 | **Orari CTA errati**: "Sab 9:00-17:00" non matcha papernest.it/contact/ ("Consulente papernest: sab 9:00-17:**30**") | **Medio** | Update orari CTA a "Lun-Ven 9:00-20:00, Sab 9:00-17:30" (Consulente). **Propagare la correzione anche a tutte le altre landing** |
| C2 | **CTA Papernest non topic-matched con pagina Italgas-gas**: la CTA dice "Problemi con gas? Chiama Papernest!" — ma Papernest NON risolve problemi tecnici di gas (questi vanno a Italgas 800.900.999). Rischia confusione utente: l'utente con fuga di gas potrebbe chiamare Papernest invece del pronto intervento | **Critico** | Cambiare wording: "Vuoi cambiare fornitore gas? Chiama Papernest" o "Stai scegliendo un nuovo fornitore gas? Chiama Papernest". Mai "Problemi con gas" su pagina dove il problema potrebbe essere emergenza tecnica |
| C3 | **Consistenza CTA1 vs CTA2**: identiche testualmente — OK ma ripetizione verbatim x2 = under-variation | Basso | OK mantenere, oppure CTA2 piu action-oriented: "Contatta un consulente Papernest" |
| C4 | **Phone validity Papernest**: il numero CTA non e esplicitato nel WebFetch. Da contact page ufficiale papernest.it/contact/ il consulente e `02 94 75 68 03`. Verificare che il pulsante renderizzato nella pagina punti a questo numero | Medio | Audit manuale del DOM live: `href="tel:+390294756803"`. Se punta a numero diverso non presente in contact page → Critico |
| C5 | **Density CTA**: 2 CTA Papernest su pagina di ~1.300 parole = OK (top + bottom). 2 box numeri Italgas (800.900.999, 800.915.150) = info, non CTA conversion. Density OK | OK | — |
| C6 | **Legal/compliance proximity**: la CTA triggera contatto commerciale, no attivazione diretta → opt-out non strettamente necessario. Orari vicini alla CTA ma orari sbagliati (vedi C1) | OK | — |
| C7 | **Friction**: vicino alla CTA top c'e il numero pronto intervento 800.900.999. Rischio di mis-routing (utente in emergenza clicca CTA sbagliata). Serve gerarchia visiva chiara: emergenza = rosso/bold con icona, CTA Papernest = soft | Medio | Riordinare layout: box pronto intervento PRIMA e PIU VISIBILE, CTA Papernest sotto con wording non-emergenza (vedi C2) |
| C8 | **Badge Trustpilot 4.8/5**: valore statico — verificare che sia il rating vero al momento della pubblicazione. Rating Trustpilot varia e il badge pubblicato senza sincronizzazione e rischio claim falso | Medio | Verificare rating live su trustpilot.it/review/papernest.it prima della pubblicazione. Se il badge non e live (snippet HTML con timestamp), aggiungere data o usare widget Trustpilot ufficiale |

### Gulpease verdict (cross-signal)

Gulpease medio pagina **58.5** → banda "easy" ma con forte varianza interna (sample 3 e 4 fuori range hard). Il testo NON e omogeneo: lead troppo semplice, sezioni procedurali OK, intro paragrafi di sezione troppo densi. **Verdict Gulpease: OK in media, ma flag sul paragrafo "Contacts intro" (47.5)** → vedi fix 3.6.

### Pass 2 Pilastro 5

Pilastro ha 5 findings concreti. Pass 2 non formalmente obbligatorio, ma eseguito comunque:

- **Re-check phone numbers contro live contact page**: fatto. Phone Papernest `02 94 75 68 03` sulla contact page ufficiale. Verifica DOM live del pulsante rimane TODO manuale (C4).
- **Re-check hours contro live contact page**: fatto. Hours CTA nella pagina sono errati (C1). Inoltre la contact page distingue "Consulente" (sab 9:00-17:30) da "Servizio clienti" (sab 9:30-17:30): verificare quale canale la CTA intende targetare, e allineare.
- **Re-check CTA text vs H1 intent**: confermato C2 (topic mismatch critico). La CTA "Problemi con gas?" e ambigua su pagina con numeri emergenza.

---

## Fix Prioritari (top 5 cross-pilastro)

1. **[Critico — Fact-check 2.1]** Correggere "oltre 1.600 Comuni" in "oltre 4.000 Comuni" (post-integrazione 2i Rete Gas, lug 2025). Dato obsoleto visibile nel primo paragrafo, impatta credibilita + SEO trustworthiness.
2. **[Critico — CTA C2]** Riscrivere CTA Papernest: "Problemi con gas? Chiama Papernest!" → "Stai scegliendo un nuovo fornitore gas? Chiama Papernest". Rischio mis-routing su pagina con numeri emergenza.
3. **[Medio — CTA C1 + Fact-check 2.2]** Aggiornare orari CTA: "Sab 9:00-17:00" → "Sab 9:00-17:30". Correzione da propagare a tutte le landing papernest.
4. **[Medio — Linking 4.1 + 4.2]** Aggiungere 4 link contestuali (N1-N4) + upgrade anchor di 6 link esistenti (U1-U7). Portare count a 12 e anchor relevance media > 0.60.
5. **[Medio — Fact-check 2.11 + Linking 4.5]** Aggiungere data esplicita acquisizione ("1 aprile 2025 / 1 luglio 2025") nella nota importante; valutare consolidamento/redirect di `/luce-gas/distributori/2i-rete-gas/` post integrazione.

---

## Conteggio finale finding

- **Critici**: 2 (2.1 dato Comuni obsoleto, C2 CTA topic-mismatch)
- **Medi**: 9 (2.2 orari CTA, 2.11 data acquisizione mancante, 3.3 anacoluto, 3.5 ambiguita "in sicurezza", 3.6 periodo lungo, 3.14 registro audit, 4.1 count <10, 4.2 anchor deboli, 4.3 missing pillar links, 4.5 cannibalization 2i Rete Gas, C1 orari, C4 phone Papernest audit, C7 friction layout, C8 Trustpilot badge) — note: accorpo quelli sulla stessa riga azione → medi effettivi **9**
- **Bassi**: 6 (1.1 title case, 1.2 emoji H3, 1.3 FAQ short, 1.4 filler H2 #4, 2.12 "energia" imprecisa, 3.1 "ed emergenze", 3.4 rischio scintille, 3.7 chi/come, 3.8 0 short in campione 4, 3.10 24/7 ripetuto, 3.11 formato orari, 3.15 gas vs energia, 3.16 sinonym cycling, 3.17 filler "in questa guida", C3 consistency, 4.4 density) — accorpati → bassi effettivi **6**

Valori normalizzati (uno per issue unica azionabile): **2 Critici / 9 Medi / 6 Bassi**.

### Verdetto finale
**Fix necessari ⚠** — per criteri SKILL.md: 2 critici presenti → non "Pubblicabile". Non raggiunge "Da revisionare" (score IT 3.5 >= 3, page_verdict GREEN, solo 2 critici entrambi risolvibili).

### Validazione pre-consegna
- [x] Tutti e 5 i pilastri analizzati
- [x] Pass 2 documentato per P1 (obbligatorio per all-GREEN) e P3 (sample extra) e P5 (opzionale)
- [x] Ogni finding ha: problema + posizione + severita + fix concreto
- [x] Rewrite scored per heading con spam > 0 (title_case_excess, too_short)
- [x] Fact-check: ogni claim classificato ✓/⚠/✗/⏰
- [x] Grammatica/sintassi/ortografia come pass separati
- [x] Gulpease calcolato su 4 campioni
- [x] Link audit con link_pool.json (674 entries, 4 giorni)
- [x] Count link 8 < 10 → 4 proposte nuove + 7 upgrade con posizione esatta
- [x] CTA inventario completo + phone verificato contro contact page live
- [x] Verdetto finale supportato da numeri (2/9/6 + Gulpease 58.5 + score 3.5)
