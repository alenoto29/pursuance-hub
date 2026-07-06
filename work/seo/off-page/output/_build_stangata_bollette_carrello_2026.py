"""Build DOCX for off-page article: stangata bollette carrello 2026."""
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


OUT = Path(__file__).parent / "stangata-bollette-carrello-2026.docx"

PRIVACY = "https://www.papernest.it/confidenzialita/"
HOME = "https://www.papernest.it"

LINKS = {
    "mercato energetico": "https://www.papernest.it/luce-gas/mercato-energetico/",
    "costo del kWh": "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/",
    "indice PUN": "https://www.papernest.it/luce-gas/mercato-energetico/pun/",
    "prezzo PSV": "https://www.papernest.it/luce-gas/mercato-energetico/psv/",
    "bollette di luce e gas": "https://www.papernest.it/luce-gas/bolletta/",
    "offerte luce e gas": "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/",
    "cambio fornitore luce e gas": "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/",
}

TITLE = "La stangata invisibile del 2026: fino a 1.233 euro in più e quasi 11 milioni a rischio"


def add_hyperlink(paragraph, text, url, bold=False, color="0563C1"):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color)
    rPr.append(c)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    if bold:
        rPr.append(OxmlElement("w:b"))
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def write_segments(paragraph, segments):
    for seg in segments:
        kind = seg[0]
        text = seg[1]
        if kind == "plain":
            paragraph.add_run(text)
        elif kind == "bold":
            run = paragraph.add_run(text)
            run.bold = True
        elif kind == "link":
            add_hyperlink(paragraph, text, seg[2])
        elif kind == "link_bold":
            add_hyperlink(paragraph, text, seg[2], bold=True)


def add_heading(doc, text, size):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = True
    run.font.size = Pt(size)
    return paragraph


doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

p = doc.add_paragraph()
add_hyperlink(p, "Per cancellarsi, clicca qui.", PRIVACY)

doc.add_paragraph()
doc.add_paragraph("Buongiorno, {{Pix}}")
doc.add_paragraph(
    "Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog "
    "che si occupa delle informazioni e dei temi legati all'energia, alle nuove "
    "tendenze e alla sostenibilità."
)
doc.add_paragraph(
    "Crediamo che potrebbe interessarti il nostro articolo più recente sulla nuova "
    "pressione di bollette, carburanti e carrello della spesa: nel 2026 la crisi "
    "dei prezzi può pesare fino a 1.233 euro l'anno sulle famiglie con figli, "
    "mentre quasi 11 milioni di italiani restano a rischio povertà."
)
doc.add_paragraph(
    "Ti inviamo questo articolo pensando che potrebbe essere interessante per te "
    "e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo "
    "piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini "
    "aggiuntive, non esitare a contattarci."
)
doc.add_paragraph(
    "Chiediamo solo che venga specificata la nostra fonte con la seguente "
    "annotazione per motivi di diritti d'autore."
)

doc.add_paragraph()
doc.add_paragraph("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO")
doc.add_paragraph()

add_heading(doc, TITLE, 18)
doc.add_paragraph()

add_heading(doc, "Energia, la miccia che accende tutti i prezzi", 14)
p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Aprile 2026 ha acceso una spia rossa sui conti delle famiglie: l'inflazione italiana è salita al "),
        ("bold", "+2,7%"),
        ("plain", " su base annua e al "),
        ("bold", "+1,1%"),
        ("plain", " su base mensile. La spinta arriva soprattutto dal "),
        ("link", "mercato energetico", LINKS["mercato energetico"]),
        ("plain", " italiano, scosso dalle tensioni legate allo Stretto di Hormuz. Gli energetici non regolamentati crescono del "),
        ("bold", "+5,4%"),
        ("plain", ", il gasolio da riscaldamento segna "),
        ("bold", "+38,1%"),
        ("plain", " e il diesel per i trasporti sale del "),
        ("bold", "23%"),
        ("plain", ". Il punto è che l'energia non resta mai ferma alla pompa: entra nei fertilizzanti, nei camion, nei macchinari e nel "),
        ("link", "costo del kWh", LINKS["costo del kWh"]),
        ("plain", ". Il segnale pesa perché l'aumento tendenziale non era così alto da fine 2023 e l'accelerazione mensile non toccava questi livelli dal "),
        ("bold", "2022"),
        ("plain", ". L'unico sollievo riguarda gli energetici regolamentati, in lieve calo dello "),
        ("bold", "0,3%"),
        ("plain", ", troppo poco per compensare la corsa delle altre voci. Quando si muovono l'"),
        ("link", "indice PUN", LINKS["indice PUN"]),
        ("plain", " e "),
        ("link", "prezzo PSV", LINKS["prezzo PSV"]),
        ("plain", ", la scossa arriva fino allo scaffale."),
    ],
)

