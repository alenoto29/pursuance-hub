<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Confronto Offerte Luce — Mercato Libero</title>
<style>
  :root {
    --ink: #161a2b;
    --ink-soft: #565d77;
    --line: #e6e8f0;
    --bg: #f4f5fa;
    --card: #ffffff;
    --accent: #ff4d5e;
    --accent-deep: #d6243a;
    --green: #1f9d6b;
    --gold: #f0a500;
    --violet: #5b3df5;
    --violet-soft: #efeafe;
    --shadow: 0 1px 2px rgba(22,26,43,.06), 0 8px 24px rgba(22,26,43,.07);
    --radius: 16px;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { -webkit-font-smoothing: antialiased; }
  body {
    font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.45;
    padding-bottom: 120px;
  }

  /* HEADER */
  header {
    background: linear-gradient(135deg, #1a1140 0%, #3a1d7a 55%, #5b3df5 100%);
    color: #fff;
    padding: 38px 24px 90px;
    position: relative;
    overflow: hidden;
  }
  header::after {
    content: "";
    position: absolute;
    right: -80px; top: -80px;
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(255,77,94,.45), transparent 65%);
    border-radius: 50%;
  }
  .head-wrap { max-width: 1180px; margin: 0 auto; position: relative; z-index: 2; }
  .eyebrow {
    text-transform: uppercase;
    letter-spacing: .18em;
    font-size: 11px;
    font-weight: 700;
    color: #ffb3bb;
    margin-bottom: 12px;
  }
  header h1 {
    font-size: clamp(28px, 4vw, 44px);
    line-height: 1.05;
    font-weight: 800;
    letter-spacing: -.02em;
    max-width: 720px;
  }
  header p.sub {
    margin-top: 14px;
    max-width: 560px;
    color: #d6d2f0;
    font-size: 15px;
  }
  .meta-chips { margin-top: 22px; display: flex; flex-wrap: wrap; gap: 10px; }
  .meta-chips span {
    background: rgba(255,255,255,.1);
    border: 1px solid rgba(255,255,255,.18);
    padding: 6px 13px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
    backdrop-filter: blur(4px);
  }

  /* MAIN LAYOUT */
  main {
    max-width: 1180px;
    margin: -64px auto 0;
    padding: 0 24px;
    position: relative;
    z-index: 3;
  }

  /* CONTROLS */
  .controls {
    background: var(--card);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 20px 22px;
    display: flex;
    flex-wrap: wrap;
    gap: 22px;
    align-items: flex-end;
    border: 1px solid var(--line);
  }
  .ctrl-group { display: flex; flex-direction: column; gap: 7px; }
  .ctrl-group > label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .08em;
    color: var(--ink-soft);
  }
  .segmented {
    display: inline-flex;
    background: var(--bg);
    border-radius: 10px;
    padding: 3px;
    gap: 2px;
  }
  .segmented button {
    border: none;
    background: transparent;
    padding: 7px 13px;
    font-size: 13px;
    font-weight: 600;
    color: var(--ink-soft);
    border-radius: 8px;
    cursor: pointer;
    font-family: inherit;
    transition: all .15s;
  }
  .segmented button:hover { color: var(--ink); }
  .segmented button.active {
    background: #fff;
    color: var(--violet);
    box-shadow: 0 1px 3px rgba(22,26,43,.12);
  }
  select {
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    padding: 9px 12px;
    border: 1px solid var(--line);
    border-radius: 10px;
    background: #fff;
    color: var(--ink);
    cursor: pointer;
    min-width: 220px;
  }
  .ctrl-spacer { margin-left: auto; }
  .result-count {
    font-size: 13px;
    color: var(--ink-soft);
    font-weight: 600;
    align-self: center;
  }
  .result-count b { color: var(--ink); }

  /* GRID */
  .grid {
    margin-top: 26px;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
    gap: 20px;
  }

  .offer {
    background: var(--card);
    border-radius: var(--radius);
    border: 1px solid var(--line);
    box-shadow: var(--shadow);
    padding: 22px 22px 18px;
    display: flex;
    flex-direction: column;
    position: relative;
    transition: transform .18s, box-shadow .18s, border-color .18s;
  }
  .offer:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 10px rgba(22,26,43,.08), 0 20px 40px rgba(22,26,43,.12);
    border-color: #d4cdfb;
  }
  .offer.selected {
    border-color: var(--violet);
    box-shadow: 0 0 0 2px var(--violet), var(--shadow);
  }
  .offer.best::before {
    content: "★ Miglior punteggio";
    position: absolute;
    top: -11px; left: 18px;
    background: var(--gold);
    color: #4a2c00;
    font-size: 11px;
    font-weight: 800;
    padding: 4px 11px;
    border-radius: 999px;
    letter-spacing: .02em;
  }

  .offer-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
  .fornitore { font-size: 12px; font-weight: 700; color: var(--violet); text-transform: uppercase; letter-spacing: .05em; }
  .offer-name { font-size: 18px; font-weight: 800; letter-spacing: -.01em; margin-top: 2px; line-height: 1.2; }

  .badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
  .badge {
    font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 7px;
    letter-spacing: .02em;
  }
  .badge.fisso { background: #e7f3ff; color: #1769c4; }
  .badge.variabile { background: #fff1e3; color: #c4711d; }
  .badge.partner { background: var(--violet-soft); color: var(--violet); }
  .badge.nopartner { background: #f0f1f5; color: var(--ink-soft); }

  /* THREE SIGNALS */
  .signals {
    margin-top: 18px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    border-top: 1px dashed var(--line);
    padding-top: 16px;
  }
  .sig-price { grid-column: 1 / -1; display: flex; align-items: baseline; gap: 8px; }
  .price-num { font-size: 32px; font-weight: 800; letter-spacing: -.02em; }
  .price-unit { font-size: 13px; color: var(--ink-soft); font-weight: 600; }
  .price-detail { font-size: 12px; color: var(--ink-soft); margin-top: 2px; }

  .sig-block { background: var(--bg); border-radius: 11px; padding: 11px 12px; }
  .sig-label { font-size: 10.5px; text-transform: uppercase; letter-spacing: .07em; color: var(--ink-soft); font-weight: 700; }
  .sig-main { display: flex; align-items: center; gap: 6px; margin-top: 4px; }
  .stars { color: var(--gold); font-size: 14px; letter-spacing: -1px; }
  .stars .empty { color: #d9dbe4; }
  .rating-val { font-size: 16px; font-weight: 800; }
  .reviews { font-size: 11.5px; color: var(--ink-soft); margin-top: 2px; }

  .score-wrap { display: flex; align-items: center; gap: 9px; margin-top: 4px; }
  .score-num { font-size: 22px; font-weight: 800; line-height: 1; }
  .score-bar { flex: 1; height: 7px; background: #e2e4ee; border-radius: 999px; overflow: hidden; }
  .score-fill { height: 100%; border-radius: 999px; }
  .score-note { font-size: 10.5px; color: var(--ink-soft); margin-top: 5px; }

  .offer-foot { margin-top: 18px; }
  .compare-toggle {
    width: 100%;
    border: 1.5px solid var(--line);
    background: #fff;
    color: var(--ink);
    font-family: inherit;
    font-size: 13.5px;
    font-weight: 700;
    padding: 11px;
    border-radius: 11px;
    cursor: pointer;
    transition: all .15s;
    display: flex; align-items: center; justify-content: center; gap: 7px;
  }
  .compare-toggle:hover { border-color: var(--violet); color: var(--violet); }
  .offer.selected .compare-toggle { background: var(--violet); border-color: var(--violet); color: #fff; }
  .check { width: 16px; height: 16px; border-radius: 5px; border: 1.5px solid currentColor; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; }
  .offer.selected .check { background: #fff; color: var(--violet); border-color: #fff; }

  .empty-state { text-align: center; padding: 60px 20px; color: var(--ink-soft); font-weight: 600; }

  /* COMPARE BAR */
  .compare-bar {
    position: fixed;
    bottom: 0; left: 0; right: 0;
    background: #161a2b;
    color: #fff;
    transform: translateY(110%);
    transition: transform .28s cubic-bezier(.2,.8,.2,1);
    z-index: 50;
    box-shadow: 0 -8px 30px rgba(0,0,0,.25);
  }
  .compare-bar.show { transform: translateY(0); }
  .cbar-inner {
    max-width: 1180px; margin: 0 auto; padding: 16px 24px;
    display: flex; align-items: center; gap: 16px; flex-wrap: wrap;
  }
  .cbar-text { font-weight: 700; font-size: 14px; }
  .cbar-text span { color: #ffb3bb;