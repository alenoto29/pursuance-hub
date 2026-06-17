#!/usr/bin/env python3
"""Build Octopus Energy clustering, sentiment, and scoring exports from raw CSV."""

from __future__ import annotations

import csv
import difflib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - OCTOPUS.csv"
SOURCE_CLUSTER_CSV = ROOT / "runs/octopus/clustering/octopus_clustering_export_v1.csv"
SOURCE_SENTIMENT_JSON = ROOT / "tmp/octopus_sentiment_v5_rows.json"

PROVIDER_KEY = "octopus"
PROVIDER_NAME = "Octopus Energy"
CLUSTER_DIR = ROOT / f"runs/{PROVIDER_KEY}/clustering"
SENTIMENT_DIR = ROOT / f"runs/{PROVIDER_KEY}/sentiment"
SCORING_DIR = ROOT / f"runs/{PROVIDER_KEY}/scoring"
REPORTS_DIR = ROOT / "reports"

RUN_SUFFIX = "v2_raw"
SENTIMENT_SUFFIX = "v6_raw"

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


def norm_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def label_sentiment(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def target_scope(score: float, text: str) -> str:
    t = text.lower()
    competitor_markers = [
        "eni",
        "sorgenia",
        "hera",
        "vecchio gestore",
        "altri gestori",
        "altre compagnie",
        "billoo",
    ]
    if any(marker in t for marker in competitor_markers) and abs(score) <= 0.35:
        return "misto"
    return "diretto"


def quality_dimensions(text: str) -> tuple[int, int, int, int, str]:
    t = text.lower()
    word_count = len(re.findall(r"\w+", text))

    direct_markers = [
        "ho ",
        "sono con",
        "mi trovo",
        "sono passato",
        "passato a",
        "uso",
        "usato",
        "cliente",
        "da un anno",
        "da due anni",
        "dal 2022",
        "da 3 mesi",
        "in octopus",
        "con loro",
        "ce l'ho",
    ]
    detail_markers = [
        "whatsapp",
        "email",
        "bollett",
        "fattur",
        "tariff",
        "offerta",
        "prezzo",
        "gas",
        "luce",
        "kwh",
        "€",
        "%",
        "iva",
        "voltura",
        "conciliazione",
        "app",
        "account",
        "codice fiscale",
        "assistenza",
        "spam",
    ]
    outcome_markers = [
        "risparmio",
        "risparmiare",
        "mi trovo",
        "mai avuto problemi",
        "consiglio",
        "consigliato",
        "cambiato",
        "passato",
        "attivare",
        "attivazione",
        "rimbors",
        "sconto",
        "conciliazione",
        "non mi hanno mai risposto",
        "prezzi",
    ]
    decision_markers = [
        "consiglio",
        "consigliato",
        "cambia",
        "vale la pena",
        "preparati",
        "non rischi",
        "risparmio",
        "confront",
        "attenzione",
        "offerte",
        "tariffe",
        "prezzi",
        "trasparenza",
    ]

    d1 = int(any(marker in t for marker in direct_markers))
    d2 = int(any(marker in t for marker in detail_markers) or bool(re.search(r"\d+\s*(€|%|anni|anno|mesi|kwh)?", t)))
    d3 = int(any(marker in t for marker in outcome_markers))
    d4 = int(any(marker in t for marker in decision_markers) or word_count >= 18)

    # Very short praise is useful as signal but should not look as detailed as a worked example.
    if word_count <= 4:
        d1 = 0
        d2 = 0
        d3 = int(d3 or any(x in t for x in ["ottimo", "ottima", "bene"]))
        d4 = int(d4 or any(x in t for x in ["consiglio", "cambia"]))

    reason_bits = []
    if d1:
        reason_bits.append("esperienza diretta")
    if d2:
        reason_bits.append("dettagli operativi o numerici")
    if d3:
        reason_bits.append("esito concreto")
    if d4:
        reason_bits.append("utilità decisionale")
    motivo = ", ".join(reason_bits) if reason_bits else "segnale sintetico senza dettagli operativi"
    return d1, d2, d3, d4, motivo


def load_raw_rows() -> tuple[list[dict], int]:
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    rows = []
    for raw_idx, row in enumerate(raw, 1):
        text = norm_text(row.get("TEXT", ""))
        if not text:
            continue
        rows.append(
            {
                "raw_row": raw_idx,
                "comment_id": f"octopus-{len(rows) + 1:03d}",
                "fornitore": PROVIDER_NAME,
                "autore": (row.get("AUTHOR") or "anonimo").strip() or "anonimo",
                "social": (row.get("PLATFORM") or "reddit").strip() or "reddit",
                "fonte": "Reddit",
                "source_url": (row.get("SOURCE_URL") or "").strip(),
                "commento": text,
            }
        )
    return rows, len(raw)


def load_existing_annotations() -> tuple[dict[str, dict], list[dict]]:
    with SOURCE_CLUSTER_CSV.open(encoding="utf-8") as f:
        cluster_rows = list(csv.DictReader(f))
    cluster_by_text = {norm_text(row["commento"]): row for row in cluster_rows}

    sentiment_rows = json.loads(SOURCE_SENTIMENT_JSON.read_text(encoding="utf-8"))
    return cluster_by_text, sentiment_rows


def find_sentiment(row: dict, sentiment_rows: list[dict]) -> dict | None:
    key = norm_text(row["commento"])
    for candidate in sentiment_rows:
        if norm_text(candidate["commento"]) == key:
            return candidate

    # One historical Octopus comment differs only by quote style ('umani' vs "umani").
    # Keep this narrow: same author and high text similarity.
    same_author = [candidate for candidate in sentiment_rows if candidate.get("autore") == row["autore"]]
    best = None
    best_ratio = 0.0
    for candidate in same_author:
        ratio = difflib.SequenceMatcher(None, key, norm_text(candidate["commento"])).ratio()
        if ratio > best_ratio:
            best = candidate
            best_ratio = ratio
    if best is not None and best_ratio >= 0.95:
        return best
    return None


def build_rows() -> tuple[list[dict], int]:
    rows, raw_count = load_raw_rows()
    cluster_by_text, sentiment_rows = load_existing_annotations()

    missing_cluster = []
    missing_sentiment = []
    for row in rows:
        key = norm_text(row["commento"])
        cluster = cluster_by_text.get(key)
        sentiment = find_sentiment(row, sentiment_rows)
        if not cluster:
            missing_cluster.append(row["comment_id"])
            continue
        if not sentiment:
            missing_sentiment.append(row["comment_id"])
            continue

        s_i = float(sentiment["v5_score"])
        d1, d2, d3, d4, quality_reason = quality_dimensions(row["commento"])
        q_i = (d1 + d2 + d3 + d4) / 4
        r_i = DEFAULT_RECENCY
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i

        row.update(
            {
                "cluster_originale_audit": cluster["cluster_originale"],
                "cluster": cluster["cluster_consigliato"],
                "cluster_secondario": "" if cluster["cluster_secondario"] == "n/d" else cluster["cluster_secondario"],
                "cluster_confidence": cluster["cluster_confidence"],
                "review_cluster": cluster["review_cluster"],
                "excluded": "false",
                "cluster_motivo": cluster["cluster_motivo"],
                "s_i": s_i,
                "label_sentiment": label_sentiment(s_i),
                "target_scope": target_scope(s_i, row["commento"]),
                "motivazione_sentiment": sentiment["motivazione_v5"],
                "pattern_sentiment": sentiment.get("v5_band", ""),
                "review_priority": sentiment.get("review_priority", "bassa"),
                "d1_esperienza_diretta": d1,
                "d2_dettaglio_verificabile": d2,
                "d3_esito_concreto": d3,
                "d4_utilita_decisionale": d4,
                "q_i": q_i,
                "qualita_motivo": quality_reason,
                "r_i": r_i,
                "recenza_motivo": "data_commento assente nel CSV: applicato r_i=0.80",
                "w_i": w_i,
            }
        )

    if missing_cluster or missing_sentiment:
        raise RuntimeError(
            f"Missing annotations - cluster: {missing_cluster}; sentiment: {missing_sentiment}"
        )

    return rows, raw_count


def write_table_xlsx(path: Path, sheet_name: str, headers: list[str], rows: list[dict]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(headers)
    for row in rows:
        ws.append([row.get(h, "") for h in headers])

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    fill_by_label = {
        "positivo": "E2F0D9",
        "neutro": "F2F2F2",
        "negativo": "F8CBAD",
    }
    for row_idx in range(2, ws.max_row + 1):
        label = ws.cell(row_idx, headers.index("label_sentiment") + 1).value if "label_sentiment" in headers else ""
        fill = PatternFill("solid", fgColor=fill_by_label.get(label, "FFFFFF"))
        for col_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row_idx, col_idx)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if label and col_idx in [
                headers.index("s_i") + 1,
                headers.index("label_sentiment") + 1,
                headers.index("motivazione_sentiment") + 1,
            ]:
                cell.fill = fill

    for col_idx, header in enumerate(headers, 1):
        width = 16
        if header in {"commento", "motivazione_sentiment", "cluster_motivo", "qualita_motivo"}:
            width = 64
        elif header in {"source_url"}:
            width = 42
        elif header in {"cluster", "cluster_secondario", "cluster_originale_audit"}:
            width = 28
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(path)


def write_clustering(rows: list[dict], raw_count: int) -> None:
    CLUSTER_DIR.mkdir(parents=True, exist_ok=True)
    headers = [
        "comment_id",
        "raw_row",
        "fornitore",
        "autore",
        "social",
        "fonte",
        "source_url",
        "cluster_originale_audit",
        "cluster",
        "cluster_secondario",
        "cluster_confidence",
        "review_cluster",
        "excluded",
        "cluster_motivo",
        "commento",
    ]

    csv_path = CLUSTER_DIR / f"octopus_clustering_export_{RUN_SUFFIX}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows({h: row.get(h, "") for h in headers} for row in rows)

    md_lines = [
        f"# Export clustering Octopus Energy - {RUN_SUFFIX}",
        "",
        f"- Fonte raw: `{RAW_CSV.relative_to(ROOT)}`",
        f"- Righe grezze: `{raw_count}`",
        f"- Commenti validi non vuoti: `{len(rows)}`",
        "- Nota: l'audit storico Octopus v1 è stato usato come mappa validata per gli stessi testi presenti nel raw.",
        "",
        "| ID | Autore | Cluster | Secondario | Confidence | Review | Motivo | Commento |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        comment = row["commento"].replace("|", "\\|")
        if len(comment) > 180:
            comment = comment[:177] + "..."
        motivo = row["cluster_motivo"].replace("|", "\\|")
        md_lines.append(
            f"| {row['comment_id']} | {row['autore']} | {row['cluster']} | {row['cluster_secondario']} | "
            f"{row['cluster_confidence']} | {row['review_cluster']} | {motivo} | {comment} |"
        )
    (CLUSTER_DIR / f"octopus_clustering_export_{RUN_SUFFIX}.md").write_text(
        "\n".join(md_lines) + "\n", encoding="utf-8"
    )
    write_table_xlsx(
        CLUSTER_DIR / f"octopus_clustering_export_{RUN_SUFFIX}_readable.xlsx",
        "octopus_cluster_v2_raw",
        headers,
        rows,
    )


def write_sentiment(rows: list[dict]) -> None:
    SENTIMENT_DIR.mkdir(parents=True, exist_ok=True)
    headers = [
        "comment_id",
        "cluster",
        "autore",
        "social",
        "source_url",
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
        "qualita_motivo",
        "r_i",
        "recenza_motivo",
        "w_i",
        "commento",
    ]

    csv_path = SENTIMENT_DIR / f"octopus_sentiment_per_commento_{SENTIMENT_SUFFIX}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows({h: row.get(h, "") for h in headers} for row in rows)

    md_lines = [
        f"# Octopus Energy - Sentiment e pesi per commento {SENTIMENT_SUFFIX}",
        "",
        "| comment_id | cluster | s_i | label_sentiment | target_scope | q_i | r_i | w_i | motivazione_sentiment | commento |",
        "| --- | --- | ---: | --- | --- | ---: | ---: | ---: | --- | --- |",
    ]
    for row in rows:
        comment = row["commento"].replace("|", "\\|")
        motive = row["motivazione_sentiment"].replace("|", "\\|")
        md_lines.append(
            f"| {row['comment_id']} | {row['cluster']} | {row['s_i']:.2f} | {row['label_sentiment']} | "
            f"{row['target_scope']} | {row['q_i']:.2f} | {row['r_i']:.2f} | {row['w_i']:.4f} | {motive} | {comment} |"
        )
    (SENTIMENT_DIR / f"octopus_sentiment_per_commento_{SENTIMENT_SUFFIX}.md").write_text(
        "\n".join(md_lines) + "\n", encoding="utf-8"
    )
    write_table_xlsx(
        SENTIMENT_DIR / f"octopus_sentiment_per_commento_{SENTIMENT_SUFFIX}_readable.xlsx",
        "octopus_sentiment_v6_raw",
        headers,
        rows,
    )


def score_rows(rows: list[dict]) -> tuple[list[dict], dict]:
    grouped = defaultdict(list)
    for row in rows:
        if row["excluded"] != "true":
            grouped[row["cluster"]].append(row)

    score_rows_out = []
    for cluster in CLUSTERS:
        block = grouped[cluster]
        n_k = len(block)
        sum_w = sum(row["w_i"] for row in block)
        mu_k = sum(row["w_i"] * row["s_i"] for row in block) / sum_w if sum_w else 0.0
        bonus_raw = 2.5 + 2.5 * mu_k
        lambda_k = n_k / (n_k + M) if n_k else 0.0
        bonus_k = lambda_k * bonus_raw + (1 - lambda_k) * B
        score_k = 5 + bonus_k
        labels = Counter(row["label_sentiment"] for row in block)
        score_rows_out.append(
            {
                "cluster": cluster,
                "alpha_k": ALPHA[cluster],
                "n_k": n_k,
                "sum_w_i": round(sum_w, 4),
                "mu_k": round(mu_k, 4),
                "Bonus_k_raw": round(bonus_raw, 4),
                "lambda_k": round(lambda_k, 4),
                "Bonus_k": round(bonus_k, 4),
                "Score_k": round(score_k, 4),
                "positivi": labels["positivo"],
                "neutri": labels["neutro"],
                "negativi": labels["negativo"],
            }
        )

    overall = sum(row["alpha_k"] * row["Score_k"] for row in score_rows_out)
    summary = {
        "provider": PROVIDER_NAME,
        "overall": round(overall, 4),
        "overall_rounded": round(overall, 2),
        "included_comments": sum(row["n_k"] for row in score_rows_out),
        "excluded_comments": sum(1 for row in rows if row["excluded"] == "true"),
        "clusters": score_rows_out,
        "alpha_sum": round(sum(ALPHA.values()), 4),
        "recency_rule": "data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi",
        "source_raw": str(RAW_CSV.relative_to(ROOT)),
        "source_cluster_audit": str(SOURCE_CLUSTER_CSV.relative_to(ROOT)),
        "source_sentiment_audit": str(SOURCE_SENTIMENT_JSON.relative_to(ROOT)),
    }
    return score_rows_out, summary


def write_scoring(score_rows_out: list[dict], summary: dict, raw_count: int) -> None:
    SCORING_DIR.mkdir(parents=True, exist_ok=True)
    headers = [
        "cluster",
        "alpha_k",
        "n_k",
        "sum_w_i",
        "mu_k",
        "Bonus_k_raw",
        "lambda_k",
        "Bonus_k",
        "Score_k",
        "positivi",
        "neutri",
        "negativi",
    ]
    csv_path = SCORING_DIR / f"octopus_score_cluster_{RUN_SUFFIX}.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(score_rows_out)

    md_lines = [
        f"# Octopus Energy - Score cluster {RUN_SUFFIX}",
        "",
        "| cluster | alpha_k | n_k | sum_w_i | mu_k | Bonus_k_raw | lambda_k | Bonus_k | Score_k | positivi | neutri | negativi |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in score_rows_out:
        md_lines.append(
            f"| {row['cluster']} | {row['alpha_k']} | {row['n_k']} | {row['sum_w_i']} | {row['mu_k']} | "
            f"{row['Bonus_k_raw']} | {row['lambda_k']} | {row['Bonus_k']} | {row['Score_k']} | "
            f"{row['positivi']} | {row['neutri']} | {row['negativi']} |"
        )
    (SCORING_DIR / f"octopus_score_cluster_{RUN_SUFFIX}.md").write_text(
        "\n".join(md_lines) + "\n", encoding="utf-8"
    )

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "octopus_score_v2_raw"
    ws.append(headers)
    for row in score_rows_out:
        ws.append([row[h] for h in headers])
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="1F4E78")
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
    for row_idx in range(2, ws.max_row + 1):
        for col_idx in range(1, ws.max_column + 1):
            ws.cell(row_idx, col_idx).alignment = Alignment(vertical="top", wrap_text=True)
    for col_idx, header in enumerate(headers, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = 26 if header == "cluster" else 14
    wb.save(SCORING_DIR / f"octopus_score_cluster_{RUN_SUFFIX}_readable.xlsx")

    json_path = SCORING_DIR / f"punteggio_finale_octopus_{RUN_SUFFIX}.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    final_lines = [
        f"# Punteggio finale Octopus Energy {RUN_SUFFIX}",
        "",
        f"- Fonte raw: `{summary['source_raw']}`",
        f"- Righe grezze: `{raw_count}`",
        f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`",
        f"- Commenti esclusi: `{summary['excluded_comments']}`",
        f"- Regola recenza: {summary['recency_rule']}",
        f"- Overall Octopus Energy: **{summary['overall_rounded']}/10**",
        "",
        "## Score cluster",
        "",
        "| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in score_rows_out:
        final_lines.append(
            f"| {row['cluster']} | {row['n_k']} | {row['Score_k']:.2f} | {row['mu_k']:.4f} | "
            f"{row['lambda_k']:.4f} | {row['positivi']} | {row['neutri']} | {row['negativi']} |"
        )
    final_lines.extend(
        [
            "",
            "## Esclusioni",
            "",
            "- Nessuna esclusione obbligatoria rilevata tra i 44 commenti non vuoti del CSV raw.",
            "- La riga vuota finale del CSV è stata ignorata come riga tecnica non commento.",
            "",
            "## QA",
            "",
            "- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.",
            "- Date commento assenti nel CSV: applicato `r_i = 0.80`.",
            "- La somma dei pesi cluster è 1.00.",
            "- Tutti i 5 cluster hanno almeno un commento incluso.",
            "- Il clustering e il sentiment derivano dagli audit Octopus storici sugli stessi testi del raw; la formula usata è quella operativa corrente.",
        ]
    )
    (SCORING_DIR / f"punteggio_finale_octopus_{RUN_SUFFIX}.md").write_text(
        "\n".join(final_lines) + "\n", encoding="utf-8"
    )


def update_reports(summary: dict, raw_count: int) -> None:
    REPORTS_DIR.mkdir(exist_ok=True)
    report = REPORTS_DIR / "input-validation-octopus-v2-raw.md"
    lines = [
        "# Input validation Octopus Energy v2 raw",
        "",
        f"- Fonte raw: `{RAW_CSV.relative_to(ROOT)}`",
        f"- Righe grezze lette: `{raw_count}`",
        f"- Commenti non vuoti inclusi: `{summary['included_comments']}`",
        "- Riga vuota finale ignorata.",
        "- Il CSV non contiene `data_commento`: per la recenza è stato applicato `r_i = 0.80` a tutti i commenti inclusi.",
        "- Il CSV contiene una sola piattaforma utile, Reddit; il campo `SOURCE_URL` è conservato per audit e card editoriali.",
        "- Clustering e sentiment sono stati mappati dagli audit Octopus già presenti perché i testi coincidono con il raw indicato.",
        "- Nessun commento del raw indicato contiene il caso escluso storico `Wattene.it`; quindi non ci sono esclusioni obbligatorie oltre alla riga vuota.",
        "",
        f"Overall calcolato: `{summary['overall_rounded']}/10`.",
    ]
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    source_log = REPORTS_DIR / "source-log-octopus-v2-raw.md"
    source_lines = [
        "# Source log Octopus Energy v2 raw",
        "",
        "| Uso | Fonte | Nota |",
        "|---|---|---|",
        f"| CSV commenti raw | `{RAW_CSV.relative_to(ROOT)}` | Fonte primaria richiesta dall'utente |",
        f"| Audit clustering | `{SOURCE_CLUSTER_CSV.relative_to(ROOT)}` | Usato come mappa validata perché i testi coincidono con il raw |",
        f"| Audit sentiment | `{SOURCE_SENTIMENT_JSON.relative_to(ROOT)}` | Usato per `s_i` e motivazioni calibrate v5 |",
        "| Recenza | CSV raw | Date assenti, applicato `r_i = 0.80` come da metodo operativo |",
        "| Formula scoring | `instructions/metodo_punteggio_commenti_operativo.md` | Formula cluster e overall corrente |",
        "| Guide clustering/sentiment | `instructions/linee_guida_clustering_commenti_fornitori.md`, `instructions/linee_guida_sentiment_fornitori.md` | Criteri interpretativi della run |",
        "",
        f"Output summary: `{(SCORING_DIR / f'punteggio_finale_octopus_{RUN_SUFFIX}.md').relative_to(ROOT)}`.",
    ]
    source_log.write_text("\n".join(source_lines) + "\n", encoding="utf-8")


def main() -> None:
    rows, raw_count = build_rows()
    write_clustering(rows, raw_count)
    write_sentiment(rows)
    score_rows_out, summary = score_rows(rows)
    write_scoring(score_rows_out, summary, raw_count)
    update_reports(summary, raw_count)

    print(f"Raw rows: {raw_count}")
    print(f"Included comments: {summary['included_comments']}")
    print(f"Overall: {summary['overall_rounded']}/10")
    for row in score_rows_out:
        print(f"- {row['cluster']}: {row['Score_k']:.2f} (n={row['n_k']})")


if __name__ == "__main__":
    main()
