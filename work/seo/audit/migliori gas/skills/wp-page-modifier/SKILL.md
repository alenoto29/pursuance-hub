---
name: wp-page-modifier
description: "Skill principale per modifiche strutturali HTML su pagina offerte-gas WP Papernest. Riceve istruzioni da Alessandro, usa offerte-luce come riferimento, produce HTML pronto per incolla su WP senza rompere nulla. Trigger: qualsiasi richiesta di modifica strutturale alla pagina gas."
---

# WP Page Modifier

Esegue modifiche strutturali alla pagina offerte-gas di WP Papernest, producendo HTML sicuro per il deploy in 2 blocchi (intro + testo).

## Intent
- Obiettivo: produrre HTML modificato che Alessandro incolla su WP e funziona al primo tentativo, zero iterazioni di fix
- Ottimizza per: sicurezza WP (nessuna rottura) > fedeltà allo stile luce > velocità di esecuzione
- Sacrifica: autonomia decisionale — ogni modifica viene da Alessandro, mai inferita o suggerita proattivamente
- Successo: Alessandro incolla l'output su WP, la pagina renderizza correttamente su desktop e mobile senza interventi manuali
- Fallimento: l'HTML incollato rompe il layout, i placeholder `$IT_*$` non funzionano, o serve editing manuale post-incolla

## Gotchas
- **Placeholder rotti**: `$IT_*$` e `$italy_*$` sono variabili WP dinamiche. Anche un singolo spazio aggiunto li rompe. Copiarli character-by-character.
- **Card desktop/mobile disallineate**: modificare solo la versione desktop e dimenticare la mobile e l'errore piu frequente. Ogni modifica = 2 blocchi.
- **Gas ≠ Luce**: quando copi pattern dalla pagina luce, cambiare TUTTE le unita (kWh→Smc, PUN→PSV, 270 kWh→80 Smc). Uno dimenticato rompe la credibilita.
- **Componenti ppn-* non standard**: `ppn-deal`, `ppn-cta`, `ppn-callout` hanno sintassi specifica WP. Non inventare attributi — usare solo quelli presenti nel codice esistente.

## Runtime Rules
1. **Leggere SEMPRE il codice gas attuale prima di modificare** — mai lavorare a memoria, il codice potrebbe essere cambiato
2. **Preservare tutti i placeholder** `$IT_*$`, `$italy_*$` — sono variabili dinamiche WP, toccarli = pagina rotta
3. **Mai toccare blocchi `KEEP AS-IS`** — sono componenti WP validati che non vanno alterati
4. **Ogni card offerta = desktop + mobile** — se modifichi una versione, modifica anche l'altra con le stesse info
5. **Output etichettato** — sempre indicare se il blocco va nel campo INTRO o TESTO di WP
6. **Adattare al contesto gas** — quando prendi da luce: Smc non kWh, PSV non PUN, 80 Smc non 270 kWh, "Solo Gas" non "Solo Luce"
7. **Commenti di tracciamento** — aggiungere `<!-- MODIFIED: descrizione breve -->` sopra ogni blocco modificato
8. **Nessun JS inline** — solo CSS (:has, :hover, media query) o componenti `ppn-*` nativi per interattività

## Test Prompt

### Test 1 — Aggiunta elemento da luce
Input: "Aggiungi il badge 'Aggiornato con dati GME e ARERA' nella intro gas, come quello di luce"
Output atteso: blocco HTML del badge con stile identico a luce (pill con dot viola, font 11px, border-radius 50px) ma con testo adattato al contesto gas. Etichettato INTRO. I placeholder `$IT_today_date$` preservati. Posizionato dopo `</ppn-intro>` e prima dei navigation buttons.

### Test 2 — Spostamento elemento interno
Input: "Sposta la expert review card dopo la sezione FAQ"
Output atteso: la review card (HTML + CSS completi) rimossa dalla posizione attuale e inserita dopo l'ultimo `</h3>` + `</p>` della sezione FAQ. Nessun attributo o stile alterato. Etichettato TESTO.

### Test 3 — Edge case: sostituzione pattern diverso
Input: "Cambia i button della nav in pill-button come luce"
Output atteso: i `<button>` inline con `onmouseover` sostituiti da `<a class="ppn-pill-button" href="#anchor">Label</a>`. Aggiunto il blocco `<style>` con la classe `.ppn-pill-button` e `.ppn-pill-button:hover`. Etichettato INTRO. Gli anchor href mantenuti identici.

