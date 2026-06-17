#!/usr/bin/env python3
"""Build Dolomiti Energia clustering, sentiment and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - DOLOMITI.csv"
OLD_SENTIMENT = ROOT / "runs/dolomiti/sentiment/dolomiti_sentiment_per_commento_v1.csv"
CLUSTER_DIR = ROOT / "runs/dolomiti/clustering"
SENTIMENT_DIR = ROOT / "runs/dolomiti/sentiment"
SCORING_DIR = ROOT / "runs/dolomiti/scoring"

PROVIDER = "Dolomiti Energia"
R_I_DEFAULT = 0.80
CLUSTER_WEIGHTS = {
    "Tariffe e risparmio": 0.30,
    "Assistenza e cambio tariffa": 0.30,
    "App, bolletta e digitale": 0.15,
    "Attivazione e cambio fornitore": 0.15,
    "Reputazione e trasparenza": 0.10,
}

EXTRA_ANNOTATIONS = {
    24: {
        "cluster": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_motivo": "Il giudizio riguarda la convenienza per profili con consumi elevati.",
        "review_cluster": "false",
        "excluded": "false",
        "exclude_reason": "",
        "s_i": 0.40,
        "label_sentiment": "positivo",
        "target_scope": "diretto",
        "motivazione_sentiment": "Elogio breve ma netto: Dolomiti viene indicata come migliore per grandi consumi.",
        "pattern_sentiment": "migliore per grandi consumi",
        "review_priority": "bassa",
        "d1_esperienza_diretta": 0,
        "d2_dettaglio_verificabile": 0,
        "d3_esito_concreto": 0,
        "d4_utilita_decisionale": 1,
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_motivo": "Il beneficio principale è il prezzo gas più economico della tariffa variabile lasciata; il timing di allaccio è tema secondario.",
        "review_cluster": "false",
        "excluded": "false",
        "exclude_reason": "",
        "s_i": 0.50,
        "label_sentiment": "positivo",
        "target_scope": "diretto",
        "motivazione_sentiment": "Passaggio a Dolomiti motivato da prezzo fisso gas più economico, con nota operativa neutra sui tempi di allaccio.",
        "pattern_sentiment": "prezzo più economico; allaccio dal mese successivo",
        "review_priority": "media",
        "d1_esperienza_diretta": 1,
        "d2_dettaglio_verificabile": 1,
        "d3_esito_concreto": 1,
        "d4_utilita_decisionale": 1,
    },
    26: {
        "cluster": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_motivo": "Il punto centrale è la fiducia nel fornitore, definito trasparente e con buon servizio assistenza.",
        "review_cluster": "false",
        "excluded": "false",
        "exclude_reason": "",
        "s_i": 0.55,
        "label_sentiment": "positivo",
        "target_scope": "diretto",
        "motivazione_sentiment": "Scelta di Dolomiti motivata da trasparenza, affidabilità e buon servizio assistenza.",
        "pattern_sentiment": "fornitore trasparente; buon servizio assistenza",
        "review_priority": "media",
        "d1_esperienza_diretta": 1,
        "d2_dettaglio_verificabile": 0,
        "d3_esito_concreto": 1,
        "d4_utilita_decisionale": 1,
    },
    27: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_motivo": "Il problema principale è la gestione di contratti online, attivazione e cessazione non completata nei tempi attesi.",
        "review_cluster": "false",
        "excluded": "false",
        "exclude_reason": "",
        "s_i": -0.90,
        "label_sentiment": "negativo",
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: lunghi tempi di attivazione/disattivazione, cessazione ancora aperta dopo 20 giorni e risposte inefficaci.",
        "pattern_sentiment": "disattivazione bloccata; call center inefficace; rischio consumi a carico",
        "review_priority": "alta",
        "d1_esperienza_diretta": 1,
        "d2_dettaglio_verificabile": 1,
        "d3_esito_concreto": 1,
        "d4_utilita_decisionale": 1,
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_secondario": "",
        "cluster_motivo": "Il commento quantifica il risparmio annuo ottenuto rispetto alla tariffa variabile precedente.",
        "review_cluster": "false",
        "excluded": "false",
        "exclude_reason": "",
        "s_i": 0.75,
        "label_sentiment": "positivo",
        "target_scope": "diretto",
        "motivazione_sentiment": "Risparmio quantificato di 600 euro annui su un consumo gas di 1500 Smc.",
        "pattern_sentiment": "risparmio 600 euro; consumo 1500 Smc",
        "review_priority": "bassa",
        "d1_esperienza_diretta": 1,
        "d2_dettaglio_verificabile": 1,
        "d3_esito_concreto": 1,
        "d4_utilita_decisionale": 1,
    },
}


def read_raw() -> list[dict]:
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out = []
    for idx, row in enumerate(rows, 1):
        text = (row.get("TEXT") or "").strip()
        if not text:
            continue
        out.append(
            {
                "raw_row": idx,
                "comment_id": f"dolomiti-{idx:03d}",
                "fornitore": PROVIDER,
                "platform": (row.get("PLATFORM") or "").strip(),
                "author": (row.get("AUTHOR") or "").strip(),
                "source_url": (row.get("SOURCE_URL") or "").strip(),
                "commento": text,
            }
        )
    return out


def read_old_annotations() -> dict[int, dict]:
    with OLD_SENTIMENT.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return {int(row["raw_row"]): row for row in rows}


def enrich_rows(raw_rows: list[dict]) -> list[dict]:
    old = read_old_annotations()
    enriched = []
    for row in raw_rows:
        raw_row = row["raw_row"]
        if raw_row in old:
            ann = dict(old[raw_row])
        elif raw_row in EXTRA_ANNOTATIONS:
            ann = dict(EXTRA_ANNOTATIONS[raw_row])
        else:
            raise RuntimeError(f"Missing manual annotation for raw row {raw_row}")
        merged = {**row, **ann}
        merged["comment_id"] = row["comment_id"]
        merged["raw_row"] = raw_row
        merged["fornitore"] = PROVIDER
        merged["platform"] = row["platform"]
        merged["author"] = row["author"]
        merged["source_url"] = row["source_url"]
        merged["commento"] = row["commento"]
        merged["s_i"] = float(merged["s_i"])
        for key in ("d1_esperienza_diretta", "d2_dettaglio_verificabile", "d3_esito_concreto", "d4_utilita_decisionale"):
            merged[key] = int(float(merged[key]))
        merged["q_i"] = round(
            (
                merged["d1_esperienza_diretta"]
                + merged["d2_dettaglio_verificabile"]
                + merged["d3_esito_concreto"]
                + merged["d4_utilita_decisionale"]
            )
            / 4,
            4,
        )
        merged["r_i"] = R_I_DEFAULT
        merged["w_i"] = round(0.35 + 0.45 * merged["q_i"] + 0.20 * merged["r_i"], 4)
        merged["q_note"] = (
            f"d1={merged['d1_esperienza_diretta']}, d2={merged['d2_dettaglio_verificabile']}, "
            f"d3={merged['d3_esito_concreto']}, d4={merged['d4_utilita_decisionale']}"
        )
        enriched.append(merged)
    return enriched


def calc_scores(rows: list[dict]) -> tuple[list[dict], dict]:
    included = [r for r in rows if str(r["excluded"]).lower() != "true"]
    score_rows = []
    for cluster, alpha in CLUSTER_WEIGHTS.items():
        items = [r for r in included if r["cluster"] == cluster]
        weight_sum = sum(float(r["w_i"]) for r in items)
        mu = sum(float(r["w_i"]) * float(r["s_i"]) for r in items) / weight_sum
        n = len(items)
        bonus_raw = 2.5 + 2.5 * mu
        lambda_k = n / (n + 10)
        bonus = lambda_k * bonus_raw + (1 - lambda_k) * 2.5
        score = 5 + bonus
        counts = defaultdict(int)
        for r in items:
            counts[r["label_sentiment"]] += 1
        score_rows.append(
            {
                "cluster": cluster,
                "alpha": alpha,
                "n_k": n,
                "sum_w": round(weight_sum, 4),
                "mu_k": round(mu, 4),
                "bonus_raw": round(bonus_raw, 4),
                "lambda_k": round(lambda_k, 4),
                "bonus_k": round(bonus, 4),
                "Score_k": round(score, 4),
                "positivi": counts["positivo"],
                "neutri": counts["neutro"],
                "negativi": counts["negativo"],
            }
        )
    overall = sum(row["alpha"] * row["Score_k"] for row in score_rows)
    summary = {
        "fornitore": PROVIDER,
        "version": "v2",
        "input": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows := rows),
        "included_comments": len(included),
        "excluded_comments": len(raw_rows) - len(included),
        "r_i_default": R_I_DEFAULT,
        "overall": round(overall, 4),
        "cluster_scores": score_rows,
    }
    return score_rows, summary


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_markdown(path: Path, rows: list[dict], fields: list[str]) -> None:
    def cell(value: object) -> str:
        return str(value).replace("\n", "<br>").replace("|", "\\|")

    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join(["---"] * len(fields)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(cell(row.get(field, "")) for field in fields) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_xlsx(path: Path, rows: list[dict], fields: list[str], title: str) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(fields)
    for row in rows:
        ws.append([row.get(field, "") for field in fields])
    header_fill = PatternFill("solid", fgColor="5A52FF")
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for idx, field in enumerate(fields, 1):
        max_len = max(len(str(field)), *(len(str(row.get(field, ""))) for row in rows))
        ws.column_dimensions[get_column_letter(idx)].width = min(max(max_len + 2, 12), 52)
    ws.freeze_panes = "A2"
    wb.save(path)


def main() -> None:
    rows = enrich_rows(read_raw())
    score_rows, summary = calc_scores(rows)

    clustering_fields = [
        "comment_id",
        "raw_row",
        "fornitore",
        "platform",
        "author",
        "source_url",
        "cluster",
        "cluster_confidence",
        "cluster_secondario",
        "cluster_motivo",
        "review_cluster",
        "excluded",
        "exclude_reason",
        "commento",
    ]
    sentiment_fields = [
        "comment_id",
        "raw_row",
        "fornitore",
        "platform",
        "author",
        "source_url",
        "cluster",
        "cluster_confidence",
        "cluster_secondario",
        "cluster_motivo",
        "review_cluster",
        "excluded",
        "exclude_reason",
        "s_i",
        "label_sentiment",
        "target_scope",
        "motivazione_sentiment",
        "pattern_sentiment",
        "review_priority",
        "d1_esperienza_diretta",
        "d2_dettaglio_verificabile",
        "d3_esito_concreto",
        "d4_utilita_decisionale",
        "q_i",
        "r_i",
        "w_i",
        "q_note",
        "commento",
    ]
    score_fields = [
        "cluster",
        "alpha",
        "n_k",
        "sum_w",
        "mu_k",
        "bonus_raw",
        "lambda_k",
        "bonus_k",
        "Score_k",
        "positivi",
        "neutri",
        "negativi",
    ]

    write_csv(CLUSTER_DIR / "dolomiti_clustering_export_v2.csv", rows, clustering_fields)
    write_markdown(CLUSTER_DIR / "dolomiti_clustering_export_v2.md", rows, ["comment_id", "raw_row", "cluster", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"])
    write_xlsx(CLUSTER_DIR / "dolomiti_clustering_export_v2_readable.xlsx", rows, clustering_fields, "clustering_v2")

    write_csv(SENTIMENT_DIR / "dolomiti_sentiment_per_commento_v2.csv", rows, sentiment_fields)
    write_markdown(SENTIMENT_DIR / "dolomiti_sentiment_per_commento_v2.md", rows, ["comment_id", "cluster", "cluster_secondario", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"])
    write_xlsx(SENTIMENT_DIR / "dolomiti_sentiment_per_commento_v2_readable.xlsx", rows, sentiment_fields, "sentiment_v2")

    write_csv(SCORING_DIR / "dolomiti_score_cluster_v2.csv", score_rows, score_fields)
    write_markdown(SCORING_DIR / "dolomiti_score_cluster_v2.md", score_rows, score_fields)
    write_xlsx(SCORING_DIR / "dolomiti_score_cluster_v2_readable.xlsx", score_rows, score_fields, "score_v2")

    (SCORING_DIR / "punteggio_finale_dolomiti_v2.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary_rows = [{"metric": k, "value": v} for k, v in summary.items() if k != "cluster_scores"]
    summary_rows.append({"metric": "cluster_scores", "value": json.dumps(score_rows, ensure_ascii=False)})
    write_markdown(SCORING_DIR / "punteggio_finale_dolomiti_v2.md", score_rows, score_fields)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
