<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<title>Confronto Offerte Energia - Papernest Style</title>
<style>
  :root {
    --bg: #f8fafc;
    --card-bg: #ffffff;
    --primary: #0d6efd;
    --primary-dark: #0b5ed7;
    --success: #198754;
    --danger: #dc3545;
    --muted: #6c757d;
    --border: #dee2e6;
    --radius: 0.75rem;
    --shadow: 0 2px 6px rgba(0,0,0,0.08);
    --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: var(--font-sans);
    background: var(--bg);
    color: #212529;
    line-height: 1.5;
  }
  a { color: var(--primary); text-decoration: none; }
  a:hover { text-decoration: underline; }
  h1, h2, h3 { margin-top: 0; }
  .container { padding: 2rem; max-width: 1200px; margin: 0 auto; }
  header { text-align: center; margin-bottom: 2rem; }
  header h1 { font-size: 2rem; margin-bottom: 0.5rem; }
  header p { color: var(--muted); max-width: 600px; margin: 0 auto; }
  .controls { display: flex; flex-wrap: wrap; gap: 1rem; align-items: center; margin-bottom: 1.5rem; background: var(--card-bg); padding: 1rem; border-radius: var(--radius); box-shadow: var(--shadow); }
  .control-group { display: flex; flex-direction: column; gap: 0.25rem; min-width: 140px; }
  .control-group label { font-size: 0.875rem; font-weight: 600; color: var(--muted); }
  .control-group input[type=checkbox] { transform: scale(1.2); }
  .control-group select { padding: 0.4rem 0.6rem; border: 1px solid var(--border); border-radius: var(--radius); background: #fff; font-size: 0.9rem; }
  .offers-grid { display: grid; gap: 1.5rem; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
  .offer-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.25rem;
    box-shadow: var(--shadow);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    position: relative;
  }
  .offer-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 4px 12px rgba(0,0,0,0.12);
  }
  .offer-card .header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.75rem; }
  .offer-card .header h3 { margin: 0; font-size: 1.1rem; flex: 1; }
  .offer-card .header .partner { font-size: 0.75rem; padding: 0.15rem 0.4rem; background: var(--partner-bg, #e9ecef); color: #495057; border-radius: 1rem; white-space: nowrap; }
  .offer-card .tipo-badge { font-size: 0.75rem; padding: 0.2rem 0.5rem; background: var(--tipo-bg, #e9ecef); color: #495057; border-radius: 1rem; margin-bottom: 0.5rem; display: inline-block; }
  .offer-card .price { font-size: 1.5rem; font-weight: 600; margin: 0.5rem 0; }
  .offer-card .stima { font-size: 1.1rem; color: var(--muted); margin-bottom: 0.75rem; }
  .offer-card .rating { display: flex; align-items: center; gap: 0.4rem; margin-bottom: 0.5rem; }
  .offer-card .rating .stars { color: #ffc107; }
  .offer-card .punteggio { font-size: 0.9rem; padding: 0.25rem 0.5rem; background: var(--punteggio-bg, #e9ecef); color: #495057; border-radius: 1rem; display: inline-block; margin-top: 0.5rem; }
  .offer-card input[type=checkbox] { position: absolute; top: 0.5rem; left: 0.5rem; transform: scale(1.3); }
  .comparison-section { margin-top: 2.5rem; background: var(--card-bg); padding: 1.5rem; border-radius: var(--radius); box-shadow: var(--shadow); }
  .comparison-section h2 { margin-top: 0; margin-bottom: 1rem; font-size: 1.5rem; }
  .comparison-table { width: 100%; border-collapse: separate; border-spacing: 0; }
  .comparison-table th, .comparison-table td { padding: 0.9rem 1rem; text-align: left; border-bottom: 1px solid var(--border); }
  .comparison-table th { background: #f1f3f5; font-weight: 600; position: sticky; top: 0; }
  .comparison-table tr:last-child td { border-bottom: none; }
  .comparison-table td.numeric { text-align: right; }
  .comparison-table td.center { text-align: center; }
  .empty-msg { text-align: center; color: var(--muted); padding: 2rem; }
  @media (max-width: 600px) {
    .controls { flex-direction: column; align-items: stretch; }
    .control-group { min-width: auto; }
  }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>Confronto Offerte Energia Luce</h1>
    <p>Mercato libero – consumo di riferimento 2700 kWh/anno – dati sintetici forniti per la valutazione.</p>
  </header>

  <section class="controls">
    <div class="control-group">
      <label>Tipo</label>
      <label><input type="checkbox" id="filter-fisso" checked> Fisso</label>
      <label><input type="checkbox" id="filter-variabile" checked> Variabile</label>
    </div>
    <div class="control-group">
      <label>Partner</label>
      <label><input type="checkbox" id="filter-partner" checked> Sì</label>
      <label><input type="checkbox" id="filter-nonpartner" checked> No</label>
    </div>
    <div class="control-group">
      <label>Ordina per</label>
      <select id="sort-select">
        <option value="stima-asc">Stima mensile ↑</option>
        <option value="stima-desc">Stima mensile ↓</option>
        <option value="punteggio-asc">Punteggio editoriale ↑</option>
        <option value="punteggio-desc">Punteggio editoriale ↓</option>
      </select>
    </div>
  </section>

  <section>
    <div id="offers-container" class="offers-grid"></div>
  </section>

  <section class="comparison-section" id="comparison-section">
    <h2>Confronto offerte selezionate</h2>
    <div id="comparison-container"></div>
  </section>
</div>

<script>
// ----- INLINE DATA -----
const rawData = {
  "_comment": "SYNTHETIC FIXTURE. Papernest-shaped data frozen for the comparison-tool eval. Prices/ratings/scores are invented (NOT live ARERA/recensioni values) on purpose: a benchmark must not embed live numbers I cannot verify. Fornitore names and offer shapes are realistic. Mercato libero, consumo riferimento 2700 kWh/anno.",
  "meta": {
    "commodity": "luce",
    "mercato": "libero",
    "consumo_riferimento_kwh_anno": 2700,
    "indice_variabile": "PUN",
    "generato": "2026-06-04",
    "fonte": "SYNTHETIC"
  },
  "offerte": [
    { "id": "a2a-placet-fissa", "fornitore": "A2A Energia", "nome_offerta": "A2A PLACET Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1910, "quota_fissa_anno": 144.0, "stima_mensile_eur": 56.4, "partner": true, "rating": 3.9, "n_recensioni": 1240, "punteggio_editoriale": 70 },
    { "id": "enel-flex", "fornitore": "Enel Energia", "nome_offerta": "Enel Flex Luce", "tipo": "variabile", "prezzo_kwh": 0.0420, "quota_fissa_anno": 96.0, "stima_mensile_eur": 47.1, "partner": true, "rating": 3.5, "n_recensioni": 5310, "punteggio_editoriale": 62 },
    { "id": "eni-fisso", "fornitore": "Eni Plenitude", "nome_offerta": "Plenitude Fixa Luce", "tipo": "fisso", "prezzo_kwh": 0.1450, "quota_fissa_anno": 120.0, "stima_mensile_eur": 49.8, "partner": true, "rating": 4.1, "n_recensioni": 2870, "punteggio_editoriale": 74 },
    { "id": "iren-fissa", "fornitore": "Iren Mercato", "nome_offerta": "Iren Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1680, "quota_fissa_anno": 108.0, "stima_mensile_eur": 52.7, "partner": false, "rating": 3.4, "n_recensioni": 1980, "punteggio_editoriale": 64 },
    { "id": "edison-world", "fornitore": "Edison Energia", "nome_offerta": "Edison World Luce", "tipo": "fisso", "prezzo_kwh": 0.1530, "quota_fissa_anno": 84.0, "stima_mensile_eur": 49.4, "partner": true, "rating": 3.7, "n_recensioni": 3420, "punteggio_editoriale": 78 },
    { "id": "sorgenia-next", "fornitore": "Sorgenia", "nome_offerta": "Next Energy Luce", "tipo": "variabile", "prezzo_kwh": 0.0380, "quota_fissa_anno": 0.0, "stima_mensile_eur": 44.9, "partner": true, "rating": 4.0, "n_recensioni": 2110, "punteggio_editoriale": 75 },
    { "id": "octopus-fissa12", "fornitore": "Octopus Energy", "nome_offerta": "Octopus Fissa 12M", "tipo": "fisso", "prezzo_kwh": 0.1390, "quota_fissa_anno": 72.0, "stima_mensile_eur": 46.7, "partner": true, "rating": 4.3, "n_recensioni": 1560, "punteggio_editoriale": 81 },
    { "id": "dolomiti-fissa", "fornitore": "Dolomiti Energia", "nome_offerta": "Dolomiti Fissa Luce", "tipo": "fisso", "prezzo_kwh": 0.1610, "quota_fissa_anno": 90.0, "stima_mensile_eur": 51.0, "partner": false, "rating": 3.8, "n_recensioni": 870, "punteggio_editoriale": 66 },
    { "id": "estra-casa", "fornitore": "Estra Energie", "nome_offerta": "Estra Casa Luce", "tipo": "variabile", "prezzo_kwh": 0.0450, "quota_fissa_anno": 96.0, "stima_mensile_eur": 47.9, "partner": false, "rating": 3.2, "n_recensioni": 640, "punteggio_editoriale": 58 },
    { "id": "illumia-relax", "fornitore": "Illumia", "nome_offerta": "Illumia Relax Luce", "tipo": "fisso", "prezzo_kwh": 0.1490, "quota_fissa_anno": 78.0, "stima_mensile_eur": 48.3, "partner": true, "rating": 3.6, "n_recensioni": 1120, "punteggio_editoriale": 69 }
  ],
  "scoring_method": {
    "_comment": "punteggio_editoriale = peso prezzo 50% + rating 30% + copertura/assistenza 20%, scala 0-100. Gia' calcolato per ogni offerta sopra; il tool NON deve ricalcolarlo, solo mostrarlo/ordinarlo."
  }
};
const offerte = rawData.offerte;

// ----- STATE -----
let filters = {
  tipo: new Set(['