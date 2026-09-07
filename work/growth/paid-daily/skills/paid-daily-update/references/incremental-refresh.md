# Aggiornamento con finestre parziali

Usare quando Alessandro scarica solo un periodo recente e chiede di conservare lo
storico. Il classifier genera un manifest dei file selezionati: **non esegue il merge
storico**. L'HTML della dashboard non è la sorgente da cui recuperare i dati.

## Prima di classificare

- Salvare in `.tmp/` il manifest precedente e l'output aggregato per il confronto.
- Verificare i path sorgente del manifest: gli export archiviati fuori repo devono
  esistere. Se mancano, chiedere solo le sorgenti/finestre non recuperabili.
- Se Downloads contiene molti run, copiare i file del run corrente in una cartella
  dedicata sotto `~/paid-daily-exports/`, mantenendo i nomi originali. Passarla con
  `--from`. Non risolvere ambiguità di file vecchi estranei al run.
- Meta in pausa, confermata dall'utente: riusare la sorgente Meta storica e dichiararlo.
  Non richiedere un nuovo export per ripetere lo stesso storico. Questo non autorizza
  a rimuovere spesa passata né a inventare misure successive.
- Play: un nuovo `Device impressions` è una metrica distinta da `Total impressions`.
  Conservare l'eventuale serie Total storica, caricare Device nella serie dedicata e
  riportare separatamente la copertura. Non rinominare le colonne per superare il parser.

## Conservazione dello storico

Generare il manifest con il classifier / `build_manifest()`, poi applicare un merge
CSV deterministico alle sorgenti giornaliere tramite script locale ripetibile. Il
manifest finale deve puntare ai CSV uniti, conservati fuori repo, con provenienza
registrata in un report `.tmp/`.

- Leggere la finestra nuova dal nome originale/preambolo. Su serie sparse, il primo
  giorno con una riga non è necessariamente l'inizio della finestra.
- Sostituire **tutta la finestra nuova**: tenere le righe vecchie solo fuori da essa,
  poi aggiungere quelle nuove. Un merge per sole chiavi presenti manterrebbe eventi
  vecchi che l'export aggiornato non riporta più.
- Validare schema, date e numero di righe conservate/sostituite per ogni sorgente.
  Una metrica diversa non è uno schema equivalente.
- I report Google di periodo restano quelli nuovi e vengono riconciliati con i
  grafici nuovi prima del merge; non sommare report di periodo sovrapposti.
- BQ inventory: mantenere le osservazioni storiche, deduplicando snapshot identici.
  Il parser conta una sola volta ogni inventory e la prima firma per owner.
- Non portare `id`, `owner_id`, email o altri identificativi negli output: sorgenti BQ
  sempre fuori repo. `users` e `signatories` non sostituiscono `inspection_reports`.

## Verifica del run

Prima della pipeline, controllare che nessuna riga precedente alle nuove finestre sia
andata persa. Dopo la pipeline, verificare univocità delle chiavi aggregate, copertura,
privacy e delta rispetto al run precedente. La settimana PPC e la precedente devono
provenire entrambe dal nuovo `daily_latest.csv`; una rettifica dei costi passati è
attesa e non va sovrascritta con i numeri della vecchia slide.
