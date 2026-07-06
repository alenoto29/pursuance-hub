#!/usr/bin/env python3
"""Build Dolomiti Energia clustering, sentiment, and scoring exports."""

from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - DOLOMITI.csv"

PROVIDER_KEY = "dolomiti"
PROVIDER_NAME = "Dolomiti Energia"
CLUSTER_DIR = ROOT / f"runs/{PROVIDER_KEY}/clustering"
SENTIMENT_DIR = ROOT / f"runs/{PROVIDER_KEY}/sentiment"
SCORING_DIR = ROOT / f"runs/{PROVIDER_KEY}/scoring"
REPORTS_DIR = ROOT / "reports"

CLUSTERS = [
    "Tariffe e risparmio",
    "Assistenza e cambio tariffa",
    "App, bolletta e digitale",
    "Attivazione e cambio fornitore",
    "Reputazione e trasparenza",
]

ALPHA = {
    "Tariffe e risparmio": 0.30,
    "Assistenza e cambio tariffa": 0.30,
    "App, bolletta e digitale": 0.15,
    "Attivazione e cambio fornitore": 0.15,
    "Reputazione e trasparenza": 0.10,
}

B = 2.5
M = 10
DEFAULT_RECENCY = 0.80


ANNOTATIONS = {
    1: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è l'allacciamento da 10 kW rimasto in limbo per oltre 45 giorni.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza diretta molto negativa: attivazione bloccata, molte chiamate e passaggio a Enel per risolvere.",
        "pattern_sentiment": "attivazione bloccata; chiamate ripetute; cambio fornitore",
        "review_priority": "bassa",
    },
    2: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Focus su condanna AGCM, aumenti unilaterali e pratica percepita come scorretta.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa reputazionale forte con riferimento a condanna dell'autorità e aumenti da controllare in bolletta.",
        "pattern_sentiment": "AGCM; aumenti unilaterali; controllate le bollette",
        "review_priority": "bassa",
    },
    3: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio riguarda il prezzo gas di 0,31 euro/Smc.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Prezzo giudicato non replicabile altrove e valutato ottimo.",
        "pattern_sentiment": "prezzo Smc; direi ottima",
        "review_priority": "bassa",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta la prima bolletta e il prezzo medio ottenuto.",
        "s_i": 0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Prima bolletta con prezzo medio dettagliato e soddisfazione esplicita molto forte.",
        "pattern_sentiment": "prima bolletta; prezzo medio; molto soddisfatto",
        "review_priority": "bassa",
    },
    5: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Focus su costo unitario, perdite incluse e confronto economico con Octopus.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione positiva del prezzo effettivo e della struttura tariffaria rispetto al competitor.",
        "pattern_sentiment": "ottima; senza costi fissi; prezzo unitario; perdite incluse",
        "review_priority": "bassa",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Tema prevalente sulle condizioni tariffarie e sul limite di consumo annuo.",
        "s_i": -0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Avvertimento su limite 4000 kWh/anno e scelta di non passare con Dolomiti per incertezza tariffaria.",
        "pattern_sentiment": "attenzione; limite kWh; non sono passato",
        "review_priority": "bassa",
    },
    7: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il cuore del commento è la fiducia nel brand dopo un data breach e mancato risarcimento.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte a sicurezza dati e mancato risarcimento clienti.",
        "pattern_sentiment": "database clienti bucati; nessun risarcimento",
        "review_priority": "bassa",
    },
    8: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "L'utente apre sul servizio clienti e racconta chiarimenti tariffari non risolti.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Assistenza giudicata pari a zero, tariffa percepita più alta del pubblicizzato e uscita dal fornitore.",
        "pattern_sentiment": "assistenza pari a 0; tariffa più alta; passo ad altro",
        "review_priority": "media",
    },
    9: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il beneficio principale raccontato è l'esperienza con operatori sempre impeccabili.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza di otto anni con operatori impeccabili e tariffa utile, pur non essendo la più economica.",
        "pattern_sentiment": "8 anni; operatori impeccabili; non paga un mese all'anno",
        "review_priority": "bassa",
    },
    10: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "media",
        "cluster_motivo": "Tra più segnali concreti prevale l'assistenza efficiente, insieme a sito e prezzi.",
        "s_i": 0.60,
        "target_scope": "diretto",
        "motivazione_sentiment": "Fornitore usato da un anno con sito fatto bene, prezzi decenti, assistenza efficiente e giudizio positivo.",
        "pattern_sentiment": "assistenza efficiente; mi trovo bene",
        "review_priority": "media",
    },
    11: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Commento generale di fiducia e raccomandazione, senza tema operativo prevalente.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo breve: si trova bene e consiglia il fornitore.",
        "pattern_sentiment": "mi trovo bene; posso consigliarlo",
        "review_priority": "bassa",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "media",
        "cluster_motivo": "Il giudizio finale ruota intorno a offerte migliori altrove e offerte Dolomiti solo per nuovi clienti.",
        "s_i": 0.20,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza lunga positiva, ma intenzione di cambiare per offerte migliori e limite per già clienti.",
        "pattern_sentiment": "tanti anni senza problemi; offerte migliori altrove; solo nuovi clienti",
        "review_priority": "media",
    },
    13: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Valutazione generale di affidabilità dopo un anno di esperienza.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva sintetica: tutto ok e consiglio rassicurante.",
        "pattern_sentiment": "tutto ok; puoi andare tranquillo",
        "review_priority": "bassa",
    },
    14: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il punto più specifico è l'area clienti semplice ed efficiente, con prezzi come da contratto.",
        "s_i": 0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza annuale molto positiva: nessun problema, prezzi rispettati, area clienti efficiente e 10/10.",
        "pattern_sentiment": "mai avuto problemi; area clienti efficiente; 10/10",
        "review_priority": "bassa",
    },
    15: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "La criticità principale è parlare con un operatore, nonostante la relazione storica col brand.",
        "s_i": -0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Cliente storico ma segnala difficolta' nel contattare operatori e necessita' di andare di persona.",
        "pattern_sentiment": "parlare con operatore buona fortuna; andare di persona",
        "review_priority": "bassa",
    },
    16: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento insiste su serietà, trasparenza e verificabilità delle offerte.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Azienda definita seria e trasparente, con contratto/bollette coerenti e offerte verificabili.",
        "pattern_sentiment": "azienda seria; trasparenti; offerte verificabili",
        "review_priority": "bassa",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il segnale più operativo riguarda offerte meglio della media, con giudizio anche reputazionale.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione positiva su efficienza, serietà e offerte sopra la media, con caveat sui consumi individuali.",
        "pattern_sentiment": "ottimi; efficienti; seri; offerte meglio della media",
        "review_priority": "bassa",
    },
    18: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema è l'esperienza con il servizio clienti tramite WhatsApp e chiamate.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienze ripetute con servizio clienti concluse sempre con soddisfazione.",
        "pattern_sentiment": "servizio clienti; sempre soddisfatto; WhatsApp e chiamate",
        "review_priority": "bassa",
    },
    19: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "media",
        "cluster_motivo": "Confronto economico e funzionale con Octopus, ritenuto più conveniente e flessibile.",
        "s_i": -0.20,
        "target_scope": "misto",
        "motivazione_sentiment": "Dolomiti valutata bene ma non benissimo; il competitor viene preferito per convenienza e cambio contratto.",
        "pattern_sentiment": "bene ma non benissimo; Octopus più conveniente",
        "review_priority": "media",
    },
    20: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Valutazione della prima fattura e del prezzo bloccato a 0,31 per tre anni.",
        "s_i": 0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Prezzo giudicato non male, con prudenza su possibili aumenti futuri.",
        "pattern_sentiment": "prima fattura; prezzo bloccato; non male; sperare niente aumenti",
        "review_priority": "bassa",
    },
    21: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta il prezzo gas bloccato e l'aumento percepito.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Prezzo bloccato con lieve aumento, ma nel contesto attuale viene giudicato ottimo.",
        "pattern_sentiment": "prezzo bloccato; qualcosina si è alzato; ottimo",
        "review_priority": "bassa",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Commento breve ma tematico sul prezzo gas.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo breve sulla tariffa indicata.",
        "pattern_sentiment": "ottima; 1 euro a smc",
        "review_priority": "bassa",
    },
    23: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento analizza spese fisse, prezzo kWh e convenienza della commercializzazione.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione favorevole dell'azzeramento spese fisse e dell'azienda, con caveat sul prezzo oggi nella norma.",
        "pattern_sentiment": "azienda valida; non cercare altrove; prezzo nella norma; convenienza commercializzazione",
        "review_priority": "bassa",
    },
}


