#!/usr/bin/env python3
"""Generate off-page article DOCX v3: umanizzato + proofread — Migliori offerte luce e gas maggio 2026"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "migliori-offerte-luce-gas-maggio-2026-v3.docx")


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


def r(paragraph, text, bold=False, italic=False, size=10, color=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = "Arial"
    if color:
        run.font.color.rgb = RGBColor(*color)
    return run


def para(doc, segments):
    p = doc.add_paragraph()
    for seg in segments:
        kind = seg[1] if len(seg) > 1 else "text"
        if kind == "bold":
            r(p, seg[0], bold=True)
        elif kind == "link":
            add_hyperlink(p, seg[0], seg[2])
        elif kind == "gray":
            r(p, seg[0], italic=True, color=(150, 150, 150))
        else:
            r(p, seg[0])
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    r(p, text, bold=True, size=13)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    r(p, text, bold=True, size=11)
    return p


def img(doc, label):
    p = doc.add_paragraph()
    r(p, f"[ {label} ]", italic=True, color=(150, 150, 150))
    return p


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph()
        r(p, "• ", bold=True)
        if isinstance(item, str):
            r(p, item)
        else:
            for seg in item:
                kind = seg[1] if len(seg) > 1 else "text"
                if kind == "bold":
                    r(p, seg[0], bold=True)
                else:
                    r(p, seg[0])


def sp(doc):
    doc.add_paragraph("")


doc = Document()
doc.styles["Normal"].font.name = "Arial"
doc.styles["Normal"].font.size = Pt(10)

# ── UNSUBSCRIBE HEADER ──
p = doc.add_paragraph()
r(p, "Per cancellarsi, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
r(p, ".")
sp(doc)

# ── INTRO TERESA MONACO ──
p = doc.add_paragraph(); r(p, "Buongiorno, {{Pix}}")
sp(doc)
p = doc.add_paragraph()
r(p, "Sono ")
r(p, "Teresa Monaco", bold=True)
r(p, ", redattrice di Papernest, e editor della sezione del blog che si occupa delle informazioni e dei temi legati all’energia, alle nuove tendenze e alla sostenibilità.")
sp(doc)
p = doc.add_paragraph()
r(p, "Ti inviamo una guida aggiornata a maggio 2026 con i dati di mercato sulle migliori offerte luce, gas e dual. Per ogni combinazione di commodity e tariffa trovi il podio e un cluster per profilo specifico: seconda casa, prezzo bloccato, consumo alto, gestione digitale, famiglia e business. Un riferimento concreto per chi sta valutando un cambio fornitore e vuole capire quale categoria di offerta si adatta meglio al proprio consumo.")
sp(doc)
p = doc.add_paragraph()
r(p, "Ti inviamo questo articolo pensando che potrebbe essere interessante per te e per i tuoi lettori. Puoi pubblicarlo così com’è o modificarlo a tuo piacimento in base alle tue necessità editoriali. Se hai bisogno di immagini aggiuntive, non esitare a contattarci.")
sp(doc)
p = doc.add_paragraph()
r(p, "Chiediamo solo che venga specificata la nostra fonte con la seguente annotazione per motivi di diritti d’autore.")
sp(doc)
p = doc.add_paragraph(); r(p, "Fonte: papernest.it")
sp(doc)

# ── INIZIO DEL TESTO ──
p = doc.add_paragraph(); r(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< INIZIO DEL TESTO", bold=True)
sp(doc)

# ── H1 (2 opzioni) ──
p = doc.add_paragraph(); r(p, "Proposta H1 — opzione 1:", bold=True, size=9, color=(120, 120, 120))
sp(doc)
p = doc.add_paragraph(); r(p, "Offerte energia maggio 2026: chi è in testa per luce, gas e dual su fisso e variabile", bold=True, size=16)
sp(doc)
p = doc.add_paragraph(); r(p, "Proposta H1 — opzione 2:", bold=True, size=9, color=(120, 120, 120))
sp(doc)
p = doc.add_paragraph(); r(p, "Migliori offerte luce e gas maggio 2026: podio e cluster per ogni combinazione di tariffa", bold=True, size=16)
sp(doc)

# ── INTRO ──
para(doc, [
    ("A maggio 2026, sul ", "text"),
    ("mercato libero dell’energia", "link", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    (" ci sono centinaia di offerte attive. Confrontarle tutte richiede tempo: questa guida seleziona le tre migliori per ciascuna delle sei combinazioni commodity/tariffa e aggiunge un approfondimento su un cluster per profilo — il segmento di consumatori per cui quella categoria di offerta è più rilevante.", "text"),
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #1 — LUCE FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce prezzo fisso: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO LUCE FISSO")
sp(doc)

para(doc, [
    ("A maggio 2026, tra le ", "text"),
    ("offerte luce a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
    (" calcolate su 2.700 kWh/anno, ", "text"),
    ("CVA Energie", "bold"),
    (" porta a casa il primo posto con CVA 7: ", "text"),
    ("€ 25,21 al mese", "bold"),
    (", prezzo della materia bloccato 12 mesi indipendentemente dall’andamento del PUN. Il distacco dalla concorrenza è netto: ", "text"),
    ("Magis Energia", "bold"),
    (" con Magis Fix Web si ferma a € 29,38/mese, più di quattro euro al mese in più. Al terzo posto ", "text"),
    ("ENGIE Italia", "bold"),
    (" a € 32,14/mese. La differenza tra primo e terzo posto vale 7 euro al mese, 84 euro in un anno — significativa se tieni l’offerta per tutta la sua durata senza cambiare.", "text"),
])
sp(doc)

# H3 — OFFERTA BLOCCATA
h3(doc, "Offerta bloccata: le tariffe con prezzo fisso a 24 e 36 mesi")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTA BLOCCATA")
sp(doc)

para(doc, [
    ("Non tutte le offerte a prezzo fisso durano 12 mesi. Esiste un cluster più ristretto con blocco a 24 o 36 mesi: paghi qualcosa in più ogni mese, ma sai già quanto spendi fino al 2027 o al 2028, senza dover rinnovare e senza esposizione ai rincari del PUN nel frattempo. A maggio 2026, in cima a questo cluster c’è ", "text"),
    ("Dolomiti Energia", "bold"),
    (" con MITICA Energia 36: ", "text"),
    ("€ 32,28 al mese", "bold"),
    (", prezzo bloccato per 36 mesi — uno dei lock più lunghi che trovi oggi sul mercato libero. Secondo posto ", "text"),
    ("E.ON Energia", "bold"),
    (" con E.ON Luce Insieme a € 32,91/mese (24 mesi), terzo ", "text"),
    ("Illumia", "bold"),
    (" con Energia Lunga a € 34,13/mese (24 mesi). Rispetto a un contratto annuale, questo cluster costa in media 3-8 euro al mese in più — ma ti libera dal ciclo di rinnovo e ti copre da due o tre inverni di mercato.", "text"),
])
sp(doc)

bullets(doc, [
    [("Blocco a 24 o 36 mesi", "bold"), (": niente rinnovi, niente aggiornamenti di prezzo durante la durata", "text")],
    [("Costo mensile mediamente 3-8 € superiore", "text"), (" alle offerte a 12 mesi sullo stesso profilo", "bold")],
    "Recesso sempre gratuito: puoi cambiare fornitore prima della scadenza senza penali",
    [("MITICA Energia 36 di Dolomiti", "bold"), (": l’unica a 36 mesi nel cluster, massima copertura temporale, prezzo leggermente più alto del lotto", "text")],
    "Adatto se hai già subito rincari sul variabile o vuoi pianificare i costi su più anni senza ritornarci",
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #2 — LUCE VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce prezzo variabile: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO LUCE VARIABILE")
sp(doc)

para(doc, [
    ("Le offerte luce a prezzo variabile ti fanno pagare esattamente il PUN mensile più lo spread del fornitore. La classifica di maggio 2026 premia chi azzera lo spread e tiene bassa la quota fissa annua. In cima c’è ", "text"),
    ("SEV S.p.A.", "bold"),
    (" con SEV Tutela Libera Luce: spread 0,00 €/kWh, CCV di ", "text"),
    ("€ 69,72/anno", "bold"),
    (" — paghi solo il PUN del mese, nient’altro sul componente energia. Secondo posto ", "text"),
    ("Asm Energia", "bold"),
    (" con Leggera Luce: stessa struttura a spread zero, CCV di € 75,00/anno. Terza ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex: spread zero, CCV di € 84,00/anno. Il costo reale di queste offerte dipende dall’andamento del ", "text"),
    ("mercato energetico", "link", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    (": con il PUN attuale, tutte e tre risultano competitive rispetto ai principali fissi di mercato.", "text"),
])
sp(doc)

# H3 — SECONDA CASA
h3(doc, "Offerte seconda casa: le tariffe variabili per basso consumo")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE SECONDA CASA")
sp(doc)

para(doc, [
    ("Se hai una seconda casa — mare, montagna o un appartamento che usi pochi mesi l’anno — il tuo consumo luce è basso, probabilmente intorno ai 900 kWh/anno. Con volumi così ridotti, la quota fissa annua (CCV) pesa proporzionalmente di più rispetto allo spread: scegliere un’offerta con CCV contenuta diventa più importante del margine aggiunto al PUN. A maggio 2026, i tre fornitori del cluster seconda casa hanno tutti CCV identica: ", "text"),
    ("€ 72,00/anno", "bold"),
    (", tra le più basse del mercato. In testa ", "text"),
    ("Fastweb Energia", "bold"),
    (" con Fastweb Luce Flex Partner: spread di 0,00454 €/kWh. Secondo ", "text"),
    ("Ecogreen", "bold"),
    (" con Placet per la tua Casa: spread 0,008 €/kWh. Terzo ", "text"),
    ("Octopus Energy", "bold"),
    (" con Octopus Flex Mono: spread 0,0088 €/kWh. La differenza tra le tre? Su 900 kWh/anno vale meno di 4 euro l’anno in totale — sostanzialmente pari.", "text"),
])
sp(doc)

bullets(doc, [
    [("CCV € 72/anno per tutti e tre", "bold"), (": il canone fisso è il vero vantaggio di questo cluster rispetto alle offerte standard", "text")],
    "Spread da 0,00454 a 0,0088 €/kWh: differenza minima in valore assoluto su bassi volumi",
    "Su 900 kWh/anno, primo e terzo posto si separano di meno di 4 euro l’anno",
    "Tutte e tre monorarie: adatto se non ottimizzi i consumi per fascia oraria",
    [("Offerta Placet Ecogreen", "bold"), (": contratto a condizioni standard ARERA, per chi vuole trasparenza regolamentata oltre al risparmio", "text")],
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #3 — GAS FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte gas prezzo fisso: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO GAS FISSO")
sp(doc)

para(doc, [
    ("Sul gas a prezzo fisso, la classifica di maggio 2026 usa 960 Smc/anno come profilo di riferimento, circa 80 Smc al mese per una famiglia media. In testa ", "text"),
    ("Enel Energia", "bold"),
    (" con Enel Fix Web Gas: ", "text"),
    ("€ 42,56 al mese", "bold"),
    (", prezzo bloccato 12 mesi. Enel è uno dei pochi a combinare questo livello di prezzo con sportelli fisici su tutto il territorio e un’app consolidata per la gestione dei consumi. Secondo posto ", "text"),
    ("eko-360.it", "bold"),
    (" con l’offerta 0,449 DOM 8CCV PUB a € 43,92/mese: operatore più piccolo, struttura tariffaria semplice. Al terzo ", "text"),
    ("Axpo Italia", "bold"),
    (" con Scegli Sereno GAS 2.0 a € 46,09/mese, gruppo energetico svizzero attivo anche sul segmento business. Nessuno dei tre prevede penali per il ", "text"),
    ("cambio fornitore", "link", "https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/"),
    (" prima della scadenza.", "text"),
])
sp(doc)

# H3 — CONSUMO ALTO
h3(doc, "Offerte consumo alto: le tariffe gas fisso per chi supera 1.000 Smc/anno")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE CONSUMO ALTO")
sp(doc)

para(doc, [
    ("Se la tua casa è grande, hai il riscaldamento autonomo o sei in famiglia numerosa, probabilmente superi 1.000 Smc/anno. A quel punto il costo unitario al Smc conta più della quota fissa: anche 0,01 €/Smc di differenza, moltiplicato per 1.000 Smc, vale 10 euro l’anno. E sale con i volumi. A maggio 2026, in cima al cluster consumo alto c’è ancora ", "text"),
    ("Enel Energia", "bold"),
    (" con Enel Fix Web Gas a € 42,56/mese sul profilo base: un vantaggio che si amplifica al crescere dei tuoi Smc reali. Secondo ", "text"),
    ("eko-360.it", "bold"),
    (" a € 43,92/mese. Terzo ", "text"),
    ("Vivigas", "bold"),
    (" con VIVIplan Real Fix Gas a € 45,30/mese — diverso dal podio generale, dove al terzo c’era Axpo a € 46,09. La spiegazione: Vivigas ha un €/Smc più basso di Axpo, il che conta di più sui volumi alti; Axpo è più competitiva sul profilo da 960 Smc per via della sua struttura di quota fissa.", "text"),
])
sp(doc)

bullets(doc, [
    [("Costo unitario al Smc come metrica chiave", "bold"), (": su 1.500+ Smc/anno, 0,01 €/Smc vale 15+ euro l’anno", "text")],
    "Il terzo posto cambia rispetto al podio generale: Vivigas è avvantaggiata ai volumi alti, Axpo su quello base",
    [("Enel Fix Web Gas mantiene il primo posto", "bold"), (" anche ai volumi più alti grazie al €/Smc tra i più bassi della categoria", "text")],
    "Controlla il tuo consumo storico annuo prima di usare le stime: le differenze di prezzo tra offerte si amplificano sui tuoi Smc reali",
    "Tutti e tre i contratti sono attivabili online, con voltura in 10-15 giorni lavorativi",
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #4 — GAS VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte gas prezzo variabile: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO GAS VARIABILE")
sp(doc)

para(doc, [
    ("Sul gas variabile il parametro di riferimento è il PSV, l’indice del mercato all’ingrosso italiano del gas. Il fornitore aggiunge uno spread fisso (in €/Smc) al PSV di ogni mese, più una quota fissa annua (CCV). Meno spread e meno CCV, meglio è — in linea di massima. A maggio 2026, in cima alla classifica c’è ", "text"),
    ("Asm Energia", "bold"),
    (" con LEGGERA GAS: spread 0,00 €/Smc e CCV di ", "text"),
    ("€ 75,00/anno", "bold"),
    (". Zero spread: paghi esattamente il PSV mensile, niente margine aggiunto. Secondo posto ", "text"),
    ("ENGIE Italia", "bold"),
    (" con Energia VedoChiaro: spread 0,03 €/Smc, CCV € 84,00/anno. Terza ", "text"),
    ("Acea Energia", "bold"),
    (" con Acea Energia Sprint Web: spread 0,023 €/Smc, CCV € 96,00/anno. Vale la pena notare: Acea ha uno spread più basso di ENGIE (0,023 vs 0,03), ma una CCV più alta (€ 96 vs € 84). Su 960 Smc la differenza in bolletta tra i due è marginale; con consumi molto superiori ENGIE diventa progressivamente più conveniente.", "text"),
])
sp(doc)

# H3 — DIGITAL
h3(doc, "Offerte digital: le migliori tariffe gas variabile gestibili interamente online")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE DIGITAL")
sp(doc)

para(doc, [
    ("Le offerte gas variabile del cluster digital si attivano e si gestiscono interamente online: area clienti, app, bolletta elettronica, lettura automatica. A maggio 2026, il podio di questo cluster è diverso da quello generale — e vale la pena capire perché. In testa ", "text"),
    ("A2A Energia", "bold"),
    (" con A2A Easy Gas: spread 0,00 €/Smc ma CCV di € 150,00/anno, la più alta del cluster. Su 960 Smc con PSV a 0,35 €/Smc, la stima mensile è di circa ", "text"),
    ("€ 40,50", "bold"),
    (", competitiva grazie allo spread zero; diventa meno vantaggiosa se consumi meno di 800 Smc/anno. Secondo ", "text"),
    ("Hera Comm", "bold"),
    (" con PiuControllo Active Easy Casa Gas: spread 0,035 €/Smc, CCV € 144/anno, stima circa € 42,80/mese. Terza ", "text"),
    ("E.ON Energia", "bold"),
    (" con E.ON FlexClick Gas - PROMO: spread più alto (0,08 €/Smc), CCV più bassa del cluster (€ 108/anno), stima circa € 43,40/mese. Con E.ON hai anche monitoraggio dei consumi in tempo reale e notifiche bolletta dall’app.", "text"),
])
sp(doc)

bullets(doc, [
    [("A2A Easy Gas", "bold"), (": spread zero ma CCV alta (€ 150/anno) — conveniente da ~1.000 Smc/anno in su, penalizzante sotto quella soglia", "text")],
    [("E.ON FlexClick", "bold"), (": struttura inversa, spread più alto ma CCV bassa (€ 108/anno) — avvantaggia chi consuma poco gas", "text")],
    "Tutte e tre includono area clienti digitale con lettura automatica del contatore",
    "Il cluster digital non coincide con il più economico in assoluto: il vantaggio è nella gestione semplificata, non nel risparmio massimo garantito",
    [("Verifica il PSV mensile corrente prima di attivare", "bold"), (": su un variabile, il costo finale a fine anno dipende dal mercato, non dal listino del fornitore", "text")],
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #5 — DUAL FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce e gas (dual) prezzo fisso: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO LUCE+GAS FISSO")
sp(doc)

para(doc, [
    ("Un’offerta dual fisso unisce luce e gas in un unico contratto con prezzo bloccato su entrambe le materie. Un solo fornitore, una sola bolletta, una scadenza da monitorare. A maggio 2026, su un profilo da 2.700 kWh + 1.400 Smc/anno, la stima mensile più bassa è di ", "text"),
    ("Magis Energia", "bold"),
    (": MIA FIX WEB Luce e Gas a ", "text"),
    ("€ 91,86 al mese", "bold"),
    (". Completamente online, attivabile in pochi minuti, prezzo bloccato 12 mesi su entrambe le commodity. Secondo posto ", "text"),
    ("Iren Mercato", "bold"),
    (" con IREN Web Self Luce e Gas Prezzo Fisso a € 93,68/mese: attivazione in 5 minuti, customer service su WhatsApp, bolletta digitale con grafico dei consumi. Terzo ", "text"),
    ("Octopus Energy Italia", "bold"),
    (" con Octopus Fissa 12M a € 96,14/mese, con quote fisse molto contenute su entrambe le materie — un vantaggio se consumi meno del profilo di riferimento. Tra primo e terzo: 4 euro al mese, 48 euro all’anno.", "text"),
])
sp(doc)

# H3 — CASA/FAMIGLIA
h3(doc, "Offerte casa/famiglia: le tariffe dual fisso per la famiglia tipo")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE CASA FAMIGLIA")
sp(doc)

para(doc, [
    ("Il cluster casa/famiglia lavora sul profilo di una famiglia di quattro persone: 2.700 kWh di luce e 1.400 Smc di gas all’anno, casa di medie dimensioni. A maggio 2026, il podio di questo cluster coincide esattamente con il podio generale della categoria dual fisso — il che dice qualcosa sul mercato: le offerte più economiche in assoluto sono anche quelle costruite sul profilo famiglia standard. In testa ", "text"),
    ("Magis Energia", "bold"),
    (" con MIA FIX WEB Luce e Gas a ", "text"),
    ("€ 91,86 al mese", "bold"),
    (". Secondo ", "text"),
    ("Iren Mercato", "bold"),
    (" a € 93,68/mese: quotata in borsa, serve oltre 3 milioni di famiglie nel Nord-Ovest, una scala che si traduce in affidabilità operativa e assistenza strutturata. Terza ", "text"),
    ("Octopus Energy Italia", "bold"),
    (" a € 96,14/mese, con uno dei punteggi di soddisfazione clienti più alti del mercato italiano secondo le classifiche di settore.", "text"),
])
sp(doc)

bullets(doc, [
    [("Un contratto per luce e gas", "bold"), (": gestione unica, nessuna doppia lettura, un solo customer service da chiamare", "text")],
    [("Profilo 2.700 kWh + 1.400 Smc/anno", "bold"), (": se i tuoi consumi differiscono, le stime cambiano — verifica il tuo consumo storico prima di attivare", "text")],
    "Il risparmio rispetto a due contratti separati non è garantito sul prezzo, ma sulla gestione: meno burocrazia, meno bollette da controllare",
    "Magis è partner diretto di Papernest: si attiva anche via consulente telefonico, non solo online",
    "Tutti e tre offrono recesso gratuito: confronta le offerte alla scadenza e cambia se trovi condizioni migliori",
])
sp(doc)

# ═══════════════════════════════════════════════════════
# H2 #6 — DUAL VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce e gas (dual) prezzo variabile: il podio di maggio 2026")
sp(doc)
img(doc, "INSERIRE IMMAGINE PODIO LUCE+GAS VARIABILE")
sp(doc)

para(doc, [
    ("Nelle offerte dual variabili luce e gas seguono rispettivamente PUN e PSV: ogni mese paghi i prezzi del mercato all’ingrosso più lo spread di ciascuna materia. La classifica di maggio 2026 è guidata da chi ha lo spread più basso su entrambi i fronti. In testa ", "text"),
    ("Illumia", "bold"),
    (" con la coppia Illumia Luce Flex + Gas Flex: spread 0,00 €/kWh sulla luce e 0,05 €/Smc sul gas, CCV totale di € 168/anno. Su profilo medio, stima di ", "text"),
    ("€ 117,16 al mese", "bold"),
    (". Secondo ", "text"),
    ("Sorgenia", "bold"),
    (" con Next Energy Sunlight Luce + Gas: spread 0,007 €/kWh luce e 0,05 €/Smc gas, CCV identica a Illumia (€ 168/anno), stima a € 118,74/mese. Il vantaggio di Illumia viene interamente dallo spread luce leggermente più basso. Terza ", "text"),
    ("Octopus Energy", "bold"),
    (" con Octopus Flex Luce + Gas a € 119,31/mese, CCV totale più bassa del podio (€ 156/anno). Prima di decidere tra le due formule, vale confrontare ", "text"),
    ("fisso e variabile", "link", "https://www.papernest.it/luce-gas/guida/meglio-prezzo-fisso-indicizzato/"),
    (" in base all’andamento attuale di PUN e PSV.", "text"),
])
sp(doc)

# H3 — BUSINESS
h3(doc, "Offerte business: le tariffe dual variabile per alto consumo")
sp(doc)
img(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE BUSINESS")
sp(doc)

para(doc, [
    ("Sul dual variabile il cluster business cambia le carte in tavola: il profilo di calcolo passa a 4.500 kWh/anno di luce e 2.500 Smc/anno di gas. Con questi volumi lo spread conta molto più della CCV: anche 0,001 €/kWh in meno, moltiplicato per 4.500, vale 4,5 euro l’anno — si amplifica tutto. A maggio 2026, in cima al cluster c’è ", "text"),
    ("NeN Surf di YADA Energia", "bold"),
    (": spread 0,00 €/kWh sulla luce e 0,00 €/Smc sul gas, CCV totale € 288/anno. Su profilo alto consumo, la stima è di circa ", "text"),
    ("€ 193,96 al mese", "bold"),
    (". Secondo ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex + Gas Flex a € 194,38/mese (spread zero luce, 0,05 gas). Terza ", "text"),
    ("A2A Energia", "bold"),
    (" con A2A Easy Luce + Gas a € 194,96/mese, spread zero su entrambe le materie, CCV totale € 300/anno. I tre si giocano il podio su meno di 1 euro al mese di distanza — ma con i consumi reali di un’attività commerciale, anche queste frazioni si amplificano.", "text"),
])
sp(doc)

bullets(doc, [
    [("Profilo di calcolo: 4.500 kWh + 2.500 Smc/anno", "bold"), (": verifica i tuoi consumi storici prima di usare queste stime", "text")],
    [("NeN e A2A con spread zero su entrambe le materie", "bold"), (": il cliente paga esattamente PUN + PSV del mese, senza margine aggiunto", "text")],
    "CCV alta per NeN (€ 288/anno): avvantaggia i grandi consumatori, penalizza chi ha volumi sotto il profilo business",
    [("Illumia Luce Flex + Gas Flex", "bold"), (" rimane competitiva anche su questo profilo: confronto diretto con i consumi reali è sempre consigliato prima di attivare", "text")],
    "Per partita IVA con consumi stagionali, considera un contratto con recesso semplice e monitoraggio mensile del PUN e PSV",
])
sp(doc)

# ── FINE DEL TESTO ──
p = doc.add_paragraph(); r(p, "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< FINE DEL TESTO", bold=True)
sp(doc)
p = doc.add_paragraph(); r(p, "Fonte: papernest.it")
sp(doc)
p = doc.add_paragraph()
r(p, "Se non desideri più ricevere email da Papernest, ")
add_hyperlink(p, "clicca qui", "https://www.papernest.it/confidenzialita/")
r(p, " o rispondi a questa email. Ti rimuoveremo direttamente dalla nostra lista di contatti.")
p = doc.add_paragraph(); r(p, "Grazie in anticipo per la tua risposta.")

doc.save(OUTPUT_FILE)
print(f"DOCX salvato: {OUTPUT_FILE}")
