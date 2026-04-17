# Italian Linguistic Audit — Reference

Benchmark quantitativo (Paisa corpus, 387K testi, 7.5M paragrafi) + regole grammaticali/sintattiche/ortografiche per audit rigoroso. Usato come riferimento Pilastro 3 dalla skill page-checker.

**Posizione**: deep linguistic — da professore di linguistica, non da spell-checker.

---

## Parte A — Grammatica

Controllare ogni categoria sul corpo testo visibile.

### A1. Concordanze

- **Soggetto-verbo** (numero, persona)
  - Errato: "Le offerte include energia verde" → "includono"
  - Errato: "Papernest e i suoi consulenti ti aiuta" → "aiutano"
- **Aggettivo-sostantivo** (genere, numero)
  - Errato: "tariffe convenienti e sicuro" → "sicure"
- **Participio passato con avere** — concordanza solo con clitico pronominale preposto
  - Corretto: "le offerte che ho visto" / "le ho viste"
  - Errato: "ho visti molte offerte" → "ho visto"
- **Participio passato con essere** — sempre concordato con soggetto
  - Errato: "Maria e venuto" → "e venuta"

### A2. Congiuntivi

- **Ipotesi (periodo ipotetico della possibilita)**: se + congiuntivo imperfetto → condizionale
  - Errato: "Se hai dubbi, dovresti..." → OK (ipotesi realta)
  - Errato: "Se **avrebbe** dubbi, dovrebbe..." → "Se **avesse**"
- **Verbi di opinione/volonta/timore**: penso che + congiuntivo
  - Errato: "Penso che e conveniente" → "sia"
  - Errato: "Sembra che costa meno" → "costi"
- **Benche / sebbene / nonostante**: sempre congiuntivo
  - Errato: "Benche costa poco" → "costi"

### A3. Reggenze verbali e preposizioni

Errori tipici nel contenuto energia:

| Errato | Corretto | Nota |
|---|---|---|
| "richiedere di un documento" | "richiedere un documento" | transitivo diretto |
| "fornire di energia" | "fornire energia" | transitivo diretto |
| "consigliare a fare qualcosa" | "consigliare di fare qualcosa" | verbo dichiarativo |
| "ringraziare per avere aiutato" | "ringraziare di avere aiutato" | |
| "risparmiare soldi sulla bolletta" | "risparmiare sulla bolletta" | |
| "approfittare l'offerta" | "approfittare **dell'** offerta" | `approfittare di` |
| "dipende da quanto consumi" | OK | |
| "dipende quanto consumi" | `dipende *da* quanto consumi` | mai senza `da` |

### A4. Pronomi

- **Gli / le**: `gli` maschile, `le` femminile. Oggi "gli" sostituisce "loro" ma non "le"
  - OK: "Gli scrivo" (a lui / a loro)
  - Errato: "Gli ho detto a Maria" → "Le ho detto"
- **Ne / ci**: `ne` per complemento indiretto "di qualcosa", `ci` per "a/in qualcosa"
  - "Ne parliamo" = di questo. "Ci penso" = a questo.
- **Si impersonale vs passivante**: attenzione al numero
  - "Si vendono offerte" (passivante plurale) ≠ "Si vende offerte" (errato)

### A5. Articoli

- Elisione: obbligatoria davanti a vocale per `lo/la` → `l'` (sempre)
- Obbligatorio `lo` davanti a: s+consonante, z, gn, ps, pn, x, y, semiconsonante i (ione)
  - OK: "lo sportello", "lo zucchero", "lo psicologo", "lo yogurt"
  - Errato: "il sportello" → "lo sportello"
- `un` / `un'`: `un'` solo femminile con apostrofo; `un` maschile senza
  - OK: "un amico" (m) / "un'amica" (f)
  - Errato: "un'altro" (m) → "un altro"

---

## Parte B — Sintassi

### B1. Analisi del periodo

Un periodo ben costruito ha:
- Una principale chiara
- Subordinate gerarchizzate (massimo 2 livelli di subordinazione senza perdere leggibilita)
- Soggetto esplicito quando il cambio di soggetto crea ambiguita

**Red flags sintattici**:

