# Audit finale luce_testo.html

## Verdetto

Pubblicabile.

Il file supera il gate tecnico `run_gates.py` e il controllo WP hygiene: nessuna riga vuota dentro `<style>`/`<script>`, niente inline handler, nessun colore fuori palette nei blocchi CSS, `font-family:inherit !important` presente. La struttura ora segue il template luce-variabile: cluster con 6 H3, accordion fornitori, confronto fisso/variabile, H2 formula, sentiment, carousel, orari con 3 H3, provider carousel e FAQ plain.

## Heading Quality

Buono. La gerarchia H2/H3 e' coerente e leggibile, senza salti semantici evidenti. Le differenze rispetto a `luce_variabile/codice_testo.html` sono informative e attese: fisso invece di variabile, prezzo bloccato invece di PUN, FAQ aggiunte come richiesto.

## Fact-check

Buono con micro-rischi da rifinire. Le spiegazioni su PUN, prezzo fisso, componenti regolate ARERA, fasce F1/F23/F2/F3 e cambio fornitore sono corrette a livello editoriale. Restano alcune soglie prezzo e stime che andrebbero datate o legate alla fonte interna di rilevazione prima del go-live.

## Qualita Italiano

Score: 4/5.

La prosa e' finalmente esplicativa e non telegrafica. I paragrafi chiave spiegano davvero soglie €/kWh, quote fisse, durata del blocco, sentiment e fasce orarie. Residuo: alcune frasi sono ancora lunghe e una parte del file conserva apostrofi ASCII (`e'`, `piu`) ereditati dalla bozza, quindi il ritmo e' buono ma non ancora da 5/5.

## 5 Fix Prioritari Residui

1. Riga 751: sostituire "piu" con "più" e valutare una virgola dopo "annui". Proposta: "Se superi i 3.000 kWh annui, pochi millesimi sul prezzo energia pesano più della promo iniziale."
2. Riga 837: alleggerire la frase sui fornitori, oggi molto lunga. Proposta: dividere in due frasi dopo "promessa di stabilità".
3. Riga 861: la soglia "0,10-0,12 €/kWh" va datata o ancorata alla rilevazione. Proposta: "Nelle rilevazioni di maggio 2026, sotto 0,10-0,12 €/kWh..."
4. Riga 1008: "sopra quella fascia pretendono un motivo forte" e' colloquiale ma un filo brusco. Proposta: "sopra quella fascia cercano una durata piu lunga o una quota fissa molto contenuta."
5. Riga 1277: convertire gli apostrofi ASCII nella FAQ. Proposta: "La durata più comune è 12 o 24 mesi..."

## Pattern Spam Telegrafici Residui

Lista vuota.

Controllati e non presenti: triple keyword telegrafiche, "Allaccio/Voltura/Subentro X: a, b, c; d", formule riciclate, "comparativaviene", sequenze "Innanzitutto/In secondo luogo/Infine", filler AI vietati.

## Verifiche Eseguite

- `awk '/<style>|<script>/{inblock=1} inblock && /^\\s*$/{print "BLANK at "NR} /<\\/style>|<\\/script>/{inblock=0}' offerte-vert/pages/luce/luce_testo.html` -> pulito
- `python3 offerte-vert/skills/generate-vertical-page/scripts/run_gates.py --dir /tmp/pvo_luce_gate` -> ALL GREEN
- `git diff --check -- offerte-vert/pages/luce/luce_testo.html` -> pulito
