# RUNBOOK FASE 2 — HTML visuale unico (esecutore: GLM)

> ⛔ NON ESEGUIRE finché i 6 MD in `flows/` non sono passati da DOPPIA review (Claude + Alessandro).
> Se i 6 file non esistono tutti o Alessandro non ha confermato la review: STOP.

## Obiettivo

Un SOLO file HTML self-contained: `work/growth/appsflyer/flows/attribution-flows.html`
— versione visuale dei 6 flow doc, con selettore per passare da uno scenario all'altro.

## Fonte di verità

- **I 6 MD validati in `flows/` sono la SOLA fonte del contenuto.** Non gli spec, non il doc madre, non conoscenza tua. Se un MD e uno spec divergono, vince il MD (è quello reviewato).
- Riferimento stilistico: `work/growth/appsflyer/attribution-flow-map.html` (stessa cartella madre) — riprendi palette, tipografia e tono visivo per coerenza famiglia.

## Requisiti

1. **Self-contained**: CSS/JS inline, zero dipendenze esterne, zero fetch. Si apre con doppio click.
2. **Selettore scenari**: 6 tab/bottoni (01→06, etichette brevi: "Google × Android", "Meta × Android", "ASA × iOS", "Google × iOS", "Meta × iOS", "Organic"). Un solo scenario visibile alla volta. Vanilla JS.
3. **Per ogni scenario, in quest'ordine**:
   - TL;DR (bullet dal MD)
   - **Flusso visuale verticale**: gli step del viaggio dati come catena di card collegate da frecce (stile flow-map). Ogni card: nome step, cosa succede (1-2 frasi), ID in gioco (badge/chip), config richiesta (riga distinta).
   - Failure modes come callout di warning.
   - Riga BigQuery finale resa come tabellina monospace.
   - Sezioni slice/view-through dove il MD le ha.
4. **Badge tipo attribution** accanto al titolo scenario: deterministico (verde) / misto (giallo) / residuale (grigio).
5. **Marker `[DA VERIFICARE]`** visivamente distinti (chip arancione) — devono restare visibili, sono debito informativo dichiarato.
6. Responsive di base (leggibile su laptop; niente eccessi).

## Regole

1. Zero contenuto nuovo: ogni testo dell'HTML deve esistere (anche riformulato in breve) nel MD corrispondente. Sintesi ok, invenzione no.
2. Copertura: tutti gli step e tutti i failure mode di ogni MD devono comparire.
3. Un commit unico: `add: attribution flows visual HTML (6 scenari, selettore)`.
4. Non toccare MD, spec, doc madre.
5. No push.

## Self-check

- [ ] 6 scenari tutti presenti e navigabili
- [ ] Conteggio step per scenario = conteggio righe tabella MD
- [ ] Conteggio failure mode = conteggio callout MD
- [ ] `[DA VERIFICARE]` tutti presenti come chip
- [ ] File si apre offline senza errori console
- [ ] Nessun testo tecnico privo di riscontro nel MD
