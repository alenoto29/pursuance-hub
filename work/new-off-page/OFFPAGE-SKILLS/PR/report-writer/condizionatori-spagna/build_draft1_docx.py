from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


BASE_DIR = Path(__file__).resolve().parent
NUMBERS_PATH = BASE_DIR / "numbers.json"
OUT_PATH = BASE_DIR / "draft1_condizionadores_espana.docx"

NAVY = RGBColor(33, 36, 48)
PURPLE = RGBColor(90, 82, 255)
LIGHT_PURPLE = "EEF0FF"
LIGHT_GRAY = "F4F5F7"
MID_GRAY = RGBColor(95, 99, 112)

NAME_ES = {
    "Monolocale": "Estudio",
    "Appartamento": "Piso",
    "Villa": "Villa",
}


def eur(value: float) -> str:
    return f"{value:.2f}".replace(".", ",") + " €"


def pct(value: float) -> str:
    return f"{value:.1f}".replace(".", ",") + "%"


def kwh(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def es_name(name: str) -> str:
    return NAME_ES.get(name, name)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text: str, bold: bool = False, color: RGBColor | None = None) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(8.5)
    if color:
        run.font.color.rgb = color
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def set_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "D9DCE3")


def style_table(table, header_fill: str = "212430") -> None:
    table.autofit = False
    set_table_borders(table)
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0
            if row_idx == 0:
                set_cell_shading(cell, header_fill)
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)
                        run.bold = True
            else:
                if row_idx % 2 == 0:
                    set_cell_shading(cell, "FAFAFC")


def add_small_caps(paragraph, text: str) -> None:
    run = paragraph.add_run(text.upper())
    run.font.size = Pt(8.5)
    run.font.color.rgb = MID_GRAY
    run.bold = True


def add_paragraph(doc: Document, text: str, bold_start: str | None = None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.12
    if bold_start and text.startswith(bold_start):
        r = p.add_run(bold_start)
        r.bold = True
        r.font.color.rgb = NAVY
        p.add_run(text[len(bold_start):])
    else:
        p.add_run(text)
    return p


def add_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(5)
    for run in p.runs:
        run.font.color.rgb = NAVY
        run.font.name = "Arial"
    return p


def add_callout(doc: Document, label: str, body: str):
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    set_table_borders(table)
    cell = table.cell(0, 0)
    set_cell_shading(cell, LIGHT_PURPLE)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(label.upper() + "  ")
    r.bold = True
    r.font.color.rgb = PURPLE
    r.font.size = Pt(9)
    b = p.add_run(body)
    b.font.size = Pt(9.5)
    b.font.color.rgb = NAVY
    doc.add_paragraph()


def configure_doc(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = NAVY
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.12

    for style_name, size in [("Heading 1", 16), ("Heading 2", 13)]:
        style = styles[style_name]
        style.font.name = "Arial"
        style.font.bold = True
        style.font.size = Pt(size)
        style.font.color.rgb = NAVY


def load_data():
    return json.loads(NUMBERS_PATH.read_text(encoding="utf-8"))


def combo_lookup(data):
    return {
        (c["dwelling"], c["class"]): c
        for c in data["combos"]
    }


def add_temperature_table(doc: Document, data) -> None:
    headers = ["Escenario", "26 °C", "25 °C", "24 °C", "23 °C", "22 °C", "21 °C", "20 °C"]
    table = doc.add_table(rows=1, cols=len(headers))
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=RGBColor(255, 255, 255))

    for combo in data["combos"]:
        row = table.add_row().cells
        label = f"{es_name(combo['dwelling'])} {combo['m2']} m² - {combo['class']}"
        set_cell_text(row[0], label)
        by_temp = {s["setpoint_c"]: s["eur_stagione"] for s in combo["sweep"]}
        for idx, temp in enumerate([26, 25, 24, 23, 22, 21, 20], start=1):
            set_cell_text(row[idx], eur(by_temp[temp]))
    style_table(table)


def add_degree_table(doc: Document, data) -> None:
    headers = ["Escenario", "Factura a 26 °C", "Coste de 1 grado", "+2 grados", "+6 grados"]
    table = doc.add_table(rows=1, cols=len(headers))
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=RGBColor(255, 255, 255))
    for row_data in data["a12_degree"]:
        row = table.add_row().cells
        label = f"{es_name(row_data['dwelling'])} - {row_data['class']}"
        checks = {c["degrees"]: c for c in row_data["check"]}
        values = [
            label,
            eur(row_data["base_eur"]),
            eur(row_data["eur_per_degree"]),
            eur(checks[2]["cumulative_eur"]),
            eur(checks[6]["cumulative_eur"]),
        ]
        for i, value in enumerate(values):
            set_cell_text(row[i], value)
    style_table(table)