doc.add_paragraph()
add_heading(doc, "Dal pieno al supermercato: il conto diventa quotidiano", 14)
p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Il rincaro non è una voce astratta da bollettino economico. Secondo l'Unione Nazionale Consumatori, per una famiglia media significa "),
        ("bold", "731 euro"),
        ("plain", " in più l'anno; per il Codacons l'aggravio medio sale a "),
        ("bold", "893 euro"),
        ("plain", ". Il carburante resta una miccia visibile: la benzina sulla rete stradale è indicata a "),
        ("bold", "1,943 euro/litro"),
        ("plain", " e, senza proroga del taglio accise, potrebbe superare i "),
        ("bold", "2 euro"),
        ("plain", ". Per una coppia con due figli, la forbice diventa quasi una mini-manovra domestica: da "),
        ("bold", "1.024"),
        ("plain", " a "),
        ("bold", "1.233 euro"),
        ("plain", " annui. Solo abitazione, acqua, elettricità, gas e combustibili pesano per "),
        ("bold", "204 euro"),
        ("plain", " sulla famiglia media, mentre il carrello della spesa aggiunge "),
        ("bold", "198 euro"),
        ("plain", ". Intanto pomodori fino a "),
        ("bold", "+33,6%"),
        ("plain", ", melanzane al "),
        ("bold", "+28,5%"),
        ("plain", " e piselli al "),
        ("bold", "+27,3%"),
        ("plain", " mostrano rincari a doppia cifra. Anche le "),
        ("link", "bollette di luce e gas", LINKS["bollette di luce e gas"]),
        ("plain", " finiscono nel mirino: per chi può scegliere, valutare le "),
        ("link", "offerte luce e gas", LINKS["offerte luce e gas"]),
        ("plain", " diventa una difesa concreta, non un dettaglio da rimandare."),
    ],
)

doc.add_paragraph()
add_heading(doc, "Quando la bolletta non si paga più: il rischio sociale", 14)
p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "La parte più dura è che molti non hanno margine per assorbire la nuova fiammata. Nel 2025 quasi "),
        ("bold", "11 milioni"),
        ("plain", " di persone in Italia risultano a rischio povertà, pari al "),
        ("bold", "18,6%"),
        ("plain", " della popolazione. La povertà energetica è salita dal "),
        ("bold", "7,7%"),
        ("plain", " del 2022 al "),
        ("bold", "9,1%"),
        ("plain", " del 2024, con picchi nelle Isole al "),
        ("bold", "14,6%"),
        ("plain", ". Il rischio non è distribuito in modo uniforme: sale al "),
        ("bold", "33,7%"),
        ("plain", " tra chi vive in famiglie con almeno un componente straniero e al "),
        ("bold", "36,3%"),
        ("plain", " nelle famiglie monogenitoriali con figli minori. Nel Sud arriva al "),
        ("bold", "30,5%"),
        ("plain", " e nelle Isole al "),
        ("bold", "35,4%"),
        ("plain", ". Nel 2025 il "),
        ("bold", "35,9%"),
        ("plain", " considera pesanti le spese per la casa, il "),
        ("bold", "22,4%"),
        ("plain", " arriva a fine mese con difficoltà e il "),
        ("bold", "47,7%"),
        ("plain", " non è riuscito a risparmiare. In questo scenario, monitorare consumi e valutare un "),
        ("link", "cambio fornitore luce e gas", LINKS["cambio fornitore luce e gas"]),
        ("plain", " può diventare una piccola scelta di sopravvivenza economica."),
    ],
)

doc.add_paragraph()
doc.add_paragraph("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO")
doc.add_paragraph()

p = doc.add_paragraph("Fonte: ")
add_hyperlink(p, "papernest.it", HOME)

doc.add_paragraph()
p = doc.add_paragraph()
p.add_run("Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p, "clicca qui", PRIVACY)
p.add_run(
    " o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista "
    "di contatti. Grazie in anticipo per la tua risposta."
)

doc.save(OUT)
print(f"Saved: {OUT}")
