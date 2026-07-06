# Pre-Publication Audit: Enel o Hera
Data: 2026-04-01
URL target: papernest.it/luce-gas/compara/enel-o-hera/

## Verdetto: NOT READY
Score: 54/100
- Keyword: 65/100
- Content Quality: 45/100
- Information Gain: 70/100
- E-E-A-T: 63/100
- Humanization: 38/100

---

## Fix bloccanti (CRITICAL)

### C1 — Nome offerta Hera luce: "P Netto Condominio Luce Piu Verde_B1"
Questo e' chiaramente un codice interno, non un nome commerciale. Pubblicarlo cosi' distrugge la credibilita' della pagina.
→ **Fix**: sostituire con il nome commerciale reale dell'offerta Hera luce attualmente disponibile (verificare su heracomm.com o Portale Offerte ARERA). Se l'offerta non ha un nome consumer-facing, usare una descrizione editoriale tipo "Hera Luce Verde Condominio" e specificare nel subtitle che il nome e' una sintesi editoriale.

### C2 — Keyword stuffing nell'apertura TESTO
Frase attuale: "Per capire **meglio enel o hera opinioni** conviene confrontare..."
"Meglio enel o hera opinioni" e' infilata a forza e non e' italiano corretto.
→ **Fix**: riscrivere in modo naturale. Es: "Enel Energia e Hera Comm sono tra i fornitori piu' confrontati in Emilia-Romagna e nel Nord-Est. Chi cerca opinioni reali su Enel o Hera vuole capire..."

### C3 — Pro/contro Enel: copia-incolla dalla pagina Edison
I 3 bullet pro Enel e i 3 contro sono IDENTICI alla pagina enel-o-edison. Google vede questo come contenuto duplicato interno.
→ **Fix**: riscrivere i pro/contro Enel con angolo specifico per il confronto con Hera. Il differenziante Enel-vs-Hera e' diverso da Enel-vs-Edison: Hera e' forte nella multi-utility (gas + acqua + teleriscaldamento) ed e' un provider regionale. L'angolo deve essere "nazionale vs regionale" non "brand forte vs prezzo basso".

### C4 — Solo 2 recensioni Hera, entrambe negative
La keyword primaria e' letteralmente "meglio enel o hera **opinioni**" (Vol 450). Chi cerca "opinioni" si aspetta opinioni. 2 recensioni negative di Hera sono insufficienti e sbilanciate.
→ **Fix**: aggiungere almeno 2 recensioni Hera (1 positiva, 1 neutra/mista) da Facebook/Reddit. Cercare nei gruppi Facebook "bollette" e su r/bollette per esperienze Hera. Aggiornare `reviews.json`.

### C5 — Template pattern identico alle altre 7 pagine
Stesse sezioni, stessa struttura, stessi blocchi "Perche' scegliere". Expert card identica parola per parola (con brand swappati). Il core update 2026 filtra questo pattern.
→ **Fix**: questa pagina ha un'opportunita' unica: Hera e' un provider **regionale** con multi-utility. Costruire attorno a questo angolo: "Se abiti in Emilia-Romagna e usi gia' Hera per acqua o teleriscaldamento, ha senso valutare il bundle. Se sei fuori dal territorio Hera, Enel e' l'opzione naturale."

---

## Miglioramenti consigliati (WARNING)

### W1 — INTRO: keyword "opinioni" assente
L'INTRO (ppn-intro) non contiene "opinioni", che e' la keyword con piu' volume (450). Compare solo nel tag ppn-intro come "meglio Enel o Hera opinioni" ma in modo forzato.
→ **Fix**: riscrivere l'INTRO integrando "opinioni" naturalmente. Es: "In questa guida confrontiamo Enel Energia e Hera Comm con dati aggiornati, recensioni reali e le opinioni di chi li ha provati."

### W2 — Nessuna menzione della dimensione geografica
Hera opera prevalentemente in Emilia-Romagna, Veneto, Friuli, Marche. Enel e' nazionale. Nessun competitor copre questo angolo, ed e' il singolo piu' grande differenziante tra i due.
→ **Fix**: aggiungere un paragrafo o H3 "Copertura territoriale: dove opera Hera rispetto a Enel" — questo e' Information Gain puro.

### W3 — CTA info-text usa placeholder generico
`info-text="$IT_Enel_legal_Text$"` — verificare che il placeholder includa anche Hera nella dichiarazione di non-partnership. Il CTA della pagina Edison usa un testo esplicito ("Papernest non e' partner di Enel Energia ne' di Edison Energia").
→ **Fix**: se il placeholder non menziona Hera, sostituirlo con testo esplicito come nella pagina Edison.

### W4 — Expert card: stesso testo di tutte le altre pagine
"La scelta migliore dipende dal tuo profilo" + i 4 box sono identici (con brand swappati). Zero valore aggiunto.
→ **Fix**: riscrivere con angolo Hera-specifico. Es: "Hera ha un vantaggio netto se sei gia' cliente per acqua o gas nella sua area. Il bundle multi-utility abbatte i costi di gestione. Fuori dal territorio Hera, Enel resta la scelta naturale per capillarita' e servizi digitali."

### W5 — Link interni diversi dalla pagina Edison
Edison usa `/luce-gas/operazioni/cambio-fornitore-luce-gas/` e `/luce-gas/trasloco/voltura-contatore/`. Hera usa `/luce-gas/cambio-fornitore-luce-gas/` e `/energia/voltura/`.
→ **Fix**: verificare quali URL sono canonici e allineare. Non serve che siano uguali, ma che puntino tutti a pagine attive.

