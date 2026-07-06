#!/usr/bin/env python3
"""Generate off-page article DOCX: Bonus infissi 2026"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "bonus-infissi-2026.docx")


def add_hyperlink(paragraph, text, url):
    """Add a hyperlink to a paragraph."""
    part = paragraph.part
    r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")  # 10pt = 20 half-points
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


def add_run(paragraph, text, bold=False):
    """Add a run to a paragraph."""
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(10)
    run.font.name = "Arial"
    return run


def add_mixed_paragraph(doc, segments):
    """Add a paragraph with mixed bold/normal/hyperlink segments.
    segments: list of tuples (text, type, url_or_bold)
      type: 'text' | 'bold' | 'link'
    """
    p = doc.add_paragraph()
    for seg in segments:
        if seg[1] == "bold":
            add_run(p, seg[0], bold=True)
        elif seg[1] == "link":
            add_hyperlink(p, seg[0], seg[2])
        else:
            add_run(p, seg[0])
    return p


doc = Document()

style = doc.styles["Normal"]
font = style.font
font.name = "Arial"
font.size = Pt(10)

# ── HEADER UNSUBSCRIBE ──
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
add_run(p, "Crediamo che potrebbe interessarti il nostro articolo più recente su come le detrazioni fiscali per la sostituzione degli infissi nel 2026, attraverso Ecobonus e Bonus Casa, possano aiutare le famiglie italiane a ridurre i consumi energetici e abbattere i costi in bolletta.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini aggiuntive, non esitare a contattarci.")

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per motivi di diritti d'autore.")

doc.add_paragraph("")

# ── INIZIO DEL TESTO ──
p = doc.add_paragraph()
add_run(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO", bold=True)

doc.add_paragraph("")

# ── TITOLO H1 ──
p = doc.add_paragraph()
add_run(p, "Bonus infissi 2026: detrazioni confermate tra Ecobonus e Bonus Casa, cosa cambia per le famiglie", bold=True)
p.runs[0].font.size = Pt(15)

doc.add_paragraph("")

# ── H2 #1 ──
p = doc.add_paragraph()
add_run(p, "Aliquote invariate nel 2026: il doppio binario delle detrazioni", bold=True)
p.runs[0].font.size = Pt(15)

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "La sostituzione degli infissi resta tra gli interventi più incentivati nel panorama edilizio italiano. Per il ")
add_run(p, "2026", bold=True)
add_run(p, ", le aliquote di detrazione rimangono invariate rispetto al 2025: chi interviene sull'")
add_run(p, "abitazione principale", bold=True)
add_run(p, " può contare su una detrazione del ")
add_run(p, "50%", bold=True)
add_run(p, ", mentre per gli altri immobili l'agevolazione scende al ")
add_run(p, "36%", bold=True)
add_run(p, ". La riduzione delle aliquote è stata rimandata al biennio ")
add_run(p, "2027-2028", bold=True)
add_run(p, ", una finestra temporale che rende il 2026 l'ultimo anno per accedere alle condizioni più favorevoli. Due gli strumenti a disposizione: il ")
add_run(p, "Bonus Casa", bold=True)
add_run(p, ", disciplinato dall'articolo 16-bis del TUIR con un tetto massimo di spesa di ")
add_run(p, "96.000 euro", bold=True)
add_run(p, " per unità immobiliare, e l'")
add_run(p, "Ecobonus", bold=True)
add_run(p, ", regolato dal decreto-legge 63/2013 con un limite di ")
add_run(p, "60.000 euro", bold=True)
add_run(p, ". Per chi punta a ")
add_hyperlink(p, "risparmiare in bolletta", "https://www.papernest.it/luce-gas/guida/risparmiare-in-bolletta/")
add_run(p, ", la combinazione tra serramenti ad alta efficienza e un fornitore energetico competitivo può incidere significativamente sul ")
add_hyperlink(p, "costo medio della bolletta gas", "https://www.papernest.it/luce-gas/bolletta/gas/costo-medio/")
add_run(p, ".")

doc.add_paragraph("")

# ── H2 #2 ──
p = doc.add_paragraph()
add_run(p, "Ecobonus e Bonus Casa: requisiti tecnici e differenze operative", bold=True)
p.runs[0].font.size = Pt(15)

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Le due misure non sono intercambiabili e la scelta dipende dalla tipologia di intervento. L'Ecobonus richiede che i nuovi serramenti rispettino valori di ")
add_run(p, "trasmittanza termica (Uw)", bold=True)
add_run(p, " inferiori ai limiti stabiliti per la zona climatica dell'immobile ed è destinato esclusivamente alla sostituzione di infissi già esistenti, senza possibilità di creare nuove aperture. Il Bonus Casa, al contrario, offre maggiore flessibilità: consente anche modifiche a dimensioni e caratteristiche delle finestre rispetto a quelle preesistenti. Un vantaggio rilevante dell'Ecobonus è l'apertura ai ")
add_run(p, "soggetti IRES", bold=True)
add_run(p, " — imprese e società — mentre il Bonus Casa resta riservato ai contribuenti ")
add_run(p, "IRPEF", bold=True)
add_run(p, " con capienza fiscale. Attenzione alla novità del 2026: sconto in fattura e cessione del credito non sono più disponibili per questi interventi. Il recupero avviene esclusivamente tramite ")
add_run(p, "dichiarazione dei redditi", bold=True)
add_run(p, " (modello 730 o Redditi PF). Un intervento mirato sugli infissi incide direttamente sul ")
add_hyperlink(p, "consumo medio di gas", "https://www.papernest.it/luce-gas/guida/consumo-medio-gas/")
add_run(p, " per il riscaldamento domestico, rendendo l'abitazione più efficiente dal punto di vista del ")
add_hyperlink(p, "riscaldamento", "https://www.papernest.it/luce-gas/riscaldamento/")
add_run(p, ".")

doc.add_paragraph("")

# ── H2 #3 ──
p = doc.add_paragraph()
add_run(p, "Adempimenti e impatto concreto sulle famiglie italiane", bold=True)
p.runs[0].font.size = Pt(15)

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Per accedere alle detrazioni è necessario trasmettere la comunicazione all'")
add_run(p, "ENEA entro 90 giorni", bold=True)
add_run(p, " dalla conclusione dei lavori, conservare tutta la documentazione tecnica e amministrativa — fatture, bonifici parlanti, computo metrico — e per gli interventi dal ")
add_run(p, "6 ottobre 2020", bold=True)
add_run(p, " allegare un'asseverazione tecnica conforme al DM 6 agosto 2020. Per le finestre installate in singole unità immobiliari, l'asseverazione può essere sostituita dalla dichiarazione del produttore o dell'installatore. I costi agevolabili coprono l'intera filiera: acquisto dei serramenti, installazione, cassonetti, componenti vetrati, sistemi oscuranti e prestazioni professionali. L'impatto per le famiglie è duplice: da un lato il recupero fiscale fino al ")
add_run(p, "50%", bold=True)
add_run(p, " della spesa sostenuta, dall'altro una riduzione strutturale dei consumi energetici che si riflette direttamente sulla scelta delle ")
add_hyperlink(p, "offerte luce e gas", "https://www.papernest.it/luce-gas/offerte-luce-gas/")
add_run(p, " più vantaggiose sul mercato. In un contesto in cui i costi dell'energia restano elevati, migliorare l'isolamento termico della propria abitazione è un investimento che si ripaga nel medio periodo, soprattutto se abbinato a una revisione attenta del proprio contratto di fornitura.")

doc.add_paragraph("")

# ── FINE DEL TESTO ──
p = doc.add_paragraph()
add_run(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO", bold=True)

doc.add_paragraph("")

# ── FONTE ──
p = doc.add_paragraph()
add_run(p, "Fonte: ")
add_hyperlink(p, "papernest.it", "https://www.papernest.it")

doc.add_paragraph("")

# ── FOOTER UNSUBSCRIBE ──
p = doc.add_paragraph()
add_run(p, "Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
add_run(p, " o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.")

p = doc.add_paragraph()
add_run(p, "Grazie in anticipo per la tua risposta.")

doc.save(OUTPUT_FILE)
print(f"DOCX salvato: {OUTPUT_FILE}")

# ── WORD COUNT CHECK ──
body_text = """Bonus infissi 2026: detrazioni confermate tra Ecobonus e Bonus Casa, cosa cambia per le famiglie

