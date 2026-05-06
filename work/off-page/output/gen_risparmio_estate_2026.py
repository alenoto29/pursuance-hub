#!/usr/bin/env python3
"""Generate off-page article DOCX: risparmio bolletta estate 2026"""

from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "risparmio-bolletta-estate-2026.docx")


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
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)
    return paragraph


def add_run(paragraph, text, bold=False, size_pt=10):
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.name = "Arial"
    return run


def add_mixed(doc, segments):
    """segments: list of (text, 'text'|'bold'|'link', url_if_link)"""
    p = doc.add_paragraph()
    for seg in segments:
        if seg[1] == "bold":
            add_run(p, seg[0], bold=True)
        elif seg[1] == "link":
            add_hyperlink(p, seg[0], seg[2])
        else:
            add_run(p, seg[0])
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    add_run(p, text, bold=True, size_pt=13)
    return p


# ── BUILD ──────────────────────────────────────────────────────────────────

doc = Document()
style = doc.styles["Normal"]
style.font.name = "Arial"
style.font.size = Pt(10)

# ── HEADER UNSUBSCRIBE ──
p = doc.add_paragraph()
add_run(p, "Per cancellarsi, {{unsubscribe_url}}")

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
add_run(p, "Ti proponiamo un articolo pratico su come ridurre la bolletta della luce durante i mesi estivi, periodo in cui i consumi domestici salgono significativamente per l'uso del condizionatore. Il pezzo offre 7 consigli concreti che spaziano dalla gestione ottimale del climatizzatore all'utilizzo intelligente delle fasce orarie, fino alla scelta del fornitore energetico più conveniente nel mercato libero.")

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

# ── H1 OPTIONS ──
p = doc.add_paragraph()
add_run(p, "TITOLO A:", bold=True)
add_run(p, " Estate 2026: 7 consigli per ridurre la bolletta della luce senza rinunciare al fresco")

p = doc.add_paragraph()
add_run(p, "TITOLO B:", bold=True)
add_run(p, " Bolletta alta d'estate? 7 mosse concrete per consumare meno e risparmiare davvero")

doc.add_paragraph("")

# ── INTRO ──
add_mixed(doc, [
    ("Con l'estate arrivano le temperature elevate e, inevitabilmente, i consumi energetici salgono. Il condizionatore diventa un alleato indispensabile, ma anche una delle principali voci di spesa nella ", "text", None),
    ("bolletta della luce", "link", "https://www.papernest.it/luce-gas/bolletta/luce/"),
    (". Secondo i dati ENEA, il raffrescamento domestico può incidere fino al 30% del consumo estivo. Conoscere qualche accorgimento permette di limitare i danni senza rinunciare al fresco.", "text", None),
])

doc.add_paragraph("")

# ── H2 #1 ──
h2(doc, "Come usare il condizionatore senza sprecare energia")
doc.add_paragraph("")

add_mixed(doc, [
    ("Impostare il condizionatore a ", "text", None),
    ("26°C", "bold", None),
    (" invece di 20°C può ridurre il consumo fino al 20%, secondo l'Agenzia Internazionale dell'Energia. Ogni grado in meno equivale a un aumento di circa il ", "text", None),
    ("6-8% dei consumi", "bold", None),
    (". L'obiettivo non è congelare la stanza, ma mantenere uno scarto di circa 6-7 gradi rispetto alla temperatura esterna.", "text", None),
])

add_mixed(doc, [
    ("La ", "text", None),
    ("manutenzione regolare dei filtri", "bold", None),
    (" è un passaggio spesso trascurato ma decisivo. Filtri intasati costringono il motore a lavorare di più, aumentando i consumi del ", "text", None),
    ("10-15%", "bold", None),
    (". Una pulizia semestrale è sufficiente per mantenere l'apparecchio efficiente e prolungarne la vita utile.", "text", None),
])

