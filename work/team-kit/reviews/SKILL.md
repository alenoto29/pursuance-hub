---
name: papernest-review-page-builder
description: Crea o adatta pagine recensioni Papernest per fornitori energia in HTML/Gutenberg replicando il template Octopus Energy, mantenendo struttura, design, cluster, comparatore, CTA e blocchi WordPress.
---

# Papernest Review Page Builder

Usa questa skill quando devi creare, rigenerare o adattare una pagina recensioni Papernest per un nuovo fornitore energia partendo dai template:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`

La missione e' replicare la struttura Octopus Energy con un altro fornitore, cambiando contenuti, dati, commenti, offerte, loghi e comparatore senza alterare il design.

## Principio Core

Mantieni il template originale come fonte di verita' per layout, proporzioni, classi CSS, responsive behavior e blocchi Gutenberg. Non ricostruire il template da zero: copia i template in output e modifica solo i punti necessari.

## Input Obbligatori

Prima di generare, verifica di avere:

- nome fornitore principale
- file Markdown con commenti divisi per cluster

Non richiedere come input logo e offerte: recuperali tu usando `references/loghi_fornitori_wordpress.md`, `references/provider-assets.md` e `references/offers-source-guidelines.md`.

Se mancano commenti per un cluster, fermati e chiedi integrazione o conferma per procedere con una sezione ridotta. Puoi proporre scoring, ranking e overall rating provvisori usando `references/scoring-method.md`.

## Reference Da Leggere

Leggi sempre:

1. `guardrails/review-page-guardrails.md`
2. `references/page-structure-spec.md`
3. `references/template-map.md`
4. `references/comments-input-format.md`
5. `references/scoring-method.md`
6. `references/offers-source-guidelines.md`

Leggi quando serve:

- `references/design-system.md` se tocchi CSS, colori, responsive o componenti visuali.
- `references/loghi_fornitori_wordpress.md` e `references/provider-assets.md` se servono loghi o competitor.
- `references/content-data-guidelines.md` se devi valutare fonti, competitor, commenti, link interni o offerte.
- `references/comment-popup-pattern.md` se inserisci, rigeneri o correggi commenti lunghi con `Scopri di più` e modal.

## Workflow

1. Valida input e crea una breve lista dei dati mancanti.
2. Copia i template in:
   - `output/intro.html`
   - `output/body.html`
3. Aggiorna l'intro:
   - nome e logo fornitore
   - overall rating, ranking e numero commenti
   - 5 cluster recensioni con anchor verso il body
   - accordion metodo punteggio
   - comparatore con 9 fornitori totali: principale + 8 competitor
   - JSON `#por-data` coerente con bottoni provider, score e categorie
   - descrizione breve solo desktop
   - CTA finali richieste
4. Aggiorna il body:
   - 5 H2 cluster nello stesso ordine del template
   - per ogni cluster: descrizione, H3 Analisi, H3 Commenti
   - nei commenti, mantieni il testo esatto della fonte e usa troncatura + modal per testi lunghi seguendo `references/comment-popup-pattern.md`
   - inserisci `$IT_NRJ0_simulatore_bolletta_fullwidth$` tra App/Bolletta/Digitale e Attivazione/Cambio fornitore
   - H2 finale offerte disponibili del fornitore
   - recupera e compila le offerte principali seguendo `references/offers-source-guidelines.md`
   - CTA doppia finale e `$IT_AI_disclaimer$`
5. Calcola o aggiorna score e barre usando `references/scoring-method.md`.
6. Verifica anchor, placeholder, loghi, JSON e responsive.
7. Se hai generato da dati non perfetti, scrivi `reports/input-validation.md` con limiti e assunzioni.

## Output

Consegna sempre:

- `output/intro.html`
- `output/body.html`

Consegna anche, quando rilevante:

- `reports/input-validation.md`
- `reports/source-log.md`

Non modificare i template canonici in `assets/templates/` salvo richiesta esplicita.

## QA Finale

Prima di concludere controlla:

- intro e body hanno gli stessi anchor cluster
- il comparatore permette fino a 4 competitor oltre al fornitore principale
- ci sono 9 provider totali nel comparatore
- ogni provider selezionabile ha dati nel JSON
- i colori barra sono coerenti con gli score
- ogni H2 cluster ha `Analisi` e `Commenti`
- ogni sezione commenti ha 4-5 card se il file input le fornisce
- nessun commento e' stato riassunto, parafrasato o corretto
- i commenti lunghi sono troncati in card e aprono una card piu' grande in sovraimpressione con testo integrale
- il popup commenti usa portal JS + fallback CSS, non hash `:target`, e non viene tagliato dal carosello mobile
- le CTA social rispettano la piattaforma di provenienza
- le macro CTA richieste sono presenti nel punto giusto
- non restano riferimenti Octopus non voluti
- non restano placeholder tecnici non previsti
