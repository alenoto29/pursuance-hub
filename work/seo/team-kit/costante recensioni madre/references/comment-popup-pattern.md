# Popup Commenti Lunghi

> Note for this skill: this is the original popup reference copied from the review-page body system. Do not copy its `.pn-body` CSS wholesale into the H2 review-summary block. Use it only to understand the fallback + JS portal logic; the provider-specific implementation already lives in `provider-review-summary-template.html` under `.ppn-{provider_slug}-review-brief`.

Usa questo pattern per ogni commento troncato con `Scopri di più`. Serve a evitare i bug WordPress/mobile in cui un modal `position: fixed` resta tagliato dentro il carosello `.pn-comments` o dentro una card con `overflow: hidden`.

## Regola Base

- Non usare hash URL, anchor `#...`, CSS `:target` o espansione inline della card.
- Non affidarti solo a un modal dentro `.pn-comments`: su mobile può essere tagliato da `overflow-x`, `overflow: hidden`, transform o wrapper del tema.
- Implementa sempre due livelli:
  - fallback CSS-only con `input[type=checkbox] + label`, utile se WordPress blocca lo script;
  - enhancement JS con portal globale: al click su `Scopri di più`, clona il modal e lo appende a `document.body`.
- Mantieni tutto scoped con classi `pn-*`; nessuna libreria esterna.

## Markup Card

Per ogni commento lungo, dentro `.pn-cbody`, usa questa struttura. `pn-css-comment-XX` deve essere un ID unico e stabile nella pagina.

```html
<input class="pn-modal-toggle" type="checkbox" id="pn-css-comment-01" aria-hidden="true">
<p class="pn-quote">Testo reale troncato senza parafrasi... <label class="pn-more" for="pn-css-comment-01" role="button" tabindex="0">Scopri di più</label></p>
<div class="pn-comment-modal" role="dialog" aria-modal="true" aria-label="Commento completo">
  <label class="pn-modal-backdrop" for="pn-css-comment-01" aria-label="Chiudi commento completo"></label>
  <article class="pn-comment pn-comment-expanded" role="document">
    <label class="pn-modal-close" for="pn-css-comment-01" role="button" tabindex="0" aria-label="Chiudi">&times;</label>
    <div class="pn-source youtube"><span>YouTube</span><span>@autore</span></div>
    <div class="pn-cbody">
      <p class="pn-quote pn-quote-full">Testo integrale del commento, escapato in HTML e non parafrasato.</p>
      <b>@autore</b>
      <a class="pn-link" href="https://example.com/commento" rel="noopener">Leggi commento</a>
    </div>
  </article>
</div>
```

Note:

- `label.pn-more` sostituisce il bottone perché il fallback CSS-only deve poter aprire il checkbox senza JS.
- Il testo integrale sta nel markup del modal, non in `data-*`, così non dipende da script per esistere.
- Conserva ritorni a capo come entità `&#10;` o testo multilinea e applica `white-space: pre-line` a `.pn-quote-full`.
- Usa CTA social coerenti: Reddit `Apri thread`, X `Vedi post`, YouTube `Leggi commento`, Facebook/altro `Vedi post originale`.

## CSS Da Includere

Aggiungi queste regole nello `<style>` principale del body, dopo le regole card/commenti. Mantieni i valori: sono stati tarati su desktop e mobile.

```css
.pn-body.pn-modal-portal {
  max-width: none;
  margin: 0;
  padding: 0
}

.pn-body .pn-comments-wrap:has(.pn-modal-toggle:checked),
.pn-body .pn-comments:has(.pn-modal-toggle:checked),
.pn-body .pn-comment:has(.pn-modal-toggle:checked) {
  overflow: visible
}

.pn-body .pn-more {
  display: inline;
  border: 0;
  padding: 0;
  background: transparent;
  color: var(--pn-pri-2);
  font: inherit;
  font-weight: 900;
  text-decoration: none;
  cursor: pointer
}

.pn-body .pn-more:hover,
.pn-body .pn-more:focus-visible {
  text-decoration: underline
}

.pn-body .pn-modal-toggle {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  opacity: 0;
  pointer-events: none
}

.pn-body .pn-comment-modal {
  position: fixed;
  inset: 0;
  z-index: 99999;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 18px;
  isolation: isolate
}

.pn-body .pn-modal-toggle:checked ~ .pn-comment-modal,
.pn-body .pn-comment-modal.pn-js-open {
  display: flex
}

.pn-body .pn-modal-backdrop {
  position: absolute;
  inset: 0;
  border: 0;
  padding: 0;
  background: rgba(22, 24, 33, .68);
  backdrop-filter: blur(2px);
  cursor: pointer
}

.pn-body .pn-comment-expanded {
  position: relative;
  z-index: 1;
  flex: 0 1 min(640px, calc(100vw - 36px));
  min-width: 0;
  max-width: min(640px, calc(100vw - 36px));
  max-height: min(78vh, 720px);
  overflow: auto;
  border-radius: 12px;
  box-shadow: 0 22px 64px rgba(22, 24, 33, .30)
}

.pn-body .pn-comment-expanded .pn-source {
  min-height: 42px;
  padding-right: 58px
}

.pn-body .pn-comment-expanded .pn-cbody {
  padding: 16px
}

.pn-body .pn-comment-expanded .pn-quote-full {
  font-size: .95rem;
  line-height: 1.55;
  white-space: pre-line
}

.pn-body .pn-modal-close {
  position: absolute;
  top: 4px;
  right: 8px;
  z-index: 2;
  width: 34px;
  height: 34px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(255, 255, 255, .62);
  border-radius: 8px;
  background: rgba(255, 255, 255, .18);
  color: #fff;
  font-size: 1.1rem;
  font-weight: 900;
  text-decoration: none;
  cursor: pointer
}

body.pn-review-modal-lock {
  overflow: hidden
}
```

