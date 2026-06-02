"""Build draft1.docx for guerra-prezzi-cinque-anni.

Numbers are read from the upstream deterministic compute output:
papers-references/guerra-prezzi-cinque-anni/numbers_guerra.json.
No structural-break or synthetic-control result is filled here: those analyses
remain explicitly flagged as [DA CALCOLARE].
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REPORT_WRITER = HERE.parent
TOOLS = REPORT_WRITER / "tools"
NUMBERS_PATH = ROOT / "work" / "new-off-page" / "papers-references" / "guerra-prezzi-cinque-anni" / "numbers_guerra.json"

sys.path.insert(0, str(TOOLS))
from docx_writer import build_report  # noqa: E402


N = json.loads(NUMBERS_PATH.read_text(encoding="utf-8"))
S = {int(year): data for year, data in N["annual_series"].items()}
G = N["guerra_tax_summary"]
C = N["constants"]
P = N["peak_analysis"]
Q = N["pun_quarterly_2022"]
M = N["monthly_peaks"]
F = N["flags"]


def eur0(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".")


def eur2(value: float) -> str:
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def dec1(value: float) -> str:
    return f"{value:.1f}".replace(".", ",")


def dec2(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def yoy(year: int, field: str) -> str:
    return f"{S[year][field]:+.1f}%".replace(".", ",")


def pun(year: int) -> str:
    return dec1(S[year]["pun_eur_mwh"])


def psv(year: int) -> str:
    return dec1(S[year]["psv_eur_mwh"])


title = (
    f"Il conto della guerra-energia: +{eur0(G['cumulative_2021_2024_famiglia_eur'])} euro "
    "a famiglia"
)

subtitle = (
    f"Dal 2021 al 2024 la famiglia tipo ha pagato {eur2(G['cumulative_2021_2024_nazionale_mld_eur'])} "
    "miliardi di euro in più rispetto al 2019. Il picco è il 2022: "
    f"+{eur0(G['by_year']['2022']['famiglia_eur'])} euro a famiglia in un anno."
)

model = {
    "title": title,
    "subtitle": subtitle,
    "meta": {
        "data": "2026-06-02",
        "fonti": "GME · ARERA · ISTAT",
        "tipo": "Draft 1 report papernest",
    },
    "sections": [
        {
            "heading": "I numeri chiave",
            "level": 1,
            "bullets": [
                f"La guerra-tax cumulata 2021-2024 vale +{eur0(G['cumulative_2021_2024_famiglia_eur'])} euro "
                f"per famiglia tipo e {eur2(G['cumulative_2021_2024_nazionale_mld_eur'])} miliardi di euro "
                "su scala nazionale.",
                f"Il 2022 da solo pesa +{eur0(G['by_year']['2022']['famiglia_eur'])} euro/famiglia e "
                f"{eur2(G['by_year']['2022']['nazionale_mld_eur'])} miliardi: è l'anno che concentra il costo "
                "della crisi.",
                f"Il PUN medio passa da {pun(2019)} euro/MWh nel 2019 a {pun(2022)} euro/MWh nel 2022, poi "
                f"scende a {pun(2024)} euro/MWh nel 2024: rientra dal picco, ma resta oltre il doppio del baseline.",
                f"Il PSV è ancora più volatile: {psv(2019)} euro/MWh nel 2019, {psv(2022)} nel 2022, "
                f"{psv(2024)} nel 2024.",
                "La quota PUN nella bolletta cambia regime: 21% nel 2019, 61% nel 2022, 36% nel 2024.",
                f"Il trimestre più estremo è Q3 2022: PUN medio {dec1(Q['Q3'])} euro/MWh e bolletta "
                f"annualizzata da {eur0(P['bill_annualized_peak_eur'])} euro.",
                f"Il mese di picco è {M['PUN']['peak_month']}: PUN medio circa "
                f"{eur0(M['PUN']['peak_value_eur_mwh'])} euro/MWh.",
            ],
        },
        {
            "heading": "Il mercato non è tornato al 2019",
            "level": 1,
            "paragraphs": [
                "La storia non è una fiammata seguita da normalizzazione. Nel 2019 il PUN medio era "
                f"{pun(2019)} euro/MWh. Nel 2024, dopo il rientro dal picco, era ancora "
                f"{pun(2024)} euro/MWh: +107% rispetto al baseline pre-crisi.",
                "Il 2020 non è il confronto corretto: è un anno depresso dal COVID. Il 2019 funziona meglio "
                "come anno normale, prima del gas crunch, dell'invasione russa e del sabotaggio Nord Stream.",
                "Il punto editoriale è semplice: la bolletta elettrica italiana non ha solo subito uno shock; "
                "ha perso una parte della protezione che aveva dalle oscillazioni del mercato all'ingrosso.",
            ],
        },
        {
            "heading": "Analisi #1: event study descrittivo",
            "level": 1,
            "paragraphs": [
                "In assenza del CAR giornaliero, il primo draft usa un event study descrittivo sulle variazioni "
                "annuali già calcolate. Il 2021 apre la crisi: PUN "
                f"{yoy(2021, 'pun_yoy_pct')} e PSV {yoy(2021, 'psv_yoy_pct')}. Il 2022 porta il secondo salto: "
                f"PUN {yoy(2022, 'pun_yoy_pct')} e PSV {yoy(2022, 'psv_yoy_pct')}.",
                f"Il rientro arriva nel 2023, con PUN {yoy(2023, 'pun_yoy_pct')} e PSV "
                f"{yoy(2023, 'psv_yoy_pct')}, ma non riporta il mercato al livello di partenza. Nel 2024 il "
                f"PUN resta {dec2(S[2024]['pun_vs_2019x'])}x il 2019 e il PSV "
                f"{dec2(S[2024]['psv_vs_2019x'])}x il 2019.",
                "Questa lettura non sostituisce l'event study formale su finestre 7/14/30 giorni. Serve come "
                "spina narrativa del draft: individua il salto, il picco e il nuovo floor.",
            ],
        },
        {
            "heading": "Analisi #8: la guerra-tax anno per anno",
            "level": 1,
            "paragraphs": [
                "La guerra-tax è il costo incrementale della famiglia tipo rispetto alla bolletta 2019. Il "
                f"modello usa cliente tipo ARERA da {eur0(C['household_kwh_year'])} kWh/anno, baseline PUN "
                f"{dec1(C['baseline_pun_eur_mwh'])} euro/MWh e componenti fisse "
                f"{eur0(C['fixed_components_eur_mwh'])} euro/MWh.",
                f"Il conto è: 2021 +{eur0(G['by_year']['2021']['famiglia_eur'])} euro/famiglia, 2022 "
                f"+{eur0(G['by_year']['2022']['famiglia_eur'])}, 2023 "
                f"+{eur0(G['by_year']['2023']['famiglia_eur'])}, 2024 "
                f"+{eur0(G['by_year']['2024']['famiglia_eur'])}. Totale: "
                f"+{eur0(G['cumulative_2021_2024_famiglia_eur'])} euro.",
                f"Su {dec1(C['households_it_millions'])} milioni di famiglie italiane, il costo nazionale "
                f"cumulato è {eur2(G['cumulative_2021_2024_nazionale_mld_eur'])} miliardi. Il numero è il "
                "lede del report perché traduce il PUN in portafoglio familiare.",
            ],
        },
        {
            "heading": "Analisi #4: il break strutturale resta da calcolare",
            "level": 1,
            "paragraphs": [
                "Il draft può sostenere che il livello 2024 resta sopra il 2019, ma non deve fingere un test "
                "formale. Il break Bai-Perron non è ancora stato calcolato.",
                F["structural_break"],
                "Finché manca questo passaggio, la formulazione corretta è: i dati annuali sono coerenti con "
                "un cambio di regime; la data precisa e la significatività del break restano da stimare.",
            ],
        },
        {
            "heading": "Analisi #9: il counterfactual non ha ancora un numero",
            "level": 1,
            "paragraphs": [
                "La domanda più forte per la stampa è anche quella più rischiosa: quanto avrebbe pagato la "
                "famiglia italiana senza la sequenza dei sette shock? Questo numero non è nel draft.",
                F["synthetic_control"],
                "Senza donor pool e API ENTSO-E, il report deve fermarsi al costo osservato rispetto al 2019. "
                "Non va inserito un no-war path numerico, né un totale evitato, finché il synthetic control non "
                "è stato calcolato.",
            ],
        },
        {
            "heading": "Perché conta",
            "level": 1,
            "paragraphs": [
                "Nel 2019 la componente energia era una quota minoritaria della bolletta. Nel 2022 è diventata "
                "la voce dominante. Anche nel 2024, dopo il rientro, la famiglia tipo resta più esposta al "
                "rischio wholesale di quanto lo fosse prima della crisi.",
                "Questo cambia il modo in cui leggere ogni nuovo shock geopolitico. Non è solo una domanda sul "
                "prezzo del gas o sul PUN del mese: è una domanda sulla stabilità della spesa domestica.",
                "Il messaggio per un editor è netto: la crisi energetica non ha lasciato solo un picco nei "
                "grafici, ma un conto misurabile nelle bollette e una struttura più fragile davanti al prossimo "
                "shock.",
            ],
        },
        {
            "heading": "Riuso dei dati e contatti",
            "level": 1,
            "paragraphs": [
                "I dati e le stime di questo report sono riutilizzabili citando papernest come fonte. Per "
                "richieste, dettagli metodologici o interviste, contattare Teresa Monaco (papernest).",
            ],
        },
    ],
    "methodology": (
        f"Numeri da {NUMBERS_PATH.name}, output deterministico di compute_guerra.py. Fonti: GME per PUN/PSV "
        "annuali e picchi, ARERA per struttura tariffaria e cliente tipo, ISTAT per numero famiglie. "
        f"Formula guerra-tax: [(PUN_t + {eur0(C['fixed_components_eur_mwh'])}) / 1000 x "
        f"{eur0(C['household_kwh_year'])}] - bolletta baseline 2019 "
        f"({eur0(C['bill_baseline_2019_eur'])} euro). #4 e #9 non sono calcolati in questo draft: "
        "restano flaggati per evitare numeri non tracciabili."
    ),
    "appendix": {
        "questions": [
            "Headline: preferisci il taglio +1.231 euro/famiglia o 32,38 miliardi per l'Italia?",
            "Manteniamo il termine 'guerra-tax' nel titolo/sezioni, o lo rendiamo più neutro come 'extra-costo energia'?",
            "Per #4: posso procedere nel prossimo stage con serie GME giornaliera + ruptures per stimare il break strutturale?",
            "Per #9: hai un token ENTSO-E da usare per il synthetic control, oppure lasciamo il counterfactual come gap metodologico dichiarato?",
            "Per #1: vuoi tenere l'event study descrittivo annuale in draft1 o calcolare anche CAR/t-test giornalieri prima del draft visuale?",
        ],
        "comments_prompt": (
            "Rispondi in chat: trascrivo verbatim in feedback/draft1.md e passo allo stage 4. "
            "I punti [DA CALCOLARE] non verranno riempiti senza tool/dati deterministici."
        ),
    },
}


out = build_report(model, HERE / "draft1.docx")
print(f"OK -> {out}")
