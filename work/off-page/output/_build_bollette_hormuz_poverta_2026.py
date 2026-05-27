"""Build DOCX for off-page article: bollette + Hormuz + povertà energetica 2026."""
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


OUT = Path(__file__).parent / "bollette-hormuz-poverta-energetica-2026.docx"

PRIVACY = "https://www.papernest.it/confidenzialita/"
HOME = "https://www.papernest.it"

LINKS = {
    "mercato energetico": "https://www.papernest.it/luce-gas/mercato-energetico/",
    "bolletta del gas": "https://www.papernest.it/luce-gas/bolletta/gas/",
    "cambio fornitore luce e gas": "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/",
    "costo del kWh": "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/",
    "indice PUN": "https://www.papernest.it/luce-gas/mercato-energetico/pun/",
    "bollette di luce e gas": "https://www.papernest.it/luce-gas/bolletta/",
    "offerte luce e gas": "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/",
}

TITLE = "Stangata 2026: bollette, benzina e spesa svuotano i conti di 11 milioni di italiani"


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
    "Crediamo che potrebbe interessarti il nostro articolo più recente sulla doppia "
    "stretta che pesa sulle famiglie italiane nel 2026: povertà energetica al 9,1%, "
    "crisi dello stretto di Hormuz che spinge il gasolio da riscaldamento al +38,1% "
    "e fa volare benzina e carrello della spesa, con quasi 11 milioni di persone "
    "a rischio povertà secondo l'ultimo rapporto ISTAT."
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

# Intro
p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "L'Italia è stretta in una "),
        ("bold", "morsa economica"),
        ("plain", " senza precedenti. Mentre i dati ISTAT 2025 fotografano "),
        ("bold", "10,8 milioni di persone"),
        ("plain", " a rischio povertà, la "),
        ("bold", "crisi dello stretto di Hormuz"),
        ("plain", " fa esplodere i prezzi sul "),
        ("link", "mercato energetico", LINKS["mercato energetico"]),
        ("plain", " ad aprile 2026. Bollette, carburanti e alimenti diventano un lusso per milioni di famiglie italiane già in difficoltà."),
    ],
)

doc.add_paragraph()
add_heading(doc, "Povertà energetica in crescita: i numeri che fanno paura", 14)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "I dati "),
        ("bold", "ISTAT 2026"),
        ("plain", " raccontano un'Italia che fatica a pagare la "),
        ("link", "bolletta del gas", LINKS["bolletta del gas"]),
        ("plain", " e a illuminare casa. La "),
        ("bold", "povertà energetica"),
        ("plain", " colpisce il "),
        ("bold", "9,1% delle famiglie"),
        ("plain", " nel 2024, in crescita rispetto al 7,7% del 2022 e al 9% del 2023. Un fenomeno strutturale che ISTAT definisce moltiplicatore di disagio."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Il dato più allarmante riguarda le "),
        ("bold", "Isole"),
        ("plain", ", dove la povertà energetica è esplosa "),
        ("bold", "dall'11,2% al 14,6%"),
        ("plain", ". Anche il "),
        ("bold", "Nord-Ovest"),
        ("plain", ", tradizionalmente più ricco, vede salire la quota dal 5,6% all'8% in due anni. Nessuna area geografica risulta immune."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Le categorie più colpite sono le "),
        ("bold", "famiglie monogenitoriali"),
        ("plain", " con minori (36,3% rischio povertà) e quelle con almeno un componente straniero (33,7%). Al Sud il rischio sale al 30,5%, nelle Isole al 35,4%, mentre il "),
        ("bold", "47,7% degli italiani"),
        ("plain", " non è riuscito a risparmiare nulla nell'ultimo anno e per molti valutare un "),
        ("link", "cambio fornitore luce e gas", LINKS["cambio fornitore luce e gas"]),
        ("plain", " resta l'unica leva concreta."),
    ],
)

doc.add_paragraph()
add_heading(doc, "Hormuz fa volare benzina e gasolio da riscaldamento", 14)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Ad aprile 2026 l'"),
        ("bold", "inflazione italiana"),
        ("plain", " risale al "),
        ("bold", "2,7% su base annua"),
        ("plain", ", trainata dal caos energetico. Il "),
        ("bold", "gasolio da riscaldamento"),
        ("plain", " segna un impressionante "),
        ("bold", "+38,1%"),
        ("plain", ", mentre il diesel da autotrazione cresce del 23%. Anche il "),
        ("link", "costo del kWh", LINKS["costo del kWh"]),
        ("plain", " subisce pressioni, con gli energetici non regolamentati al +5,4%."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "I "),
        ("bold", "prezzi alla pompa"),
        ("plain", " toccano livelli record: benzina a "),
        ("bold", "1,943 euro al litro"),
        ("plain", ", gasolio a "),
        ("bold", "1,977 euro al litro"),
        ("plain", " al 20 maggio 2026. Prima della crisi i valori si aggiravano sui 1,67 euro al litro. Un balzo che pesa su ogni rifornimento."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Dietro il rincaro c'è la "),
        ("bold", "chiusura dello stretto di Hormuz"),
        ("plain", ", snodo cruciale per i flussi globali di petrolio. La cascata si riflette sull'"),
        ("link", "indice PUN", LINKS["indice PUN"]),
        ("plain", " e sui prezzi all'ingrosso, colpendo energia, logistica e beni alimentari. Anche gli "),
        ("bold", "alimentari non lavorati"),
        ("plain", " registrano un +2%, completando il quadro di un'inflazione che torna a mordere."),
    ],
)

doc.add_paragraph()
add_heading(doc, "Quanto costa davvero la crisi alle famiglie italiane", 14)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "L'impatto economico è devastante. Secondo l'"),
        ("bold", "Unione Nazionale Consumatori"),
        ("plain", ", una famiglia media affronterà una "),
        ("bold", "stangata di 731 euro annui"),
        ("plain", ". Per una coppia con due figli la cifra sale tra "),
        ("bold", "1.024 e 1.233 euro l'anno"),
        ("plain", ". Il "),
        ("bold", "Codacons"),
        ("plain", " stima un costo macroeconomico complessivo di 23 miliardi di euro l'anno."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Il quadro sociale è altrettanto preoccupante. Il "),
        ("bold", "35,9% delle famiglie italiane"),
        ("plain", " considera pesanti le spese abitative, incluse le "),
        ("link", "bollette di luce e gas", LINKS["bollette di luce e gas"]),
        ("plain", ", mentre il "),
        ("bold", "22,4% fatica ad arrivare a fine mese"),
        ("plain", ". Il 5,2% della popolazione, oltre 2 milioni di persone, vive in condizioni di "),
        ("bold", "grave deprivazione materiale"),
        ("plain", "."),
    ],
)

p = doc.add_paragraph()
write_segments(
    p,
    [
        ("plain", "Si allarga anche l'"),
        ("bold", "insicurezza alimentare"),
        ("plain", ": nel 2025 il "),
        ("bold", "9,3% degli italiani"),
        ("plain", ", pari a circa "),
        ("bold", "5,4 milioni di persone"),
        ("plain", ", non può permettersi un pasto proteico adeguato. In questo scenario, confrontare le "),
        ("link", "offerte luce e gas", LINKS["offerte luce e gas"]),
        ("plain", " diventa una scelta concreta di tutela del bilancio familiare."),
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