def add_efficiency_table(doc: Document, data) -> None:
    headers = ["Vivienda", "Coste G", "Coste A+++", "Ahorro temporada", "Recorte", "Amortización"]
    table = doc.add_table(rows=1, cols=len(headers))
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=RGBColor(255, 255, 255))
    for row_data in data["a3_rating_impact"]:
        row = table.add_row().cells
        values = [
            f"{es_name(row_data['dwelling'])} {row_data['m2']} m²",
            eur(row_data["eur_G"]),
            eur(row_data["eur_Appp"]),
            eur(row_data["eur_saved_season"]),
            pct(row_data["pct_cut"]),
            f"{row_data['payback_years']:.1f}".replace(".", ",") + " años",
        ]
        for i, value in enumerate(values):
            set_cell_text(row[i], value)
    style_table(table)


def add_paradox_table(doc: Document, data) -> None:
    headers = ["#", "Combinación", "kWh/temp.", "€/temp.", "€/m²"]
    table = doc.add_table(rows=1, cols=len(headers))
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=RGBColor(255, 255, 255))
    for idx, row_data in enumerate(data["a5_big_house_paradox"]["ranking"], start=1):
        label = (
            row_data["label"]
            .replace("Monolocale", "Estudio")
            .replace("Appartamento", "Piso")
            .replace("45m²", "45 m²")
            .replace("90m²", "90 m²")
            .replace("140m²", "140 m²")
        )
        values = [str(idx), label, kwh(row_data["kwh"]), eur(row_data["eur"]), eur(row_data["eur_per_m2"])]
        row = table.add_row().cells
        for i, value in enumerate(values):
            set_cell_text(row[i], value)
    style_table(table)


