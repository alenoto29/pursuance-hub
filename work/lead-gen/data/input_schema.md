# Input Schema — Validazione file input

Questo file definisce i campi obbligatori e il formato atteso per ogni file in `input/`.
L'Orchestrazione 1 (Input Composer) DEVE validare gli input contro questo schema come primo step.

## product_spec.md — Scheda prodotto

### Campi obbligatori
| Campo | Descrizione | Formato | Esempio |
|-------|-------------|---------|---------|
| `product_name` | Nome del prodotto/servizio | Testo libero | "Report Mercato Energia Italia 2026" |
| `what` | Cosa è il prodotto | Paragrafo, 2-5 frasi | "Report trimestrale con analisi prezzi..." |
| `target_audience` | A chi è rivolto | Ruoli/settori specifici | "Energy manager, CFO di aziende industriali" |
| `value_proposition` | Perché il cliente lo compra | 1-3 frasi concrete | "Riduce il tempo di analisi da 2 settimane a 2 ore" |
| `differentiator` | Cosa lo distingue dalla concorrenza | 1-2 frasi | "Unico report che include dati ARERA + benchmark competitor" |

### Campi opzionali
| Campo | Descrizione |
|-------|-------------|
| `pricing` | Fascia di prezzo o modello di pricing |
| `case_study` | Esempio di cliente soddisfatto |
| `competitors` | Prodotti/servizi concorrenti |

## icp_definition.md — Ideal Customer Profile

### Campi obbligatori
| Campo | Descrizione | Formato | Esempio |
|-------|-------------|---------|---------|
| `decision_maker_role` | Ruolo del decision maker | Lista di job title | "Energy Manager, CFO, Head of Procurement" |
| `seniority_range` | Livello di seniority target | Range esplicito | "Director, VP, C-level" |
| `company_sector` | Settori target | Lista con codici ATECO se possibile | "Manifatturiero (ATECO 10-33), Commercio (45-47)" |
| `company_size` | Dimensione azienda target | Range numerico | "50-500 dipendenti" oppure "fatturato 5-50M€" |
| `buying_triggers` | Cosa scatena l'acquisto | Lista di segnali | "Rinnovo contratto energia, crescita >20%, nuovo stabilimento" |

### Campi opzionali
| Campo | Descrizione |
|-------|-------------|
| `negative_personas` | Ruoli da escludere (es. "stagisti, consulenti esterni") |
| `tech_stack` | Tecnologie che l'azienda target usa |
| `pain_points_known` | Problematiche già note del target |

## target_params.md — Parametri operativi

### Campi obbligatori
| Campo | Descrizione | Formato | Default |
|-------|-------------|---------|---------|
| `geography` | Area geografica | Regioni o "tutta Italia" | "Italia" |
| `ateco_codes` | Codici ATECO target | Lista stringhe 2-6 cifre | Derivati da company_sector |
| `min_companies` | Minimo società da trovare | Numero intero | 30 |
| `score_threshold` | Soglia ICP score per qualificazione | Numero 1-10 | 6 |

### Campi opzionali
| Campo | Descrizione |
|-------|-------------|
| `seed_companies` | Lista di aziende note che DEVONO apparire (per validazione) |
| `negative_filters` | Aziende o settori da escludere |
| `max_companies` | Massimo società da processare (per budget API) |
| `regions_priority` | Regioni con priorità alta |

## Regole di validazione

1. Se `product_name` manca → STOP: "product_spec.md: campo 'product_name' obbligatorio non trovato"
2. Se `decision_maker_role` manca → STOP: "icp_definition.md: campo 'decision_maker_role' obbligatorio non trovato"
3. Se `company_size` non ha range numerico → WARNING: "icp_definition.md: 'company_size' è troppo generico. Specificare range (es. 50-500 dipendenti)"
4. Se `ateco_codes` contiene codici non validi → STOP: "target_params.md: codice ATECO 'XX' non trovato in data/ateco_codes.json"
5. Se `seed_companies` fornite ma < 3 → WARNING: "Seed list troppo corta per validazione significativa"
6. Se `min_companies` > 200 e budget API è free tier → WARNING: "Con free tier, trovare >200 società potrebbe esaurire i crediti. Consigliato: max 80"