La sostituzione degli infissi resta tra gli interventi più incentivati nel panorama edilizio italiano. Per il 2026, le aliquote di detrazione rimangono invariate rispetto al 2025: chi interviene sull'abitazione principale può contare su una detrazione del 50%, mentre per gli altri immobili l'agevolazione scende al 36%. La riduzione delle aliquote è stata rimandata al biennio 2027-2028, una finestra temporale che rende il 2026 l'ultimo anno per accedere alle condizioni più favorevoli. Due gli strumenti a disposizione: il Bonus Casa, disciplinato dall'articolo 16-bis del TUIR con un tetto massimo di spesa di 96.000 euro per unità immobiliare, e l'Ecobonus, regolato dal decreto-legge 63/2013 con un limite di 60.000 euro. Per chi punta a risparmiare in bolletta, la combinazione tra serramenti ad alta efficienza e un fornitore energetico competitivo può incidere significativamente sul costo medio della bolletta gas.

Le due misure non sono intercambiabili e la scelta dipende dalla tipologia di intervento. L'Ecobonus richiede che i nuovi serramenti rispettino valori di trasmittanza termica (Uw) inferiori ai limiti stabiliti per la zona climatica dell'immobile ed è destinato esclusivamente alla sostituzione di infissi già esistenti, senza possibilità di creare nuove aperture. Il Bonus Casa, al contrario, offre maggiore flessibilità: consente anche modifiche a dimensioni e caratteristiche delle finestre rispetto a quelle preesistenti. Un vantaggio rilevante dell'Ecobonus è l'apertura ai soggetti IRES — imprese e società — mentre il Bonus Casa resta riservato ai contribuenti IRPEF con capienza fiscale. Attenzione alla novità del 2026: sconto in fattura e cessione del credito non sono più disponibili per questi interventi. Il recupero avviene esclusivamente tramite dichiarazione dei redditi (modello 730 o Redditi PF). Un intervento mirato sugli infissi incide direttamente sul consumo medio di gas per il riscaldamento domestico, rendendo l'abitazione più efficiente dal punto di vista del riscaldamento.

