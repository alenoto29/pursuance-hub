#!/usr/bin/env python3
"""Build E.ON clustering, sentiment, and scoring exports from the raw CSV."""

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
RAW_CSV = ROOT / "data/raw/commenti social fornitori - E.ON.csv"

PROVIDER_KEY = "eon"
PROVIDER_NAME = "E.ON"
OUTPUT_VERSION = "v2"
TODAY = date(2026, 6, 2)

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
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.35,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento confronta prezzi materia prima e convenienza della tariffa notturna E.ON.",
        "sentiment_reason": "Segnale positivo moderato: la tariffa E.ON può convenire se i consumi sono concentrati di notte.",
    },
    2: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.65,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il beneficio principale è la tariffa notturna per auto elettrica con prezzo dichiarato.",
        "sentiment_reason": "Esperienza diretta positiva: passaggio a E.ON e tariffa notturna definita ottima.",
    },
    3: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento consiglia il prezzo fisso e giudica buono quello E.ON.",
        "sentiment_reason": "Valutazione positiva breve ma diretta sul prezzo fisso E.ON.",
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.60,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento dettaglia fasce prezzo, durata e sconto Amazon in bolletta.",
        "sentiment_reason": "Segnale positivo netto: condizioni numeriche e sconto in bolletta definiti reali e utili.",
    },
    5: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.10,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento ruota su prezzo kWh, costo di commercializzazione e recesso dopo confronto contrattuale.",
        "sentiment_reason": "Valutazione mista: E.ON ha quota di commercializzazione più bassa, ma il confronto porta al recesso.",
    },
    6: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.35,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "Analisi comparativa di quota fissa, energia e dispacciamento con E.ON come offerta più conveniente.",
        "sentiment_reason": "Segnale positivo indiretto: E.ON risulta più conveniente nel calcolo annuo riportato.",
    },
    7: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "La domanda riguarda la convenienza di due offerte E.ON e lo scarto fra simulazioni.",
        "sentiment_reason": "Domanda tecnica senza giudizio conclusivo su E.ON.",
    },
    8: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": -0.45,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il cuore è la trasparenza del calcolatore E.ON: imposte e accise sembrano escluse nonostante il testo.",
        "sentiment_reason": "Critica concreta alla chiarezza del preventivo E.ON sulle imposte incluse.",
    },
    9: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento chiede se E.ON sia affidabile dopo un confronto economico.",
        "sentiment_reason": "Domanda pura sull'affidabilità, senza esperienza o giudizio diretto.",
    },
    10: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.20,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento misura il risparmio atteso e reale dopo passaggio a E.ON.",
        "sentiment_reason": "Risparmio reale presente ma inferiore alle aspettative, con tono deluso.",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.05,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il focus resta sul risparmio da verificare e sulla permanenza temporanea con E.ON.",
        "sentiment_reason": "Giudizio quasi neutro: l'utente resta con E.ON ma valuta nuove simulazioni e possibili alternative.",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.10,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento parla di deposito, quota fissa e possibili alternative più convenienti.",
        "sentiment_reason": "Segnale lievemente critico: E.ON non richiede urgenza di cambio, ma la quota fissa pesa rispetto ad alternative.",
    },
    13: {
        "excluded": True,
        "exclude_reason": "riferimento esplicito a wattene.it, escluso secondo guida operativa",
    },
    14: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "App, bolletta e digitale",
        "confidence": "alta",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento confronta E.ON e Octopus, ma dichiara affidabilità e assenza di problemi con E.ON.",
        "sentiment_reason": "E.ON viene giudicata affidabile e senza problemi, pur risultando meno forte di Octopus su bonus, app e cambio tariffa.",
    },
    15: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "misto",
        "q_i": 0.75,
        "cluster_reason": "Valutazione generale positiva di E.ON, con confronto sui costi fissi rispetto a Octopus.",
        "sentiment_reason": "Segnale positivo: E.ON e Octopus vanno bene entrambi e l'esperienza familiare con E.ON è sempre andata bene.",
    },
    16: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il tema principale è l'interfaccia web E.ON, descritta come lenta e difficile da usare.",
        "sentiment_reason": "Critica digitale netta: E.ON è conveniente ma l'interfaccia web viene giudicata molto negativa.",
    },
    17: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il problema è il mancato cambio verso una nuova offerta E.ON.",
        "sentiment_reason": "Esperienza negativa: l'utente lascia E.ON perché non volevano attivare subito la nuova offerta.",
    },
    18: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.10,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il confronto riguarda prezzo fisso E.ON per 12 mesi contro offerta più lunga e più cara.",
        "sentiment_reason": "Segnale bilanciato: E.ON è più economica, ma la durata di 12 mesi spinge l'utente verso Illumia.",
    },
    19: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento ripete il confronto tra prezzo E.ON basso e durata del blocco giudicata rischiosa.",
        "sentiment_reason": "Neutro: prezzo E.ON più basso, ma blocco di 12 mesi considerato meno rassicurante.",
    },
    20: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.10,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento parla del passaggio a E.ON e del bonus referral.",
        "sentiment_reason": "Informazione leggermente positiva sul passaggio e sul bonus, senza giudizio forte sul servizio.",
    },
    21: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "E.ON viene scartata per durata del prezzo fisso di soli 12 mesi.",
        "sentiment_reason": "Critica economico-contrattuale: la durata del prezzo fisso porta l'utente a scegliere Pulsee.",
    },
    22: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "media",
        "s_i": 0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Giudizio generale positivo su E.ON luce, collegato a offerte a prezzo fisso.",
        "sentiment_reason": "Cliente E.ON per la luce dichiara di trovarsi bene.",
    },
    23: {
        "excluded": True,
        "exclude_reason": "riferimento esplicito a wattene.it, escluso secondo guida operativa",
    },
    24: {
        "excluded": True,
        "exclude_reason": "non valuta E.ON come fornitore energia: cita solo Kraken in un confronto su Octopus",
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "bassa",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "E.ON è citata come fornitore gas attuale, ma il commento discute soprattutto consumi e convenienza generale.",
        "sentiment_reason": "Informativo e quasi neutro: non contiene un giudizio specifico su E.ON.",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.25,
        "target_scope": "indiretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento segnala un'offerta E.ON a 0,09 €/kWh su prima attivazione.",
        "sentiment_reason": "Segnale positivo lieve sulla convenienza dell'offerta trovata.",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "secondary": "",
        "confidence": "media",
        "s_i": 0.15,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "E.ON viene citata come opzione a prezzo fisso con valori energia e gas.",
        "sentiment_reason": "Informativo-neutro: E.ON è tra le opzioni fisse disponibili, senza giudizio esplicito.",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": -0.15,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento spiega che il prezzo finito E.ON a 0,19 €/kWh non è realistico con oneri e imposte.",
        "sentiment_reason": "Segnale prudente e quasi neutro: ridimensiona un claim di prezzo finale troppo basso.",
    },
    29: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.55,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento parla di volture su offerte ereditate come E.ON Flex e consiglia il cambio fornitore.",
        "sentiment_reason": "Critica forte alle condizioni ereditate e invito a non attendere un'altra bolletta E.ON.",
    },
    30: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": 0.20,
        "target_scope": "indiretto",
        "q_i": 0.75,
        "cluster_reason": "E.ON è citata tra le proposte decisamente migliori rispetto al contratto analizzato.",
        "sentiment_reason": "Segnale positivo lieve: E.ON appare come alternativa migliore, senza esperienza diretta.",
    },
    31: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "alta",
        "s_i": 0.25,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento segnala passaggio a E.ON fissa con prezzo kWh dichiarato.",
        "sentiment_reason": "Segnale positivo lieve: scelta diretta di E.ON fissa a prezzo indicato.",
    },
    32: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "media",
        "s_i": 0.65,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Giudizio generale positivo da cliente di lungo periodo, con accento su serietà delle persone.",
        "sentiment_reason": "Cliente da anni, si trova molto bene e definisce E.ON seria.",
    },
    33: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.45,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento riguarda un preventivo atteso da un mese, quindi una risposta commerciale/assistenza non arrivata.",
        "sentiment_reason": "Critica diretta al ritardo di un mese nella risposta al preventivo.",
    },
    34: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Attivazione e cambio fornitore",
        "confidence": "media",
        "s_i": -0.55,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Giudizio generale di insoddisfazione da cliente, con intenzione di passare ad altro fornitore.",
        "sentiment_reason": "Cliente insoddisfatto che dichiara di voler lasciare E.ON.",
    },
    35: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": 0.75,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Il commento elogia velocità, precisione e disponibilità, segnali tipici del servizio.",
        "sentiment_reason": "Elogio netto: veloci, precisi, disponibili e top.",
    },
    36: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.55,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il problema principale è un passaggio verso E.ON previsto per il giorno stesso ma non ancora avvenuto.",
        "sentiment_reason": "Esperienza negativa sul processo di attivazione/cambio non completato nei tempi attesi.",
    },
    37: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.70,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento accusa una promozione E.ON di essere ingannevole, collegandola a costi di commercializzazione elevati.",
        "sentiment_reason": "Critica forte: offerta percepita come ingannevole e rimborso compensato da costi annui alti.",
    },
    38: {
        "cluster": "App, bolletta e digitale",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.35,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento chiede una simulazione di fattura completa e critica bollette ritenute inutili.",
        "sentiment_reason": "Critica moderata sulla chiarezza documentale e sulla mancanza di un fac simile con costi completi.",
    },
    39: {
        "cluster": "Tariffe e risparmio",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.00,
        "target_scope": "diretto",
        "q_i": 0.25,
        "cluster_reason": "Domanda pura sulla quota di commercializzazione mensile.",
        "sentiment_reason": "Richiesta informativa senza giudizio positivo o negativo su E.ON.",
    },
    40: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": -0.90,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il commento descrive assistenza post-vendita su caldaia, telefonate ripetute e garanzia percepita inutile.",
        "sentiment_reason": "Critica molto forte: informazioni assenti, assistenza zero, molte telefonate e giudizio imbarazzante.",
    },
    41: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "confidence": "media",
        "s_i": -0.50,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento contesta l'incapacità del supporto di simulare una fattura con tutti i costi.",
        "sentiment_reason": "Critica diretta alla risposta ricevuta: nessuno sembra in grado di simulare una fattura completa.",
    },
    42: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": 0.85,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Giudizio generale molto positivo da cliente da circa sette anni, con riferimento alla convenienza.",
        "sentiment_reason": "Elogio forte: E.ON viene definita la migliore, vantaggiosa e ottima scelta.",
    },
    43: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "",
        "confidence": "alta",
        "s_i": 0.80,
        "target_scope": "diretto",
        "q_i": 0.50,
        "cluster_reason": "Esperienza generale molto lunga come cliente gas e luce.",
        "sentiment_reason": "Cliente dal 2007 dichiara di trovarsi benissimo.",
    },
    44: {
        "cluster": "Assistenza e cambio tariffa",
        "secondary": "Reputazione e trasparenza",
        "confidence": "alta",
        "s_i": 0.80,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento distingue E.ON dagli altri soprattutto per l'ottimo servizio clienti.",
        "sentiment_reason": "Esperienza positiva su casa e negozio, nessun problema e servizio clienti ottimo.",
    },
    45: {
        "cluster": "Reputazione e trasparenza",
        "secondary": "Tariffe e risparmio",
        "confidence": "alta",
        "s_i": -0.75,
        "target_scope": "diretto",
        "q_i": 0.75,
        "cluster_reason": "Il commento accusa discrepanza tra prezzi pubblicizzati e applicati, oltre a costi di trasporto elevati.",
        "sentiment_reason": "Critica forte alla trasparenza prezzi: condizioni pubblicizzate percepite come diverse da quelle applicate.",
    },
    46: {
        "cluster": "Attivazione e cambio fornitore",
        "secondary": "Assistenza e cambio tariffa",
        "confidence": "alta",
        "s_i": -0.85,
        "target_scope": "diretto",
        "q_i": 1.00,
        "cluster_reason": "Il problema principale è la disdetta/recesso non conclusa, con contratto ancora attivo e bollette successive.",
        "sentiment_reason": "Esperienza molto negativa: nessuna risposta alla disdetta, conferma telefonica inutile e bollette dopo oltre due mesi.",
    },
}


