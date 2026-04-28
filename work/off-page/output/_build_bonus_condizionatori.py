"""Build DOCX for off-page article: bonus condizionatori 2026."""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.enum.text import WD_BREAK
from pathlib import Path

OUT = Path(__file__).parent / "bonus-condizionatori-2026.docx"

PRIVACY = "https://www.papernest.it/confidenzialita/"
HOME = "https://www.papernest.it"

LINKS = [
    ("contatore della luce", "https://www.papernest.it/luce-gas/contatore/luce/"),
    ("delibere ARERA", "https://www.papernest.it/luce-gas/mercato-energetico/arera/"),
    ("costo del kWh", "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"),
    ("offerte luce", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
    ("mercato libero", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    ("offerte luce 6kW", "https://www.papernest.it/luce-gas/compara/offerte-luce-6kw/"),
    ("cambio fornitore", "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/"),
]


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
        b = OxmlElement("w:b")
        rPr.append(b)
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def run_bold(paragraph, text):
    r = paragraph.add_run(text)
    r.bold = True
    return r


def add_para(doc, text="", style=None):
    p = doc.add_paragraph(text, style=style)
    return p


def write_segments(paragraph, segments):
    """segments: list of tuples (kind, text, [url])
    kind: 'plain', 'bold', 'link', 'link_bold'."""
    for seg in segments:
        kind = seg[0]
        text = seg[1]
        if kind == "plain":
            paragraph.add_run(text)
        elif kind == "bold":
            run_bold(paragraph, text)
        elif kind == "link":
            add_hyperlink(paragraph, text, seg[2])
        elif kind == "link_bold":
            add_hyperlink(paragraph, text, seg[2], bold=True)


doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

# Header unsubscribe
p = doc.add_paragraph()
add_hyperlink(p, "Per cancellarsi, clicca qui.", PRIVACY)

doc.add_paragraph()

# Intro Teresa Monaco
doc.add_paragraph("Buongiorno, {{Pix}}")
doc.add_paragraph(
    "Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog "
    "che si occupa delle informazioni e dei temi legati all'energia, alle nuove "
    "tendenze e alla sostenibilità."
)
doc.add_paragraph(
    "Crediamo che potrebbe interessarti il nostro articolo più recente sul bonus "
    "condizionatori 2026, con detrazione fino al 50% su 96.000 euro di spesa: una "
    "guida pratica per cogliere l'incentivo prima della scadenza del 31 dicembre."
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

# INIZIO
doc.add_paragraph("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO")

doc.add_paragraph()

# H1
h1 = doc.add_paragraph()
r = h1.add_run("Bonus condizionatori 2026: detrazione del 50% e tetto a 96.000 euro fino a dicembre")
r.bold = True
r.font.size = Pt(18)

doc.add_paragraph()

# H2 #1
h2_1 = doc.add_paragraph()
r = h2_1.add_run("Aliquote 50% e 36%: a chi spettano e quanto si recupera")
r.bold = True
r.font.size = Pt(14)

p1 = doc.add_paragraph()
write_segments(p1, [
    ("plain", "Il bonus condizionatori 2026 conferma due aliquote distinte: "),
    ("bold", "50%"),
    ("plain", " per gli interventi sulla "),
    ("bold", "prima casa"),
    ("plain", " e "),
    ("bold", "36%"),
    ("plain", " per le altre destinazioni d'uso. La detrazione si applica a un tetto di spesa di "),
    ("bold", "96.000 euro per unità immobiliare"),
    ("plain", " se l'installazione rientra nel bonus ristrutturazioni, mentre l'ecobonus energetico fissa il limite a "),
    ("bold", "30.000 euro"),
    ("plain", " e sale a "),
    ("bold", "40.000 euro"),
    ("plain", " per singola unità nei condomini. Chi sceglie il "),
    ("bold", "Conto Termico 3.0"),
    ("plain", " può ottenere fino al "),
    ("bold", "65%"),
    ("plain", " di copertura, con versamento diretto sul conto corrente entro 60-90 giorni. Le aliquote attuali restano valide fino al "),
    ("bold", "31 dicembre 2026"),
    ("plain", ": dal 2027 scenderanno rispettivamente al 36% e al 30%. Il recupero avviene in "),
    ("bold", "10 rate annuali"),
    ("plain", " di pari importo. Prima dell'acquisto serve verificare la potenza disponibile sul "),
    ("link", LINKS[0][0], LINKS[0][1]),
    ("plain", ", spesso insufficiente per climatizzatori di taglia maggiore."),
])

doc.add_paragraph()

# H2 #2
h2_2 = doc.add_paragraph()
r = h2_2.add_run("Detrazione IRPEF in 10 rate o sconto in fattura: come scegliere")
r.bold = True
r.font.size = Pt(14)

p2 = doc.add_paragraph()
write_segments(p2, [
    ("plain", "Le modalità di richiesta sono tre. La prima è la classica "),
    ("bold", "detrazione IRPEF"),
    ("plain", ", suddivisa in 10 quote annuali e calcolata in dichiarazione dei redditi. La seconda è il "),
    ("bold", "Conto Termico 3.0"),
    ("plain", ", che eroga il contributo direttamente sul conto del beneficiario. La terza, riservata ad alcune opzioni, è lo "),
    ("bold", "sconto in fattura"),
    ("plain", " applicato dall'installatore. In tutti i casi è obbligatoria la "),
    ("bold", "comunicazione ENEA entro 90 giorni"),
    ("plain", " dal termine dei lavori. L'installazione deve essere eseguita da personale con "),
    ("bold", "patentino F-Gas"),
    ("plain", " e le pompe di calore devono rispettare i valori minimi di "),
    ("bold", "COP ed EER"),
    ("plain", ". Per l'ecobonus serve la dismissione obbligatoria dell'impianto obsoleto. Possono accedere proprietari, nudi proprietari, usufruttuari, inquilini con contratto, comodatari e aziende con partita IVA. Conviene consultare anche le "),
    ("link", LINKS[1][0], LINKS[1][1]),
    ("plain", " collegate ai requisiti di efficienza."),
])

doc.add_paragraph()

# H2 #3
h2_3 = doc.add_paragraph()
r = h2_3.add_run("Risparmio in bolletta: oltre l'incentivo, il vero guadagno")
r.bold = True
r.font.size = Pt(14)

p3 = doc.add_paragraph()
write_segments(p3, [
    ("plain", "Il bonus copre l'investimento iniziale, ma il vantaggio si misura anche sulla bolletta della luce. Le "),
    ("bold", "pompe di calore"),
    ("plain", " di nuova generazione assorbono meno energia degli impianti più datati: l'incidenza in bolletta dipende dal "),
    ("link", LINKS[2][0], LINKS[2][1]),
    ("plain", " applicato dal fornitore. Confrontare le "),
    ("link", LINKS[3][0], LINKS[3][1]),
    ("plain", " sul "),
    ("link", LINKS[4][0], LINKS[4][1]),
    ("plain", " consente di trovare tariffe più competitive rispetto alle condizioni standard. Per chi installa un impianto di taglia maggiore conviene verificare le "),
    ("link", LINKS[5][0], LINKS[5][1]),
    ("plain", ", pensate per assorbimenti più alti. Un "),
    ("link", LINKS[6][0], LINKS[6][1]),
    ("plain", " tempestivo può accompagnare l'investimento, sommando i propri effetti alla detrazione. Il consiglio è agire prima del "),
    ("bold", "31 dicembre 2026"),
    ("plain", ", ultimo termine per beneficiare delle aliquote piene del 50% e 36%."),
])

doc.add_paragraph()

# FINE
doc.add_paragraph("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO")

doc.add_paragraph()

# Fonte
p_fonte = doc.add_paragraph("Fonte: ")
add_hyperlink(p_fonte, "papernest.it", HOME)

doc.add_paragraph()

# Footer
p_footer = doc.add_paragraph()
p_footer.add_run("Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p_footer, "clicca qui", PRIVACY)
p_footer.add_run(" o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti. Grazie in anticipo per la tua risposta.")

doc.save(OUT)
print(f"Saved: {OUT}")
