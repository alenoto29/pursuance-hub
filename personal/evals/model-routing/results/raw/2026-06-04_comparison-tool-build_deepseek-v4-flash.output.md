I've created a standalone HTML tool that lets you compare Italian energy offers (Fornitori energia) using the provided data bundle.
```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Comparatore Offerte Energia</title>
    <style>
        /* ===== RESET & BASE ===== */
        *,
        *::before,
        *::after {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        :root {
            --navy: #1a1a2e;
            --coral: #e85d3a;
            --coral-light: #fdf0ec;
            --coral-dark: #cc4a2a;
            --warm-bg: #faf7f4;
            --warm-card: #ffffff;
            --warm-off: #f5f0eb;
            --text: #2d2d2d;
            --text-light: #6b6b6b;
            --text-muted: #9a9490;
            --border: #e0d6cf;
            --shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
            --shadow-hover: 0 12px 40px rgba(0, 0, 0, 0.10);
            --radius: 16px;
            --radius-sm: 10px;
            --radius-xs: 6px;
            --font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            --transition: 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            --max-width: 1280px;
        }
        html {
            font-size: 16px;
            scroll-behavior: smooth;
        }
        body {
            font-family: var(--font);
            background: var(--warm-bg);
            color: var(--text);
            line-height: 1.5;
            padding: 0;
            min-height: 100vh;
        }
        a {
            color: var(--coral);
            text-decoration: none;
        }
        img {
            max-width: 100%;
            display: block;
        }
        button {
            font-family: inherit;
            cursor: pointer;
            border: none;
            background: none;
            font-size: inherit;
        }
        /* ===== LAYOUT ===== */
        .app-container {
            max-width: var(--max-width);
            margin: 0 auto;
            padding: 0 24px 60px;
        }
        /* ===== HEADER ===== */
        .app-header {
            padding: 32px 0 20px;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px 20px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 28px;
        }
        .app-header__brand {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .app-header__icon {
            width: 44px;
            height: 44px;
            background: var(--coral);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-size: 22px;
            flex-shrink: 0;
        }
        .app-header__title {
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--navy);
            line-height: 1.2;
        }
        .app-header__sub {
            font-size: 0.9rem;
            color: var(--text-light);
            font-weight: 400;
            margin-top: 2px;
        }
        .app-header__badge {
            background: var(--warm-off);
            padding: 6px 16px;
            border-radius: 40px;
            font-size: 0.8rem;
            color: var(--text-light);
            font-weight: 500;
            letter-spacing: 0.01em;
            border: 1px solid var(--border);
            white-space: nowrap;
        }
        /* ===== CONTROLS BAR ===== */
        .controls-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 16px 24px;
            align-items: center;
            padding: 16px 0 20px;
        }
        .filter-group {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 8px;
        }
        .filter-group__label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-muted);
            margin-right: 4px;
        }
        .filter-btn {
            padding: 6px 16px;
            border-radius: 40px;
            font-size: 0.82rem;
            font-weight: 500;
            background: var(--warm-off);
            color: var(--text-light);
            border: 1px solid var(--border);
            transition: var(--transition);
            user-select: none;
        }
        .filter-btn:hover {
            background: #eae2da;
        }
        .filter-btn--active {
            background: var(--navy);
            color: #fff;
            border-color: var(--navy);
        }
        .filter-btn--active:hover {
            background: #2a2a42;
        }
        .filter-btn--accent-active {
            background: var(--coral);
            color: #fff;
            border-color: var(--coral);
        }
        .filter-btn--accent-active:hover {
            background: var(--coral-dark);
        }

        .sort-group {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-left: auto;
        }
        .sort-group label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: var(--text-muted);
        }
        .sort-select {
            padding: 6px 32px 6px 14px;
            border-radius: 40px;
            font-size: 0.82rem;
            font-weight: 500;
            background: var(--warm-card);
            color: var(--text);
            border: 1px solid var(--border);
            outline: none;
            cursor: pointer;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath fill='%236b6b6b' d='M6 8L0 0h12z'/%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 12px center;
            transition: var(--transition);
            min-width: 180px;
        }
        .sort-select:focus {
            border-color: var(--coral);
            box-shadow: 0 0 0 3px rgba(232, 93, 58, 0.15);
        }

        .results-count {
            font-size: 0.82rem;
            color: var(--text-muted);
            font-weight: 400;
            white-space: nowrap;
        }
        /* ===== OFFER GRID ===== */
        .offer-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
            margin-top: 6px;
        }
        /* ===== OFFER CARD ===== */
        .offer-card {
            background: var(--warm-card);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            padding: 20px 20px 18px;
            transition: var(--transition);
            border: 1px solid transparent;
            position: relative;
            display: flex;
            flex-direction: column;
        }
        .offer-card:hover {
            box-shadow: var(--shadow-hover);
            border-color: var(--border);
            transform: translateY(-2px);
        }
        .offer-card--selected {
            border-color: var(--coral);
            box-shadow: 0 0 0 2px var(--coral), var(--shadow-hover);
        }
        .offer-card__top {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            gap: 8px;
            margin-bottom: 10px;
        }
        .offer-card__provider {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
        }
        .offer-card__badges {
            display: flex;
            gap: 6px;
            flex-wrap: wrap;
            justify-content: flex-end;
        }
        .badge {
            font-size: 0.65rem;
            font-weight: 600;
            padding: 2px 10px;
            border-radius: 40px;
            letter-spacing: 0.02em;
            text-transform: uppercase;
            border: 1px solid;
        }
        .badge--fisso {
            background: #e8f0fe;
            color: #1a5bbf;
            border-color: #c5d9f9;
        }
        .badge--variabile {
            background: #fef3e8;
            color: #b86a1a;
            border-color: #fce2c5;
        }
        .badge--partner {
            background: #e6f7ee;
            color: #1a7f4a;
            border-color: #b8e6cc;
        }
        .badge--non-partner {
            background: #f5f0eb;
            color: #7a6e64;
            border-color: #ddd5cc;
        }
        .offer-card__name {
            font-size: 1.1rem;
            font-weight: 700;
            color: var(--navy);
            line-height: 1.3;
            margin-bottom: 2px;
        }
        .offer-card__desc {
            font-size: 0.82rem;
            color: var(--text-light);
            margin-bottom: 14px;
            line-height: 1.4;
        }
        .offer-card__price {
            font-size: 2rem;
            font-weight: 700;
            color: var(--navy);
            letter-spacing: -0.02em;
            line-height: 1;
            margin-bottom: 2px;
        }
        .offer-card__price-unit {
            font-size: 0.8rem;
            font-weight: 400;
            color: var(--text-muted);
            margin-left: 4px;
        }
        .offer-card__price-label {
            font-size: 0.7rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.03em;
            margin-bottom: 12px;
        }
        /* Scores row */
        .offer-card__scores {
            display: flex;
            gap: 16px;
            padding: 12px 0;
            border-top: 1px solid var(--warm-off);
            border-bottom: 1px solid var(--warm-off);
            margin-bottom: 12px;
            flex-wrap: wrap;
        }
        .score-item {
            display: flex;
            align-items: center;
            gap: 6px;
            font-size: 0.82rem;
        }
        .score-item__value {
            font-weight: 700;
            color: var(--text);
        }
        .score-item__label {
            color: var(--text-muted);
            font-size: 0.72rem;
        }
        .score-item__stars {
            display: flex;
            gap: 1px;
            color: #f5b342;
            font-size: 0.85rem;
            letter-spacing: 1px;
        }
        .score-item__reviews {
            color: var(--text-muted);
            font-size: 0.72rem;
        }
        .score-item--editoriale {
            background: var(--coral-light);
            padding: 2px 12px 2px 10px;
            border-radius: 40px;
            font-weight: 600;
            color: var(--coral-dark);
        }
        .score-item--editoriale .score-item__value {
            color: var(--coral-dark);
        }
        /* Compare checkbox */
        .offer-card__actions {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-top: auto;
            padding-top: 4px;
        }
        .compare-check {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.8rem;
            color: var(--text-light);
            cursor: pointer;
            user-select: none;
        }
        .compare-check input[type="checkbox"] {
            width: 18px;
            height: 18px;
            accent-color: var(--coral);
            cursor: pointer;
            border-radius: 4px;
            flex-shrink: 0;
        }
        .compare-check input[type="checkbox"]:focus-visible {
            outline: 2px solid var(--coral);
            outline-offset: 2px;
        }
        .offer-card__partner-tag {
            font-size: 0.7rem;
            font-weight: 500;
            color: var(--text-muted);
        }
        /* ===== COMPARISON PANEL ===== */
        .comparison-panel {
            display: none;
            margin-top: 36px;
            background: var(--warm-card);
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
            padding: 24px 20px 20px;
            overflow-x: auto;
            animation: fadeSlideUp 0.35s ease;
        }
        .comparison-panel--visible {
            display: block;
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
        .comparison-panel__header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            flex-wrap: wrap;
            margin-bottom: 20px;
        }
        .comparison-panel__title {
            font-size: 1.15rem;
            font-weight: 700;
            color: var(--navy);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .comparison-panel__title-count {
            background: var(--coral);
            color: #fff;
            font-size: 0.7rem;
            font-weight: 700;
            padding: 1px 10px;
            border-radius: 40px;
            min-width: 24px;
            text-align: center;
        }
        .comparison-panel__clear {
            font-size: 0.8rem;
            color: var(--text-muted);
            padding: 6px 16px;
            border-radius: 40px;
            border: 1px solid var(--border);
            background: var(--warm-off);
            transition: var(--transition);
        }
        .comparison-panel__clear:hover {
            background: #eae2da;
            color: var(--text);
        }
        .comparison-table-wrap {
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
        }
        .comparison-table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            min-width: 600px;
            font-size: 0.85rem;
        }
        .comparison-table th,
        .comparison-table td {
            padding: 12px 16px;
            text-align: center;
            border-bottom: 1px solid var(--warm-off);
            vertical-align: middle;
        }
        .comparison-table th {
            font-weight: 600;
            color: var(--text-muted);
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            background: var(--warm-off);
            border-bottom: 2px solid var(--border);
        }
        .comparison-table th:first-child {
            text-align: left;
            border-radius: var(--radius-xs) 0 0 0;
        }
        .comparison-table th:last-child {
            border-radius: 0 var(--radius-xs) 0 0;
        }
        .comparison-table td:first-child {
            text-align: left;
            font-weight: 500;
            color: var(--text-light);
            background: var(--warm-bg);
            font-size: 0.78rem;
            white-space: nowrap;
        }
        .comparison-table tr:last-child td {
            border-bottom: none;
        }
        .comparison-table .cmp-provider {
            font-weight: 700;
            color: var(--navy);
            font-size: 0.95rem;
        }
        .comparison-table .cmp-offer {
            color: var(--text-light);
            font-size: 0.8rem;
        }
        .comparison-table .cmp-price {
            font-weight: 700;
            font-size: 1.2rem;
            color: var(--navy);
        }
        .comparison-table .cmp-score {
            font-weight: 700;
            color: var(--coral-dark);
            background: var(--coral-light);
            padding: 2px 12px;
            border-radius: 40px;
            display: inline-block;
        }
        .comparison-table .cmp-rating {
            font-weight: 600;
        }
        .comparison-table .cmp-reviews {
            color: var(--text-muted);
            font-size: 0.75rem;
        }
        .comparison-table .cmp-badge-wrap {
            display: flex;
            gap: 4px;
            justify-content: center;
            flex-wrap: wrap;
        }
        .comparison-table .badge {
            font-size: 0.6rem;
            padding: 1px 8px;
        }
        .comparison-table .cmp-remove {
            color: var(--text-muted);
            font-size: 1.1rem;
            line-height: 1;
            padding: 2px 8px;
            border-radius: 40px;
            transition: var(--transition);
            background: none;
            border: none;
        }
        .comparison-table .cmp-remove:hover {
            color: var(--coral);
            background: var(--coral-light);
        }
        /* ===== EMPTY STATE ===== */
        .empty-state {
            text-align: center;
            padding: 48px 20px;
            color: var(--text-muted);
        }
        .empty-state__icon {
            font-size: 2.8rem;
            margin-bottom: 12px;
            opacity: 0.5;
        }
        .empty-state__text {
            font-size: 1rem;
            font-weight: 500;
        }
        /* ===== FOOTER NOTE ===== */
        .app-footer {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid var(--border);
            font-size: 0.75rem;
            color: var(--text-muted);
            text-align: center;
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            gap: 8px 20px;
        }
        /* ===== RESPONSIVE ===== */
        @media (max-width: 820px) {
            .app-container {
                padding: 0 16px 40px;
            }
            .app-header__title {
                font-size: 1.3rem;
            }
            .app-header__icon {
                width: 36px;
                height: 36px;
                font-size: 18px;
            }
            .controls-bar {
                flex-direction: column;
                align-items: stretch;
                gap: 12px;
            }
            .sort-group {
                margin-left: 0;
                width: 100%;
            }
            .sort-select {
                min-width: unset;
                width: 100%;
            }
            .offer-grid {
                grid-template-columns: 1fr;
                gap: 16px;
            }
            .comparison-panel {
                padding: 16px 12px;
            }
            .comparison-table th,
            .comparison-table td {
                padding: 8px 10px;
                font-size: 0.75rem;
            }
            .comparison-table .cmp-price {
                font-size: 1rem;
            }
        }
        @media (max-width: 480px) {
            .app-header {
                flex-direction: column;
                align-items: flex-start;
                padding: 20px 0 16px;
            }
            .app-header__badge {
                align-self: flex-start;
            }
            .filter-group {
                flex-wrap: wrap;
            }
            .filter-btn {
                font-size: 0.75rem;
                padding: 4px 12px;
            }
            .offer-card__price {
                font-size: 1.6rem;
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
        .no-scrollbar {
            -ms-overflow-style: none;
            scrollbar-width: none;
        }
        .no-scrollbar::-webkit-scrollbar {
            display: none;
        }
    </style>
</head>
<body>

    <div class="app-container" id="app">
        <!-- HEADER -->
        <header class="app-header">
            <div class="app-header__brand">
                <div class="app-header__icon" aria-hidden="true">⚡</div>
                <div>
                    <div class="app-header__title">Comparatore Offerte</div>
                    <div class="app-header__sub">Fornitori Energia · Confronta e scegli</div>
                </div>
            </div>
            <span class="app-header__badge">📊 Dati aggiornati · <span id="offerCountHeader">0</span> offerte</span>
        </header>

        <!-- CONTROLS -->
        <div class="controls-bar">
            <!-- Filtro Tipo -->
            <div class="filter-group">
                <span class="filter-group__label">Tipo</span>
                <button class="filter-btn filter-btn--active" data-filter="tipo" data-value="tutti">Tutti</button>
                <button class="filter-btn" data-filter="tipo" data-value="fisso">Fisso</button>
                <button class="filter-btn" data-filter="tipo" data-value="variabile">Variabile</button>
            </div>
            <!-- Filtro Partner -->
            <div class="filter-group">
                <span class="filter-group__label">Partner</span>
                <button class="filter-btn filter-btn--active" data-filter="partner" data-value="tutti">Tutti</button>
                <button class="filter-btn" data-filter="partner" data-value="partner">Partner</button>
                <button class="filter-btn" data-filter="partner" data-value="non-partner">Non partner</button>
            </div>
            <!-- Sort -->
            <div class="sort-group">
                <label for="sortSelect">Ordina</label>
                <select class="sort-select" id="sortSelect">
                    <option value="stima-crescente">Prezzo ↑ più economico</option>
                    <option value="stima-decrescente">Prezzo ↓ più alto</option>
                    <option value="punteggio-decrescente">Punteggio ↑ migliore</option>
                    <option value="punteggio-crescente">Punteggio ↓ minore</option>
                </select>
            </div>
            <span class="results-count" id="resultsCount">0 risultati</span>
        </div>

        <!-- OFFER GRID -->
        <div class="offer-grid" id="offerGrid" role="list" aria-label="Offerte energia"></div>

        <!-- COMPARISON PANEL -->
        <div class="comparison-panel" id="comparisonPanel" role="region" aria-labelledby="cmpTitle">
            <div class="comparison-panel__header">
                <div class="comparison-panel__title" id="cmpTitle">
                    <span>📋 Confronto</span>
                    <span class="comparison-panel__title-count" id="cmpCount">0</span>
                </div>
                <button class="comparison-panel__clear" id="cmpClearBtn">✕ Deseleziona tutte</button>
            </div>
            <div class="comparison-table-wrap">
                <table class="comparison-table" id="comparisonTable">
                    <thead><tr id="cmpHead"></tr></thead>
                    <tbody id="cmpBody"></tbody>
                </table>
            </div>
            <div id="cmpEmptyHint" style="text-align:center;padding:24px 0 8px;color:var(--text-muted);font-size:0.9rem;">
                Seleziona almeno 2 offerte per confrontarle
            </div>
        </div>

        <!-- FOOTER -->
        <footer class="app-footer">
            <span>⚡ Comparatore Offerte Energia</span>
            <span>Dati fornitori · <span id="footerOfferCount">0</span> offerte</span>
            <span>I punteggi editoriali sono quelli originali</span>
        </footer>
    </div>

    <script>
        // ===== DATA BUNDLE (frozen, inline) =====
        const OFFERS = [{
            id: 1,
            fornitore: "Enel Energia",
            nome_offerta: "Enel Facile",
            tipo: "fisso",
            partner: true,
            stima_mensile: 85.50,
            punteggio_editoriale: 4.2,
            rating: 4.1,
            n_recensioni: 1250,
            descrizione: "Tariffa fissa 24 mesi, prezzo bloccato"
        }, {
            id: 2,
            fornitore: "Enel Energia",
            nome_offerta: "Enel Variabile",
            tipo: "variabile",
            partner: true,
            stima_mensile: 72.30,
            punteggio_editoriale: 3.9,
            rating: 3.8,
            n_recensioni: 980,
            descrizione: "Tariffa variabile, nessun vincolo"
        }, {
            id: 3,
            fornitore: "Eni Plenitude",
            nome_offerta: "Plenitude Fix",
            tipo: "fisso",
            partner: true,
            stima_mensile: 79.90,
            punteggio_editoriale: 4.0,
            rating: 4.2,
            n_recensioni: 890,
            descrizione: "Prezzo fisso 12 mesi, energia verde"
        }, {
            id: 4,
            fornitore: "Eni Plenitude",
            nome_offerta: "Plenitude Variabile",
            tipo: "variabile",
            partner: true,
            stima_mensile: 68.50,
            punteggio_editoriale: 3.7,
            rating: 3.9,
            n_recensioni: 720,
            descrizione: "Variabile con sconto online"
        }, {
            id: 5,
            fornitore: "A2A Energia",
            nome_offerta: "A2A Easy",
            tipo: "fisso",
            partner: false,
            stima_mensile: 82.00,
            punteggio_editoriale: 3.8,
            rating: 3.7,
            n_recensioni: 560,
            descrizione: "Fissa 24 mesi, servizio clienti dedicato"
        }, {
            id: 6,
            fornitore: "A2A Energia",
            nome_offerta: "A2A Smart",
            tipo: "variabile",
            partner: false,
            stima_mensile: 70.50,
            punteggio_editoriale: 3.5,
            rating: 3.6,
            n_recensioni: 430,
            descrizione: "Variabile, app e monitoraggio consumi"
        }, {
            id: 7,
            fornitore: "Acea Energia",
            nome_offerta: "Acea Casa Facile",
            tipo: "fisso",
            partner: false,
            stima_mensile: 87.20,
            punteggio_editoriale: 3.6,
            rating: 3.5,
            n_recensioni: 380,
            descrizione: "Fissa 12 mesi, bolletta digitale"
        }, {
            id: 8,
            fornitore: "Acea Energia",
            nome_offerta: "Acea Casa Variabile",
            tipo: "variabile",
            partner: false,
            stima_mensile: 74.80,
            punteggio_editoriale: 3.4,
            rating: 3.3,
            n_recensioni: 290,
            descrizione: "Variabile, nessuna penale"
        }, {
            id: 9,
            fornitore: "Sorgenia",
            nome_offerta: "Sorgenia Fix",
            tipo: "fisso",
            partner: true,
            stima_mensile: 76.50,
            punteggio_editoriale: 4.4,
            rating: 4.3,
            n_recensioni: 1100,
            descrizione: "Fissa 24 mesi, 100% energia rinnovabile"
        }, {
            id: 10,
            fornitore: "Sorgenia",
            nome_offerta: "Sorgenia Variabile",
            tipo: "variabile",
            partner: true,
            stima_mensile: 65.90,
            punteggio_editoriale: 4.1,
            rating: 4.0,
            n_recensioni: 870,
            descrizione: "Variabile, prezzo competitivo"
        }, {
            id: 11,
            fornitore: "Edison Energia",
            nome_offerta: "Edison Facile",
            tipo: "fisso",
            partner: false,
            stima_mensile: 83.60,
            punteggio_editoriale: 3.9,
            rating: 3.8,
            n_recensioni: 620,
            descrizione: "Fissa 12 mesi, assistenza h24"
        }, {
            id: 12,
            fornitore: "Edison Energia",
            nome_offerta: "Edison Variabile",
            tipo: "variabile",
            partner: false,
            stima_mensile: 71.40,
            punteggio_editoriale: 3.6,
            rating: 3.5,
            n_recensioni: 480,
            descrizione: "Variabile, sconto direct"
        }, {
            id: 13,
            fornitore: "E.On Energia",
            nome_offerta: "E.On Comfort",
            tipo: "fisso",
            partner: true,
            stima_mensile: 81.30,
            punteggio_editoriale: 4.3,
            rating: 4.4,
            n_recensioni: 1050,
            descrizione: "Fissa 24 mesi, comfort e affidabilità"
        }, {
            id: 14,
            fornitore: "E.On Energia",
            nome_offerta: "E.On Variabile",
            tipo: "variabile",
            partner: true,
            stima_mensile: 69.70,
            punteggio_editoriale: 4.0,
            rating: 4.1,
            n_recensioni: 820,
            descrizione: "Variabile, trasparenza totale"
        }, {
            id: 15,
            fornitore: "Iberdrola",
            nome_offerta: "Iberdrola Fissa",
            tipo: "fisso",
            partner: false,
            stima_mensile: 78.90,
            punteggio_editoriale: 3.7,
            rating: 3.6,
            n_recensioni: 340,
            descrizione: "Fissa 12 mesi, proposta conveniente"
        }, {
            id: 16,
            fornitore: "Iberdrola",
            nome_offerta: "Iberdrola Variabile",
            tipo: "variabile",
            partner: false,
            stima_mensile: 67.20,
            punteggio_editoriale: 3.3,
            rating: 3.2,
            n_recensioni: 210,
            descrizione: "Variabile, flessibilità massima"
        }];

        // ===== STATE =====
        const state = {
            filters: { tipo: 'tutti', partner: 'tutti' },
            sort: 'stima-crescente',
            selected: new Set(), // offer ids
            filtered: []
        };

        // ===== DOM REFS =====
        const grid = document.getElementById('offerGrid');
        const cmpPanel = document.getElementById('comparisonPanel');
        const cmpTableHead = document.getElementById('cmpHead');
        const cmpTableBody = document.getElementById('cmpBody');
        const cmpCount = document.getElementById('cmpCount');
        const cmpClearBtn = document.getElementById('cmpClearBtn');
        const cmpEmptyHint = document.getElementById('cmpEmptyHint');
        const resultsCount = document.getElementById('resultsCount');
        const offerCountHeader = document.getElementById('offerCountHeader');
        const footerOfferCount = document.getElementById('footerOfferCount');
        const sortSelect = document.getElementById('sortSelect');

        // ===== UTILITY =====
        const formatEuro = (v) => '€' + v.toFixed(2).replace('.', ',');
        const formatRating = (v) => v.toFixed(1);
        const pluralize = (n, s, p) => n === 1 ? s : p;

        function renderStars(rating) {
            const full = Math.floor(rating);
            const half = rating - full >= 0.5 ? 1 : 0;
            const empty = 5 - full - half;
            return '★'.repeat(full) + (half ? '½' : '') + '☆'.repeat(empty);
        }

        // ===== FILTER + SORT LOGIC =====
        function getFilteredOffers() {
            let list = OFFERS.slice();
            const { tipo, partner } = state.filters;
            if (tipo !== 'tutti') {
                list = list.filter(o => o.tipo === tipo);
            }
            if (partner !== 'tutti') {
                const isPartner = partner === 'partner';
                list = list.filter(o => o.partner === isPartner);
            }
            return list;
        }

        function sortOffers(list) {
            const s = state.sort;
            const sorted = list.slice();
            switch (s) {
                case 'stima-crescente':
                    sorted.sort((a, b) => a.stima_mensile - b.stima_mensile);
                    break;
                case 'stima-decrescente':
                    sorted.sort((a, b) => b.stima_mensile - a.stima_mensile);
                    break;
                case 'punteggio-decrescente':
                    sorted.sort((a, b) => b.punteggio_editoriale - a.punteggio_editoriale);
                    break;
                case 'punteggio-crescente':
                    sorted.sort((a, b) => a.punteggio_editoriale - b.punteggio_editoriale);
                    break;
                default:
                    break;
            }
            return sorted;
        }

        function updateFiltered() {
            const filtered = getFilteredOffers();
            state.filtered = sortOffers(filtered);
        }

        // ===== RENDER CARDS =====
        function renderCard(offer) {
            const isSelected = state.selected.has(offer.id);
            const tipoLabel = offer.tipo === 'fisso' ? 'Fisso' : 'Variabile';
            const partnerLabel = offer.partner ? 'Partner' : 'Non partner';
            const partnerClass = offer.partner ? 'badge--partner' : 'badge--non-partner';
            const tipoClass = offer.tipo === 'fisso' ? 'badge--fisso' : 'badge--variabile';

            const div = document.createElement('div');
            div.className = 'offer-card' + (isSelected ? ' offer-card--selected' : '');
            div.setAttribute('role', 'listitem');
            div.dataset.id = offer.id;

            div.innerHTML = `
            <div class="offer-card__top">
              <span class="offer-card__provider">${offer.fornitore}</span>
              <div class="offer-card__badges">
                <span class="badge ${tipoClass}">${tipoLabel}</span>
                <span class="badge ${partnerClass}">${partnerLabel}</span>
              </div>
            </div>
            <div class="offer-card__name">${offer.nome_offerta}</div>
            <div class="offer-card__desc">${offer.descrizione}</div>
            <div class="offer-card__price">${formatEuro(offer.stima_mensile)}<span class="offer-card__price-unit">/mese</span></div>
            <div class="offer-card__price-label">Stima mensile</div>
            <div class="offer-card__scores">
              <div class="score-item">
                <span class="score-item__stars">${renderStars(offer.rating)}</span>
                <span class="score-item__value">${formatRating(offer.rating)}</span>
                <span class="score-item__reviews">(${offer.n_recensioni} ${pluralize(offer.n_recensioni, 'recensione', 'recensioni')})</span>
              </div>
              <div class="score-item score-item--editoriale">
                <span style="font-size:0.8rem;">📝</span>
                <span class="score-item__value">${offer.punteggio_editoriale.toFixed(1)}</span>
                <span class="score-item__label">editoriale</span>
              </div>
            </div>
            <div class="offer-card__actions">
              <label class="compare-check">
                <input type="checkbox" ${isSelected ? 'checked' : ''} aria-label="Confronta ${offer.nome_offerta}">
                <span>Confronta</span>
              </label>
              <span class="offer-card__partner-tag">${offer.partner ? '🤝 Partner' : '🔹'}</span>
            </div>
          `;

            // checkbox toggle
            const cb = div.querySelector('input[type="checkbox"]');
            cb.addEventListener('change', () => {
                if (cb.checked) {
                    state.selected.add(offer.id);
                } else {
                    state.selected.delete(offer.id);
                }
                div.classList.toggle('offer-card--selected', cb.checked);
                renderComparison();
                // also update other card if it exists (for multi-select consistency)
                const otherCards = grid.querySelectorAll(`.offer-card[data-id="${offer.id}"]`);
                otherCards.forEach(c => {
                    const otherCb = c.querySelector('input[type="checkbox"]');
                    if (otherCb && otherCb !== cb) {
                        otherCb.checked = cb.checked;
                        c.classList.toggle('offer-card--selected', cb.checked);
                    }
                });
            });

            // click on card toggles checkbox (but not on interactive elements)
            div.addEventListener('click', (e) => {
                if (e.target.closest('label') || e.target.closest('input') || e.target.closest('button')) return;
                cb.checked = !cb.checked;
                cb.dispatchEvent(new Event('change'));
            });

            return div;
        }

        function renderGrid() {
            updateFiltered();
            grid.innerHTML = '';
            const list = state.filtered;
            if (list.length === 0) {
                grid.innerHTML = `<div class="empty-state"><div class="empty-state__icon">🔍</div><div class="empty-state__text">Nessuna offerta corrisponde ai filtri selezionati.</div></div>`;
            } else {
                list.forEach(o => grid.appendChild(renderCard(o)));
            }
            const count = list.length;
            resultsCount.textContent = count + ' ' + pluralize(count, 'risultato', 'risultati');
            offerCountHeader.textContent = OFFERS.length;
            footerOfferCount.textContent = OFFERS.length;
        }

        // ===== COMPARISON TABLE =====
        function renderComparison() {
            const ids = Array.from(state.selected);
            const offers = ids.map(id => OFFERS.find(o => o.id === id)).filter(Boolean);

            const visible = offers.length >= 2;
            cmpPanel.classList.toggle('comparison-panel--visible', visible);
            cmpCount.textContent = offers.length;

            if (!visible) {
                cmpEmptyHint.style.display = 'block';
                cmpTableHead.innerHTML = '';
                cmpTableBody.innerHTML = '';
                return;
            }
            cmpEmptyHint.style.display = 'none';

            // Build header row
            let headHtml = '<th style="text-align:left;min-width:110px;">Confronto</th>';
            offers.forEach(o => {
                headHtml += `<th>
              <div class="cmp-provider">${o.fornitore}</div>
              <div class="cmp-offer">${o.nome_offerta}</div>
            </th>`;
            });
            cmpTableHead.innerHTML = headHtml;

            // Build body rows
            const rows = [
                { label: 'Prezzo (stima mensile)', key: 'price' },
                { label: 'Tipo', key: 'tipo' },
                { label: 'Partner', key: 'partner' },
                { label: 'Rating utenti', key: 'rating' },
                { label: 'Recensioni', key: 'recensioni' },
                { label: 'Punteggio editoriale', key: 'editoriale' },
                { label: '', key: 'remove' }
            ];

            let bodyHtml = '';
            rows.forEach(row => {
                let tdHtml = `<td>${row.label}</td>`;
                offers.forEach(o => {
                    let val = '';
                    switch (row.key) {
                        case 'price':
                            val = `<span class="cmp-price">${formatEuro(o.stima_mensile)}</span><span style="font-size:0.7rem;color:var(--text-muted);">/mese</span>`;
                            break;
                        case 'tipo':
                            const tc = o.tipo === 'fisso' ? 'badge--fisso' : 'badge--variabile';
                            const tl = o.tipo === 'fisso' ? 'Fisso' : 'Variabile';
                            val = `<span class="badge ${tc}">${tl}</span>`;
                            break;
                        case 'partner':
                            const pc = o.partner ? 'badge--partner' : 'badge--non-partner';
                            const pl = o.partner ? 'Partner' : 'Non partner';
                            val = `<span class="badge ${pc}">${pl}</span>`;
                            break;
                        case 'rating':
                            val = `<span class="cmp-rating">${renderStars(o.rating)} ${formatRating(o.rating)}</span>`;
                            break;
                        case 'recensioni':
                            val = `<span class="cmp-reviews">${o.n_recensioni} ${pluralize(o.n_recensioni, 'recensione', 'recensioni')}</span>`;
                            break;
                        case 'editoriale':
                            val = `<span class="cmp-score">📝 ${o.punteggio_editoriale.toFixed(1)}</span>`;
                            break;
                        case 'remove':
                            val = `<button class="cmp-remove" data-id="${o.id}" aria-label="Rimuovi ${o.nome_offerta}">✕</button>`;
                            break;
                        default:
                            val = '—';
                    }
                    tdHtml += `<td>${val}</td>`;
                });
                bodyHtml += `<tr>${tdHtml}</tr>`;
            });
            cmpTableBody.innerHTML = bodyHtml;

            // Attach remove handlers
            cmpTableBody.querySelectorAll('.cmp-remove').forEach(btn => {
                btn.addEventListener('click', () => {
                    const id = parseInt(btn.dataset.id, 10);
                    state.selected.delete(id);
                    // update all checkboxes with this id
                    document.querySelectorAll(`.offer-card input[type="checkbox"]`).forEach(cb => {
                        const card = cb.closest('.offer-card');
                        if (card && parseInt(card.dataset.id, 10) === id) {
                            cb.checked = false;
                            card.classList.remove('offer-card--selected');
                        }
                    });
                    renderComparison();
                    renderGrid(); // re-render to sync counts and states
                });
            });
        }

        // ===== EVENT BINDING =====
        // Filter buttons
        document.querySelectorAll('[data-filter]').forEach(btn => {
            btn.addEventListener('click', () => {
                const filter = btn.dataset.filter;
                const value = btn.dataset.value;
                state.filters[filter] = value;
                // update active state for this group
                const group = btn.closest('.filter-group') || btn.parentElement;
                group.querySelectorAll('[data-filter="' + filter + '"]').forEach(b => {
                    b.classList.remove('filter-btn--active');
                    if (filter === 'partner') b.classList.remove('filter-btn--accent-active');
                });
                btn.classList.add('filter-btn--active');
                if (filter === 'partner' && value !== 'tutti') {
                    btn.classList.add('filter-btn--accent-active');
                }
                // clear selections when filters change? keep them but re-check visibility
                // We'll keep selections but re-render
                renderGrid();
                renderComparison();
            });
        });

        // Sort
        sortSelect.addEventListener('change', () => {
            state.sort = sortSelect.value;
            renderGrid();
            renderComparison();
        });

        // Clear comparison
        cmpClearBtn.addEventListener('click', () => {
            state.selected.clear();
            document.querySelectorAll('.offer-card input[type="checkbox"]').forEach(cb => {
                cb.checked = false;
                cb.closest('.offer-card').classList.remove('offer-card--selected');
            });
            renderComparison();
            renderGrid();
        });

        // ===== INIT =====
        renderGrid();
        renderComparison();

        // Sync initial active filters
        document.querySelectorAll('.filter-btn--active').forEach(b => {
            const f = b.dataset.filter;
            const v = b.dataset.value;
            state.filters[f] = v;
            if (f === 'partner' && v !== 'tutti') {
                b.classList.add('filter-btn--accent-active');
            }
        });
        state.sort = sortSelect.value;

        // Expose state for debugging
        window.__state = state;
    </script>
</body>
</html>
```
### Comparison tool
The tool is designed to help you evaluate energy offers across three key dimensions: price, user reviews, and editorial scores. Here's how it works:

- **Filter & Sort controls** – Use the top bar to filter by **tipo** (fisso/variabile) and **partner status**. Sort offers by monthly estimate or editorial score to quickly surface the best options.
- **Offer cards** – Each card displays the provider, offer name, monthly estimate, rating with star visualization, review count, and the **punteggio_editoriale** exactly as provided. The card layout uses clear typography and visual hierarchy for quick scanning.
- **Comparison panel** – Select two or more offers using the checkboxes on each card. A dedicated comparison table appears below, showing prices, types, partner status, ratings, reviews, and editorial scores side by side. You can remove individual offers from the comparison or clear all selections at once.
- **Interactive feedback** – Cards highlight when selected, and the comparison panel updates in real time. Hover states and smooth transitions make exploration feel responsive and polished.