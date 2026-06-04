"""Stage 4 draft2 for condizionatori-spagna (report-visual-draft).

Reuses the draft1 builder helpers and applies Alessandro's feedback (feedback/draft1.md):
  1. "Seis escenarios" -> drop the single temperature table; embed scenario_tables.png
     (two side-by-side tables: ineficientes G | eficientes A+++, col J = €/temporada).
  2. "La clase energética 71,8%" -> no chart; prose rewritten in full journalistic style
     (efficiency data table kept).
  3. "La paradoja" -> embed class_diff.png (G vs A+++ price difference by class).

Numbers come only from numbers.json (iron rule). Run build_visuals_draft2.py first.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

import build_draft1_docx as d1

BASE_DIR = Path(__file__).resolve().parent
OUT_PATH = BASE_DIR / "draft2_condizionadores_espana.docx"
CHARTS = BASE_DIR / "charts"


def add_image(doc: Document, png: Path, width_cm: float) -> None:
    doc.add_picture(str(png), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.space_after = Pt(10)


def add_caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run(text)
    r.italic = True
    r.font.size = Pt(8.5)
    r.font.color.rgb = d1.MID_GRAY


def build_body(doc: Document, data: dict, *, final: bool = False) -> None:
    """Shared report body (title -> Metodología). `final=True` drops the
    'segundo draft' wording for the clean stage-5 deliverable."""
    p = doc.add_paragraph()
    d1.add_small_caps(p, "Informe Papernest España · Aire acondicionado")

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(3)
    r = title.add_run("Bajar el aire acondicionado de 26 a 20 grados puede añadir hasta 71 euros al verano")
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(23)
    r.font.color.rgb = d1.NAVY

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    sr = subtitle.add_run("Un equipo G consume un 72% más que un A+++ para el mismo frío, y la eficiencia puede pesar más que el tamaño de la vivienda.")
    sr.font.name = "Arial"
    sr.font.size = Pt(12.5)
    sr.font.color.rgb = d1.PURPLE

    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(14)
    mr = meta.add_run(
        "Informe actualizado el: 3 de junio de 2026\n"
        "Modelado técnico de Papernest con precio PVPC de referencia de 0,129 €/kWh, fuente REE/eSIOS."
    )
    mr.italic = True
    mr.font.size = Pt(9)
    mr.font.color.rgb = d1.MID_GRAY

    d1.add_paragraph(
        doc,
        "La reproducción total o parcial de este informe es libre, siempre que se cite la fuente con enlace a papernest.es."
    )

    d1.add_heading(doc, "El verano convierte cada grado del aire acondicionado en una decisión de gasto")
    d1.add_paragraph(
        doc,
        "Con la llegada del verano, el aire acondicionado vuelve a convertirse en uno de los consumos más visibles de la factura eléctrica. "
        "La pregunta no es solo cuánto cuesta encenderlo, sino cuánto cambia el recibo cuando se pide más frío: mantener la vivienda a 26 °C no tiene el mismo impacto que bajarla a 24 °C, 22 °C o 20 °C durante toda la temporada."
    )
    d1.add_paragraph(
        doc,
        "Para cuantificarlo, Papernest ha modelizado seis escenarios de vivienda en España combinando tres tamaños habituales -estudio de 45 m², piso de 90 m² y villa de 140 m²- con dos clases de eficiencia del equipo: A+++ y G. El cálculo toma como referencia una temporada de refrigeración de 93 días, 6 horas diarias de uso, una temperatura exterior de 33 °C y un setpoint recomendado de 26 °C."
    )
    d1.add_paragraph(
        doc,
        "El precio eléctrico usado en el modelo es de 0,129 €/kWh, vinculado al PVPC de referencia publicado por REE/eSIOS. Se trata de un precio sin IVA ni impuesto eléctrico, por lo que el objetivo no es replicar una factura doméstica completa, sino aislar el impacto energético del aire acondicionado y responder a una pregunta concreta: cuánto cuesta mantener una determinada temperatura durante el verano."
    )

    d1.add_callout(
        doc,
        "Lectura principal",
        "En el escenario más exigente, una villa de 140 m² con un equipo G pasa de 174,40 € a 26 °C a 245,86 € si se mantiene a 20 °C: 71,46 € adicionales en una sola temporada."
    )

    # --- CHANGE 1: Seis escenarios -> two side-by-side tables (image) ---
    d1.add_heading(doc, "Seis escenarios para medir el coste real del frío")
    d1.add_paragraph(
        doc,
        "El informe cruza dos variables que determinan la factura: el tamaño de la vivienda, que define la carga térmica que hay que disipar, y la eficiencia del equipo, medida mediante el SEER. La diferencia entre un A+++ y un G no cambia el calor que entra en casa, pero sí cambia cuánta electricidad hace falta para expulsarlo."
    )
    d1.add_paragraph(
        doc,
        "El resultado es una escala de costes muy amplia, que las dos tablas siguientes recorren grado a grado: a la izquierda, los equipos menos eficientes (clase G); a la derecha, los de alta eficiencia (A+++). A 26 °C, un estudio con equipo A+++ se mantiene durante toda la temporada por 12,27 €, mientras que una villa con equipo G sube hasta 174,40 €. Cuando se baja el termostato grado a grado, la brecha se amplía porque cada grado adicional se multiplica por la superficie, las pérdidas de la envolvente y la eficiencia del aparato."
    )
    add_image(doc, CHARTS / "scenario_tables.png", 17.0)
    add_caption(doc, "Coste por temporada (€) según la temperatura del aire acondicionado, por tamaño de vivienda y clase energética. Fuente: modelo Papernest, PVPC 0,129 €/kWh.")

    d1.add_heading(doc, "Cada grado de más frío cuesta hasta 11,91 euros por temporada")
    d1.add_paragraph(
        doc,
        "Bajar un grado el aire acondicionado no tiene el mismo precio en todos los hogares. En un estudio eficiente, pasar de 26 °C a 25 °C suma solo 0,72 € a la temporada. En una villa con equipo G, el mismo gesto cuesta 11,91 €. La diferencia no procede del hábito, sino del sistema: cuanto mayor es la vivienda y peor es la eficiencia del equipo, más electricidad se necesita para sostener el mismo salto térmico."
    )
    d1.add_paragraph(
        doc,
        "La relación es lineal dentro del modelo: cada grado por debajo de 26 °C añade el mismo coste marginal en euros para cada escenario. Por eso bajar dos grados cuesta exactamente el doble que bajar uno, y bajar seis grados multiplica por seis el impacto. Esta linealidad convierte el termostato en una herramienta de ahorro muy directa: subir el setpoint de 24 °C a 26 °C evita el mismo sobrecoste que subirlo de 22 °C a 24 °C."
    )
    d1.add_degree_table(doc, data)

    # --- CHANGE 2: clase energética -> no chart, full journalistic prose ---
    d1.add_heading(doc, "La clase energética recorta el consumo un 71,8% para el mismo frío")
    d1.add_paragraph(
        doc,
        "Si el tamaño de la vivienda marca el punto de partida de la factura, es la etiqueta energética del aparato la que decide hasta dónde puede bajar. Ante el mismo calor que entra por paredes y ventanas, dos equipos idénticos en todo salvo en su clase -uno A+++ y otro G- se separan de forma drástica en el recibo: para producir exactamente el mismo frío, el modelo eficiente consume un 71,8% menos de electricidad. No es una cuestión de uso ni de costumbres, sino de tecnología, y por eso el porcentaje se mantiene idéntico en el estudio, en el piso y en la villa: depende solo del salto de eficiencia entre un SEER de 2,4 y uno de 8,5."
    )
    d1.add_paragraph(
        doc,
        "Traducido a euros, la brecha se ensancha a medida que crece la casa. En un estudio de 45 m², cambiar un equipo G por uno A+++ ahorra 31,18 € por temporada; en una villa de 140 m², el mismo salto libera 125,16 €. El caso intermedio resume bien el mensaje: un piso de 90 m² pasa de pagar 96,57 € con un aparato de clase G a apenas 27,27 € con uno A+++, poco más de una cuarta parte. Cuando el equipo va a acompañar varios veranos, la conclusión es nítida: la tecnología del aparato puede pesar más en la factura que el propio hábito de uso diario."
    )
    d1.add_efficiency_table(doc, data)
    villa_co2 = next(r["co2_saved_kg"] for r in data["a3_rating_impact"] if r["dwelling"] == "Villa")
    co2_line = (
        f" El ahorro también es ambiental: con el factor de mix eléctrico español "
        f"(0,258 kgCO₂/kWh, MITECO 2025), cambiar a un A+++ evita unos "
        f"{villa_co2:.0f} kg de CO₂ por temporada en una villa."
    )
    d1.add_paragraph(
        doc,
        "El cálculo del retorno refuerza esa idea. Con un sobrecoste inicial aproximado de 250 € por el equipo A+++, la inversión se recupera en torno a 8 años en un estudio, 3,6 años en un piso y apenas 2 años en una villa. Cuanto mayor es la vivienda, antes se amortiza el cambio, porque cada hora de funcionamiento evita más kilovatios hora."
        + co2_line
    )

    # --- CHANGE 3: paradoja -> embed class-difference histogram ---
    d1.add_heading(doc, "La paradoja: una vivienda grande eficiente puede pagar menos que una pequeña ineficiente")
    d1.add_paragraph(
        doc,
        "El ranking de las seis combinaciones muestra una paradoja útil para entender el mercado doméstico: el tamaño no siempre manda. Un piso de 90 m² con equipo A+++ cuesta 27,27 € por temporada, menos que un estudio de 45 m² con equipo G, que sube a 43,45 €. La mitad de superficie puede terminar pagando más si el aparato convierte peor la electricidad en frío."
    )
    d1.add_paragraph(
        doc,
        "La comparación más clara aparece entre el piso G y la villa A+++. Aunque la villa tiene 50 m² más, su coste estacional es de 49,24 €, frente a los 96,57 € del piso ineficiente. En ese cruce, la vivienda más grande paga casi la mitad. La conclusión periodística es sencilla: en aire acondicionado, la eficiencia puede ganarle al tamaño."
    )
    d1.add_paradox_table(doc, data)
    d1.add_paragraph(
        doc,
        "El gráfico siguiente resume el peso de la clase energética en cada tipo de vivienda: para el mismo frío, la barra del equipo G siempre se dispara muy por encima de la del A+++, y la distancia entre ambas crece con la superficie."
    )
    add_image(doc, CHARTS / "class_diff.png", 14.5)
    add_caption(doc, "Coste por temporada del mismo frío con equipo G frente a A+++, por tamaño de vivienda (setpoint 26 °C). Fuente: modelo Papernest, PVPC 0,129 €/kWh.")

    d1.add_heading(doc, "Como usar el aire acondicionado durante la temporada")
    d1.add_paragraph(
        doc,
        "El punto de referencia del análisis es 26 °C, temperatura alineada con las recomendaciones de uso eficiente en refrigeración. Mantener ese umbral reduce el salto térmico frente al exterior y limita la factura sin apagar por completo el confort. Por debajo de ese nivel, cada grado adicional de frío tiene un coste acumulado durante los 93 días de temporada."
    )
    d1.add_paragraph(
        doc,
        "Para los hogares con equipos antiguos o de baja eficiencia, el primer consejo es evitar bajadas prolongadas del termostato: pasar de 26 °C a 24 °C puede parecer un ajuste pequeño, pero en una villa G ya supone 23,82 € adicionales por verano. En viviendas eficientes, el impacto es mucho más moderado, aunque sigue existiendo: la misma bajada en una villa A+++ cuesta 6,72 €."
    )
    d1.add_paragraph(
        doc,
        "La recomendación práctica es mantener 26 °C como temperatura de referencia, reforzar sombras y ventilación nocturna para reducir aportes solares, limpiar filtros antes de la temporada y priorizar equipos de alta eficiencia cuando haya sustitución. El ahorro no depende de una sola acción, sino de combinar un setpoint razonable con un aparato capaz de producir frío con menos electricidad."
    )

    d1.add_heading(doc, "Conclusiones destacadas")
    conclusions = [
        "Bajar el aire acondicionado de 26 °C a 20 °C puede añadir hasta 71,46 € en una temporada en una villa con equipo G.",
        "Cada grado adicional de frío cuesta entre 0,72 € y 11,91 € por verano, según el tamaño de la vivienda y la clase energética del equipo.",
        "Un equipo A+++ reduce el consumo un 71,8% frente a un G para el mismo trabajo de refrigeración.",
        "Un piso eficiente de 90 m² puede gastar menos que un estudio ineficiente de 45 m²: la eficiencia puede pesar más que el tamaño.",
        "La temperatura de referencia recomendada es 26 °C; cada grado por debajo aumenta el coste de forma acumulativa durante la temporada.",
    ]
    for item in conclusions:
        para = doc.add_paragraph(style="List Bullet")
        para.paragraph_format.space_after = Pt(4)
        para.add_run(item)

    d1.add_heading(doc, "Sobre Papernest")
    d1.add_paragraph(
        doc,
        "Papernest es una solución inteligente que permite a los particulares centralizar y simplificar la gestión de sus contratos de energía y otras tarifas, como electricidad, gas o servicios relacionados. La plataforma gratuita ayuda a optimizar el presupuesto energético, elegir las mejores ofertas y proveedores, y ahorrar tiempo en los trámites administrativos."
    )
    d1.add_paragraph(
        doc,
        "Una vez que el usuario facilita sus datos, Papernest propone las ofertas más adecuadas y se encarga del proceso: desde la suscripción hasta la cancelación con los proveedores, con seguimiento de los contratos, de manera rápida, sencilla y en línea o por teléfono."
    )

    d1.add_heading(doc, "Metodología y fuentes", level=2)
    intro = (
        "Este informe ha sido elaborado"
        if final
        else "Este segundo draft ha sido elaborado"
    )
    d1.add_paragraph(
        doc,
        intro + " a partir del archivo FoglioDeCalculo_Climatizacion_Espana_Papernest.xlsx y de su extracción numérica local numbers.json. Las tablas y el gráfico se generan directamente desde esos datos. El modelo combina carga por envolvente, aportes solares e internos, SEER del equipo, 93 días de temporada, 6 horas diarias de uso y precio PVPC de referencia de 0,129 €/kWh."
    )
    d1.add_paragraph(
        doc,
        "Fuente principal del precio eléctrico: REE/eSIOS PVPC, https://www.esios.ree.es/es/pvpc. Las clases de eficiencia se modelizan con SEER 8,5 para A+++ y SEER 2,4 para G. Los resultados no incluyen IVA ni impuesto eléctrico."
    )


def build_doc() -> Path:
    data = d1.load_data()
    doc = Document()
    d1.configure_doc(doc)
    build_body(doc, data, final=False)

    doc.add_page_break()
    d1.add_heading(doc, "Domande per continuare")
    questions = [
        "Titolo: tenuto sul dato massimo reale (+71,46 €). Lo confermi o passi a una headline sul risparmio del 71,8%?",
        "Le due tabelle affiancate (G a sinistra, A+++ a destra, valori = €/temporada) sostituiscono la tabella unica: ti tornano colonne e formato, o vuoi aggiungere la riga 'diferencia G−A+++'?",
        "L'istogramma G vs A+++ è nella sezione paradoja come richiesto. Lo vuoi anche nella sezione 'clase energética' o lo lasciamo solo lì?",
        "La sezione 'clase energética' è ora solo testo giornalistico + tabella dati: confermi il taglio o vuoi più enfasi sul payback (CO₂, costo a 12 anni)?",
    ]
    for item in questions:
        para = doc.add_paragraph(style="List Number")
        para.add_run(item)

    d1.add_heading(doc, "Commenti finali")
    d1.add_paragraph(
        doc,
        "Rispondi in chat: le risposte saranno trascritte verbatim in feedback/draft2.md e usate come input dello stage 5 (report-final-draft, che rimuove questa appendice)."
    )

    doc.add_section(WD_SECTION.CONTINUOUS)
    doc.save(OUT_PATH)
    return OUT_PATH


if __name__ == "__main__":
    print(build_doc())
