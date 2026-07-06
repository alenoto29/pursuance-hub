"""Build to_append.xlsx for Octopus from 2 reddit threads (manual md parse)."""
import openpyxl
from pathlib import Path

OUT = Path(__file__).parent / "to_append.xlsx"

URL_T1 = "https://www.reddit.com/r/ItaliaPersonalFinance/comments/opinioni-su-octopus"
URL_T2 = "https://www.reddit.com/r/bollette/comments/octopus-thread-2"  # PLACEHOLDER — replace

rows = [
    # Thread 01
    ("Io sto pagando meno con Eni, le tariffe indicate su octopus sono esenti Iva. Non il massimo della trasparenza su clienti privati.", "Bebebebeh", URL_T1),
    ("Di solito Octopus ha prezzi più che buoni ma non stracciati. Però da quel che vedevo le compagnie che fanno prezzi inferiori sono quelle che hanno una/due stelle su TrustPilot, e personalmente non ho voglia di impelagarmi con compagnie così.", "Unbundle3606", URL_T1),
    ("Io ho cambiato perché ENI mi offriva un prezzo migliore ma ero con Octopus e non posso che parlarne bene. Ottimo e anche in caso di domande estremamente pronti.", "Yuppiduuu", URL_T1),
    ("L'ho sempre usato quando vivevo in Italia e mi sono sempre trovata bene. Quando ho cambiato il codice fiscale mi hanno fatto loro la voltura in due minuti e mi hanno anche fatto il \"favore\" di rimborsarmi i costi per il gas. Sono sicura al 99% che un gestore classico me l'avrebbe addebitato dicendo che non poteva essere rimborsato, o l'avrebbe tirata per le lunghe.", "CapitalistFemboy", URL_T1),
    ("Mi trovo benissimo. Anche l'assistenza telefonica è ottima", "Outrageous-Stop4366", URL_T1),
    ("Passato a loro due anni fa e non posso che parlarne bene", "BRNRDCVL", URL_T1),
    ("ottimo octopus posso solo che consigliare, poi se escono con una tariffa migliore te le cambiano senza fare storie. Bollette chiare e assistenza veloce. Anche queste cose hanno un valore.", "Last_Dot3125", URL_T1),
    ("Io mi trovo molto bene, la consiglio", "theitalianpastaboi", URL_T1),
    ("Anch'io ok con octopus, l'unico contatto che ho avuto con l'assistenza era perché avevano commesso un errore e mi hanno contattato direttamente loro per email (io non me n'ero neanche accorto), quindi niente da dire", "_crisz", URL_T1),
    ("Sono con loro da due anni, mai avuto problemi nemmeno con l'assistenza clienti. E lo scorso settembre quando ho visto che c'era un offerta 12 mesi più conveniente della mia gli ho scritto chiedendo il passaggio alla nuova tariffa ed è stato attivato dal mese successivo. Per ora mi godo 0,099 €/kWh conscio del fatto che (forse) non tornerà più.", "beerIsNotAcrime", URL_T1),
    ("Io mi trovo molto bene e come in tanti hanno detto puoi cambiare tariffa in un secondo semplicemente mandando loro un messaggio su whatsapp. L'assistenza tecnica e' ottima, celere e chiara e sono anche molto oneste. A me e' successo che per un periodo non ho piu' ricevuto le bollette della luce e avendo l'accredito diretto sul conto me ne sono accorto solo qualche mese dopo. Li ho contattati subito e si sono resi conto che era un problema loro e mi hanno pure fatto uno sconto sulle bollette arretrate.", "AcceptableAd789", URL_T1),
    ("Mi trovo molto bene, con auto elettrica c'e' anche l'offerta Intelligent Octopus che ti fa risparmiare un po'. Ottimo servizio clienti.", "maxblack72", URL_T1),
    ("ottimo consiglio molto", "Internal_Somewhere22", URL_T1),
    ("Dopo averli provati un po' tutti posso dire che Octopus mi sembra di gran lunga il migliore e sicuramente il più onesto.", "TantoSugo", URL_T1),
    ("ignora completamente il claim, Octopus va bene perché ottimi prezzi e ottimo servizio clienti. L'energia tanto arriva sempre dallo stesso distributore, tu puoi scegliere solo chi te la fattura.", "janeshep", URL_T1),
    ("E' che a una larga fetta di popolazione è stato fatto il lavaggio del cervello (lo chiamerei braingreenwashing) su questi temi tipo ESG, e il marketing ne tiene conto. Comunque io ce l'ho ed è ottimo sotto ogni punto di vista.", "MICSme", URL_T1),
    # Thread 02
    ("Ho gas + luce dove abito in affitto e ho gas e luce dai miei genitori, idem per dei parenti che cercavano come risparmiare (avevano tariffe e bollette fuori di testa). Assistenza rapida via whatsapp o email, coi codici amico se diffondi il verbo hai sconti/bonus, se la tariffa cambia anche se hai la fissa puoi chiedere adeguamento, ecc ecc. per ora mi trovo benissimo!", "obyboby", URL_T2),
    ("Io penso di essere in octopus da due anni e sono stra soddisfatto. Non tanto per le condizioni economiche perché quelle può esserci sempre un qualcuno che ti fa pagare un centesimo di meno, ma per la facilità di utilizzo del servizio clienti che in un paio di ore al massimo ti risponde sempre via whatsapp. In più avrò cambiato 6/7 volte le tariffe sempre via whatsapp. senza penali, senza costi e con effetto praticamente immediato.", "Hungry-Long-4578", URL_T2),
    ("Anche io sono con octopus luce da 2 anni circa e da un anno anche col gas! Come dicono altri, assistenza impeccabile! Rispondo nel giro di qualche ora anche su whatsapp e sono super disponibili! Alla fine sono passati con loro anche i miei genitori e mia sorella! Senza contare che ogni volta che aggiornano la tariffa ed è migliore della tua basta un messaggio e ti aggiornano la tariffa, gratis, e bloccano il prezzo per altri 12 mesi ad ogni cambio!", "Alkeiros", URL_T2),
    ("Sono in octopus dal 2022. Uno dei primi clienti in Italia. Miglior fornitore della storia della penisola.", "Big_Piano_3920", URL_T2),
    ("Io mi trovo bene, anche se non mi hanno mai risposto su WhatsApp.", "urania1894", URL_T2),
    ("Octopus mi è sembra chiara e trasparente Se ci sono nuove offerte migliorative basta chiamare il servizio clienti che ti adegua la tariffa. Consigliato", "Druido_LifeStyle", URL_T2),
    ("Preparati a un assolutamente non sospetto decuplicarsi delle chiamate spam. Per il resto tutto ok", "Interesting_Plant173", URL_T2),
    ("Cambia subito è ottimo!!", "Historical-Brick-839", URL_T2),
    ("Io sono passato ad Octopus da circa 2 anni e mi trovo benissimo, sia per i prezzi (luce e gas), sia per il servizio clienti che qui in Italia è semplicemente perfetto, sia per i tempi di risposta sia per la professionalità degli addetti. Gestore che mi sento di consigliare.", "NoNerve7182", URL_T2),
    ("Mi trovo benissimo con Octupus. Sono da diversi anni con loro per luce e gas. Mi ricordano molto ILIAD, forse non sono i migliori come tariffe ma fanno quello che dicono senza sorprese. Non rischi di trovarti bollette milionarie perché qualche pseudo promozione è scaduta o hanno solo deciso di provare a fregarti.", "Tapiocapioca", URL_T2),
    ("Io mi trovo molto bene, ho solo energia elettrica però. ottimo servizio clienti, rispondono persone vere anche su whatsapp; consumi visibili giorno per giorno sul tuo account; costi finora bassi rispetto alle altre compagnie, anche se il costo dell'energia è solo una parte del costo totale. Non hanno un'app, ma puoi usare il loro sito web da cellulare.", "LogicalCricket8730", URL_T2),
    ("Ho gas e luce, mi trovo bene, i prezzi sono i più bassi che ho trovato. Gas ci sono appena passato, mi ha richiamato il vecchio gestore con una super offerta che é comunque il 30% più alta di octopus. Non mi pento", "PulsarAndBlackMatter", URL_T2),
    ("Cambia oggi senza pensarci due volte", "Riccetto86", URL_T2),
    ("Brutta esperienza nella gestione di una fatturazione errata (ovviamente in eccesso) addebitatami all'inizio del rapporto contrattuale con loro. Ho dovuto portarli in conciliazione per tutelarmi. Risposte rapide in assistenza clienti, il problema è il contenuto di quelle risposte 😅", "Lalli928", URL_T2),
    ("In octopus da 3 mesi dopo Hera: se con l elettricità spendo più o meno lo stesso, col gas spendo meno della metà (maledetta Hera!)", "ZimmerFrey", URL_T2),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "OCTOPUS"
ws.append(["TEXT", "AUTHOR", "PLATFORM", "SOURCE_URL", "N"])
for text, author, url in rows:
    ws.append([text, author, "reddit", url, 1])

last = ws.max_row
ws.cell(row=last + 1, column=6).value = f"=SUM(E2:E{last})"

wb.save(OUT)
print(f"Saved {OUT} — {len(rows)} rows")
