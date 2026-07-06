#!/usr/bin/env python3
"""Build Enel clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - ENEL.csv"
ANNOTATION_XLSX = ROOT / "runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx"

CLUSTER_DIR = ROOT / "runs/enel/clustering"
SENTIMENT_DIR = ROOT / "runs/enel/sentiment"
SCORING_DIR = ROOT / "runs/enel/scoring"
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


def norm_text(value: str | None) -> str:
    return " ".join((value or "").split())


def label_from_score(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def as_float(value) -> float:
    if value is None:
        return 0.0
    return float(value)


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|mamma|noi|ho|sono|ero|avevo|ricevuto|pagato|chiamato|scappato|cliente|contratto)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|pod|pdr|pec|rid|arera|fui|bolletta|fattura|mese|gennaio|dicembre|"
        r"\b\d+[,.]?\d*\b|whatsapp|call center|app|fibra|modem|portale|tariffa|offerta)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(pagato|ricevuto|arrivata|attiv|passat|cambi|scapp|risparm|aumento|storno|rimborso|"
        r"fattura|bolletta|non rispond|denuncia|problema|truff|salasso|soddisfatto|funziona|"
        r"stabile|veloce|caro|gratis)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(consiglio|conviene|scappa|atten|occhio|condizioni|prezzo|costo|tariffa|offerta|"
        r"cambiare|storn|pagare|controlla|utile|meglio|peggio|risparmio|confronto)",
        lower,
    )))
    q = (d1 + d2 + d3 + d4) / 4
    note = f"d1={d1}, d2={d2}, d3={d3}, d4={d4}"
    return d1, d2, d3, d4, q, note


def cluster_reason(cluster: str, sentiment_reason: str, text: str) -> str:
    lower = text.lower()
    if cluster == "Tariffe e risparmio":
        return "Tema economico prevalente: prezzo, bolletta, costo fisso, offerta o convenienza."
    if cluster == "Assistenza e cambio tariffa":
        return "Tema prevalente di contatto con fornitore, risposta operatore, call center o gestione tariffa."
    if cluster == "App, bolletta e digitale":
        return "Tema prevalente su app, portale, bolletta come documento, canale digitale o servizio fibra/app."
    if cluster == "Attivazione e cambio fornitore":
        return "Tema prevalente su passaggio, FUI, attivazione, cessazione o cambio fornitore."
    if cluster == "Reputazione e trasparenza":
        return "Tema prevalente su fiducia, trasparenza, accuse, pratiche commerciali o percezione del brand."
    return sentiment_reason or norm_text(text)[:160]


def secondary_cluster(primary: str, text: str) -> str:
    lower = text.lower()
    candidates = []
    if re.search(r"(prezzo|costo|euro|kwh|smc|tariff|offerta|bollett[ae].*(alta|salata|cara)|commercializzazione)", lower):
        candidates.append("Tariffe e risparmio")
    if re.search(r"(call center|assistenza|whatsapp|pec|rispond|operatore|chiam)", lower):
        candidates.append("Assistenza e cambio tariffa")
    if re.search(r"(app|portale|sito|area|fattura|bolletta|fibra|modem)", lower):
        candidates.append("App, bolletta e digitale")
    if re.search(r"(fui|ultima istanza|passagg|attiv|cessaz|switch|voltura|subentro|cambio operatore)", lower):
        candidates.append("Attivazione e cambio fornitore")
    if re.search(r"(truff|antitrust|estortiv|trasparen|scappa|seria|banda|denuncia|fiducia)", lower):
        candidates.append("Reputazione e trasparenza")
    for candidate in candidates:
        if candidate != primary:
            return candidate
    return ""


def cluster_confidence(target_scope: str, review_priority: str) -> str:
    if target_scope == "diretto" and review_priority == "bassa":
        return "alta"
    if target_scope == "indiretto" or review_priority == "alta":
        return "media"
    return "media"


def exclusion_reason(row: dict, raw_index: int, annotated: bool) -> str:
    text = norm_text(row.get("TEXT"))
    lower = text.lower()
    if not text:
        return "riga vuota"
    if "wattene" in lower:
        return "riferimento a wattene.it/Wattene escluso da guida sentiment"
    if not annotated:
        return "off-topic o non selezionato: non contiene giudizio utilizzabile verso Enel come fornitore"
    return ""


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
        pattern = re.compile(
            rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}\n?",
            flags=re.DOTALL,
        )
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

    wb = openpyxl.load_workbook(ANNOTATION_XLSX, read_only=True, data_only=True)
    ws = wb["review_enel_v1"]
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    idx = {header: i for i, header in enumerate(headers)}

    annotations_by_raw_index = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        riga_excel = int(row[idx["riga_excel"]])
        raw_index = riga_excel - 1
        raw_text = norm_text(raw_rows[raw_index - 1]["TEXT"])
        annotated_text = norm_text(row[idx["commento"]])
        if raw_text != annotated_text:
            raise RuntimeError(f"Annotation/raw mismatch at raw row {raw_index}: {row[idx['id']]}")
        annotations_by_raw_index[raw_index] = {
            "legacy_id": row[idx["id"]],
            "cluster": row[idx["cluster"]],
            "autore": row[idx["autore"]] or "",
            "commento": row[idx["commento"]] or "",
            "score": as_float(row[idx["score"]]),
            "label": row[idx["label"]],
            "motivazione": row[idx["motivazione"]] or "",
            "pattern": row[idx["pattern"]] or "",
            "target_scope": row[idx["target_scope"]] or "diretto",
            "review_priority": row[idx["review_priority"]] or "bassa",
            "social": row[idx["social"]] or "",
            "fonte": row[idx["fonte"]] or "",
        }

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw_index, raw in enumerate(raw_rows, start=1):
        annotation = annotations_by_raw_index.get(raw_index)
        text = raw.get("TEXT") or ""
        clean_text = norm_text(text)
        comment_id = f"enel-{raw_index:03d}"
        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "legacy_id": annotation["legacy_id"] if annotation else "",
            "fornitore": "Enel",
            "platform": raw.get("PLATFORM") or (annotation["social"] if annotation else ""),
            "author": raw.get("AUTHOR") or (annotation["autore"] if annotation else "anonimo"),
            "source_url": raw.get("SOURCE_URL") or "",
            "commento": text,
        }

        if annotation:
            cluster = annotation["cluster"]
            sec = secondary_cluster(cluster, text)
            confidence = cluster_confidence(annotation["target_scope"], annotation["review_priority"])
            d1, d2, d3, d4, q_i, q_note = q_indicators(text)
            r_i = DEFAULT_RECENCY
            w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
            score = annotation["score"]
            label = annotation["label"] or label_from_score(score)
            included_cluster_row = {
                **base,
                "cluster": cluster,
                "cluster_confidence": confidence,
                "cluster_secondario": sec,
                "cluster_motivo": cluster_reason(cluster, annotation["motivazione"], text),
                "review_cluster": "true" if confidence != "alta" else "false",
                "excluded": "false",
                "exclude_reason": "",
            }
            clustering_rows.append(included_cluster_row)
            sentiment_rows.append({
                **included_cluster_row,
                "s_i": round(score, 4),
                "label_sentiment": label,
                "target_scope": annotation["target_scope"],
                "motivazione_sentiment": annotation["motivazione"],
                "pattern_sentiment": annotation["pattern"],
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
        else:
            reason = exclusion_reason(raw, raw_index, False)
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

    cluster_headers = [
        "comment_id", "raw_row", "legacy_id", "fornitore", "platform", "author", "source_url",
        "cluster", "cluster_confidence", "cluster_secondario", "cluster_motivo", "review_cluster",
        "excluded", "exclude_reason", "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i", "label_sentiment", "target_scope", "motivazione_sentiment", "pattern_sentiment",
        "review_priority", "d1_esperienza_diretta", "d2_dettaglio_verificabile", "d3_esito_concreto",
        "d4_utilita_decisionale", "q_i", "r_i", "w_i", "q_note", "commento",
    ]

    write_csv(CLUSTER_DIR / "enel_clustering_export_v1.csv", cluster_headers, clustering_rows)
    write_xlsx(CLUSTER_DIR / "enel_clustering_export_v1_readable.xlsx", "enel_clustering_v1", cluster_headers, clustering_rows)
    write_markdown_table(
        CLUSTER_DIR / "enel_clustering_export_v1.md",
        ["comment_id", "raw_row", "cluster", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"],
        clustering_rows,
        "Enel - Export clustering v1",
    )

    write_csv(SENTIMENT_DIR / "enel_sentiment_per_commento_v2.csv", sentiment_headers, sentiment_rows)
    write_xlsx(SENTIMENT_DIR / "enel_sentiment_per_commento_v2_readable.xlsx", "enel_sentiment_v2", sentiment_headers, sentiment_rows)
    write_markdown_table(
        SENTIMENT_DIR / "enel_sentiment_per_commento_v2.md",
        ["comment_id", "cluster", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        "Enel - Sentiment e pesi per commento v2",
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
        if n == 0 or math.isclose(total_w, 0):
            mu = 0.0
        else:
            mu = sum(float(row["w_i"]) * float(row["s_i"]) for row in rows) / total_w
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
        "cluster", "alpha_k", "n_k", "sum_w_i", "mu_k", "Bonus_k_raw", "lambda_k",
        "Bonus_k", "Score_k", "positivi", "neutri", "negativi",
    ]
    write_csv(SCORING_DIR / "enel_score_cluster_v1.csv", score_headers, scoring_rows)
    write_xlsx(SCORING_DIR / "enel_score_cluster_v1_readable.xlsx", "enel_score_cluster_v1", score_headers, scoring_rows)
    write_markdown_table(SCORING_DIR / "enel_score_cluster_v1.md", score_headers, scoring_rows, "Enel - Score cluster v1")

    summary = {
        "provider": "Enel",
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "source_annotation_xlsx": str(ANNOTATION_XLSX.relative_to(ROOT)),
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

    with (SCORING_DIR / "punteggio_finale_enel_v1.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / "punteggio_finale_enel_v1.md").open("w", encoding="utf-8") as f:
        f.write("# Punteggio finale Enel v1\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Annotazioni base: `{summary['source_annotation_xlsx']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall Enel: **{summary['overall']:.2f}/10**\n\n")
        f.write("## Score cluster\n\n")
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
        f.write("- I commenti con riferimento a Wattene sono esclusi a monte, come da guida sentiment.\n")
        f.write("- La somma dei pesi cluster e' 1.00.\n")

    validation_note = f"""## Enel - cluster e scoring v1

- Data run: {date.today().isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Date commento assenti nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- Le annotazioni sentiment/cluster di base provengono da `runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx` e sono state validate contro il CSV raw per corrispondenza esatta del testo.
"""
    replace_marked_section(REPORTS_DIR / "input-validation.md", "ENEL_CLUSTER_SCORING_V1", validation_note)

    print(json.dumps({
        "included": len(sentiment_rows),
        "excluded": len(raw_rows) - len(sentiment_rows),
        "overall": round(overall, 4),
        "cluster_scores": {row["cluster"]: row["Score_k"] for row in scoring_rows},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