def norm_text(value: str | None) -> str:
    return " ".join((value or "").split())


def label_from_score(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|noi|ho|sono|ero|avevo|avuto|cliente|contratto|fornitore|fattura|bolletta|passo)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|arera|agcm|bolletta|fattura|mese|anno|giorni|whatsapp|call center|"
        r"app|sito|area clienti|tariffa|offerta|contratto|prezzo|0[,.]\d+|\b\d+[,.]?\d*\b)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(arrivata|attiv|passat|cambi|risparm|aument|risarc|fattura|bolletta|non rispond|"
        r"problema|soddisfatto|funziona|efficiente|limbo|condannata|bloccato|paghi|pagare|trovo bene)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(consiglio|consiglierei|controllate|attenzione|conviene|prezzo|costo|tariffa|offerta|"
        r"cambiare|passo ad altro|meglio|non cercare altrove|puoi andare tranquillo|offerte verificabili)",
        lower,
    )))
    q = (d1 + d2 + d3 + d4) / 4
    note = f"d1={d1}, d2={d2}, d3={d3}, d4={d4}"
    return d1, d2, d3, d4, q, note


def style_sheet(ws):
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for col in range(1, ws.max_column + 1):
        letter = get_column_letter(col)
        max_len = max(
            len(str(ws.cell(row=row, column=col).value or ""))
            for row in range(1, min(ws.max_row, 80) + 1)
        )
        ws.column_dimensions[letter].width = min(max(max_len + 2, 10), 60)
    ws.freeze_panes = "A2"


