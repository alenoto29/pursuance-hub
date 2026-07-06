---
name: component-inserter
description: "Inserisce componenti dalla libreria papernest.it in una pagina. Trigger: 'mettimi', 'inserisci componente', 'aggiungi componente', oppure qualsiasi display_name dalla libreria (es. 'Lista passaggi stilizzata con numeri', 'Tabella comparativa stilizzata', 'Box callout bordo viola', 'Lista top 3 offerte (ppn)', ecc.). Usare SEMPRE questa skill prima di rispondere a richieste di inserimento componenti."
model_tier: sonnet
---

# Component Inserter

Skill per inserire componenti dalla libreria `work/seo/components-library/` in pagine papernest.it. Usata da colleghi via Antigravity (repo clonato da GitHub).

## Intent

Input: richiesta in italiano con `display_name` del componente + contesto (brief sezione per Scenario A, HTML pagina per Scenario B).
Output: HTML pronto per WP + checklist review.

Obiettivo misurabile: collega incolla l'output direttamente in WordPress senza modifiche HTML.

## Gotchas

- **display_name case-insensitive**: "lista passaggi stilizzata con numeri" e "Lista passaggi stilizzata con numeri" matchano entrambi `steps-list-2`.
- **carried_styles obbligatori**: senza il blocco `<style>`, i componenti `type: raw` non si rendono. Non ometterli mai.
- **Niente fatti inventati**: testo riformulato SOLO da ciò che il collega ha fornito (brief sezione o HTML pagina). Zero informazioni esterne.
- **Link mai riscritti**: `href` del donor vanno tenuti + `<!-- SWAP LINK -->`. Non inventare URL.
- **[DA COMPILARE] per numeri sconosciuti**: mai inventare prezzi, giorni, percentuali assenti nel brief.
- **ppn shortcode**: per `type: ppn`, il markup è un tag custom (es. `<ppn-deals-list>`). Niente `<style>` block. Il plugin WP pensa ai CSS.
- **Scenario B = pagina intera**: il collega incolla una volta sola. Non restituire solo il frammento.

## Runtime Rules (max 8)

1. Leggi `skills/component-inserter/references/components-index.md` per trovare `id` dal `display_name`. Se nessun match esatto → mostra indice raggruppato per cluster e chiedi conferma PRIMA di produrre HTML.
2. Leggi `skills/component-inserter/skills/component-inserter/components/<id>/code.html` e `skills/component-inserter/components/<id>/meta.json`.
3. Markup di `code.html` = CONGELATO. Solo testo visibile, `href`, `id` anchor possono cambiare.
4. Testo visibile: riformula SOLO da brief sezione (Scenario A) o da contenuto già presente nella pagina (Scenario B). Zero fatti inventati.
5. `href` del donor: tieni invariato + aggiungi `<!-- SWAP LINK -->`. Sostituisci solo se il collega fornisce esplicitamente il nuovo URL.
6. Numeri assenti nel brief/pagina → `[DA COMPILARE]`, mai inventare.
7. `carried_styles` da `meta.json`: embed come blocco `<style>` prima del markup. Se `type: ppn` o lista vuota → nessun blocco style.
8. Anchor `id`: scansiona HTML target per id esistenti; se collisione → rinomina (`faq` → `faq-2`) e aggiorna `href="#faq"` interni al componente.

## Workflow

### Scenario A — pagina non esiste ancora

Il collega ha un outline/brief di pagina e vuole inserire un componente in una sezione.

1. Identifica `display_name` nel messaggio → cerca match in `skills/component-inserter/references/components-index.md`.
2. Se no match → mostra componenti raggruppati per cluster, chiedi quale.
3. Leggi `code.html` + `meta.json`.
4. Riformula testo visibile dal brief della sezione target (solo i fatti forniti).
5. Embed `carried_styles` se presenti.
6. Emetti: `[<style> block se necessario]` + `[markup componente adattato]` + `---` + `## Review`.

### Scenario B — pagina esiste, inserisci in posizione

Il collega incolla il Content HTML completo + specifica dove inserire.

1. Stessi step 1-3 di Scenario A.
2. Scansiona Content HTML per id esistenti (per dedup anchor).
3. Trova posizione (dopo H2/H3 specificato dal collega).
4. Inserisci componente (con `carried_styles` inline se `type: raw`) subito dopo la sezione indicata.
5. Riformula testo solo da contenuto già presente nella pagina.
6. Emetti: pagina intera modificata + `---` + `## Review`.

## Output Contract

```
[blocco <style> se type:raw con carried_styles]
[markup componente byte-identico a code.html, solo testo/href/id cambiati]

---

## Review

- **Componente inserito**: <display_name> (`<id>`)
- **Testo scritto**: <bullet per ogni testo modificato → fonte nel brief/pagina>
- **Link flaggati**: <lista href con <!-- SWAP LINK --> o "nessuno">
- **Anchor rinominati**: <lista rename o "nessuno">
- **[DA COMPILARE] presenti**: <lista o "nessuno">
```

## Test Prompt

> "Ho una pagina su allaccio A2A. Nella sezione 'Come si attiva il contatore': A2A richiede 4 step: richiesta online, verifica tecnica (5 giorni), appuntamento con tecnico, attivazione. Mettimi Lista passaggi stilizzata con numeri sotto questo H2."

Output atteso: `<style>` block con regole pn-step + `<ol class="pn-step-list">` con 4 `<li>` adattati al brief + `---` + Review con 4 bullet testo.

Edge case:
> "Mettimi Podio offerte esagonale nel brief." → nessun `<style>` block (type: ppn), solo shortcode + Review.
