#!/usr/bin/env python3
"""DOCX off-page WHALE: energia rinnovabile Sud + prezzi zonali.
Struttura = work/off-page/output/gnl-europa-due-terzi-usa-2026.docx
8 link interni (solo pagine, no report/news/blog) + outreach Teresa Monaco."""
from docx import Document
from docx.shared import Pt
from docx.oxml.shared import OxmlElement, qn

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)


def add_hyperlink(p, text, url):
    part = p.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); rPr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rPr.append(u)
    r.append(rPr)
    t = OxmlElement("w:t"); t.text = text; r.append(t)
    h.append(r)
    p._p.append(h)


def para(runs, bold_para=False):
    """runs: (text, bold) | (text, 'link', url). bold_para=True -> tutta riga grassetto (H1/H2)."""
    p = doc.add_paragraph()
    for run in runs:
        if len(run) == 3 and run[1] == "link":
            add_hyperlink(p, run[0], run[2])
        else:
            text, bold = run
            rr = p.add_run(text)
            rr.bold = bold or bold_para
    return p


def line(text):
    doc.add_paragraph(text)


def blank():
    doc.add_paragraph("")


# ---------- OUTREACH HEADER ----------
p = doc.add_paragraph()
p.add_run("Per cancellarsi, ")
add_hyperlink(p, "clicca qui.", "https://www.papernest.it/confidenzialita/")
blank()
line("Buongiorno, {{Pix}}")
line("Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog che si occupa "
     "delle informazioni e dei temi legati all'energia, alle nuove tendenze e alla sostenibilita.")
# PARAGRAFO ADATTATO
line("Crediamo che potrebbe interessarti il nostro articolo piu recente sul paradosso energetico del "
     "Mezzogiorno: il Sud produce gran parte delle rinnovabili italiane ma paga le bollette piu care, "
     "perche il prezzo dell'elettricita e fissato dall'ultima centrale a gas accesa. Un'analisi sui "
     "prezzi zonali, sulla riforma bloccata e sull'opportunita dei data center, con focus su mercato "
     "energetico e bollette.")
line("Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i tuoi lettori. "
     "Puoi pubblicarlo cosi com'e o modificarlo a tuo piacimento in base alle tue necessita editoriali. "
     "Se hai bisogno di immagini aggiuntive, non esitare a contattarci.")
line("Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per motivi di "
     "diritti d'autore.")
blank()
line("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO")
blank()

# ---------- H1 ----------
para([("Energia rinnovabile al Sud: produce di piu ma paga le bollette piu care", False)], bold_para=True)
blank()

# ---------- H2 #1 ----------
para([("Il paradosso del Sud che produce e non risparmia", False)], bold_para=True)
para([
    ("Il ", False), ("Mezzogiorno", True), (" concentra gran parte degli impianti eolici e solari del Paese e "
        "guida la crescita delle ", False),
    ("offerte green", "link", "https://www.papernest.it/luce-gas/compara/offerte-green/"),
    (", eppure i suoi cittadini non vedono questo primato tradursi in ", False), ("bollette piu leggere", True),
    (". A denunciarlo e il presidente della Calabria Roberto Occhiuto, in un'intervista al Corriere della "
     "Sera del 7 giugno 2026: la riforma dei ", False), ("prezzi zonali", True),
    (", che differenzierebbe le tariffe in base ai costi di produzione locali, resta di fatto bloccata. Il "
     "risultato e che le regioni meridionali finiscono per ", False), ("sussidiare", True),
    (" quelle piu ricche del Nord, pagando un'energia che producono a basso costo ma tariffata con logiche "
     "nazionali uniformi. Per il consumatore, confrontare le ", False),
    ("offerte luce e gas", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/"),
    (" resta oggi l'unico margine di manovra concreto.", False),
])

# ---------- H2 #2 ----------
para([("Come funziona il prezzo marginale dell'energia", False)], bold_para=True)
para([
    ("Il nodo e nel meccanismo di formazione del prezzo sul ", False),
    ("mercato energetico", "link", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    (". L'elettricita non viene pagata in base al costo medio di produzione, ma al costo dell'", False),
    ("ultimo generatore", True), (" che chiude il divario tra domanda e offerta. Quell'impianto e quasi sempre "
        "una ", False), ("centrale a gas", True),
    (", la cui fonte fossile resta cara e volatile: cosi il prezzo sale anche quando gran parte dell'energia "
     "in rete arriva da fonti ", False), ("rinnovabili a basso costo", True),
    (". E il motivo per cui il ", False),
    ("prezzo unico nazionale", "link", "https://www.papernest.it/luce-gas/mercato-energetico/pun/"),
    (" appiattisce le differenze territoriali e cancella il vantaggio competitivo del Sud. L'effetto ricade "
     "direttamente sulla ", False),
    ("bolletta della luce", "link", "https://www.papernest.it/luce-gas/bolletta/"),
    (", dove la quota energia segue le quotazioni all'ingrosso piu che la fonte realmente utilizzata.", False),
])

# ---------- H2 #3 ----------
para([("Prezzi zonali e nuove opportunita: data center e accumuli", False)], bold_para=True)
para([
    ("La soluzione indicata e la ", False), ("tariffazione per aree geografiche", True),
    (", che premierebbe i territori piu efficienti avvicinando le condizioni del ", False),
    ("mercato libero", "link", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    (" ai reali costi locali. Secondo Occhiuto, se il Sud trattenesse anche solo il ", False),
    ("15% dei risparmi", True), (" generati, potrebbe attrarre ", False), ("data center", True),
    (" e industrie ad alto consumo, trasformando l'energia pulita in un fattore di attrazione straordinario. "
     "Per cogliere l'occasione servono pero investimenti in ", False), ("sistemi di accumulo", True),
    (" e nel potenziamento della rete elettrica, senza cui il surplus rinnovabile rischia di restare un "
     "potenziale inespresso. Nel frattempo, per le famiglie, valutare un ", False),
    ("cambio fornitore", "link", "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/"),
    (" e tenere d'occhio la ", False),
    ("bolletta del gas", "link", "https://www.papernest.it/luce-gas/bolletta/gas/"),
    (" restano gli strumenti piu rapidi per contenere la spesa.", False),
])

blank()
line("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO")
blank()

# ---------- FOOTER ----------
p = doc.add_paragraph()
p.add_run("Fonte: ")
add_hyperlink(p, "papernest.it", "https://www.papernest.it")
blank()
p = doc.add_paragraph()
p.add_run("Se non desideri piu ricevere email da Papernest, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
p.add_run(" o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti. "
          "Grazie in anticipo per la tua risposta.")

out = "/Users/alessandro.noto/pursuance-hub/work/off-page/output/energia-sud-prezzi-zonali-2026.docx"
doc.save(out)

# QA word count (solo corpo articolo: H1 + 3 H2 + 3 paragrafi)
import re
body = " ".join(p.text for p in doc.paragraphs)
# isola corpo articolo tra delimitatori
m = re.search(r"INIZIO DEL TESTO(.*?)FINE DEL TESTO", body, re.S)
words = len(re.findall(r"\w+", m.group(1))) if m else 0
print("Saved:", out)
print("Parole corpo articolo (H1+3 H2):", words)