### W6 — Mancano keyword long-tail
Keyword non coperte:
- "conviene hera o enel energia" (Vol 20)
- "luce hera o enel" (TP 250)
- "gas hera o enel"
→ **Fix**: usare H3 come "Luce: conviene Hera o Enel?" e "Gas: meglio Hera Comm o Enel Energia?"

### W7 — Nessuna sezione FAQ / People Also Ask
La SERP ha "People also ask" attivo. Aggiungere 3-5 FAQ. Suggerimenti:
- "Conviene Hera o Enel per il gas?"
- "Hera Comm e' affidabile?"
- "Come passare da Hera a Enel (o viceversa)?"
- "Enel o Hera: chi costa meno ad aprile 2026?"

---

## Note (INFO)

### I1 — Keyword primaria con volume molto alto
"meglio enel o hera opinioni" ha Vol 450 e TP 250. E' 4.5x il volume del cluster Edison. Questa pagina merita piu' investimento editoriale di Edison.

### I2 — Trend in calo ma ancora forte
SV trend: da 2.799 (picco 2024) a ~400 ora. Forecast -25%. Il volume sta scendendo ma 450/mese e' ancora ottimo con KD 0.

### I3 — SERP dominata da Selectra (3/4 posizioni)
Stessa debolezza della SERP Edison: contenuto template, nessuna recensione reale approfondita, nessun dato ARERA. Opportunita' concreta di top 3.

### I4 — Radar chart Hera: valori differenzianti
Hera ha "Profondita' Offerte Luce: 75" e "Gas: 54" — molto piu' alto di Enel. Questo dato e' un forte differenziante che va valorizzato nel testo (attualmente citato solo nel radar).

---

## Keyword Coverage

| Keyword | Volume | Sezione attuale | Stato |
|---------|--------|----------------|-------|
| meglio enel o hera opinioni | 450 | H2 TESTO + INTRO | Coperta (ma forzata) |
| hera o enel | 20 | Testo | Coperta |
| meglio hera o enel | 20 | — | Parziale |
| conviene hera o enel energia | 20 | — | **Mancante** |
| enel o hera | 10 | URL slug | Parziale |
| luce hera o enel | TP 250 | — | **Mancante** |
| gas hera o enel | — | — | **Mancante** |
| hera comm o enel | — | Menzione nel testo | Parziale |
| conviene di piu enel o hera | — | — | **Mancante** |

---

## Information Gain Assessment

**Cosa aggiungiamo vs competitor**:
1. Radar chart con scoring proprietario (unico nella SERP)
2. Recensioni reali da YouTube/Reddit/Facebook (competitor: max 2 riciclate)
3. Metodologia trasparente in accordion
4. Expert card con autore verificabile

**Cosa manca rispetto al potenziale**:
1. **Angolo geografico/regionale** — il piu' grande gap. Hera e' un provider regionale, nessuno in SERP lo sfrutta come angolo
2. **Multi-utility bundle** — Hera offre gas + acqua + teleriscaldamento. Nessun competitor ne parla
3. **Opinioni approfondite** — la keyword ha "opinioni" ma abbiamo solo 2 recensioni Hera negative
4. **Segmentazione per profilo** — nessuno mostra il costo per single vs coppia vs famiglia
5. **Dati ARERA nel corpo** — radar chart li usa ma il testo no
6. **Confronto storico** — chi e' stato piu' stabile negli ultimi 12 mesi?

---

## Humanization Interventions

**Red flags rilevate**:

1. **Keyword stuffing visibile** — "Per capire meglio enel o hera opinioni conviene confrontare" non e' italiano. Un umano non scriverebbe mai cosi'.
→ Riscrivere: "Enel e Hera sono i due fornitori piu' confrontati da chi abita in Emilia-Romagna. Ecco cosa emerge dalle opinioni reali degli utenti e dai dati aggiornati."

2. **Simmetria artificiale totale** — ogni sezione ha la stessa struttura per entrambi i fornitori. Stessi bullet, stessa lunghezza, stessa apertura. Pattern AI evidente.
→ Rompere la simmetria: per Hera scrivere piu' sulla dimensione regionale/multi-utility, per Enel piu' sulla capillarita' nazionale e l'app.

3. **Pro/contro Enel = copincolla da Edison** — un utente che naviga entrambe le pagine se ne accorge. Google sicuramente.
→ Riscrivere da zero con angolo Hera-specifico.

4. **Hedging eccessivo** — "spesso competitiva", "in genere", "tendenzialmente", "generalmente" ripetuti. Nessuna affermazione diretta.
→ Sostituire con dati: "Hera ha 75 offerte luce attive su ARERA vs 41 di Enel — il catalogo piu' ampio"

5. **Zero riferimenti temporali** — nessuna data nel testo. Aggiungere "Ad aprile 2026", "Secondo l'ultimo aggiornamento ARERA".

6. **Expert card identica** — letteralmente la stessa di Edison/Estra/Iren/tutte. Google lo vede come boilerplate.
→ Riscrivere con consiglio specifico per coppia Enel-Hera.

**Score humanization: 38/100** — la pagina Hera ha problemi di humanization piu' gravi di Edison per via del keyword stuffing e della copia dei pro/contro.
