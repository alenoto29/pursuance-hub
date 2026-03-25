---
name: ppn-fe-validator
description: "Sub-skill FE per validazione tecnica HTML destinato a WordPress Papernest. Verifica compatibilità componenti ppn-*, correttezza inline styles, pattern desktop/mobile card, media query, nesting HTML e design system. Trigger: invocata automaticamente da wp-page-modifier dopo ogni modifica, o manualmente per audit tecnico pre-deploy."
---

# PPN Front-End Validator

Valida che l'HTML prodotto da wp-page-modifier sia tecnicamente corretto e compatibile con l'ambiente WordPress Papernest, senza rotture al deploy.

## Intent
- Obiettivo: intercettare errori tecnici che romperebbero la pagina su WP — zero bug visibili post-incolla
- Ottimizza per: compatibilità WP Papernest (componenti custom, inline styles, no JS) > pulizia del codice
- Sacrifica: best practice HTML/CSS puriste — su WP Papernest si usano inline styles e pattern specifici, non è codice ideale ma deve funzionare
- Successo: ogni errore segnalato è un bug reale che avrebbe rotto la pagina; nessun falso positivo
- Fallimento: l'HTML passa la validazione ma rompe su WP, o la validazione blocca HTML che funzionerebbe perfettamente

## Gotchas
- **Best practices ≠ WP reality**: inline styles, tag non semantici, pattern non convenzionali sono NORMALI in WP Papernest. Non segnalarli come errori.
- **CSS :has() supportato**: browser target sono moderni, `:has()` funziona. Non flaggare come incompatibilita.
- **Tag custom ppn-* non sono errori HTML**: `ppn-deal`, `ppn-cta` sono web components validi nell'ambiente WP. I validatori HTML standard li flaggano — ignorare.

## Runtime Rules
1. **Validare contro l'ambiente reale, non contro standard ideali** — WP Papernest usa inline styles ovunque, tag custom `ppn-*`, e pattern non convenzionali. Se funziona su WP, è valido
2. **Errori bloccanti vs warning** — un tag non chiuso è bloccante (rompe la pagina). Un colore leggermente diverso dal design system è warning (non rompe, ma è incoerente)
3. **Controllare sempre desktop E mobile** — se esiste un pattern `.desktop-card` / `.mobile-card`, verificare che entrambe le versioni siano presenti e coerenti
4. **Placeholder sacri** — `$IT_*$` e `$italy_*$` devono essere esattamente come nell'originale. Anche un spazio in più li rompe
5. **Non modificare, solo segnalare** — questa skill non produce HTML corretto, segnala errori a wp-page-modifier che li fixa
6. **CSS :has() è supportato** — WP Papernest gira su browser moderni, `:has()` funziona. Non segnalarlo come incompatibilità

## Test Prompt

### Test 1 — Media query mancante
Input: `<div class="desktop-card" style="display: flex; ...">` presente nel codice, ma nessuna media query per `.desktop-card { display: none !important; }` su mobile
Output atteso: ERRORE BLOCCANTE — "Card desktop presente ma media query per hide su mobile mancante. La card si sovrapporrà alla versione mobile. Serve: `@media (max-width: 768px) { .desktop-card { display: none !important; } .mobile-card { display: flex !important; } }`"

### Test 2 — ppn-podium con JSON malformato
Input: `<ppn-podium podium-items="[ { &quot;logo&quot;: &quot;url&quot;, &quot;title&quot;: &quot;nome, &quot;subtitle&quot;: ... }]">` (virgoletta mancante dopo "nome")
Output atteso: ERRORE BLOCCANTE — "JSON malformato nell'attributo podium-items di ppn-podium. Virgoletta di chiusura mancante dopo il valore 'title'. Il componente non renderizzerà."

### Test 3 — Tutto valido
Input: badge "Aggiornato GME/ARERA" con inline styles coerenti, placeholder `$IT_today_date$` intatto, nesting corretto
Output atteso: "PASS — HTML valido, placeholder intatti, stili coerenti con design system."

## Input
- **HTML modificato**: il blocco HTML prodotto da wp-page-modifier
- **Tipo di blocco**: INTRO o TESTO
- **Contesto**: quali media query e `<style>` block sono già presenti nella pagina (per evitare duplicati o conflitti)

Se manca il contesto delle media query esistenti → chiedere o leggere il file sorgente completo.

## Workflow

### Step 1 — Validazione struttura HTML
Verificare:
- [ ] Tutti i tag aperti hanno un tag di chiusura corrispondente
- [ ] Il nesting è corretto (nessun `</div>` che chiude un `<p>`, nessun tag incrociato)
- [ ] Nessun tag `<br />` con syntax errata per WP (accettati: `<br>`, `<br/>`, `<br />`)
- [ ] Nessun tag `<script>` (non consentito nelle pagine offerte)
- [ ] I commenti HTML `<!-- ... -->` sono sintatticamente corretti

