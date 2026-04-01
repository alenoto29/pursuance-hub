# Pre-Publication Audit: Enel o Edison
Data: 2026-04-01
URL target: papernest.it/luce-gas/compara/enel-o-edison/

## Verdetto: NOT READY
Score: 62/100
- Keyword: 70/100
- Content Quality: 55/100
- Information Gain: 75/100
- E-E-A-T: 68/100
- Humanization: 42/100

---

## Fix bloccanti (CRITICAL)

### C1 — Prezzi incoerenti: Enel 84,90€ vs Edison 25,49€ luce
La differenza 3x e' sospetta e non contestualizzata. Se i dati sono corretti, manca una nota che spieghi perche' (diverso profilo consumo? diversa componente fissa?). Se sbagliati, vanno aggiornati.
→ **Fix**: verificare i prezzi sul Portale Offerte ARERA o sui siti ufficiali. Aggiungere nel subtitle del ppn-deal: profilo consumo di riferimento (es. "Profilo tipo: 1.200 kWh/anno, monorario") e fonte.

### C2 — Nome offerta gas Edison: "Offerte Gas Mercato Libero"
Non e' un nome offerta reale. Sembra un placeholder generico.
→ **Fix**: sostituire con il nome effettivo dell'offerta Edison gas attualmente commercializzata (es. "Edison WEB Gas", verificare su edisonenergia.it).

### C3 — Pro/contro generici senza dati verificabili
I bullet pro/contro sono opinioni vaghe riutilizzabili su qualsiasi fornitore:
- "Brand molto forte e affidabilita' alta" — cosa significa? Quale metrica?
- "Buon equilibrio tra prezzo e chiarezza" — quale prezzo? Rispetto a chi?
- "Assistenza variabile in base al canale" — quale canale? Che tempi?

→ **Fix**: ogni bullet deve contenere almeno un fatto specifico. Esempi:
- "Enel: 41 offerte luce attive sul Portale Offerte ARERA ad aprile 2026 — il catalogo piu' ampio tra i due"
- "Edison: spread PUN tra i piu' bassi del mercato libero (PUN + 0,011 €/kWh su Edison WEB)"
- "Enel: 1,4/5 su Trustpilot (37.000+ recensioni) — il servizio clienti e' il punto debole piu' citato"

### C4 — Template pattern identico alle altre 7 pagine X-or-Y
La struttura pro/contro, "Perche' scegliere X Luce/Gas", expert card e CTA sono copia-incolla con nomi swappati. Il core update 2026 filtra esattamente questo pattern.
→ **Fix**: riscrivere i blocchi "Perche' scegliere" con angolo unico per questa coppia. Per Edison-Enel il differenziante e': Edison ha pricing aggressivo su web, Enel ha ecosistema digitale piu' maturo. Costruire attorno a questo.

---

## Miglioramenti consigliati (WARNING)

### W1 — H2 principale non copre la keyword primaria
H2 attuale: "Meglio Enel Energia o Edison Energia? Confronto offerte luce e gas, recensioni e convenienza"
La keyword primaria e' "meglio enel o edison" (Vol 60, TP 100). L'H2 la copre, ma manca la variante "conviene" ("conviene edison o enel", "edison conviene rispetto ad enel").
→ **Fix**: aggiungere un H2 o H3 tipo "Conviene di piu' Enel o Edison? Analisi prezzo reale" nella sezione offerte.

### W2 — Expert card: "dipende dal tuo profilo" = zero valore
Tutti i competitor dicono la stessa cosa. L'esperto non esprime un'opinione.
→ **Fix**: far prendere posizione all'esperto. Es: "Per un profilo domestico standard (1.200 kWh/anno), a marzo 2026 Edison risulta piu' conveniente sulla componente energia. Ma se valorizzi stabilita' e gestione digitale, Enel ha un ecosistema piu' completo."

### W3 — Mancano keyword long-tail nel contenuto
Keyword con volume non coperte:
- "edison luce e gas recensioni" (Vol 2.600) — il carousel c'e' ma l'H3 non la targetta
- "enel energia offerte luce" (Vol 2.500) — coperta parzialmente
- "edison conviene rispetto ad enel" (parent keyword del cluster) — mai menzionata nel testo
→ **Fix**: integrare queste varianti nel testo in modo naturale, soprattutto nel primo paragrafo e negli H3.

### W4 — Link interni: URL voltura/subentro da verificare
I link puntano a `/luce-gas/operazioni/cambio-fornitore-luce-gas/`, `/luce-gas/trasloco/voltura-contatore/`, `/luce-gas/trasloco/subentro-contatore/`. Verificare che siano attivi e non reindirizzino.

