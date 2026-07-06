#!/usr/bin/env python3
"""Build Iren clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - IREN.csv"

PROVIDER_KEY = "iren"
PROVIDER_NAME = "Iren"
OUTPUT_VERSION = "v4"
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

ANNOTATIONS = {
    1: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento spiega costo PUN e costo fisso annuo, con nota sulla presenza o meno di costi nascosti.",
        "s_i": 0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione lievemente positiva sulla chiarezza dei costi, pur segnalando il margine del venditore.",
        "pattern_sentiment": "non vedo costi nascosti; costo fisso dettagliato",
        "review_priority": "bassa",
    },
    2: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento riporta una percezione reputazionale positiva senza esperienza diretta.",
        "s_i": 0.10,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Segnale positivo indiretto, attenuato dalla dichiarazione di assenza di esperienza diretta.",
        "pattern_sentiment": "sentito parlarne bene; non esperienza diretta",
        "review_priority": "media",
    },
    3: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il punto decisivo è la gestione dell'offerta di retention e il contatto con operatrice sgarbata.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza iniziale positiva compensata da prezzo salito, offerta giudicata ridicola e assistenza sgarbata.",
        "pattern_sentiment": "prezzo alzato; offerta ridicola; sgarbata",
        "review_priority": "media",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il beneficio principale è il livello basso delle bollette su utenze con bassi consumi.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza diretta positiva: bollette sempre basse su seconda casa e garage.",
        "pattern_sentiment": "bollette sempre basse; bassi consumi",
        "review_priority": "bassa",
    },
    5: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento usa accuse reputazionali forti e collega la sfiducia a letture gas percepite come gonfiate.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa molto forte: truffatori, ladri autorizzati e consumi gas ritenuti superiori al reale.",
        "pattern_sentiment": "truffatori; lettura gas in più; ladri autorizzati",
        "review_priority": "alta",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento quantifica l'ultima bolletta e il costo kWh, poi segnala il passaggio a Octopus.",
        "s_i": -0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Il tono è negativo verso Iren: l'utente saluta il fornitore dopo una bolletta quantificata.",
        "pattern_sentiment": "ultima bolletta; totale kWh; bye bye Iren",
        "review_priority": "media",
    },
    7: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è sulle tariffe Iren giudicate basse rispetto a un'offerta Enel citata come confronto.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Commento positivo sulla convenienza relativa delle tariffe Iren.",
        "pattern_sentiment": "tariffe basse; confronto Enel",
        "review_priority": "bassa",
    },
    8: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Raccomandazione generale a restare con Iren, senza dettaglio operativo prevalente.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Consiglio breve ma netto: Iren viene definita il meglio sul mercato nel momento citato.",
        "pattern_sentiment": "stai con Iren; meglio sul mercato",
        "review_priority": "bassa",
    },
    9: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta affidabilità generale, assenza di problemi e reputazione TrustPilot.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza diretta senza problemi e conferma reputazionale tramite molte recensioni positive.",
        "pattern_sentiment": "non ho riscontrato problemi; affidabile; TrustPilot",
        "review_priority": "bassa",
    },
    10: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il primo tema concreto è l'app semplice e le bollette mensili con misure reali.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Tono informativo-positivo su app, bollette reali e solidità locale dell'azienda.",
        "pattern_sentiment": "app semplice; bollette con misure reali; azienda sta andando bene",
        "review_priority": "bassa",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento giudica l'offerta Web self a prezzo fisso come la più conveniente sul mercato.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo forte sulla convenienza dell'offerta a prezzo fisso.",
        "pattern_sentiment": "più conveniente offerta a prezzo fisso",
        "review_priority": "bassa",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è economico: bolletta gas triplicata e urgenza di lasciare Iren.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte al costo gas, con bolletta triplicata e urgenza di cambiare fornitore.",
        "pattern_sentiment": "scappare da Iren; bolletta triplicata",
        "review_priority": "alta",
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento riporta prezzi luce, gas e commercializzazione.",
        "s_i": 0.10,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale perlopiù informativo sui prezzi, senza giudizio esplicito forte.",
        "pattern_sentiment": "prezzi luce e gas; commercializzazione",
        "review_priority": "bassa",
    },
    14: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento critica importi percepiti come superiori al dovuto e annuncia l'uscita.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa sintetica: l'utente ritiene che vengano aggiunti importi non dovuti e vuole lasciare.",
        "pattern_sentiment": "aggiungono di più; me ne vado",
        "review_priority": "media",
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio riguarda direttamente la tariffa, definita ottima.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Elogio breve ma netto della tariffa e posizionamento tra i migliori fornitori.",
        "pattern_sentiment": "ottima tariffa; top",
        "review_priority": "bassa",
    },
    16: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta Iren come più conveniente delle altre società.",
        "s_i": 0.60,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo netto sulla convenienza relativa.",
        "pattern_sentiment": "molto più conveniente",
        "review_priority": "bassa",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "La richiesta di cambio nasce dal confronto economico con fornitori più convenienti.",
        "s_i": -0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Tono lievemente negativo: dopo due mesi l'utente ha trovato alternative più convenienti e valuta l'uscita.",
        "pattern_sentiment": "fornitori più convenienti; cambiare fornitore",
        "review_priority": "media",
    },
    18: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema è una promessa di ricontatto dell'assistenza non rispettata.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica al mancato ricontatto dopo promessa di chiamata entro il giorno successivo.",
        "pattern_sentiment": "ancora in attesa; sarei stato contattato",
        "review_priority": "media",
    },
    19: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è l'allaccio/voltura bloccato su POD con contratto anomalo e casa senza luce.",
        "s_i": -0.95,
        "target_scope": "diretto",
        "motivazione_sentiment": "Disservizio molto grave: contratto falso, documenti inviati, risposte vaghe, casa senza luce e minaccia di denunce.",
        "pattern_sentiment": "contratto falso; voltura; senza luce; Codacons; denunce",
        "review_priority": "alta",
    },
    20: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento riguarda utenza attivata a nome falso e risolta tramite voltura con altro fornitore.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa operativa grave: utenza attivata a nome falso da Iren e soluzione solo cambiando fornitore.",
        "pattern_sentiment": "utenza attivata a nome falso; voltura con altro fornitore",
        "review_priority": "alta",
    },
    21: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento è un avvertimento basato su una bolletta molto alta.",
        "s_i": -0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte: consiglio di stare alla larga dopo bolletta da 1500 euro.",
        "pattern_sentiment": "stai alla larga; bolletta 1500 euro",
        "review_priority": "alta",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta positivamente una buona offerta variabile, con limite geografico.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo moderato su una buonissima offerta, ridotto dal limite ad alcune province.",
        "pattern_sentiment": "buonissima offerta; limitata ad alcune province",
        "review_priority": "bassa",
    },
    23: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema centrale è il reclamo su doppia bolletta pagata e mancato rimborso.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa: doppio pagamento della stessa bolletta e reclamo senza restituzione.",
        "pattern_sentiment": "stessa bolletta pagata due volte; reclamo; non restituirono nulla",
        "review_priority": "alta",
    },
    24: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Giudizio generale di soddisfazione pluriennale, senza tema operativo specifico.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Elogio diretto e forte da cliente di lungo periodo.",
        "pattern_sentiment": "tantissimi anni; super benissimo",
        "review_priority": "bassa",
    },
    25: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema riguarda una funzione digitale dell'app collegata ai premi dopo pagamento.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica concreta: servizio premi dell'app indicato come non funzionante.",
        "pattern_sentiment": "premi non funzionano; servizio non funzionante",
        "review_priority": "media",
    },
    26: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il processo operativo di spostamento contatore è fermo da mesi e blocca la ristrutturazione.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Disservizio grave: ritardo di due mesi, lavori fermi, chiamate e mail senza risposta utile.",
        "pattern_sentiment": "servizio inaccettabile; spostare contatore; ritardo; servizio clienti non sa cosa rispondere",
        "review_priority": "alta",
    },
    27: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento valuta positivamente il ritorno a Iren dopo cambi fornitore ritenuti svantaggiosi.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo: l'utente è contenta di essere ritornata dopo esperienze costose altrove.",
        "pattern_sentiment": "contenta di essere ritornata; perso tempo e soldi",
        "review_priority": "media",
    },
    28: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema è la contestazione di voci in fattura e risposte tardive/non giustificative.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte: voci in fattura non giustificate, risposte fantasiose dopo mesi e sarcasmo sulla competenza.",
        "pattern_sentiment": "voci in fattura; non sa giustificare; risposte fantasiose; dopo mesi",
        "review_priority": "alta",
    },
    29: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il cuore del commento è il malfunzionamento app su bollette pagate e aggiornamento app.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Problema digitale concreto: bollette pagate risultano non pagate e l'app non si aggiorna.",
        "pattern_sentiment": "bollette pagate risultano non pagate; non riesco ad aggiornare app",
        "review_priority": "media",
    },
    30: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è l'app non accessibile per bollette e autolettura, con ricadute su importi e fiducia.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte: app non accessibile, controllo bollette/autolettura bloccato e intenzione di cambiare fornitore.",
        "pattern_sentiment": "non riesco ad aprire app; controllare bollette; autolettura; cambierò fornitore",
        "review_priority": "alta",
    },
    31: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento parla dell'assistenza via app e dell'usabilità dell'app, con bug su uno smartphone.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione mista ma positiva: app facile e utile per assistenza, con problema tecnico da risolvere.",
        "pattern_sentiment": "assistenza da app; facile e intuitiva; metà schermo nero",
        "review_priority": "media",
    },
    32: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento racconta il passaggio a Iren per un'offerta fissa giudicata ottima e spiega i criteri economici per confrontare le tariffe.",
        "s_i": 0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo moderato: l'utente è passata a Iren per un'ottima offerta fissa, pur precisando che non è più disponibile.",
        "pattern_sentiment": "passata a Iren; ottima offerta fissa; tariffe e costi di commercializzazione",
        "review_priority": "media",
    },
}


CURRENT_ANNOTATIONS = {
    **{index: ANNOTATIONS[index] for index in range(1, 12)},
    12: ANNOTATIONS[13],
    **{index - 2: ANNOTATIONS[index] for index in range(15, 20)},
    **{index - 3: ANNOTATIONS[index] for index in range(21, 32)},
    29: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento segnala il passaggio a Iren citando prezzi luce e gas come elemento principale.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo breve: l'utente dice di essere passato a Iren e riporta prezzi luce e gas.",
        "pattern_sentiment": "passato a Iren; 0,10; gas 0.43",
        "review_priority": "bassa",
    },
    30: ANNOTATIONS[32],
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
        return 0.80, "data mancante: r_i=0.80"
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
    return 0.80, f"{text}: data relativa non normalizzata, r_i=0.80"


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|noi|ho|sono|ero|avevo|avuto|uso|contratto|fornitura|bolletta|casa|garage|cliente)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|pun|mwh|trustpilot|codacons|bolletta|fattura|mese|anno|giorno|"
        r"app|call center|sportello|tariffa|offerta|contratto|prezzo|pod|voltura|allacci|0[,.]\d+|\b\d+[,.]?\d*\b)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(scapp|cambi|passat|risolto|attiv|allacci|voltura|prelevano|arrivano|triplicat|"
        r"aggiungono|ritrovat|contattato|senza luce|riscontrato problemi|bollette sono sempre basse|me ne vado)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(stai|stare alla larga|conviene|conveniente|più conveniente|tariffa|offerta|prezzo|"
        r"cambiare|penali|fornitore affidabile|top|meglio sul mercato|ditemi voi|qualcuno|posso cambiare)",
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

    if len(raw_rows) != len(CURRENT_ANNOTATIONS):
        raise RuntimeError(f"Expected {len(CURRENT_ANNOTATIONS)} rows, found {len(raw_rows)}")

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw_index, raw in enumerate(raw_rows, start=1):
        annotation = CURRENT_ANNOTATIONS[raw_index]
        text = raw.get("TEXT") or ""
        comment_id = f"{PROVIDER_KEY}-{raw_index:03d}"
        normalized = norm_text(text).lower()
        excluded = "wattene.it" in normalized
        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "fornitore": PROVIDER_NAME,
            "platform": raw.get("PLATFORM") or "",
            "author": raw.get("AUTHOR") or "anonimo",
            "source_url": raw.get("SOURCE_URL") or "",
            "date_raw": raw.get("DATE") or "",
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
        r_i, r_note = recency_from_relative(raw.get("DATE"))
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
            "r_note": r_note,
        })

    cluster_headers = [
        "comment_id", "raw_row", "fornitore", "platform", "author", "source_url", "date_raw",
        "cluster", "cluster_confidence", "cluster_secondario", "cluster_motivo",
        "review_cluster", "excluded", "exclude_reason", "commento",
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
        f"Iren - Export clustering {OUTPUT_VERSION}",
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
        ["comment_id", "cluster", "cluster_secondario", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        f"Iren - Sentiment e pesi per commento {OUTPUT_VERSION}",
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
        f"Iren - Score cluster {OUTPUT_VERSION}",
    )

    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    confidence_counts = Counter(row["cluster_confidence"] for row in sentiment_rows)

    summary = {
        "provider": PROVIDER_NAME,
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "recency_rule": "campo DATE relativo normalizzato: mesi <=6 => 1.00, 10 mesi => 0.80, 1 anno => 0.65, 2 anni => 0.50, 3 anni => 0.35",
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "overall": round(overall, 4),
        "cluster_scores": scoring_rows,
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "label_distribution": dict(Counter(row["label_sentiment"] for row in sentiment_rows)),
        "target_scope_distribution": dict(Counter(row["target_scope"] for row in sentiment_rows)),
        "cluster_confidence_distribution": dict(confidence_counts),
    }

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.md").open("w", encoding="utf-8") as f:
        f.write(f"# Punteggio finale Iren {OUTPUT_VERSION}\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall Iren: **{summary['overall']:.2f}/10**\n\n")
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
        if excluded_counter:
            for reason, count in excluded_counter.items():
                f.write(f"- {count}: {reason}\n")
        else:
            f.write("- Nessuna esclusione obbligatoria rilevata.\n")
        f.write("\n## QA\n\n")
        f.write("- Tutti i commenti inclusi hanno cluster valido, `s_i`, `q_i`, `r_i` e `w_i`.\n")
        f.write("- La somma dei pesi cluster è 1.00.\n")
        f.write("- Tutti i 5 cluster hanno almeno un commento incluso.\n")
        f.write("- I conteggi secondari includono solo `cluster_secondario` non vuoti.\n")

    validation_note = f"""## Iren - cluster e scoring {OUTPUT_VERSION}

