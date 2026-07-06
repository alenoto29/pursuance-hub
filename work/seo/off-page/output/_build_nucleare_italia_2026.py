"""Build DOCX for off-page article: nucleare Italia 2026."""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path

OUT = Path(__file__).parent / "nucleare-italia-2026.docx"

PRIVACY = "https://www.papernest.it/confidenzialita/"
HOME = "https://www.papernest.it"

LINKS = [
    ("delibere ARERA", "https://www.papernest.it/luce-gas/mercato-energetico/arera/"),
    ("PUN", "https://www.papernest.it/luce-gas/mercato-energetico/pun/"),
    ("mercato energetico", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    ("mercato libero", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    ("costo del kWh", "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"),
    ("offerte luce", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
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
    "Crediamo che potrebbe interessarti il nostro articolo più recente sul ritorno "
    "del nucleare in Italia: la legge delega attesa entro l'estate 2026, il piano "
    "triennale di ricerca lanciato da ENEA e l'impatto reale del nuovo mix "
    "energetico sulla bolletta di famiglie e imprese."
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
r = h1.add_run("Nucleare, l'Italia riparte: 3 anni di ricerca e legge delega entro l'estate 2026")
r.bold = True
r.font.size = Pt(18)

doc.add_paragraph()

h2_1 = doc.add_paragraph()
r = h2_1.add_run("Il governo accelera: legge delega in arrivo entro l'estate")
r.bold = True
r.font.size = Pt(14)

p1 = doc.add_paragraph()
write_segments(p1, [
    ("plain", "Il governo ha messo il nucleare in cima all'agenda. In un incontro di "),
    ("bold", "90 minuti"),
    ("plain", " a Palazzo Chigi, la premier e i tre leader della maggioranza hanno deciso di accelerare. L'obiettivo è chiaro: portare in Parlamento la "),
    ("bold", "legge delega"),
    ("plain", " prima della "),
    ("bold", "pausa estiva del 2026"),
    ("plain", ", in modo da costruire entro l'anno il quadro normativo che mancava da decenni. A spingere c'è una doppia urgenza. Da un lato la crisi nello "),
    ("bold", "stretto di Hormuz"),
    ("plain", ", che ha fatto salire i prezzi dell'energia e ha riacceso il timore di nuove crisi sui mercati del gas. Dall'altro il bisogno di ridurre la dipendenza dall'estero, una sfida che pesa anche sulle "),
    ("link", LINKS[0][0], LINKS[0][1]),
    ("plain", " e sull'andamento del "),
    ("link", LINKS[1][0], LINKS[1][1]),
    ("plain", ". Il governo chiede inoltre a Bruxelles un'esenzione dalle regole del "),
    ("bold", "Patto di stabilità europeo"),
    ("plain", " per gli investimenti energetici. Il messaggio politico è netto: il nucleare non è più un tabù."),
])

doc.add_paragraph()

h2_2 = doc.add_paragraph()
r = h2_2.add_run("Mini-reattori, fusione e ricerca: cosa prevede il piano ENEA")
r.bold = True
r.font.size = Pt(14)

p2 = doc.add_paragraph()
write_segments(p2, [
    ("plain", "Sul fronte della ricerca, ENEA ha avviato il "),
    ("bold", "Programma di Ricerca Nucleare (PRN)"),
    ("plain", ", un piano di "),
    ("bold", "3 anni"),
    ("plain", " finanziato dal "),
    ("bold", "MASE"),
    ("plain", " e portato avanti con il CNR. L'idea è preparare il terreno per due tecnologie chiave. La prima sono i mini-reattori modulari, gli "),
    ("bold", "SMR"),
    ("plain", ": impianti più piccoli e veloci da costruire rispetto alle centrali tradizionali, che potrebbero arrivare entro il prossimo decennio. La seconda è la fusione nucleare, oggi ancora sperimentale, con tre laboratori italiani in prima linea: il "),
    ("bold", "DTT di Frascati"),
    ("plain", ", il centro di Brasimone e il consorzio "),
    ("bold", "RFX di Padova"),
    ("plain", ". Al progetto partecipano anche "),
    ("bold", "INFN"),
    ("plain", ", "),
    ("bold", "ENI"),
    ("plain", ", Acciaierie Venete e cinque università. La scadenza per i bandi universitari è il "),
    ("bold", "15 maggio 2026"),
    ("plain", ". L'investimento punta a rilanciare un settore fermo da decenni e a incidere, nel medio periodo, sul "),
    ("link", LINKS[2][0], LINKS[2][1]),
    ("plain", " italiano, oggi dominato dal "),
    ("link", LINKS[3][0], LINKS[3][1]),
    ("plain", ". Tra i temi affrontati anche sicurezza degli impianti e formazione di nuove competenze tecniche."),
])

doc.add_paragraph()

h2_3 = doc.add_paragraph()
r = h2_3.add_run("Bollette, mix energetico e 2030: l'impatto reale sui consumatori")
r.bold = True
r.font.size = Pt(14)

p3 = doc.add_paragraph()
write_segments(p3, [
    ("plain", "Per cittadini e aziende l'effetto del nucleare non sarà immediato. Le centrali, anche quelle modulari, richiedono anni di lavori prima di entrare in funzione, e nel frattempo la bolletta resta legata al "),
    ("bold", "gas"),
    ("plain", " e all'andamento del "),
    ("link", LINKS[4][0], LINKS[4][1]),
    ("plain", " sul mercato all'ingrosso. La strategia del governo guarda al "),
    ("bold", "periodo 2035-2050"),
    ("plain", ", allineandosi al "),
    ("bold", "Piano Nazionale Integrato per l'Energia e il Clima"),
    ("plain", ". L'idea è costruire un mix energetico più stabile, in cui il nucleare lavori insieme alle rinnovabili e garantisca corrente anche quando non c'è sole o vento. Nel breve periodo, però, chi vuole abbassare la bolletta deve guardare al mercato. Confrontare le "),
    ("link", LINKS[5][0], LINKS[5][1]),
    ("plain", " disponibili e valutare un "),
    ("link", LINKS[6][0], LINKS[6][1]),
    ("plain", " sono ancora le mosse più rapide per risparmiare. La sfida del nucleare resta di lungo termine: sicurezza energetica, indipendenza dall'estero e impegni climatici al 2030. La partita si gioca su più tavoli: industria, ricerca e regolamentazione europea."),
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
