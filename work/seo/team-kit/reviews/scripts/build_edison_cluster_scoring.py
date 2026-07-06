#!/usr/bin/env python3
"""Build Edison clustering, sentiment, and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - EDISON.csv"

CLUSTER_DIR = ROOT / "runs/edison/clustering"
SENTIMENT_DIR = ROOT / "runs/edison/sentiment"
SCORING_DIR = ROOT / "runs/edison/scoring"
REPORTS_DIR = ROOT / "reports"

PROVIDER = "EDISON"
VERSION = "v1"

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
DEFAULT_RECENCY = 0.80


# Manual annotation against:
# - instructions/linee_guida_clustering_commenti_fornitori.md
# - instructions/linee_guida_sentiment_fornitori.md
# - instructions/metodo_punteggio_commenti_operativo.md
#
# raw_row is 1-based, excluding the CSV header.
ANNOTATIONS = {
    1: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.75,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Giudizio complessivo su due anni di esperienza senza sorprese.",
        "sentiment_reason": "Esperienza lunga, nessuna sorpresa e formula molto positiva.",
    },
    2: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "media",
        "s_i": -0.75,
        "target_scope": "diretto",
        "q_i": 1.00,
        "r_i": 0.35,
        "recency_note": "Data indicata nel testo: circa dieci anni fa.",
        "cluster_reason": "Il problema centrale e' la mancata ricezione delle bollette/fatture.",
        "sentiment_reason": "Esperienza negativa concreta con bollette mai arrivate e pagamenti manuali.",
    },
    3: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il nodo principale e' la chiarezza contrattuale, con costi come dettaglio.",
        "sentiment_reason": "Contratto percepito come poco chiaro, ma senza esperienza completa di disservizio.",
    },
    4: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.65,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "La voltura e' il processo operativo citato come problema.",
        "sentiment_reason": "Assistenza definita inutile e voltura descritta come problematica.",
    },
    5: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.10,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento valuta soprattutto i collaboratori del servizio clienti.",
        "sentiment_reason": "Fornitura ottimale ma criticita' esplicita sul servizio clienti.",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il beneficio principale e' il risparmio di 100 euro dopo il passaggio.",
        "sentiment_reason": "Risparmio quantificato, un anno di esperienza e giudizio molto positivo.",
    },
    7: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.75,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "La ragione dello switch e' il risparmio quasi dimezzato.",
        "sentiment_reason": "Utente scappata da Edison e passata ad altri fornitori con forte risparmio.",
    },
    8: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.05,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Confronto su quota fissa mensile e alternative piu' basse.",
        "sentiment_reason": "Edison permette di abbassare il fisso, ma il commento cita alternative migliori.",
    },
    9: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il cuore e' la fatturazione/pagamento registrato male, con rimborso non arrivato.",
        "sentiment_reason": "Doppio addebito, pagamento non registrato, PEC e rimborso ancora assente.",
    },
    10: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.65,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento unisce fiducia a prezzo onesto e risparmio con domiciliazione.",
        "sentiment_reason": "Fiducia esplicita in Edison, prezzo definito onesto e risparmio citato.",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.55,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Prima bolletta sotto i 100 euro e valutazione del fornitore.",
        "sentiment_reason": "Prima bolletta molto piu' bassa del solito e giudizio positivo, con cautela sulle prossime.",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Valutazione centrata sui costi rispetto alla media di mercato.",
        "sentiment_reason": "Costi Edison indicati come sopra la media, senza disservizi aggiuntivi.",
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": 0.60,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Ribasso gas e sconto in bolletta sono il tema principale.",
        "sentiment_reason": "Costo gas ribassato in bolletta e sconto di 40 euro annunciato.",
    },
    14: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": -0.60,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Importi kWh e commercializzazione rendono prevalente il tema prezzo.",
        "sentiment_reason": "Prezzo finale e quota mensile giudicati non accettabili.",
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento valuta la cifra come buona nel confronto con altri operatori.",
        "sentiment_reason": "Edison viene confermata come scelta accettabile e meno rischiosa di altri.",
    },
    16: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Giudizio sulla bolletta e sui kWh consumati.",
        "sentiment_reason": "Bolletta valutata non alta dopo aver escluso il canone TV.",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.05,
        "target_scope": "misto",
        "q_i": 0.50,
        "cluster_reason": "Commento sul prezzo fisso Edison ormai non piu' disponibile.",
        "sentiment_reason": "Prezzo storico definito ottimo, ma l'utente oggi consiglia un altro fisso.",
    },
    18: {
        "cluster": "Tariffe e risparmio",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": -0.65,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Bolletta molto cara e importo poco comprensibile guidano il giudizio.",
        "sentiment_reason": "Bolletta carissima, conteggi poco chiari e cambio gestore successivo.",
    },
    19: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": -0.65,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "La richiesta bonus resta in attesa da mesi dopo risposta Edison.",
        "sentiment_reason": "Problema non risolto da sette mesi nonostante promessa di sistemazione.",
    },
    20: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.55,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Fisso e costi di commercializzazione motivano l'uscita da Edison.",
        "sentiment_reason": "Costo fisso alto e decisione esplicita di andare via da Edison.",
    },
    21: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.45,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il problema e' lo stato di attivazione gas fermo dopo mancato ricontatto.",
        "sentiment_reason": "Mancata chiamata promessa e gas allo 0% mentre la luce risulta in avanzamento.",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.25,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Switch da Edison motivato dai rincari e confronto dettagliato di offerte.",
        "sentiment_reason": "L'utente lascia Edison in vista dei rincari, pur senza raccontare disservizi diretti.",
    },
    23: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": -0.50,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il tema e' la disdetta di servizi accessori dopo cambio fornitore.",
        "sentiment_reason": "Avviso su servizi che continuano a essere fatturati anche dopo il cambio.",
    },
    24: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Tariffa fissa, bolletta senza sorprese e prezzo promesso rispettato.",
        "sentiment_reason": "Due anni senza sorprese, prezzo rispettato e consiglio esplicito.",
    },
    25: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.95,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Accusa grave su contratto intestato a persona deceduta.",
        "sentiment_reason": "Invito a evitare Edison, contratto a persona deceduta e possibile denuncia.",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Valutazione sintetica di una specifica offerta Edison Dynamic.",
        "sentiment_reason": "Commento breve positivo: l'utente si trova bene con l'offerta.",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": -0.90,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Bolletta molto alta rispetto al prezzo bloccato promesso.",
        "sentiment_reason": "796 euro di bolletta e percezione di forte scarto rispetto al prezzo indicato al contratto.",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Confronto di convenienza attuale tra Octopus ed Edison.",
        "sentiment_reason": "Edison viene indicata come piu' conveniente nel momento del commento.",
    },
    29: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Giudizio diretto su offerta Edison a prezzo fisso.",
        "sentiment_reason": "Offerta Edison descritta come ottima, ma senza dettagli ulteriori.",
    },
    30: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Passaggio a Edison motivato dalla competitivita' rispetto ad Acea.",
        "sentiment_reason": "Scelta Edison per prezzo piu' competitivo, ma prima bolletta non ancora ricevuta.",
    },
}


def ensure_dirs() -> None:
    for directory in [CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)


def read_rows() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with RAW_CSV.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        for raw_row, row in enumerate(reader, start=1):
            if not any(cell.strip() for cell in row):
                continue
            row += [""] * (7 - len(row))
            text, author, platform, source_url, flag, date_raw, extra = row[:7]
            rows.append(
                {
                    "raw_row": raw_row,
                    "comment_id": f"edison-{raw_row:03d}",
                    "fornitore": PROVIDER,
                    "commento": text,
                    "autore": author or "anonimo",
                    "fonte": platform,
                    "source_url": source_url,
                    "raw_flag": flag,
                    "data_commento": date_raw.strip(),
                    "raw_extra": extra,
                    "header_raw": "|".join(header),
                }
            )
    return rows


def recency_for(row: dict[str, str], annotation: dict[str, object]) -> tuple[float, str]:
    if "r_i" in annotation:
        return float(annotation["r_i"]), str(annotation.get("recency_note", "recenza assegnata manualmente"))

    raw = row["data_commento"].lower().strip()
    if not raw:
        return DEFAULT_RECENCY, "data mancante nel CSV: usato default 0.80"
    if "1 mese" in raw or "2 mesi" in raw or "3 mesi" in raw:
        return 1.00, f"{row['data_commento']}: ultimi 180 giorni"
    if "6 mesi" in raw:
        return 0.90, f"{row['data_commento']}: fascia 181-270 giorni"
    if "1 anno" in raw:
        return 0.65, f"{row['data_commento']}: fascia 1-2 anni"
    return DEFAULT_RECENCY, f"{row['data_commento']}: data relativa non mappata, usato default 0.80"


def label_for(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def enrich_rows(raw_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    enriched: list[dict[str, object]] = []
    missing = sorted(set(range(1, len(raw_rows) + 1)) - set(ANNOTATIONS))
    if missing:
        raise ValueError(f"Missing annotations for raw rows: {missing}")

    for row in raw_rows:
        annotation = ANNOTATIONS[row["raw_row"]]
        s_i = float(annotation["s_i"])
        q_i = float(annotation["q_i"])
        r_i, recency_note = recency_for(row, annotation)
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        label = label_for(s_i)
        review_cluster = annotation.get("confidence") == "bassa"
        review_priority = annotation.get("review_priority", "media" if annotation.get("confidence") == "media" else "bassa")
        enriched.append(
            {
                **row,
                "cluster": annotation["cluster"],
                "cluster_consigliato": annotation["cluster"],
                "cluster_secondario": annotation.get("secondary", ""),
                "cluster_confidence": annotation.get("confidence", "media"),
                "cluster_motivo": annotation["cluster_reason"],
                "review_cluster": str(review_cluster).lower(),
                "excluded": "false",
                "exclude_reason": "",
                "s_i": s_i,
                "label_sentiment": label,
                "target_scope": annotation["target_scope"],
                "motivazione_sentiment": annotation["sentiment_reason"],
                "q_i": q_i,
                "r_i": r_i,
                "w_i": w_i,
                "recency_note": recency_note,
                "review_priority": review_priority,
                "note_review": annotation.get("note_review", ""),
            }
        )
    return enriched


def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def escape_md(value: object) -> str:
    text = str(value).replace("\n", "<br>").replace("|", "\\|")
    return text


def write_md_table(path: Path, title: str, rows: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8") as file:
        file.write(f"# {title}\n\n")
        file.write("| " + " | ".join(fields) + " |\n")
        file.write("|" + "|".join(["---"] * len(fields)) + "|\n")
        for row in rows:
            file.write("| " + " | ".join(escape_md(row.get(field, "")) for field in fields) + " |\n")


def write_xlsx(path: Path, rows: list[dict[str, object]], fields: list[str], sheet_name: str) -> None:
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = sheet_name[:31]
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    for col_idx, field in enumerate(fields, start=1):
        cell = sheet.cell(row=1, column=col_idx, value=field)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row_idx, row in enumerate(rows, start=2):
        for col_idx, field in enumerate(fields, start=1):
            cell = sheet.cell(row=row_idx, column=col_idx, value=row.get(field, ""))
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    sheet.freeze_panes = "A2"
    for col_idx, field in enumerate(fields, start=1):
        letter = get_column_letter(col_idx)
        if field == "commento":
            width = 70
        elif field.endswith("motivo") or field.startswith("motivazione") or field.endswith("note"):
            width = 48
        else:
            width = max(12, min(32, len(field) + 4))
        sheet.column_dimensions[letter].width = width
    workbook.save(path)


def calculate_scores(rows: list[dict[str, object]]) -> tuple[list[dict[str, object]], dict[str, object]]:
    cluster_rows: list[dict[str, object]] = []
    overall = 0.0
    raw_overall = 0.0
    for cluster in CLUSTERS:
        items = [row for row in rows if row["cluster"] == cluster and row["excluded"] == "false"]
        n_k = len(items)
        sum_w = sum(float(row["w_i"]) for row in items)
        if n_k and sum_w:
            mu_k = sum(float(row["w_i"]) * float(row["s_i"]) for row in items) / sum_w
        else:
            mu_k = 0.0
        bonus_raw = B + B * mu_k
        lambda_k = n_k / (n_k + 10) if n_k else 0.0
        bonus_k = lambda_k * bonus_raw + (1 - lambda_k) * B
        score_k = 5 + bonus_k
        score_raw_no_robustezza = 5 + bonus_raw
        labels = Counter(str(row["label_sentiment"]) for row in items)
        cluster_row = {
            "cluster": cluster,
            "alpha_k": ALPHA[cluster],
            "n_k": n_k,
            "positivi": labels.get("positivo", 0),
            "neutri": labels.get("neutro", 0),
            "negativi": labels.get("negativo", 0),
            "sum_w": round(sum_w, 6),
            "mu_k": round(mu_k, 6),
            "bonus_raw": round(bonus_raw, 6),
            "lambda_k": round(lambda_k, 6),
            "score_k": round(score_k, 6),
            "score_raw_no_robustezza": round(score_raw_no_robustezza, 6),
        }
        cluster_rows.append(cluster_row)
        overall += ALPHA[cluster] * score_k
        raw_overall += ALPHA[cluster] * score_raw_no_robustezza

    summary = {
        "provider": PROVIDER,
        "version": VERSION,
        "source": str(RAW_CSV.relative_to(ROOT)),
        "commenti_inclusi": len([row for row in rows if row["excluded"] == "false"]),
        "commenti_esclusi": len([row for row in rows if row["excluded"] == "true"]),
        "overall": round(overall, 6),
        "overall_raw_no_robustezza": round(raw_overall, 6),
        "cluster_scores": cluster_rows,
        "sentiment_distribution": dict(Counter(str(row["label_sentiment"]) for row in rows)),
        "avg_s_i": round(sum(float(row["s_i"]) for row in rows) / len(rows), 6),
        "avg_q_i": round(sum(float(row["q_i"]) for row in rows) / len(rows), 6),
        "avg_r_i": round(sum(float(row["r_i"]) for row in rows) / len(rows), 6),
    }
    return cluster_rows, summary


def write_score_reports(rows: list[dict[str, object]], cluster_rows: list[dict[str, object]], summary: dict[str, object]) -> None:
    score_fields = [
        "cluster",
        "alpha_k",
        "n_k",
        "positivi",
        "neutri",
        "negativi",
        "sum_w",
        "mu_k",
        "bonus_raw",
        "lambda_k",
        "score_k",
        "score_raw_no_robustezza",
    ]
    write_csv(SCORING_DIR / "edison_score_cluster_v1.csv", cluster_rows, score_fields)
    write_md_table(SCORING_DIR / "edison_score_cluster_v1.md", "Edison score cluster v1", cluster_rows, score_fields)
    write_xlsx(SCORING_DIR / "edison_score_cluster_v1_readable.xlsx", cluster_rows, score_fields, "score_cluster")
    (SCORING_DIR / "punteggio_finale_edison_v1.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    sentiment_counts = Counter(str(row["label_sentiment"]) for row in rows)
    cluster_md_rows = []
    for row in cluster_rows:
        cluster_md_rows.append(
            {
                "Cluster": row["cluster"],
                "Peso": f"{row['alpha_k']:.2f}",
                "n": row["n_k"],
                "Pos/Neu/Neg": f"{row['positivi']}/{row['neutri']}/{row['negativi']}",
                "mu pesata": f"{row['mu_k']:.3f}",
                "lambda": f"{row['lambda_k']:.3f}",
                "Score cluster": f"{row['score_k']:.3f}",
            }
        )
    lines = [
        "# Punteggio finale Edison - v1",
        "",
        "## Metodo",
        f"- Fonte: `{RAW_CSV.relative_to(ROOT)}`.",
        "- Clustering secondo `instructions/linee_guida_clustering_commenti_fornitori.md`.",
        "- Sentiment secondo `instructions/linee_guida_sentiment_fornitori.md`.",
        "- Formula secondo `instructions/metodo_punteggio_commenti_operativo.md`.",
        "- Date relative mappate quando presenti; per date mancanti usato `r_i = 0.80`.",
        "- Il commento con indicazione testuale `una decina di anni fa` usa `r_i = 0.35`.",
        "",
        "## Sintesi",
        f"- Righe CSV incluse nel parsing: {len(rows)}",
        f"- Commenti inclusi: {summary['commenti_inclusi']}",
        f"- Commenti esclusi: {summary['commenti_esclusi']}",
        f"- Distribuzione sentiment: {dict(sentiment_counts)}",
        f"- Media semplice `s_i`: {summary['avg_s_i']:.3f}",
        f"- Media `q_i`: {summary['avg_q_i']:.3f}",
        f"- Media `r_i`: {summary['avg_r_i']:.3f}",
        "",
        "## Punteggio",
        f"- Overall finale: **{summary['overall']:.3f}/10**",
        f"- Overall raw senza robustezza: {summary['overall_raw_no_robustezza']:.3f}/10",
        "",
    ]
    score_md = SCORING_DIR / "punteggio_finale_edison_v1.md"
    table_fields = ["Cluster", "Peso", "n", "Pos/Neu/Neg", "mu pesata", "lambda", "Score cluster"]
    with score_md.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines))
        file.write("| " + " | ".join(table_fields) + " |\n")
        file.write("|" + "|".join(["---"] * len(table_fields)) + "|\n")
        for row in cluster_md_rows:
            file.write("| " + " | ".join(escape_md(row.get(field, "")) for field in table_fields) + " |\n")
        file.write("\n## Esclusioni e assunzioni\n")
        file.write("- Nessun commento escluso: tutti i 30 record contengono un riferimento utilizzabile a Edison.\n")
        file.write("- URL mancanti in 2 righe: commenti inclusi perche' presenti nel dataset raw Edison e attribuiti a piattaforma/autore.\n")
        file.write("- Le colonne extra del CSV non hanno intestazione: il primo campo extra e' stato conservato come `raw_flag`, il secondo come `data_commento` quando valorizzato.\n")
        file.write("- Le righe senza data esplicita usano la recenza default prevista dalla formula operativa.\n")


def write_reports(rows: list[dict[str, object]], summary: dict[str, object]) -> None:
    missing_urls = [row for row in rows if not row["source_url"]]
    date_missing = [row for row in rows if not row["data_commento"]]
    clusters = Counter(str(row["cluster"]) for row in rows)
    report = [
        "# Input validation Edison v1",
        "",
        f"- File input: `{RAW_CSV.relative_to(ROOT)}`",
        f"- Righe commento parse: {len(rows)}",
        f"- Commenti inclusi nello scoring: {summary['commenti_inclusi']}",
        f"- Commenti esclusi: {summary['commenti_esclusi']}",
        f"- URL mancanti: {len(missing_urls)} (`{', '.join(str(row['comment_id']) for row in missing_urls)}`)",
        f"- Date mancanti: {len(date_missing)} commenti; usato `r_i = 0.80` salvo override motivato.",
        "- Colonne senza intestazione nel CSV raw: conservate in export come metadati grezzi quando presenti.",
        "- Nessun riferimento a `wattene.it` rilevato nel dataset Edison.",
        "",
        "## Distribuzione cluster",
    ]
    for cluster in CLUSTERS:
        report.append(f"- {cluster}: {clusters.get(cluster, 0)}")
    report.extend(
        [
            "",
            "## Limiti operativi",
            "- La categoria `App, bolletta e digitale` ha solo 2 commenti primari: per una futura pagina HTML andra' integrata con commenti secondari coerenti, senza duplicazioni.",
            "- La categoria `Assistenza e cambio tariffa` ha 2 commenti primari: per una futura pagina HTML servira' fallback editoriale da cluster secondari o integrazione dati.",
            "- Alcuni commenti sono confronti indiretti con altri fornitori; sono stati inclusi solo quando il giudizio su Edison resta interpretabile.",
        ]
    )
    (REPORTS_DIR / "input-validation-edison-v1.md").write_text("\n".join(report) + "\n", encoding="utf-8")

    source_lines = ["# Source log Edison v1", ""]
    source_lines.append("| comment_id | platform | author | url | date_raw |")
    source_lines.append("|---|---|---|---|---|")
    for row in rows:
        source_lines.append(
            "| "
            + " | ".join(
                escape_md(row[field])
                for field in ["comment_id", "fonte", "autore", "source_url", "data_commento"]
            )
            + " |"
        )
    (REPORTS_DIR / "source-log-edison-v1.md").write_text("\n".join(source_lines) + "\n", encoding="utf-8")


def main() -> None:
    ensure_dirs()
    rows = enrich_rows(read_rows())

    cluster_fields = [
        "comment_id",
        "fornitore",
        "raw_row",
        "fonte",
        "autore",
        "source_url",
        "data_commento",
        "commento",
        "cluster_consigliato",
        "cluster_secondario",
        "cluster_confidence",
        "review_cluster",
        "excluded",
        "exclude_reason",
        "cluster_motivo",
    ]
    sentiment_fields = [
        "comment_id",
        "fornitore",
        "raw_row",
        "fonte",
        "autore",
        "source_url",
        "data_commento",
        "commento",
        "cluster",
        "cluster_secondario",
        "s_i",
        "label_sentiment",
        "target_scope",
        "motivazione_sentiment",
        "q_i",
        "r_i",
        "w_i",
        "recency_note",
        "review_priority",
        "note_review",
    ]

    write_csv(CLUSTER_DIR / "edison_clustering_export_v1.csv", rows, cluster_fields)
    write_md_table(CLUSTER_DIR / "edison_clustering_export_v1.md", "Edison clustering export v1", rows, cluster_fields)
    write_xlsx(CLUSTER_DIR / "edison_clustering_export_v1_readable.xlsx", rows, cluster_fields, "clustering")

    write_csv(SENTIMENT_DIR / "edison_sentiment_per_commento_v1.csv", rows, sentiment_fields)
    write_md_table(SENTIMENT_DIR / "edison_sentiment_per_commento_v1.md", "Edison sentiment per commento v1", rows, sentiment_fields)
    write_xlsx(SENTIMENT_DIR / "edison_sentiment_per_commento_v1_readable.xlsx", rows, sentiment_fields, "sentiment")

    cluster_rows, summary = calculate_scores(rows)
    write_score_reports(rows, cluster_rows, summary)
    write_reports(rows, summary)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