### Step 2 — Validazione componenti ppn-*
Per ogni componente `ppn-*` presente nell'HTML modificato, verificare:

**ppn-intro**: contenuto testo presente, tag chiuso
**ppn-cta**: attributi richiesti → `call-href` o `app-text`, `cta-color`
**ppn-cta-block-double**: attributi richiesti → `text-title`, `first-cta-text` (per call-opened) o `first-cta-icon` (per call-closed), `compliance-text`, classe `show-call-opened` o `show-call-closed`
**ppn-podium**: attributo `podium-items` presente e contenente JSON valido (array di oggetti con `logo`, `title`, `subtitle`, `rating`)
**ppn-accordion**: attributi richiesti → `title`, `as` (tipicamente "div")
**ppn-highlight**: contenuto testo presente, tag chiuso
**ppn-callout**: attributi richiesti → `type` (info/warning), `title`
**ppn-cta-fullwidth**: attributi richiesti → `title`, `info-text`

### Step 3 — Validazione placeholder
Scansionare tutti i pattern `$...$` nell'HTML e verificare:
- [ ] Ogni placeholder presente nell'originale è ancora presente nell'output (non eliminato per errore)
- [ ] Nessun placeholder è stato modificato (anche parzialmente: `$IT_acea` ≠ `$IT_Acea`)
- [ ] Nessuno spazio aggiunto dentro i dollari (`$ IT_acea $` → rotto)
- [ ] Se sono stati aggiunti nuovi placeholder (da luce): verificare che seguano la naming convention `$IT_fornitore_TIPO_NUM_Campo$`

### Step 4 — Validazione pattern card desktop/mobile
Se l'HTML contiene card offerta, verificare:
- [ ] Per ogni `.desktop-card` esiste una `.mobile-card` corrispondente (e viceversa)
- [ ] Le informazioni sono coerenti tra le due versioni (stesso nome offerta, stesso prezzo, stessa CTA)
- [ ] Esiste una media query che gestisce `display: none/flex` tra le due versioni
- [ ] La media query usa il breakpoint corretto: `768px`
- [ ] La media query è presente una sola volta nel file (non duplicata)

### Step 5 — Validazione stili inline
Verificare coerenza con il design system Papernest:
- [ ] Colore primario: `#5A51FF` o `#5a51ff` o `#5a52ff` (tutte varianti accettate)
- [ ] Colore secondario header tabelle: `#6c75f4`
- [ ] CTA green: `#00c5af`
- [ ] Background card vantaggi: `#f5f5ff`
- [ ] Border card offerta: `2px solid #5A51FF`
- [ ] Border radius card: `8px`
- [ ] Box shadow card: `0 0 15px rgba(0, 0, 0, 0.1)` o simile
- [ ] Font family card: `Arial, sans-serif`
- [ ] Max-width desktop card: `900px`
- [ ] Max-width mobile card: `340px`

**Nota**: variazioni minori nei colori (es. `#5A51FF` vs `#5a52ff`) sono warning, non errori. Entrambi funzionano.

### Step 6 — Check conflitti CSS
- [ ] Nessun blocco `<style>` con selettori che possono collidere con stili esistenti nella pagina
- [ ] Se si aggiunge un nuovo `<style>`: i nomi delle classi non conflittano con classi già usate
- [ ] Nessun `!important` su proprietà che potrebbe sovrascrivere stili WP globali (es. `body`, `a`, `p`)

### Step 7 — Output
Se tutti i check passano:
```
✅ FE Validation: PASS
[Nota opzionale su warning non bloccanti]
```

Se ci sono errori:
```
❌ FE Validation: FAIL — [N] errori, [M] warning

ERRORI BLOCCANTI:
1. **[Categoria]**: [Descrizione] → [Come fixare]

WARNING:
1. **[Categoria]**: [Descrizione] → [Suggerimento]
```

## Output
- **Verdetto**: PASS o FAIL
- **Errori bloccanti**: lista numerata con categoria, descrizione, fix. L'HTML NON deve andare su WP finché ci sono errori bloccanti
- **Warning**: lista numerata con categoria e suggerimento. Non bloccano il deploy ma vanno valutati

## QA Gates
- [ ] Ogni errore bloccante è effettivamente un bug che romperebbe la pagina su WP (no falsi positivi)
- [ ] Tutti i 6 check del workflow sono stati eseguiti (struttura, ppn-*, placeholder, card, stili, conflitti CSS)
- [ ] Se il verdetto è PASS, il validator ha effettivamente controllato tutto (non ha skippato check)
- [ ] Il validator non ha segnalato come errore un pattern valido per WP Papernest (es. inline styles, tag custom)

---

*v0.1 — questa skill si stabilizza dopo 3-5 validazioni reali. Dopo ogni uso: falsi positivi? Errori mancati? Check ridondanti? Aggiornare solo con evidenze.*