| Fenomeno | Esempio | Severita |
|---|---|---|
| Anacoluto (rottura costruzione) | "Le offerte, conviene attivarle subito" | Medio |
| Ambiguita soggetto | "Quando parli col consulente ti dice che..." (chi dice?) | Medio |
| Subordinata sospesa | "Perche se attivi l'offerta" (senza principale) | Critico |
| Nesting > 2 livelli | Subordinata dentro subordinata dentro subordinata | Medio |
| Coordinate slegate | "E le offerte. E anche il prezzo. E la qualita." | Basso (stile) |
| Frase nominale in prosa | Titoli OK, ma nel corpo "Un problema grosso." | Basso |

### B2. Connettori — uso corretto

Non tutti i connettori sono intercambiabili.

| Connettore | Funzione | Uso corretto |
|---|---|---|
| **quindi** | conclusivo | A quindi B (A causa B) |
| **infatti** | esplicativo | A. Infatti, B dimostra A |
| **perche** | causale | A perche B (B causa A) |
| **tuttavia / pero** | avversativo | A. Tuttavia, B contraddice A |
| **inoltre** | additivo | A. Inoltre, B si aggiunge |
| **ossia / cioe** | esplicativo | A, ossia / cioe B |
| **invece** | contrastivo | A. B, invece, ... |
| **pertanto / dunque** | conclusivo formale | Registro alto |

**Errori**: confusione quindi/perche (inversione causa-effetto), uso di "infatti" come semplice riempitivo, "pertanto" su registro colloquiale.

### B3. Distribuzione frasi (benchmark Paisa)

| Categoria | Range (parole) | Target % | Ruolo |
|---|---|---|---|
| Short | 5-12 | ~27% | Ritmo, enfasi, chiarezza |
| Medium | 13-20 | ~28% | Informazione principale |
| Long | 21-30 | ~25% | Ragionamento complesso |
| Very long | 31+ | ~19% | Spiegazioni profonde (con parsimonia) |

**Media**: 21 parole/frase.

**Red flags**:
- Deviazione > 10 punti % in almeno 2 categorie = testo sbilanciato
- 0% very long = testo appiattito
- >40% short = stile blog/sms, non editoriale

### B4. Punteggiatura (per 100 parole)

| Segno | Benchmark | Ruolo |
|---|---|---|
| , | 6-8 | Separazione, liste, appositive |
| : | 0.8-1.2 | Introduzione, spiegazione |
| ; | 0.5-0.8 | Coordinate stretta |
| ( ) | 0.8-1.2 | Inciso, chiarimento |
| — / – | 0.1-0.3 | Enfasi, inciso forte |
| ! | < 0.5 su testo informativo | |

### B5. Subordinazione — markers

Frequenza attesa in prosa naturale:

1. **che** (relativo/dichiarativo) — ~38%
2. **come** (comparazione/modo) — ~9%
3. **se** (ipotesi) — ~7%
4. **perche** (causa) — ~6%
5. **quando** (tempo) — ~3%
6. **dove** (luogo) — ~2%
7. **mentre** (contrasto/tempo) — ~2%

Sezione con 0 subordinate → prosa piatta, da segnalare.

---

## Parte C — Ortografia e convenzioni

### C1. Accenti

- **E / E'** (verbo essere): accento grave (`è`). In mancanza tipografica, `e'` ma mai "e" solo quando e verbo.
- **Perche / poiche / affinche**: accento **acuto** (`perché`, `poiché`, `affinché`) — mai grave
- **Piu / piu'**: accento grave (`più`)
- **Cosi / cosi'**: accento acuto (`così`)
- **Gia / gia'**: accento grave (`già`)
- **Qua / qui**: NO accento
- **Qual e**: senza apostrofo (`qual è`, non `qual'è`)

### C2. Apostrofi

- Elisione obbligatoria: `l'` davanti a vocale (solo `lo`/`la`)
- Troncamento con apostrofo:
  - `po'` (poco) sempre con apostrofo, NO accento
  - `da'` (imperativo di dare) con apostrofo
  - `ta'` (tieni), `fa'`, `va'`, `di'` — imperativi tronchi
- **Errato**: `po` senza apostrofo, `po` con accento (`pò`)
- **Errato**: `un'altro` → `un altro` (m), `un'altra` → OK (f)

### C3. Maiuscole

- Giorni della settimana: **minuscolo** (lunedi, martedi...)
- Mesi: **minuscolo** (gennaio, febbraio...)
- Nomi di popoli/nazionalita: minuscolo se aggettivo, maiuscolo se sostantivo
  - OK: "il mercato italiano" (agg.) / "gli Italiani" (sost.)
