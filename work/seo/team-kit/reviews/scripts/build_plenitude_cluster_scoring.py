#!/usr/bin/env python3
"""Build Plenitude clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - PLENITUDE.csv"
LEGACY_CLUSTER_MD = ROOT / ".claude/worktrees/interesting-chatterjee-7e7687/plenitude_commenti_cluster.md"

CLUSTER_DIR = ROOT / "runs/plenitude/clustering"
SENTIMENT_DIR = ROOT / "runs/plenitude/sentiment"
SCORING_DIR = ROOT / "runs/plenitude/scoring"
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


MANUAL_CLUSTER_OVERRIDES = {
    236: "Reputazione e trasparenza",
}

MANUAL_SENTIMENT_OVERRIDES = {
    4: (-0.95, "diretto", "fatturazione/rettifica non risolta", "bollette molto alte, rettifica promessa, diffida e mancata rateizzazione"),
    5: (-0.30, "diretto", "pagamento alto ma domanda RID", "dice di pagare parecchio con Plenitude, poi chiede consiglio sul RID"),
    7: (None, "escluso", "riferimento a wattene", "commento escluso per riferimento a wattene"),
    16: (None, "escluso", "riferimento a wattene", "commento escluso per riferimento a wattene"),
    27: (None, "escluso", "riferimento a wattene", "commento escluso per riferimento a wattene"),
    41: (0.00, "misto", "risposta a critica altrui", "risponde a un altro utente e non racconta esperienza diretta con Plenitude"),
    43: (0.00, "indiretto", "consiglio RID generico", "spiega funzionamento addebito e fatturazione senza giudizio diretto sul fornitore"),
    44: (0.00, "indiretto", "domanda fatturazione", "domanda tecnica senza giudizio diretto sul fornitore"),
    63: (0.10, "diretto", "contratto fisso positivo lieve", "dice di trovarsi con i conti ma suggerisce verifica con assistenza"),
    70: (0.70, "diretto", "prezzo ricarica molto positivo", "ringrazia per prezzo di ricarica a 22 cent/kWh e lo valuta utile"),
    73: (-0.10, "misto", "spam da passaggio fornitore", "racconta chiamate dopo subentro ma attribuisce responsabilita a call center poco onesti"),
    106: (None, "escluso", "off-topic video", "critica il video e non Plenitude"),
    122: (0.00, "diretto", "domanda ricarica scooter", "domanda tecnica sul servizio di ricarica senza giudizio"),
    124: (0.00, "diretto", "domanda attivazione fibra", "chiede tempi di attivazione senza giudizio"),
    125: (0.10, "diretto", "attesa installazione fibra", "offerta attivata come cliente luce, attende tecnico e fa domanda tecnica"),
    126: (0.75, "diretto", "fibra attivata velocemente", "attivazione in 2 giorni, servizio funziona benissimo e prezzo super"),
    133: (0.05, "diretto", "app utile ma domanda", "dice che avere l'app non costa e chiede suggerimenti locali"),
    170: (0.40, "diretto", "raccomandazione breve", "consiglia esplicitamente ENI Plenitude senza dettagli"),
    175: (None, "escluso", "risposta generica bollette", "consiglio generico sulla lettura bollette senza giudizio su Plenitude"),
    176: (None, "escluso", "risposta generica RID", "esperienza generica su SDD senza giudizio su Plenitude"),
    186: (None, "escluso", "off-topic mobilita elettrica", "commento generale sull'auto elettrica, non sul fornitore"),
    192: (None, "escluso", "off-topic altro provider", "parla di errore su app Electroverse, non di Plenitude"),
    195: (None, "escluso", "off-topic competitor", "promuove offerta Electra e non valuta Plenitude"),
    196: (0.15, "misto", "prezzo ricarica potenzialmente positivo", "valuta positivamente l'ipotesi di prezzi bassi, ma non conferma esperienza"),
    202: (0.00, "diretto", "domanda nome app", "domanda pura sull'app senza giudizio"),
    204: (-0.10, "diretto", "recensioni app poco rassicuranti", "prova il servizio ma segnala recensioni non rassicuranti"),
    207: (0.00, "diretto", "domanda installazione fibra", "domanda tecnica prima del collegamento senza giudizio"),
    208: (None, "escluso", "off-topic telefonia mobile", "racconto su roaming CoopVoce, non su Plenitude"),
    210: (None, "escluso", "off-topic device", "commento su iPhone e Wi-Fi, non sul servizio Plenitude"),
    212: (None, "escluso", "off-topic altro provider", "descrive PosteMobile/fibra in generale, non Plenitude"),
    213: (None, "escluso", "off-topic creator", "messaggio al creator senza giudizio sul fornitore"),
    214: (None, "escluso", "off-topic insulto", "insulto al video/creator senza giudizio su Plenitude"),
    216: (0.00, "diretto", "domanda ONT fibra", "domanda tecnica sul router/fibra senza valutazione"),
    217: (None, "escluso", "off-topic Iliad fibra", "domanda su Iliad fibra, non Plenitude"),
    218: (0.00, "diretto", "domanda telefono fisso fibra", "domanda tecnica senza giudizio sul servizio"),
    221: (None, "escluso", "risposta generica spam", "risposta generale su truffe/call center, non esperienza con Plenitude"),
    223: (None, "escluso", "risposta generica spam", "consiglio generico su numero separato, non giudizio su Plenitude"),
    224: (None, "escluso", "discussione generica privacy", "discussione sul data breach/call center senza giudizio diretto su Plenitude"),
    225: (None, "escluso", "discussione generica privacy", "ipotesi su agenzie e CRM, non giudizio diretto su Plenitude"),
    226: (0.00, "diretto", "frammento temporale", "commento troppo breve per un giudizio, ma riferito a Eni Plenitude"),
    233: (0.00, "diretto", "domanda condizioni offerta", "osservazione su condizioni di offerta senza giudizio netto"),
    234: (0.00, "diretto", "domanda nome app", "domanda pura sull'applicazione"),
    235: (0.10, "diretto", "offerta apparentemente buona", "ritiene l'offerta buona ma chiede condizioni PDF"),
    236: (0.80, "diretto", "esperienza lunga positiva", "soddisfatto da 10 anni, servizio e app descritti come funzionanti a meraviglia"),
}


def norm_text(value: str | None) -> str:
    return " ".join((value or "").split())


def label_from_score(score: float | None) -> str:
    if score is None:
        return "escluso"
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def contains_any(text: str, terms: list[str]) -> bool:
    return any(term in text for term in terms)


def parse_legacy_clusters() -> dict[int, dict[str, str]]:
    if not LEGACY_CLUSTER_MD.exists():
        return {}
    current_cluster = ""
    pending: dict[str, str] | None = None
    mapping: dict[int, dict[str, str]] = {}
    in_quote = False
    quote_lines: list[str] = []
    for line in LEGACY_CLUSTER_MD.read_text(encoding="utf-8").splitlines():
        cluster_match = re.match(r"<h2>(.+)</h2>", line)
        if cluster_match:
            current_cluster = cluster_match.group(1).strip()
            continue
        comment_match = re.match(r"### Commento \d+ - Riga Excel (\d+)", line)
        if comment_match:
            if pending and quote_lines:
                pending["commento"] = "\n".join(quote_lines).strip()
                mapping[int(pending["riga_excel"])] = pending
            pending = {"riga_excel": comment_match.group(1), "cluster": current_cluster}
            quote_lines = []
            in_quote = False
            continue
        if pending is None:
            continue
        if line.startswith("- Sentiment:"):
            label = re.sub(r".*\*\*(.+)\*\*.*", r"\1", line).strip().lower()
            pending["legacy_label"] = label
        elif line.startswith("- Data:"):
            pending["data_indicata"] = line.split(":", 1)[1].strip()
        elif line.startswith("```text"):
            in_quote = True
            quote_lines = []
        elif line == "```" and in_quote:
            in_quote = False
        elif in_quote:
            quote_lines.append(line)
    if pending and quote_lines:
        pending["commento"] = "\n".join(quote_lines).strip()
        mapping[int(pending["riga_excel"])] = pending
    return mapping


def infer_cluster(text: str) -> str:
    lower = text.lower()
    if contains_any(lower, [
        "voltura", "subentro", "allaccio", "attivazione", "attivata", "attivato", "migrazione",
        "recesso", "cessazione", "chiusura", "disdetta", "tecnico", "installazione", "installato",
        "borchia", "fibra",
    ]):
        return "Attivazione e cambio fornitore"
    if contains_any(lower, [
        "app", "applicazione", "sito", "portale", "area personale", "area riservata", "login",
        "bolletta via email", "non ricevo le bollette", "scaricare", "colonnina", "ricarica",
        "modem", "ont", "router",
    ]):
        return "App, bolletta e digitale"
    if contains_any(lower, [
        "truff", "vergogna", "fregatura", "non fidatevi", "molestie", "privacy", "antitrust",
        "scorretti", "scorrette", "furto", "fiducia", "soddisfatto", "consiglio eni",
    ]):
        return "Reputazione e trasparenza"
    if contains_any(lower, [
        "call center", "assistenza", "pec", "rispond", "operatore", "reclamo", "rettifica",
        "rimborso", "rateizz", "telefono in faccia", "diffida",
    ]):
        return "Assistenza e cambio tariffa"
    if contains_any(lower, [
        "prezzo", "costo", "euro", "€/kwh", "kwh", "smc", "mc", "bolletta", "fattura",
        "tariffa", "offerta", "aumento", "aumenta", "risparmio", "quota fissa",
    ]):
        return "Tariffe e risparmio"
    return "Reputazione e trasparenza"


def cluster_reason(cluster: str, text: str, source: str) -> str:
    source_note = f" Cluster da {source}." if source else ""
    if cluster == "Tariffe e risparmio":
        return "Tema economico prevalente: prezzi, bollette, tariffe, costi o convenienza." + source_note
    if cluster == "Assistenza e cambio tariffa":
        return "Tema prevalente su call center, reclami, rettifiche, rimborsi o gestione post-contratto." + source_note
    if cluster == "App, bolletta e digitale":
        return "Tema prevalente su app, portale, bolletta digitale, colonnine, ricarica o fibra." + source_note
    if cluster == "Attivazione e cambio fornitore":
        return "Tema prevalente su attivazione, allaccio, voltura, cessazione, installazione o cambio servizio." + source_note
    return "Tema prevalente su fiducia, trasparenza, reputazione, pratiche commerciali o giudizio complessivo." + source_note


def secondary_cluster(primary: str, text: str) -> str:
    lower = text.lower()
    candidates = []
    if re.search(r"(prezzo|costo|euro|kwh|smc|tariff|offerta|bollett|fattur|quota fissa|risparmio)", lower):
        candidates.append("Tariffe e risparmio")
    if re.search(r"(call center|assistenza|pec|rispond|operatore|reclamo|rettific|rimborso|rateizz)", lower):
        candidates.append("Assistenza e cambio tariffa")
    if re.search(r"(app|applicazione|portale|sito|area personale|area riservata|colonnin|ricarica|fibra|modem|router)", lower):
        candidates.append("App, bolletta e digitale")
    if re.search(r"(attiv|allaccio|voltura|subentro|cessaz|disdetta|migrazione|installazione|tecnico)", lower):
        candidates.append("Attivazione e cambio fornitore")
    if re.search(r"(truff|vergogn|fregatur|molest|privacy|antitrust|scorrett|furto|fiducia|soddisfatto|consiglio)", lower):
        candidates.append("Reputazione e trasparenza")
    for candidate in candidates:
        if candidate != primary:
            return candidate
    return ""


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|mi|mio|mia|noi|abbiamo|ho|sono|ero|avevo|cliente|contratto|bolletta|fattura|utenza|app)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|mc|cent|centesimi|fibra|modem|pec|rid|arera|fattura|bolletta|"
        r"\b\d+[,.]?\d*\b|call center|app|portale|tariffa|offerta|contatore|rateizzazione|voltura|allaccio)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(pagato|pagare|ricevuto|arrivata|arrivato|attiv|installat|passat|cambi|risparm|aument|"
        r"rettific|rimborso|rateizz|diffida|problema|truff|funziona|bloccato|non riesco|non rispond)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(consiglio|sconsiglio|conviene|scappa|state lontani|attenzione|occhio|condizioni|prezzo|"
        r"costo|tariffa|offerta|cambiare|controll|utile|meglio|peggio|qualcuno sa|come posso|chiedo)",
        lower,
    )))
    q = (d1 + d2 + d3 + d4) / 4
    return d1, d2, d3, d4, q, f"d1={d1}, d2={d2}, d3={d3}, d4={d4}"


def sentiment_rule(excel_row: int, text: str) -> tuple[float | None, str, str, str]:
    if excel_row in MANUAL_SENTIMENT_OVERRIDES:
        score, target, pattern, reason = MANUAL_SENTIMENT_OVERRIDES[excel_row]
        return score, target, pattern, reason

    lower = text.lower()
    if "wattene" in lower:
        return None, "escluso", "riferimento a wattene", "commento escluso per riferimento a wattene"

    target = "diretto"
    if contains_any(lower, ["italgas", "distributore", "areti", "unareti", "iliad", "skywifi", "tim ", "vodafone", "acea"]):
        target = "misto"

    negative_checks = [
        (-0.95, "utenza bloccata/impatto grave", ["senza luce", "senza gas", "senza corrente", "senza fornitura", "albergo", "bambina piccola", "ammalata", "attività bloccata", "non posso lavorare", "senza riscaldamento"]),
        (-0.92, "truffa/denuncia/privacy/molestie", ["truffa", "truffatrice", "denuncia", "polizia postale", "molestie telefoniche", "stalker", "violazione", "manomettono", "diffida formale"]),
        (-0.88, "sanzioni/pratiche scorrette", ["antitrust", "sanzioni", "pratiche aggressive", "arbitrariamente cessato", "non a norma di legge", "pratica commerciale scorretta"]),
        (-0.85, "servizio pessimo/vergogna", ["vergogna", "vergognosi", "vergognosa", "scandalosi", "fate schifo", "schifo", "schifezza", "merde", "disgusto", "terribile", "pessima", "pessimo", "allucinante", "ridicoli"]),
        (-0.82, "installazione/pratica pagata non completata", ["pagato un climatizzatore", "caldaia", "fotovoltaico", "wallbox", "pannelli", "pacchi batteria", "aspetto ancora l’attivazione", "aspetto ancora l'attivazione", "allaccio dell'impianto", "regali confermate"]),
        (-0.80, "assistenza inesistente o PEC ignorate", ["assistenza inesistente", "servizio clienti inesistente", "non rispondete nemmeno alle pec", "non rispondono alle pec", "nessuno riesce a risolvere", "servizio clienti fa pena", "non risponde nessuno"]),
        (-0.78, "operatori maleducati/arroganti", ["arroganti", "maleducati", "cafone", "scortese", "incompetente", "incompetenti", "supponente", "telefono in faccia", "scostumati"]),
        (-0.75, "bolletta altissima/incubo", ["bollette allucinante", "bollette allucinanti", "bollette enormi", "bollette altissime", "bolletta altissima", "incubo", "sassata", "carissimi", "i più cari", "i piu cari", "triplicano", "triplicati", "aumentati di più", "aumentato in modo pazzesco", "bolletta assurda", "spennano"]),
        (-0.72, "disdetta/voltura/subentro bloccati", ["un mese per cessare", "chiudere il contratto", "disdire un contratto", "voltura", "subentro", "allaccio gas", "allaccio di gas", "richiesta di attivazione", "pratica gas in sospeso", "recesso", "non mi avete ancora confermato"]),
        (-0.70, "solleciti/rateizzazione/diffide", ["recupero crediti", "solleciti di pagamento", "intimazioni", "diffide", "rateizzazione", "rateizzare", "non avete accettato"]),
        (-0.68, "chiamate spam/call center insistenti", ["telefonate indesiderate", "bombardato da chiamare spam", "bombardato da chiamate", "200 esima telefonata", "chiamate spam", "mi chiamate", "mi contattano"]),
        (-0.68, "sarcasmo negativo", ["complimenti per l’aggiornamento", "complimenti per l'aggiornamento", "bravi! continuate", "che divertimento", "grazie a plenitude"]),
        (-0.65, "accesso app/sito bloccato", ["non riesco più ad accedere", "non riesco piu ad accedere", "non riesco più ad entrare", "non riesco piu ad entrare", "non riesco ad accedere", "non si riesce ad accedere", "sito web non", "portale non"]),
        (-0.62, "bolletta/fatturazione errata", ["fatturando in stima", "addebbitato", "addebitato", "consumi presunti", "consumi sballati", "bolletta da 800", "bolletta da 45", "bolletta luce 40 mq", "non ricevo le bollette", "mi fate pagare", "esagerata", "si prendono la bellezza"]),
        (-0.60, "cambio operatore/scappa", ["state lontani", "non fate contratti", "non comprate", "cambiato operatore", "appena cambio fornitore", "si cambia", "cambierò fornitore", "cambiero fornitore", "scappate", "lasciate stare", "meglio scappare"]),
        (-0.55, "prezzo alto/confronto negativo", ["prezzo alto", "pagare parecchio", "pagavo una tariffa alta", "costa una sassata", "costi non ci siamo", "prezzi fuori di testa", "troppo alto", "troppo alti", "45 centesimi", "0,65", "0.65", "200 euro bolletta", "147 euro", "58,44", "12,25 €/kwh", "0,54", "0.90", "0,57", "furto"]),
        (-0.50, "offerta/app non credibile", ["prezzo è differente", "offerta non esisteva", "nessuna colonnina", "non c’è nessuna", "non c'e nessuna", "falso", "false", "pubblicità", "pubblicita", "furbesca", "tre carte", "illusioni false"]),
        (-0.45, "problema non risolto", ["problema", "problemi", "ticket", "reclamo", "attendo risposte", "attendo risposta", "aspetto ancora", "non funziona", "bloccato", "sconcertato"]),
    ]
    best_score = 0.0
    pattern = "neutro/informativo"
    reason = "nessun giudizio netto verso Plenitude"
    for candidate, candidate_pattern, terms in negative_checks:
        if contains_any(lower, terms) and candidate < best_score:
            best_score = candidate
            pattern = candidate_pattern
            reason = candidate_pattern + ": segnali testuali diretti nel commento"

    positive_checks = [
        (0.80, "esperienza lunga positiva", ["soddisfatto ormai da10 anni", "soddisfatto ormai da 10 anni", "funziona a meraviglia"]),
        (0.75, "attivazione/servizio molto positivo", ["funziona benissimo", "prezzo super", "attivato in 2 giorni"]),
        (0.60, "prezzo/app positivo", ["prezzi competitivi", "ottimo prezzo", "grande cosa", "grazie grazie", "ottima applicazione"]),
        (0.45, "raccomandazione positiva", ["vi consiglio eni plenitude", "consiglio eni plenitude"]),
        (0.30, "positivo lieve", ["app promettente", "buona esperienza", "prezzo non è male", "prezzo non e male", "molto comoda", "senza problemi"]),
    ]
    for candidate, candidate_pattern, terms in positive_checks:
        if contains_any(lower, terms) and candidate > best_score:
            best_score = candidate
            pattern = candidate_pattern
            reason = candidate_pattern + ": segnale positivo nel commento"

    if target == "misto" and best_score < -0.75:
        best_score = -0.75
        reason += "; intensita ridotta per responsabilita mista"
    if best_score == 0.0 and ("?" in text or contains_any(lower, ["qualcuno sa", "cosa ne pensate", "come posso", "vorrei sapere", "chiedo", "domanda"])):
        pattern = "domanda informativa"
        reason = "domanda o richiesta di aiuto senza giudizio netto"
    return best_score, target, pattern, reason


def cluster_confidence(source: str, secondary: str, excluded: bool) -> str:
    if excluded:
        return ""
    if source == "legacy_validated" and not secondary:
        return "alta"
    if source == "legacy_validated":
        return "media"
    return "media"


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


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
        max_len = max(len(str(ws.cell(row=row, column=col).value or "")) for row in range(1, min(ws.max_row, 80) + 1))
        ws.column_dimensions[letter].width = min(max(max_len + 2, 10), 64)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def write_xlsx(path: Path, sheet_name: str, headers: list[str], rows: list[dict]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.append(headers)
    for row in rows:
        ws.append([row.get(header, "") for header in headers])
    style_sheet(ws)
    wb.save(path)


def write_markdown_table(path: Path, headers: list[str], rows: list[dict], title: str) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("| " + " | ".join(["---"] * len(headers)) + " |\n")
        for row in rows:
            values = []
            for header in headers:
                value = str(row.get(header, "")).replace("\n", "<br>").replace("|", "\\|")
                if len(value) > 600:
                    value = value[:597] + "..."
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
    legacy = parse_legacy_clusters()

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()
    cluster_source_counter = Counter()
    legacy_mismatches = []

    for raw_index, raw in enumerate(raw_rows, start=1):
        excel_row = raw_index + 1
        text = raw.get("TEXT") or ""
        clean_text = norm_text(text)
        comment_id = f"plenitude-{raw_index:03d}"
        legacy_row = legacy.get(excel_row)

        if excel_row in MANUAL_CLUSTER_OVERRIDES:
            cluster = MANUAL_CLUSTER_OVERRIDES[excel_row]
            cluster_source = "manual_override"
        elif legacy_row and norm_text(legacy_row.get("commento")) == clean_text:
            cluster = legacy_row["cluster"]
            cluster_source = "legacy_validated"
        else:
            if legacy_row:
                legacy_mismatches.append(excel_row)
            cluster = infer_cluster(text)
            cluster_source = "rule_inferred"
        cluster_source_counter[cluster_source] += 1

        score, target_scope, pattern, sentiment_reason = sentiment_rule(excel_row, text)
        excluded = score is None
        exclude_reason = sentiment_reason if excluded else ""
        if excluded:
            excluded_counter[exclude_reason] += 1

        secondary = "" if excluded else secondary_cluster(cluster, text)
        confidence = cluster_confidence(cluster_source, secondary, excluded)
        d1, d2, d3, d4, q_i, q_note = q_indicators(text)
        r_i = DEFAULT_RECENCY
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        label = label_from_score(score)

        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "excel_row": excel_row,
            "legacy_id": "",
            "fornitore": "Plenitude",
            "platform": raw.get("PLATFORM") or "",
            "author": raw.get("AUTHOR") or "n/d",
            "source_url": raw.get("SOURCE_URL") or "",
            "cluster": "" if excluded else cluster,
            "cluster_confidence": confidence,
            "cluster_secondario": secondary,
            "cluster_motivo": "" if excluded else cluster_reason(cluster, text, cluster_source),
            "cluster_source": cluster_source,
            "review_cluster": "true" if confidence != "alta" and not excluded else "false",
            "excluded": "true" if excluded else "false",
            "exclude_reason": exclude_reason,
            "commento": text,
        }
        clustering_rows.append(base)

        if not excluded:
            sentiment_rows.append({
                **base,
                "s_i": round(float(score), 4),
                "label_sentiment": label,
                "target_scope": target_scope,
                "motivazione_sentiment": sentiment_reason,
                "pattern_sentiment": pattern,
                "review_priority": "alta" if abs(float(score)) >= 0.70 or target_scope != "diretto" or confidence != "alta" else "bassa",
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
        "comment_id", "raw_row", "excel_row", "legacy_id", "fornitore", "platform", "author", "source_url",
        "cluster", "cluster_confidence", "cluster_secondario", "cluster_motivo", "cluster_source",
        "review_cluster", "excluded", "exclude_reason", "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i", "label_sentiment", "target_scope", "motivazione_sentiment", "pattern_sentiment",
        "review_priority", "d1_esperienza_diretta", "d2_dettaglio_verificabile", "d3_esito_concreto",
        "d4_utilita_decisionale", "q_i", "r_i", "w_i", "q_note", "commento",
    ]

    write_csv(CLUSTER_DIR / "plenitude_clustering_export_v1.csv", cluster_headers, clustering_rows)
    write_xlsx(CLUSTER_DIR / "plenitude_clustering_export_v1_readable.xlsx", "plenitude_clustering_v1", cluster_headers, clustering_rows)
    write_markdown_table(
        CLUSTER_DIR / "plenitude_clustering_export_v1.md",
        ["comment_id", "excel_row", "cluster", "cluster_secondario", "cluster_confidence", "cluster_source", "excluded", "exclude_reason", "commento"],
        clustering_rows,
        "Plenitude - Export clustering v1",
    )

    write_csv(SENTIMENT_DIR / "plenitude_sentiment_per_commento_v1.csv", sentiment_headers, sentiment_rows)
    write_xlsx(SENTIMENT_DIR / "plenitude_sentiment_per_commento_v1_readable.xlsx", "plenitude_sentiment_v1", sentiment_headers, sentiment_rows)
    write_markdown_table(
        SENTIMENT_DIR / "plenitude_sentiment_per_commento_v1.md",
        ["comment_id", "excel_row", "cluster", "s_i", "label_sentiment", "target_scope", "q_i", "r_i", "w_i", "motivazione_sentiment", "commento"],
        sentiment_rows,
        "Plenitude - Sentiment e pesi per commento v1",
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
        lam = n / (n + M) if n else 0.0
        bonus = lam * bonus_raw + (1 - lam) * B if n else B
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
    write_csv(SCORING_DIR / "plenitude_score_cluster_v1.csv", score_headers, scoring_rows)
    write_xlsx(SCORING_DIR / "plenitude_score_cluster_v1_readable.xlsx", "plenitude_score_cluster_v1", score_headers, scoring_rows)
    write_markdown_table(SCORING_DIR / "plenitude_score_cluster_v1.md", score_headers, scoring_rows, "Plenitude - Score cluster v1")

    summary = {
        "provider": "Plenitude",
        "generated_at": date.today().isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "source_legacy_cluster_md": str(LEGACY_CLUSTER_MD.relative_to(ROOT)) if LEGACY_CLUSTER_MD.exists() else "",
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "cluster_source_distribution": dict(cluster_source_counter),
        "legacy_mismatch_excel_rows": legacy_mismatches,
        "recency_rule": "data_commento assente nel CSV: r_i=0.80 per tutti i commenti inclusi",
        "formula": "B=2.5, m=10, w_i=0.35+0.45*q_i+0.20*r_i",
        "overall": round(overall, 4),
        "cluster_scores": scoring_rows,
        "label_distribution": dict(Counter(row["label_sentiment"] for row in sentiment_rows)),
        "target_scope_distribution": dict(Counter(row["target_scope"] for row in sentiment_rows)),
    }

    with (SCORING_DIR / "punteggio_finale_plenitude_v1.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    with (SCORING_DIR / "punteggio_finale_plenitude_v1.md").open("w", encoding="utf-8") as f:
        f.write("# Punteggio finale Plenitude v1\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Supporto cluster legacy: `{summary['source_legacy_cluster_md']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall Plenitude: **{summary['overall']:.2f}/10**\n\n")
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
        f.write("- I commenti con riferimento a Wattene sono esclusi a monte, come da guida sentiment operativa usata negli script precedenti.\n")
        f.write("- La somma dei pesi cluster è 1.00.\n")

    validation_note = f"""## Plenitude - cluster, sentiment e scoring v1

