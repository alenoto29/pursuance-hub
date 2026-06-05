I've created a standalone HTML tool that lets you compare Italian energy offers (fornitori energia) using the provided data, with filtering, sorting, and a side-by-side comparison view.
```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Comparatore Offerte Luce</title>
    <style>
        /* ===== RESET & BASE ===== */
        *,
        *::before,
        *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        html {
            font-size: 16px;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: #F4F7FB;
            color: #0F172A;
            line-height: 1.5;
            min-height: 100vh;
            padding: 0 0 3rem 0;
        }

        /* ===== HEADER ===== */
        .app-header {
            background: linear-gradient(135deg, #0D9488 0%, #0F766E 100%);
            color: #fff;
            padding: 2rem 1.5rem 1.75rem;
            position: relative;
            overflow: hidden;
        }
        .app-header::after {
            content: '';
            position: absolute;
            top: -60%;
            right: -10%;
            width: 400px;
            height: 400px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.04);
            pointer-events: none;
        }
        .app-header .inner {
            max-width: 1200px;
            margin: 0 auto;
            position: relative;
            z-index: 1;
        }
        .app-header h1 {
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .app-header h1 span {
            font-size: 1.6rem;
        }
        .app-header p {
            font-size: 1rem;
            opacity: 0.85;
            margin-top: 0.3rem;
            font-weight: 400;
            max-width: 480px;
        }
        .app-header .meta-badge {
            display: inline-block;
            margin-top: 0.75rem;
            background: rgba(255, 255, 255, 0.15);
            backdrop-filter: blur(4px);
            padding: 0.25rem 0.9rem;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 500;
            letter-spacing: 0.02em;
            border: 1px solid rgba(255, 255, 255, 0.10);
        }

        /* ===== CONTAINER ===== */
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 1.5rem;
        }

        /* ===== CONTROLS BAR ===== */
        .controls-bar {
            background: #fff;
            border-radius: 16px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 4px 12px rgba(0, 0, 0, 0.03);
            padding: 1.25rem 1.5rem;
            margin-top: -1rem;
            position: relative;
            z-index: 10;
            display: flex;
            flex-wrap: wrap;
            align-items: flex-end;
            gap: 1.25rem 2rem;
        }
        .controls-bar .filter-group {
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
        }
        .controls-bar .filter-group label {
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
        }
        .controls-bar .filter-buttons {
            display: flex;
            gap: 0.35rem;
        }
        .controls-bar .filter-buttons button {
            background: #F1F5F9;
            border: none;
            padding: 0.4rem 1rem;
            border-radius: 8px;
            font-size: 0.8rem;
            font-weight: 500;
            color: #475569;
            cursor: pointer;
            transition: all 0.2s ease;
            font-family: inherit;
        }
        .controls-bar .filter-buttons button:hover {
            background: #E2E8F0;
            color: #0F172A;
        }
        .controls-bar .filter-buttons button.active {
            background: #0D9488;
            color: #fff;
            box-shadow: 0 2px 6px rgba(13, 148, 136, 0.25);
        }
        .controls-bar .filter-buttons button.active:hover {
            background: #0F766E;
        }

        .controls-bar .sort-group {
            display: flex;
            flex-direction: column;
            gap: 0.35rem;
            margin-left: auto;
        }
        .controls-bar .sort-group label {
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
        }
        .controls-bar .sort-group select {
            background: #F1F5F9;
            border: none;
            padding: 0.4rem 2rem 0.4rem 1rem;
            border-radius: 8px;
            font-size: 0.8rem;
            font-weight: 500;
            color: #0F172A;
            cursor: pointer;
            font-family: inherit;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%23475569' d='M6 8L1 3h10z'/%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 0.75rem center;
            transition: background 0.2s ease;
        }
        .controls-bar .sort-group select:hover {
            background-color: #E2E8F0;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'%3E%3Cpath fill='%230F172A' d='M6 8L1 3h10z'/%3E%3C/svg%3E");
        }
        .controls-bar .sort-group select:focus {
            outline: 2px solid #0D9488;
            outline-offset: 2px;
        }

        /* ===== SELECTION BAR ===== */
        .selection-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #fff;
            border-radius: 14px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.03);
            padding: 0.85rem 1.5rem;
            margin-top: 1.25rem;
            border: 1px solid #E2E8F0;
        }
        .selection-bar .count {
            font-size: 0.9rem;
            font-weight: 500;
            color: #475569;
        }
        .selection-bar .count strong {
            color: #0F172A;
        }
        .selection-bar .compare-btn {
            background: #0D9488;
            color: #fff;
            border: none;
            padding: 0.5rem 1.6rem;
            border-radius: 10px;
            font-size: 0.85rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.25s ease;
            font-family: inherit;
            box-shadow: 0 2px 8px rgba(13, 148, 136, 0.20);
        }
        .selection-bar .compare-btn:hover:not(:disabled) {
            background: #0F766E;
            transform: translateY(-1px);
            box-shadow: 0 4px 14px rgba(13, 148, 136, 0.30);
        }
        .selection-bar .compare-btn:disabled {
            background: #CBD5E1;
            color: #94A3B8;
            cursor: not-allowed;
            box-shadow: none;
            transform: none;
        }
        .selection-bar .clear-btn {
            background: transparent;
            border: none;
            color: #94A3B8;
            font-size: 0.8rem;
            font-weight: 500;
            cursor: pointer;
            padding: 0.3rem 0.6rem;
            border-radius: 6px;
            transition: all 0.2s ease;
            font-family: inherit;
            margin-left: 0.75rem;
        }
        .selection-bar .clear-btn:hover {
            color: #EF4444;
            background: #FEF2F2;
        }

        /* ===== OFFERS GRID ===== */
        .offers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 1.25rem;
            margin-top: 1.25rem;
        }

        /* ===== OFFER CARD ===== */
        .offer-card {
            background: #fff;
            border-radius: 16px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 4px 12px rgba(0, 0, 0, 0.03);
            padding: 1.25rem 1.25rem 1.1rem;
            transition: all 0.25s ease;
            border: 2px solid transparent;
            position: relative;
            cursor: default;
            display: flex;
            flex-direction: column;
        }
        .offer-card:hover {
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06), 0 8px 24px rgba(0, 0, 0, 0.04);
            transform: translateY(-2px);
        }
        .offer-card.selected {
            border-color: #0D9488;
            background: #F0FDFA;
        }
        .offer-card .card-top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 0.5rem;
        }
        .offer-card .card-top .provider {
            font-size: 0.75rem;
            font-weight: 600;
            color: #64748B;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }
        .offer-card .card-top .select-wrap {
            flex-shrink: 0;
        }
        .offer-card .card-top .select-wrap input[type="checkbox"] {
            width: 1.2rem;
            height: 1.2rem;
            accent-color: #0D9488;
            cursor: pointer;
            border-radius: 4px;
            transition: all 0.15s ease;
        }
        .offer-card .offer-name {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0F172A;
            margin-top: 0.15rem;
            line-height: 1.3;
        }
        .offer-card .badges {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin-top: 0.5rem;
        }
        .offer-card .badge {
            font-size: 0.65rem;
            font-weight: 600;
            padding: 0.2rem 0.7rem;
            border-radius: 20px;
            letter-spacing: 0.02em;
            text-transform: uppercase;
        }
        .badge-fisso {
            background: #E0F2FE;
            color: #0369A1;
        }
        .badge-variabile {
            background: #FEF3C7;
            color: #B45309;
        }
        .badge-partner {
            background: #D1FAE5;
            color: #065F46;
        }
        .badge-non-partner {
            background: #F1F5F9;
            color: #475569;
        }

        .offer-card .price-block {
            display: flex;
            align-items: baseline;
            gap: 0.3rem;
            margin-top: 0.9rem;
            padding-top: 0.75rem;
            border-top: 1px solid #F1F5F9;
        }
        .offer-card .price-block .amount {
            font-size: 1.6rem;
            font-weight: 800;
            color: #0F172A;
            letter-spacing: -0.02em;
            line-height: 1;
        }
        .offer-card .price-block .unit {
            font-size: 0.8rem;
            color: #64748B;
            font-weight: 500;
        }
        .offer-card .price-block .label {
            font-size: 0.7rem;
            color: #94A3B8;
            font-weight: 500;
            margin-left: auto;
        }

        .offer-card .signals {
            display: flex;
            gap: 1rem;
            margin-top: 0.75rem;
            padding-top: 0.65rem;
            border-top: 1px solid #F1F5F9;
        }
        .offer-card .signals .signal {
            display: flex;
            flex-direction: column;
            gap: 0.05rem;
        }
        .offer-card .signals .signal .label {
            font-size: 0.6rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #94A3B8;
        }
        .offer-card .signals .signal .value {
            font-size: 0.85rem;
            font-weight: 600;
            color: #0F172A;
            display: flex;
            align-items: center;
            gap: 0.25rem;
        }
        .offer-card .signals .signal .value .stars {
            color: #F59E0B;
            font-size: 0.75rem;
            letter-spacing: 0.05em;
        }
        .offer-card .signals .signal .value .reviews {
            font-weight: 400;
            color: #64748B;
            font-size: 0.7rem;
        }
        .offer-card .signals .signal .score {
            font-size: 1.1rem;
            font-weight: 800;
            color: #0D9488;
            line-height: 1;
        }
        .offer-card .signals .signal .score-label {
            font-size: 0.6rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #94A3B8;
        }

        .offer-card .card-footer {
            margin-top: auto;
            padding-top: 0.65rem;
            font-size: 0.7rem;
            color: #94A3B8;
            display: flex;
            justify-content: space-between;
            border-top: 1px solid #F1F5F9;
            margin-top: 0.75rem;
        }
        .offer-card .card-footer span {
            font-weight: 500;
        }

        /* ===== COMPARISON VIEW ===== */
        .comparison-section {
            margin-top: 2rem;
            background: #fff;
            border-radius: 18px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.05);
            overflow: hidden;
            border: 1px solid #E2E8F0;
            display: none;
        }
        .comparison-section.visible {
            display: block;
            animation: fadeSlideUp 0.35s ease;
        }
        @keyframes fadeSlideUp {
            from {
                opacity: 0;
                transform: translateY(12px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        .comparison-section .comp-header {
            padding: 1.25rem 1.5rem 0.75rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid #F1F5F9;
        }
        .comparison-section .comp-header h2 {
            font-size: 1.1rem;
            font-weight: 700;
            color: #0F172A;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .comparison-section .comp-header h2 span {
            font-size: 1.2rem;
        }
        .comparison-section .comp-header .close-comp {
            background: transparent;
            border: none;
            color: #94A3B8;
            font-size: 1.2rem;
            cursor: pointer;
            padding: 0.2rem 0.5rem;
            border-radius: 6px;
            transition: all 0.2s ease;
            font-family: inherit;
        }
        .comparison-section .comp-header .close-comp:hover {
            background: #F1F5F9;
            color: #EF4444;
        }

        .comparison-table-wrap {
            overflow-x: auto;
            padding: 0 1.5rem 1.5rem;
        }
        .comparison-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0 0.5rem;
            min-width: 600px;
        }
        .comparison-table th {
            text-align: left;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            padding: 0.6rem 0.8rem 0.3rem;
            border-bottom: 2px solid #E2E8F0;
            white-space: nowrap;
        }
        .comparison-table th.offer-col {
            color: #0F172A;
            font-size: 0.8rem;
            font-weight: 700;
            text-transform: none;
            letter-spacing: 0;
        }
        .comparison-table td {
            padding: 0.5rem 0.8rem;
            font-size: 0.85rem;
            color: #1F2937;
            background: #FAFBFC;
            border-radius: 6px;
            vertical-align: middle;
        }
        .comparison-table td:first-child {
            font-weight: 600;
            color: #475569;
            background: transparent;
            white-space: nowrap;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.03em;
            color: #64748B;
        }
        .comparison-table td .best {
            color: #0D9488;
            font-weight: 700;
        }
        .comparison-table td .rating-display {
            display: flex;
            align-items: center;
            gap: 0.3rem;
        }
        .comparison-table td .rating-display .stars {
            color: #F59E0B;
            font-size: 0.8rem;
        }
        .comparison-table td .rating-display .reviews {
            font-size: 0.7rem;
            color: #94A3B8;
            font-weight: 400;
        }
        .comparison-table td .score-display {
            font-weight: 700;
            color: #0D9488;
            font-size: 1rem;
        }
        .comparison-table .partner-yes {
            color: #065F46;
            font-weight: 600;
        }
        .comparison-table .partner-no {
            color: #94A3B8;
        }

        /* ===== EMPTY STATE ===== */
        .empty-state {
            text-align: center;
            padding: 3rem 1.5rem;
            color: #94A3B8;
        }
        .empty-state .icon {
            font-size: 2.5rem;
            margin-bottom: 0.75rem;
        }
        .empty-state p {
            font-size: 0.95rem;
            max-width: 360px;
            margin: 0 auto;
        }

        /* ===== RESPONSIVE ===== */
        @media (max-width: 768px) {
            .app-header h1 {
                font-size: 1.4rem;
            }
            .app-header p {
                font-size: 0.85rem;
            }
            .controls-bar {
                flex-direction: column;
                align-items: stretch;
                gap: 1rem;
                padding: 1rem 1.25rem;
                margin-top: -0.5rem;
            }
            .controls-bar .sort-group {
                margin-left: 0;
            }
            .controls-bar .filter-group .filter-buttons {
                flex-wrap: wrap;
            }
            .selection-bar {
                flex-wrap: wrap;
                gap: 0.75rem;
                padding: 0.75rem 1.25rem;
            }
            .selection-bar .right-group {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                margin-left: auto;
            }
            .offers-grid {
                grid-template-columns: 1fr;
                gap: 1rem;
            }
            .comparison-table-wrap {
                padding: 0 1rem 1rem;
            }
            .comparison-table td,
            .comparison-table th {
                padding: 0.4rem 0.6rem;
                font-size: 0.75rem;
            }
            .comparison-section .comp-header {
                padding: 1rem 1.25rem 0.5rem;
                flex-wrap: wrap;
                gap: 0.5rem;
            }
            .container {
                padding: 0 1rem;
            }
        }

        @media (max-width: 480px) {
            .app-header {
                padding: 1.25rem 1rem 1.25rem;
            }
            .app-header h1 {
                font-size: 1.2rem;
            }
            .controls-bar .filter-buttons button {
                font-size: 0.7rem;
                padding: 0.3rem 0.7rem;
            }
            .offer-card .price-block .amount {
                font-size: 1.3rem;
            }
            .offer-card .signals {
                flex-wrap: wrap;
                gap: 0.5rem;
            }
        }

        /* ===== UTILITY ===== */
        .sr-only {
            position: absolute;
            width: 1px;
            height: 1px;
            padding: 0;
            margin: -1px;
            overflow: hidden;
            clip: rect(0, 0, 0, 0);
            border: 0;
        }
    </style>
</head>
<body>

    <!-- ===== HEADER ===== -->
    <header class="app-header">
        <div class="inner">
            <h1><span>⚡</span> Comparatore Offerte Luce</h1>
            <p>Confronta le migliori offerte del mercato libero. Dati aggiornati al 4 giugno 2026.</p>
            <span class="meta-badge">📊 2700 kWh/anno · Mercato libero</span>
        </div>
    </header>

    <!-- ===== MAIN ===== -->
    <main class="container">

        <!-- Controls -->
        <section class="controls-bar" aria-label="Filtri e ordinamento">
            <div class="filter-group">
                <label for="filter-tipo">Tipo</label>
                <div class="filter-buttons" id="filter-tipo" role="group" aria-label="Filtro tipo">
                    <button data-filter="tipo" value="all" class="active">Tutti</button>
                    <button data-filter="tipo" value="fisso">Fisso</button>
                    <button data-filter="tipo" value="variabile">Variabile</button>
                </div>
            </div>

            <div class="filter-group">
                <label for="filter-partner">Partner</label>
                <div class="filter-buttons" id="filter-partner" role="group" aria-label="Filtro partner">
                    <button data-filter="partner" value="all" class="active">Tutti</button>
                    <button data-filter="partner" value="true">Partner</button>
                    <button data-filter="partner" value="false">Non partner</button>
                </div>
            </div>

            <div class="sort-group">
                <label for="sort-select">Ordina per</label>
                <select id="sort-select">
                    <option value="stima_mensile_asc">Stima mensile ↑</option>
                    <option value="stima_mensile_desc">Stima mensile ↓</option>
                    <option value="punteggio_editoriale_desc">Punteggio editoriale ↓</option>
                    <option value="punteggio_editoriale_asc">Punteggio editoriale ↑</option>
                </select>
            </div>
        </section>

        <!-- Selection bar -->
        <section class="selection-bar" aria-label="Selezione offerte">
            <div class="count">
                <span id="selected-count">0</span> offerte selezionate
            </div>
            <div class="right-group">
                <button class="clear-btn" id="clear-selection" title="Deseleziona tutte">✕ Deseleziona</button>
                <button class="compare-btn" id="compare-btn" disabled>Confronta</button>
            </div>
        </section>

        <!-- Offers grid -->
        <section class="offers-grid" id="offers-grid" aria-label="Elenco offerte">
            <!-- JS riempie -->
        </section>

        <!-- Comparison view -->
        <section class="comparison-section" id="comparison-section" aria-label="Confronto dettagliato">
            <div class="comp-header">
                <h2><span>📋</span> Confronto offerte</h2>
                <button class="close-comp" id="close-comp" aria-label="Chiudi confronto">✕</button>
            </div>
            <div class="comparison-table-wrap">
                <table class="comparison-table" id="comparison-table">
                    <!-- JS riempie -->
                </table>
            </div>
        </section>

    </main>

    <script>
        // ===== DATA =====
        const DATA = {
            "meta": {
                "commodity": "luce",
                "mercato": "libero",
                "consumo_riferimento_kwh_anno": 2700,
                "indice_variabile": "PUN",
                "generato": "2026-06-04",
                "fonte": "SYNTHETIC"
            },
            "offerte": [{
                "id": "a2a-placet-fissa",
                "fornitore": "A2A Energia",
                "nome_offerta": "A2A PLACET Fissa Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1910,
                "quota_fissa_anno": 144.0,
                "stima_mensile_eur": 56.4,
                "partner": true,
                "rating": 3.9,
                "n_recensioni": 1240,
                "punteggio_editoriale": 70
            }, {
                "id": "enel-flex",
                "fornitore": "Enel Energia",
                "nome_offerta": "Enel Flex Luce",
                "tipo": "variabile",
                "prezzo_kwh": 0.0420,
                "quota_fissa_anno": 96.0,
                "stima_mensile_eur": 47.1,
                "partner": true,
                "rating": 3.5,
                "n_recensioni": 5310,
                "punteggio_editoriale": 62
            }, {
                "id": "eni-fisso",
                "fornitore": "Eni Plenitude",
                "nome_offerta": "Plenitude Fixa Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1450,
                "quota_fissa_anno": 120.0,
                "stima_mensile_eur": 49.8,
                "partner": true,
                "rating": 4.1,
                "n_recensioni": 2870,
                "punteggio_editoriale": 74
            }, {
                "id": "iren-fissa",
                "fornitore": "Iren Mercato",
                "nome_offerta": "Iren Fissa Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1680,
                "quota_fissa_anno": 108.0,
                "stima_mensile_eur": 52.7,
                "partner": false,
                "rating": 3.4,
                "n_recensioni": 1980,
                "punteggio_editoriale": 64
            }, {
                "id": "edison-world",
                "fornitore": "Edison Energia",
                "nome_offerta": "Edison World Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1530,
                "quota_fissa_anno": 84.0,
                "stima_mensile_eur": 49.4,
                "partner": true,
                "rating": 3.7,
                "n_recensioni": 3420,
                "punteggio_editoriale": 78
            }, {
                "id": "sorgenia-next",
                "fornitore": "Sorgenia",
                "nome_offerta": "Next Energy Luce",
                "tipo": "variabile",
                "prezzo_kwh": 0.0380,
                "quota_fissa_anno": 0.0,
                "stima_mensile_eur": 44.9,
                "partner": true,
                "rating": 4.0,
                "n_recensioni": 2110,
                "punteggio_editoriale": 75
            }, {
                "id": "octopus-fissa12",
                "fornitore": "Octopus Energy",
                "nome_offerta": "Octopus Fissa 12M",
                "tipo": "fisso",
                "prezzo_kwh": 0.1390,
                "quota_fissa_anno": 72.0,
                "stima_mensile_eur": 46.7,
                "partner": true,
                "rating": 4.3,
                "n_recensioni": 1560,
                "punteggio_editoriale": 81
            }, {
                "id": "dolomiti-fissa",
                "fornitore": "Dolomiti Energia",
                "nome_offerta": "Dolomiti Fissa Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1610,
                "quota_fissa_anno": 90.0,
                "stima_mensile_eur": 51.0,
                "partner": false,
                "rating": 3.8,
                "n_recensioni": 870,
                "punteggio_editoriale": 66
            }, {
                "id": "estra-casa",
                "fornitore": "Estra Energie",
                "nome_offerta": "Estra Casa Luce",
                "tipo": "variabile",
                "prezzo_kwh": 0.0450,
                "quota_fissa_anno": 96.0,
                "stima_mensile_eur": 47.9,
                "partner": false,
                "rating": 3.2,
                "n_recensioni": 640,
                "punteggio_editoriale": 58
            }, {
                "id": "illumia-relax",
                "fornitore": "Illumia",
                "nome_offerta": "Illumia Relax Luce",
                "tipo": "fisso",
                "prezzo_kwh": 0.1490,
                "quota_fissa_anno": 78.0,
                "stima_mensile_eur": 48.3,
                "partner": true,
                "rating": 3.6,
                "n_recensioni": 1120,
                "punteggio_editoriale": 69
            }]
        };

        const offerte = DATA.offerte;

        // ===== STATE =====
        let selectedIds = new Set();
        let currentFilterTipo = 'all';
        let currentFilterPartner = 'all';
        let currentSort = 'stima_mensile_asc';

        // ===== DOM REFS =====
        const grid = document.getElementById('offers-grid');
        const selectedCountEl = document.getElementById('selected-count');
        const compareBtn = document.getElementById('compare-btn');
        const clearBtn = document.getElementById('clear-selection');
        const compSection = document.getElementById('comparison-section');
        const compTable = document.getElementById('comparison-table');
        const closeComp = document.getElementById('close-comp');
        const sortSelect = document.getElementById('sort-select');

        // ===== HELPERS =====
        function formatEur(v) {
            return v.toFixed(1).replace('.', ',') + ' €';
        }

        function formatRatingStars(rating) {
            const full = Math.floor(rating);
            const half = rating - full >= 0.5 ? 1 : 0;
            let s = '';
            for (let i = 0; i < full; i++) s += '★';
            if (half) s += '½';
            const empty = 5 - full - half;
            for (let i = 0; i < empty; i++) s += '☆';
            return s;
        }

        function formatNum(n) {
            return n.toLocaleString('it-IT');
        }

        function getFilteredAndSorted() {
            let list = [...offerte];

            // filter tipo
            if (currentFilterTipo !== 'all') {
                list = list.filter(o => o.tipo === currentFilterTipo);
            }
            // filter partner
            if (currentFilterPartner !== 'all') {
                const isPartner = currentFilterPartner === 'true';
                list = list.filter(o => o.partner === isPartner);
            }

            // sort
            const [field, dir] = currentSort.split('_');
            const asc = dir === 'asc';
            list.sort((a, b) => {
                let va, vb;
                if (field === 'stima') {
                    va = a.stima_mensile_eur;
                    vb = b.stima_mensile_eur;
                } else if (field === 'punteggio') {
                    va = a.punteggio_editoriale;
                    vb = b.punteggio_editoriale;
                } else {
                    va = a.stima_mensile_eur;
                    vb = b.stima_mensile_eur;
                }
                return asc ? va - vb : vb - va;
            });

            return list;
        }

        // ===== RENDER GRID =====
        function renderGrid() {
            const list = getFilteredAndSorted();
            if (list.length === 0) {
                grid.innerHTML = `
              <div class="empty-state" style="grid-column:1/-1;">
                <div class="icon">🔍</div>
                <p>Nessuna offerta corrisponde ai filtri selezionati. Prova a modificare i criteri.</p>
              </div>
            `;
                return;
            }

            let html = '';
            for (const o of list) {
                const isSelected = selectedIds.has(o.id);
                const tipoBadge = o.tipo === 'fisso' ?
                    '<span class="badge badge-fisso">Fisso</span>' :
                    '<span class="badge badge-variabile">Variabile</span>';
                const partnerBadge = o.partner ?
                    '<span class="badge badge-partner">Partner</span>' :
                    '<span class="badge badge-non-partner">Non partner</span>';
                const stars = formatRatingStars(o.rating);

                html += `
              <div class="offer-card ${isSelected ? 'selected' : ''}" data-id="${o.id}">
                <div class="card-top">
                  <span class="provider">${o.fornitore}</span>
                  <div class="select-wrap">
                    <input type="checkbox" class="select-check" data-id="${o.id}" ${isSelected ? 'checked' : ''} aria-label="Seleziona ${o.nome_offerta}" />
                  </div>
                </div>
                <div class="offer-name">${o.nome_offerta}</div>
                <div class="badges">${tipoBadge} ${partnerBadge}</div>

                <div class="price-block">
                  <span class="amount">${o.stima_mensile_eur.toFixed(1).replace('.',',')}</span>
                  <span class="unit">€/mese</span>
                  <span class="label">stima mensile</span>
                </div>

                <div class="signals">
                  <div class="signal">
                    <span class="label">Recensioni</span>
                    <span class="value">
                      <span class="stars">${stars}</span>
                      <span class="reviews">${formatNum(o.n_recensioni)}</span>
                    </span>
                  </div>
                  <div class="signal" style="margin-left:auto;text-align:right;">
                    <span class="label">Punteggio</span>
                    <span class="score">${o.punteggio_editoriale}</span>
                    <span class="score-label">/100</span>
                  </div>
                </div>

                <div class="card-footer">
                  <span>${o.prezzo_kwh.toFixed(4).replace('.',',')} €/kWh</span>
                  <span>${o.quota_fissa_anno.toFixed(0).replace('.',',')} €/anno fissi</span>
                </div>
              </div>
            `;
            }
            grid.innerHTML = html;

            // Attach checkbox events
            document.querySelectorAll('.select-check').forEach(cb => {
                cb.addEventListener('change', function(e) {
                    const id = this.dataset.id;
                    if (this.checked) {
                        selectedIds.add(id);
                    } else {
                        selectedIds.delete(id);
                    }
                    updateSelectionUI();
                    // update card highlight
                    const card = this.closest('.offer-card');
                    if (card) {
                        card.classList.toggle('selected', this.checked);
                    }
                });
            });

            // Click on card to toggle (except clicks on checkbox itself)
            document.querySelectorAll('.offer-card').forEach(card => {
                card.addEventListener('click', function(e) {
                    if (e.target.closest('.select-wrap')) return;
                    const cb = this.querySelector('.select-check');
                    if (cb) {
                        cb.checked = !cb.checked;
                        cb.dispatchEvent(new Event('change'));
                    }
                });
            });
        }

        // ===== UPDATE SELECTION UI =====
        function updateSelectionUI() {
            const count = selectedIds.size;
            selectedCountEl.textContent = count;
            compareBtn.disabled = count < 2;
            // Also update checkboxes in grid if they exist
            document.querySelectorAll('.select-check').forEach(cb => {
                const id = cb.dataset.id;
                const shouldBe = selectedIds.has(id);
                if (cb.checked !== shouldBe) {
                    cb.checked = shouldBe;
                    const card = cb.closest('.offer-card');
                    if (card) card.classList.toggle('selected', shouldBe);
                }
            });
        }

        // ===== COMPARISON =====
        function buildComparison() {
            const ids = Array.from(selectedIds);
            if (ids.length < 2) {
                compSection.classList.remove('visible');
                return;
            }
            const offers = ids.map(id => offerte.find(o => o.id === id)).filter(Boolean);
            if (offers.length < 2) {
                compSection.classList.remove('visible');
                return;
            }

            // Find best values for highlighting
            const bestPrice = Math.min(...offers.map(o => o.stima_mensile_eur));
            const bestScore = Math.max(...offers.map(o => o.punteggio_editoriale));
            const bestRating = Math.max(...offers.map(o => o.rating));

            let html = `
            <thead>
              <tr>
                <th style="width:140px;">Dettaglio</th>
                ${offers.map(o => `<th class="offer-col">${o.fornitore}<br><span style="font-weight:400;font-size:0.7rem;color:#64748B;">${o.nome_offerta}</span></th>`).join('')}
              </tr>
            </thead>
            <tbody>
          `;

            // Row: Tipo
            html += `<tr><td>Tipo</td>`;
            for (const o of offers) {
                html += `<td>${o.tipo === 'fisso' ? 'Fisso' : 'Variabile'}</td>`;
            }
            html += `</tr>`;

            // Row: Partner
            html += `<tr><td>Partner</td>`;
            for (const o of offers) {
                html += `<td class="${o.partner ? 'partner-yes' : 'partner-no'}">${o.partner ? '✓ Partner' : '—'}</td>`;
            }
            html += `</tr>`;

            // Row: Prezzo kWh
            html += `<tr><td>Prezzo kWh</td>`;
            for (const o of offers) {
                html += `<td>${o.prezzo_kwh.toFixed(4).replace('.',',')} €</td>`;
            }
            html += `</tr>`;

            // Row: Quota fissa anno
            html += `<tr><td>Quota fissa/anno</td>`;
            for (const o of offers) {
                html += `<td>${o.quota_fissa_anno.toFixed(0).replace('.',',')} €</td>`;
            }
            html += `</tr>`;

            // Row: Stima mensile
            html += `<tr><td>Stima mensile</td>`;
            for (const o of offers) {
                const isBest = o.stima_mensile_eur === bestPrice;
                html += `<td><span class="${isBest ? 'best' : ''}">${o.stima_mensile_eur.toFixed(1).replace('.',',')} €/mese</span></td>`;
            }
            html += `</tr>`;

            // Row: Rating
            html += `<tr><td>Rating</td>`;
            for (const o of offers) {
                const isBest = o.rating === bestRating;
                const stars = formatRatingStars(o.rating);
                html += `<td><div class="rating-display"><span class="stars">${stars}</span> <span class="${isBest ? 'best' : ''}">${o.rating.toFixed(1)}</span> <span class="reviews">(${formatNum(o.n_recensioni)})</span></div></td>`;
            }
            html += `</tr>`;

            // Row: Punteggio editoriale
            html += `<tr><td>Punteggio editoriale</td>`;
            for (const o of offers) {
                const isBest = o.punteggio_editoriale === bestScore;
                html += `<td><span class="score-display ${isBest ? 'best' : ''}">${o.punteggio_editoriale}</span> /100</td>`;
            }
            html += `</tr>`;

            html += `</tbody>`;
            compTable.innerHTML = html;
            compSection.classList.add('visible');
        }

        // ===== EVENT HANDLERS =====

        // Filter buttons
        document.querySelectorAll('[data-filter]').forEach(btn => {
            btn.addEventListener('click', function() {
                const group = this.dataset.filter;
                const value = this.value;
                // Deactivate siblings
                const parent = this.closest('.filter-buttons');
                parent.querySelectorAll('button').forEach(b => b.classList.remove('active'));
                this.classList.add('active');

                if (group === 'tipo') {
                    currentFilterTipo = value;
                } else if (group === 'partner') {
                    currentFilterPartner = value;
                }
                renderGrid();
                // If comparison is open, close it
                compSection.classList.remove('visible');
            });
        });

        // Sort
        sortSelect.addEventListener('change', function() {
            currentSort = this.value;
            renderGrid();
            compSection.classList.remove('visible');
        });

        // Compare button
        compareBtn.addEventListener('click', function() {
            if (selectedIds.size < 2) return;
            buildComparison();
        });

        // Close comparison
        closeComp.addEventListener('click', function() {
            compSection.classList.remove('visible');
        });

        // Clear selection
        clearBtn.addEventListener('click', function() {
            selectedIds.clear();
            updateSelectionUI();
            // uncheck all
            document.querySelectorAll('.select-check').forEach(cb => {
                cb.checked = false;
                const card = cb.closest('.offer-card');
                if (card) card.classList.remove('selected');
            });
            compSection.classList.remove('visible');
        });

        // ===== INIT =====
        renderGrid();
        updateSelectionUI();

        // If user clicks outside comparison, we keep it open until closed manually
        // Keyboard: Escape closes comparison
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape' && compSection.classList.contains('visible')) {
                compSection.classList.remove('visible');
            }
        });
    </script>

</body>
</html>
```
### Compare Tool

Here’s how the comparison tool works and what you can do with it:

- **Filter & Sort Controls** – Use the top bar to narrow down offers by type (Fisso/Variabile) and partner status. You can also sort the list by monthly estimate or editorial score, in ascending or descending order.
- **Select Offers for Comparison** – Each offer card has a checkbox. Click a card or its checkbox to select it. The selection bar shows how many offers you’ve chosen and enables the “Confronta” button once you pick at least two.
- **Side-by-Side Comparison** – Click “Confronta” to open a detailed table that compares your selected offers across key metrics: price per kWh, fixed annual fee, monthly estimate, rating (with star visualization and review count), and editorial score. The best values in each row are highlighted in teal.
- **All Signals Visible** – Every offer card displays its monthly estimate, rating with review count, and editorial score. The comparison table also shows all three signals, ensuring you can evaluate price, user feedback, and editorial quality at a glance.