- Titoli di libri/opere: prima parola maiuscola, resto minuscolo (stile italiano)
- Entita ufficiali: maiuscolo (ARERA, GSE, Servizio Tutele Graduali)

### C4. E / ed, a / ad

- `ed` / `ad` SOLO davanti a vocale identica
  - OK: `ed e`, `ed essi`, `ad Ancona`
  - Errato: `ed il sabato` → `e il sabato`
  - Errato: `ad Milano` → `a Milano`
  - OK opzionale: `ed anche` (tollerato, non obbligatorio)

### C5. Numeri e unita

- Decimali: virgola (italiano), non punto
  - OK: `0,132 €/kWh`
  - Errato (in testo italiano): `0.132 €/kWh`
- Separatore migliaia: punto (`2.700 kWh`)
- Unita: spazio insecabile tra numero e unita (tipograficamente)
- `€` prima o dopo: entrambi accettati in italiano, coerenza nella stessa pagina
- Percentuali: senza spazio (`15%`) o con (`15 %`) — coerenza

---

## Parte D — Coerenza

### D1. Registro

papernest.it usa **tu**. Coerenza assoluta:

| Corretto (tu) | Errato (Lei/impersonale) |
|---|---|
| puoi risparmiare | puo risparmiare |
| la tua bolletta | la Sua bolletta |
| scopri le offerte | scopra le offerte |
| se hai dubbi | se avesse dubbi |
| ti consigliamo | Le consigliamo |
| contattaci | ci contatti |

Se una pagina mischia `tu` con impersonale ("si puo fare", "risulta possibile") = Medio. Se mischia `tu` con `Lei` = Critico.

### D2. Tono

Tono papernest: **informativo-pratico**, non marketing aggressivo, non burocratico.

**Fuori tono** (segnalare):
- Marketing: "scelta smart", "lasciapassare", "abbatti i costi", "offerta imperdibile"
- Burocratico: "risultano piu onerose", "abitazioni principali", "si evidenzia che", "di cui sopra"
- Colloquiale eccessivo: "tipo", "cioe", "boh", "comunque" (in testo scritto)
- Moralistico: "aiuta l'ambiente", "contribuisci a un mondo migliore", "per il bene di tutti"

### D3. Coerenza topica

Ogni sezione (H2) deve trattare il tema promesso. Check:

1. Il tema dell'H2 compare in almeno 2 frasi del primo paragrafo?
2. Nessuna sezione "devia" verso un altro topic (es. sezione su "biorarie" che parla per 3 paragrafi di generico risparmio)
3. I dati numerici citati in una sezione sono coerenti con quelli di altre sezioni (es. non dire "famiglia media 270 kWh/mese" in una sezione e "300 kWh/mese" in un'altra)
4. Nessuna ripetizione concettuale cross-sezione (es. "ridurre impatto ambientale" in 3 sezioni diverse con frase analoga)

### D4. Coerenza lessicale

- Stesso termine per lo stesso concetto (non alternare "tariffa" / "offerta" / "contratto" / "piano" a caso — coerenza)
- Sinonimi cycling = AI signal
- Acronimi: definire alla prima occorrenza, poi usare l'acronimo (es. "Garanzie d'Origine (GO)" → poi "GO")

---

## Parte E — Score 1-5 (rubrica)

Per Pilastro 3, assegnare score complessivo:

| Score | Meaning |
|---|---|
| 5 | Naturale, vario, senza errori. Editoriale di qualita |
| 4 | Buono, 1-2 finding bassi. Pubblicabile con minime correzioni |
| 3 | Accettabile ma meccanico. Qualche errore o filler. Correzioni medie |
| 2 | Sotto standard: errori grammaticali o registro incoerente, diverse riformulazioni necessarie |
| 1 | Scarso: letture come traduzione automatica / AI dump. Riscrittura massiccia |

**Fattori di peso**:
- Grammatica e ortografia: 30%
- Sintassi e analisi periodo: 25%
- Registro e tono: 15%
- Coerenza topica: 15%
- Ritmo e varieta frasi: 15%

### Anti-complacency

Score >= 4 ammesso SOLO se:
- Almeno 3 campioni casuali di paragrafo analizzati (non solo intro + chiusura)
- Tutti i benchmark quantitativi (distribuzione frasi, virgole, connettori) dentro range
- Almeno 1 pass dedicato alla grammatica (non solo lettura "a senso")
- Almeno 1 pass dedicato alla punteggiatura

Documentare ogni pass nel report.