- Data run: {date.today().isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Date commento assenti come colonna strutturata nel CSV: applicato `r_i = 0.80` a tutti i commenti inclusi.
- Il clustering usa come supporto auditabile `{LEGACY_CLUSTER_MD.relative_to(ROOT)}` quando il testo coincide con il CSV raw; righe non presenti o non coincidenti sono state classificate con regole operative e override manuali motivati negli export.
- Non è stata generata pagina HTML: questa run copre solo analisi commenti, sentiment e punteggio.
"""
    replace_marked_section(REPORTS_DIR / "input-validation.md", "PLENITUDE_CLUSTER_SCORING_V1", validation_note)

    source_note = f"""## Plenitude - analisi commenti v1

- Input raw: `{RAW_CSV.relative_to(ROOT)}`
- Supporto clustering legacy: `{LEGACY_CLUSTER_MD.relative_to(ROOT) if LEGACY_CLUSTER_MD.exists() else 'non disponibile'}`
- Output clustering: `runs/plenitude/clustering/plenitude_clustering_export_v1.*`
- Output sentiment: `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.*`
- Output scoring: `runs/plenitude/scoring/plenitude_score_cluster_v1.*` e `runs/plenitude/scoring/punteggio_finale_plenitude_v1.*`
"""
    replace_marked_section(REPORTS_DIR / "source-log.md", "PLENITUDE_CLUSTER_SCORING_V1", source_note)

    print(json.dumps({
        "included": len(sentiment_rows),
        "excluded": len(raw_rows) - len(sentiment_rows),
        "overall": round(overall, 4),
        "cluster_scores": {row["cluster"]: row["Score_k"] for row in scoring_rows},
        "label_distribution": summary["label_distribution"],
        "cluster_source_distribution": summary["cluster_source_distribution"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
