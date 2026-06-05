Here's a single, self-contained HTML file for the interactive energy provider comparison tool in Italian:

```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronta Offerte Energia Elettrica - Papernest</title>
    <style>
        :root {
            --primary: #2c5aa0;
            --primary-dark: #1e3d6f;
            --secondary: #00c896;
            --accent: #ff6b35;
            --light: #f8f9fa;
            --dark: #212529;
            --gray: #6c757d;
            --border: #dee2e6;
            --partner: #00c896;
            --non-partner: #ff6b35;
            --fisso: #2c5aa0;
            --variabile: #ff6b35;
            --shadow: 0 2px 8px rgba(0,0,0,0.1);
            --transition: all 0.2s ease;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        body {
            background-color: #f5f7fa;
            color: var(--dark);
            line-height: 1.6;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: white;
            padding: 20px 0;
            margin-bottom: 30px;
        }

        h1 {
            font-size: 2rem;
            margin-bottom: 10px;
            font-weight: 600;
        }

        .subtitle {
            opacity: 0.9;
            font-size: 1.1rem;
        }

        .controls {
            background: white;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: var(--shadow);
        }

        .filter-section, .sort-section {
            margin-bottom: 20px;
        }

        .filter-group, .sort-group {
            display: flex;
            align-items: center;
            gap: 15px;
            flex-wrap: wrap;
        }

        label {
            font-weight: 500;
            color: var(--dark);
        }

        select, button {
            padding: 8px 12px;
            border-radius: 5px;
            border: 1px solid var(--border);
            background: white;
            cursor: pointer;
            transition: var(--transition);
        }

        select:focus, button:focus {
            outline: none;
            border-color: var(--primary);
        }

        button {
            background: var(--primary);
            color: white;
            border: none;
            font-weight: 500;
        }

        button:hover {
            background: var(--primary-dark);
        }

        button.secondary {
            background: var(--light);
            color: var(--dark);
        }

        button.secondary:hover {
            background: var(--border);
        }

        .comparison-tools {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }

        .offers-container {
            background: white;
            border-radius: 10px;
            box-shadow: var(--shadow);
            overflow: hidden;
        }

        .offer-list {
            width: 100%;
        }

        .offer-item {
            padding: 20px;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            transition: var(--transition);
            cursor: pointer;
        }

        .offer-item:hover {
            background: #f8f9fa;
        }

        .offer-item.selected {
            background: #e9f7fe;
            border-left: 4px solid var(--primary);
        }

        .offer-item:last-child {
            border-bottom: none;
        }

        .offer-checkbox {
            margin-right: 15px;
        }

        .offer-info {
            flex: 1;
        }

        .offer-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 10px;
            flex-wrap: wrap;
        }

        .fornitore {
            font-weight: 600;
            font-size: 1.1rem;
            color: var(--dark);
        }

        .nome-offerta {
            color: var(--primary);
            font-weight: 500;
        }

        .badges {
            display: flex;
            gap: 8px;
        }

        .badge {
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 0.8rem;
            font-weight: 500;
        }

        .badge.partner {
            background: var(--partner);
            color: white;
        }

        .badge.non-partner {
            background: var(--non-partner);
            color: white;
        }

        .badge.fisso {
            background: var(--fisso);
            color: white;
        }

        .badge.variabile {
            background: var(--variabile);
            color: white;
        }

        .offer-details {
            display: flex;
            gap: 20px;
            margin-top: 10px;
            flex-wrap: wrap;
        }

        .detail-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }

        .detail-label {
            font-size: 0.9rem;
            color: var(--gray);
        }

        .detail-value {
            font-weight: 500;
            color: var(--dark);
        }

        .price {
            font-size: 1.3rem;
            font-weight: 600;
            color: var(--accent);
        }

        .rating {
            color: #ffc107;
            font-weight: 500;
        }

        .reviews {
            color: var(--gray);
            font-size: 0.9rem;
        }

        .score {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 5px;
            background: #e9f7fe;
            color: var(--primary);
            font-weight: 600;
        }

        .comparison-section {
            margin-top: 30px;
        }

        .comparison-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }

        .comparison-grid {
            display: grid;
            grid-template-columns: 200px repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }

        .comparison column {
            grid-column: 1 / -1;
        }

        .comparison-row {
            display: contents;
        }

        .comparison-row > div {
            padding: 12px 15px;
            border: 1px solid var(--border);
            border-radius: 5px;
            background: white;
        }

        .comparison-row .label {
            font-weight: 600;
            color: var(--dark);
            background: var(--light);
        }

        .comparison-row .value {
            text-align: center;
        }

        .empty-state {
            text-align: center;
            padding: 30px;
            color: var(--gray);
        }

        @media (max-width: 768px) {
            .comparison-grid {
                grid-template-columns: 1fr;
            }

            .comparison-row > div:not(:first-child) {
                border-top: 1px solid var(--border);
            }

            .offer-item {
                flex-direction: column;
                align-items: flex-start;
            }

            .offer-checkbox {
                margin-bottom: 10px;
            }
        }

        .hidden {
            display: none;
        }
    </style>
</head>
<body>
    <header>
        <div class="container">
            <h1>Confronta Offerte Luce</h1>
            <p class="subtitle">Mercato libero - Consumo di referenza: 2700 kWh/anno</p>
        </div>
    </header>

    <div class="container">
        <div class="controls">
            <div class="filter-section">
                <h3>Filtra offerte</h3>
                <div class="filter-group">
                    <label for="tipo-filter">Tipo:</label>
                    <select id="tipo-filter">
                        <option value="all">Tutti</option>
                        <option value="fisso">Fisso</option>
                        <option value="variabile">Variabile</option>
                    </select>

                    <label for="partner-filter">Partner:</label>
                    <select id="partner-filter">
                        <option value="all">Tutti</option>
                        <option value="true">Solo Partner</option>
                        <option value="false">Solo Non-Partner</option>
                    </select>

                    <button id="reset-filters" class="secondary">Azzera filtri</button>
                </div>
            </div>

            <div class="sort-section">
                <h3>Ordina per</h3>
                <div class="sort-group">
                    <label for="sort-by">Ordina:</label>
                    <select id="sort-by">
                        <option value="stima">Stima mensile (crescente)</option>
                        <option value="stima-desc">Stima mensile (decrescente)</option>
                        <option value="punteggio">Punteggio editoriale (crescente)</option>
                        <option value="punteggio-desc">Punteggio editoriale (decrescente)</option>
                    </select>
                </div>
            </div>

            <div class="comparison-tools">
                <div>
                    <button id="confronta-btn" disabled>Confronta selezionate</button>
                </div>
                <div>
                    <span id="selected-count">Seleziona almeno 2 offerte per confrontarle</span>
                </div>
            </div>
        </div>

        <div class="offers-container">
            <div class="offer-list" id="offer-list">
                <!-- Offers will be dynamically inserted here -->
            </div>
        </div>

        <div class="comparison-section hidden" id="comparison-section">
            <div class="comparison-header">
                <h3>Confronta offerte</h3>
                <button id="close-comparison" class="secondary">Chiudi</button>
            </div>
            <div class="comparison-grid" id="comparison-grid">
                <!-- Comparison will be dynamically inserted here -->
            </div>
        </div>
    </div>

    <script>
        // Inline JSON data
        const data = {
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

        // State
        let filteredOffers = [...