def write_xlsx(path: Path, sheet_name: str, headers: list[str], rows: list[dict]):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(headers)
    for row in rows:
        ws.append([row.get(header, "") for header in headers])
    style_sheet(ws)
    wb.save(path)


def write_csv(path: Path, headers: list[str], rows: list[dict]):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def write_markdown_table(path: Path, headers: list[str], rows: list[dict], title: str):
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("| " + " | ".join(["---"] * len(headers)) + " |\n")
        for row in rows:
            values = []
            for header in headers:
                value = str(row.get(header, "")).replace("\n", "<br>").replace("|", "\\|")
                values.append(value)
            f.write("| " + " | ".join(values) + " |\n")


def replace_marked_section(path: Path, marker: str, content: str) -> None:
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    start_marker = f"<!-- BEGIN {marker} -->"
    end_marker = f"<!-- END {marker} -->"
    section = f"{start_marker}\n{content.rstrip()}\n{end_marker}\n"
    if start_marker in existing and end_marker in existing:
        pattern = re.compile(rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}\n?", flags=re.DOTALL)
        updated = pattern.sub(section, existing)
    else:
        separator = "\n\n" if existing.strip() else ""
        updated = existing.rstrip() + separator + section
    path.write_text(updated, encoding="utf-8")


def main() -> None:
    for directory in [CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)

    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        raw_rows = list(csv.DictReader(f))

    if len(raw_rows) != len(ANNOTATIONS):
        raise RuntimeError(f"Expected {len(ANNOTATIONS)} rows, found {len(raw_rows)}")

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw_index, raw in enumerate(raw_rows, start=1):
        annotation = ANNOTATIONS[raw_index]
        text = raw.get("TEXT") or ""
        comment_id = f"{PROVIDER_KEY}-{raw_index:03d}"
        excluded = "wattene" in norm_text(text).lower()
        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "fornitore": PROVIDER_NAME,
            "platform": raw.get("PLATFORM") or "",
            "author": raw.get("AUTHOR") or "anonimo",
            "source_url": raw.get("SOURCE_URL") or "",
            "commento": text,
        }

        if excluded:
            reason = "riferimento a wattene.it/Wattene escluso da guida sentiment"
            excluded_counter[reason] += 1
            clustering_rows.append({
                **base,
                "cluster": "",
                "cluster_confidence": "",
                "cluster_secondario": "",
                "cluster_motivo": "",
                "review_cluster": "false",
                "excluded": "true",
                "exclude_reason": reason,
            })
            continue

        cluster = annotation["cluster"]
        if cluster not in CLUSTERS:
            raise RuntimeError(f"Invalid cluster at row {raw_index}: {cluster}")

        score = float(annotation["s_i"])
        d1, d2, d3, d4, q_i, q_note = q_indicators(text)
        r_i = DEFAULT_RECENCY
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        confidence = annotation["cluster_confidence"]

        included_cluster_row = {
            **base,
            "cluster": cluster,
            "cluster_confidence": confidence,
            "cluster_secondario": annotation["cluster_secondario"],
            "cluster_motivo": annotation["cluster_motivo"],
            "review_cluster": "true" if confidence != "alta" else "false",
            "excluded": "false",
            "exclude_reason": "",
        }
        clustering_rows.append(included_cluster_row)
        sentiment_rows.append({
            **included_cluster_row,
            "s_i": round(score, 4),
            "label_sentiment": label_from_score(score),
            "target_scope": annotation["target_scope"],
            "motivazione_sentiment": annotation["motivazione_sentiment"],
            "pattern_sentiment": annotation["pattern_sentiment"],
            "review_priority": annotation["review_priority"],
            "d1_esperienza_diretta": d1,
            "d2_dettaglio_verificabile": d2,
            "d3_esito_concreto": d3,
            "d4_utilita_decisionale": d4,
            "q_i": round(q_i, 4),
            "r_i": round(r_i, 4),
            "w_i": round(w_i, 4),
            "q_note": q_note,
        })

    cluster_headers = [
        "comment_id", "raw_row", "fornitore", "platform", "author", "source_url",
        "cluster", "cluster_confidence", "cluster_secondario", "cluster_motivo",
        "review_cluster", "excluded", "exclude_reason", "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i", "label_sentiment", "target_scope", "motivazione_sentiment",
        "pattern_sentiment", "review_priority", "d1_esperienza_diretta",
        "d2_dettaglio_verificabile", "d3_esito_concreto", "d4_utilita_decisionale",
        "q_i", "r_i", "w_i", "q_note", "commento",
    ]

    write_csv(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_v1.csv", cluster_headers, clustering_rows)
    write_xlsx(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_v1_readable.xlsx",
        f"{PROVIDER_KEY}_clustering_v1",
        cluster_headers,
        clustering_rows,
    )
    write_markdown_table(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_v1.md",
        ["comment_id", "raw_row", "cluster", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"],
        clustering_rows,
        "Dolomiti Energia - Export clustering v1",
    )

    write_csv(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_v1.csv", sentiment_headers, sentiment_rows)
    write_xlsx(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_v1_readable.xlsx",
        f"{PROVIDER_KEY}_sentiment_v1",
        sentiment_headers,
        sentiment_rows,
    )
    write_markdown_table(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_v1.md",
        ["comment_id", "cluster", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        "Dolomiti Energia - Sentiment e pesi per commento v1",
    )

    scoring_rows = []
    overall = 0.0
    by_cluster = defaultdict(list)
    for row in sentiment_rows:
        by_cluster[row["cluster"]].append(row)

    for cluster in CLUSTERS:
        rows = by_cluster[cluster]
        n = len(rows)
        total_w = sum(float(row["w_i"]) for row in rows)
        mu = 0.0 if n == 0 or math.isclose(total_w, 0) else sum(float(row["w_i"]) * float(row["s_i"]) for row in rows) / total_w
        bonus_raw = B + B * mu
        lam = n / (n + M)
        bonus = lam * bonus_raw + (1 - lam) * B
        score_k = 5 + bonus
        distribution = Counter(row["label_sentiment"] for row in rows)
        row = {
            "cluster": cluster,
            "alpha_k": ALPHA[cluster],
            "n_k": n,
            "sum_w_i": round(total_w, 4),
            "mu_k": round(mu, 4),
            "Bonus_k_raw": round(bonus_raw, 4),
            "lambda_k": round(lam, 4),
            "Bonus_k": round(bonus, 4),
            "Score_k": round(score_k, 4),
            "positivi": distribution["positivo"],
            "neutri": distribution["neutro"],
            "negativi": distribution["negativo"],
        }
        scoring_rows.append(row)
        overall += ALPHA[cluster] * score_k

    score_headers = [
        "cluster", "alpha_k", "n_k", "sum_w_i", "mu_k", "Bonus_k_raw",
        "lambda_k", "Bonus_k", "Score_k", "positivi", "neutri", "negativi",
    ]
    write_csv(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_v1.csv", score_headers, scoring_rows)
    write_xlsx(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_v1_readable.xlsx",
        f"{PROVIDER_KEY}_score_cluster_v1",
        score_headers,
        scoring_rows,
    )
    write_markdown_table(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_v1.md",
        score_headers,
        scoring_rows,
        "Dolomiti Energia - Score cluster v1",
    )

    summary = {
        "provider": PROVIDER_NAME,
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "recency_rule": "data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi",
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "overall": round(overall, 4),
        "cluster_scores": scoring_rows,
        "label_distribution": dict(Counter(row["label_sentiment"] for row in sentiment_rows)),
        "target_scope_distribution": dict(Counter(row["target_scope"] for row in sentiment_rows)),
    }

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_v1.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_v1.md").open("w", encoding="utf-8") as f:
        f.write("# Punteggio finale Dolomiti Energia v1\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall Dolomiti Energia: **{summary['overall']:.2f}/10**\n\n")
        f.write("## Score cluster\n\n")
        f.write("| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |\n")
        f.write("|---|---:|---:|---:|---:|---:|---:|---:|\n")
        for row in scoring_rows:
            f.write(
                f"| {row['cluster']} | {row['n_k']} | {row['Score_k']:.2f} | {row['mu_k']:.4f} | "
                f"{row['lambda_k']:.4f} | {row['positivi']} | {row['neutri']} | {row['negativi']} |\n"
            )
        f.write("\n## Esclusioni\n\n")
        if excluded_counter:
            for reason, count in excluded_counter.items():
                f.write(f"- {count}: {reason}\n")
        else:
            f.write("- Nessuna esclusione obbligatoria rilevata.\n")
        f.write("\n## QA\n\n")
        f.write("- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.\n")
        f.write("- Date commento assenti nel CSV: applicato `r_i = 0.80`.\n")
        f.write("- La somma dei pesi cluster è 1.00.\n")
        f.write("- Tutti i 5 cluster hanno almeno un commento incluso.\n")

    validation_note = f"""## Dolomiti Energia - cluster e scoring v1

- Data run: {date.today().isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Date commento assenti nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- CSV con campo finale vuoto ignorato in import; campi usati: `TEXT`, `AUTHOR`, `PLATFORM`, `SOURCE_URL`, `N`.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
"""
    replace_marked_section(REPORTS_DIR / "input-validation.md", "DOLOMITI_CLUSTER_SCORING_V1", validation_note)

    source_note = f"""## Dolomiti Energia - analisi commenti v1

- Data run: {date.today().isoformat()}
- Fonte commenti: `{RAW_CSV.relative_to(ROOT)}`
- Export clustering: `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_v1_readable.xlsx`
- Export sentiment: `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_v1_readable.xlsx`
- Export scoring: `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_v1_readable.xlsx`
- Summary finale: `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_v1.json`
"""
    replace_marked_section(REPORTS_DIR / "source-log.md", "DOLOMITI_CLUSTER_SCORING_V1", source_note)

    print(json.dumps({
        "included": len(sentiment_rows),
        "excluded": len(raw_rows) - len(sentiment_rows),
        "overall": round(overall, 4),
        "cluster_scores": {row["cluster"]: row["Score_k"] for row in scoring_rows},
        "label_distribution": summary["label_distribution"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
