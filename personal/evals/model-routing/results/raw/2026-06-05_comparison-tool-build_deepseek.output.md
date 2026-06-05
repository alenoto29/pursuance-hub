Here's a complete, self-contained HTML file for the energy offer comparison tool:

```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Offerte Energia | Papernest</title>
    <style>
        :root {
            --primary: #00a0e3;
            --primary-dark: #0078b4;
            --secondary: #ff7d00;
            --dark: #2d3748;
            --gray: #718096;
            --light-gray: #f7fafc;
            --border: #e2e8f0;
            --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            --radius: 8px;
            --transition: all 0.2s ease;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.5;
            color: var(--dark);
            background-color: #f5f7fa;
            padding: 0;
            margin: 0;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem 1rem;
        }

        header {
            text-align: center;
            margin-bottom: 2.5rem;
        }

        h1 {
            font-size: 2rem;
            font-weight: 700;
            color: var(--dark);
            margin-bottom: 0.5rem;
        }

        .subtitle {
            color: var(--gray);
            font-size: 1rem;
            max-width: 600px;
            margin: 0 auto;
        }

        .filters {
            display: flex;
            flex-wrap: wrap;
            gap: 1rem;
            margin-bottom: 2rem;
            background: white;
            padding: 1.5rem;
            border-radius: var(--radius);
            box-shadow: var(--shadow);
        }

        .filter-group {
            flex: 1;
            min-width: 200px;
        }

        .filter-group label {
            display: block;
            font-size: 0.875rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            color: var(--dark);
        }

        .filter-group select, .filter-group button {
            width: 100%;
            padding: 0.75rem;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            font-size: 0.875rem;
            background-color: white;
            cursor: pointer;
            transition: var(--transition);
        }

        .filter-group select:hover, .filter-group button:hover {
            border-color: var(--primary);
        }

        .filter-group select:focus, .filter-group button:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(0, 160, 227, 0.2);
        }

        .sort-options {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }

        .sort-btn {
            padding: 0.5rem 1rem;
            background-color: white;
            border: 1px solid var(--border);
            border-radius: var(--radius);
            font-size: 0.875rem;
            cursor: pointer;
            transition: var(--transition);
        }

        .sort-btn:hover {
            border-color: var(--primary);
            color: var(--primary);
        }

        .sort-btn.active {
            background-color: var(--primary);
            color: white;
            border-color: var(--primary);
        }

        .offers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2rem;
        }

        .offer-card {
            background: white;
            border-radius: var(--radius);
            overflow: hidden;
            box-shadow: var(--shadow);
            transition: var(--transition);
            position: relative;
            border: 1px solid var(--border);
        }

        .offer-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        }

        .offer-card.partner::before {
            content: "Partner";
            position: absolute;
            top: 0;
            right: 0;
            background-color: var(--secondary);
            color: white;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.25rem 0.75rem;
            border-bottom-left-radius: var(--radius);
        }

        .offer-header {
            padding: 1.5rem;
            border-bottom: 1px solid var(--border);
        }

        .offer-supplier {
            font-size: 0.875rem;
            color: var(--gray);
            margin-bottom: 0.25rem;
        }

        .offer-name {
            font-size: 1.125rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
            color: var(--dark);
        }

        .offer-type {
            display: inline-block;
            padding: 0.25rem 0.5rem;
            font-size: 0.75rem;
            font-weight: 600;
            border-radius: 4px;
            background-color: var(--light-gray);
            color: var(--dark);
        }

        .offer-type.fisso {
            background-color: #e6fffa;
            color: #38b2ac;
        }

        .offer-type.variabile {
            background-color: #ebf8ff;
            color: #3182ce;
        }

        .offer-price {
            padding: 1.5rem;
            border-bottom: 1px solid var(--border);
        }

        .price-label {
            font-size: 0.875rem;
            color: var(--gray);
            margin-bottom: 0.25rem;
        }

        .price-value {
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--dark);
        }

        .price-details {
            font-size: 0.875rem;
            color: var(--gray);
            margin-top: 0.25rem;
        }

        .offer-details {
            padding: 1.5rem;
        }

        .detail-row {
            display: flex;
            justify-content: space-between;
            margin-bottom: 1rem;
        }

        .detail-row:last-child {
            margin-bottom: 0;
        }

        .detail-label {
            font-size: 0.875rem;
            color: var(--gray);
        }

        .detail-value {
            font-size: 0.875rem;
            font-weight: 600;
            color: var(--dark);
        }

        .rating-stars {
            display: flex;
            align-items: center;
        }

        .stars {
            color: #f6ad55;
            margin-right: 0.5rem;
            letter-spacing: 0.1em;
        }

        .reviews-count {
            font-size: 0.75rem;
            color: var(--gray);
        }

        .score-bar {
            height: 8px;
            background-color: var(--light-gray);
            border-radius: 4px;
            margin-top: 0.25rem;
            overflow: hidden;
        }

        .score-fill {
            height: 100%;
            background-color: var(--primary);
            border-radius: 4px;
        }

        .compare-section {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background-color: white;
            padding: 1rem;
            box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
            transform: translateY(100%);
            transition: var(--transition);
            z-index: 100;
        }

        .compare-section.visible {
            transform: translateY(0);
        }

        .compare-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }

        .compare-title {
            font-weight: 600;
        }

        .compare-count {
            background-color: var(--primary);
            color: white;
            padding: 0.25rem 0.5rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            margin-left: 0.5rem;
        }

        .compare-close {
            background: none;
            border: none;
            font-size: 1.25rem;
            cursor: pointer;
            color: var(--gray);
        }

        .compare-items {
            display: flex;
            gap: 1rem;
            overflow-x: auto;
            padding-bottom: 0.5rem;
        }

        .compare-item {
            flex: 0 0 200px;
            background-color: var(--light-gray);
            border-radius: var(--radius);
            padding: 0.75rem;
            position: relative;
        }

        .compare-remove {
            position: absolute;
            top: -0.5rem;
            right: -0.5rem;
            width: 1.5rem;
            height: 1.5rem;
            background-color: var(--secondary);
            color: white;
            border: none;
            border-radius: 9999px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.75rem;
            cursor: pointer;
        }

        .compare-item-name {
            font-weight: 600;
            font-size: 0.875rem;
            margin-bottom: 0.25rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .compare-item-price {
            font-size: 1rem;
            font-weight: 700;
            color: var(--primary);
        }

        .compare-actions {
            display: flex;
            justify-content: flex-end;
            margin-top: 1rem;
        }

        .compare-btn {
            padding: 0.75rem 1.5rem;
            background-color: var(--primary);
            color: white;
            border: none;
            border-radius: var(--radius);
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
        }

        .compare-btn:hover {
            background-color: var(--primary-dark);
        }

        .compare-btn:disabled {
            background-color: var(--border);
            cursor: not-allowed;
        }

        .add-to-compare {
            width: 100%;
            padding: 0.75rem;
            background-color: white;
            border: 1px solid var(--primary);
            color: var(--primary);
            border-radius: 0 0 var(--radius) var(--radius);
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
        }

        .add-to-compare:hover {
            background-color: var(--primary);
            color: white;
        }

        .add-to-compare.added {
            background-color: var(--primary);
            color: white;
        }

        .no-results {
            text-align: center;
            padding: 3rem;
            background-color: white;
            border-radius: var(--radius);
            box-shadow: var(--shadow);
        }

        @media (max-width: 768px) {
            .offers-grid {
                grid-template-columns: 1fr;
            }
            
            .filters {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Confronta le offerte luce</h1>
            <p class="subtitle">Confronta le migliori offerte per il mercato libero e trova quella più adatta alle tue esigenze</p>
        </header>

        <div class="filters">
            <div class="filter-group">
                <label for="tipo-offerta">Tipo di offerta</label>
                <select id="tipo-offerta">
                    <option value="tutti">Tutte le offerte</option>
                    <option value="fisso">Prezzo fisso</option>
                    <option value="variabile">Prezzo variabile</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="partner">Partner Papernest</label>
                <select id="partner">
                    <option value="tutti">Tutti i fornitori</option>
                    <option value="si">Solo partner</option>
                    <option value="no">Non partner</option>
                </select>
            </div>
            <div class="filter-group">
                <label for="ordinamento">Ordina per</label>
                <select id="ordinamento">
                    <option value="prezzo">Prezzo più basso</option>
                    <option value="punteggio">Punteggio editoriale</option>
                    <option value="rating">Valutazione clienti</option>
                </select>
            </div>
        </div>

        <div class="sort-options">
            <button class="sort-btn active" data-sort="stima_mensile_eur">Prezzo mensile</button>
            <button class="sort-btn" data-sort="punteggio_editoriale">Punteggio editoriale</button>
        </div>

        <div class="offers-grid" id="offers-container">
            <!-- Offers will be inserted here by JavaScript -->
        </div>

        <div class="no-results" id="no-results" style="display: none;">
            <h3>Nessuna offerta trovata</h3>
            <p>Prova a modificare i filtri per vedere più risultati</p>
        </div>
    </div>

    <div class="compare-section" id="compare-section">
        <div class="compare-header">
            <div>
                <span class="compare-title">Confronta offerte</span>
                <span class="compare-count" id="compare-count">0</span>
            </div>
            <button class="compare-close" id="compare-close">×</button>
        </div>
        <div class="compare-items" id="compare-items">
            <!-- Compare items will be inserted here by JavaScript -->
        </div>
        <div class="compare-actions">
            <button class="compare-btn" id="compare-action" disabled>Confronta</button>
        </div>
    </div>

    <script>
        // Inline JSON data
        const energyData = {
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
                { "id": "edison-world", "fornitore": "Edison Energia", "nome_offerta": "Edison World Luce", "tipo": "fisso", "prezzo_kwh": 0.1530, "quota_fissa_anno": 84.0, "stima_mensile_eur": 49.4, "