# Papernest Review Design System

Sintesi dei token e delle regole riusabili per pagine recensioni HTML/Gutenberg.

## Palette Core

| Uso | Token / colore | Note |
|---|---:|---|
| Primary | `#5a52ff` | CTA, link, score, elementi selezionati |
| Primary dark | `#3e38b2` | hover, stato attivo, enfasi |
| Primary bg | `#f6f5ff` / `#f1f0ff` | pannelli tint e highlight soft |
| Secondary teal | `#02c5ae` | badge positivi, accenti secondari |
| Secondary dark | `#018979` | hover teal, stato attivo secondario |
| Success | `#00bc7d` | sentiment positivo, barre alte |
| Warning | `#fd9a00` | sentiment neutro/intermedio |
| Negative | `#ff2056` | criticità, barre basse |
| Info blue | `#0c68d3` | informazione o dato di contesto |
| Heading | `#212431` | titoli e testo forte |
| Body | `#383c4c` | testo principale |
| Muted | `#63697f` | meta, label, descrizioni brevi |
| Border | `#e7e5e4` | linee e card border |
| Surface | `#ffffff` / `#fafaf9` / `#f7f7f9` | card e sfondi pagina |

## Token Nei Template

Intro:
- wrapper: `.ppn-octopus-reviews`
- prefisso variabili: `--por-*`
- primary: `--por-violet`
- secondary: `--por-teal`
- status: `--por-green`, `--por-orange`, `--por-red`

Body:
- wrapper: `.pn-body`
- prefisso variabili: `--pn-*`
- primary: `--pn-pri`
- secondary: `--pn-teal`
- status: `--pn-pos`, `--pn-neu`, `--pn-neg`

Quando si adatta un template, preferire i token già presenti nel file invece di introdurre nuove variabili.

## Spacing, Radius, Ombre

- Base spacing: griglia 8px (`8`, `16`, `24`, `32`, `40`).
- Radius standard: `6px`, `8px`, massimo `12px` per loghi/card speciali.
- Card dashboard: border leggero + shadow morbida.
- Evitare shadow profonde, neon, blur decorativi o card annidate non necessarie.

## Tipografia

- Font gestito dal tema Papernest/WordPress; non aggiungere import font.
- Heading compatti dentro card e dashboard.
- Testo corpo: circa 14-16px, line-height 1.45-1.6.
- Meta e label: 12-13px, mai sotto 12px se cliccabili o funzionali.
- Letter spacing: `0` per testo normale; uppercase meta massimo `.04em`-.06em.

## Componenti Ricorrenti

- Score card: punteggio grande, scala chiara `/10` o `/100`, nota campione.
- Cluster row/tab: nome tema + impatto/score + anchor verso body.
- Provider selector: logo, nome, stato `aria-pressed`, limite selezione se previsto dal JS.
- Bar chart: label leggibile, valore visibile, colore coerente con score.
- Source badge: piattaforma + community/canale, vicino al commento.
- Offers block: usare card HTML desktop/mobile del template (`.desktop-card` e `.mobile-card`), con CTA teal e bordo viola.

## Do / Don't

- Do: dashboard pulita, confronto dati, gerarchia visiva chiara.
- Do: usare viola e teal come accenti, non come sfondo dominante ovunque.
- Do: mostrare fonte/aggiornamento quando ci sono dati sensibili.
- Don't: palette extra dominante fuori brand.
- Don't: hero marketing, copy da vendita aggressiva o sezioni decorative.
- Don't: modificare il sistema di classi se basta aggiornare contenuti e JSON.
