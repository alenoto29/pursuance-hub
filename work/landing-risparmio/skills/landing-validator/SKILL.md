---
name: landing-validator
description: "Audita codice_testo.html per la landing check-up bollette. 9 check: WP compat, JS binding, Sheet integration, CSS radio gate, prezzi, canvas pie, CTA links, Sheet data quality, partner consistency. Attivare prima di ogni publish o dopo modifiche sostanziali."
---

# Landing Validator — Check-up Bollette

Skill di controllo e debug per la landing page. Trova problemi **prima** che diventino bug in produzione.

## Intent

- Obiettivo: individuare tutti i punti di rottura potenziali in `codice_testo.html`
- Successo: il report elenca ogni problema con severità, causa e fix proposto
- Fallimento: segnalare solo problemi superficiali senza diagnosi della causa radice

## Gotchas

- **WP strippa handler inline**: anche se il codice è corretto, WP può rimuovere `onclick`/`onchange`. Cerca SEMPRE questi pattern nell'HTML.
- **Il try/catch inghiotte errori silenziosamente**: se una funzione lancia eccezione, il `catch(e){}` la nasconde. I punti critici vanno controllati logicamente, non solo cercando `console.error`.
- **buildAccordion/buildQuizOffers injection**: la chiave del match è `.nm` textContent vs nome in Sheet. Un solo carattere di differenza (es. "Iren Luce Gas" vs "Iren") causa injection silenziosa fallita.
- **LANDING_DATA_URL vuota o sbagliata**: se la URL è `''` o non HTTPS, il fetch non parte. Controllare sempre.
- **Sheet JSON malformato**: se una cella del Sheet contiene HTML con virgolette non escaped, il JSON può essere invalido. Il fetch fallisce silenziosamente (va nel `.catch`).
- **Torta 3D e canvas**: il canvas disegna solo se `document.getElementById('tk-pie3d')` trova l'elemento. Se l'ID è cambiato o il canvas è inside un `display:none` al momento del draw, rimane vuoto.
- **Radio gate e `~` siblings**: il selettore CSS `~` funziona solo tra siblings diretti dello stesso parent. Qualsiasi restructuring dell'HTML che sposta un radio fuori dal suo container rompe la navigazione quiz.
- **`_quizDone` flag**: se `updateBars()` viene chiamata prima che `_landingData` sia caricato, usa il fallback random. Se chiamata dopo che il Sheet non risponde (timeout), stessa cosa. Verificare che il fetch abbia il timeout giusto.
- **Accordion `.nm` names**: dopo ogni modifica ai `<summary>`, ri-verificare che i nomi corrispondano ESATTAMENTE alle chiavi del Sheet tab "Offerte".
- **CSS `.tk` prefix**: le barre e altri componenti dentro `.ckq` devono avere un wrapper `<div class="tk">` per mantenere gli stili. Verificare dopo ogni spostamento di sezioni.

## Runtime Rules

1. Leggi `codice_testo.html` per intero prima di fare il report (in chunk da 150 righe)
2. Per ogni categoria di problemi, assegna severità: 🔴 Critico / 🟡 Medio / 🟢 Basso
3. Proponi il fix esatto (non generico) per ogni problema critico
4. Verifica le 9 categorie di check nell'ordine indicato nel Workflow
5. Se trovi un problema critico, segnalalo subito senza aspettare il report finale
6. Non modificare il file — solo analizzare e riportare
7. Per verificare l'integrità Sheet, leggi il JSON dall'endpoint se disponibile
8. Documenta i casi in cui non puoi verificare (es. WP runtime, fetch live)

## Test Prompt

### Test 1 — Post-modifica
Input: "Ho spostato il grafico barre dentro il quiz, verifica che non si sia rotto niente"
Comportamento atteso: controlla che `id="tk-bars"` sia unico, che il wrapper `.tk` sia presente, che `updateBars()` sia ancora collegata a `runCalc()`.

### Test 2 — Pre-publish
Input: "Sto per pubblicare su WP, esegui il validator"
Comportamento atteso: report completo su tutti e 9 i check, con lista prioritizzata di fix da fare prima del publish.

### Test 3 — Debug Sheet
Input: "Le offerte nell'accordion non si aggiornano dal Sheet"
Comportamento atteso: verifica LANDING_DATA_URL, verifica nomi `.nm` vs chiavi Sheet, verifica JSON endpoint, propone debug steps.

## Input

- `codice_testo.html` (sempre)
- URL endpoint Sheet (opzionale — per verificare che risponda JSON valido)
- Descrizione del sintomo (opzionale — per prioritizzare i check)

## Workflow

### Check 1 — WP Compatibility
- [ ] Zero `onclick`/`onchange`/`onfocus` inline nell'HTML
- [ ] Tutti i `<input type="radio/checkbox">` dentro wrapper `<div>` (non figli diretti del root)
- [ ] Zero classi CSS generiche senza prefisso (`.card`, `.btn`, `.box`)
- [ ] Zero `<link>` Google Fonts o CSS esterni
- [ ] Zero plugin-specific markup non supportato

