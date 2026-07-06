from __future__ import annotations

import csv
import os
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP_DIR = HERE / ".tmp"
TMP_DIR.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(TMP_DIR / "mpl"))
os.environ.setdefault("XDG_CACHE_HOME", str(TMP_DIR / "cache"))

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


CSV_PATH = HERE / 'ANALISI DATI REPORT PR _simulazione stima bollette luglio-agosto 2026_ - Foglio1.csv'
OUT_DIR = HERE / "OUTPUT"
CHART_DIR = OUT_DIR / "charts"
PDF_PATH = OUT_DIR / "report_simulazione_bollette_luglio_agosto_2026.pdf"

MONTHS_SHORT = {
    "gen": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "mag": 5,
    "giu": 6,
    "lug": 7,
    "ago": 8,
    "set": 9,
    "ott": 10,
    "nov": 11,
    "dic": 12,
}
MONTHS_FULL = {"aprile": 4, "maggio": 5, "giugno": 6, "luglio": 7, "agosto": 8}
MONTH_NAMES = {5: "Maggio", 6: "Giugno", 7: "Luglio", 8: "Agosto"}
YEARS = [2021, 2022, 2023, 2024]


def parse_csv() -> tuple[dict[tuple[int, int], int], dict[tuple[int, int], float]]:
    rows = list(csv.reader(CSV_PATH.open(newline="", encoding="utf-8-sig")))
    consumption: dict[tuple[int, int], int] = {}
    pun: dict[tuple[int, int], float] = {}

    for row in rows[1:13]:
        for col, year in [(0, 2024), (3, 2023), (6, 2022), (9, 2021)]:
            label = row[col].strip().lower()
            value = row[col + 1].strip()
            if not label or not value:
                continue
            if "/" in label:
                month = int(label.split("/")[0])
            else:
                month = MONTHS_SHORT[label.split()[0][:3]]
            consumption[(year, month)] = int(value)

    for row in rows[16:21]:
        for col, year in [(0, 2024), (3, 2023), (6, 2022), (9, 2021)]:
            label = row[col].strip().lower()
            value = row[col + 1].strip()
            if not label or not value:
                continue
            month = MONTHS_FULL[label.split()[0]]
            pun[(year, month)] = float(value.replace(",", "."))

    return consumption, pun


def euro(value: float, decimals: int = 2) -> str:
    text = f"{value:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{text} euro"


def pct(value: float, decimals: int = 1) -> str:
    return f"{value * 100:.{decimals}f}".replace(".", ",") + "%"


def build_numbers() -> dict:
    consumption, pun = parse_csv()
    costs = {(year, month): consumption[(year, month)] * pun[(year, month)] for year in YEARS for month in [5, 6, 7, 8]}
    month_avg_cost = {month: statistics.mean(costs[(year, month)] for year in YEARS) for month in [5, 6, 7, 8]}
    month_avg_kwh = {month: statistics.mean(consumption[(year, month)] for year in YEARS) for month in [5, 6, 7, 8]}
    month_avg_pun = {month: statistics.mean(pun[(year, month)] for year in YEARS) for month in [5, 6, 7, 8]}

    may_june = statistics.mean([month_avg_cost[5], month_avg_cost[6]])
    july_august = statistics.mean([month_avg_cost[7], month_avg_cost[8]])
    bimonthly_diff = july_august - may_june
    bimonthly_pct = july_august / may_june - 1

    year_rows = []
    for year in YEARS:
        mj = statistics.mean([costs[(year, 5)], costs[(year, 6)]])
        la = statistics.mean([costs[(year, 7)], costs[(year, 8)]])
        year_rows.append(
            {
                "year": year,
                "may_june": mj,
                "july_august": la,
                "diff": la - mj,
                "pct": la / mj - 1,
            }
        )

    avg_kwh_mj = statistics.mean([month_avg_kwh[5], month_avg_kwh[6]])
    avg_kwh_la = statistics.mean([month_avg_kwh[7], month_avg_kwh[8]])
    avg_pun_mj = statistics.mean([month_avg_pun[5], month_avg_pun[6]])
    avg_pun_la = statistics.mean([month_avg_pun[7], month_avg_pun[8]])

    return {
        "costs": costs,
        "consumption": consumption,
        "pun": pun,
        "month_avg_cost": month_avg_cost,
        "month_avg_kwh": month_avg_kwh,
        "month_avg_pun": month_avg_pun,
        "may_june": may_june,
        "july_august": july_august,
        "bimonthly_diff": bimonthly_diff,
        "bimonthly_pct": bimonthly_pct,
        "year_rows": year_rows,
        "avg_kwh_mj": avg_kwh_mj,
        "avg_kwh_la": avg_kwh_la,
        "avg_pun_mj": avg_pun_mj,
        "avg_pun_la": avg_pun_la,
        "kwh_pct": avg_kwh_la / avg_kwh_mj - 1,
        "pun_pct": avg_pun_la / avg_pun_mj - 1,
    }


