#!/usr/bin/env python3
"""Generate off-page article DOCX v2: 6 H2 + 6 H3 cluster — Migliori offerte luce e gas maggio 2026"""

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "migliori-offerte-luce-gas-maggio-2026-v2.docx")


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


def add_run(paragraph, text, bold=False, italic=False, size=10, color=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = "Arial"
    if color:
        run.font.color.rgb = RGBColor(*color)
    return run


def para(doc, segments):
    """Add paragraph with mixed segments: ('text', 'text'), ('text', 'bold'), ('text', 'link', url)"""
    p = doc.add_paragraph()
    for seg in segments:
        kind = seg[1] if len(seg) > 1 else "text"
        if kind == "bold":
            add_run(p, seg[0], bold=True)
        elif kind == "link":
            add_hyperlink(p, seg[0], seg[2])
        elif kind == "italic":
            add_run(p, seg[0], italic=True, color=(150, 150, 150))
        else:
            add_run(p, seg[0])
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    add_run(p, text, bold=True, size=13)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    add_run(p, text, bold=True, size=11)
    return p


def img_placeholder(doc, label="INSERIRE IMMAGINE QUI"):
    p = doc.add_paragraph()
    add_run(p, f"[ {label} ]", italic=True, color=(150, 150, 150))
    return p


def bullet(doc, items):
    """Add bullet list items"""
    for item in items:
        p = doc.add_paragraph()
        add_run(p, "• ", bold=True)
        # item can be a string or list of segments
        if isinstance(item, str):
            add_run(p, item)
        else:
            for seg in item:
                kind = seg[1] if len(seg) > 1 else "text"
                if kind == "bold":
                    add_run(p, seg[0], bold=True)
                else:
                    add_run(p, seg[0])


doc = Document()
style = doc.styles["Normal"]
style.font.name = "Arial"
style.font.size = Pt(10)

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
add_run(p, "Ti inviamo una guida aggiornata a maggio 2026 sulle migliori offerte luce, gas e dual per ogni tipo di tariffa. Oltre al podio generale di ciascuna categoria, l'articolo analizza i cluster di offerte per profilo specifico: seconda casa, offerta bloccata, consumo alto, digital, casa/famiglia e business. Un riferimento utile per chi valuta un cambio fornitore e vuole capire quale categoria di offerta si adatta meglio al proprio consumo.")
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

# ── H1 (2 opzioni) ──
p = doc.add_paragraph()
add_run(p, "Proposta H1 — opzione 1:", bold=True, size=9, color=(120, 120, 120))
doc.add_paragraph("")
p = doc.add_paragraph()
add_run(p, "Offerte energia maggio 2026: i fornitori in testa per luce, gas e dual su fisso e variabile", bold=True, size=16)
doc.add_paragraph("")
p = doc.add_paragraph()
add_run(p, "Proposta H1 — opzione 2:", bold=True, size=9, color=(120, 120, 120))
doc.add_paragraph("")
p = doc.add_paragraph()
add_run(p, "Migliori offerte luce e gas maggio 2026: la classifica per commodity, tipo di prezzo e profilo di consumo", bold=True, size=16)
doc.add_paragraph("")

# ── INTRO ──
para(doc, [
    ("Il ", "text"),
    ("mercato libero dell'energia", "link", "https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"),
    (" a maggio 2026 conta centinaia di contratti attivi. Per orientarsi, questa guida presenta i tre fornitori in testa per ciascuna combinazione di commodity e tipo di prezzo — calcolata su un ", "text"),
    ("profilo di consumo domestico medio", "bold"),
    (" — e approfondisce un cluster specifico per ogni categoria, segnalando le offerte più indicate per un profilo di consumo preciso.", "text"),
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #1 — LUCE FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO LUCE FISSO")
doc.add_paragraph("")

para(doc, [
    ("Sul segmento delle ", "text"),
    ("offerte luce a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce/"),
    (", su un profilo annuo di 2.700 kWh, la stima mensile più bassa a maggio 2026 appartiene a ", "text"),
    ("CVA Energie", "bold"),
    (" con CVA 7: ", "text"),
    ("€ 25,21 al mese", "bold"),
    (", con il prezzo della materia energia bloccato per 12 mesi indipendentemente dall'andamento del PUN. CVA si posiziona in modo netto rispetto alla concorrenza diretta: la seconda offerta nella classifica, ", "text"),
    ("Magis Energia", "bold"),
    (" con Magis Fix Web, si ferma a € 29,38/mese — oltre quattro euro al mese in più. Al terzo posto ", "text"),
    ("ENGIE Italia", "bold"),
    (" a € 32,14/mese. Il gap tra primo e terzo posto è di circa 7 euro mensili, equivalenti a 84 euro in un anno: una differenza rilevante per chi non cambia offerta alla scadenza.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTA BLOCCATA
h3(doc, "Offerta bloccata: le migliori tariffe con prezzo fisso a 24 e 36 mesi")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTA BLOCCATA")
doc.add_paragraph("")

para(doc, [
    ("All'interno del mercato luce fisso esiste un sottoinsieme di offerte con ", "text"),
    ("blocco del prezzo oltre i 12 mesi", "bold"),
    (": 24 o 36 mesi di tariffa garantita, senza aggiornamenti. A maggio 2026, il podio di questo cluster è guidato da ", "text"),
    ("Dolomiti Energia", "bold"),
    (" con l'offerta MITICA Energia 36: ", "text"),
    ("€ 32,28 al mese", "bold"),
    (" con prezzo bloccato per 36 mesi, tra i periodi di lock più lunghi disponibili sul mercato libero. In seconda posizione ", "text"),
    ("E.ON Energia", "bold"),
    (" con E.ON Luce Insieme a € 32,91/mese (lock 24 mesi), terza ", "text"),
    ("Illumia", "bold"),
    (" con Energia Lunga a € 34,13/mese (24 mesi). Rispetto alle offerte a 12 mesi, questo cluster ha un costo mediamente più alto di 3-8 euro al mese, ma elimina la necessità di rinnovare il contratto per due o tre anni e protegge da eventuali rincari del PUN nel periodo intermedio.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("Blocco prezzo per ", "text"), ("24 o 36 mesi", "bold"), (": zero rinnovi, zero variazioni durante la durata contrattuale", "text")],
    [("Costo mensile medio ", "bold"), ("3-8 € superiore", "text"), (" rispetto alle equivalenti offerte a 12 mesi", "text")],
    "Recesso sempre gratuito: il cambio fornitore prima della scadenza non comporta penali",
    "Adatto a chi ha già subito rincari sul variabile e preferisce pianificare i costi su più anni",
    [("Dolomiti Energia MITICA 36", "bold"), (" è l'unica a 36 mesi nel cluster: massima protezione, ma anche il prezzo leggermente più elevato del lotto", "text")],
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #2 — LUCE VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO LUCE VARIABILE")
doc.add_paragraph("")

para(doc, [
    ("Tra le ", "text"),
    ("offerte luce a prezzo variabile", "bold"),
    (", la classifica premia i contratti con ", "text"),
    ("spread zero sul PUN", "bold"),
    (" e quota fissa annua più contenuta. In cima ", "text"),
    ("SEV S.p.A.", "bold"),
    (" con SEV Tutela Libera Luce: spread di 0,00 €/kWh sul PUN, CCV di ", "text"),
    ("€ 69,72/anno", "bold"),
    (". Significa che il cliente paga esattamente il prezzo del PUN mensile, senza spread aggiunto, con la sola quota fissa annua. Al secondo posto ", "text"),
    ("Asm Energia", "bold"),
    (" con Leggera Luce, struttura identica (spread zero) e CCV di € 75,00/anno. Terza ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex, sempre spread zero e CCV di € 84,00/anno. Il costo mensile effettivo di queste offerte dipende interamente dall'andamento del ", "text"),
    ("mercato energetico", "link", "https://www.papernest.it/luce-gas/mercato-energetico/"),
    (" e del PUN: con il PUN attuale, le tre offerte risultano competitive rispetto al prezzo fisso.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTE SECONDA CASA
h3(doc, "Offerte seconda casa: le tariffe variabili per basso consumo")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE SECONDA CASA")
doc.add_paragraph("")

para(doc, [
    ("Per chi ha un'abitazione a uso saltuario — case estive, montagna o locazioni turistiche — le ", "text"),
    ("offerte luce variabile per seconda casa", "bold"),
    (" privilegiano una struttura con ", "text"),
    ("CCV bassa e spread contenuto", "bold"),
    (": i consumi annui sono bassi (indicativamente 900 kWh/anno), quindi la quota fissa pesa in proporzione di più rispetto al costo per kWh. A maggio 2026, il cluster è guidato da ", "text"),
    ("Fastweb Energia", "bold"),
    (" con Fastweb Luce Flex Partner: spread di 0,00454 €/kWh e ", "text"),
    ("CCV di € 72,00/anno", "bold"),
    (", tra le più basse del mercato. Secondo posto per ", "text"),
    ("Ecogreen", "bold"),
    (" con Placet per la tua Casa, spread 0,008 €/kWh e CCV di € 72,00/anno. Terzo ", "text"),
    ("Octopus Energy", "bold"),
    (" con Octopus Flex Mono, spread 0,0088 €/kWh e CCV di € 72,00/anno. Le tre offerte sono quasi identiche come CCV — la differenza si gioca interamente sullo spread, con Fastweb che vince di misura. Su un profilo basso consumo (900 kWh/anno), la stima mensile per tutte e tre si attesta intorno ai 24 euro.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("CCV € 72/anno", "bold"), (" per tutti e tre: il canone fisso è il principale vantaggio di questo cluster rispetto alle offerte standard", "text")],
    [("Spread da 0,00454 a 0,0088 €/kWh", "bold"), (": differenza minima in valore assoluto su bassi volumi annui", "text")],
    "Su 900 kWh/anno, la differenza tra primo e terzo posto vale meno di 4 euro l'anno",
    "Tutte e tre le offerte non prevedono fasce orarie differenziate (monoraria): adatto a chi usa poco e non ottimizza i consumi",
    [("Offerta Placet Ecogreen", "bold"), (": contratto a condizioni standard ARERA, utile a chi preferisce trasparenza regolamentata oltre al risparmio", "text")],
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #3 — GAS FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte gas prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO GAS FISSO")
doc.add_paragraph("")

para(doc, [
    ("Per le ", "text"),
    ("offerte gas a prezzo fisso", "bold"),
    (", calcolate su un consumo medio di 960 Smc/anno (circa 80 Smc al mese, profilo famiglia media), la classifica di maggio 2026 è guidata da ", "text"),
    ("Enel Energia", "bold"),
    (" con Enel Fix Web Gas: ", "text"),
    ("€ 42,56 al mese", "bold"),
    (". Il contratto blocca il costo della materia gas per 12 mesi, con gestione completamente digitale tramite app Enel Energia. Enel è uno dei pochi player che combina prezzo competitivo e rete di assistenza fisica capillare sul territorio nazionale. Al secondo posto ", "text"),
    ("eko-360.it", "bold"),
    (" con l'offerta 0,449 DOM 8CCV PUB a € 43,92/mese: un piccolo operatore specializzato con struttura tariffaria molto semplice. Terzo posto per ", "text"),
    ("Axpo Italia", "bold"),
    (" con Scegli Sereno GAS 2.0 a € 46,09/mese, offerta di un gruppo energetico europeo con forte presenza sul mercato business. Nessuna delle tre prevede penali per il ", "text"),
    ("cambio fornitore", "link", "https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/"),
    (" prima della scadenza.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTE CONSUMO ALTO
h3(doc, "Offerte consumo alto: le tariffe gas fisso per chi supera 1.000 Smc/anno")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE CONSUMO ALTO")
doc.add_paragraph("")

para(doc, [
    ("Chi consuma più di 1.000 Smc di gas all'anno — famiglie numerose, case grandi con riscaldamento autonomo, abitazioni mal coibentate — trova vantaggio nelle offerte che ottimizzano il ", "text"),
    ("costo unitario al Smc", "bold"),
    (" piuttosto che la quota fissa. A maggio 2026, il cluster delle offerte gas fisso per consumo alto è guidato da ", "text"),
    ("Enel Energia", "bold"),
    (" con Enel Fix Web Gas: ", "text"),
    ("€ 42,56 al mese sul profilo base di 960 Smc", "bold"),
    (", un vantaggio che si amplifica al crescere dei consumi grazie al basso prezzo per Smc. In seconda posizione ", "text"),
    ("eko-360.it", "bold"),
    (" a € 43,92/mese; terza ", "text"),
    ("Vivigas", "bold"),
    (" con VIVIplan Real Fix Gas a € 45,30/mese. La differenza rispetto al podio generale di categoria è significativa: il terzo posto del cluster consumo alto (Vivigas, € 45,30) supera leggermente il terzo del podio generale (Axpo, € 46,09) — questo perché Vivigas ha un prezzo Smc più basso che penalizza meno ai volumi alti, mentre Axpo è più competitivo sul profilo base.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("Costo unitario al Smc come metrica chiave", "bold"), (": su 1.500+ Smc/anno, anche 0,01 €/Smc di differenza vale 15+ euro all'anno", "text")],
    "Confronto tra cluster consumo alto e podio generale: l'ordine dei fornitori può cambiare ai volumi più alti",
    [("Enel Fix Web Gas", "bold"), (" mantiene il primo posto anche su profili elevati grazie al costo Smc tra i più bassi della categoria", "text")],
    "Verifica il consumo storico annuo dai dati del contatore prima di scegliere: le stime sono calcolate su 960 Smc ma la bolletta reale dipende dai tuoi Smc effettivi",
    "Tutti e tre i contratti di questo cluster sono attivabili online con voltura entro 10-15 giorni lavorativi",
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #4 — GAS VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte gas prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO GAS VARIABILE")
doc.add_paragraph("")

para(doc, [
    ("Tra le offerte gas a prezzo variabile, indicizzate al ", "text"),
    ("PSV", "bold"),
    (" (Punto di Scambio Virtuale, il riferimento del mercato gas all'ingrosso), la classifica considera lo spread aggiunto al PSV e la quota fissa annua (CCV). Al primo posto a maggio 2026 ", "text"),
    ("Asm Energia", "bold"),
    (" con LEGGERA GAS: ", "text"),
    ("spread 0,00 €/Smc", "bold"),
    (" e CCV di € 75,00/anno. Zero spread significa pagare esattamente il PSV mensile, senza margine aggiunto dal fornitore. Al secondo posto ", "text"),
    ("ENGIE Italia", "bold"),
    (" con Energia VedoChiaro, spread 0,03 €/Smc e CCV di € 84,00/anno. Terza ", "text"),
    ("Acea Energia", "bold"),
    (" con Acea Energia Sprint Web, spread 0,023 €/Smc e CCV di € 96,00/anno. Nota: Acea ha uno spread inferiore a ENGIE (0,023 vs 0,03) ma una CCV più alta (€ 96 vs € 84). Su un profilo da 960 Smc, la differenza totale tra i due è marginale — ma per chi consuma di più, Acea diventa meno competitiva.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTE DIGITAL
h3(doc, "Offerte digital: le migliori tariffe gas variabile gestibili interamente online")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE DIGITAL")
doc.add_paragraph("")

para(doc, [
    ("Il cluster delle offerte gas variabile digital raccoglie i contratti attivabili e gestibili al 100% online, con area clienti digitale, app dedicata e bolletta elettronica. A maggio 2026 il podio di questo segmento ha un profilo diverso dal podio generale: al primo posto si trova ", "text"),
    ("A2A Energia", "bold"),
    (" con A2A Easy Gas: ", "text"),
    ("spread 0,00 €/Smc", "bold"),
    (", ma CCV di € 150,00/anno — la più alta del cluster. La convenienza dipende dai volumi: su 960 Smc e con PSV a 0,35 €/Smc, la stima mensile è di circa ", "text"),
    ("€ 40,50/mese", "bold"),
    (", comunque competitiva grazie allo spread zero. In seconda posizione ", "text"),
    ("Hera Comm", "bold"),
    (" con PiuControllo Active Easy Casa Gas: spread 0,035 €/Smc, CCV € 144/anno, stima intorno a € 42,80/mese. Terza ", "text"),
    ("E.ON Energia", "bold"),
    (" con E.ON FlexClick Gas - PROMO: spread 0,08 €/Smc, CCV più bassa del cluster (€ 108/anno), stima a circa € 43,40/mese. L'app E.ON offre monitoraggio dei consumi in tempo reale e notifiche bolletta.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("A2A Easy Gas", "bold"), (": spread zero ma CCV alta (€ 150/anno) — conveniente da ~1.000 Smc/anno in su, penalizzante per bassi consumi", "text")],
    [("E.ON FlexClick", "bold"), (": spread più alto (0,08 €/Smc) ma CCV bassa (€ 108/anno) — struttura invertita, avvantaggia chi consuma poco", "text")],
    "Tutte e tre le offerte del cluster includono area clienti digitale con lettura automatizzata del contatore",
    "Il cluster digital non coincide necessariamente con il più economico in assoluto: il vantaggio è nella gestione semplificata",
    [("Verifica il PSV mensile corrente prima di attivare", "bold"), (": su un contratto variabile, il costo reale a fine anno dipende dall'andamento del mercato", "text")],
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #5 — DUAL FISSO
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce e gas (dual) prezzo fisso: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO LUCE+GAS FISSO")
doc.add_paragraph("")

para(doc, [
    ("Nel segmento delle ", "text"),
    ("offerte dual luce e gas a prezzo fisso", "link", "https://www.papernest.it/luce-gas/compara/offerte-luce-gas/"),
    (", chi vuole gestire entrambe le utenze con un unico contratto e un'unica bolletta trova a maggio 2026 il costo più basso con ", "text"),
    ("Magis Energia", "bold"),
    (": MIA FIX WEB Luce e Gas a ", "text"),
    ("€ 91,86 al mese", "bold"),
    (", calcolato su un profilo da 2.700 kWh + 1.400 Smc/anno. È un'offerta digital-first con attivazione completamente online e prezzo bloccato 12 mesi su entrambe le materie. Al secondo posto ", "text"),
    ("Iren Mercato", "bold"),
    (" con IREN Web Self Luce e Gas Prezzo Fisso a € 93,68/mese: attivazione online in 5 minuti, servizio clienti su WhatsApp, bolletta digitale con grafici dei consumi. Terzo ", "text"),
    ("Octopus Energy Italia", "bold"),
    (" con Octopus Fissa 12M a € 96,14/mese, caratterizzata da quote fisse molto contenute su entrambe le materie — un vantaggio per chi consuma meno della media. La differenza tra il primo e il terzo posto del podio dual fisso è di circa 4 euro al mese, 48 euro all'anno.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTE CASA/FAMIGLIA
h3(doc, "Offerte casa/famiglia: le tariffe dual fisso per la famiglia tipo")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE CASA FAMIGLIA")
doc.add_paragraph("")

para(doc, [
    ("Il cluster casa/famiglia raccoglie le offerte dual pensate esplicitamente per il profilo di consumo standard di una famiglia di 4 persone: ", "text"),
    ("2.700 kWh/anno di luce e 1.400 Smc/anno di gas", "bold"),
    (", con contratti che puntano su semplicità, unica bolletta e prezzo bloccato su entrambe le utenze. A maggio 2026, il podio di questo cluster coincide con il podio generale della categoria dual fisso. In testa ", "text"),
    ("Magis Energia", "bold"),
    (" con MIA FIX WEB Luce e Gas a ", "text"),
    ("€ 91,86 al mese", "bold"),
    (": la stima più bassa tra le offerte dual certificate come adatte al profilo famiglia. Secondo ", "text"),
    ("Iren Mercato", "bold"),
    (" a € 93,68/mese: la utility del Nord-Ovest è quotata in borsa e serve oltre 3 milioni di clienti domestici, un elemento di affidabilità apprezzato dal profilo famiglia. Terzo ", "text"),
    ("Octopus Energy Italia", "bold"),
    (" a € 96,14/mese, fornitore con punteggio di servizio clienti tra i più alti del mercato italiano secondo le classifiche di settore.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("Unica bolletta", "bold"), (" per luce e gas: vantaggio gestionale e minor rischio di errori nelle letture", "text")],
    [("Profilo 2.700 kWh + 1.400 Smc/anno", "bold"), (": se i tuoi consumi differiscono, ricalcola la stima mensile con il tuo consumo reale", "text")],
    "Il risparmio rispetto a due contratti separati può arrivare a 5-10 euro al mese grazie all'ottimizzazione dei costi fissi",
    [("Magis è partner diretto di Papernest", "bold"), (": attivabile tramite consulente telefonico oltre che online", "text")],
    "Tutti e tre i fornitori offrono recesso gratuito: confronta le offerte alla scadenza e cambia se trovi condizioni migliori",
])
doc.add_paragraph("")

# ═══════════════════════════════════════════════════════
# H2 #6 — DUAL VARIABILE
# ═══════════════════════════════════════════════════════
h2(doc, "Offerte luce e gas (dual) prezzo variabile: il podio di maggio 2026")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE IMMAGINE PODIO LUCE+GAS VARIABILE")
doc.add_paragraph("")

para(doc, [
    ("Per le offerte dual indicizzate, dove luce segue il PUN e gas segue il PSV, la classifica di maggio 2026 premia i contratti con ", "text"),
    ("spread più bassi su entrambe le materie", "bold"),
    (". In testa ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex + Gas Flex: spread ", "text"),
    ("0,00 €/kWh sulla luce e 0,05 €/Smc sul gas", "bold"),
    (", CCV totale di € 168/anno (€ 84 luce + € 84 gas), stima di ", "text"),
    ("€ 117,16 al mese", "bold"),
    (" su profilo medio. Al secondo posto ", "text"),
    ("Sorgenia", "bold"),
    (" con Next Energy Sunlight Luce + Gas: spread 0,007 €/kWh luce e 0,05 €/Smc gas, CCV totale € 168/anno (identica a Illumia), stima a € 118,74/mese. La differenza in prima posizione la fa il piccolo vantaggio sullo spread luce. Terza ", "text"),
    ("Octopus Energy", "bold"),
    (" con Octopus Flex Luce + Gas a € 119,31/mese, con CCV totale inferiore (€ 72 luce + € 84 gas = € 156/anno). Prima di scegliere tra ", "text"),
    ("fisso e variabile", "link", "https://www.papernest.it/luce-gas/guida/meglio-prezzo-fisso-indicizzato/"),
    (", considera l'andamento attuale di PUN e PSV: in un contesto di prezzi stabili o in discesa, il variabile può risultare più conveniente.", "text"),
])
doc.add_paragraph("")

# H3 — OFFERTE BUSINESS
h3(doc, "Offerte business: le tariffe dual variabile per alto consumo e partita IVA")
doc.add_paragraph("")
img_placeholder(doc, "INSERIRE SCHERMATA CLUSTER OFFERTE BUSINESS")
doc.add_paragraph("")

para(doc, [
    ("Il cluster business dual variabile è ottimizzato per profili ad alto consumo: ", "text"),
    ("4.500 kWh/anno di luce e 2.500 Smc/anno di gas", "bold"),
    (" (profilo attività commerciale, studio professionale o abitazione con consumi molto elevati). Con questi volumi, la struttura ottimale cambia rispetto al profilo medio: lo spread su entrambe le materie pesa di più, mentre la CCV fissa diventa meno rilevante. A maggio 2026, in cima a questo cluster figura ", "text"),
    ("NeN Surf (YADA Energia)", "bold"),
    (" con la coppia Luce + Gas: spread ", "text"),
    ("0,00 €/kWh sulla luce e 0,00 €/Smc sul gas", "bold"),
    (", CCV totale € 288/anno. Su profilo alto consumo, la stima è di circa ", "text"),
    ("€ 193,96 al mese", "bold"),
    (". Al secondo posto ", "text"),
    ("Illumia", "bold"),
    (" con Illumia Luce Flex + Gas Flex a € 194,38/mese (spread zero luce, 0,05 gas), terza ", "text"),
    ("A2A Energia", "bold"),
    (" con A2A Easy Luce + Gas a € 194,96/mese (spread zero su entrambe, CCV totale € 300/anno). Il gap tra i tre è minimo — meno di 1 euro al mese — ma sui grandi volumi anche piccole variazioni di spread si amplificano.", "text"),
])
doc.add_paragraph("")

bullet(doc, [
    [("Profilo di calcolo: 4.500 kWh/anno luce + 2.500 Smc/anno gas", "bold"), (": verifica sempre i tuoi consumi reali prima di usare queste stime", "text")],
    [("Spread zero su entrambe le materie", "bold"), (" (NeN e A2A): il cliente paga esattamente PUN + PSV mensili, senza margine aggiunto", "text")],
    "CCV più alta del cluster (NeN € 288/anno vs Illumia € 168/anno): avvantaggia i grandi consumatori, penalizza chi consuma meno del profilo business",
    [("Sorgenia Next Energy Sunlight", "bold"), (" e ", "text"), ("Octopus Flex Luce + Gas", "bold"), (" restano competitive anche sul profilo alto: vale sempre un confronto diretto con i propri consumi effettivi", "text")],
    "Per partita IVA con consumi variabili (stagionalità), considerare un contratto con facile recesso e monitoraggio mensile dei prezzi indicizzati",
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
