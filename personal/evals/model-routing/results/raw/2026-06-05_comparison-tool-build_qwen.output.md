```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Offerte Energia</title>
    <style>
        :root {
            --primary-color: #00458c;
            --secondary-color: #f7941d;
            --accent-color: #00a6ce;
            --text-color: #333;
            --light-bg: #f8f9fa;
            --border-color: #ddd;
            --rating-full: #f1b44c;
            --rating-empty: #e4e4e4;
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, 
                        "Helvetica Neue", Arial, sans-serif;
            margin: 0;
            padding: 0;
            color: var(--text-color);
            line-height: 1.6;
            background-color: #fff;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 1rem 1.5rem;
        }

        header {
            background: linear-gradient(to right, var(--primary-color), var(--secondary-color));
            color: white;
            padding: 1.5rem 0;
            margin-bottom: 1.5rem;
        }

        .header-content {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }

        h1 {
            margin: 0;
            font-size: 1.75rem;
        }

        .filters-and-sort {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 0.5rem;
        }

        label {
            font-weight: 500;
            font-size: 0.9rem;
        }

        select, input[type="checkbox"] {
            width: 100%;
            padding: 0.4rem;
            margin-top: 0.2rem;
            border: 1px solid #ccc;
            border-radius: 4px;
            font-size: 0.9rem;
        }

        .offers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 1.5rem;
            margin-bottom: 3rem;
        }

        .offer-card {
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 1rem;
            transition: all 0.2s ease-in-out;
            display: flex;
            flex-direction: column;
            position: relative;
        }

        .offer-card:hover {
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.1);
        }

        .offer-card.selected-comparison {
            outline: 2px solid var(--secondary-color);
        }

        .offer-fornitore {
            font-weight: 700;
            margin-bottom: 0.3rem;
            font-size: 1.1rem;
        }

        .offer-tipo {
            text-transform: uppercase;
            font-size: 0.75rem;
            color: var(--secondary-color);
        }

        .offer-price {
            font-size: 1.25rem;
            font-weight: 600;
            margin: 1rem 0 0.5rem;
            color: var(--primary-color);
        }

        .price-details {
            font-size: 0.8rem;
            color: #666;
        }

        .rating {
            display: flex;
            align-items: center;
            margin: 0.5rem 0;
        }

        .rating-stars {
            display: inline-flex;
            margin-right: 0.3rem;
        }

        .rating-stars span {
            display: inline-block;
            font-size: 0.85rem;
            line-height: 1;
            margin-right: 1px;
        }

        .empty-star {
            color: var(--rating-empty);
        }

        .full-star {
            color: var(--rating-full);
        }

        .rating-count {
            font-size: 0.75rem;
            font-style: italic;
        }

        .score {
            display: inline-block;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            background-color: var(--primary-color);
            color: white;
            font-weight: 600;
            font-size: 0.8rem;
            margin-bottom: 0.5rem;
        }

        .partner-badge {
            position: absolute;
            top: 1rem;
            left: 1rem;
            font-size: 0.6rem;
            font-weight: 700;
            color: var(--secondary-color);
            text-transform: uppercase;
            font-style: italic;
        }

        .compare-controls {
            margin-top: auto;
            display: flex;
            justify-content: center;
            padding-top: 0.5rem;
        }

        .compare-button {
            background-color: var(--secondary-color);
            color: white;
            border: none;
            padding: 0.4rem 0.8rem;
            border-radius: 4px;
            font-size: 0.85rem;
            cursor: pointer;
            transition: background-color 0.2s;
        }

        .compare-button:hover {
            background-color: #e08313;
        }

        .comparison {
            background-color: var(--light-bg);
            padding: 1.5rem;
            border-radius: 8px;
            border: 1px solid var(--border-color);
        }

        .comparison h2 {
            margin-top: 0;
            margin-bottom: 1rem;
            font-size: 1.25rem;
        }

        .comparison-offers {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
        }

        .comparison-offer {
            background-color: white;
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 1rem;
            display: flex;
            flex-direction: column;
        }

        .compare-offer-actions {
            display: flex;
            justify-content: space-between;
            margin-top: auto;
            padding-top: 0.5rem;
        }

        .remove-comparison {
            background-color: transparent;
            color: var(--primary-color);
            border: none;
            font-size: 0.9rem;
            font-weight: 600;
            cursor: pointer;
        }

        @media (min-width: 768px) {
            .offer-fornitore {
                font-size: 1.25rem;
            }

            .compare-button {
                font-size: 0.95rem;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-content">
                <h1>Confronto Offerte Energia</h1>
                <div class="filters-and-sort">
                    <div>
                        <label for="tipoFiltro">Tipo di Tariffa</label>
                        <select id="tipoFiltro">
                            <option value="tutti">Tutti</option>
                            <option value="fisso">Fisso</option>
                            <option value="variabile">Variabile</option>
                        </select>
                    </div>
                    
                    <div>
                        <label for="partnerFiltro">Partner</label>
                        <select id="partnerFiltro">
                            <option value="tutti">Tutti</option>
                            <option value="si">Solo Partner</option>
                            <option value="no">Solo Non Partner</option>
                        </select>
                    </div>
                    
                    <div>
                        <label for="ordinaPer">Ordina Per</label>
                        <select id="ordinaPer">
                            <option value="prezzo">Stima Mensile</option>
                            <option value="punteggio">Punteggio Editoriale</option>
                            <option value="rating">Rating</option>
                        </select>
                    </div>
                    
                    <div>
                        <label for="ordinaDirezione">Ordine</label>
                        <select id="ordinaDirezione">
                            <option value="crescente">Crescente</option>
                            <option value="decrescente">Decrescente</option>
                        </select>
                    </div>
                </div>
            </div>
        </header>
        
        <div class="offers-grid" id="offersContainer"></div>
        
        <div class="comparison">
            <h2>Confronto Tariffe</h2>
            <p>Seleziona almeno due offerte per confrontarle qui</p>
            <div class="comparison-offers" id="comparisonContainer"></div>
        </div>
    </div>

    <script>
        const offersData = JSON.parse(document.getElementById('offers-data').textContent);
        let selectedForComparison = [];

        function createStarRating(rating) {
            const fullStars = Math.floor(rating);
            const hasHalfStar = rating % 1 !== 0;
            const stars = [];

            for (let i = 0; i < fullStars; i++) {
                stars.push(`<span class="full-star">★</span>`);
            }

            if (hasHalfStar) {
                stars.push(`<span class="full-star">★</span>`);
            }

            const emptyStars = 5 - stars.length;
            for (let i = 0; i < emptyStars; i++) {
                stars.push(`<span class="empty-star">★</span>`);
            }

            return stars.join('');
        }

        function renderOffers(filteredOffers) {
            const container = document.getElementById('offersContainer');
            container.innerHTML = '';

            filteredOffers.forEach(offer => {
                const card = document.createElement('div');
                card.className = 'offer-card';
                if (selectedForComparison.includes(offer.id)) {
                    card.classList.add('selected-comparison');
                }

                const partnerBadge = offer.partner ? '<span class="partner-badge">Partner</span>' : '';

                card.innerHTML = `
                    ${partnerBadge}
                    <div class="offer-fornitore">${offer.fornitore}</div>
                    <div class="offer-tipo">${offer.tipo.toUpperCase()}</div>
                    <div class="score">Punteggio: ${offer.punteggio_editoriale}</div>
                    <div class="offer-price">€ ${offer.stima_mensile_eur.toFixed(1)}/mese</div>
                    <div class="price-details">Prezzo/kWh: € ${offer.prezzo_kwh.toFixed(4)}<br>
                        Quota fissa: € ${offer.quota_fissa_anno}/anno</div>
                    <div class="rating">
                        <div class="rating-stars">${createStarRating(offer.rating)}</div>
                        <span class="rating-count">(${offer.n_recensioni})</span>
                    </div>
                    <div class="compare-controls">
                        <button class="compare-button">${selectedForComparison.includes(offer.id) ? 'Aggiornato' : 'Confronta'}</button>
                    </div>
                `;

                card.querySelector('.compare-button').addEventListener('click', (e) => {
                    if (selectedForComparison.includes(offer.id)) {
                        selectedForComparison = selectedForComparison.filter(id => id !== offer.id);
                    } else {
                        selectedForComparison.push(offer.id);
                    }
                    renderComparison();
                    renderOffers(filteredOffers);
                });

                container.appendChild(card);
            });
        }

        function renderComparison() {
            const container = document.getElementById('comparisonContainer');
            container.innerHTML = '';
            
            if (selectedForComparison.length < 2) return;

            selectedForComparison.forEach(id => {
                const offer = offersData.offerte.find(o => o.id === id);
                
                const card = document.createElement('div');
                card.className = 'comparison-offer';
                
                card.innerHTML = `
                    <div class="offer-fornitore">${offer.fornitore}</div>
                    <div class="offer-tipo">${offer.tipo.toUpperCase()}</div>
                    <div class="score">Punteggio: ${offer.punteggio_editoriale}</div>
                    <div class="offer-price">€ ${offer.stima_mensile_eur.toFixed(1)}/mese</div>
                    <div class="price-details">Prezzo/kWh: € ${offer.prezzo_kwh.toFixed(4)}<br>
                        Quota fissa: € ${offer.quota_fissa_anno}/anno</div>
                    <div class="rating">
                        <div class="rating-stars">${createStarRating(offer.rating)}</div>
                        <span class="rating-count">(${offer.n_recensioni})</span>
                    </div>
                    <div class="compare-offer-actions">
                        <div>Prezzo base kWh: € ${offer.prezzo_kwh.toFixed(4)}</div>
                        <button class="remove-comparison">Rimuovi</button>
                    </div>
                `;
                
                card.querySelector('.remove-comparison').addEventListener('click', () => {
                    selectedForComparison = selectedForComparison.filter(item => item !== id);
                    renderComparison();
                    renderOffers(filterAndSortOffers());
                });
                
                container.appendChild(card);
            });
        }

        function filterAndSortOffers() {
            let tipoFiltro = document.getElementById('tipoFiltro').value;
            let partnerFiltro = document.getElementById('partnerFiltro').value;
            let ordinaPer = document.getElementById('ordinaPer').value;
            let ordinaDirezione = document.getElementById('ordinaDirezione').value;
            
            let filtered = [...offersData.offerte];
            
            // Apply filters
            if (tipoFiltro !== 'tutti') {
                filtered = filtered.filter(offer => offer.tipo === tipoFiltro);
            }
            
            if (partnerFiltro !== 'tutti') {
                filtered = filtered.filter(offer => 
                    partnerFiltro === 'si' ? offer.partner : !offer.partner
                );
            }
            
            // Apply sorting
            const sortKey = {
                'prezzo': 'stima_mensile_eur',
                'punteggio': 'punteggio_editoriale',
                'rating': 'rating'
            }[ordinaPer];
            
            const multiplier = ordinaDirezione === 'crescente' ? 1 : -1;
            
            filtered.sort((a, b) => {
                return (a[sortKey] > b[sortKey] ? 1 : -1) * multiplier;
            });
            
            return filtered;
        }

        document.querySelectorAll('select').forEach(select => {
            select.addEventListener('change', () => {
                const filteredOffers = filterAndSortOffers();
                renderOffers(filteredOffers);
            });
        });

        // Initial render
        renderOffers(filterAndSortOffers());
    </script>

    <script type="application/json" id="offers-data">
        {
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
                { "id": "edison-world", "fornitore": "Edison Energia", "