Per accedere alle detrazioni è necessario trasmettere la comunicazione all'ENEA entro 90 giorni dalla conclusione dei lavori, conservare tutta la documentazione tecnica e amministrativa — fatture, bonifici parlanti, computo metrico — e per gli interventi dal 6 ottobre 2020 allegare un'asseverazione tecnica conforme al DM 6 agosto 2020. Per le finestre installate in singole unità immobiliari, l'asseverazione può essere sostituita dalla dichiarazione del produttore o dell'installatore. I costi agevolabili coprono l'intera filiera: acquisto dei serramenti, installazione, cassonetti, componenti vetrati, sistemi oscuranti e prestazioni professionali. L'impatto per le famiglie è duplice: da un lato il recupero fiscale fino al 50% della spesa sostenuta, dall'altro una riduzione strutturale dei consumi energetici che si riflette direttamente sulla scelta delle offerte luce e gas più vantaggiose sul mercato. In un contesto in cui i costi dell'energia restano elevati, migliorare l'isolamento termico della propria abitazione è un investimento che si ripaga nel medio periodo, soprattutto se abbinato a una revisione attenta del proprio contratto di fornitura."""

# Count words excluding title
lines = body_text.strip().split("\n")
# Skip first line (title) and empty lines
body_only = " ".join(l for l in lines[1:] if l.strip())
word_count = len(body_only.split())
print(f"Conteggio parole corpo (escluso titolo): {word_count}")
if word_count <= 500:
    print("✓ Entro il limite di 500 parole")
else:
    print(f"✗ SUPERATO limite di {word_count - 500} parole")
