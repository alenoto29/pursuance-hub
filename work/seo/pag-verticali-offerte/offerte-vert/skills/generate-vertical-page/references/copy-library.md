# Copy library — blocchi testuali variante per combo commodity+tariffa

Scopo: evitare cannibalizzazione/overlap testuale tra le 5 pagine verticali. Skill `generate-vertical-page` pesca una **variante deterministica** (hash(commodity+tariffa) → indice) per ogni blocco testuale.

Ogni sezione ha ≥3 varianti per combo. Se la combo ha meno varianti della soglia → fail gate (`run_gates.py`).

**Variabili sostituzione** (fatte in step 3 assemble):
- `{{MESE}}` → mese corrente italiano (`aprile`, `maggio`, ...)
- `{{ANNO}}` → anno (`2026`)
- `{{CONSUMO_REF}}` → stringa da `seed_consumi` (`270 kWh/mese per famiglia 4 persone` o `110 Smc/mese`)
- `{{MAIN_KW}}` → primary keyword (da seo-frame)

---

## Blocco 05 — H2 Fisso vs Variabile

Il blocco spiega la differenza fisso/variabile. L'angle cambia in base a `tariffa`: pagina fisso enfatizza stabilità; pagina variabile enfatizza cogliere ribassi PUN/PSV.

### 05-luce-fisso

**Variante 1**:
```
<h2 class="pvo-h2">Prezzo fisso o variabile: cosa conviene davvero</h2>
<p class="pvo-intro-p">Con il <strong>prezzo fisso</strong> blocchi il costo del kWh per 12 o 24 mesi: sai già quanto pagherai, al netto di oneri e imposte. Con il <strong>variabile</strong> il costo segue il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a>: scende quando il mercato scende, sale quando sale. Su {{CONSUMO_REF}} il fisso ti protegge da rincari improvvisi; il variabile ha senso solo se accetti il rischio e monitori la bolletta mese per mese.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Fisso o variabile per la luce: quale sceglie chi risparmia</h2>
<p class="pvo-intro-p">Il <strong>fisso</strong> è una scommessa sulla prevedibilità: paghi lo stesso €/kWh per tutto il contratto, anche se il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> raddoppia. Il <strong>variabile</strong> è una scommessa sul mercato: se il PUN cala, cala anche la tua bolletta. La differenza vera è il tuo profilo di rischio, non il prezzo di listino attuale.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Luce a prezzo fisso: quando conviene rispetto al variabile</h2>
<p class="pvo-intro-p">Un'offerta a <strong>prezzo fisso</strong> blocca il componente energia del tuo contratto per 12-24 mesi. Il <strong>variabile</strong>, invece, si aggancia al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> e cambia ogni mese. Su {{CONSUMO_REF}} il fisso costa di più nei mesi di PUN basso ma ti salva nei mesi di rincaro: è hedging, non risparmio assoluto.</p>
```

### 05-luce-variabile

**Variante 1**:
```
<h2 class="pvo-h2">Prezzo variabile luce: quando ti fa davvero risparmiare</h2>
<p class="pvo-intro-p">Con il <strong>variabile</strong> segui il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a>: il componente energia cambia mese per mese. Scende quando il mercato all'ingrosso scende, sale quando sale. Il <strong>fisso</strong> blocca lo stesso prezzo per tutto il contratto: sicurezza sopra a risparmio. Su {{CONSUMO_REF}}, il variabile ti premia se il PUN medio annuo resta sotto la soglia del fisso: l'hai visto nel 2023-2024.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Variabile o fisso sulla luce: perché il variabile oggi può convenire</h2>
<p class="pvo-intro-p">Il <strong>variabile</strong> è per chi legge la bolletta ogni mese e sa tollerare una bolletta più alta a gennaio. Il <strong>fisso</strong> è per chi vuole dormire tranquillo. Su {{CONSUMO_REF}} la differenza tra variabile medio 2025 e fisso attuale è di circa €10-25/mese, a favore del variabile se il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> non impenna.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Luce prezzo variabile: come funziona e a chi conviene</h2>
<p class="pvo-intro-p">Un contratto a <strong>prezzo variabile</strong> aggancia il tuo €/kWh al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a>. Mese per mese paghi il prezzo del mercato all'ingrosso + spread del fornitore. Il <strong>fisso</strong>, al contrario, blocca tutto per 12-24 mesi. Se {{CONSUMO_REF}} descrive la tua casa, il variabile conviene quando i future suggeriscono PUN in calo.</p>
```

### 05-gas-fisso

