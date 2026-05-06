#!/usr/bin/env python3
"""Generate off-page article DOCX: Migliori offerte luce e gas maggio 2026"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "migliori-offerte-luce-gas-maggio-2026.docx")


def add_hyperlink(paragraph, text, url):
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")
    rPr.append(sz)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    new_run.append(rPr)
    new_run_text = OxmlElement("w:t")
    new_run_text.text = text
    new_run.append(new_run_text)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return paragraph


def add_run(paragraph, text, bold=False, italic=False, size=10, color=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = "Arial"
    if color:
        run.font.color.rgb = RGBColor(*color)
    return run


def add_mixed_paragraph(doc, segments):
    p = doc.add_paragraph()
    for seg in segments:
        kind = seg[1] if len(seg) > 1 else "text"
        if kind == "bold":
            add_run(p, seg[0], bold=True)
        elif kind == "link":
            add_hyperlink(p, seg[0], seg[2])
        elif kind == "placeholder":
            add_run(p, seg[0], italic=True, color=(150, 150, 150))
        else:
            add_run(p, seg[0])
    return p


def add_h2(doc, text):
    p = doc.add_paragraph()
    add_run(p, text, bold=True, size=13)
    return p


def add_placeholder(doc):
    p = doc.add_paragraph()
    add_run(p, "[INSERIRE IMMAGINE QUI]", italic=True, color=(150, 150, 150))
    return p


doc = Document()

style = doc.styles["Normal"]
font = style.font
font.name = "Arial"
font.size = Pt(10)

# ── UNSUBSCRIBE HEADER ──
p = doc.add_paragraph()
add_run(p, "Per cancellarsi, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
add_run(p, ".")

doc.add_paragraph("")

# ── INTRO TERESA MONACO ──
p = doc.add_paragraph()
add_run(p, "Buongiorno, {{Pix}}")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Sono ")
add_run(p, "Teresa Monaco", bold=True)
add_run(p, ", redattrice di Papernest, e editor della sezione del blog che si occupa delle informazioni e dei temi legati all'energia, alle nuove tendenze e alla sostenibilità.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Ti inviamo un articolo che mappa i migliori fornitori di energia a maggio 2026 per ciascuna combinazione di commodity e tipo di prezzo — luce, gas e dual su contratti fissi e variabili — con le stime mensili aggiornate su profili di consumo domestico medio. Una guida di riferimento per chiunque stia valutando un cambio di fornitore o la prima attivazione.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini aggiuntive, non esitare a contattarci.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per motivi di diritti d'autore.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Fonte: papernest.it")

doc.add_paragraph("")

# ── INIZIO DEL TESTO ──
p = doc.add_paragraph()
add_run(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO", bold=True)

doc.add_paragraph("")

# ── H1 TITLE ──
p = doc.add_paragraph()
add_run(p, "Offerte energia maggio 2026: i fornitori in testa per luce, gas e dual su fisso e variabile", bold=True, size=16)

doc.add_paragraph("")

# ── INTRO ──
add_mixed_paragraph(doc, [
    ("Il mercato libero dell'energia a maggio 2026 conta centinaia di offerte attive. Per orientarsi, questa classifica presenta i tre fornitori in testa per ciascuna combinazione di commodity e tipo di prezzo, calcolata su un ", "text"),
    ("profilo di consumo domestico medio", "bold"),
    (".", "text"),
])

doc.add_paragraph("")

# ══ H2 #1 — LUCE FISSO ══
add_h2(doc, "Offerte luce prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Sul segmento delle ", "text"),
    ("offerte luce a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
    (", su un profilo annuo da 2.700 kWh, la stima mensile più bassa a maggio 2026 appartiene a ", "text"),
    ("CVA Energie", "bold"),
    (" con CVA 7: ", "text"),
    ("€ 25,21 al mese", "bold"),
    (", con il prezzo della materia bloccato per 12 mesi indipendentemente dall'andamento del PUN. Al secondo posto ", "text"),
    ("Magis Energia", "bold"),
    (" con Magis Fix Web a € 29,38/mese, al terzo ", "text"),
    ("ENGIE Italia", "bold"),
    (" a € 32,14/mese.", "text"),
])

doc.add_paragraph("")

# ══ H2 #2 — LUCE VARIABILE ══
add_h2(doc, "Offerte luce prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Tra le ", "text"),
    ("offerte luce a prezzo variabile", "bold"),
    (", la classifica premia i contratti con ", "text"),
    ("spread zero sul PUN", "bold"),
    (" e quota fissa annua più contenuta. In cima ", "text"),
    ("SEV S.p.A.", "bold"),
    (" con SEV Tutela Libera Luce: spread 0,00 €/kWh, CCV di € 69,72/anno. Secondo posto per ", "text"),
    ("Asm Energia", "bold"),
    (" con Leggera Luce (CCV € 75,00/anno), terzo ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex (CCV € 84,00/anno). Il costo mensile finale dipende dall'andamento del ", "text"),
    ("mercato energetico", "link", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    (".", "text"),
])

doc.add_paragraph("")

# ══ H2 #3 — GAS FISSO ══
add_h2(doc, "Offerte gas prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Per le ", "text"),
    ("offerte gas a prezzo fisso", "bold"),
    (", calcolate su 960 Smc annui, la classifica di maggio 2026 è guidata da ", "text"),
    ("Enel Energia", "bold"),
    (" con Enel Fix Web Gas: ", "text"),
    ("€ 42,56 al mese", "bold"),
    (", prezzo bloccato 12 mesi, gestione digitale da app. Seguono ", "text"),
    ("eko-360.it", "bold"),
    (" a € 43,92/mese e ", "text"),
    ("Axpo Italia", "bold"),
    (" con Scegli Sereno GAS 2.0 a € 46,09/mese. Nessuna delle tre prevede penali per il ", "text"),
    ("cambio fornitore", "link", "https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/"),
    (" prima della scadenza.", "text"),
])

doc.add_paragraph("")

# ══ H2 #4 — GAS VARIABILE ══
add_h2(doc, "Offerte gas prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Tra le ", "text"),
    ("offerte gas a prezzo variabile", "bold"),
    (", indicizzate al PSV, la valutazione considera spread e quota fissa annua. Al primo posto ", "text"),
    ("Asm Energia", "bold"),
    (" con LEGGERA GAS: ", "text"),
    ("spread 0,00 €/Smc", "bold"),
    (" e CCV di € 75,00/anno. Secondo ", "text"),
    ("ENGIE Italia", "bold"),
    (" con Energia VedoChiaro, spread 0,03 €/Smc e CCV di € 84,00/anno. Terza ", "text"),
    ("Acea Energia", "bold"),
    (" con Acea Energia Sprint Web, spread 0,023 €/Smc e CCV di € 96,00/anno.", "text"),
])

doc.add_paragraph("")

# ══ H2 #5 — DUAL FISSO ══
add_h2(doc, "Offerte luce e gas (dual) prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Nel segmento delle ", "text"),
    ("offerte dual luce e gas a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/"),
    (" (profilo: 2.700 kWh + 1.400 Smc/anno), il costo mensile più basso è di ", "text"),
    ("Magis Energia", "bold"),
    (" con MIA FIX WEB Luce e Gas: ", "text"),
    ("€ 91,86 al mese", "bold"),
    (". Al secondo posto ", "text"),
    ("Iren Mercato", "bold"),
    (" con IREN Web Self Luce e Gas Prezzo Fisso a € 93,68/mese; terzo ", "text"),
    ("Octopus Energy Italia", "bold"),
    (" con Octopus Fissa 12M a € 96,14/mese.", "text"),
])

doc.add_paragraph("")

# ══ H2 #6 — DUAL VARIABILE ══
add_h2(doc, "Offerte luce e gas (dual) prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
add_placeholder(doc)
doc.add_paragraph("")

add_mixed_paragraph(doc, [
    ("Per le ", "text"),
    ("offerte dual indicizzate", "bold"),
    (" (luce su PUN, gas su PSV), la classifica di maggio 2026 premia ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex + Gas Flex: spread zero su entrambe le materie, CCV totale € 168,00/anno, stima di ", "text"),
    ("€ 117,16 al mese", "bold"),
    (". Secondo ", "text"),
    ("Sorgenia", "bold"),
    (" con Next Energy Sunlight Luce + Gas a € 118,74/mese. Terza ", "text"),
    ("Octopus Energy", "bold"),
    (" con Octopus Flex Luce + Gas a € 119,31/mese. Prima di scegliere, vale la pena confrontare ", "text"),
    ("fisso e variabile", "link", "https://www.papernest.it/luce-gas/guida/meglio-prezzo-fisso-indicizzato/"),
    (" in base al proprio profilo di consumo.", "text"),
])

doc.add_paragraph("")

# ── FINE DEL TESTO ──
p = doc.add_paragraph()
add_run(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO", bold=True)

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Fonte: papernest.it")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
add_run(p, " o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.")

p = doc.add_paragraph()
add_run(p, "Grazie in anticipo per la tua risposta.")

doc.save(OUTPUT_FILE)
print(f"DOCX salvato: {OUTPUT_FILE}")

# ── WORD COUNT ──
body = """Il mercato libero dell'energia a maggio 2026 conta centinaia di offerte attive. Per orientarsi, questa classifica presenta i tre fornitori in testa per ciascuna combinazione di commodity e tipo di prezzo, calcolata su un profilo di consumo domestico medio.