Nel media query `@media (max-width:820px)` aggiungi:

```css
.pn-body .pn-comment-modal {
  align-items: center;
  justify-content: center;
  padding: 14px
}

.pn-body .pn-comment-expanded {
  flex-basis: min(360px, calc(100vw - 28px));
  min-width: 0;
  max-width: min(360px, calc(100vw - 28px));
  max-height: min(82vh, calc(100dvh - 28px))
}

.pn-body .pn-comment-expanded .pn-source {
  min-height: 40px;
  padding-right: 52px;
  font-size: .61rem
}

.pn-body .pn-modal-close {
  top: 4px;
  right: 8px;
  width: 32px;
  height: 32px;
  font-size: 1rem
}

.pn-body .pn-comment-expanded .pn-cbody {
  padding: 14px
}

.pn-body .pn-comment-expanded .pn-quote-full {
  font-size: .92rem;
  line-height: 1.5
}
```

Dettaglio grafico importante: su mobile la source bar è alta 40px e la `X` è 32px con `top: 4px`, quindi resta centrata verticalmente rispetto alle scritte.

## JS Portal

Inserisci questo script una sola volta, in un blocco Gutenberg Custom HTML dopo l'ultimo blocco commenti e prima delle offerte. Lo script è progressivo: se non parte, resta il fallback CSS-only.

```html
<!-- wp:html -->
<script>
  (function () {
    if (window.__pnReviewModalPortalReady) return;
    window.__pnReviewModalPortalReady = true;

    var activeTrigger = null;
    var activeToggle = null;
    var portal = null;

    function closest(el, selector) {
      while (el && el !== document) {
        if (el.matches && el.matches(selector)) return el;
        el = el.parentNode;
      }
      return null;
    }

    function ensurePortal() {
      if (portal) return portal;
      portal = document.createElement('div');
      portal.className = 'pn-body pn-modal-portal';
      portal.setAttribute('data-pn-modal-portal', '');
      document.body.appendChild(portal);
      return portal;
    }

    function closeModal() {
      if (portal) portal.innerHTML = '';
      document.body.classList.remove('pn-review-modal-lock');
      if (activeToggle) activeToggle.checked = false;
      if (activeTrigger && activeTrigger.focus) activeTrigger.focus();
      activeTrigger = null;
      activeToggle = null;
    }

    function openModal(trigger) {
      var id = trigger.getAttribute('for');
      var toggle = id ? document.getElementById(id) : null;
      var source = toggle ? toggle.parentNode.querySelector('.pn-comment-modal') : null;
      if (!source) return;

      var clone = source.cloneNode(true);
      clone.classList.add('pn-js-open');
      clone.setAttribute('aria-hidden', 'false');
      Array.prototype.forEach.call(clone.querySelectorAll('.pn-modal-backdrop, .pn-modal-close'), function (label) {
        label.removeAttribute('for');
        label.setAttribute('role', 'button');
        if (!label.hasAttribute('tabindex')) label.setAttribute('tabindex', '0');
      });

      activeTrigger = trigger;
      activeToggle = toggle;
      if (activeToggle) activeToggle.checked = false;

      ensurePortal().innerHTML = '';
      portal.appendChild(clone);
      document.body.classList.add('pn-review-modal-lock');

      var close = clone.querySelector('.pn-modal-close');
      if (close && close.focus) close.focus();
    }

    document.addEventListener('click', function (event) {
      var trigger = closest(event.target, '.pn-more[for^="pn-css-comment-"]');
      if (trigger) {
        event.preventDefault();
        openModal(trigger);
        return;
      }

      if (portal && portal.contains(event.target) && closest(event.target, '.pn-modal-backdrop, .pn-modal-close')) {
        event.preventDefault();
        closeModal();
      }
    });

    document.addEventListener('keydown', function (event) {
      var trigger = closest(event.target, '.pn-more[for^="pn-css-comment-"]');
      if (trigger && (event.key === 'Enter' || event.key === ' ')) {
        event.preventDefault();
        openModal(trigger);
        return;
      }

      if (portal && portal.firstChild && closest(event.target, '.pn-modal-backdrop, .pn-modal-close') && (event.key === 'Enter' || event.key === ' ')) {
        event.preventDefault();
        closeModal();
        return;
      }

      if (event.key === 'Escape') closeModal();
    });
  })();
</script>
<!-- /wp:html -->
```

## QA Specifica

Prima di consegnare:

- cerca `:target`, `pn-comments-close`, `id="pn-comment-full"`: non devono esserci;
- conta `class="pn-modal-toggle"`, `class="pn-more" for="pn-css-comment-` e `class="pn-comment-modal" role="dialog"`: devono coincidere;
- verifica che ogni `for="pn-css-comment-XX"` punti a un solo `id` esistente;
- verifica che esista una sola istanza di `window.__pnReviewModalPortalReady`;
- in browser mobile, cliccando `Scopri di più`, il modal aperto deve trovarsi in `[data-pn-modal-portal]` figlio diretto di `body`, non dentro `.pn-comments`;
- controlla che la card non esca dal viewport mobile: target 360px max width, `calc(100vw - 28px)`, max height `calc(100dvh - 28px)`;
- controlla la `X`: su mobile 32x32, `top: 4px`, `right: 8px`, centrata nella source bar da 40px.