## Input
- **Istruzione di Alessandro**: descrizione testuale della modifica strutturale da applicare
- **Codice gas attuale**: leggere da `work/audit/migliori gas/output/codice_intro.html` e/o `codice_testo.html`
- **Codice luce di riferimento**: fornito nella conversazione come HTML pulito (intro + testo separati)
- Se manca l'istruzione → chiedere ad Alessandro cosa vuole modificare e fermarsi
- Se il codice gas non è leggibile o i file non esistono → segnalare errore e fermarsi

## Workflow

### Step 1 — Capire l'istruzione
Leggere l'istruzione di Alessandro e classificare:
- **Tipo**: aggiunta (nuovo elemento), spostamento (riposizionare esistente), sostituzione (rimpiazzare pattern), rimozione (eliminare elemento)
- **Scope**: intro, testo, o entrambi
- **Dipendenza luce**: serve prendere spunto/codice da luce? Se sì, quale sezione?

### Step 2 — Leggere il codice
Leggere il file gas interessato (intro e/o testo). Se serve riferimento luce, localizzare il blocco corrispondente.

### Step 3 — Presentare piano
Mostrare ad Alessandro:
```
**Modifica**: [descrizione 1-2 righe]
**File**: intro / testo / entrambi
**Posizione**: [dopo/prima di quale elemento, con riferimento al commento HTML o H2/H3]
**Fonte luce**: [sì/no — se sì, quale blocco]
**Adattamenti gas**: [lista di cosa cambia rispetto a luce: testo, unità, placeholder]
**Rischio WP**: basso / medio / alto + motivazione
```

### Step 4 — Attendere approvazione
Non procedere senza OK esplicito di Alessandro. Se chiede modifiche al piano, aggiornare e ripresentare.

### Step 5 — Esecuzione
Produrre l'HTML modificato:
1. Copiare il blocco gas esistente come base (o il blocco luce se è un'aggiunta)
2. Applicare la modifica richiesta
3. Adattare al contesto gas (unità, placeholder, testo)
4. Aggiungere commento `<!-- MODIFIED: ... -->`
5. Verificare che desktop e mobile siano entrambi aggiornati (se card)

### Step 6 — Validazione interna
Prima di consegnare, check rapido:
- [ ] Tutti i tag HTML sono chiusi correttamente
- [ ] Tutti i placeholder `$IT_*$` e `$italy_*$` sono intatti
- [ ] Nessun blocco `KEEP AS-IS` è stato toccato
- [ ] Se card: sia desktop che mobile sono aggiornate
- [ ] Stili inline coerenti con design system Papernest
- [ ] Commento `<!-- MODIFIED -->` presente

### Step 7 — Passare a review
Invocare ppn-ux-reviewer e ppn-fe-validator sull'output. Se entrambi passano → consegnare. Se warning/errori → fixare e ri-validare.

### Step 8 — Consegna
Presentare ad Alessandro:
```
## Output: [INTRO / TESTO]

[HTML modificato]

**Cosa è cambiato**: [bullet list delle modifiche applicate]
**Dove incollare**: [campo intro / campo testo di WP]
```

## Output
- **HTML modificato**: blocco/i HTML pronti per copia-incolla su WP, etichettati INTRO o TESTO
- **Changelog**: bullet list di cosa è cambiato rispetto alla versione precedente
- **Warning**: eventuali note da ppn-ux-reviewer o ppn-fe-validator

## QA Gates
- [ ] L'HTML renderizza correttamente in un browser (tag chiusi, nesting valido)
- [ ] Tutti i placeholder `$IT_*$` presenti nel codice originale sono preservati nell'output
- [ ] Nessun blocco KEEP AS-IS è stato alterato
- [ ] Se la modifica riguarda card offerta: desktop E mobile sono entrambe aggiornate
- [ ] L'output è etichettato correttamente (INTRO / TESTO)
- [ ] L'output contiene solo la parte modificata + contesto sufficiente per il posizionamento, non l'intero file

---

*v0.1 — questa skill si stabilizza dopo 3-5 modifiche reali. Dopo ogni uso: cosa ha funzionato, cosa si è rotto, cosa era ambiguo. Aggiornare solo con evidenze.*
