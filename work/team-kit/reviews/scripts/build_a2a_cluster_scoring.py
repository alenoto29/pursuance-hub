#!/usr/bin/env python3
"""Build A2A clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - A2A.csv"

PROVIDER_KEY = "a2a"
PROVIDER_NAME = "A2A"
OUTPUT_VERSION = "v1"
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
# Raw row 7 is an exact duplicate of raw row 9; row 9 is kept because it carries
# the relative date. Raw row 15 is a near duplicate of row 14 from the same author.
ANNOTATIONS = {
    1: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il cuore del commento è l'accusa su privacy, marketing aggressivo e fiducia dopo la disdetta.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa forte di cessione del numero e spam telefonico attribuito ad A2A.",
        "pattern_sentiment": "marketing selvaggio; spam; grande azienda seria; faccia tosta",
        "review_priority": "alta",
    },
    2: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "La domanda riguarda la tenuta del prezzo bloccato e il possibile aumento dopo un anno.",
        "s_i": -0.10,
        "target_scope": "diretto",
        "motivazione_sentiment": "Domanda con lieve preoccupazione sui rincari, senza esperienza negativa dichiarata.",
        "pattern_sentiment": "prezzo bloccato; aumentano tutto",
        "review_priority": "media",
    },
    3: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema principale è il cambio di contratto/tariffa senza comunicazione chiara.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte: incompetenza e cambio contratto da tutelato a libero senza avviso.",
        "pattern_sentiment": "incompetenti; cambiato contratto; senza dirmelo",
        "review_priority": "alta",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è l'importo della prima bolletta gas dopo subentro.",
        "s_i": -0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Tono negativo moderato per una prima bolletta da 156 euro con riscaldamento spento.",
        "pattern_sentiment": "prima bolletta; subentro; 156 euro; riscaldamento spento",
        "review_priority": "media",
    },
    5: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento esprime sfiducia generale e accusa A2A di opacità e disonestà.",
        "s_i": -0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio diretto molto negativo: opaca e disonesta.",
        "pattern_sentiment": "opaca; disonesta; assolutamente Octopus",
        "review_priority": "alta",
    },
    6: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Valutazione complessiva su dimensione aziendale e anno senza problemi, poi passaggio ad altri fornitori.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza diretta positiva per un anno senza problemi, attenuata dal successivo cambio fornitore.",
        "pattern_sentiment": "gigante; avuta per un anno; senza nessun problema; poi passato",
        "review_priority": "media",
    },
    9: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il beneficio prevalente è esperienza pluriennale con assistenza ottima e offerte concorrenziali.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza pluriennale molto positiva: offerte concorrenziali e assistenza ottima e veloce.",
        "pattern_sentiment": "per anni; molto bene; offerte concorrenziali; assistenza ottima",
        "review_priority": "bassa",
    },
    10: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema riguarda l'app che richiede contratto e carta prima di mostrare la mappa/prodotto.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica concreta all'esperienza digitale: dati e carta richiesti prima di vedere il prodotto.",
        "pattern_sentiment": "app; contratto; carta di credito; vedere la mappa",
        "review_priority": "media",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento discute il livello della bolletta e consumi annui, con contesto fotovoltaico.",
        "s_i": 0.10,
        "target_scope": "misto",
        "motivazione_sentiment": "Dato perlopiù informativo su bolletta più bassa, senza giudizio diretto forte su A2A.",
        "pattern_sentiment": "bolletta più bassa; fotovoltaico; kWh annui; euro annui",
        "review_priority": "media",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio è centrato sul prezzo al kWh e sulla competitività rispetto a Electrip.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica: prezzi al kWh troppo alti e competitor indicato come migliore.",
        "pattern_sentiment": "prezzi al kWh troppo alti; meglio Electrip",
        "review_priority": "media",
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Nonostante il digitale apprezzato, il tema prevalente è il prezzo al kWh giudicato folle.",
        "s_i": -0.60,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte al prezzo al kWh, pur riconoscendo comodità e tecnologia.",
        "pattern_sentiment": "tutto bellissimo; prezzo al kWh folle; troppo alto",
        "review_priority": "media",
    },
    14: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento accusa A2A di inviare bollette senza contratto regolare e mette in dubbio la serietà.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa grave: bollette senza contratto regolare e società definita non seria.",
        "pattern_sentiment": "bollette senza contratto; non seri",
        "review_priority": "alta",
    },
    16: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il tema principale è l'abbonamento da 200 kWh a 85 euro, con nota secondaria su clausola poco chiara.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva sull'abbonamento già usato senza problemi, attenuata da clausola non chiara.",
        "pattern_sentiment": "200kWh a 85 euro; tutto ok; senza problemi; clausola non chiara",
        "review_priority": "media",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valorizza i migliori abbonamenti e investimenti sulla produzione di energia.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo su abbonamenti e investimenti, con tono favorevole.",
        "pattern_sentiment": "migliori abbonamenti; investendo molto; energia",
        "review_priority": "bassa",
    },
    18: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento parla direttamente del funzionamento dell'applicazione.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica esplicita: applicazione da migliorare molto e funzionamento scarso.",
        "pattern_sentiment": "deve migliorare molto; applicazione; funziona malino",
        "review_priority": "media",
    },
    19: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Dopo l'attivazione, il tema principale è la bolletta mensile percepita come troppo alta.",
        "s_i": -0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Preoccupazione negativa moderata per 80 euro al mese in monolocale.",
        "pattern_sentiment": "attivato utenza; 80 euro al mese; molto di più",
        "review_priority": "media",
    },
    20: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento racconta il passaggio recente ad A2A Business con codice amico applicato correttamente.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo concreto: codice amico funzionante e costo di commercializzazione ridotto.",
        "pattern_sentiment": "codice amico; ridotto costo di commercializzazione; funzionava",
        "review_priority": "bassa",
    },
    21: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è la risoluzione della bolletta errata tramite una telefonata.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva: bolletta stratosferica stornata e importo corretto emesso in una telefonata.",
        "pattern_sentiment": "plauso; stornata; importo corretto; una telefonata",
        "review_priority": "bassa",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento critica la rimozione anticipata di offerte vantaggiose e a prezzo bloccato.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica molto forte su offerte tolte prima della validità dichiarata e invito a salvarsi.",
        "pattern_sentiment": "toglie offerte vantaggiose; prezzo bloccato; mucche da mungere; salvi chi può",
        "review_priority": "alta",
    },
    23: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento difende A2A da accuse ritenute non documentate, usando una fattura personale come esempio.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Difesa moderata di A2A: fattura personale ritenuta simile al tutelato e critica alle accuse leggere.",
        "pattern_sentiment": "fattura mercato tutelato; discriminazione alla leggera",
        "review_priority": "media",
    },
    24: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento è un giudizio reputazionale sintetico su chiarezza e onestà.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio negativo netto: poco chiari e disonesti, con invito a cambiare.",
        "pattern_sentiment": "poco chiari; disonesti; cambia",
        "review_priority": "alta",
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema è il costo, con consiglio di guardare altri fornitori.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica forte: A2A definita carissima e alternative consigliate.",
        "pattern_sentiment": "carissima; portale offerte; altri fornitori",
        "review_priority": "alta",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento usa un giudizio generale negativo ma lo motiva soprattutto con spesa e confronto economico.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Molto negativo: peggior gestore, spesa elevata anche con tariffa agevolata e risparmio di due terzi altrove.",
        "pattern_sentiment": "peggior gestore; spendevo l'ira di dio; spendo un terzo",
        "review_priority": "alta",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento riguarda esclusivamente i costi di commercializzazione.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica netta: costi di commercializzazione definiti altissimi.",
        "pattern_sentiment": "costi di commercializzazione altissimi",
        "review_priority": "media",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta spese fisse e risparmio ottenibile cambiando fornitore.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte ai 20 euro mensili di spese fisse e consiglio di cambiare per risparmiare.",
        "pattern_sentiment": "20 euro mese; spese fisse; allucinante; risparmiare cambiando",
        "review_priority": "alta",
    },
    29: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il nucleo del commento sono importi, insoluti, CMOR e bollette percepite come anomale.",
        "s_i": -0.95,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: costi elevati, insoluto, incompetenza, sollecito prima della bolletta e invito a stare lontani.",
        "pattern_sentiment": "pessima esperienza; 1000 euro; insoluto; incompetenza; stateci lontano; mai più",
        "review_priority": "alta",
    },
    30: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento difende la società e contrappone esperienze positive a un'accusa non verificata.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza personale positiva con fattura giudicata stupenda e difesa esplicita di A2A.",
        "pattern_sentiment": "esperienza diretta; bellissima fattura; fattura stupenda; esperienze positive",
        "review_priority": "media",
    },
    31: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio positivo riguarda direttamente la tariffa.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Elogio breve ma netto: tariffa ottima e A2A indicata tra i top.",
        "pattern_sentiment": "ottima tariffa; top",
        "review_priority": "bassa",
    },
}

EXCLUSIONS = {
    7: "duplicato esatto di a2a-009; mantenuta la riga con data relativa",
    8: "riga vuota",
    15: "duplicato quasi identico di a2a-014 dello stesso autore",
}


def norm_text(value: str | None) -> str:
    return " ".join((value or "").split())


def label_from_score(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_from_relative(value: str | None) -> tuple[float, str]:
    text = norm_text(value).lower()
    if not text:
        return DEFAULT_RECENCY, "data mancante: r_i=0.80"
    month_match = re.search(r"(\d+)\s*mes", text)
    if month_match:
        months = int(month_match.group(1))
        if months <= 6:
            return 1.00, f"{text}: ultimi 180 giorni"
        if months <= 9:
            return 0.90, f"{text}: 181-270 giorni"
        return 0.80, f"{text}: 271 giorni - 1 anno"
    year_match = re.search(r"(\d+)\s*ann", text)
    if year_match:
        years = int(year_match.group(1))
        if years <= 1:
            return 0.65, f"{text}: 1-2 anni"
        if years <= 2:
            return 0.50, f"{text}: 2-3 anni"
        return 0.35, f"{text}: oltre 3 anni"
    return DEFAULT_RECENCY, f"{text}: data relativa non normalizzata, r_i=0.80"


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|noi|ho|sono|ero|avevo|avuto|uso|utilizzata|contratto|"
        r"fornitura|utenza|bolletta|fattura|casa|cliente|dipendente|esperienza|pagavo|pagare)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|cmor|bolletta|fattura|mese|anno|giorno|app|mappa|"
        r"carta di credito|call center|telefonata|tariffa|offerta|contratto|prezzo|"
        r"commercializzazione|voltura|subentro|fotovoltaico|0[,.]\d+|\b\d+[,.]?\d*\b)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(disdett|ricevo|cambiat|attivato|pagare|pagavo|passato|utilizzata|stornata|emessa|"
        r"tolgie|tolgono|ridotto|funzionava|funziona|mandano|ricevuta|insoluto|sollecito|"
        r"spendo|spendevo|risparmiare|stateci lontano|mai più|senza problemi)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(conviene|carissima|troppo alti|folle|migliori|ottima tariffa|top|cambia|"
        r"altri fornitori|meglio|risparmiare|stare lontani|stateci lontano|salvi chi può|"
        r"prezzo|costo|tariffa|offerta|spese fisse|commercializzazione|competitiva)",
        lower,
    )))
    q = (d1 + d2 + d3 + d4) / 4
    return d1, d2, d3, d4, q, f"d1={d1}, d2={d2}, d3={d3}, d4={d4}"


def read_raw_rows() -> list[dict]:
    rows = []
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        next(reader)
        for raw_row, row in enumerate(reader, start=1):
            padded = row + [""] * (6 - len(row))
            rows.append({
                "raw_row": raw_row,
                "TEXT": padded[0],
                "AUTHOR": padded[1],
                "PLATFORM": padded[2],
                "SOURCE_URL": padded[3],
                "N": padded[4],
                "DATE_NOTE": padded[5],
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


def main() -> None:
    for directory in [CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR]:
        directory.mkdir(parents=True, exist_ok=True)

    raw_rows = read_raw_rows()
    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw in raw_rows:
        raw_row = int(raw["raw_row"])
        text = raw["TEXT"]
        comment_id = f"{PROVIDER_KEY}-{raw_row:03d}"
        base = {
            "comment_id": comment_id,
            "raw_row": raw_row,
            "fornitore": PROVIDER_NAME,
            "platform": norm_text(raw["PLATFORM"]).lower(),
            "author": norm_text(raw["AUTHOR"]) or "anonimo",
            "source_url": raw["SOURCE_URL"],
            "source_date_note": raw["DATE_NOTE"],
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

        annotation = ANNOTATIONS.get(raw_row)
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

        cluster = annotation["cluster"]
        if cluster not in CLUSTERS:
            raise RuntimeError(f"Invalid cluster at raw row {raw_row}: {cluster}")
        score = float(annotation["s_i"])
        d1, d2, d3, d4, q_i, q_note = q_indicators(text)
        r_i, r_note = recency_from_relative(raw["DATE_NOTE"])
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i

        included_cluster_row = {
            **base,
            "cluster": cluster,
            "cluster_confidence": annotation["cluster_confidence"],
            "cluster_secondario": annotation["cluster_secondario"],
            "cluster_motivo": annotation["cluster_motivo"],
            "review_cluster": "true" if annotation["cluster_confidence"] != "alta" else "false",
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
            "r_note": r_note,
        })

    cluster_headers = [
        "comment_id", "raw_row", "fornitore", "platform", "author", "source_url",
        "source_date_note", "cluster", "cluster_confidence", "cluster_secondario",
        "cluster_motivo", "review_cluster", "excluded", "exclude_reason", "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i", "label_sentiment", "target_scope", "motivazione_sentiment",
        "pattern_sentiment", "review_priority", "d1_esperienza_diretta",
        "d2_dettaglio_verificabile", "d3_esito_concreto", "d4_utilita_decisionale",
        "q_i", "r_i", "w_i", "q_note", "r_note", "commento",
    ]

    write_csv(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}.csv", cluster_headers, clustering_rows)
    write_xlsx(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_clustering_{OUTPUT_VERSION}",
        cluster_headers,
        clustering_rows,
    )
    write_markdown_table(
        CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}.md",
        ["comment_id", "raw_row", "cluster", "cluster_secondario", "cluster_confidence", "excluded", "exclude_reason", "commento"],
        clustering_rows,
        f"{PROVIDER_NAME} - Export clustering {OUTPUT_VERSION}",
    )

    write_csv(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}.csv", sentiment_headers, sentiment_rows)
    write_xlsx(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_sentiment_{OUTPUT_VERSION}",
        sentiment_headers,
        sentiment_rows,
    )
    write_markdown_table(
        SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}.md",
        ["comment_id", "cluster", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        f"{PROVIDER_NAME} - Sentiment e pesi per commento {OUTPUT_VERSION}",
    )

    by_cluster = defaultdict(list)
    for row in sentiment_rows:
        by_cluster[row["cluster"]].append(row)

    scoring_rows = []
    overall = 0.0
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
    write_csv(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.csv", score_headers, scoring_rows)
    write_xlsx(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}",
        score_headers,
        scoring_rows,
    )
    write_markdown_table(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.md",
        score_headers,
        scoring_rows,
        f"{PROVIDER_NAME} - Score cluster {OUTPUT_VERSION}",
    )

    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    label_distribution = Counter(row["label_sentiment"] for row in sentiment_rows)
    target_distribution = Counter(row["target_scope"] for row in sentiment_rows)

    summary = {
        "provider": PROVIDER_NAME,
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "recency_rule": "usate note tipo '2 mesi fa', '2 anni fa' e '3 anni fa' quando presenti; data mancante: r_i=0.80",
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "overall": round(overall, 4),
        "cluster_scores": scoring_rows,
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "label_distribution": dict(label_distribution),
        "target_scope_distribution": dict(target_distribution),
    }

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.md").open("w", encoding="utf-8") as f:
        f.write(f"# Punteggio finale {PROVIDER_NAME} {OUTPUT_VERSION}\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall {PROVIDER_NAME}: **{summary['overall']:.2f}/10**\n\n")
        f.write("## Esclusioni\n\n")
        if excluded_counter:
            for reason, count in excluded_counter.items():
                f.write(f"- {count}x: {reason}\n")
        else:
            f.write("- Nessuna esclusione.\n")
        f.write("\n## Conteggi cluster\n\n")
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
        f.write("\n## Distribuzione sentiment\n\n")
        f.write(f"- Positivi: `{label_distribution['positivo']}`\n")
        f.write(f"- Neutri: `{label_distribution['neutro']}`\n")
        f.write(f"- Negativi: `{label_distribution['negativo']}`\n")

    validation = f"""# Input validation - {PROVIDER_NAME} {OUTPUT_VERSION}