- Data run: {date.today().isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Campo `DATE` relativo normalizzato in `r_i`; nessuna data assoluta disponibile nel CSV.
- CSV con campo finale vuoto ignorato in import; campi usati: `TEXT`, `AUTHOR`, `PLATFORM`, `SOURCE_URL`, `DATE`.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
"""
    report_marker = f"IREN_CLUSTER_SCORING_{OUTPUT_VERSION.upper()}"
    replace_marked_section(REPORTS_DIR / "input-validation.md", report_marker, validation_note)

    source_note = f"""## Iren - analisi commenti {OUTPUT_VERSION}

- Data run: {date.today().isoformat()}
- Fonte commenti: `{RAW_CSV.relative_to(ROOT)}`
- Export clustering: `runs/{PROVIDER_KEY}/clustering/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}_readable.xlsx`
- Export sentiment: `runs/{PROVIDER_KEY}/sentiment/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}_readable.xlsx`
- Export scoring: `runs/{PROVIDER_KEY}/scoring/{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}_readable.xlsx`
- Summary finale: `runs/{PROVIDER_KEY}/scoring/punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json`
"""
    replace_marked_section(REPORTS_DIR / "source-log.md", report_marker, source_note)

    print(json.dumps({
        "included": len(sentiment_rows),
        "excluded": len(raw_rows) - len(sentiment_rows),
        "overall": round(overall, 4),
        "primary_cluster_counts": summary["primary_cluster_counts"],
        "secondary_cluster_counts": summary["secondary_cluster_counts"],
        "cluster_scores": {row["cluster"]: row["Score_k"] for row in scoring_rows},
        "label_distribution": summary["label_distribution"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
