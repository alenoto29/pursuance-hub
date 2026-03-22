# SPEC — High Energy Funnel

## Obiettivo
Plugin WordPress che simula un comparatore di offerte luce domestiche. L'utente compila un funnel a 3 step (dati bolletta, stima consumi, visualizzazione offerte) e riceve 3 offerte fittizie calcolate sui propri dati. Un chatbot laterale, alimentato da OpenAI API lato server, risponde a domande su consumi e offerte in tempo reale. Serve come demo/prototipo di funnel energetico per papernest.

## Status
🟢 — ultimo update: 2026-03-22

## Stack
| Componente | Dettaglio |
|---|---|
| Backend | PHP 8+ (classe `High_Energy_Funnel`, singleton via `boot()`) |
| Frontend | Vanilla JS (IIFE, nessun framework), CSS custom properties |
| CMS | WordPress (shortcode `[high_energy_funnel]`, WP REST API, Settings API) |
| AI | OpenAI Responses API (`https://api.openai.com/v1/responses`), modello default `gpt-4.1-mini` |
| Dipendenze esterne | Nessuna libreria frontend. Nessun font esterno. Solo OpenAI API lato server. |

## Struttura
```
high-energy-funnel/
├── high-energy-funnel.zip          # Archivio pronto per upload su WordPress
└── high-energy-funnel/             # Sorgenti del plugin
    ├── high-energy-funnel.php      # Entry point: classe principale, shortcode, REST endpoint /chat, admin settings, rate limiting, logica OpenAI + fallback locale
    ├── preview.html                # Anteprima statica del funnel (senza backend WP, chatbot in modalita demo)
    ├── README.md                   # Istruzioni installazione e note di sicurezza
    └── assets/
        ├── high-funnel.css         # Stili completi: layout grid 2 colonne (funnel + chat), stepper, card offerte, responsive a 1080px e 760px
        └── high-funnel.js          # Logica client: navigazione step, validazione form, stima kWh, generazione offerte fittizie, chatbot con fetch verso REST API
```

## Workflow (WAT)
1. **Input utente (Step 1 — Bolletta):** nome, email, spesa mensile EUR, potenza contatore (3/4.5/6 kW), citta (6 opzioni)
2. **Input utente (Step 2 — Consumi):** numero componenti famiglia (1-4+), uso prevalente (base/smart/full), dispositivi presenti (6 checkbox: clima, asciugatrice, induzione, pompa di calore, PC, auto elettrica)
3. **Stima kWh (client-side):** formula `baseByPeople (500 + people * 380) + usageWeight + somma deviceWeights` → kWh/anno e kWh/mese
4. **Generazione offerte (client-side):** 3 template fissi (Luce Sprint Flex, Luce Sicura 12, Green Casa Plus) con rate EUR/kWh + costo fisso → ordinamento per costo mensile crescente
5. **Output (Step 3 — Offerte):** riepilogo personalizzato + 3 card offerte con prezzo mensile/annuo, evidenziazione della migliore
6. **Chatbot (parallelo):** l'utente puo fare domande in qualsiasi step. Il JS invia il messaggio + contesto (citta, kWh, offerta migliore) al REST endpoint `/high-funnel/v1/chat`. Il PHP chiama OpenAI con system prompt specifico (max 80 parole, italiano, tono pratico). Se la API key manca, risposte fallback locali keyword-based.

## Input attesi
| Input | Dove | Obbligatorio |
|---|---|---|
| OpenAI API Key | WP Admin → Impostazioni → High Energy Funnel | No (senza key il chatbot usa fallback locale) |
| Modello OpenAI | WP Admin → Impostazioni → High Energy Funnel | No (default: `gpt-4.1-mini`) |
| Shortcode `[high_energy_funnel]` | Pagina/post WordPress | Si, per renderizzare il funnel |
| Dati utente (nome, email, bolletta, citta, consumi, dispositivi) | Form frontend 3 step | Si, per generare le offerte |

## Output
- [x] Funnel a 3 step renderizzato via shortcode in qualsiasi pagina WP
- [x] 3 offerte luce fittizie calcolate su dati reali dell'utente (kWh stimati)
- [x] Chatbot laterale con risposte contestuali (OpenAI o fallback locale)
- [x] Pagina admin WP per configurare API key e modello
- [x] `preview.html` per anteprima statica senza WordPress

## Validazione
| Check | Come verificare |
|---|---|
| Rendering funnel | Inserire `[high_energy_funnel]` in una pagina WP e verificare layout a 2 colonne (funnel + chat) |
| Navigazione step | Compilare Step 1 → Step 2 → Step 3 e tornare indietro. Lo stepper deve abilitare/disabilitare i bottoni correttamente |
| Validazione form | Inviare Step 1 con campi vuoti: deve apparire errore rosso. Email non valida: errore specifico. Citta non selezionata: errore specifico |
| Stima kWh coerente | Con 2 persone, uso smart, nessun dispositivo: `(500 + 2*380) + 1300 = 2560 kWh/anno` → ~213 kWh/mese |
| Offerte ordinate | Le 3 card nello Step 3 devono essere ordinate per costo mensile crescente, la prima con classe `.best` |
| Chatbot con API key | Configurare key valida in admin, scrivere una domanda nel chat: deve rispondere in italiano, max 80 parole |
| Chatbot senza API key | Non configurare la key: il chatbot deve rispondere con fallback locale basato su keyword (consumo, offerta, ciao) |
| Rate limiting | Inviare 25+ messaggi chat dallo stesso IP in 10 minuti: deve restituire errore 429 |
| Responsive | Ridurre viewport sotto 1080px: layout single column. Sotto 760px: grid offerte e city-grid a colonna singola |
| Core Web Vitals | Nessun font esterno, nessuna libreria JS, CSS unico e leggero. JS caricato nel footer |
| Sicurezza | API key mai esposta nel frontend (verificare sorgente HTML nel browser). Nonce WP REST attivo. Input sanitizzati con `sanitize_text_field()` |

## Log
| Data | Evento |
|---|---|
| 2026-03-22 | Creazione SPEC.md con analisi completa del plugin v1.0.0 |
| 2026-03-22 | Plugin v1.0.0 — funnel 3 step + chatbot OpenAI + admin settings + preview.html |
