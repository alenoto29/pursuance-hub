## Verdetto gate 1
Pilot approvato da Alessandro: "ok analisi va bene, procedi a trovare tu insight e fare report. tanto è un pilot questo"

## Chart spec
- Chart 1 (signature): grouped bar. Asse x: profili "Casa città base", "BnB mare base". Asse y: bolletta annua in euro, valori {city_base_total_bill_eur_year} e {bnb_base_total_bill_eur_year}. Titolo: "Nel profilo base, il BnB al mare costa {headline_number} € in più all'anno".
- Chart 2: bar sensitivity. Asse x: BnB prudente, BnB base, BnB alta occupazione. Asse y: delta vs casa città base, valori {bnb_conservative_delta_vs_city_base_eur}, {bnb_vs_city_base_delta_eur_year}, {bnb_high_use_delta_vs_city_base_eur}. Titolo: "Il delta cambia da {bnb_conservative_delta_vs_city_base_eur} € a {bnb_high_use_delta_vs_city_base_eur} €".
- Chart 3: stacked decomposition del BnB base. Componenti: estate/non-estate o cooling/non-cooling/fisso. Usare {bnb_base_cooling_bill_eur}, {bnb_base_fixed_eur_year}, {bnb_base_total_bill_eur_year}. Titolo: "Nel BnB base, il raffrescamento pesa {bnb_base_cooling_share_pct}% della bolletta".
- Note stile: palette papernest, fonte footer "Fonti: ARERA, ISTAT, Eurostat; modello Papernest, retrieval 2026-06-05". Evidenziare il BnB base in colore primario e la casa città in grigio.