add_mixed(doc, [
    ("L'utilizzo combinato di ", "text", None),
    ("ventilatori", "bold", None),
    (" da soffitto o portatili permette di alzare la temperatura percepita di 2-3 gradi senza accendere il climatizzatore. In ore più fresche, come la mattina presto o la sera, è preferibile ventilare aprendo le finestre anziché ricorrere al ", "text", None),
    ("condizionamento forzato", "bold", None),
    (".", "text", None),
])

doc.add_paragraph("")

# ── H2 #2 ──
h2(doc, "Elettrodomestici e fasce orarie: piccoli accorgimenti, grandi risparmi")
doc.add_paragraph("")

add_mixed(doc, [
    ("Il caldo estivo fa lavorare di più anche il ", "text", None),
    ("frigorifero", "bold", None),
    (", che assorbe una parte significativa dei consumi domestici annuali. Posizionarlo lontano da fonti di calore e verificare che le ", "text", None),
    ("guarnizioni", "bold", None),
    (" della porta siano integre riduce lo sforzo del compressore. Sbrinarlo regolarmente, se non è frost-free, migliora ulteriormente l'efficienza.", "text", None),
])

add_mixed(doc, [
    ("Lavastoviglie e lavatrice", "bold", None),
    (" consumano meno nelle fasce orarie con tariffe ridotte, generalmente nelle ore serali e nei weekend. Spostarsi verso il ", "text", None),
    ("tardo pomeriggio o la sera", "bold", None),
    (" è una delle mosse più semplici per ridurre il ", "text", None),
    ("costo del kWh", "link", "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"),
    (" effettivo pagato in bolletta.", "text", None),
])

add_mixed(doc, [
    ("Anche i dispositivi in ", "text", None),
    ("standby", "bold", None),
    (" contribuiscono in misura non trascurabile alla ", "text", None),
    ("bolletta", "link", "https://www.papernest.it/luce-gas/bolletta/"),
    (". Un televisore o un computer lasciato acceso assorbe ", "text", None),
    ("energia continua", "bold", None),
    (". L'uso di ciabatte con interruttore permette di staccare tutto con un gesto, eliminando i cosiddetti consumi fantasma.", "text", None),
])

doc.add_paragraph("")

# ── H2 #3 ──
h2(doc, "Tariffe e fornitori: quando conviene fare il confronto")
doc.add_paragraph("")