def render_charts(numbers: dict) -> tuple[Path, Path]:
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

    months = [5, 6, 7, 8]
    values = [numbers["month_avg_cost"][month] for month in months]
    colors_bar = ["#4E79A7", "#4E79A7", "#E15759", "#E15759"]

    fig, ax = plt.subplots(figsize=(7.2, 3.5), dpi=190)
    bars = ax.bar([MONTH_NAMES[m] for m in months], values, color=colors_bar, width=0.62)
    ax.axhline(numbers["may_june"], color="#555555", linestyle="--", linewidth=1.2, label="Media maggio-giugno")
    ax.set_ylabel("Euro/mese, sola materia energia")
    ax.set_title("La componente energia raddoppia nel cuore dell'estate", loc="left", fontweight="bold")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.8)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 1, f"{value:.2f}".replace(".", ","), ha="center", fontsize=9)
    ax.legend(frameon=False, loc="upper left")
    fig.text(0.01, 0.01, "Fonte: elaborazione papernest su dati GME/PUN e consumi medi 2021-2024 da CSV allegato.", fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    monthly_chart = CHART_DIR / "costo_materia_energia_mesi.png"
    fig.savefig(monthly_chart, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 3.5), dpi=190)
    x = [str(row["year"]) for row in numbers["year_rows"]]
    mj = [row["may_june"] for row in numbers["year_rows"]]
    la = [row["july_august"] for row in numbers["year_rows"]]
    width = 0.36
    pos = list(range(len(x)))
    ax.bar([p - width / 2 for p in pos], mj, width=width, color="#4E79A7", label="Maggio-giugno")
    ax.bar([p + width / 2 for p in pos], la, width=width, color="#E15759", label="Luglio-agosto")
    ax.set_xticks(pos, x)
    ax.set_ylabel("Euro/mese, sola materia energia")
    ax.set_title("Il salto estivo è presente in tutti gli anni analizzati", loc="left", fontweight="bold")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper left")
    for p, row in zip(pos, numbers["year_rows"]):
        ax.text(p, max(row["may_june"], row["july_august"]) + 4, f"+{pct(row['pct'], 0)}", ha="center", fontsize=9, color="#333333")
    fig.text(0.01, 0.01, "Fonte: elaborazione papernest su dati GME/PUN e consumi medi 2021-2024 da CSV allegato.", fontsize=7, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    yearly_chart = CHART_DIR / "confronto_bimestri_anni.png"
    fig.savefig(yearly_chart, bbox_inches="tight")
    plt.close(fig)

    return monthly_chart, yearly_chart


def styles():
    base = getSampleStyleSheet()
    accent = colors.HexColor("#D84E3F")
    dark = colors.HexColor("#222222")
    muted = colors.HexColor("#5E6670")
    return {
        "title": ParagraphStyle(
            "TitleCustom",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=25,
            alignment=TA_LEFT,
            textColor=dark,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=11.2,
            leading=15,
            textColor=muted,
            spaceAfter=10,
        ),
        "h1": ParagraphStyle(
            "H1Custom",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=13.4,
            leading=16,
            textColor=dark,
            spaceBefore=7,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "BodyCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=12.2,
            alignment=TA_LEFT,
            textColor=dark,
            spaceAfter=5,
        ),
        "small": ParagraphStyle(
            "SmallCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.4,
            leading=9.2,
            textColor=muted,
            spaceAfter=3,
        ),
        "note": ParagraphStyle(
            "NoteCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=10.4,
            textColor=dark,
            leftIndent=8,
            rightIndent=8,
            spaceBefore=4,
            spaceAfter=4,
        ),
        "kpi": ParagraphStyle(
            "KpiCustom",
            parent=base["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=dark,
            alignment=TA_CENTER,
        ),
        "caption": ParagraphStyle(
            "CaptionCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=8.7,
            textColor=muted,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "source": ParagraphStyle(
            "SourceCustom",
            parent=base["BodyText"],
            fontName="Helvetica",
            fontSize=6.8,
            leading=8.3,
            textColor=muted,
            spaceBefore=3,
        ),
        "accent": accent,
        "dark": dark,
        "muted": muted,
    }


def para(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text.replace("€", "&euro;"), style)


def kpi_table(numbers: dict, st: dict) -> Table:
    data = [
        [para("+102%", st["kpi"]), para("+19,91 &euro;/mese", st["kpi"]), para("+31,7% consumi", st["kpi"]), para("+56,2% PUN", st["kpi"])],
        [
            para("salto medio luglio-agosto vs maggio-giugno", st["small"]),
            para("differenza sulla sola materia energia", st["small"]),
            para("kWh medi: 190,1 vs 144,8", st["small"]),
            para("PUN medio: 0,208 vs 0,133 €/kWh", st["small"]),
        ],
    ]
    table = Table(data, colWidths=[4.1 * cm, 4.1 * cm, 4.1 * cm, 4.1 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F7FA")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#DADDE3")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E1E4E8")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def compact_data_table(numbers: dict, st: dict) -> Table:
    rows = [[para("<b>Indicatore</b>", st["small"]), para("<b>Maggio-giugno</b>", st["small"]), para("<b>Luglio-agosto</b>", st["small"]), para("<b>Variazione</b>", st["small"])]]
    rows.extend(
        [
            [
                para("Materia energia stimata", st["small"]),
                para(euro(numbers["may_june"]), st["small"]),
                para(euro(numbers["july_august"]), st["small"]),
                para("+" + euro(numbers["bimonthly_diff"]) + " / +" + pct(numbers["bimonthly_pct"]), st["small"]),
            ],
            [
                para("Consumo medio mensile", st["small"]),
                para(f"{numbers['avg_kwh_mj']:.1f}".replace(".", ",") + " kWh", st["small"]),
                para(f"{numbers['avg_kwh_la']:.1f}".replace(".", ",") + " kWh", st["small"]),
                para("+" + pct(numbers["kwh_pct"]), st["small"]),
            ],
            [
                para("PUN medio mensile", st["small"]),
                para(f"{numbers['avg_pun_mj']:.4f}".replace(".", ",") + " €/kWh", st["small"]),
                para(f"{numbers['avg_pun_la']:.4f}".replace(".", ",") + " €/kWh", st["small"]),
                para("+" + pct(numbers["pun_pct"]), st["small"]),
            ],
        ]
    )
    table = Table(rows, colWidths=[4.3 * cm, 3.8 * cm, 3.8 * cm, 4.7 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#222222")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#FAFAFA")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D6D9DE")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def build_pdf() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    numbers = build_numbers()
    monthly_chart, yearly_chart = render_charts(numbers)
    st = styles()

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=1.45 * cm,
        leftMargin=1.45 * cm,
        topMargin=1.22 * cm,
        bottomMargin=1.28 * cm,
        title="Simulazione bollette luce luglio-agosto 2026",
        author="papernest",
    )

    story = []
    story.append(para("Estate 2026, quanto peseranno davvero luglio e agosto sulla bolletta luce?", st["title"]))
    story.append(
        para(
            "Simulazione papernest su consumi medi e PUN 2021-2024: nei mesi più caldi la sola materia energia "
            "passa da 19,52 a 39,43 euro al mese. Il rincaro stimato non è l'intera bolletta, ma fotografa "
            "la componente più esposta al mercato e all'uso del condizionatore.",
            st["subtitle"],
        )
    )
    story.append(kpi_table(numbers, st))
    story.append(Spacer(1, 0.12 * cm))
    story.append(
        Table(
            [[para("<b>In rilievo</b> - Nel modello storico 2021-2024, luglio e agosto non pesano solo perché si consuma di più: pesano perché il consumo cresce mentre anche il PUN medio sale. È la sovrapposizione dei due fattori a trasformare il caldo in una voce economica visibile.", st["note"])]],
            colWidths=[16.6 * cm],
            style=[
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFF3EE")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#F2B19F")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ],
        )
    )
    story.append(para("La notizia", st["h1"]))
    story.append(
        para(
            f"Se il 2026 seguisse la traccia dei quattro anni analizzati, la componente energia della bolletta "
            f"elettrica salirebbe nel bimestre luglio-agosto a una media di {euro(numbers['july_august'])} "
            f"al mese, contro {euro(numbers['may_june'])} di maggio-giugno. La differenza è di "
            f"{euro(numbers['bimonthly_diff'])} al mese: +{pct(numbers['bimonthly_pct'])}.",
            st["body"],
        )
    )
    story.append(
        para(
            "Il dato va letto con precisione: non è una previsione dell'intero importo in fattura. Il calcolo "
            "riguarda la sola materia energia, ottenuta moltiplicando il PUN medio mensile per il consumo medio "
            "mensile in kWh. Restano fuori trasporto, gestione del contatore, oneri generali, imposte, canone e "
            "quota fissa commerciale.",
            st["body"],
        )
    )
    story.append(
        para(
            "Proprio per questo il numero è utile a un redattore: isola il pezzo di bolletta più sensibile alla "
            "stagione. Non dice quanto pagherà ogni famiglia, ma mostra perché l'estate può diventare un bimestre "
            "critico anche senza un nuovo shock energetico.",
            st["body"],
        )
    )
    story.append(Spacer(1, 0.06 * cm))
    story.append(compact_data_table(numbers, st))
    story.append(para("Nota di lettura: consumi medi domestici e PUN sono medie 2021-2024. I valori 2026 sono una simulazione storica, non una previsione di mercato.", st["source"]))

    story.append(PageBreak())
    story.append(para("Dove nasce il salto: consumi e prezzo si muovono insieme", st["h1"]))
    story.append(
        para(
            f"Il primo motore è il consumo. Nei dati allegati, maggio e giugno valgono in media "
            f"{numbers['avg_kwh_mj']:.1f} kWh al mese; luglio e agosto salgono a "
            f"{numbers['avg_kwh_la']:.1f} kWh. Tradotto: +{pct(numbers['kwh_pct'])}. "
            "È la parte più intuitiva del fenomeno: condizionatori, frigoriferi più sollecitati e permanenza "
            "domestica nei giorni di caldo aumentano la domanda elettrica.",
            st["body"],
        )
    )
    story.append(
        para(
            f"Il secondo motore è il prezzo. Il PUN medio nei quattro anni passa da "
            f"{numbers['avg_pun_mj']:.4f} €/kWh nel bimestre maggio-giugno a "
            f"{numbers['avg_pun_la']:.4f} €/kWh nel bimestre luglio-agosto: +{pct(numbers['pun_pct'])}. "
            "Il conto sale perché i kWh estivi sono di più e, storicamente, costano anche di più.",
            st["body"],
        )
    )
    story.append(
        para(
            "«Il caldo non pesa solo sui consumi: pesa sul momento in cui quei consumi incontrano il prezzo "
            "dell'energia. È lì che l'estate diventa una voce di spesa», sintetizza l'analisi.",
            st["body"],
        )
    )
    story.append(Image(str(monthly_chart), width=15.8 * cm, height=7.35 * cm))
    story.append(para("Grafico 1 - Costo medio mensile della sola materia energia, media storica 2021-2024.", st["caption"]))
    story.append(
        KeepTogether(
            [
                para("Il 2022 non è l'unico responsabile", st["h1"]),
                para(
                    "L'anno della crisi energetica amplifica la media, ma non crea da solo il fenomeno. Il salto tra "
                    "maggio-giugno e luglio-agosto compare in tutti gli anni osservati: +67,1% nel 2021, +143,5% "
                    "nel 2022, +41,7% nel 2023 e +80,1% nel 2024. Anche togliendo l'idea del caso estremo, il "
                    "segnale stagionale rimane.",
                    st["body"],
                ),
                Image(str(yearly_chart), width=15.8 * cm, height=7.35 * cm),
                para("Grafico 2 - Media mensile per bimestre e per anno. Il dato 2022 mostra lo shock, ma il pattern è ricorrente.", st["caption"]),
            ]
        )
    )

    story.append(PageBreak())
    story.append(para("Che cosa significa per le famiglie", st["h1"]))
    story.append(
        para(
            "Per una famiglia, il risultato pratico è semplice: se la parte variabile legata alla materia energia "
            "segue l'andamento storico, il bimestre luglio-agosto può raddoppiare rispetto al bimestre "
            "immediatamente precedente. Ma l'aumento finale in bolletta sarà più basso del +102%, perché la fattura "
            "contiene anche voci fisse e regolate.",
            st["body"],
        )
    )
    story.append(
        para(
            "La simulazione, quindi, non va usata per promettere una cifra identica su ogni contratto. Va usata per "
            "capire dove si concentra il rischio: nei kWh effettivamente prelevati dalla rete, nel prezzo dell'energia "
            "all'ingrosso e nell'efficienza degli apparecchi che assorbono più corrente nei mesi caldi.",
            st["body"],
        )
    )
    story.append(
        Table(
            [[para("<b>In rilievo</b> - Se il condizionatore è vecchio, la casa è poco isolata e il contratto è indicizzato, luglio e agosto diventano il punto più delicato dell'anno elettrico. La leva di risparmio non è solo spegnere: è ridurre i kWh necessari per ottenere lo stesso comfort.", st["note"])]],
            colWidths=[16.6 * cm],
            style=[
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F2F7FF")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#A7C3E8")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ],
        )
    )
    story.append(para("Metodologia e fonti", st["h1"]))
    story.append(
        para(
            "La simulazione usa i dati del CSV allegato: consumo medio mensile in kWh per gli anni 2021-2024 e "
            "PUN medio mensile per maggio, giugno, luglio e agosto degli stessi anni. Per ogni mese è stato "
            "calcolato: PUN medio in €/kWh × consumo medio in kWh. Esempio: maggio 2021 = 0,0699 €/kWh × "
            "149 kWh = 10,42 euro. Le medie mensili e bimestrali sono poi ottenute come media aritmetica dei "
            "quattro anni.",
            st["body"],
        )
    )
    story.append(
        para(
            "Fonti richiamate: GME per il Prezzo Unico Nazionale dell'energia elettrica; ARERA per la distinzione "
            "tra spesa per la materia energia e le altre voci della bolletta; Terna per il contesto di domanda "
            "elettrica e rapporti mensili sul sistema elettrico. Il rapporto mensile Terna di luglio 2025 segnala "
            "che la domanda elettrica mensile è influenzata anche dalla temperatura; questo rafforza la lettura "
            "stagionale, senza trasformarla in una previsione deterministica.",
            st["body"],
        )
    )
    story.append(
        para(
            "Disclaimer: i dati 2025 non sono stati usati nella simulazione perché non presenti nel file di input. "
            "Il report non stima il totale della bolletta e non considera contratti a prezzo fisso, autoconsumo "
            "fotovoltaico, fasce orarie, potenza impegnata, profili regionali o differenze tra fornitori.",
            st["body"],
        )
    )
    story.append(para("Nota editoriale", st["h1"]))
    story.append(
        para(
            "La verifica online mostra che molti contenuti già disponibili parlano del costo del condizionatore o "
            "di consigli per risparmiare in estate. Il taglio distintivo di questa analisi è diverso: non calcola "
            "quanto costa un singolo elettrodomestico, ma confronta il bimestre maggio-giugno con luglio-agosto "
            "incrociando consumi medi storici e PUN mensile. È un dato pronto per una notizia: il caldo pesa perché "
            "aumentano insieme quantità consumata e prezzo della materia energia.",
            st["body"],
        )
    )
    story.append(
        para(
            "Dati riutilizzabili citando papernest come fonte. Per dettagli metodologici, tabelle complete o "
            "interviste: Teresa Monaco, papernest.",
            st["body"],
        )
    )
    story.append(
        para(
            "Link fonti: GME/PUN - mercati energia elettrica; ARERA - glossario e guida alle voci di spesa in "
            "bolletta; Terna - Rapporto mensile sul sistema elettrico, luglio 2025.",
            st["source"],
        )
    )

    def footer(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#6B7280"))
        canvas.drawString(1.45 * cm, 0.72 * cm, "Report papernest - simulazione su dati storici 2021-2024")
        canvas.drawRightString(A4[0] - 1.45 * cm, 0.72 * cm, f"Pagina {document.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)

    with fitz.open(PDF_PATH) as pdf:
        if pdf.page_count > 3:
            raise RuntimeError(f"PDF troppo lungo: {pdf.page_count} pagine")
        for page in pdf:
            text = page.get_text().strip()
            if len(text) < 200:
                raise RuntimeError(f"Pagina {page.number + 1} sembra vuota o quasi vuota")
            pix = page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), alpha=False)
            pix.save(OUT_DIR / f"qa_page_{page.number + 1}.png")

    print(f"OK {PDF_PATH}")


if __name__ == "__main__":
    build_pdf()
