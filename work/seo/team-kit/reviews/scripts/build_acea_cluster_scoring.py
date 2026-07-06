#!/usr/bin/env python3
"""Build ACEA clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - ACEA.csv"

CLUSTER_DIR = ROOT / "runs/acea/clustering"
SENTIMENT_DIR = ROOT / "runs/acea/sentiment"
SCORING_DIR = ROOT / "runs/acea/scoring"
REPORTS_DIR = ROOT / "reports"

PROVIDER = "ACEA"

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


# Manual annotation against the operational clustering and sentiment guides.
# raw_row 1 is excluded as a technical duplicate of raw_row 24, which has the
# same experience plus the exact Reddit comment URL.
ANNOTATIONS = {
    2: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "s_i": -0.65,
        "target_scope": "diretto",
        "sentiment_reason": "Mancato ricontatto promesso e tono di presa in giro verso gli operatori ACEA.",
        "cluster_reason": "Il cuore del commento e' la gestione del contatto con gli operatori.",
        "review_priority": "bassa",
    },
    3: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "",
        "s_i": -0.75,
        "target_scope": "diretto",
        "sentiment_reason": "Attivazione creduta in corso ma rimasta bloccata per mesi.",
        "cluster_reason": "Processo di attivazione non completato: prevale il tema ingresso fornitura.",
        "review_priority": "bassa",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": 0.75,
        "target_scope": "diretto",
        "sentiment_reason": "Confronto economico quantificato: commercializzazione, prezzo Smc e risparmio stimato.",
        "cluster_reason": "Tema economico prevalente con importi e confronto di convenienza.",
        "review_priority": "bassa",
    },
    5: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "s_i": 0.45,
        "target_scope": "diretto",
        "sentiment_reason": "Giudizio positivo sintetico con un anno senza problemi.",
        "cluster_reason": "Valutazione complessiva dell'esperienza con ACEA, senza tema operativo piu' specifico.",
        "review_priority": "media",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "s_i": 0.70,
        "target_scope": "diretto",
        "sentiment_reason": "Consiglio esplicito di passare ad ACEA per risparmio su gas e quota fissa.",
        "cluster_reason": "Il motivo principale del consiglio e' il risparmio sulla tariffa gas.",
        "review_priority": "bassa",
    },
    7: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Reputazione e trasparenza",
        "s_i": -0.75,
        "target_scope": "diretto",
        "sentiment_reason": "Contratto rifiutato nonostante utenze pagate e tono fortemente negativo.",
        "cluster_reason": "Il problema centrale e' il rifiuto della richiesta contrattuale.",
        "review_priority": "bassa",
    },
    8: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "s_i": -0.65,
        "target_scope": "diretto",
        "sentiment_reason": "Richiesta gas rifiutata dopo un mese e mezzo senza comunicazione preventiva.",
        "cluster_reason": "La richiesta di cambio/attivazione gas e' il processo bloccato; l'assistenza e' secondaria.",
        "review_priority": "bassa",
    },
    9: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": 0.30,
        "target_scope": "diretto",
        "sentiment_reason": "Offerte definite tra le migliori, pur con richiesta di maggiore dettaglio su costi o consumi.",
        "cluster_reason": "Il commento valuta la competitivita' economica delle offerte ACEA.",
        "review_priority": "media",
    },
    10: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "s_i": -0.70,
        "target_scope": "diretto",
        "sentiment_reason": "Tariffe ACEA definite assurde e passaggio ad altro fornitore per risparmiare.",
        "cluster_reason": "Il motivo del giudizio e dello switch e' economico: bollette e tariffe.",
        "review_priority": "bassa",
    },
    11: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "App, bolletta e digitale",
        "s_i": -0.90,
        "target_scope": "diretto",
        "sentiment_reason": "Due anni senza bolletta, impossibilita' di fare reclamo e telefono chiuso in faccia.",
        "cluster_reason": "Il problema principale e' la gestione del reclamo e del contatto con ACEA.",
        "review_priority": "bassa",
    },
    12: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Reputazione e trasparenza",
        "s_i": -0.65,
        "target_scope": "diretto",
        "sentiment_reason": "Alta quota di contratti under 30 scartati per KO credit check secondo esperienza professionale.",
        "cluster_reason": "Il tema concreto e' l'accettazione/rifiuto dei contratti in fase di attivazione.",
        "review_priority": "media",
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": -0.30,
        "target_scope": "diretto",
        "sentiment_reason": "Prezzo e quota fissa indicati chiaramente, ma conclusione che esistono offerte migliori.",
        "cluster_reason": "Valutazione centrata su costi fissi, prezzo Smc e convenienza rispetto al mercato.",
        "review_priority": "bassa",
    },
    14: {
        "cluster": "App, bolletta e digitale",
        "secondary": "",
        "s_i": -0.70,
        "target_scope": "diretto",
        "sentiment_reason": "Nuova app impedisce accesso al profilo e visualizzazione delle bollette.",
        "cluster_reason": "Il cuore del commento e' l'esperienza digitale su app e bollette.",
        "review_priority": "bassa",
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": -0.55,
        "target_scope": "diretto",
        "sentiment_reason": "Bollette luce e gas percepite come molto alte rispetto a consumi e nucleo familiare.",
        "cluster_reason": "Il tema prevalente e' il costo della bolletta.",
        "review_priority": "bassa",
    },
    16: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "s_i": -0.75,
        "target_scope": "diretto",
        "sentiment_reason": "Pagamento di 300 euro di luce definito follia e intenzione di cambiare operatore.",
        "cluster_reason": "Il motivo del cambio desiderato e' il costo della bolletta.",
        "review_priority": "bassa",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": 0.55,
        "target_scope": "diretto",
        "sentiment_reason": "ACEA indicata come piu' bassa per commercializzazione e prezzo fisso gas.",
        "cluster_reason": "Confronto di convenienza economica su quota fissa e prezzo gas.",
        "review_priority": "bassa",
    },
    18: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "s_i": 0.35,
        "target_scope": "diretto",
        "sentiment_reason": "Prima bolletta con offerta a 0,32 cent/Smc giudicata non male.",
        "cluster_reason": "Valutazione della bolletta e del prezzo gas.",
        "review_priority": "bassa",
    },
    19: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Assistenza e cambio tariffa",
        "s_i": -0.85,
        "target_scope": "diretto",
        "sentiment_reason": "Sanzioni Antitrust/privacy, segnalazioni su bollette poco chiare e ritardi nella gestione dei problemi.",
        "cluster_reason": "Prevale la fiducia nel brand, con accuse e sanzioni come tema centrale.",
        "review_priority": "media",
    },
    20: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "s_i": 0.75,
        "target_scope": "diretto",
        "sentiment_reason": "Attivazione online e prezzi bassi quantificati per costi fissi, luce e gas.",
        "cluster_reason": "Il beneficio principale sono i prezzi dell'offerta ACEA Fix.",
        "review_priority": "bassa",
    },
    21: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "s_i": 0.30,
        "target_scope": "diretto",
        "sentiment_reason": "Giudizio generale positivo ma molto sintetico.",
        "cluster_reason": "Valutazione generica dell'azienda, senza dettaglio operativo.",
        "review_priority": "media",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "s_i": 0.70,
        "target_scope": "diretto",
        "sentiment_reason": "Tariffa gas descritta come tra le piu' basse, con prezzo e quota fissa indicati.",
        "cluster_reason": "Il tema principale e' la convenienza economica dell'offerta gas.",
        "review_priority": "bassa",
    },
    23: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Reputazione e trasparenza",
        "s_i": -1.00,
        "target_scope": "diretto",
        "sentiment_reason": "Subentro attivato a potenza non richiesta, conguaglio oltre 1.800 euro, conciliazione ARERA e sospensione fornitura dell'attivita'.",
        "cluster_reason": "Il problema nasce da un subentro/attivazione errata e dalle conseguenze operative sulla fornitura.",
        "review_priority": "bassa",
    },
    24: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "s_i": 0.50,
        "target_scope": "misto",
        "sentiment_reason": "Esperienza gas senza problemi e piccolo beneficio economico; nota finale sul brand fuori dal giudizio cliente.",
        "cluster_reason": "Esperienza legata a offerta gas e programma fedelta', con nota reputazionale secondaria.",
        "review_priority": "media",
    },
    25: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Assistenza e cambio tariffa",
        "s_i": -0.50,
        "target_scope": "diretto",
        "sentiment_reason": "Bolletta non caricata sul sito/online, ritardi comunicati al telefono e timore di solleciti o distacco.",
        "cluster_reason": "Il tema prevalente e' la disponibilita' digitale/documentale della bolletta.",
        "review_priority": "media",
    },
}

EXCLUSIONS = {
    1: "duplicato tecnico del commento acea-024: mantenuta la versione con URL sorgente piu' completo",
}


def norm_text(value: str | None) -> str:
    return " ".join((value or "").split())


def label_from_score(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_from_note(note: str) -> float:
    lower = (note or "").lower()
    match = re.search(r"(\d+)\s+mes", lower)
    if not match:
        return DEFAULT_RECENCY
    months = int(match.group(1))
    if months <= 6:
        return 1.00
    if months <= 9:
        return 0.90
    if months <= 12:
        return 0.80
    if months <= 24:
        return 0.65
    if months <= 36:
        return 0.50
    return 0.35


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|miei|noi|ho|sono|ero|avevo|avuto|pagato|ricevuto|cliente|contratto|"
        r"padre|famiglia|casa mia|attualmente)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|pdr|antitrust|privacy|bolletta|fattura|mese|gennaio|anni|"
        r"\b\d+[,.]?\d*\b|call center|app|profilo|tariffa|offerta|commercializzazione|voltura|subentro)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(pagato|ricevuto|arrivo|attiv|passat|cambi|rifiut|risparm|guadagn|multat|"
        r"bolletta|non arriva|non riesco|non rispond|problema|bloccato|scarta|consiglio|evitate)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(consiglio|conviene|evitate|offerte migliori|prezzo|costo|tariffa|offerta|cambiare|"
        r"risparm|contattami|passare|pagheresti|piu' bassa|più bassa|follia)",
        lower,
    )))
    q = (d1 + d2 + d3 + d4) / 4
    note = f"d1={d1}, d2={d2}, d3={d3}, d4={d4}"
    return d1, d2, d3, d4, q, note


def read_raw_rows() -> list[dict]:
    rows = []
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        for raw_row, row in enumerate(reader, start=1):
            padded = row + [""] * (7 - len(row))
            rows.append({
                "raw_row": raw_row,
                "TEXT": padded[0],
                "AUTHOR": padded[1],
                "PLATFORM": padded[2],
                "SOURCE_URL": padded[3],
                "N": padded[4],
                "DATE_NOTE": padded[5],
                "EXTRA_NOTE": padded[6],
            })
    return rows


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
        max_len = max(len(str(ws.cell(row=row, column=col).value or "")) for row in range(1, min(ws.max_row, 80) + 1))
        ws.column_dimensions[letter].width = min(max(max_len + 2, 10), 55)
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

    raw_rows = read_raw_rows()
    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw in raw_rows:
        raw_row = int(raw["raw_row"])
        annotation = ANNOTATIONS.get(raw_row)
        comment_id = f"acea-{raw_row:03d}"
        text = raw["TEXT"]
        base = {
            "comment_id": comment_id,
            "raw_row": raw_row,
            "fornitore": PROVIDER,
            "platform": raw["PLATFORM"].strip().lower(),
            "author": norm_text(raw["AUTHOR"]) or "anonimo",
            "source_url": raw["SOURCE_URL"],
            "source_date_note": raw["DATE_NOTE"],
            "source_extra_note": raw["EXTRA_NOTE"],
            "commento": text,
        }

        if raw_row in EXCLUSIONS:
            reason = EXCLUSIONS[raw_row]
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

        if not annotation:
            reason = "riga non annotata o non utilizzabile"
            excluded_counter[reason] += 1
            clustering_rows.append({
                **base,
                "cluster": "",
                "cluster_confidence": "",
                "cluster_secondario": "",
                "cluster_motivo": "",
                "review_cluster": "true",
                "excluded": "true",
                "exclude_reason": reason,
            })
            continue

        d1, d2, d3, d4, q_i, q_note = q_indicators(text)
        r_i = recency_from_note(raw["DATE_NOTE"])
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        confidence = "alta" if annotation["review_priority"] == "bassa" else "media"
        included_cluster_row = {
            **base,
            "cluster": annotation["cluster"],
            "cluster_confidence": confidence,
            "cluster_secondario": annotation["secondary"],
            "cluster_motivo": annotation["cluster_reason"],
            "review_cluster": "true" if confidence != "alta" else "false",
            "excluded": "false",
            "exclude_reason": "",
        }
        clustering_rows.append(included_cluster_row)
        sentiment_rows.append({
            **included_cluster_row,
            "s_i": round(annotation["s_i"], 4),
            "label_sentiment": label_from_score(annotation["s_i"]),
            "target_scope": annotation["target_scope"],
            "motivazione_sentiment": annotation["sentiment_reason"],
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
        "source_date_note", "source_extra_note", "cluster", "cluster_confidence",
        "cluster_secondario", "cluster_motivo", "review_cluster", "excluded",
        "exclude_reason", "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i", "label_sentiment", "target_scope", "motivazione_sentiment",
        "review_priority", "d1_esperienza_diretta", "d2_dettaglio_verificabile",
        "d3_esito_concreto", "d4_utilita_decisionale", "q_i", "r_i", "w_i",
        "q_note", "commento",
    ]

    write_csv(CLUSTER_DIR / "acea_clustering_export_v1.csv", cluster_headers, clustering_rows)
    write_xlsx(CLUSTER_DIR / "acea_clustering_export_v1_readable.xlsx", "acea_clustering_v1", cluster_headers, clustering_rows)
    write_markdown_table(
        CLUSTER_DIR / "acea_clustering_export_v1.md",
        ["comment_id", "raw_row", "cluster", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"],
        clustering_rows,
        "ACEA - Export clustering v1",
    )

    write_csv(SENTIMENT_DIR / "acea_sentiment_per_commento_v1.csv", sentiment_headers, sentiment_rows)
    write_xlsx(SENTIMENT_DIR / "acea_sentiment_per_commento_v1_readable.xlsx", "acea_sentiment_v1", sentiment_headers, sentiment_rows)
    write_markdown_table(
        SENTIMENT_DIR / "acea_sentiment_per_commento_v1.md",
        ["comment_id", "cluster", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        "ACEA - Sentiment e pesi per commento v1",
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
        score_row = {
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
        scoring_rows.append(score_row)
        overall += ALPHA[cluster] * score_k

    score_headers = [
        "cluster", "alpha_k", "n_k", "sum_w_i", "mu_k", "Bonus_k_raw", "lambda_k",
        "Bonus_k", "Score_k", "positivi", "neutri", "negativi",
    ]
    write_csv(SCORING_DIR / "acea_score_cluster_v1.csv", score_headers, scoring_rows)
    write_xlsx(SCORING_DIR / "acea_score_cluster_v1_readable.xlsx", "acea_score_cluster_v1", score_headers, scoring_rows)
    write_markdown_table(SCORING_DIR / "acea_score_cluster_v1.md", score_headers, scoring_rows, "ACEA - Score cluster v1")

    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    summary = {
        "provider": PROVIDER,
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "recency_rule": "usate note tipo '1 mese fa' quando presenti; data mancante: r_i=0.80",
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "overall": round(overall, 4),
        "cluster_scores": scoring_rows,
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "label_distribution": dict(Counter(row["label_sentiment"] for row in sentiment_rows)),
        "target_scope_distribution": dict(Counter(row["target_scope"] for row in sentiment_rows)),
    }

    with (SCORING_DIR / "punteggio_finale_acea_v1.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / "punteggio_finale_acea_v1.md").open("w", encoding="utf-8") as f:
        f.write("# Punteggio finale ACEA v1\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall ACEA: **{summary['overall']:.2f}/10**\n\n")
        f.write("## Conteggi cluster\n\n")
        f.write("| Cluster | Primari | Secondari |\n")
        f.write("|---|---:|---:|\n")
        for cluster in CLUSTERS:
            f.write(f"| {cluster} | {primary_counts[cluster]} | {secondary_counts[cluster]} |\n")
        f.write("\n## Score cluster\n\n")
        f.write("| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |\n")
        f.write("|---|---:|---:|---:|---:|---:|---:|---:|\n")
        for row in scoring_rows:
            f.write(
                f"| {row['cluster']} | {row['n_k']} | {row['Score_k']:.2f} | {row['mu_k']:.4f} | "
                f"{row['lambda_k']:.4f} | {row['positivi']} | {row['neutri']} | {row['negativi']} |\n"
            )
        f.write("\n## Esclusioni\n\n")
        for reason, count in excluded_counter.items():
            f.write(f"- {count}: {reason}\n")
        f.write("\n## QA\n\n")
        f.write("- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.\n")
        f.write("- La riga duplicata e' esclusa a monte e non entra in `n_k`.\n")
        f.write("- La somma dei pesi cluster e' 1.00.\n")

    validation_note = f"""## ACEA - cluster, sentiment e scoring v1

- Data run: {date.today().isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Esclusione applicata: duplicato tecnico del commento Reddit su esperienza gas ACEA; mantenuta la versione con URL completo.
- Recenza: usate note temporali esplicite quando presenti; per date mancanti applicato `r_i = 0.80`.
- Metodo: clustering manuale guidato da `instructions/linee_guida_clustering_commenti_fornitori.md`, sentiment da `instructions/linee_guida_sentiment_fornitori.md`, scoring da `instructions/metodo_punteggio_commenti_operativo.md`.
"""
    replace_marked_section(REPORTS_DIR / "input-validation.md", "ACEA_CLUSTER_SCORING_V1", validation_note)

    print(json.dumps({
        "included": len(sentiment_rows),
        "excluded": len(raw_rows) - len(sentiment_rows),
        "overall": round(overall, 4),
        "primary_counts": summary["primary_cluster_counts"],
        "secondary_counts": summary["secondary_cluster_counts"],
        "cluster_scores": {row["cluster"]: row["Score_k"] for row in scoring_rows},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