**Variante 1**:
```
<h2 class="pvo-h2">Gas prezzo fisso o variabile: cosa dice la bolletta</h2>
<p class="pvo-intro-p">Con il <strong>prezzo fisso</strong> sul gas blocchi il costo del Smc per 12 o 24 mesi. Con il <strong>variabile</strong> il componente materia prima segue il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>, l'indice del mercato all'ingrosso italiano del gas. Su {{CONSUMO_REF}} il fisso ti protegge dal caro-gas invernale; il variabile paga meno nei mesi miti ma può raddoppiare in un'ondata di freddo.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Fisso o variabile sul gas: cosa cambia in bolletta</h2>
<p class="pvo-intro-p">Un contratto <strong>fisso</strong> blocca il €/Smc per l'intera durata: nessuna sorpresa invernale. Un contratto <strong>variabile</strong> si aggancia al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a> e replica in bolletta i movimenti dei mercati energetici europei. Su {{CONSUMO_REF}} il fisso costa mediamente di più in estate, ma ti evita i picchi di gennaio-febbraio.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Prezzo fisso del gas: quando è davvero il più conveniente</h2>
<p class="pvo-intro-p">Il <strong>fisso</strong> sul gas è un'assicurazione: paghi un premio (prezzo medio più alto) in cambio di stabilità. Il <strong>variabile</strong>, collegato al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>, è scommessa sul mercato. Su {{CONSUMO_REF}} il fisso vince negli anni di crisi geopolitica (2022); il variabile vince negli anni calmi (2019-2021).</p>
```

### 05-gas-variabile

**Variante 1**:
```
<h2 class="pvo-h2">Gas prezzo variabile: quando ha senso davvero</h2>
<p class="pvo-intro-p">Il <strong>variabile</strong> sul gas segue il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>: paghi di meno quando il mercato all'ingrosso scende, di più quando sale. Il <strong>fisso</strong> blocca un €/Smc per 12-24 mesi. Su {{CONSUMO_REF}} il variabile è la scelta di chi consuma poco gas (case coibentate, appartamenti piccoli) e accetta volatilità stagionale.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Variabile o fisso sul gas: cosa conviene oggi</h2>
<p class="pvo-intro-p">Con il <strong>variabile</strong> il componente materia prima gas cambia mese per mese, agganciato al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>. Con il <strong>fisso</strong> paghi lo stesso €/Smc per tutto il contratto. Su {{CONSUMO_REF}} il variabile premia quando i future PSV indicano un inverno mite; il fisso è per chi vuole chiudere la partita senza più pensarci.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Prezzo variabile gas: come funziona e chi ne guadagna</h2>
<p class="pvo-intro-p">Un'offerta gas <strong>variabile</strong> aggancia il €/Smc al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>: paghi il prezzo del mercato all'ingrosso + spread del fornitore. Il <strong>fisso</strong>, al contrario, blocca tutto per 12-24 mesi. Su {{CONSUMO_REF}} il variabile è scommessa: conviene se stai tracciando il PSV e credi nei cali; il fisso è serenità.</p>
```

### 05-luce-gas-fisso

**Variante 1**:
```
<h2 class="pvo-h2">Dual luce e gas a prezzo fisso: due bollette, un solo prezzo bloccato</h2>
<p class="pvo-intro-p">Un'offerta <strong>dual</strong> a prezzo fisso blocca sia il €/kWh sia il €/Smc per tutto il contratto. Una sola bolletta, un solo fornitore, nessuna esposizione a <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> o <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a>. Su {{CONSUMO_REF}} il risparmio vero sul dual è pratico (gestione unica) prima che economico.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Luce e gas insieme a prezzo fisso: conviene davvero?</h2>
<p class="pvo-intro-p">Il <strong>dual fisso</strong> unisce luce e gas in un contratto solo con entrambi i componenti energia bloccati. La differenza con due contratti separati non è nel €/kWh o €/Smc — i fornitori raramente scontano il dual — ma nella gestione: una bolletta, un customer service, una scadenza.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Offerte dual fisso: quando vale la pena unire luce e gas</h2>
<p class="pvo-intro-p">Un'offerta <strong>dual</strong> a prezzo fisso ti dà stabilità su entrambe le commodity: niente rincari legati a <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> o <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/psv/">PSV</a> per 12-24 mesi. Su {{CONSUMO_REF}} ha senso se vuoi una sola fattura e un solo interlocutore: il risparmio economico è secondario.</p>
```

---

## Blocco 08 — H2 Orari (solo luce + dual; gas salta blocco)

### 08-luce-fisso

**Variante 1**:
```
<h2 class="pvo-h2">Monoraria, bioraria o multioraria: quale tariffa ti conviene</h2>
<p class="pvo-intro-p">La tariffa <strong>monoraria</strong> applica lo stesso €/kWh 24 ore su 24. La <strong>bioraria</strong> distingue due fasce: F1 (lunedì-venerdì 8-19) più costosa, F23 (sera/notte + weekend) più economica. La <strong>multioraria</strong> divide in 3 fasce (F1/F2/F3). Su {{CONSUMO_REF}}, bioraria conviene solo se usi lavatrice/asciugatrice/lavastoviglie dopo le 19 o nel weekend.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Tariffe luce per fasce orarie: monoraria, bioraria, multioraria</h2>
<p class="pvo-intro-p">Con la <strong>monoraria</strong> paghi lo stesso prezzo a tutte le ore — utile se non hai routine prevedibile. Con la <strong>bioraria</strong> risparmi dalle 19 alle 8 e tutto il weekend. La <strong>multioraria</strong> aggiunge una terza fascia (F2) per gli orari serali feriali. Su {{CONSUMO_REF}} la bioraria abbatte la bolletta solo se sposti almeno il 60% dei consumi fuori F1.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Luce bioraria o monoraria: quando vale la pena cambiare fascia</h2>
<p class="pvo-intro-p">La <strong>monoraria</strong> ha un unico prezzo €/kWh per tutto il giorno. La <strong>bioraria</strong> spezza il costo: F1 feriali 8-19 costa di più, F23 sera/notte e weekend meno. Su {{CONSUMO_REF}} la bioraria conviene se sei fuori casa tutto il giorno e usi elettrodomestici la sera: con profili diurni (famiglie con bambini piccoli) il vantaggio si azzera.</p>
```