## Input

- File: `{RAW_CSV.relative_to(ROOT)}`
- Righe dati lette: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}

## Esclusioni

- `a2a-007`: duplicato esatto di `a2a-009`; mantenuta la riga con data relativa.
- `a2a-008`: riga vuota.
- `a2a-015`: duplicato quasi identico di `a2a-014` dello stesso autore.

## Assunzioni

- La colonna finale del CSV non ha intestazione; quando contiene `2 mesi fa`, `2 anni fa` o `3 anni fa` è stata usata come data relativa per `r_i`.
- Il valore `30` in `a2a-021` non è interpretabile con sicurezza come data relativa, quindi è stato trattato come data mancante/non interpretabile e pesato con `r_i = 0.80`.
- I cluster secondari sono usati per audit/editoriale e non entrano nel calcolo dello score.
- Alcuni commenti riguardano servizi A2A collegati a mobilità/abbonamenti: sono stati mantenuti perché citano esperienza diretta o valutazione economica/digitale verso A2A.
"""
    (REPORTS_DIR / f"input-validation-{PROVIDER_KEY}-{OUTPUT_VERSION}.md").write_text(validation, encoding="utf-8")

    source_log = f"""# Source log - {PROVIDER_NAME} {OUTPUT_VERSION}

## Fonte primaria

- `{RAW_CSV.relative_to(ROOT)}`

## Output generati

- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}.md`
- `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}.csv`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}.md`
- `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}.csv`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}_readable.xlsx`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.md`
- `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.csv`
- `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.md`
- `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json`
- `reports/input-validation-{PROVIDER_KEY}-{OUTPUT_VERSION}.md`

## Metodo

Clustering, sentiment, qualità, recenza e scoring seguono:

- `instructions/linee_guida_clustering_commenti_fornitori.md`
- `instructions/linee_guida_sentiment_fornitori.md`
- `instructions/metodo_punteggio_commenti_operativo.md`
"""
    (REPORTS_DIR / f"source-log-{PROVIDER_KEY}-{OUTPUT_VERSION}.md").write_text(source_log, encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
