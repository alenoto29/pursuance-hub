# Final Proofreading Checklist

Usa questa checklist come gate linguistico finale per HTML papernest. Non sostituisce il giudizio editoriale: serve a non dimenticare errori ricorrenti.

## Accenti e Apostrofi

| Corretto | Errore comune | Nota |
|---|---|---|
| è | e' / e quando è verbo | Verbo essere, accento grave |
| e | è quando è congiunzione | Congiunzione senza accento |
| perché | perche / perchè | Accento acuto |
| poiché, affinché, benché, finché | poichè, affinchè, benchè, finchè | Accento acuto |
| però, può, già, più | pero, puo, gia, piu | Accento grave |
| qualità, possibilità, stabilità | qualita, possibilita, stabilita | Accento grave |
| qual è | qual'è | Sempre senza apostrofo |
| un po' | un pò / un po | Apostrofo, non accento |
| d'accordo | d accordo / daccordo | Apostrofo |

In HTML, rispetta lo stile del file: se il testo usa `&egrave;` e `&eacute;`, correggi con entity equivalenti; se usa Unicode, usa lettere accentate.

## Ortografia e Convenzioni

- `papernest` resta minuscolo salvo inizio frase o contesto grafico già deciso.
- Non modificare brand, nomi offerte, sigle e acronimi: ARERA, PUN, PSV, POD, PDR, kWh, Smc, CCV, IVA.
- Non cambiare valute, unità di misura, separatori decimali o formule.
- Evita doppie spaziature nel testo visibile.
- In italiano non mettere spazio prima di virgola, punto, due punti, punto e virgola, punto interrogativo o punto esclamativo.
- Dopo punteggiatura forte, usa uno spazio salvo markup o fine nodo.
- Non abusare di punti esclamativi: su pagine informative di energia, in genere non servono.

## Grammatica

Controlla sempre:

- Concordanza soggetto-verbo: "le condizioni cambiano", non "le condizioni cambia".
- Concordanza nome-aggettivo: "tariffe aggiornate", "costo fisso annuo".
- Preposizioni articolate: "nel mercato libero", "della bolletta", "degli oneri".
- Articoli davanti a sigle e parole tecniche: "il PUN", "il PSV", "la quota fissa", "lo spread".
- Congiuntivo nelle ipotesi o frasi rette da verbi di dubbio/necessità: "se fosse", "qualora avessi", "è possibile che cambi".
- Pronomi chiari: evita "questo" o "lo" se il referente è ambiguo.

## Sintassi e Leggibilità

- Spezza o riorganizza frasi oltre 30-35 parole quando perdono chiarezza.
- Evita catene di subordinate con più di 2 incisi nello stesso periodo.
- Porta prima l'informazione utile all'utente, poi il dettaglio tecnico.
- Preferisci verbi concreti: "puoi confrontare", "la quota pesa", "il prezzo cambia".
- Evita nominalizzazioni pesanti: "l'attivazione dell'offerta avviene" può diventare "puoi attivare l'offerta".
- Ogni paragrafo deve avere un punto chiaro; se contiene due idee distinte, separale.

## Punteggiatura

- Usa la virgola per isolare incisi veri, non per spezzare meccanicamente ogni frase.
- Usa i due punti per introdurre esempi, formule o spiegazioni pratiche.
- Usa il punto e virgola solo se migliora la lettura tra due frasi coordinate lunghe.
- Non aprire parentesi se la frase può essere più chiara senza.
- Evita serie ripetute tipo "inoltre... inoltre..." o "puoi... puoi..." nello stesso blocco.

## Errori di Stile Ricorrenti

- "andare a + infinito" quando non serve: preferisci "confronta", "verifica", "calcola".
- "in maniera" ripetuto: spesso basta "in modo" o un avverbio più preciso.
- "per quanto riguarda" come apertura continua: varia o elimina.
- "è importante sottolineare" come filler: sostituisci con l'informazione concreta.
- "a 360 gradi", "nel panorama energetico", "gioca un ruolo cruciale": formule da rimuovere salvo ragione forte.

## Severità

- **Critico**: errore grammaticale, accento sbagliato, frase incomprensibile, registro sbagliato, modifica involontaria a dato.
- **Medio**: frase artificiale, ripetizione evidente, punteggiatura povera, heading spammy, tono incoerente.
- **Basso**: micro-fluidità, scelta lessicale migliorabile, variazione di ritmo.