add_mixed(doc, [
    ("Con la fine del mercato tutelato, scegliere il fornitore giusto è diventato più importante che mai. Passare al ", "text", None),
    ("mercato libero", "link", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    (" con un'", "text", None),
    ("offerta a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce/prezzo-fisso/"),
    (" permette di blindare il costo dell'energia per un anno o più, indipendentemente dalle oscillazioni stagionali del prezzo all'ingrosso.", "text", None),
])

add_mixed(doc, [
    ("Confrontare le ", "text", None),
    ("offerte luce", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
    (" disponibili è il primo passo per capire se la propria tariffa attuale è ancora competitiva. Le differenze tra fornitori in termini di costo per kWh possono essere significative, soprattutto in estate quando i consumi salgono e piccoli delta di prezzo si amplificano sulla bolletta finale.", "text", None),
])

add_mixed(doc, [
    ("Il ", "text", None),
    ("cambio fornitore luce e gas", "link", "https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/"),
    (" è una procedura completamente ", "text", None),
    ("gratuita", "bold", None),
    (" e non comporta interruzioni di servizio. Si può effettuare in qualsiasi momento dell'anno, e l'attivazione del nuovo contratto avviene generalmente entro ", "text", None),
    ("30-60 giorni", "bold", None),
    (". È una delle leve più efficaci per risparmiare in modo strutturale, non solo stagionale.", "text", None),
])

doc.add_paragraph("")

# ── FINE DEL TESTO ──
p = doc.add_paragraph()
add_run(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO", bold=True)

doc.add_paragraph("")

p = doc.add_paragraph()
add_run(p, "Fonte: papernest.it")

doc.add_paragraph("")

# ── FOOTER UNSUBSCRIBE ──
p = doc.add_paragraph()
add_run(p, "Se non desideri più ricevere email da Papernest, {{unsubscribe_url}} o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.")

p = doc.add_paragraph()
add_run(p, "Grazie in anticipo per la tua risposta.")

doc.save(OUTPUT_FILE)
print(f"DOCX salvato: {OUTPUT_FILE}")

# ── WORD COUNT CHECK ──
body = (
    "Con l'estate arrivano le temperature elevate e, inevitabilmente, i consumi energetici salgono. "
    "Il condizionatore diventa un alleato indispensabile, ma anche una delle principali voci di spesa nella bolletta della luce. "
    "Secondo i dati ENEA, il raffrescamento domestico può incidere fino al 30% del consumo estivo. "
    "Conoscere qualche accorgimento permette di limitare i danni senza rinunciare al fresco. "
    "Impostare il condizionatore a 26°C invece di 20°C può ridurre il consumo fino al 20%, secondo l'Agenzia Internazionale dell'Energia. "
    "Ogni grado in meno equivale a un aumento di circa il 6-8% dei consumi. "
    "L'obiettivo non è congelare la stanza, ma mantenere uno scarto di circa 6-7 gradi rispetto alla temperatura esterna. "
    "La manutenzione regolare dei filtri è un passaggio spesso trascurato ma decisivo. "
    "Filtri intasati costringono il motore a lavorare di più, aumentando i consumi del 10-15%. "
    "Una pulizia semestrale è sufficiente per mantenere l'apparecchio efficiente e prolungarne la vita utile. "
    "L'utilizzo combinato di ventilatori da soffitto o portatili permette di alzare la temperatura percepita di 2-3 gradi senza accendere il climatizzatore. "
    "In ore più fresche, come la mattina presto o la sera, è preferibile ventilare aprendo le finestre anziché ricorrere al condizionamento forzato. "
    "Il caldo estivo fa lavorare di più anche il frigorifero, che assorbe una parte significativa dei consumi domestici annuali. "
    "Posizionarlo lontano da fonti di calore e verificare che le guarnizioni della porta siano integre riduce lo sforzo del compressore. "
    "Sbrinarlo regolarmente, se non è frost-free, migliora ulteriormente l'efficienza. "
    "Lavastoviglie e lavatrice consumano meno nelle fasce orarie con tariffe ridotte, generalmente nelle ore serali e nei weekend. "
    "Spostarsi verso il tardo pomeriggio o la sera è una delle mosse più semplici per ridurre il costo del kWh effettivo pagato in bolletta. "
    "Anche i dispositivi in standby contribuiscono in misura non trascurabile alla bolletta. "
    "Un televisore o un computer lasciato acceso assorbe energia continua. "
    "L'uso di ciabatte con interruttore permette di staccare tutto con un gesto, eliminando i cosiddetti consumi fantasma. "
    "Con la fine del mercato tutelato, scegliere il fornitore giusto è diventato più importante che mai. "
    "Passare al mercato libero con un'offerta a prezzo fisso permette di blindare il costo dell'energia per un anno o più, indipendentemente dalle oscillazioni stagionali del prezzo all'ingrosso. "
    "Confrontare le offerte luce disponibili è il primo passo per capire se la propria tariffa attuale è ancora competitiva. "
    "Le differenze tra fornitori in termini di costo per kWh possono essere significative, soprattutto in estate quando i consumi salgono e piccoli delta di prezzo si amplificano sulla bolletta finale. "
    "Il cambio fornitore luce e gas è una procedura completamente gratuita e non comporta interruzioni di servizio. "
    "Si può effettuare in qualsiasi momento dell'anno, e l'attivazione del nuovo contratto avviene generalmente entro 30-60 giorni. "
    "È una delle leve più efficaci per risparmiare in modo strutturale, non solo stagionale."
)
wc = len(body.split())
print(f"Parole totali: {wc} {'✓' if wc <= 500 else '✗ OVER'}")