Sul segmento delle offerte luce a prezzo fisso, su un profilo annuo da 2.700 kWh, la stima mensile più bassa a maggio 2026 appartiene a CVA Energie con CVA 7: € 25,21 al mese, con il prezzo della materia bloccato per 12 mesi indipendentemente dall'andamento del PUN. Al secondo posto Magis Energia con Magis Fix Web a € 29,38/mese, al terzo ENGIE Italia a € 32,14/mese.

Tra le offerte luce a prezzo variabile, la classifica premia i contratti con spread zero sul PUN e quota fissa annua più contenuta. In cima SEV S.p.A. con SEV Tutela Libera Luce: spread 0,00 €/kWh, CCV di € 69,72/anno. Secondo posto per Asm Energia con Leggera Luce (CCV € 75,00/anno), terzo Illumia con Illumia Luce Flex (CCV € 84,00/anno). Il costo mensile finale dipende dall'andamento del mercato energetico.

Per le offerte gas a prezzo fisso, calcolate su 960 Smc annui, la classifica di maggio 2026 è guidata da Enel Energia con Enel Fix Web Gas: € 42,56 al mese, prezzo bloccato 12 mesi, gestione digitale da app. Seguono eko-360.it a € 43,92/mese e Axpo Italia con Scegli Sereno GAS 2.0 a € 46,09/mese. Nessuna delle tre prevede penali per il cambio fornitore prima della scadenza.

