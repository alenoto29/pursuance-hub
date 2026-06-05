```html
<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Confronta Offerte Luce — Mercato Libero</title>
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #f4f3ef;
    --surface: #ffffff;
    --surface2: #f9f8f5;
    --border: #e2e0d8;
    --border-soft: #ece9e0;
    --accent: #1a3a2a;
    --accent2: #2d6a4f;
    --accent-light: #d8f3dc;
    --gold: #c8872e;
    --gold-light: #fdf3e3;
    --text-primary: #1a1a18;
    --text-secondary: #5a5a55;
    --text-muted: #9a9990;
    --partner-badge: #1a3a2a;
    --var-color: #7b4f12;
    --var-bg: #fff8f0;
    --fix-color: #1a3a2a;
    --fix-bg: #f0f7f3;
    --compare-highlight: #eef6ff;
    --compare-border: #2563eb;
    --shadow-sm: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
    --shadow-md: 0 4px 16px rgba(0,0,0,0.08), 0 2px 6px rgba(0,0,0,0.05);
    --shadow-lg: 0 12px 40px rgba(0,0,0,0.12), 0 4px 12px rgba(0,0,0,0.06);
    --radius: 12px;
    --radius-sm: 6px;
    --transition: 0.18s ease;
  }

  html { scroll-behavior: smooth; }

  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    background: var(--bg);
    color: var(--text-primary);
    font-size: 14px;
    line-height: 1.5;
    min-height: 100vh;
  }

  /* ── HEADER ── */
  .site-header {
    background: var(--accent);
    padding: 0 24px;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 2px 12px rgba(0,0,0,0.18);
  }
  .header-inner {
    max-width: 1280px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 16px;
    height: 56px;
  }
  .logo {
    font-size: 17px;
    font-weight: 800;
    color: #fff;
    letter-spacing: -0.4px;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .logo-icon {
    width: 28px; height: 28px;
    background: var(--gold);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px;
  }
  .header-breadcrumb {
    color: rgba(255,255,255,0.5);
    font-size: 12px;
    margin-left: auto;
  }
  .header-breadcrumb span { color: rgba(255,255,255,0.85); }

  /* ── PAGE LAYOUT ── */
  .page-wrap {
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 20px 60px;
  }

  /* ── HERO ── */
  .hero {
    padding: 36px 0 28px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 28px;
  }
  .hero-eyebrow {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    color: var(--accent2);
    margin-bottom: 8px;
  }
  .hero h1 {
    font-size: clamp(22px, 3vw, 32px);
    font-weight: 800;
    letter-spacing: -0.8px;
    color: var(--text-primary);
    line-height: 1.2;
    margin-bottom: 10px;
  }
  .hero-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 20px;
    color: var(--text-secondary);
    font-size: 13px;
  }
  .hero-meta strong { color: var(--text-primary); }
  .hero-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 3px 10px;
    font-size: 12px;
  }
  .hero-pill .dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--accent2);
  }

  /* ── CONTROLS BAR ── */
  .controls {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 16px 20px;
    margin-bottom: 20px;
    box-shadow: var(--shadow-sm);
  }
  .controls-inner {
    display: flex;
    flex-wrap: wrap;
    gap: 12px 16px;
    align-items: flex-end;
  }
  .filter-group {
    display: flex;
    flex-direction: column;
    gap: 5px;
    flex: 0 0 auto;
  }
  .filter-group label {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: var(--text-muted);
  }
  .filter-btns {
    display: flex;
    gap: 4px;
  }
  .filter-btn {
    border: 1.5px solid var(--border);
    background: var(--surface2);
    color: var(--text-secondary);
    border-radius: var(--radius-sm);
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all var(--transition);
    white-space: nowrap;
  }
  .filter-btn:hover {
    border-color: var(--accent2);
    color: var(--accent2);
    background: var(--fix-bg);
  }
  .filter-btn.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #fff;
  }
  .sort-select {
    border: 1.5px solid var(--border);
    background: var(--surface2);
    color: var(--text-primary);
    border-radius: var(--radius-sm);
    padding: 6px 32px 6px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    appearance: none;
    -webkit-appearance: none;
    background-image: url("data:image/svg+xml,%3Csvg width='10' height='6' viewBox='0 0 10 6' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%235a5a55' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
    background-repeat: no-repeat;
    background-position: right 10px center;
    transition: border-color var(--transition);
  }
  .sort-select:focus {
    outline: none;
    border-color: var(--accent2);
  }
  .controls-right {
    margin-left: auto;
    display: flex;
    align-items: flex-end;
    gap: 10px;
  }
  .result-count {
    font-size: 12px;
    color: var(--text-muted);
    padding-bottom: 7px;
  }
  .result-count strong { color: var(--text-primary); }

  /* ── COMPARE BAR ── */
  .compare-bar {
    background: var(--accent);
    border-radius: var(--radius);
    padding: 14px 20px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
    box-shadow: var(--shadow-md);
    transition: all 0.25s ease;
  }
  .compare-bar.hidden { display: none; }
  .compare-bar-label {
    font-size: 12px;
    font-weight: 700;
    color: rgba(255,255,255,0.7);
    letter-spacing: 0.8px;
    text-transform: uppercase;
    flex: 0 0 auto;
  }
  .compare-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    flex: 1;
  }
  .compare-chip {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 20px;
    padding: 4px 12px 4px 10px;
    color: #fff;
    font-size: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .compare-chip button {
    background: none;
    border: none;
    color: rgba(255,255,255,0.6);
    cursor: pointer;
    font-size: 14px;
    line-height: 1;
    padding: 0;
    transition: color var(--transition);
  }
  .compare-chip button:hover { color: #fff; }
  .btn-compare-now {
    background: var(--gold);
    color: #fff;
    border: none;
    border-radius: var(--radius-sm);
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    transition: opacity var(--transition);
    flex: 0 0 auto;
    letter-spacing: -0.2px;
  }
  .btn-compare-now:hover { opacity: 0.88; }
  .btn-compare-now:disabled {
    opacity: 0.45;
    cursor: default;
  }
  .btn-clear-compare {
    background: none;
    border: 1px solid rgba(255,255,255,0.25);
    color: rgba(255,255,255,0.7);
    border-radius: var(--radius-sm);
    padding: 8px 14px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all var(--transition);
  }
  .btn-clear-compare:hover {
    border-color: rgba(255,255,255,0.5);
    color: #fff;
  }

  /* ── OFFERS GRID ── */
  .offers-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
    gap: 16px;
  }
  @media (max-width: 700px) {
    .offers-grid { grid-template-columns: 1fr; }
  }

  /* ── OFFER CARD ── */
  .offer-card {
    background: var(--surface);
    border: 1.5px solid var(--border);
    border-radius: var(--radius);
    padding: 0;
    display: flex;
    flex-direction: column;
    box-shadow: var(--shadow-sm);
    transition: box-shadow var(--transition), border-color var(--transition), transform var(--transition);
    position: relative;
    overflow: hidden;
  }
  .offer-card:hover {
    box-shadow: var(--shadow-md);
    border-color: #c8c6be;
    transform: translateY(-1px);
  }
  .offer-card.in-compare {
    border-color: var(--compare-border);
    background: var(--compare-highlight);
    box-shadow: 0 0 0 3px rgba(37,99,235,0.12), var(--shadow-md);
  }
  .offer-card.in-compare:hover { border-color: var(--compare-border); }

  .card-top-bar {
    height: 3px;
    background: var(--border-soft);
  }
  .offer-card.in-compare .card-top-bar { background: var(--compare-border); }
  .offer-card[data-tipo="fisso"] .card-top-bar { background: var(--accent2); }
  .offer-card[data-tipo="variabile"] .card-top-bar { background: var(--gold); }
  .offer-card.in-compare .card-top-bar { background: var(--compare-border); }

  .card-header {
    padding: 18px 20px 14px;
    display: flex;
    align-items: flex-start;
    gap: 12px;
    border-bottom: 1px solid var(--border-soft);
  }
  .fornitore-avatar {
    width: 44px; height: 44px;
    border-radius: 10px;
    background: var(--surface2);
    border: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    font-weight: 800;
    color: var(--accent);
    flex: 0 0 44px;
    letter-spacing: -0.5px;
  }
  .card-header-text { flex: 1; min-width: 0; }
  .fornitore-name {
    font-size: 13px;
    font-weight: 700;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .offer-name {
    font-size: 11px;
    color: var(--text-secondary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-top: 2