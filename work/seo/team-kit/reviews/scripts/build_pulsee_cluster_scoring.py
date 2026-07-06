#!/usr/bin/env python3
"""Build Pulsee clustering, sentiment, and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - Pulsee.csv"

PROVIDER_KEY = "pulsee"
PROVIDER_NAME = "Pulsee"
VERSION = "v1"
RUN_DATE = date(2026, 6, 2)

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


# Manual annotation against the operational clustering and sentiment guides.
# Raw row 1 is an exact duplicate of raw row 28 and is excluded; row 28 is kept
# because it carries an absolute date and the canonical source URL.
ANNOTATIONS = {
    2: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il cuore del commento e' il risparmio ottenuto passando da Enel Energia a Pulsee e il confronto con offerte piu' economiche.",
        "sentiment_reason": "Esperienza positiva per bolletta scesa da 102 a 70 euro, attenuata dal confronto con offerte piu' convenienti.",
        "pattern_sentiment": "passato da Enel a Pulsee; bolletta 102 a 70 euro; offerte piu' convenienti",
    },
    3: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.30,
        "target_scope": "misto",
        "q_i": 0.75,
        "cluster_reason": "Il commento valuta il prezzo bloccato a 0,16 euro/kWh e lo confronta con offerte sospette.",
        "sentiment_reason": "Valutazione favorevole indiretta: se il prezzo fisso a 0,16 e' corretto, consiglia di non cambiare.",
        "pattern_sentiment": "prezzo bloccato; non ti consiglio di cambiare; attenzione truffe",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.25,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il focus e' il confronto economico con Engie, ritenuta meno cara.",
        "sentiment_reason": "Segnale negativo lieve: il cliente valuta di lasciare Pulsee per un'offerta che sembra costare meno.",
        "pattern_sentiment": "Engie costa meno; provare a passare",
    },
    5: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento chiede opinioni su un'offerta Pulsee con prezzo e costi fissi espliciti; la voltura e' contesto secondario.",
        "sentiment_reason": "Domanda informativa su prezzo e offerta, senza giudizio positivo o negativo.",
        "pattern_sentiment": "offerta Carta giovani; 0,230 euro/kWh; 120 euro anno; che ne pensate",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "La valutazione e' centrata sui costi fissi dell'offerta Pulsee.",
        "sentiment_reason": "Critica moderata: offerta definita non un granche' per costi fissi non bassi.",
        "pattern_sentiment": "non un granche'; costi fissi non bassi",
    },
    7: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il problema riguarda il link/app IO che non rende accessibile la documentazione dell'offerta.",
        "sentiment_reason": "Segnale digitale negativo lieve: link dell'app IO indicato come inesistente.",
        "pattern_sentiment": "documentazione offerta; app IO; inesistente",
    },
    8: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento confronta prezzo indicizzato Pulsee, costi fissi e alternative fisse.",
        "sentiment_reason": "Esperienza diretta positiva per due anni senza problemi, con tariffe indicizzate ancora competitive.",
        "pattern_sentiment": "due anni con Pulsee; mai avuto nessun problema; indicizzato; tutte le indicizzate piu' care",
    },
    9: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "La domanda riguarda come richiedere una tariffa migliore restando con Pulsee.",
        "sentiment_reason": "Domanda pura sul processo di cambio tariffa, senza giudizio.",
        "pattern_sentiment": "passare ad una migliore; loggato; contattandoli",
    },
    10: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": 0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il focus e' il processo di cambio tariffa interno gestito scrivendo a Pulsee.",
        "sentiment_reason": "Segnale positivo concreto: se l'offerta e' migliore, Pulsee aggiorna la tariffa dal mese successivo.",
        "pattern_sentiment": "gli scrivi; stessa offerta del sito; loro eseguono; tariffa aggiornata",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.20,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento motiva il passaggio da Pulsee a Sorgenia con il desiderio di uscire dall'indicizzato.",
        "sentiment_reason": "Negativo lieve: l'indicizzato Pulsee viene percepito come instabile, ma senza disservizio diretto.",
        "pattern_sentiment": "prima avevo indicizzato; in balia delle onde; adesso piu' tranquillo",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.55,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento valuta l'offerta Pulsee con prezzi luce/gas e sconto sulla commercializzazione.",
        "sentiment_reason": "Valutazione positiva: offerta definita veramente buona con prezzi e sconto espliciti.",
        "pattern_sentiment": "0,096 luce; 0,301 gas; commercializzazione 6 euro; veramente buona",
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.65,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento discute prezzo effettivo gas, sconto commercializzazione e prezzo bloccato.",
        "sentiment_reason": "Offerta definita ottima e prezzo gas effettivo comunque molto basso.",
        "pattern_sentiment": "ottima offerta; prezzo bloccato due anni; gas comunque molto basso",
    },
    14: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento valuta lo sconto di commercializzazione Pulsee e lo confronta con Iren.",
        "sentiment_reason": "Positivo lieve: 6 euro per due anni non e' male, ma resta indecisione su fisso/variabile.",
        "pattern_sentiment": "6 euro per due anni; non e' male; indeciso",
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": -0.20,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento valuta la convenienza economica considerando kWh, costi fissi e consumi.",
        "sentiment_reason": "Segnale prudente/negativo lieve: possibili 72 euro annui in piu' e rischio se i consumi non sono controllati.",
        "pattern_sentiment": "8 euro ogni 1000 kWh; 72 euro in piu' all'anno; ti mazzolano",
    },
    16: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.25,
        "cluster_reason": "Il commento riguarda l'indecisione prima di sottoscrivere/switchare verso Pulsee o altri fornitori.",
        "sentiment_reason": "Domanda di follow-up senza giudizio su Pulsee.",
        "pattern_sentiment": "l'hai fatta poi; sto valutando anch'io; indeciso",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.65,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "La scelta di Pulsee e' motivata da prezzo fisso 24 mesi, costo e benefici come loyalty/energimetro.",
        "sentiment_reason": "Giudizio positivo forte: Pulsee scelta come migliore per consumi e interessi dopo confronto con E.ON e Octopus.",
        "pattern_sentiment": "sono passato a Pulsee; migliore scelta; costano poco di piu'; loyalty; energimetro",
    },
    18: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "App, bolletta e digitale",
        "confidence": "media",
        "s_i": 0.10,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento segnala intenzione di switchare e chiede informazioni sull'energimetro.",
        "sentiment_reason": "Intenzione positiva ma senza esperienza conclusa; sentiment vicino al neutro.",
        "pattern_sentiment": "domani switcho; energimetro",
    },
    19: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.20,
        "target_scope": "misto",
        "q_i": 0.75,
        "cluster_reason": "Il commento cita Trustpilot 4,5/5 e confronta la reputazione Pulsee con altri operatori.",
        "sentiment_reason": "Segnale reputazionale positivo indiretto, basato su voto Trustpilot e cashback Amex.",
        "pattern_sentiment": "Trustpilot 4.5/5; allineato ad altri operatori; cashback",
    },
    20: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": 0.70,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il beneficio centrale e' il cambio tariffa a prezzo piu' basso richiesto dall'app Pulsee.",
        "sentiment_reason": "Esperienza diretta molto positiva: cliente da oltre un anno, si trova bene e cambia tariffa dall'app.",
        "pattern_sentiment": "mi trovo bene; nuova tariffa piu' bassa; direttamente dall'app Pulsee",
    },
    21: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "App, bolletta e digitale",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento esprime una valutazione complessiva positiva da cliente pluriennale.",
        "sentiment_reason": "Giudizio diretto positivo: cliente da qualche anno, si trova bene.",
        "pattern_sentiment": "gia' Pulsee da qualche anno; mi trovo bene; addebito bollette su Amex",
    },
    22: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.30,
        "target_scope": "misto",
        "q_i": 1.00,
        "cluster_reason": "Il commento riguarda pagamento/addebito della bolletta su carta e conferma del bonus Amex.",
        "sentiment_reason": "Segnale positivo moderato, ma la soddisfazione riguarda anche Amex e non solo Pulsee.",
        "pattern_sentiment": "ricevero' il bonus; gia' cliente Pulsee; spostato addebito bolletta su carta",
    },
    23: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.45,
        "target_scope": "misto",
        "q_i": 1.00,
        "cluster_reason": "Il problema principale e' la bolletta stimata e la lettura automatica non arrivata.",
        "sentiment_reason": "Disagio negativo moderato: bolletta stimata 300 kW contro 1 kW reale, con responsabilita' indicata anche al distributore.",
        "pattern_sentiment": "passato a Pulsee; bolletta stimata 300 kW; 1 kW reale; distributore non ha fornito lettura",
    },
    24: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "App, bolletta e digitale",
        "confidence": "media",
        "s_i": -0.10,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento riguarda una richiesta all'assistenza con foto del contatore per chiarire un possibile errore.",
        "sentiment_reason": "Preoccupazione lieve: possibile casino con indirizzo contatore, ma Pulsee indica un'azione di assistenza.",
        "pattern_sentiment": "paura casino; assistenza con foto del contatore",
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il nucleo e' la differenza tra prezzo comunicato dal supporto e costo medio visto in bolletta.",
        "sentiment_reason": "Preoccupazione negativa moderata: supporto parla di 0,09/0,12 euro/kWh, bolletta mostra 0,16 euro/kWh medio.",
        "pattern_sentiment": "support ha risposto 0,09; bolletta 0,16; costo medio quota energia",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "misto",
        "q_i": 0.25,
        "cluster_reason": "Il commento e' un giudizio sintetico sul prezzo della bolletta/offerta Pulsee.",
        "sentiment_reason": "Elogio breve ma netto del prezzo, con consiglio di non cambiare.",
        "pattern_sentiment": "prezzo della madonna; non cambiare assolutamente",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.10,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento valuta il fisso Pulsee rispetto al variabile e al nuovo fisso Octopus.",
        "sentiment_reason": "Domanda prudente con lieve segnale positivo per prezzo sotto Octopus, senza giudizio conclusivo.",
        "pattern_sentiment": "passare al fisso; prezzo ancora buono; sotto al nuovo fisso Octopus",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.55,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento valuta prezzi gas e luce Pulsee e la decisione di restare con il fornitore.",
        "sentiment_reason": "Positivo forte: gas a 0,32 e luce a 0,108 lo spingono a continuare con Pulsee.",
        "pattern_sentiment": "gas 0,32; luce 0,108; continuare con loro",
    },
}

EXCLUSIONS = {
    1: "duplicato esatto di pulsee-028; mantenuta la riga con data assoluta 2026-03-05",
}


def norm_text(value: object) -> str:
    return " ".join(str(value or "").split())


def label_sentiment(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_from_date(value: str) -> tuple[float, str]:
    text = norm_text(value).lower()
    if not text:
        return DEFAULT_RECENCY, "data mancante: r_i=0.80"
    if "3 mesi fa" in text:
        return 1.00, "3 mesi fa: ultimi 180 giorni"
    try:
        parsed = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return DEFAULT_RECENCY, f"{text}: data non normalizzata, r_i=0.80"

    age_days = (RUN_DATE - parsed).days
    if age_days <= 180:
        return 1.00, f"{text}: ultimi 180 giorni"
    if age_days <= 270:
        return 0.90, f"{text}: 181-270 giorni"
    if age_days <= 365:
        return 0.80, f"{text}: 271 giorni - 1 anno"
    if age_days <= 730:
        return 0.65, f"{text}: 1-2 anni"
    if age_days <= 1095:
        return 0.50, f"{text}: 2-3 anni"
    return 0.35, f"{text}: oltre 3 anni"


def read_rows() -> list[dict[str, str]]:
    rows = []
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        for raw_row, row in enumerate(reader, start=1):
            padded = row + [""] * 10
            rows.append(
                {
                    "raw_row": raw_row,
                    "TEXT": padded[0],
                    "AUTHOR": padded[1],
                    "PLATFORM": padded[2],
                    "SOURCE_URL": padded[3],
                    "DATE": padded[4],
                    "SOURCE": padded[5],
                    "SOURCE_NOTE": padded[6],
                }
            )
    return rows


def style_sheet(ws) -> None:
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


def write_xlsx(path: Path, sheet_name: str, headers: list[str], rows: list[dict]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(headers)
    for row in rows:
        ws.append([row.get(header, "") for header in headers])
    style_sheet(ws)
    wb.save(path)


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def md_escape(value: object) -> str:
    return str(value).replace("\n", "<br>").replace("|", "\\|")


def write_markdown_table(path: Path, title: str, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("|" + "|".join("---" for _ in headers) + "|\n")
        for row in rows:
            f.write("| " + " | ".join(md_escape(row.get(header, "")) for header in headers) + " |\n")


def build_records() -> tuple[list[dict], list[dict]]:
    clustering_rows = []
    sentiment_rows = []
    for raw in read_rows():
        raw_row = int(raw["raw_row"])
        comment_id = f"{PROVIDER_KEY}-{raw_row:03d}"
        base = {
            "comment_id": comment_id,
            "raw_row": raw_row,
            "fornitore": PROVIDER_NAME,
            "fonte": norm_text(raw["PLATFORM"]).lower(),
            "autore": norm_text(raw["AUTHOR"]) or "anonimo",
            "source_url": raw["SOURCE_URL"],
            "data_commento": norm_text(raw["DATE"]),
            "source": norm_text(raw["SOURCE"]),
            "source_note": norm_text(raw["SOURCE_NOTE"]),
            "commento": raw["TEXT"],
        }

        if raw_row in EXCLUSIONS:
            clustering_rows.append(
                {
                    **base,
                    "cluster_consigliato": "",
                    "cluster": "",
                    "cluster_secondario": "",
                    "cluster_confidence": "",
                    "review_cluster": "false",
                    "excluded": "true",
                    "exclude_reason": EXCLUSIONS[raw_row],
                    "cluster_motivo": "",
                }
            )
            continue

        annotation = ANNOTATIONS.get(raw_row)
        if annotation is None:
            raise RuntimeError(f"Missing annotation for raw row {raw_row}")

        cluster = annotation["cluster"]
        if cluster not in CLUSTERS:
            raise RuntimeError(f"Invalid cluster for raw row {raw_row}: {cluster}")
        r_i, recency_note = recency_from_date(base["data_commento"])
        q_i = float(annotation["q_i"])
        s_i = float(annotation["s_i"])
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        review_cluster = annotation["confidence"] != "alta"
        review_priority = "media" if review_cluster else "bassa"

        cluster_row = {
            **base,
            "cluster_consigliato": cluster,
            "cluster": cluster,
            "cluster_secondario": annotation["secondary"],
            "cluster_confidence": annotation["confidence"],
            "review_cluster": str(review_cluster).lower(),
            "excluded": "false",
            "exclude_reason": "",
            "cluster_motivo": annotation["cluster_reason"],
        }
        sentiment_row = {
            **cluster_row,
            "s_i": s_i,
            "label_sentiment": label_sentiment(s_i),
            "target_scope": annotation["target_scope"],
            "motivazione_sentiment": annotation["sentiment_reason"],
            "pattern_sentiment": annotation["pattern_sentiment"],
            "q_i": q_i,
            "r_i": r_i,
            "w_i": w_i,
            "recency_note": recency_note,
            "review_priority": review_priority,
            "note_review": "",
        }
        clustering_rows.append(cluster_row)
        sentiment_rows.append(sentiment_row)
    return clustering_rows, sentiment_rows


def calculate_scores(sentiment_rows: list[dict]) -> tuple[list[dict], dict]:
    by_cluster = defaultdict(list)
    for row in sentiment_rows:
        by_cluster[row["cluster"]].append(row)

    score_rows = []
    overall = 0.0
    raw_overall = 0.0
    for cluster in CLUSTERS:
        rows = by_cluster[cluster]
        n_k = len(rows)
        sum_w = sum(float(row["w_i"]) for row in rows)
        weighted_sentiment = sum(float(row["w_i"]) * float(row["s_i"]) for row in rows)
        mu_k = weighted_sentiment / sum_w if sum_w and not math.isclose(sum_w, 0) else 0.0
        bonus_raw = B + B * mu_k
        lambda_k = n_k / (n_k + M)
        bonus_k = lambda_k * bonus_raw + (1 - lambda_k) * B
        score_k = 5 + bonus_k
        score_raw = 5 + bonus_raw
        labels = Counter(row["label_sentiment"] for row in rows)
        score_rows.append(
            {
                "cluster": cluster,
                "alpha_k": ALPHA[cluster],
                "n_k": n_k,
                "positivi": labels["positivo"],
                "neutri": labels["neutro"],
                "negativi": labels["negativo"],
                "sum_w_i": round(sum_w, 6),
                "mu_k": round(mu_k, 6),
                "bonus_raw": round(bonus_raw, 6),
                "lambda_k": round(lambda_k, 6),
                "score_k": round(score_k, 6),
                "score_raw_senza_robustezza": round(score_raw, 6),
            }
        )
        overall += ALPHA[cluster] * score_k
        raw_overall += ALPHA[cluster] * score_raw

    label_distribution = Counter(row["label_sentiment"] for row in sentiment_rows)
    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    summary = {
        "provider": PROVIDER_NAME,
        "version": VERSION,
        "generated_at": RUN_DATE.isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(read_rows()),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(read_rows()) - len(sentiment_rows),
        "excluded_reasons": dict(Counter(EXCLUSIONS.values())),
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "raw_senza_robustezza": round(raw_overall, 6),
        "overall": round(overall, 6),
        "cluster_scores": score_rows,
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "label_distribution": dict(label_distribution),
    }
    return score_rows, summary


def build_hypothetical_ranking(pulsee_summary: dict) -> list[dict]:
    # Latest comparison currently used in the workspace:
    # reports/riepilogo_punteggi_fornitori_2026-05-26.md.
    base = [
        ("Octopus Energy", 8.1861, 44, "39/1/4"),
        ("Dolomiti Energia", 7.7043, 28, "20/0/8"),
        ("ENGIE", 7.6113, 49, "33/5/11"),
        ("Sorgenia", 7.4886, 34, "17/0/17"),
        ("MAGIS / AGSM", 7.4132, 31, "14/7/10"),
        ("Illumia v2", 7.4045, 29, "15/1/13"),
        ("Iren", 7.3960, 31, "13/2/16"),
        ("EDISON", 7.3916, 30, "12/3/15"),
        ("Estra", 7.3853, 24, "9/2/13"),
        ("ACEA", 7.3453, 24, "10/0/14"),
        ("A2A", 7.3155, 28, "9/2/17"),
        ("Hera", 7.2053, 44, "9/3/32"),
        ("Enel", 7.1553, 79, "9/23/47"),
        ("Plenitude", 6.5410, 216, "9/69/138"),
    ]
    # Sort from authoritative values instead of preserving historical report order.
    label_distribution = pulsee_summary["label_distribution"]
    pos_neu_neg = (
        f"{label_distribution.get('positivo', 0)}/"
        f"{label_distribution.get('neutro', 0)}/"
        f"{label_distribution.get('negativo', 0)}"
    )
    base.append(
        (
            "Pulsee (ipotesi v1)",
            float(pulsee_summary["overall"]),
            int(pulsee_summary["included_comments"]),
            pos_neu_neg,
        )
    )
    ranked = sorted(base, key=lambda item: item[1], reverse=True)
    return [
        {
            "rank": index,
            "fornitore": provider,
            "commenti": comments,
            "pos_neu_neg": distribution,
            "finale_formula": round(score, 4),
        }
        for index, (provider, score, comments, distribution) in enumerate(ranked, start=1)
    ]


def main() -> None:
    for directory in (CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    clustering_rows, sentiment_rows = build_records()
    score_rows, summary = calculate_scores(sentiment_rows)
    ranking = build_hypothetical_ranking(summary)
    summary["hypothetical_ranking_basis"] = "Confronto locale a 15 fornitori: riepilogo 2026-05-26 + Pulsee v1."
    summary["hypothetical_rank"] = next(row["rank"] for row in ranking if row["fornitore"].startswith("Pulsee"))

    cluster_fields = [
        "comment_id",
        "raw_row",
        "fornitore",
        "fonte",
        "autore",
        "source_url",
        "data_commento",
        "source",
        "source_note",
        "commento",
        "cluster_consigliato",
        "cluster_secondario",
        "cluster_confidence",
        "review_cluster",
        "excluded",
        "exclude_reason",
        "cluster_motivo",
    ]
    sentiment_fields = cluster_fields[:9] + [
        "cluster",
        "cluster_secondario",
        "s_i",
        "label_sentiment",
        "target_scope",
        "motivazione_sentiment",
        "pattern_sentiment",
        "q_i",
        "r_i",
        "w_i",
        "recency_note",
        "review_priority",
        "note_review",
        "commento",
    ]
    score_fields = [
        "cluster",
        "alpha_k",
        "n_k",
        "positivi",
        "neutri",
        "negativi",
        "sum_w_i",
        "mu_k",
        "bonus_raw",
        "lambda_k",
        "score_k",
        "score_raw_senza_robustezza",
    ]

    write_csv(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}.csv", cluster_fields, clustering_rows)
    write_xlsx(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_clustering_{VERSION}",
        cluster_fields,
        clustering_rows,
    )
    write_markdown_table(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}.md",
        f"{PROVIDER_NAME} - Export clustering {VERSION}",
        ["comment_id", "raw_row", "cluster_consigliato", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"],
        clustering_rows,
    )

    write_csv(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.csv", sentiment_fields, sentiment_rows)
    write_xlsx(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_sentiment_{VERSION}",
        sentiment_fields,
        sentiment_rows,
    )
    write_markdown_table(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.md",
        f"{PROVIDER_NAME} - Sentiment e pesi per commento {VERSION}",
        ["comment_id", "cluster", "cluster_secondario", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
    )

    write_csv(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}.csv", score_fields, score_rows)
    write_xlsx(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_score_{VERSION}",
        score_fields,
        score_rows,
    )
    write_markdown_table(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}.md",
        f"{PROVIDER_NAME} - Score cluster {VERSION}",
        score_fields,
        score_rows,
    )

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{VERSION}.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{VERSION}.md").open("w", encoding="utf-8") as f:
        f.write(f"# Punteggio finale {PROVIDER_NAME} {VERSION}\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Overall {PROVIDER_NAME}: **{summary['overall']:.2f}/10**\n")
        f.write(f"- Raw senza robustezza: `{summary['raw_senza_robustezza']:.2f}/10`\n")
        f.write(f"- Posizione ipotetica: **#{summary['hypothetical_rank']} su {len(ranking)}**\n\n")
        f.write("## Conteggi cluster\n\n")
        f.write("| Cluster | Primari | Secondari |\n")
        f.write("|---|---:|---:|\n")
        for cluster in CLUSTERS:
            f.write(
                f"| {cluster} | {summary['primary_cluster_counts'][cluster]} | "
                f"{summary['secondary_cluster_counts'][cluster]} |\n"
            )
        f.write("\n## Score cluster\n\n")
        f.write("| Cluster | n | Score | mu_k | lambda | Positivi | Neutri | Negativi |\n")
        f.write("|---|---:|---:|---:|---:|---:|---:|---:|\n")
        for row in score_rows:
            f.write(
                f"| {row['cluster']} | {row['n_k']} | {row['score_k']:.2f} | "
                f"{row['mu_k']:.4f} | {row['lambda_k']:.4f} | {row['positivi']} | "
                f"{row['neutri']} | {row['negativi']} |\n"
            )
        f.write("\n## Classifica ipotetica\n\n")
        f.write("| Rank | Fornitore | Commenti | Pos/Neu/Neg | Finale formula |\n")
        f.write("|---:|---|---:|---:|---:|\n")
        for row in ranking:
            f.write(
                f"| {row['rank']} | {row['fornitore']} | {row['commenti']} | "
                f"{row['pos_neu_neg']} | {row['finale_formula']:.2f} |\n"
            )

    validation = f"""# Input validation - {PROVIDER_NAME} {VERSION}