Tra le offerte gas a prezzo variabile, indicizzate al PSV, la valutazione considera spread e quota fissa annua. Al primo posto Asm Energia con LEGGERA GAS: spread 0,00 €/Smc e CCV di € 75,00/anno. Secondo ENGIE Italia con Energia VedoChiaro, spread 0,03 €/Smc e CCV di € 84,00/anno. Terza Acea Energia con Acea Energia Sprint Web, spread 0,023 €/Smc e CCV di € 96,00/anno.

Nel segmento delle offerte dual luce e gas a prezzo fisso (profilo: 2.700 kWh + 1.400 Smc/anno), il costo mensile più basso è di Magis Energia con MIA FIX WEB Luce e Gas: € 91,86 al mese. Al secondo posto Iren Mercato con IREN Web Self Luce e Gas Prezzo Fisso a € 93,68/mese; terzo Octopus Energy Italia con Octopus Fissa 12M a € 96,14/mese.

Per le offerte dual indicizzate (luce su PUN, gas su PSV), la classifica di maggio 2026 premia Illumia con Illumia Luce Flex + Gas Flex: spread zero su entrambe le materie, CCV totale € 168,00/anno, stima di € 117,16 al mese. Secondo Sorgenia con Next Energy Sunlight Luce + Gas a € 118,74/mese. Terza Octopus Energy con Octopus Flex Luce + Gas a € 119,31/mese. Prima di scegliere, vale la pena confrontare fisso e variabile in base al proprio profilo di consumo."""

wc = len(body.split())
print(f"Parole corpo articolo: {wc}")
print("✓ Entro 500" if wc <= 500 else f"✗ Superato di {wc - 500}")
