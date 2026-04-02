# CLAUDE.md — papernest-blocks

2 Gutenberg block animati per temi WordPress Papernest. Animazioni GSAP + ScrollTrigger.

## Come funziona

`papernest-blocks.php` registra entrambi i blocchi e le dipendenze GSAP globali. Va incluso nel tema con `require_once` in `functions.php`.

### Pattern per block

Ogni block è una cartella con 4 file:
```
blocks/{block-name}/
  block.json    → attributi e metadata Gutenberg
  render.php    → markup HTML server-side
  style.scss    → stili (compilati dal tema)
  view.js       → animazioni GSAP client-side
```

## Block disponibili

### hero-animated
Hero section con animazione stagger lettere. Attributi: `eyebrow`, `titleLine1`, `titleLine2`, `titleLine2Accent`, `subtitle`, 2× CTA (text + URL).

### how-it-works
Card step (default: 3 step — indirizzo, scegli offerte, gestiamo noi). Attributo `steps` = array di `{number, icon, heading, text}`.

## Aggiungere un nuovo block

1. Creare cartella `blocks/{nome}/` con i 4 file
2. Registrare in `papernest-blocks.php` con `register_block_type()`
3. GSAP e ScrollTrigger sono già registrati globalmente — usare come dipendenza in `view.js`

## Dipendenze

- GSAP 3.x + ScrollTrigger (CDN, registrati in `papernest-blocks.php`)
- Google Fonts: `display=swap` su ogni `@font-face`