### 08-luce-variabile

**Variante 1**:
```
<h2 class="pvo-h2">Fasce orarie sul variabile: bioraria e multioraria con il PUN</h2>
<p class="pvo-intro-p">Sul <strong>variabile</strong> le fasce orarie seguono gli stessi criteri del fisso (F1 feriali 8-19, F23 resto), ma il €/kWh di ogni fascia cambia col <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a>. La <strong>bioraria variabile</strong> premia chi sposta consumi notturni quando il PUN è strutturalmente più basso (overnight, weekend).</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Variabile bioraria o monoraria: cosa cambia in bolletta</h2>
<p class="pvo-intro-p">Con una tariffa <strong>variabile monoraria</strong> paghi lo stesso €/kWh legato al <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> a tutte le ore. Con la <strong>bioraria</strong> distingui F1 (8-19 feriali) da F23 (resto): il vantaggio vero è che nelle ore F23 il PUN è quasi sempre sotto la media — doppio sconto.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Multioraria variabile: le 3 fasce del mercato libero</h2>
<p class="pvo-intro-p">La <strong>multioraria</strong> divide il giorno in F1 (8-19 feriali), F2 (7-8 e 19-23 feriali + 7-23 sabato), F3 (notte e domenica). Su un contratto <strong>variabile</strong> ogni fascia replica il <a class="pvo-link" href="https://www.papernest.it/luce-gas/mercato-energetico/pun/">PUN</a> della fascia corrispondente: F3 è sempre la più economica perché il mercato all'ingrosso notturno costa meno.</p>
```

### 08-luce-gas-fisso

**Variante 1**:
```
<h2 class="pvo-h2">Fasce orarie luce sul dual fisso: come funzionano con il gas</h2>
<p class="pvo-intro-p">Nel <strong>dual fisso</strong> la parte luce può essere <strong>monoraria</strong> (stesso €/kWh 24/7) o <strong>bioraria</strong> (F1 8-19 feriali più cara, F23 più economica). La parte gas non ha fasce orarie — si paga per Smc consumato. Su {{CONSUMO_REF}} la bioraria sul dual ha senso solo se i consumi elettrici sono sbilanciati verso sera/weekend.</p>
```

**Variante 2**:
```
<h2 class="pvo-h2">Dual fisso con bioraria: quando la doppia bolletta conviene</h2>
<p class="pvo-intro-p">Il <strong>dual fisso</strong> ti dà flessibilità sulla parte luce: puoi sceglierla <strong>monoraria</strong>, <strong>bioraria</strong> o <strong>multioraria</strong>. Il gas resta a tariffa piatta (nessuna fascia). Su {{CONSUMO_REF}} conviene pensare alla fascia luce in funzione di quando usi gli elettrodomestici, non del gas.</p>
```

**Variante 3**:
```
<h2 class="pvo-h2">Tariffe a fasce nel dual: monoraria, bioraria e multioraria per la luce</h2>
<p class="pvo-intro-p">Sul <strong>dual</strong>, la componente luce segue le stesse fasce del mercato libero standard: <strong>monoraria</strong>, <strong>bioraria</strong> (F1 vs F23), <strong>multioraria</strong> (F1/F2/F3). Il gas resta sempre a prezzo piatto. Su {{CONSUMO_REF}} la fascia scelta sulla luce può cambiare la bolletta luce del 10-15%; sul gas non cambia nulla.</p>
```

---

## Note implementation

- **Selezione variante**: `variant_index = hash(f"{commodity}_{tariffa}_{block_id}") % 3`. Idempotente.
- **Aggiungere varianti**: ogni sezione deve mantenere ≥3 varianti. Aggiornare questo file quando si aggiunge una 4ª o 5ª.
- **Nuova combo non in libreria**: fail esplicito in `run_gates.py` (no fallback generico — rischierebbe AI drift).
- **Link interni nelle varianti**: quelli hardcoded (PUN/PSV) sono garantiti; lo script `pick_internal_links.py` aggiunge ulteriori link nei paragrafi neutri, evitando quelli già presenti.

---

*v0.1 — 2026-04-21. Estendere con audit SEO specifici per ogni combo quando disponibili.*