def label_for(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def normalize(value: str | None) -> str:
    return " ".join((value or "").split())


def recency_score(value: str | None) -> tuple[float, str]:
    text = normalize(value).lower()
    if not text:
        return 0.80, "data mancante: r_i=0.80"

    month_match = re.search(r"(\d+)\s+mes", text)
    if month_match:
        months = int(month_match.group(1))
        if months <= 6:
            return 1.00, f"{text}: ultimi 180 giorni"
        if months <= 9:
            return 0.90, f"{text}: 181-270 giorni"
        return 0.80, f"{text}: 271 giorni - 1 anno"

    year_match = re.search(r"(\d+)\s+ann", text)
    if year_match:
        years = int(year_match.group(1))
        if years <= 1:
            return 0.65, f"{text}: 1-2 anni"
        if years <= 2:
            return 0.50, f"{text}: 2-3 anni"
        return 0.35, f"{text}: oltre 3 anni"

    month_names = {
        "gennaio": 1,
        "febbraio": 2,
        "marzo": 3,
        "aprile": 4,
        "maggio": 5,
        "giugno": 6,
        "luglio": 7,
        "agosto": 8,
        "settembre": 9,
        "ottobre": 10,
        "novembre": 11,
        "dicembre": 12,
    }
    for month_name, month in month_names.items():
        if month_name in text:
            year_match = re.search(r"(20\d{2})", text)
            if year_match:
                comment_date = date(int(year_match.group(1)), month, 15)
                return recency_from_age((TODAY - comment_date).days, text)

    try:
        comment_date = date.fromisoformat(text)
        return recency_from_age((TODAY - comment_date).days, text)
    except ValueError:
        return 0.80, f"{text}: data non normalizzata, r_i=0.80"


def recency_from_age(age_days: int, label: str) -> tuple[float, str]:
    if age_days <= 180:
        return 1.00, f"{label}: ultimi 180 giorni"
    if age_days <= 270:
        return 0.90, f"{label}: 181-270 giorni"
    if age_days <= 365:
        return 0.80, f"{label}: 271 giorni - 1 anno"
    if age_days <= 730:
        return 0.65, f"{label}: 1-2 anni"
    if age_days <= 1095:
        return 0.50, f"{label}: 2-3 anni"
    return 0.35, f"{label}: oltre 3 anni"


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


def write_xlsx(path: Path, sheet_name: str, headers: list[str], rows: list[dict]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name[:31]
    ws.append(headers)
    for row in rows:
        ws.append([row.get(header, "") for header in headers])
    style_sheet(ws)
    wb.save(path)


def write_csv(path: Path, headers: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def write_markdown_table(path: Path, headers: list[str], rows: list[dict], title: str) -> None:
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# {title}\n\n")
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("| " + " | ".join(["---"] * len(headers)) + " |\n")
        for row in rows:
            values = []
            for header in headers:
                value = row.get(header, "")
                if isinstance(value, float):
                    value = f"{value:.4f}"
                value = str(value).replace("\n", "<br>").replace("|", "\\|")
                values.append(value)
            f.write("| " + " | ".join(values) + " |\n")


def load_raw_rows() -> list[dict]:
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build_rows(raw_rows: list[dict]) -> tuple[list[dict], list[dict], Counter]:
    if len(raw_rows) != len(ANNOTATIONS):
        raise RuntimeError(f"Expected {len(ANNOTATIONS)} annotations, found {len(raw_rows)} raw rows")

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw_index, raw in enumerate(raw_rows, start=1):
        ann = ANNOTATIONS[raw_index]
        comment_id = f"{PROVIDER_KEY}-{raw_index:03d}"
        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "fornitore": PROVIDER_NAME,
            "platform": raw.get("PLATFORM") or "",
            "author": raw.get("AUTHOR") or "anonimo",
            "source_url": raw.get("SOURCE_URL") or "",
            "date_raw": raw.get("data") or raw.get("DATE") or "",
            "source_n": raw.get("n") or "",
            "commento": raw.get("TEXT") or "",
        }

        if ann.get("excluded"):
            reason = ann["exclude_reason"]
            excluded_counter[reason] += 1
            clustering_rows.append(
                {
                    **base,
                    "cluster": "",
                    "cluster_confidence": "",
                    "cluster_secondario": "",
                    "cluster_motivo": "",
                    "review_cluster": "false",
                    "excluded": "true",
                    "exclude_reason": reason,
                }
            )
            continue

        cluster = ann["cluster"]
        if cluster not in CLUSTERS:
            raise RuntimeError(f"Invalid cluster at row {raw_index}: {cluster}")

        score = float(ann["s_i"])
        q_i = float(ann["q_i"])
        r_i, r_note = recency_score(base["date_raw"])
        w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
        confidence = ann["confidence"]

        clustering_row = {
            **base,
            "cluster": cluster,
            "cluster_confidence": confidence,
            "cluster_secondario": ann["secondary"],
            "cluster_motivo": ann["cluster_reason"],
            "review_cluster": "true" if confidence != "alta" else "false",
            "excluded": "false",
            "exclude_reason": "",
        }
        clustering_rows.append(clustering_row)
        sentiment_rows.append(
            {
                **clustering_row,
                "s_i": round(score, 4),
                "label_sentiment": label_for(score),
                "target_scope": ann["target_scope"],
                "motivazione_sentiment": ann["sentiment_reason"],
                "q_i": round(q_i, 4),
                "r_i": round(r_i, 4),
                "w_i": round(w_i, 4),
                "r_note": r_note,
            }
        )

    return clustering_rows, sentiment_rows, excluded_counter


def compute_scores(sentiment_rows: list[dict]) -> tuple[list[dict], float, float]:
    scoring_rows = []
    by_cluster = defaultdict(list)
    for row in sentiment_rows:
        by_cluster[row["cluster"]].append(row)

    overall = 0.0
    raw_overall = 0.0
    for cluster in CLUSTERS:
        rows = by_cluster[cluster]
        n = len(rows)
        total_w = sum(float(row["w_i"]) for row in rows)
        mu = 0.0 if n == 0 or math.isclose(total_w, 0.0) else sum(float(row["w_i"]) * float(row["s_i"]) for row in rows) / total_w
        bonus_raw = B + B * mu
        raw_score = 5 + bonus_raw
        lam = n / (n + M) if n else 0.0
        bonus = lam * bonus_raw + (1 - lam) * B
        score_k = 5 + bonus
        distribution = Counter(row["label_sentiment"] for row in rows)
        scoring_row = {
            "cluster": cluster,
            "alpha_k": ALPHA[cluster],
            "n_k": n,
            "sum_w_i": round(total_w, 4),
            "mu_k": round(mu, 4),
            "Bonus_k_raw": round(bonus_raw, 4),
            "Score_k_raw": round(raw_score, 4),
            "lambda_k": round(lam, 4),
            "Bonus_k": round(bonus, 4),
            "Score_k": round(score_k, 4),
            "positivi": distribution["positivo"],
            "neutri": distribution["neutro"],
            "negativi": distribution["negativo"],
        }
        scoring_rows.append(scoring_row)
        overall += ALPHA[cluster] * score_k
        raw_overall += ALPHA[cluster] * raw_score

    return scoring_rows, overall, raw_overall


def latest_provider_scores() -> list[tuple[str, float]]:
    report = ROOT / "reports/riepilogo_punteggi_fornitori_2026-05-26.md"
    scores = []
    if not report.exists():
        return scores
    in_table = False
    for line in report.read_text(encoding="utf-8").splitlines():
        if line.strip() == "## Punteggi":
            in_table = True
            continue
        if in_table and line.startswith("## "):
            break
        if not in_table or not line.startswith("|"):
            continue
        parts = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(parts) < 6 or parts[0] in {"Rank", "---:"}:
            continue
        try:
            scores.append((parts[1], float(parts[5])))
        except ValueError:
            continue
    return scores


def main() -> None:
    for directory in (CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    raw_rows = load_raw_rows()
    clustering_rows, sentiment_rows, excluded_counter = build_rows(raw_rows)
    scoring_rows, overall, raw_overall = compute_scores(sentiment_rows)

    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    sentiment_distribution = Counter(row["label_sentiment"] for row in sentiment_rows)
    confidence_counts = Counter(row["cluster_confidence"] for row in sentiment_rows)

    ranking_scores = latest_provider_scores()
    hypothetical_ranking = sorted(ranking_scores + [(PROVIDER_NAME, round(overall, 4))], key=lambda item: item[1], reverse=True)
    hypothetical_position = next(index for index, (provider, _) in enumerate(hypothetical_ranking, start=1) if provider == PROVIDER_NAME)

    cluster_headers = [
        "comment_id",
        "raw_row",
        "fornitore",
        "platform",
        "author",
        "source_url",
        "date_raw",
        "source_n",
        "cluster",
        "cluster_confidence",
        "cluster_secondario",
        "cluster_motivo",
        "review_cluster",
        "excluded",
        "exclude_reason",
        "commento",
    ]
    sentiment_headers = cluster_headers[:-1] + [
        "s_i",
        "label_sentiment",
        "target_scope",
        "motivazione_sentiment",
        "q_i",
        "r_i",
        "w_i",
        "r_note",
        "commento",
    ]
    score_headers = [
        "cluster",
        "alpha_k",
        "n_k",
        "sum_w_i",
        "mu_k",
        "Bonus_k_raw",
        "Score_k_raw",
        "lambda_k",
        "Bonus_k",
        "Score_k",
        "positivi",
        "neutri",
        "negativi",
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
        f"E.ON - Export clustering {OUTPUT_VERSION}",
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
        f"E.ON - Sentiment e pesi per commento {OUTPUT_VERSION}",
    )

    write_csv(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.csv", score_headers, scoring_rows)
    write_xlsx(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}_readable.xlsx",
        f"{PROVIDER_KEY}_score_{OUTPUT_VERSION}",
        score_headers,
        scoring_rows,
    )
    write_markdown_table(
        SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.md",
        score_headers,
        scoring_rows,
        f"E.ON - Score cluster {OUTPUT_VERSION}",
    )

    summary = {
        "provider": PROVIDER_NAME,
        "version": OUTPUT_VERSION,
        "generated_at": TODAY.isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "sentiment_distribution": {label: sentiment_distribution[label] for label in ("positivo", "neutro", "negativo")},
        "target_scope_distribution": dict(Counter(row["target_scope"] for row in sentiment_rows)),
        "cluster_confidence_distribution": dict(confidence_counts),
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "formula": {"B": B, "m": M, "alpha": ALPHA},
        "raw_overall": round(raw_overall, 6),
        "overall": round(overall, 6),
        "hypothetical_ranking_source": f"reports/riepilogo_punteggi_fornitori_2026-05-26.md + E.ON {OUTPUT_VERSION}",
        "hypothetical_position": hypothetical_position,
        "hypothetical_total_providers": len(hypothetical_ranking),
        "cluster_scores": scoring_rows,
    }

    (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        f"# Punteggio finale E.ON {OUTPUT_VERSION}",
        "",
        f"- Fonte raw: `{summary['source_raw_csv']}`",
        f"- Commenti grezzi: `{summary['raw_rows']}`",
        f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`",
        f"- Commenti esclusi: `{summary['excluded_comments']}`",
        f"- Pos/Neu/Neg: `{summary['sentiment_distribution']['positivo']}/{summary['sentiment_distribution']['neutro']}/{summary['sentiment_distribution']['negativo']}`",
        f"- Raw senza robustezza: `{summary['raw_overall']:.3f}/10`",
        f"- Overall finale: `{summary['overall']:.3f}/10`",
        f"- Posizione ipotetica: `#{summary['hypothetical_position']} su {summary['hypothetical_total_providers']}`",
        "",
        "## Conteggi cluster",
        "",
        "| Cluster | Primario | Secondario |",
        "|---|---:|---:|",
    ]
    for cluster in CLUSTERS:
        lines.append(f"| {cluster} | {primary_counts[cluster]} | {secondary_counts[cluster]} |")
    lines.extend(
        [
            "",
            "## Score cluster",
            "",
            "| Cluster | n | Pos/Neu/Neg | Raw | Lambda | Finale |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in scoring_rows:
        lines.append(
            f"| {row['cluster']} | {row['n_k']} | {row['positivi']}/{row['neutri']}/{row['negativi']} | "
            f"{row['Score_k_raw']:.2f} | {row['lambda_k']:.3f} | {row['Score_k']:.2f} |"
        )
    lines.extend(["", "## Esclusioni", ""])
    for row in clustering_rows:
        if row["excluded"] == "true":
            lines.append(f"- `{row['comment_id']}`: {row['exclude_reason']}")
    lines.append("")
    (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    source_log = [
        f"# Source log E.ON {OUTPUT_VERSION}",
        "",
        "## Input",
        f"- File raw: `{summary['source_raw_csv']}`",
        f"- Righe CSV lette: `{summary['raw_rows']}`",
        f"- Commenti inclusi: `{summary['included_comments']}`",
        f"- Commenti esclusi: `{summary['excluded_comments']}`",
        "",
        "## Guide operative usate",
        "- `SKILL.md`",
        "- `instructions/linee_guida_clustering_commenti_fornitori.md`",
        "- `instructions/linee_guida_sentiment_fornitori.md`",
        "- `instructions/metodo_punteggio_commenti_operativo.md`",
        "- `references/comments-input-format.md`",
        "- `references/scoring-method.md`",
        "",
        "## Output generati",
        f"- `{CLUSTER_DIR.relative_to(ROOT)}/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}.csv`",
        f"- `{CLUSTER_DIR.relative_to(ROOT)}/{PROVIDER_KEY}_clustering_export_{OUTPUT_VERSION}_readable.xlsx`",
        f"- `{SENTIMENT_DIR.relative_to(ROOT)}/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}.csv`",
        f"- `{SENTIMENT_DIR.relative_to(ROOT)}/{PROVIDER_KEY}_sentiment_per_commento_{OUTPUT_VERSION}_readable.xlsx`",
        f"- `{SCORING_DIR.relative_to(ROOT)}/{PROVIDER_KEY}_score_cluster_{OUTPUT_VERSION}.csv`",
        f"- `{SCORING_DIR.relative_to(ROOT)}/punteggio_finale_{PROVIDER_KEY}_{OUTPUT_VERSION}.json`",
    ]
    (REPORTS_DIR / f"source-log-eon-{OUTPUT_VERSION}.md").write_text("\n".join(source_log) + "\n", encoding="utf-8")

    validation = [
        f"# Input validation E.ON {OUTPUT_VERSION}",
        "",
        "## Sintesi",
        f"- Commenti grezzi: `{summary['raw_rows']}`",
        f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`",
        f"- Commenti esclusi: `{summary['excluded_comments']}`",
        f"- Overall finale: `{summary['overall']:.3f}/10`",
        f"- Posizione ipotetica: `#{summary['hypothetical_position']} su {summary['hypothetical_total_providers']}`",
        "",
        "## Conteggi cluster",
        "",
        "| Cluster | Primario | Secondario |",
        "|---|---:|---:|",
    ]
    for cluster in CLUSTERS:
        validation.append(f"| {cluster} | {primary_counts[cluster]} | {secondary_counts[cluster]} |")
    validation.extend(
        [
            "",
            "## Esclusioni",
            "",
        ]
    )
    for row in clustering_rows:
        if row["excluded"] == "true":
            validation.append(f"- `{row['comment_id']}`: {row['exclude_reason']}")
    validation.extend(
        [
            "",
            "## Limiti",
            "",
            "- Il dataset è molto concentrato su tariffe e convenienza; app, assistenza e attivazione hanno pochi commenti primari.",
            "- Le date relative sono state normalizzate rispetto al 2026-06-02, data corrente del thread.",
            "- La posizione in classifica è ipotetica perché aggiunge E.ON al riepilogo del 2026-05-26 senza rigenerare le altre run.",
        ]
    )
    (REPORTS_DIR / f"input-validation-eon-{OUTPUT_VERSION}.md").write_text("\n".join(validation) + "\n", encoding="utf-8")

    print(f"E.ON included={len(sentiment_rows)} excluded={summary['excluded_comments']} raw={raw_overall:.3f} overall={overall:.3f}")
    print(f"hypothetical_position=#{hypothetical_position}/{len(hypothetical_ranking)}")
    for row in scoring_rows:
        print(
            f"{row['cluster']}: n={row['n_k']} pos/neu/neg={row['positivi']}/{row['neutri']}/{row['negativi']} "
            f"raw={row['Score_k_raw']:.3f} score={row['Score_k']:.3f}"
        )
    print("primary_counts", dict(primary_counts))
    print("secondary_counts", dict(secondary_counts))


if __name__ == "__main__":
    main()
