"""build_report_it.py — report finale ITALIANO, struttura IDENTICA al PDF spagnolo.

Replica 1:1 build_draft2.build_body (legacy-pipeline) in italiano, con i numeri del
mercato IT da numbers.json. Stessa impaginazione, stessi colori, stesse tabelle native
(€/grado, efficienza, paradosso) e stesse immagini (scenario_tables.png + class_diff.png)
generate da build_visuals_it.py con identico stile.

Iron rule: i numeri in prosa sono interpolati da numbers.json, non hardcoded.
Prerequisito: eseguire prima build_visuals_it.py (le due PNG devono esistere).
Output: report-final-italia.docx
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

import build_draft1_it as d1

HERE = Path(__file__).resolve().parent
CHARTS = HERE / "charts"
OUT = HERE / "report-final-italia.docx"


def add_image(doc, png, width_cm):
    doc.add_picture(str(png), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.space_after = Pt(10)


def add_caption(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text); r.italic = True; r.font.size = Pt(8.5); r.font.color.rgb = d1.MID_GRAY


def eur(v): return f"{v:.2f}".replace(".", ",") + " €"


def build():
    data = d1.load_data()
    rk = data["report_keys"]
    cm = {(c["dwelling_id"], c["class"]): c for c in data["combos"]}
    a3 = {a["dwelling"]: a for a in data["a3_rating_impact"]}
    a12 = {(x["dwelling"], x["class"]): x for x in data["a12_degree"]}
    price = data["constants"]["price_eur_kwh"]
    co2 = data["projections"]["upgrade_economics"]["co2_factor_kg_kwh"]
    ac_pct = data["anchors"]["ac_penetration_pct"]["value"]
    price_s = f"{price:.3f}".replace(".", ",")
    co2_s = f"{co2:.3f}".replace(".", ",")

    villaG = rk["villa_g_season_eur"]; villaG20 = rk["villa_g_20c_eur"]; delta = rk["villa_g_26to20_delta_eur"]
    title_eur = int(delta)
    monoA = rk["mono_appp_season_eur"]; cut = rk["savings_appp_vs_g_pct"]
    vg_perdeg = rk["villa_g_eur_per_degree"]
    monoA_perdeg = a12[("Monolocale", "A+++")]["eur_per_degree"]
    villaA = rk["villa_appp_season_eur"]; aptG = rk["apt_g_season_eur"]; aptA = rk["apt_appp_season_eur"]
    monoG = rk["mono_g_season_eur"]
    save_mono = a3["Monolocale"]["eur_saved_season"]; save_villa = a3["Villa"]["eur_saved_season"]
    villa_co2 = a3["Villa"]["co2_saved_kg"]
    pay_mono = f'{a3["Monolocale"]["payback_years"]:.1f}'.replace(".", ",")
    pay_apt = f'{a3["Appartamento"]["payback_years"]:.1f}'.replace(".", ",")
    pay_villa = f'{a3["Villa"]["payback_years"]:.1f}'.replace(".", ",")
    vg_2deg = next(c for c in a12[("Villa", "G")]["check"] if c["degrees"] == 2)["cumulative_eur"]
    va_2deg = next(c for c in a12[("Villa", "A+++")]["check"] if c["degrees"] == 2)["cumulative_eur"]

    doc = Document()
    d1.configure_doc(doc)

    p = doc.add_paragraph()
    d1.add_small_caps(p, "Report Papernest Italia · Aria condizionata")

    title = doc.add_paragraph(); title.paragraph_format.space_after = Pt(3)
    r = title.add_run(f"Abbassare il condizionatore da 26 a 20 gradi può aggiungere fino a {title_eur} euro all'estate")
    r.bold = True; r.font.name = "Arial"; r.font.size = Pt(23); r.font.color.rgb = d1.NAVY

    subtitle = doc.add_paragraph(); subtitle.paragraph_format.space_after = Pt(14)
    sr = subtitle.add_run("Un apparecchio di classe G consuma il 72% in più di un A+++ per lo stesso freddo, "
                          "e l'efficienza può pesare più della dimensione dell'abitazione.")
    sr.font.name = "Arial"; sr.font.size = Pt(12.5); sr.font.color.rgb = d1.PURPLE

    meta = doc.add_paragraph(); meta.paragraph_format.space_after = Pt(14)
    mr = meta.add_run("Report aggiornato il: 19 giugno 2026\n"
                      f"Modellazione tecnica di Papernest con prezzo di riferimento della materia energia di {price_s} €/kWh, fonte ARERA (II trimestre 2026).")
    mr.italic = True; mr.font.size = Pt(9); mr.font.color.rgb = d1.MID_GRAY

    d1.add_paragraph(doc, "La riproduzione totale o parziale di questo report è libera, a condizione di citare la fonte con link a papernest.it.")

    d1.add_heading(doc, "L'estate trasforma ogni grado del condizionatore in una decisione di spesa")
    d1.add_paragraph(doc,
        "Con l'arrivo dell'estate, il condizionatore torna a essere uno dei consumi più visibili della bolletta elettrica. "
        f"Secondo l'ISTAT, oggi circa il {d1.pct(ac_pct)} delle famiglie italiane dispone di un sistema di climatizzazione estiva, "
        "una quota cresciuta negli ultimi anni in parallelo all'aumento delle temperature e alla maggiore frequenza delle ondate di calore. "
        "La domanda non è solo quanto costa accenderlo, ma quanto cambia la bolletta quando si chiede più freddo: mantenere la casa a 26 °C "
        "non ha lo stesso impatto che portarla a 24 °C, 22 °C o 20 °C per tutta la stagione.")
    d1.add_paragraph(doc,
        "Per quantificarlo, Papernest ha modellato sei scenari di abitazione in Italia combinando tre dimensioni abituali "
        "- monolocale da 45 m², appartamento da 90 m² e villa da 140 m² - con due classi di efficienza dell'apparecchio: A+++ e G. "
        "Il calcolo prende come riferimento una stagione di raffrescamento di 93 giorni, 6 ore di uso al giorno, una temperatura esterna "
        "di 33 °C e un setpoint raccomandato di 26 °C.")
    d1.add_paragraph(doc,
        f"Il prezzo elettrico usato nel modello è di {price_s} €/kWh, corrispondente alla spesa per la materia energia del servizio di "
        "maggior tutela pubblicata da ARERA. È un prezzo al netto di IVA e oneri di sistema, quindi l'obiettivo non è replicare una "
        "bolletta domestica completa, ma isolare l'impatto energetico del condizionatore e rispondere a una domanda concreta: quanto "
        "costa mantenere una determinata temperatura durante l'estate.")

    d1.add_callout(doc, "Lettura principale",
        f"Nello scenario più impegnativo, una villa di 140 m² con un apparecchio G passa da {eur(villaG)} a 26 °C a {eur(villaG20)} "
        f"se resta a 20 °C: {eur(delta)} in più in una sola stagione.")

    # --- Sei scenari -> immagine due tabelle affiancate (identica a ES) ---
    d1.add_heading(doc, "Sei scenari per misurare il costo reale del freddo")
    d1.add_paragraph(doc,
        "Il report incrocia due variabili che determinano la bolletta: la dimensione dell'abitazione, che definisce il carico termico "
        "da dissipare, e l'efficienza dell'apparecchio, misurata tramite il SEER. La differenza tra un A+++ e un G non cambia il calore "
        "che entra in casa, ma cambia quanta elettricità serve per espellerlo.")
    d1.add_paragraph(doc,
        f"Il risultato è una scala di costi molto ampia, che le due tabelle seguenti percorrono grado a grado: a sinistra gli apparecchi "
        f"meno efficienti (classe G), a destra quelli ad alta efficienza (A+++). A 26 °C, un monolocale con apparecchio A+++ si mantiene "
        f"per tutta la stagione con {eur(monoA)}, mentre una villa con apparecchio G sale fino a {eur(villaG)}. Quando si abbassa il "
        "termostato grado a grado, il divario si amplia perché ogni grado aggiuntivo si moltiplica per la superficie, le perdite "
        "dell'involucro e l'efficienza dell'apparecchio.")
    add_image(doc, CHARTS / "scenario_tables.png", 17.0)
    add_caption(doc, f"Costo per stagione (€) secondo la temperatura del condizionatore, per dimensione di abitazione e classe energetica. "
                     f"Fonte: modello Papernest, materia energia ARERA {price_s} €/kWh.")

    d1.add_heading(doc, f"Ogni grado in più di freddo costa fino a {eur(vg_perdeg)} a stagione")
    d1.add_paragraph(doc,
        f"Abbassare di un grado il condizionatore non ha lo stesso prezzo in tutte le case. In un monolocale efficiente, passare da 26 °C "
        f"a 25 °C aggiunge solo {eur(monoA_perdeg)} alla stagione. In una villa con apparecchio G, lo stesso gesto costa {eur(vg_perdeg)}. "
        "La differenza non viene dall'abitudine, ma dal sistema: più grande è l'abitazione e peggiore è l'efficienza dell'apparecchio, "
        "più elettricità serve per sostenere lo stesso salto termico.")
    d1.add_paragraph(doc,
        "La relazione è lineare all'interno del modello: ogni grado sotto i 26 °C aggiunge lo stesso costo marginale in euro per ciascuno "
        "scenario. Per questo abbassare di due gradi costa esattamente il doppio rispetto a uno, e abbassare di sei gradi moltiplica per "
        "sei l'impatto. Questa linearità trasforma il termostato in uno strumento di risparmio molto diretto: alzare il setpoint da 24 °C "
        "a 26 °C evita lo stesso sovracosto che alzarlo da 22 °C a 24 °C.")
    d1.add_degree_table(doc, data)

    d1.add_heading(doc, f"La classe energetica taglia il consumo del {d1.pct(cut)} per lo stesso freddo")
    d1.add_paragraph(doc,
        "Se la dimensione dell'abitazione segna il punto di partenza della bolletta, è l'etichetta energetica dell'apparecchio a decidere "
        "fin dove può scendere. A parità di calore che entra da pareti e finestre, due apparecchi identici in tutto tranne che nella classe "
        f"- uno A+++ e uno G - si separano in modo netto sulla bolletta: per produrre esattamente lo stesso freddo, il modello efficiente "
        f"consuma il {d1.pct(cut)} in meno di elettricità. Non è una questione di uso o di abitudini, ma di tecnologia, e per questo la "
        "percentuale resta identica nel monolocale, nell'appartamento e nella villa: dipende solo dal salto di efficienza tra un SEER di "
        "2,4 e uno di 8,5.")
    d1.add_paragraph(doc,
        f"Tradotto in euro, il divario si allarga man mano che cresce la casa. In un monolocale da 45 m², cambiare un apparecchio G con uno "
        f"A+++ fa risparmiare {eur(save_mono)} a stagione; in una villa da 140 m², lo stesso salto libera {eur(save_villa)}. Il caso "
        f"intermedio riassume bene il messaggio: un appartamento da 90 m² passa dal pagare {eur(aptG)} con un apparecchio di classe G a "
        f"soli {eur(aptA)} con uno A+++, poco più di un quarto. Quando l'apparecchio accompagnerà diverse estati, la conclusione è netta: "
        "la tecnologia dell'apparecchio può pesare sulla bolletta più dell'abitudine d'uso quotidiana.")
    d1.add_efficiency_table(doc, data)
    d1.add_paragraph(doc,
        f"Il calcolo del ritorno rafforza l'idea. Con un sovrapprezzo iniziale di circa 250 € per l'apparecchio A+++, l'investimento si "
        f"recupera in circa {pay_mono} anni in un monolocale, {pay_apt} anni in un appartamento e appena {pay_villa} anni in una villa. "
        "Più grande è l'abitazione, prima si ammortizza il cambio, perché ogni ora di funzionamento evita più kilowattora. Il risparmio è "
        f"anche ambientale: con il fattore di mix elettrico italiano ({co2_s} kgCO₂/kWh, ISPRA 2023), passare a un A+++ evita circa "
        f"{villa_co2:.0f} kg di CO₂ a stagione in una villa.")

    # --- Paradosso -> immagine class_diff.png (identica a ES) ---
    d1.add_heading(doc, "Il paradosso: una casa grande efficiente può pagare meno di una piccola inefficiente")
    d1.add_paragraph(doc,
        f"La classifica delle sei combinazioni mostra un paradosso utile per capire il mercato domestico: la dimensione non comanda sempre. "
        f"Un appartamento da 90 m² con apparecchio A+++ costa {eur(aptA)} a stagione, meno di un monolocale da 45 m² con apparecchio G, che "
        f"sale a {eur(monoG)}. Metà della superficie può finire per pagare di più se l'apparecchio converte peggio l'elettricità in freddo.")
    d1.add_paragraph(doc,
        f"Il confronto più netto compare tra l'appartamento G e la villa A+++. Pur avendo la villa 50 m² in più, il suo costo stagionale è "
        f"di {eur(villaA)}, contro i {eur(aptG)} dell'appartamento inefficiente. In quell'incrocio, l'abitazione più grande paga quasi la "
        "metà. La conclusione giornalistica è semplice: nel condizionamento, l'efficienza può battere la dimensione.")
    d1.add_paradox_table(doc, data)
    d1.add_paragraph(doc,
        "Il grafico seguente riassume il peso della classe energetica in ogni tipo di abitazione: per lo stesso freddo, la barra "
        "dell'apparecchio G si impenna sempre molto sopra quella dell'A+++, e la distanza tra le due cresce con la superficie.")
    add_image(doc, CHARTS / "class_diff.png", 14.5)
    add_caption(doc, f"Costo per stagione dello stesso freddo con apparecchio G rispetto ad A+++, per dimensione di abitazione "
                     f"(setpoint 26 °C). Fonte: modello Papernest, materia energia ARERA {price_s} €/kWh.")

    d1.add_heading(doc, "Come usare il condizionatore durante la stagione")
    d1.add_paragraph(doc,
        "Il punto di riferimento dell'analisi è 26 °C, temperatura allineata alle raccomandazioni di uso efficiente in raffrescamento. "
        "Mantenere quella soglia riduce il salto termico rispetto all'esterno e limita la bolletta senza spegnere del tutto il comfort. "
        "Sotto quel livello, ogni grado aggiuntivo di freddo ha un costo accumulato lungo i 93 giorni di stagione.")
    d1.add_paragraph(doc,
        f"Per le case con apparecchi datati o di bassa efficienza, il primo consiglio è evitare abbassamenti prolungati del termostato: "
        f"passare da 26 °C a 24 °C può sembrare un aggiustamento piccolo, ma in una villa G significa già {eur(vg_2deg)} in più a estate. "
        f"Nelle case efficienti l'impatto è molto più moderato, anche se resta: lo stesso abbassamento in una villa A+++ costa {eur(va_2deg)}.")
    d1.add_paragraph(doc,
        "La raccomandazione pratica è mantenere 26 °C come temperatura di riferimento, rinforzare ombreggiature e ventilazione notturna per "
        "ridurre gli apporti solari, pulire i filtri prima della stagione e dare priorità agli apparecchi ad alta efficienza in caso di "
        "sostituzione. Il risparmio non dipende da una sola azione, ma dal combinare un setpoint ragionevole con un apparecchio capace di "
        "produrre freddo con meno elettricità.")

    d1.add_heading(doc, "Conclusioni in evidenza")
    conclusions = [
        f"Abbassare il condizionatore da 26 °C a 20 °C può aggiungere fino a {eur(delta)} in una stagione in una villa con apparecchio G.",
        f"Ogni grado aggiuntivo di freddo costa tra {eur(monoA_perdeg)} e {eur(vg_perdeg)} a estate, a seconda della dimensione "
        "dell'abitazione e della classe energetica dell'apparecchio.",
        f"Un apparecchio A+++ riduce il consumo del {d1.pct(cut)} rispetto a un G per lo stesso lavoro di raffrescamento.",
        "Un appartamento efficiente da 90 m² può spendere meno di un monolocale inefficiente da 45 m²: l'efficienza può pesare più della dimensione.",
        "La temperatura di riferimento raccomandata è 26 °C; ogni grado sotto aumenta il costo in modo cumulativo lungo la stagione.",
    ]
    for item in conclusions:
        para = doc.add_paragraph(style="List Bullet"); para.paragraph_format.space_after = Pt(4)
        para.add_run(item)

    # footer compatto identico al PDF spagnolo consegnato (metodologia 1 riga + contatto)
    doc.add_paragraph()
    rule = doc.add_paragraph(); rule.paragraph_format.space_after = Pt(8)
    rr = rule.add_run("_" * 60); rr.font.color.rgb = d1.MID_GRAY

    foot = doc.add_paragraph(); foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = foot.add_run("Questo report è stato elaborato dal team di analisi di Papernest Italia, basato su dati pubblici "
                      "aggiornati a giugno 2026 (ARERA, ISTAT, ISPRA).")
    fr.italic = True; fr.font.size = Pt(9); fr.font.color.rgb = d1.MID_GRAY
    c2 = doc.add_paragraph(); c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c2r = c2.add_run("Per maggiori informazioni, richieste di dati dettagliati o interviste, contattare:")
    c2r.font.size = Pt(9.5); c2r.font.color.rgb = d1.MID_GRAY
    nm = doc.add_paragraph(); nm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    nmr = nm.add_run("Teresa Monaco"); nmr.bold = True; nmr.font.color.rgb = d1.NAVY
    em = doc.add_paragraph(); em.alignment = WD_ALIGN_PARAGRAPH.CENTER
    emr = em.add_run("+39 xxx · teresa.monaco@papernest.com"); emr.font.size = Pt(9.5); emr.font.color.rgb = d1.NAVY
    attr = doc.add_paragraph(); attr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ar = attr.add_run("I dati, i grafici e le conclusioni di questo report sono riutilizzabili citando papernest come fonte.")
    ar.italic = True; ar.bold = True; ar.font.size = Pt(9); ar.font.color.rgb = d1.PURPLE

    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build())