### Check 2 — JS Binding Integrity
- [ ] Tutti gli ID referenziati in JS esistono nell'HTML: `ck-spesa`, `ck-forn`, `ck-reg`, `ck-gr`, `ck-calc-btn`, `tk-bars`, `tk-pie3d`, `ck-res-body`
- [ ] Tutti i `name` referenziati esistono: `ck-tipo`, `ck-casa`, `ck-pers`, `ck-uso`, `tk-dn`
- [ ] `runCalc()` ha DOPPIO listener: `click` su `#ck-calc-btn` + `change` su `#ck-gr`
- [ ] `updateBars()` chiamata SOLO da `runCalc()`, non da listener live
- [ ] `drawPie3dFull()` chiamata sia all'init che su click canvas e change radio `tk-dn`

### Check 3 — Sheet Integration
- [ ] `LANDING_DATA_URL` non è stringa vuota
- [ ] `buildAccordion()` inietta in `.acc-offers`, NON in `.acc-body`
- [ ] `buildQuizOffers()` inietta in `.ckq-off-luce`, `.ckq-off-gas`, `.ckq-off-both`
- [ ] Nomi nei `<div class="nm">` corrispondono ESATTAMENTE alle chiavi Sheet: "Enel Energia", "Iren", "Acea Energia", "Eni Plenitude", "A2A Energia", "Edison", "Sorgenia", "Illumia"
- [ ] Il fetch ha `.catch` con fallback (non crasha la pagina se Sheet è down)
- [ ] `offerte_db` array presente nella risposta JSON (se tab Offerte_DB esiste)
- [ ] `normalizeOffers()` chiamata prima di `buildAccordion()` nel fetch callback

### Check 4 — CSS Radio Gate
- [ ] `#tk-bars` appare UNA SOLA VOLTA nel DOM
- [ ] Il `#tk-bars` dentro `.ckq-sr` ha wrapper `<div class="tk">` per mantenere stili
- [ ] La sezione bars originale (vecchia) è stata rimossa
- [ ] Radio gate quiz: ogni radio è sibling dei div che controlla (stesso parent)
- [ ] Selettori `~` non usati tra elementi di parent diversi

### Check 5 — Prezzi e Stima
- [ ] Nessuna stima hardcoded nella landing principale (escluso fallback quiz)
- [ ] `updateBars()` usa formula `calcEstimate()`: prezzo_unitario x consumo + CCV_mensile x 12 quando `_landingData` disponibile
- [ ] Fallback random attivo solo se `_landingData === null`
- [ ] Formula per variabili usa `sf.var_luce`/`sf.var_gas` flag (non euristica `< 0.05`)
- [ ] Tutte le stime usano `_userKwh`/`_userSmc` (non default ISTAT dopo completamento quiz)

### Check 6 — Canvas Pie Chart
- [ ] `<canvas id="tk-pie3d">` esiste nell'HTML
- [ ] `drawPie3dFull()` chiamata una volta all'init (fuori da qualsiasi `if`)
- [ ] Il canvas non è dentro un elemento con `display:none` al page load
- [ ] Click handler canvas e change handler radio `tk-dn` sono registrati

### Check 7 — CTA e Link
- [ ] Nessun link papernest con `/offerte/` che porta a 404 (verifica pattern URL)
- [ ] `codice_intro.html` è ancora vuoto
- [ ] `<ppn-cta-block-double>` ha tutti gli attributi obbligatori
- [ ] Nessun link rotto o URL placeholder non sostituito

### Check 8 — Sheet Data Quality (se URL disponibile)
- [ ] Endpoint risponde con JSON valido (non HTML di errore)
- [ ] `config.PUN` e `config.PSV` sono numeri, non null
- [ ] `fornitori` array ha almeno 8 elementi
- [ ] Almeno 3 fornitori hanno `rec: true`
- [ ] Tab "Offerte" ha almeno qualche `accordion_html` non vuoto

### Check 9 — Partner Consistency
- [ ] `data-partner` attributes su `<details>` corrispondono al flag partner nel tab Fornitori
- [ ] I partner in Offerte_DB hanno righe corrispondenti in Fornitori
- [ ] `applyTipoFilter()` chiamata dopo `buildAccordion()`

## Output

Report strutturato con:
- **Riepilogo**: X critici / Y medi / Z bassi
- **Problemi critici**: descrizione, causa, fix esatto
- **Problemi medi**: descrizione + suggerimento
- **Problemi bassi**: lista compatta
- **Pronto per publish**: ✅ Sì / ❌ No (solo se zero critici)

## QA Gates

- [ ] Tutti e 9 i check completati
- [ ] Ogni problema critico ha fix specifico proposto
- [ ] Nessun problema di categoria WP compatibility rimasto aperto
- [ ] Sheet integration verificata
- [ ] Verdetto finale chiaro: publish OK o cosa fixare prima

---

v1.1 — Landing check-up bollette. Covers WP compat, JS binding, Sheet integration, CSS radio gate, prezzi, canvas pie, CTA links, Sheet data quality, partner consistency.
