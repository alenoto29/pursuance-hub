# High Energy Funnel (WordPress)

Plugin WordPress con:
- form a 3 step (bolletta -> consumi -> offerte)
- 3 offerte luce fittizie
- chatbot laterale con OpenAI API lato server

## Installazione
1. Carica `high-energy-funnel.zip` da WordPress: Plugin -> Aggiungi nuovo -> Carica plugin.
2. Attiva il plugin.
3. Vai in Impostazioni -> High Energy Funnel.
4. Inserisci `OpenAI API Key` e modello (default: `gpt-4.1-mini`).
5. Crea/modifica una pagina WordPress e inserisci lo shortcode:
   `[high_energy_funnel]`

## Sicurezza
- La API key resta lato server (mai esposta nel browser).
- Endpoint chat con rate limit base per IP.

## Core Web Vitals
- Nessuna libreria frontend esterna.
- JS vanilla piccolo, caricato nel footer.
- CSS unico e leggero.
- Nessun font esterno.

## Note
- Se la API key non e configurata, il chatbot usa risposte fallback locali.
- Le offerte sono volutamente fittizie.
