"""Build DOCX for off-page article: Gnl Europa - dipendenza Usa 2026."""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path

OUT = Path(__file__).parent / "gnl-europa-due-terzi-usa-2026.docx"

PRIVACY = "https://www.papernest.it/confidenzialita/"
HOME = "https://www.papernest.it"

LINKS = {
    "mercato_energetico": ("mercato energetico", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    "offerte_gas": ("offerte gas", "https://www.papernest.it/luce-gas/compara/offerte-gas/"),
    "mercato_libero": ("mercato libero", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    "bolletta_gas": ("bolletta del gas", "https://www.papernest.it/luce-gas/bolletta/gas/"),
    "offerte_luce_gas": ("offerte luce e gas", "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/"),
    "eni_plenitude": ("Eni Plenitude", "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/"),
    "cambio_fornitore": ("cambio fornitore", "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/"),
}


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


def write_segments(paragraph, segments):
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
    "dipendenza energetica europea: nel primo trimestre 2026 il 63% del Gnl Ue è "
    "arrivato dagli Stati Uniti, mentre la spesa complessiva per gas liquefatto ha "
    "superato i 131 miliardi di euro dal 2022. Un'analisi dei dati Ieefa con focus "
    "su Italia, infrastrutture e bollette."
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

h1 = doc.add_paragraph()
r = h1.add_run("Gnl, l'Europa importa nel 2026 due terzi dagli Usa: spesa Ue di 131 miliardi dal 2022")
r.bold = True
r.font.size = Pt(18)

doc.add_paragraph()

h2_1 = doc.add_paragraph()
r = h2_1.add_run("Stati Uniti primo fornitore: triplicate le importazioni di Gnl dal 2021")
r.bold = True
r.font.size = Pt(14)

p1 = doc.add_paragraph()
write_segments(p1, [
    ("plain", "Nel primo trimestre 2026 il "),
    ("bold", "63%"),
    ("plain", " delle importazioni europee di Gnl è arrivato dagli "),
    ("bold", "Stati Uniti"),
    ("plain", " e, sull'intero anno, la quota salirà ai due terzi. Secondo l'European Lng Tracker di Ieefa, entro il "),
    ("bold", "2028 o il 2029"),
    ("plain", " l'Ue potrebbe prendere dagli Usa l'"),
    ("bold", "80%"),
    ("plain", " del proprio gas liquefatto. Le importazioni di Gnl americano sono più che triplicate fra 2021 e 2025, passando da "),
    ("bold", "29,8 a 99,5 miliardi di metri cubi"),
    ("plain", ". Considerando Gnl e gas via tubo, Washington ha coperto il "),
    ("bold", "29%"),
    ("plain", " delle importazioni complessive dell'Ue, contro il "),
    ("bold", "25%"),
    ("plain", " dell'anno prima, ed è in traiettoria per superare la Norvegia, ferma intorno al "),
    ("bold", "30%"),
    ("plain", ". Il quadro ridisegna il "),
    ("link", LINKS["mercato_energetico"][0], LINKS["mercato_energetico"][1]),
    ("plain", " continentale e tra gennaio e marzo sei paesi hanno comprato oltre il 70% del proprio Gnl dagli Usa: Germania "),
    ("bold", "89%"),
    ("plain", ", Croazia 87%, Regno Unito 81%, Paesi Bassi 77%, Polonia 75% e Grecia 73%. Le "),
    ("link", LINKS["offerte_gas"][0], LINKS["offerte_gas"][1]),
    ("plain", " restano legate a queste rotte di approvvigionamento."),
])

doc.add_paragraph()

h2_2 = doc.add_paragraph()
r = h2_2.add_run("Russia e Qatar sotto pressione, ma il Gnl di Mosca segna un record")
r.bold = True
r.font.size = Pt(14)

p2 = doc.add_paragraph()
write_segments(p2, [
    ("plain", "Nonostante l'obiettivo Ue di uscire dal gas russo entro l'"),
    ("bold", "autunno 2027"),
    ("plain", ", gli acquisti europei di Gnl russo hanno toccato un "),
    ("bold", "record trimestrale"),
    ("plain", " nei primi tre mesi del 2026, con il "),
    ("bold", "13%"),
    ("plain", " dell'import totale e una crescita del "),
    ("bold", "16%"),
    ("plain", " anno su anno. La "),
    ("bold", "Francia"),
    ("plain", " è stata la prima destinazione, con il "),
    ("bold", "35%"),
    ("plain", " del proprio Gnl arrivato da Mosca, mentre Spagna (+43%), Belgio, Paesi Bassi e Portogallo hanno mantenuto rotte attive. Dal "),
    ("bold", "25 aprile 2026"),
    ("plain", " è scattato il divieto sugli acquisti spot di Gnl russo nel "),
    ("link", LINKS["mercato_libero"][0], LINKS["mercato_libero"][1]),
    ("plain", ", mentre i contratti di lungo periodo cesseranno da gennaio 2027. Sul fronte opposto, la crisi in Medio Oriente e le interruzioni qatariote hanno colpito il "),
    ("bold", "20%"),
    ("plain", " dell'offerta globale, con un calo del "),
    ("bold", "29%"),
    ("plain", " del Gnl dal Qatar verso l'Ue. La "),
    ("link", LINKS["bolletta_gas"][0], LINKS["bolletta_gas"][1]),
    ("plain", " resta esposta alle tensioni geopolitiche e alle differenze fra le "),
    ("link", LINKS["offerte_luce_gas"][0], LINKS["offerte_luce_gas"][1]),
    ("plain", " disponibili."),
])

doc.add_paragraph()

h2_3 = doc.add_paragraph()
r = h2_3.add_run("Italia tra Qatar e nuovi terminali, rigassificatori al 12% di utilizzo")
r.bold = True
r.font.size = Pt(14)

p3 = doc.add_paragraph()
write_segments(p3, [
    ("plain", "L'Italia nel 2025 ha importato il "),
    ("bold", "33%"),
    ("plain", " del proprio Gnl dal Qatar, ma nel primo trimestre 2026 il "),
    ("bold", "55%"),
    ("plain", " è arrivato dagli Usa, per una spesa di circa "),
    ("bold", "3,5 miliardi di euro"),
    ("plain", " nel solo 2025. Al convegno Aiee, il vice assistente di Donald Trump Jarrod Agen ha confermato la volontà di rafforzare l'export di gas verso Roma, mentre il ministro Pichetto Fratin ha aperto a contratti di lungo periodo, anche con garanzia pubblica e con operatori come "),
    ("link", LINKS["eni_plenitude"][0], LINKS["eni_plenitude"][1]),
    ("plain", ". Sul lato infrastrutture, il terminale di Ravenna a marzo 2026 lavorava al "),
    ("bold", "25%"),
    ("plain", ", mentre Panigaglia segna il "),
    ("bold", "12,4%"),
    ("plain", ", il più basso dell'Ue. Secondo Ieefa, fra 2025 e 2030 la capacità europea di rigassificazione crescerà del "),
    ("bold", "24%"),
    ("plain", " mentre la domanda di gas calerà del "),
    ("bold", "14%"),
    ("plain", ". Per le famiglie, un "),
    ("link", LINKS["cambio_fornitore"][0], LINKS["cambio_fornitore"][1]),
    ("plain", " resta lo strumento più rapido per limitare l'impatto sulle bollette."),
])

doc.add_paragraph()

doc.add_paragraph("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO")

doc.add_paragraph()

p_fonte = doc.add_paragraph("Fonte: ")
add_hyperlink(p_fonte, "papernest.it", HOME)

doc.add_paragraph()

p_footer = doc.add_paragraph()
p_footer.add_run("Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p_footer, "clicca qui", PRIVACY)
p_footer.add_run(" o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti. Grazie in anticipo per la tua risposta.")

doc.save(OUT)
print(f"Saved: {OUT}")