def build_doc() -> Path:
    data = load_data()
    doc = Document()
    configure_doc(doc)

    p = doc.add_paragraph()
    add_small_caps(p, "Informe Papernest España · Aire acondicionado")

    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(3)
    r = title.add_run("Bajar el aire acondicionado de 26 a 20 grados puede añadir hasta 71 euros al verano")
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(23)
    r.font.color.rgb = NAVY

    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(14)
    sr = subtitle.add_run("Un equipo G consume un 72% más que un A+++ para el mismo frío, y la eficiencia puede pesar más que el tamaño de la vivienda.")
    sr.font.name = "Arial"
    sr.font.size = Pt(12.5)
    sr.font.color.rgb = PURPLE

    meta = doc.add_paragraph()
    meta.paragraph_format.space_after = Pt(14)
    mr = meta.add_run(
        "Informe actualizado el: 3 de junio de 2026\n"
        "Modelado técnico de Papernest con precio PVPC de referencia de 0,129 €/kWh, fuente REE/eSIOS."
    )
    mr.italic = True
    mr.font.size = Pt(9)
    mr.font.color.rgb = MID_GRAY

    add_paragraph(
        doc,
        "La reproducción total o parcial de este informe es libre, siempre que se cite la fuente con enlace a papernest.es."
    )

    add_heading(doc, "El verano convierte cada grado del aire acondicionado en una decisión de gasto")
    add_paragraph(
        doc,
        "Con la llegada del verano, el aire acondicionado vuelve a convertirse en uno de los consumos más visibles de la factura eléctrica. "
        "La pregunta no es solo cuánto cuesta encenderlo, sino cuánto cambia el recibo cuando se pide más frío: mantener la vivienda a 26 °C no tiene el mismo impacto que bajarla a 24 °C, 22 °C o 20 °C durante toda la temporada."
    )
    add_paragraph(
        doc,
        "Para cuantificarlo, Papernest ha modelizado seis escenarios de vivienda en España combinando tres tamaños habituales -estudio de 45 m², piso de 90 m² y villa de 140 m²- con dos clases de eficiencia del equipo: A+++ y G. El cálculo toma como referencia una temporada de refrigeración de 93 días, 6 horas diarias de uso, una temperatura exterior de 33 °C y un setpoint recomendado de 26 °C."
    )
    add_paragraph(
        doc,
        "El precio eléctrico usado en el modelo es de 0,129 €/kWh, vinculado al PVPC de referencia publicado por REE/eSIOS. Se trata de un precio sin IVA ni impuesto eléctrico, por lo que el objetivo no es replicar una factura doméstica completa, sino aislar el impacto energético del aire acondicionado y responder a una pregunta concreta: cuánto cuesta mantener una determinada temperatura durante el verano."
    )

    add_callout(
        doc,
        "Lectura principal",
        "En el escenario más exigente, una villa de 140 m² con un equipo G pasa de 174,40 € a 26 °C a 245,86 € si se mantiene a 20 °C: 71,46 € adicionales en una sola temporada."
    )

    add_heading(doc, "Seis escenarios para medir el coste real del frío")
    add_paragraph(
        doc,
        "El informe cruza dos variables que determinan la factura: el tamaño de la vivienda, que define la carga térmica que hay que disipar, y la eficiencia del equipo, medida mediante el SEER. La diferencia entre un A+++ y un G no cambia el calor que entra en casa, pero sí cambia cuánta electricidad hace falta para expulsarlo."
    )
    add_paragraph(
        doc,
        "El resultado es una escala de costes muy amplia. A 26 °C, un estudio con equipo A+++ se mantiene durante toda la temporada por 12,27 €, mientras que una villa con equipo G sube hasta 174,40 €. Cuando se baja el termostato grado a grado, la brecha se amplía porque cada grado adicional se multiplica por la superficie, las pérdidas de la envolvente y la eficiencia del aparato."
    )
    add_temperature_table(doc, data)

    add_heading(doc, "Cada grado de más frío cuesta hasta 11,91 euros por temporada")
    add_paragraph(
        doc,
        "Bajar un grado el aire acondicionado no tiene el mismo precio en todos los hogares. En un estudio eficiente, pasar de 26 °C a 25 °C suma solo 0,72 € a la temporada. En una villa con equipo G, el mismo gesto cuesta 11,91 €. La diferencia no procede del hábito, sino del sistema: cuanto mayor es la vivienda y peor es la eficiencia del equipo, más electricidad se necesita para sostener el mismo salto térmico."
    )
    add_paragraph(
        doc,
        "La relación es lineal dentro del modelo: cada grado por debajo de 26 °C añade el mismo coste marginal en euros para cada escenario. Por eso bajar dos grados cuesta exactamente el doble que bajar uno, y bajar seis grados multiplica por seis el impacto. Esta linealidad convierte el termostato en una herramienta de ahorro muy directa: subir el setpoint de 24 °C a 26 °C evita el mismo sobrecoste que subirlo de 22 °C a 24 °C."
    )
    add_degree_table(doc, data)

    add_heading(doc, "La clase energética recorta el consumo un 71,8% para el mismo frío")
    add_paragraph(
        doc,
        "La segunda lectura es más estructural: el gasto no depende solo de cuántos metros cuadrados se refrigeran, sino de la clase energética del equipo. Para una misma vivienda y una misma temperatura, pasar de un aparato G a uno A+++ reduce el consumo eléctrico un 71,8%. El porcentaje es idéntico en los tres tamaños porque depende del salto de eficiencia entre SEER 2,4 y SEER 8,5."
    )
    add_paragraph(
        doc,
        "En términos de bolsillo, el ahorro va de 31,18 € por temporada en un estudio a 125,16 € en una villa. En un piso de 90 m², la factura estimada baja de 96,57 € con un equipo G a 27,27 € con un A+++. Dicho de otro modo: la tecnología del aparato puede pesar más que el propio uso diario cuando el equipo se mantiene durante varios veranos."
    )
    add_efficiency_table(doc, data)
    add_paragraph(
        doc,
        "El modelo también permite mirar el retorno a medio plazo. Con un sobrecoste inicial aproximado de 250 € para un equipo A+++, la amortización estimada sería de 8 años en un estudio, 3,6 años en un piso y 2 años en una villa. Cuanto mayor es la vivienda, antes se recupera la inversión porque cada hora de uso evita más kWh."
    )

    add_heading(doc, "La paradoja: una vivienda grande eficiente puede pagar menos que una pequeña ineficiente")
    add_paragraph(
        doc,
        "El ranking de las seis combinaciones muestra una paradoja útil para entender el mercado doméstico: el tamaño no siempre manda. Un piso de 90 m² con equipo A+++ cuesta 27,27 € por temporada, menos que un estudio de 45 m² con equipo G, que sube a 43,45 €. La mitad de superficie puede terminar pagando más si el aparato convierte peor la electricidad en frío."
    )
    add_paragraph(
        doc,
        "La comparación más clara aparece entre el piso G y la villa A+++. Aunque la villa tiene 50 m² más, su coste estacional es de 49,24 €, frente a los 96,57 € del piso ineficiente. En ese cruce, la vivienda más grande paga casi la mitad. La conclusión periodística es sencilla: en aire acondicionado, la eficiencia puede ganarle al tamaño."
    )
    add_paradox_table(doc, data)

    add_heading(doc, "Como usar el aire acondicionado durante la temporada")
    add_paragraph(
        doc,
        "El punto de referencia del análisis es 26 °C, temperatura alineada con las recomendaciones de uso eficiente en refrigeración. Mantener ese umbral reduce el salto térmico frente al exterior y limita la factura sin apagar por completo el confort. Por debajo de ese nivel, cada grado adicional de frío tiene un coste acumulado durante los 93 días de temporada."
    )
    add_paragraph(
        doc,
        "Para los hogares con equipos antiguos o de baja eficiencia, el primer consejo es evitar bajadas prolongadas del termostato: pasar de 26 °C a 24 °C puede parecer un ajuste pequeño, pero en una villa G ya supone 23,82 € adicionales por verano. En viviendas eficientes, el impacto es mucho más moderado, aunque sigue existiendo: la misma bajada en una villa A+++ cuesta 6,72 €."
    )
    add_paragraph(
        doc,
        "La recomendación práctica es mantener 26 °C como temperatura de referencia, reforzar sombras y ventilación nocturna para reducir aportes solares, limpiar filtros antes de la temporada y priorizar equipos de alta eficiencia cuando haya sustitución. El ahorro no depende de una sola acción, sino de combinar un setpoint razonable con un aparato capaz de producir frío con menos electricidad."
    )

    add_heading(doc, "Conclusiones destacadas")
    conclusions = [
        "Bajar el aire acondicionado de 26 °C a 20 °C puede añadir hasta 71,46 € en una temporada en una villa con equipo G.",
        "Cada grado adicional de frío cuesta entre 0,72 € y 11,91 € por verano, según el tamaño de la vivienda y la clase energética del equipo.",
        "Un equipo A+++ reduce el consumo un 71,8% frente a un G para el mismo trabajo de refrigeracion.",
        "Un piso eficiente de 90 m² puede gastar menos que un estudio ineficiente de 45 m²: la eficiencia puede pesar más que el tamaño.",
        "La temperatura de referencia recomendada es 26 °C; cada grado por debajo aumenta el coste de forma acumulativa durante la temporada.",
    ]
    for item in conclusions:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.add_run(item)

    add_heading(doc, "Sobre Papernest")
    add_paragraph(
        doc,
        "Papernest es una solución inteligente que permite a los particulares centralizar y simplificar la gestión de sus contratos de energía y otras tarifas, como electricidad, gas o servicios relacionados. La plataforma gratuita ayuda a optimizar el presupuesto energético, elegir las mejores ofertas y proveedores, y ahorrar tiempo en los trámites administrativos."
    )
    add_paragraph(
        doc,
        "Una vez que el usuario facilita sus datos, Papernest propone las ofertas más adecuadas y se encarga del proceso: desde la suscripción hasta la cancelación con los proveedores, con seguimiento de los contratos, de manera rápida, sencilla y en línea o por teléfono."
    )

    add_heading(doc, "Metodología y fuentes", level=2)
    add_paragraph(
        doc,
        "Este primer draft ha sido elaborado a partir del archivo FoglioDeCalculo_Climatizacion_Espana_Papernest.xlsx y de su extracción numérica local numbers.json. El modelo combina carga por envolvente, aportes solares e internos, SEER del equipo, 93 días de temporada, 6 horas diarias de uso y precio PVPC de referencia de 0,129 €/kWh."
    )
    add_paragraph(
        doc,
        "Fuente principal del precio eléctrico: REE/eSIOS PVPC, https://www.esios.ree.es/es/pvpc. Las clases de eficiencia se modelizan con SEER 8,5 para A+++ y SEER 2,4 para G. Los resultados no incluyen IVA ni impuesto eléctrico."
    )

    doc.add_page_break()
    add_heading(doc, "Domande per continuare")
    questions = [
        "Vuoi mantenere il titolo sul massimo dato reale (+71,46 €) o preferisci una headline più ampia sul risparmio del 71,8%?",
        "Vuoi inserire nel secondo draft grafici a barre per costo per temperatura, risparmio A+++ vs G e ranking della paradoja casa grande?",
        "Confermi che il report deve rimanere centrato su PVPC senza IVA/impuesto eléctrico, oppure vuoi una nota più evidente sulla differenza rispetto alla bolletta finale?",
    ]
    for item in questions:
        p = doc.add_paragraph(style="List Number")
        p.add_run(item)

    add_heading(doc, "Commenti finali")
    add_paragraph(
        doc,
        "Rispondi in chat: le risposte saranno trascritte verbatim in feedback/draft1.md e usate come input dello stage 4."
    )

    # Empty trailing section helps Word avoid squeezing the appendix after dense tables.
    doc.add_section(WD_SECTION.CONTINUOUS)
    doc.save(OUT_PATH)
    return OUT_PATH


if __name__ == "__main__":
    output = build_doc()
    print(output)
