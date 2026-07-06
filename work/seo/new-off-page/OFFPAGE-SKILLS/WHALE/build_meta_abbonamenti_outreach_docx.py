"""
Genera DOCX outreach Step 4 — Meta abbonamenti AI
WHALE Offpage SEO
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT_PATH = "/Users/alessandro.noto/pursuance-hub/work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/meta-abbonamenti-ai.docx"

H1 = "Instagram, Facebook e WhatsApp a pagamento: la svolta di Meta tra AI e consumi energetici"

INTRO_TEXT = (
    "Meta ha ufficializzato gli abbonamenti premium per Instagram, Facebook e WhatsApp, "
    "affiancando ai piani social due nuovi pacchetti dedicati all'intelligenza artificiale. "
    "Mentre miliardi di utenti si interrogano sui nuovi costi digitali, cresce l'attenzione "
    "sull'impatto energetico dei data center AI, destinati a influenzare la domanda di "
    "energia globale."
)

CUSTOM_PARAGRAPH = (
    "Ti inviamo un articolo che analizza il lancio degli abbonamenti premium di Meta — "
    "Instagram Plus, Facebook Plus, WhatsApp Plus e i nuovi piani Meta One con intelligenza "
    "artificiale — mettendoli in relazione con il crescente impatto energetico dei data center AI. "
    "Il pezzo include prezzi, funzionalità e un approfondimento su come la corsa all'AI stia "
    "ridisegnando la domanda di energia elettrica a livello globale, con ricadute concrete "
    "anche per i consumatori italiani."
)

SECTIONS = [
    {
        "h2": "I nuovi piani Meta Plus: prezzi e funzionalità per i tre social",
        "paragraphs": [
            [
                ("Meta ha lanciato ", False, None),
                ("Instagram Plus", True, None),
                (" e ", False, None),
                ("Facebook Plus", True, None),
                (" a ", False, None),
                ("3,99 dollari al mese", True, None),
                (" e ", False, None),
                ("WhatsApp Plus", True, None),
                (" a ", False, None),
                ("2,99 dollari mensili", True, None),
                (". La responsabile prodotti Naomi Gleit ha confermato il rollout globale "
                 "imminente per le tre piattaforme, segnando un cambio di modello di business "
                 "per il gruppo.", False, None),
            ],
            [
                ("Instagram Plus e Facebook Plus abilitano funzionalità aggiuntive rispetto ai "
                 "piani gratuiti: le ", False, None),
                ("Storie", True, None),
                (" possono durare oltre le 24 ore, è possibile creare contenuti in evidenza e "
                 "accedere a ", False, None),
                ("statistiche di pubblico dettagliate", True, None),
                (", con la possibilità di selezionare gruppi specifici di destinatari per i "
                 "propri contenuti.", False, None),
            ],
            [
                ("Su WhatsApp, l'abbonamento introduce ", False, None),
                ("temi personalizzati", True, None),
                (" per l'interfaccia, suonerie dedicate, ", False, None),
                ("strumenti di modifica avanzati", True, None),
                (" e più adesivi. Gli utenti Plus possono anche fissare in alto un numero "
                 "maggiore di conversazioni, migliorando l'organizzazione delle comunicazioni "
                 "quotidiane nella piattaforma di messaggistica.", False, None),
            ],
        ],
    },
    {
        "h2": "Meta One Plus e Premium: l'intelligenza artificiale come servizio",
        "paragraphs": [
            [
                ("Accanto ai piani social, Meta introduce ", False, None),
                ("Meta One Plus", True, None),
                (" a ", False, None),
                ("7,99 dollari al mese", True, None),
                (" e ", False, None),
                ("Meta One Premium", True, None),
                (" a ", False, None),
                ("19,99 dollari", True, None),
                (", due livelli di abbonamento focalizzati sull'integrazione della ", False, None),
                ("intelligenza artificiale", True, None),
                (" nelle app del gruppo. I due piani offrono capacità potenziate di generazione "
                 "AI e funzionalità di ragionamento avanzate.", False, None),
            ],
            [
                ("La fase di sperimentazione di Meta One è stata avviata in tre mercati pilota: ",
                 False, None),
                ("Singapore, Guatemala e Bolivia", True, None),
                (". Questo approccio graduale permette all'azienda di testare l'adozione, "
                 "raccogliere dati di utilizzo e calibrare le funzionalità AI prima di "
                 "un'eventuale espansione su scala globale.", False, None),
            ],
            [
                ("Il modello rispecchia una tendenza consolidata nel settore tecnologico: le "
                 "grandi piattaforme stanno ", False, None),
                ("monetizzando l'intelligenza artificiale", True, None),
                (" attraverso abbonamenti premium. Lo sviluppo di questi servizi richiede "
                 "infrastrutture computazionali sempre più intensive, con un impatto crescente "
                 "sul ", False, None),
                ("consumo energetico", True,
                 "https://www.papernest.it/luce-gas/guida/consumo-medio-luce/"),
                (" dei data center a livello mondiale.", False, None),
            ],
        ],
    },
    {
        "h2": "Data center e AI: il peso crescente sui consumi di energia",
        "paragraphs": [
            [
                ("L'espansione dei servizi di intelligenza artificiale su scala globale si "
                 "traduce in un aumento significativo del ", False, None),
                ("consumo di energia elettrica", True, None),
                (" da parte dei ", False, None),
                ("data center", True, None),
                (". Secondo l'Agenzia Internazionale dell'Energia, il fabbisogno energetico "
                 "del settore potrebbe raddoppiare entro il 2026, mettendo pressione sulle "
                 "reti elettriche di mezzo mondo.", False, None),
            ],
            [
                ("Questo scenario si inserisce in un ", False, None),
                ("mercato energetico", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/"),
                (" già sotto pressione, dove la crescente domanda digitale contribuisce a "
                 "influenzare l'andamento del ", False, None),
                ("costo dell'energia elettrica in kWh", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"),
                (". In Italia, la transizione al ", False, None),
                ("mercato libero", False,
                 "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
                (" rende ancora più rilevante monitorare le variazioni tariffarie legate ai "
                 "mutamenti della domanda globale.", False, None),
            ],
            [
                ("Per i consumatori, conoscere il proprio ", False, None),
                ("consumo medio di energia elettrica", True,
                 "https://www.papernest.it/luce-gas/guida/consumo-medio-luce/"),
                (" e confrontare le offerte disponibili rappresenta uno strumento concreto "
                 "per gestire i costi in un contesto in rapida evoluzione, in cui l'espansione "
                 "digitale e l'AI ridisegnano i flussi energetici su scala mondiale.", False, None),
            ],
        ],
    },
]


def add_hyperlink(paragraph, text, url, bold=False):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1155CC")
    rPr.append(u)
    rPr.append(color)
    if bold:
        b = OxmlElement("w:b")
        rPr.append(b)
    run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def add_run(paragraph, text, bold=False, url=None):
    if not text:
        return
    if url:
        add_hyperlink(paragraph, text, url, bold=bold)
    else:
        run = paragraph.add_run(text)
        run.bold = bold


def plain(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def build_docx():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    # ── DELIMITATORE INIZIO ───────────────────────────────────────────────────
    plain(doc, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO", bold=True)
    doc.add_paragraph()

    plain(doc, "Per cancellarsi, {{unsubscribe_url}}")
    doc.add_paragraph()

    plain(doc, "Buongiorno, {{Pix}}")
    doc.add_paragraph()

    plain(doc,
        "Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog che si "
        "occupa delle informazioni e dei temi legati all'energia, alle nuove tendenze e alla "
        "sostenibilità.")
    doc.add_paragraph()

    plain(doc, CUSTOM_PARAGRAPH)
    doc.add_paragraph()

    plain(doc,
        "Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i "
        "tuoi lettori. Puoi pubblicarlo così com'è o modificarlo a tuo piacimento in base alle "
        "tue necessità editoriali. Se hai bisogno di immagini aggiuntive, non esitare a "
        "contattarci.")
    doc.add_paragraph()

    plain(doc,
        "Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per "
        "motivi di diritti d'autore.")
    doc.add_paragraph()

    plain(doc, "Fonte: papernest.it", bold=True)
    doc.add_paragraph()

    # ── ARTICOLO ─────────────────────────────────────────────────────────────
    doc.add_heading(H1, level=1)

    doc.add_paragraph(INTRO_TEXT)
    doc.add_paragraph()

    for section in SECTIONS:
        doc.add_heading(section["h2"], level=2)
        for para_segments in section["paragraphs"]:
            p = doc.add_paragraph()
            for text, bold, url in para_segments:
                add_run(p, text, bold=bold, url=url)
        doc.add_paragraph()

    # ── FOOTER ───────────────────────────────────────────────────────────────
    plain(doc, "Fonte: papernest.it", bold=True)
    doc.add_paragraph()

    plain(doc,
        "Se non desideri più ricevere email da Papernest, {{unsubscribe_url}} o rispondi a "
        "questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.")
    doc.add_paragraph()

    plain(doc, "Grazie in anticipo per la tua risposta.")
    doc.add_paragraph()

    # ── DELIMITATORE FINE ─────────────────────────────────────────────────────
    plain(doc, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO", bold=True)

    doc.save(OUTPUT_PATH)
    print(f"Saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_docx()
