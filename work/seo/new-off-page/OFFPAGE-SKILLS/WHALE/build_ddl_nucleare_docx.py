"""
Genera DOCX articolo: DDL Nucleare approvato alla Camera
WHALE Offpage SEO — Blocco 1+4 (Steps 1+2+3+4)
"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTPUT_PATH = "/Users/alessandro.noto/pursuance-hub/work/seo/new-off-page/OFFPAGE-SKILLS/WHALE/ddl-nucleare-camera-2026.docx"

H1_OPTIONS = [
    "Nucleare in Italia: la Camera approva il ddl delega con 155 voti",
    "DDL nucleare approvato: piccoli reattori modulari operativi dal 2034-2035",
]
H1 = H1_OPTIONS[0]

INTRO = (
    "La Camera dei deputati ha approvato il disegno di legge delega sul nucleare con 155 voti "
    "favorevoli. Il provvedimento delega il governo a emanare decreti attuativi entro fine 2026 "
    "e apre la strada ai primi reattori modulari operativi tra il 2034 e il 2035. Il dibattito "
    "riaccende il confronto sull'indipendenza energetica nazionale e sull'impatto futuro delle "
    "bollette. Il testo passa ora al Senato."
)

# Each paragraph = list of (text, bold, url|None)
SECTIONS = [
    {
        "h2": "Il contenuto della legge delega",
        "paragraphs": [
            [
                ("Il ddl Pichetto ridisegna la ", False, None),
                ("normativa nucleare italiana", True, None),
                (" dopo decenni di assenza legislativa. Il testo delega il governo a emanare "
                 "decreti su costruzione ed esercizio degli impianti, ", False, None),
                ("produzione di idrogeno", True, None),
                (" tramite energia nucleare, gestione del combustibile esaurito e istituzione "
                 "degli organi di controllo. Il paese si prepara a tornare protagonista nel ", False, None),
                ("mercato energetico", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/"),
                (" del nucleare civile.", False, None),
            ],
            [
                ("A differenza delle grandi centrali attive fino al 1987, l'esecutivo punta sui ",
                 False, None),
                ("piccoli reattori modulari", True, None),
                (" (SMR), tecnologia più compatta e flessibile che si affianca alle fonti "
                 "rinnovabili già presenti nel mix elettrico nazionale. I ", False, None),
                ("decreti attuativi", True, None),
                (" sono attesi entro fine 2026, dopo il passaggio al Senato.", False, None),
            ],
            [
                ("Il ministro ", False, None),
                ("Pichetto Fratin", True, None),
                (" ha chiarito che la legge \"riguarda solo il nucleare civile\", escludendo "
                 "applicazioni militari. L'obiettivo dichiarato è ridurre la dipendenza dalle "
                 "importazioni e rafforzare la sicurezza energetica nel ", False, None),
                ("mercato libero", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
                (" europeo. I primi reattori potrebbero essere ", False, None),
                ("operativi tra il 2034 e il 2035", True, None),
                (".", False, None),
            ],
        ],
    },
    {
        "h2": "Il voto e le posizioni politiche",
        "paragraphs": [
            [
                ("L'Aula di Montecitorio ha approvato il ddl con ", False, None),
                ("155 voti favorevoli", True, None),
                (". A sostegno si sono schierati i partiti di maggioranza e Azione: Carlo "
                 "Calenda ha definito il nucleare \"l'unica energia che consente di essere "
                 "indipendenti, di pagare poco e di emettere nulla\". Italia Viva si è "
                 "astenuta.", False, None),
            ],
            [
                ("Il ", False, None),
                ("centrosinistra ha votato contro", True, None),
                (". Chiara Braga del Pd ha denunciato \"tecnologie inesistenti sul mercato e "
                 "soluzioni a 15-20 anni\". Giuseppe Conte si è dichiarato scettico sulla "
                 "fissione prevista dal testo. Il vicepremier Salvini ha sottolineato "
                 "l'obiettivo di ridurre le ", False, None),
                ("bollette", True,
                 "https://www.papernest.it/luce-gas/bolletta/"),
                (" per famiglie e imprese.", False, None),
            ],
            [
                ("Angelo Bonelli di Avs ha criticato costi e tempi di realizzazione degli "
                 "impianti. Wwf Italia e il think tank Ecco hanno definito il provvedimento "
                 "\"una ", False, None),
                ("perdita di tempo e di soldi", True, None),
                ("\", segnalando i rischi per la transizione verso il ", False, None),
                ("passaggio al mercato libero", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/passaggio-al-mercato-libero/"),
                (" dell'energia.", False, None),
            ],
        ],
    },
    {
        "h2": "Le prospettive industriali ed energetiche",
        "paragraphs": [
            [
                ("Stefano Monti, presidente dell'Associazione italiana nucleare, ha accolto il "
                 "provvedimento come \"un primo passo positivo\". Più cauta la valutazione di ",
                 False, None),
                ("A2a", True,
                 "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/a2a/offerte/prezzo-variabile/"),
                (": la presidente Roberta Tasca ha dichiarato che in Italia \"non avremo "
                 "possibilità di avere energia da nucleare almeno per ", False, None),
                ("10 anni", True, None),
                ("\". Per i consumatori che cercano ", False, None),
                ("offerte luce", True,
                 "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
                (" convenienti, l'impatto sarà visibile solo nel lungo periodo.", False, None),
            ],
            [
                ("Il nucleare sostenibile, secondo il governo, dovrebbe contribuire a ridurre il ",
                 False, None),
                ("costo dell'energia", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"),
                (" nel tempo, con benefici diretti sulle tariffe luce e gas. ", False, None),
                ("Eni Plenitude", True,
                 "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/prezzo-variabile/"),
                (" e altri grandi operatori del settore osservano con interesse, ma restano "
                 "prudenti sulle tempistiche di realizzazione degli impianti.", False, None),
            ],
            [
                ("Il percorso legislativo resta lungo. Dopo il sì della Camera, il testo deve "
                 "superare il Senato e produrre decreti attuativi. Il ", False, None),
                ("gas naturale", True,
                 "https://www.papernest.it/luce-gas/mercato-energetico/gas-naturale/"),
                (" resta il combustibile dominante nel mix italiano per i prossimi decenni, "
                 "mentre la ", False, None),
                ("tabella di marcia del governo", True, None),
                (" punta alla prima operatività degli impianti nucleari tra il 2034 e il "
                 "2035.", False, None),
            ],
        ],
    },
]

OUTREACH_INTRO_LINES = [
    "Per cancellarsi, {{unsubscribe_url}}",
    "",
    "Buongiorno, {{Pix}}",
    "",
    ("Sono Teresa Monaco, redattrice di Papernest, e editor della sezione del blog che si occupa "
     "delle informazioni e dei temi legati all'energia, alle nuove tendenze e alla sostenibilità."),
    "",
    ("Ti inviamo un articolo sull'approvazione alla Camera del disegno di legge delega sul "
     "nucleare: 155 voti favorevoli, primi reattori modulari attesi tra il 2034 e il 2035, e un "
     "iter parlamentare che divide maggioranza e opposizione. Il pezzo riporta le posizioni di "
     "governo, partiti, operatori industriali come A2a e Eni Plenitude e associazioni "
     "ambientaliste, offrendo una panoramica equilibrata su un tema di forte attualità energetica "
     "per i lettori italiani."),
    "",
    ("Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i tuoi "
     "lettori. Puoi pubblicarlo così com'è o modificarlo a tuo piacimento in base alle tue "
     "necessità editoriali. Se hai bisogno di immagini aggiuntive, non esitare a contattarci."),
    "",
    ("Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per motivi "
     "di diritti d'autore."),
    "",
    "Fonte: papernest.it",
]

OUTREACH_OUTRO_LINES = [
    "",
    "Fonte: papernest.it",
    "",
    ("Se non desideri più ricevere email da Papernest, {{unsubscribe_url}} o rispondi a questa "
     "email. Ti rimuoveremo direttamente dalla nostra lista di contatti."),
    "",
    "Grazie in anticipo per la tua risposta.",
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


def add_segment(paragraph, text, bold=False, url=None):
    if not text:
        return
    if url:
        add_hyperlink(paragraph, text, url, bold=bold)
    else:
        run = paragraph.add_run(text)
        run.bold = bold


def build_docx():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    # ── Outreach intro ────────────────────────────────────────────────────────
    for line in OUTREACH_INTRO_LINES:
        p = doc.add_paragraph()
        p.add_run(line)

    doc.add_paragraph("─" * 60)

    # ── H1 options ────────────────────────────────────────────────────────────
    p = doc.add_paragraph()
    p.add_run("Proposte H1:").bold = True
    for opt in H1_OPTIONS:
        doc.add_paragraph(opt, style="List Number")

    doc.add_paragraph()

    # ── Article ───────────────────────────────────────────────────────────────
    doc.add_heading(H1, level=1)

    intro_p = doc.add_paragraph(INTRO)
    intro_p.paragraph_format.space_after = Pt(8)

    for section in SECTIONS:
        doc.add_heading(section["h2"], level=2)
        for segments in section["paragraphs"]:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(6)
            for text, bold, url in segments:
                add_segment(p, text, bold=bold, url=url)
        doc.add_paragraph()

    doc.add_paragraph("─" * 60)

    # ── Outreach outro ────────────────────────────────────────────────────────
    for line in OUTREACH_OUTRO_LINES:
        p = doc.add_paragraph()
        p.add_run(line)

    doc.save(OUTPUT_PATH)
    print(f"Saved: {OUTPUT_PATH}")
    print(f"Links: {sum(1 for s in SECTIONS for para in s['paragraphs'] for _, _, url in para if url)} internal links")


if __name__ == "__main__":
    build_docx()