### W5 — Nessuna sezione FAQ / People Also Ask
La SERP mostra "People also ask" come feature. Aggiungere 3-5 FAQ con schema markup (FAQPage) per catturare questi slot. Domande suggerite da integrare:
- "Edison conviene rispetto a Enel?"
- "Quanto si risparmia passando da Enel a Edison?"
- "Enel o Edison: chi ha il servizio clienti migliore?"

### W6 — Recensioni Edison: solo 3, tutte tiepide/negative
4 recensioni Enel (bilanciate) vs 3 Edison (1 positiva, 2 critiche). Il bilanciamento e' debole.
→ **Fix**: cercare 1-2 recensioni Edison positive su Reddit/YouTube per bilanciare il carousel.

---

## Note (INFO)

### I1 — Radar chart = forte Information Gain
Nessun competitor ha un sistema di scoring proprietario con radar chart. Questo e' il piu' grande differenziante della pagina. Mantenerlo e rafforzare la metodologia.

### I2 — Carousel recensioni reali = forte Information Gain
I competitor hanno 0-2 recensioni (spesso riciclate). Papernest ne ha 7 da YouTube/Reddit/Facebook con link alle fonti. Questo e' un vantaggio enorme per E-E-A-T.

### I3 — SERP a bassa competizione, dominata da Selectra
Le top 5 posizioni sono di 3 siti Selectra con contenuto template. KD 0. Con i fix sopra, top 3 e' raggiungibile.

### I4 — AI Overview attivo sulla SERP
Google mostra AI Overview per questa query. Strutturare il primo paragrafo come risposta diretta alla domanda "meglio enel o edison?" per essere citati nell'AIO.

---

## Keyword Coverage

| Keyword | Volume | Sezione attuale | Stato |
|---------|--------|----------------|-------|
| meglio enel o edison | 60 | H2 principale | Coperta |
| meglio edison o enel | 20 | H2 (variante) | Coperta |
| edison o enel | 20 | Primo paragrafo | Coperta |
| enel o edison | 20 | URL slug + testo | Coperta |
| edison o enel energia | 20 | — | Parziale (manca "energia") |
| meglio edison o enel energia | 10 | — | Parziale |
| conviene edison o enel | — | — | **Mancante** |
| edison conviene rispetto ad enel | parent kw | — | **Mancante** |
| edison luce e gas recensioni | 2.600 | Carousel presente ma H3 non targetta | **Parziale** |
| enel energia offerte luce | 2.500 | Sezione offerte | Parziale |

---

## Information Gain Assessment

**Cosa aggiungiamo vs competitor**:
1. Radar chart con scoring proprietario (nessun competitor ce l'ha)
2. 7 recensioni reali da 3 piattaforme con link alle fonti (competitor: 0-2 riciclate)
3. Metodologia documentata in accordion (competitor: nessuna trasparenza)
4. Expert card con autore reale linkato a pagina redazione

**Cosa manca rispetto al potenziale**:
1. Nessuna segmentazione per profilo consumo (single, coppia, famiglia)
2. Nessuna simulazione storica PUN/PSV (quanto avresti pagato negli ultimi 12 mesi)
3. Nessun dato ARERA citato nel corpo del testo (solo nella metodologia)
4. Nessun framework decisionale actionable (solo "dipende da te")
5. Nessuna menzione copertura geografica / canali fisici
6. Nessun schema markup FAQ

---

## Humanization Interventions

**Red flags rilevate**:

1. **Simmetria artificiale** — i blocchi "Perche' scegliere X Luce" e "Perche' scegliere Y Luce" hanno struttura identica (3 bullet, stessa lunghezza, stessa apertura). Riscriverli con lunghezze diverse e angoli asimmetrici.

2. **Hedging ripetitivo** — "in genere", "spesso", "tendenzialmente", "generalmente" compaiono 8+ volte. Ridurre a max 3 e sostituire con affermazioni dirette.
   - "Esperienza contrattuale in genere lineare" → "L'attivazione online richiede circa 10 minuti e il contratto e' leggibile"
   - "Spesso competitiva nel confronto iniziale" → "A marzo 2026, lo spread di Edison WEB Luce e' tra i piu' bassi: PUN + 0,011 €/kWh"

3. **Transizioni generiche** — "Per capire la convenienza reale, confronta sempre..." e' una frase filler. Tagliare o sostituire con un dato.

4. **Assenza di opinione editoriale** — nessuna frase nella pagina dice chiaramente "in questo confronto, X ha un vantaggio netto su Y per Z". L'esperto dice "dipende". Questo e' il pattern #1 filtrato dal core update.
   → Aggiungere almeno 2 frasi con presa di posizione chiara, supportate da dati.

5. **Mancano riferimenti temporali specifici** — nessuna data concreta nel testo (solo `$IT_today_date$` nel template). Aggiungere: "Ad aprile 2026", "Secondo i dati ARERA di marzo 2026".

**Score humanization: 42/100** — il contenuto legge come output AI non editato. I fix di humanization sono i piu' urgenti per il core update.
