#!/usr/bin/env python3
"""Build Illumia clustering, sentiment, and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - ILLUMIA.csv"

CLUSTER_DIR = ROOT / "runs/illumia/clustering"
SENTIMENT_DIR = ROOT / "runs/illumia/sentiment"
SCORING_DIR = ROOT / "runs/illumia/scoring"
REPORTS_DIR = ROOT / "reports"

PROVIDER = "ILLUMIA"
VERSION = "v2"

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


ANNOTATIONS = {
    1: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "media",
        "s_i": -0.85,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "La fornitura tolta senza preavviso e' il disservizio principale; il centralino e' tema secondario.",
        "sentiment_reason": "Centralino scortese e interruzione della fornitura senza preavviso.",
    },
    2: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": -0.70,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il cuore del commento e' l'aumento dell'80% rispetto al vecchio contratto.",
        "sentiment_reason": "Aumento dell'80% e rifiuto esplicito di tornare con il fornitore.",
    },
    3: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.70,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Esperienza pluriennale positiva con Illumia, con confronto economico sul vecchio fornitore.",
        "sentiment_reason": "Cliente dal 2015, giudizio positivo e confronto favorevole con ex fornitore.",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": 0.25,
        "target_scope": "indiretto",
        "q_i": 1.00,
        "cluster_reason": "Valutazione centrata sul prezzo dell'offerta fotovoltaico, con attenzione secondaria ad allaccio e pratiche.",
        "sentiment_reason": "Offerta definita interessante e sotto mercato, ma con cautele su installatore e post-vendita.",
    },
    5: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.25,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Gli errori del sito impediscono di concludere la sottoscrizione.",
        "sentiment_reason": "Sottoscrizione non conclusa per errori del sito, pur con prezzo Illumia leggermente migliore.",
    },
    6: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.60,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento cita il servizio clienti che ha gestito la richiesta; il vantaggio tariffario e' secondario.",
        "sentiment_reason": "Servizio clienti efficace e blocco prezzo a tre anni percepito come grande vantaggio.",
    },
    7: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": 0.70,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Passaggio a Illumia completato online senza intoppi e con contratti ricevuti subito.",
        "sentiment_reason": "Switch online riuscito senza problemi, con contratti arrivati il giorno dopo.",
    },
    8: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Cambio motivato dal prezzo fisso a tre anni e dal confronto con PUN e vecchia tariffa.",
        "sentiment_reason": "Scelta Illumia per tariffa bloccata e prezzo competitivo rispetto al PUN.",
    },
    9: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.65,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il tema dominante sono le due chiamate al servizio clienti durante l'attivazione.",
        "sentiment_reason": "Risposte brusche, chiamate chiuse e partenza con il piede sbagliato.",
    },
    10: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "r_i": 0.50,
        "recency_note": "3 anni fa: fascia 2-3 anni.",
        "cluster_reason": "Rettifica contestata, mail, operatori e recupero crediti rendono centrale l'assistenza/reclamo.",
        "sentiment_reason": "Contestazione non risolta e recupero crediti ripetuto per importo ritenuto non dovuto.",
    },
    11: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": -0.20,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il problema e' capire calcoli e struttura della bolletta/contratto STG.",
        "sentiment_reason": "Costo e contratto percepiti come difficili da capire, senza disservizio grave.",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.90,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il nucleo e' la bolletta elevata dopo chiusura contratto, con lunga contestazione.",
        "sentiment_reason": "Fornitore sconsigliato, tre anni di lite e bollette giudicate sproporzionate.",
    },
    13: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.95,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Telemarketing aggressivo, sospetto di truffa e riferimento a sanzioni sono temi reputazionali.",
        "sentiment_reason": "Contratto telefonico a persona anziana, sospetto truffa e telemarketing aggressivo.",
    },
    14: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.30,
        "target_scope": "indiretto",
        "q_i": 0.25,
        "cluster_reason": "Il commento parla di reputazione online e affidabilita' percepita dalle recensioni.",
        "sentiment_reason": "Recensioni verificate descritte come positive, ma senza esperienza diretta.",
    },
    15: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.35,
        "target_scope": "misto",
        "q_i": 0.25,
        "cluster_reason": "Giudizio di affidabilita' complessiva, dichiarato da persona legata al fornitore.",
        "sentiment_reason": "Affidabilita' esplicita, con possibile bias dichiarato per rapporto lavorativo.",
    },
    16: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.55,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Valutazione complessiva positiva senza tema operativo specifico.",
        "sentiment_reason": "Giudizio diretto molto positivo, anche se breve e poco dettagliato.",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "media",
        "s_i": 0.20,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il tema prevalente e' la tariffa piu' alta dopo scadenza contratto se non si seguono le offerte.",
        "sentiment_reason": "Esperienza positiva della madre, ridotta dal rischio di tariffa piu' alta a contratto scaduto.",
    },
    18: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.55,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Giudizio generale molto positivo senza dettagli di categoria.",
        "sentiment_reason": "Esperienza diretta descritta come molto positiva, ma senza dettagli concreti.",
    },
    19: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "media",
        "s_i": -0.70,
        "target_scope": "diretto",
        "q_i": 0.25,
        "cluster_reason": "Accusa generica di essere stato fregato e invito a lasciar perdere.",
        "sentiment_reason": "Accusa diretta e consiglio netto di evitare il fornitore, senza dettagli.",
    },
    20: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.90,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Risarcimento atteso, email/call center senza risposta e addebiti errati sono reclamo e assistenza.",
        "sentiment_reason": "Mesi senza risposte, risarcimento di migliaia di euro e addebiti errati continui.",
    },
    21: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.95,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Finta identita', promessa di risparmio e denuncia sono accuse reputazionali forti.",
        "sentiment_reason": "Accusa di chiamata ingannevole, bolletta raddoppiata e riferimento a denuncia.",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "secondary": "App, bolletta e digitale",
        "confidence": "media",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "La domanda riguarda correttezza di importo, kWh, potenza e totale in bolletta.",
        "sentiment_reason": "Domanda informativa sulla prima bolletta STG, senza giudizio esplicito.",
    },
    23: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": -0.25,
        "target_scope": "misto",
        "q_i": 0.25,
        "cluster_reason": "Valutazione economica sintetica: Illumia per condominio percepita un poco cara.",
        "sentiment_reason": "Prezzo percepito come un poco caro, senza esperienza o dettagli ulteriori.",
    },
    24: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.75,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "La richiesta di subentro rifiutata e' il processo operativo principale; la mancata comunicazione e' secondaria.",
        "sentiment_reason": "Subentro rifiutato senza comunicazione proattiva e decisione di cambiare fornitore.",
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": 0.55,
        "target_scope": "misto",
        "q_i": 0.50,
        "cluster_reason": "Il commento valuta convenienza delle offerte fisse Illumia e delle Flex.",
        "sentiment_reason": "Offerte fisse definite un grande affare e Flex giudicate molto buone, con cautela sulla sottoscrivibilita'.",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "indiretto",
        "q_i": 0.50,
        "cluster_reason": "La raccomandazione riguarda l'offerta a prezzo fisso per luce e gas per tre anni.",
        "sentiment_reason": "Consiglio positivo sull'offerta a prezzo fisso, ma formulato come proposta da valutare.",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": 0.45,
        "target_scope": "misto",
        "q_i": 0.75,
        "cluster_reason": "Il commento entra nel dettaglio di spread, CCV, sconto e tetto massimo dell'offerta.",
        "sentiment_reason": "Prodotto definito non male, con condizioni economiche descritte come competitive.",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Esperienza diretta con prezzi luce/gas, costi fissi, consulente e condizioni trasparenti.",
        "sentiment_reason": "Cliente soddisfatta, contratto chiaro, condizioni trasparenti e prezzo piu' conveniente del precedente gestore.",
    },
    29: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il punto centrale e' il preventivo Illumia molto piu' basso rispetto a un'offerta simile in zona.",
        "sentiment_reason": "Prezzo definito allettante, ma con tono prudente e non pienamente convinto.",
    },
}


def label_sentiment(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_from_text(text: str) -> tuple[float, str]:
    text = (text or "").strip().lower()
    if not text:
        return DEFAULT_RECENCY, "data mancante nel CSV: usato default 0.80"
    if "mese" in text or "mesi" in text:
        try:
            n = int(text.split()[0])
        except (ValueError, IndexError):
            n = 0
        if n <= 5:
            return 1.00, f"{text}: ultimi 180 giorni"
        return 0.90, f"{text}: fascia 181-270 giorni"
    if "1 anno" in text:
        return 0.65, "1 anno fa: fascia 1-2 anni"
    if "2 anni" in text:
        return 0.50, "2 anni fa: fascia 2-3 anni"
    if "3 anni" in text:
        return 0.50, "3 anni fa: fascia 2-3 anni"
    return DEFAULT_RECENCY, f"{text}: non mappata, usato default 0.80"


def safe_cell(row: dict[str, str], key: str) -> str:
    return (row.get(key) or "").strip()


def read_rows() -> list[dict[str, str]]:
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != len(ANNOTATIONS):
        raise ValueError(f"Expected {len(ANNOTATIONS)} rows, found {len(rows)}")
    return rows


def build_records(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    records = []
    for raw_row, row in enumerate(rows, 1):
        annotation = ANNOTATIONS[raw_row]
        r_i, recency_note = recency_from_text(safe_cell(row, "data"))
        r_i = annotation.get("r_i", r_i)
        recency_note = annotation.get("recency_note", recency_note)
        q_i = annotation["q_i"]
        s_i = annotation["s_i"]
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        record = {
            "comment_id": f"illumia-{raw_row:03d}",
            "fornitore": PROVIDER,
            "raw_row": raw_row,
            "fonte": safe_cell(row, "PLATFORM").lower(),
            "autore": safe_cell(row, "AUTHOR") or "anonimo",
            "source_url": safe_cell(row, "SOURCE_URL"),
            "data_commento": safe_cell(row, "data"),
            "commento": safe_cell(row, "TEXT"),
            "cluster_consigliato": annotation["cluster"],
            "cluster_secondario": annotation["secondary"],
            "cluster_confidence": annotation["confidence"],
            "review_cluster": annotation["confidence"] == "bassa",
            "excluded": False,
            "exclude_reason": "",
            "cluster_motivo": annotation["cluster_reason"],
            "cluster": annotation["cluster"],
            "s_i": s_i,
            "label_sentiment": label_sentiment(s_i),
            "target_scope": annotation["target_scope"],
            "motivazione_sentiment": annotation["sentiment_reason"],
            "q_i": q_i,
            "r_i": r_i,
            "w_i": w_i,
            "recency_note": recency_note,
            "review_priority": "media" if annotation["confidence"] == "media" else "bassa",
            "note_review": "",
        }
        records.append(record)
    return records


def write_csv(path: Path, records: list[dict[str, object]], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


def write_xlsx(path: Path, records: list[dict[str, object]], fields: list[str]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "export"
    ws.append(fields)
    for record in records:
        ws.append([record.get(field, "") for field in fields])
    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    widths = {
        "A": 14,
        "B": 12,
        "C": 8,
        "D": 12,
        "E": 24,
        "F": 36,
        "G": 14,
        "H": 80,
    }
    for col_idx, field in enumerate(fields, 1):
        letter = get_column_letter(col_idx)
        ws.column_dimensions[letter].width = widths.get(letter, 22 if len(field) < 24 else 32)
    ws.freeze_panes = "A2"
    wb.save(path)


def md_escape(value: object) -> str:
    return str(value).replace("\n", "<br>").replace("|", "\\|")


def write_md_table(path: Path, title: str, records: list[dict[str, object]], fields: list[str]) -> None:
    lines = [f"# {title}", ""]
    lines.append("| " + " | ".join(fields) + " |")
    lines.append("|" + "|".join("---" for _ in fields) + "|")
    for record in records:
        lines.append("| " + " | ".join(md_escape(record.get(field, "")) for field in fields) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def calculate_scores(records: list[dict[str, object]]) -> tuple[list[dict[str, object]], dict[str, object]]:
    by_cluster: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record in records:
        if not record["excluded"]:
            by_cluster[str(record["cluster"])].append(record)

    score_rows = []
    overall = 0.0
    for cluster in CLUSTERS:
        cluster_records = by_cluster[cluster]
        n_k = len(cluster_records)
        sum_w = sum(float(r["w_i"]) for r in cluster_records)
        weighted_sentiment = sum(float(r["w_i"]) * float(r["s_i"]) for r in cluster_records)
        mu_k = weighted_sentiment / sum_w if sum_w else 0.0
        bonus_raw = B + 2.5 * mu_k
        lambda_k = n_k / (n_k + 10)
        bonus_k = lambda_k * bonus_raw + (1 - lambda_k) * B
        score_k = 5 + bonus_k
        score_raw_no_robustezza = 5 + bonus_raw
        alpha = ALPHA[cluster]
        overall += alpha * score_k
        labels = Counter(str(r["label_sentiment"]) for r in cluster_records)
        score_rows.append(
            {
                "cluster": cluster,
                "alpha_k": alpha,
                "n_k": n_k,
                "positivi": labels["positivo"],
                "neutri": labels["neutro"],
                "negativi": labels["negativo"],
                "sum_w": round(sum_w, 6),
                "mu_k": round(mu_k, 6),
                "bonus_raw": round(bonus_raw, 6),
                "lambda_k": round(lambda_k, 6),
                "score_k": round(score_k, 6),
                "score_raw_no_robustezza": round(score_raw_no_robustezza, 6),
            }
        )
    summary = {
        "provider": PROVIDER,
        "version": VERSION,
        "overall": round(overall, 6),
        "total_valid_comments": sum(row["n_k"] for row in score_rows),
        "parameters": {"B": B, "m": 10, "default_recency": DEFAULT_RECENCY},
        "cluster_scores": score_rows,
    }
    return score_rows, summary


def write_count_report(records: list[dict[str, object]]) -> None:
    primary = Counter(str(r["cluster"]) for r in records if not r["excluded"])
    secondary = Counter(str(r["cluster_secondario"]) for r in records if not r["excluded"] and r["cluster_secondario"])
    lines = [
        f"# Illumia input validation {VERSION}",
        "",
        "Input analizzato: `data/raw/commenti social fornitori - ILLUMIA.csv`.",
        "",
        f"Commenti validi inclusi: {sum(primary.values())}.",
        "Commenti esclusi: 0.",
        "",
        "## Conteggi cluster",
        "",
        "| cluster | primari | secondari |",
        "|---|---:|---:|",
    ]
    for cluster in CLUSTERS:
        lines.append(f"| {cluster} | {primary[cluster]} | {secondary[cluster]} |")
    lines.extend(
        [
            "",
            "Assunzioni principali:",
            "- righe senza data: `r_i = 0.80` come da metodo operativo;",
            "- `3 anni fa`: trattato in fascia 2-3 anni (`r_i = 0.50`);",
            "- commenti indiretti o senza esperienza diretta inclusi con `q_i` ridotto, non esclusi, perche' riferiti a Illumia;",
            "- `cluster_secondario` valorizzato solo quando il secondo tema e' forte e utilizzabile per fallback editoriale.",
        ]
    )
    (REPORTS_DIR / f"input-validation-illumia-{VERSION}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    for directory in (CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    records = build_records(read_rows())

    clustering_fields = [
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

    write_csv(CLUSTER_DIR / f"illumia_clustering_export_{VERSION}.csv", records, clustering_fields)
    write_xlsx(CLUSTER_DIR / f"illumia_clustering_export_{VERSION}_readable.xlsx", records, clustering_fields)
    write_md_table(CLUSTER_DIR / f"illumia_clustering_export_{VERSION}.md", f"Illumia clustering export {VERSION}", records, clustering_fields)

    write_csv(SENTIMENT_DIR / f"illumia_sentiment_per_commento_{VERSION}.csv", records, sentiment_fields)
    write_xlsx(SENTIMENT_DIR / f"illumia_sentiment_per_commento_{VERSION}_readable.xlsx", records, sentiment_fields)
    write_md_table(SENTIMENT_DIR / f"illumia_sentiment_per_commento_{VERSION}.md", f"Illumia sentiment per commento {VERSION}", records, sentiment_fields)

    score_rows, summary = calculate_scores(records)
    write_csv(SCORING_DIR / f"illumia_score_cluster_{VERSION}.csv", score_rows, score_fields)
    write_xlsx(SCORING_DIR / f"illumia_score_cluster_{VERSION}_readable.xlsx", score_rows, score_fields)
    write_md_table(SCORING_DIR / f"illumia_score_cluster_{VERSION}.md", f"Illumia score cluster {VERSION}", score_rows, score_fields)
    (SCORING_DIR / f"punteggio_finale_illumia_{VERSION}.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (SCORING_DIR / f"punteggio_finale_illumia_{VERSION}.md").write_text(
        "\n".join(
            [
                f"# Punteggio finale Illumia {VERSION}",
                "",
                f"- Commenti validi: {summary['total_valid_comments']}",
                f"- Overall: {summary['overall']:.3f}/10",
                "- Parametri: `B=2.5`, `m=10`, pesi cluster standard.",
                "",
                f"Vedi `illumia_score_cluster_{VERSION}.md` per il dettaglio cluster.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    write_count_report(records)

    primary = Counter(str(r["cluster"]) for r in records if not r["excluded"])
    secondary = Counter(str(r["cluster_secondario"]) for r in records if not r["excluded"] and r["cluster_secondario"])
    print("Commenti validi:", sum(primary.values()))
    for cluster in CLUSTERS:
        print(f"{cluster}: primari={primary[cluster]} secondari={secondary[cluster]}")


if __name__ == "__main__":
    main()