## Input

- File: `{RAW_CSV.relative_to(ROOT)}`
- Righe dati lette: {summary['raw_rows']}
- Commenti inclusi nel calcolo: {summary['included_comments']}
- Commenti esclusi: {summary['excluded_comments']}

## Esclusioni

- `pulsee-001`: duplicato esatto di `pulsee-028`; mantenuta la riga con data assoluta `2026-03-05`.

## Assunzioni

- La colonna `N.` contiene la data o una data relativa; per `3 mesi fa` sarebbe stato usato `r_i = 1.00`, ma la riga e' esclusa come duplicato.
- Le righe domanda non off-topic sono incluse con sentiment neutro o quasi neutro e qualita' ridotta, perche' parlano di offerta, cambio tariffa, pagamento o switch Pulsee.
- I cluster secondari sono usati per audit/editoriale e non entrano nel calcolo dello score.
- La posizione e' ipotetica: Pulsee e' stata inserita nel confronto locale piu' recente senza aggiornare i file combinati globali.
"""
    (REPORTS_DIR / f"input-validation-{PROVIDER_KEY}-{VERSION}.md").write_text(validation, encoding="utf-8")

    source_log = f"""# Source log - {PROVIDER_NAME} {VERSION}

## Fonte primaria

- `{RAW_CSV.relative_to(ROOT)}`

## Output generati

- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{VERSION}.md`
- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{VERSION}.csv`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.md`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.csv`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{VERSION}.md`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{VERSION}.csv`
- `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_{VERSION}.md`
- `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_{VERSION}.json`
- `reports/input-validation-{PROVIDER_KEY}-{VERSION}.md`

## Metodo

- `instructions/linee_guida_clustering_commenti_fornitori.md`
- `instructions/linee_guida_sentiment_fornitori.md`
- `instructions/metodo_punteggio_commenti_operativo.md`
"""
    (REPORTS_DIR / f"source-log-{PROVIDER_KEY}-{VERSION}.md").write_text(source_log, encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
