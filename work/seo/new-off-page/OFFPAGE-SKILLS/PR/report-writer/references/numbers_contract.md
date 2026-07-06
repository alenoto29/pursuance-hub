# numbers_contract.md — contratto chiavi numbers.json

Single source of truth per i numeri citabili nel report. Ogni skill downstream (writer, grapher, compose-and-review) legge da qui. `validate_briefs.py` verifica contro questa struttura.

## Struttura di numbers.json

`numbers.json` ha due livelli:

```json
{
  "topic": "condizionatori-spagna",
  "model": "...",
  
  // Struttura computazionale (per analyst/verify)
  "constants": { ... },
  "params": [ ... ],
  "combos": [ ... ],
  "a{N}_{slug}": { ... },
  "projections": { ... },

  // SSOT per writer/grapher/compose ← QUI vivono i placeholder
  "report_keys": {
    "villa_appp_season_eur": 245.3,
    "villa_g_season_eur": 489.6,
    "savings_appp_vs_g_pct": 50.0,
    ...
  }
}
```

**`report_keys`** = dizionario PIATTO (niente nesting). Tutti i valori numerici citabili nel report. `validate_briefs.py` verifica solo contro `report_keys`. La struttura computazionale (constants, combos, ecc.) è per il modello, non per i brief.

## Naming convention chiavi in report_keys

Schema: `{entity}_{qualifier}_{metric}` oppure `{comparison}_{metric}` per delta/differenze.

| Componente | Cosa esprime | Esempi |
|---|---|---|
| `entity` | cosa si sta misurando | `villa`, `apt`, `mono`, `it`, `es`, `gas`, `pun`, `avg` |
| `qualifier` | versione/classe/scenario | `appp` (A+++), `g` (classe G), `base`, `high`, `low`, `2024`, `2025` |
| `metric` | grandezza + unità implicita | `season_eur` (€/stagione), `kwh_day`, `eur_kwh`, `pct` (%), `eur_year`, `days`, `w` (Watt) |

Separatore: `_` (underscore). Tutto lowercase. No accenti, no spazi.

### Esempi validi

```
villa_appp_season_eur         → villa A+++, costo stagionale in €
villa_g_season_eur            → villa classe G, costo stagionale
savings_appp_vs_g_pct         → risparmio % A+++ vs G
mono_appp_eur_per_degree      → monolocale A+++, € per grado
payback_appp_upgrade_years    → anni payback upgrade a A+++
it_pun_avg_eur_mwh            → PUN medio Italia €/MWh
es_price_avg_eur_kwh          → prezzo medio Spagna €/kWh
it_vs_es_ratio                → rapporto prezzo IT/ES
event_pun_car_pct             → cumulative abnormal return PUN (event study)
headline_number               → il numero principale del report (obbligatorio)
```

### Esempi NON validi

```
VillaAPPP_Season_EUR    → maiuscole
villa.appp.season       → punti
costoVilla              → camelCase
risultato_analisi_1     → troppo generico
```

## Chiave obbligatoria

`headline_number` DEVE essere presente in ogni `report_keys`. È il numero principale del titolo/lede. `validate_briefs.py` lo controlla esplicitamente.

## Come popolare report_keys

`analyzer` popola `report_keys` alla fine di `compute_run.py` / `build_xlsx.py`. Pattern:

```python
# compute_run.py o build_xlsx.py — alla fine
report_keys = {
    "headline_number": combo_villa_appp["season_eur"],
    "villa_appp_season_eur": combo_villa_appp["season_eur"],
    "villa_g_season_eur": combo_villa_g["season_eur"],
    "savings_appp_vs_g_pct": round((combo_villa_g["season_eur"] - combo_villa_appp["season_eur"]) 
                                    / combo_villa_g["season_eur"] * 100, 1),
    # ... tutti i valori che il report citerà
}
numbers["report_keys"] = report_keys
```

Report_keys deve includere **tutti** i valori che `grill-off structure` potrebbe voler citare — meglio avere 20 chiavi di cui ne usi 8 che cercare una chiave mancante dopo.

## Utilizzo nei brief

```markdown
<!-- brief_write.md — CORRETTO -->
La villa A+++ consuma il {savings_appp_vs_g_pct}% in meno rispetto alla classe G,
con un risparmio annuo di {villa_g_season_eur} € contro {villa_appp_season_eur} €.

<!-- brief_write.md — SBAGLIATO -->
La villa A+++ consuma il 50% in meno rispetto alla classe G,
con un risparmio annuo di 489 € contro 245 €.
```

## Regola grill-off structure

Numeri che provengono dall'analisi (da `report_keys`) → SEMPRE `{chiave}`.
Anni, date, fatti pubblicati esterni → OK come letterali.

```markdown
<!-- OK: anno = letterale -->
Tra il 2020 e il 2024, il PUN medio è aumentato del {pun_2020_2024_increase_pct}%.

<!-- OK: fonte esterna = letterale -->
Secondo Eurostat, l'Italia consuma 2.700 TWh all'anno.

<!-- NON OK: risultato analisi = deve essere placeholder -->
Il costo medio stagionale è di 245 €.   ← usa {villa_appp_season_eur}
```

## Verifica condizionatori-spagna (stato corrente)

`condizionatori-spagna/numbers.json` NON ha ancora il campo `report_keys` (prodotto con struttura precedente). Task 3.4 (analyzer) include il backfill: aggiungere `report_keys` a quel `numbers.json` seguendo questa convenzione, senza toccare la struttura computazionale. `build_xlsx_verify.py` non ne è impattato.
