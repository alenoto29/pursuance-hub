<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Confronto Offerte Energia · Luce</title>
<style>
  :root {
    --ink: #15192b;
    --ink-soft: #565d76;
    --line: #e6e8f0;
    --bg: #f6f7fb;
    --card: #ffffff;
    --brand: #ff5a5f;
    --brand-deep: #d83a40;
    --accent: #2b6cff;
    --good: #1aae6f;
    --gold: #f0a500;
    --radius: 16px;
    --shadow: 0 1px 2px rgba(21,25,43,.06), 0 8px 24px rgba(21,25,43,.06);
    --shadow-lg: 0 12px 40px rgba(21,25,43,.16);
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { -webkit-font-smoothing: antialiased; }
  body {
    font-family: "Segoe UI", system-ui, -apple-system, Roboto, Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.45;
  }

  /* ---------- Header ---------- */
  header.top {
    background: linear-gradient(120deg, #1b1f38 0%, #2a2050 55%, #3a1c4a 100%);
    color: #fff;
    padding: 38px clamp(16px, 5vw, 56px) 64px;
    position: relative;
    overflow: hidden;
  }
  header.top::after {
    content: "";
    position: absolute; right: -120px; top: -120px;
    width: 360px; height: 360px;
    background: radial-gradient(circle, rgba(255,90,95,.35), transparent 70%);
    border-radius: 50%;
  }
  .kicker {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 12px; letter-spacing: .14em; text-transform: uppercase;
    color: #ffb9bb; font-weight: 700;
    background: rgba(255,90,95,.14);
    padding: 6px 12px; border-radius: 999px;
    border: 1px solid rgba(255,90,95,.3);
  }
  header.top h1 {
    font-size: clamp(28px, 4.4vw, 44px);
    margin: 18px 0 10px;
    letter-spacing: -.02em;
    max-width: 16ch;
    line-height: 1.05;
  }
  header.top p.sub {
    color: #c9cce0; max-width: 60ch; font-size: 15px;
  }
  .meta-strip {
    display: flex; flex-wrap: wrap; gap: 22px;
    margin-top: 22px;
  }
  .meta-strip div {
    font-size: 13px; color: #aeb2cf;
  }
  .meta-strip strong { color: #fff; font-weight: 700; display: block; font-size: 17px; }

  /* ---------- Layout ---------- */
  main {
    max-width: 1180px;
    margin: -36px auto 80px;
    padding: 0 clamp(12px, 4vw, 24px);
    position: relative;
    z-index: 2;
  }

  /* ---------- Controls ---------- */
  .controls {
    background: var(--card);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    padding: 18px 20px;
    display: flex; flex-wrap: wrap; gap: 22px;
    align-items: flex-end;
    border: 1px solid var(--line);
  }
  .ctl-group { display: flex; flex-direction: column; gap: 7px; }
  .ctl-group > label {
    font-size: 11px; text-transform: uppercase; letter-spacing: .08em;
    color: var(--ink-soft); font-weight: 700;
  }
  .chips { display: flex; gap: 6px; flex-wrap: wrap; }
  .chip {
    appearance: none; border: 1.5px solid var(--line);
    background: #fff; color: var(--ink-soft);
    padding: 8px 14px; border-radius: 999px;
    font-size: 13px; font-weight: 600; cursor: pointer;
    transition: all .15s ease;
  }
  .chip:hover { border-color: #c5c9da; color: var(--ink); }
  .chip[aria-pressed="true"] {
    background: var(--ink); color: #fff; border-color: var(--ink);
  }
  select {
    appearance: none;
    border: 1.5px solid var(--line); border-radius: 10px;
    padding: 9px 34px 9px 12px; font-size: 14px; font-weight: 600;
    color: var(--ink); background: #fff;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath d='M2 4l4 4 4-4' stroke='%23565d76' stroke-width='1.6' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");
    background-repeat: no-repeat; background-position: right 12px center;
    cursor: pointer;
  }
  .ctl-spacer { margin-left: auto; }
  .count-pill { font-size: 13px; color: var(--ink-soft); font-weight: 600; }

  /* ---------- Grid of offers ---------- */
  .grid {
    margin-top: 22px;
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
    gap: 18px;
  }
  .offer {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    padding: 20px;
    display: flex; flex-direction: column;
    position: relative;
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s;
    box-shadow: var(--shadow);
  }
  .offer:hover { transform: translateY(-4px); box-shadow: var(--shadow-lg); border-color: #d3d7e6; }
  .offer.selected { border-color: var(--brand); box-shadow: 0 0 0 2px rgba(255,90,95,.25), var(--shadow-lg); }
  .offer.best::before {
    content: "★ Miglior punteggio";
    position: absolute; top: -11px; left: 18px;
    background: var(--gold); color: #3a2700;
    font-size: 11px; font-weight: 800; letter-spacing: .03em;
    padding: 4px 10px; border-radius: 999px;
  }

  .offer-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
  .forn { font-size: 12px; font-weight: 700; color: var(--ink-soft); text-transform: uppercase; letter-spacing: .05em; }
  .oname { font-size: 18px; font-weight: 800; letter-spacing: -.01em; margin-top: 2px; }
  .tag {
    font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 7px; white-space: nowrap;
  }
  .tag.fisso { background: #eaf3ff; color: #1c5bd0; }
  .tag.variabile { background: #fff1e6; color: #c4640a; }

  .partner-line { margin-top: 8px; font-size: 12px; font-weight: 600; }
  .partner-yes { color: var(--good); }
  .partner-no { color: var(--ink-soft); }

  /* price block */
  .price-block {
    margin: 16px 0;
    padding: 14px 16px;
    background: linear-gradient(135deg, #fff5f5, #fef0f0);
    border: 1px solid #ffdcdd;
    border-radius: 12px;
  }
  .price-label { font-size: 11px; text-transform: uppercase; letter-spacing: .07em; color: var(--brand-deep); font-weight: 700; }
  .price-big { font-size: 30px; font-weight: 800; letter-spacing: -.02em; color: var(--ink); }
  .price-big span { font-size: 14px; font-weight: 600; color: var(--ink-soft); }
  .price-sub { font-size: 12px; color: var(--ink-soft); margin-top: 2px; }

  /* signals */
  .signals { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 14px; }
  .sig { border: 1px solid var(--line); border-radius: 10px; padding: 10px 12px; }
  .sig .lbl { font-size: 10px; text-transform: uppercase; letter-spacing: .06em; color: var(--ink-soft); font-weight: 700; }
  .stars { color: var(--gold); font-size: 13px; letter-spacing: 1px; }
  .sig .val { font-size: 16px; font-weight: 800; }
  .sig .rev { font-size: 11px; color: var(--ink-soft); font-weight: 600; }

  .score-ring { display: flex; align-items: center; gap: 10px; }
  .ring {
    --val: 70;
    width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
    background: conic-gradient(var(--accent) calc(var(--val)*1%), #e8ebf5 0);
    display: grid; place-items: center;
  }
  .ring i {
    width: 32px; height: 32px; background: #fff; border-radius: 50%;
    display: grid; place-items: center; font-style: normal;
    font-size: 13px; font-weight: 800; color: var(--ink);
  }

  .offer-actions { margin-top: auto; display: flex; gap: 8px; }
  .btn-compare {
    flex: 1; appearance: none; cursor: pointer;
    border: 1.5px solid var(--ink); background: #fff; color: var(--ink);
    font-weight: 700; font-size: 13px; padding: 10px; border-radius: 10px;
    transition: all .15s ease;
  }
  .btn-compare:hover { background: var(--ink); color: #fff; }
  .offer.selected .btn-compare { background: var(--brand); border-color: var(--brand); color: #fff; }

  /* ---------- Compare bar ---------- */
  .compare-bar {
    position: fixed; left: 0; right: 0; bottom: 0;
    background: var(--ink); color: #fff;
    transform: translateY(110%); transition: transform .25s ease;
    z-index: 50; box-shadow: 0 -10px 30px rgba(0,0,0,.25);
  }
  .compare-bar.show { transform: translateY(0); }
  .cb-inner {
    max-width: 1180px; margin: 0 auto;
    padding: 14px clamp(12px, 4vw, 24px);
    display: flex; align-items: center; gap: 14px; flex-wrap: wrap;
  }
  .cb-list { display: flex; gap: 8px; flex: 1; flex-wrap: wrap; }
  .cb-item {
    background: rgba(255,255,255,.12); border-radius: 8px;
    padding: 6px 10px; font-size: 13px; font-weight: 600;
    display: flex; gap: 8px; align-items: center;
  }
  .cb-item button { background: none; border: none; color: #ffb9bb; cursor: pointer; font-size: 15px; line-