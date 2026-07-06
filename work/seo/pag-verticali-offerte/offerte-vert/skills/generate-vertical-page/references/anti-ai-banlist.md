# Anti-AI ban list — generate-vertical-page

Frasi/pattern da **escludere** dal copy. Producono spike su `page_avg_ai` del page-checker e rendono il testo riconoscibile come AI-generated. Lista estesa da `work/seo/team-kit/skills/page-checker/references/spam-ai-detection.md` + pattern osservati su pagine papernest riviste.

Uso: `scripts/check_banlist.py` esegue regex case-insensitive sul draft. Ogni match → sostituzione automatica con alternativa (mapping sotto) + re-check. Se dopo sostituzione il match persiste (alternativa non applicabile contestualmente) → fail gate.

## Livello 1 — filler universali (vietato assoluto)

| Pattern (regex) | Perché | Sostituzione |
|---|---|---|
| `nel mondo di oggi` | Anchor temporale vago, incipit AI tipico | — (tagliare frase intera) |
| `\bstrumento (utile|completo|essenziale)\b` | Qualificatori generici | `[strumento]` senza aggettivo |
| `guida (completa|definitiva|approfondita)` | Over-claim | `guida a` + topic specifico |
| `soluzione (efficace|ideale|migliore)` | Vago | frase riformulata con verbo concreto |
| `scegliere con consapevolezza` | Cliché SEO | `capire quale formula conviene` |
| `esplora le (migliori )?opzioni` | Call-to-action AI | `confronta le tariffe` |
| `scopri di più` | Micro-CTA AI | verbo specifico (`vedi il confronto`, `leggi l'approfondimento`) |
| `\bnel panorama (energetico|del mercato)\b` | Burocratese AI | — (taglia o sostituisce con `sul mercato libero`) |
| `\bè fondamentale (capire|sapere|conoscere)\b` | Sermone | rimuovere "è fondamentale", mantenere verbo |
| `\bgrazie a questo\b` | Connettore AI | sostituire con pronome specifico |
| `in sintesi,` | Riassunto AI boilerplate | — |
| `\bper quanto riguarda\b` | Burocratese AI | `su` / `per` |
| `\btenere in considerazione\b` | Verboso | `valutare` |
| `\bmettere in luce\b` | Metafora cliché | `mostrare` |
| `\bsvolge un ruolo (fondamentale|cruciale|chiave)\b` | Filler | `serve a` / `determina` |

## Livello 2 — incipit da evitare in H2/H3

| Pattern incipit | Sostituzione |
|---|---|
| `Come scegliere...` + nome commodity | domanda diretta (`Quanto costa...`) o fact-based (`Tariffe {commodity}: {numero} offerte sotto €X`) |
| `Tutto quello che devi sapere su...` | topic concreto |
| `Scopri...` (incipit H2) | verbo concreto |
| `La guida definitiva a...` | — |
| `I migliori {X} del 2026: [filler]` | `{X} {mese} {anno}: [claim concreto]` |
| `Perché scegliere...` | `Vantaggi [concreti]` + numero |

## Livello 3 — aggettivi superlativi stack

Blocco se in un singolo paragrafo compaiono ≥2 tra: **migliore, ottimale, ideale, perfetto, eccellente, straordinario, rivoluzionario**.

Fix: tenere al massimo 1, sostituire gli altri con dato concreto (prezzo, percentuale, nome fornitore).

Esempio:
- PRIMA: "L'offerta migliore e più conveniente per le famiglie ideali..."
- DOPO: "L'offerta Octopus Fissa 12M costa €0,12/kWh e si adatta a un consumo di 270 kWh/mese."

## Livello 4 — connettori monotoni

Se in 3 frasi consecutive compare lo stesso connettore → flag. Pattern osservati:

- `Inoltre, ... Inoltre, ... Inoltre, ...` → variare (`In più`, `Aggiungiamo che`, start di frase diretto)
- `Infatti, ... Infatti, ...` → max 1 per paragrafo
- `Quindi, ... Quindi, ...` → variare con `Di conseguenza`, `Per questo`, `Così`

## Livello 5 — marketing vuoto

| Pattern | Perché | Fix |
|---|---|---|
| `risparmia fino a €X senza impegno` | Claim senza numero puntuale | `stima €X/mese su 270 kWh (famiglia 4 persone)` |
| `offerta imbattibile` | Claim soggettivo | dato concreto (€/kWh vs PUN/PSV) |
| `prezzi competitivi` | Vago | confronto numerico con media mercato |
| `la scelta giusta per te` | Personalizzazione finta | segmento reale (es. `per famiglia 4 persone con consumo 270 kWh`) |
| `massimo risparmio garantito` | Claim illegale ARERA | — |

## Livello 6 — tempi verbali AI

- Frasi > 30 parole con 3+ subordinate → spezzare.
- Participio presente come soggetto astratto (`Scegliere bene significa...`) → verbo finito alla 2ª persona singolare (`Scegli bene: così...`).
- Passivo dove attivo funziona (`viene consigliato di...` → `ti consigliamo di...`).

## Esenzioni

Termini tecnici **non** sono ban list anche se ripetuti: PUN, PSV, ARERA, GSE, kWh, Smc, €/kWh, €/Smc, mercato libero, tutela, fisso, variabile, indicizzato. Nomi brand idem.

---

*v0.1 — 2026-04-21. Estende `work/seo/team-kit/skills/page-checker/references/spam-ai-detection.md`.*
