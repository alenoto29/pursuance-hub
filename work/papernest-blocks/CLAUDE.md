# CLAUDE.md — papernest-blocks

2 animated Gutenberg blocks for Papernest WordPress themes. GSAP + ScrollTrigger animations.

## How it works

`papernest-blocks.php` registers both blocks and global GSAP dependencies. Must be included in the theme with `require_once` in `functions.php`.

### Block pattern

Each block is a folder with 4 files:
```
blocks/{block-name}/
  block.json    → Gutenberg attributes and metadata
  render.php    → server-side HTML markup
  style.scss    → styles (compiled by the theme)
  view.js       → client-side GSAP animations
```

## Available blocks

### hero-animated
Hero section with letter stagger animation. Attributes: `eyebrow`, `titleLine1`, `titleLine2`, `titleLine2Accent`, `subtitle`, 2× CTA (text + URL).

### how-it-works
Step cards (default: 3 steps — address, choose offers, we handle it). Attribute `steps` = array of `{number, icon, heading, text}`.

## Adding a new block

1. Create folder `blocks/{name}/` with the 4 files
2. Register in `papernest-blocks.php` with `register_block_type()`
3. GSAP and ScrollTrigger are already registered globally — use as dependency in `view.js`

## Dependencies

- GSAP 3.x + ScrollTrigger (CDN, registered in `papernest-blocks.php`)
- Google Fonts: `display=swap` on every `@font-face`
