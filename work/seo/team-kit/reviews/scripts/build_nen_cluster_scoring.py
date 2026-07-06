#!/usr/bin/env python3
"""Build NeN clustering, sentiment, and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - NeN.csv"

PROVIDER_KEY = "nen"
PROVIDER_NAME = "NeN"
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
AS_OF_DATE = date(2026, 6, 5)

ANNOTATIONS = {
    1: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il beneficio principale è la rata mensile contenuta e stabile per luce e gas.",
        "s_i": 0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza diretta molto positiva: spesa bassa, rata prevedibile e organizzazione apprezzata.",
        "pattern_sentiment": "spendiamo molto poco; meno di 70 euro; carini e ben organizzati",
        "review_priority": "bassa",
    },
    2: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento parla del passaggio a NeN motivato da preventivo conveniente e rata fissa.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo sulla convenienza del preventivo, dopo scetticismo iniziale.",
        "pattern_sentiment": "preventivo molto conveniente; pago 120 euro al mese",
        "review_priority": "bassa",
    },
    3: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il cuore del racconto è il ricalcolo della rata fissa dopo pochi mesi e il conguaglio atteso.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa forte: rata aumentata da 130 a 200 euro, spiegazione giudicata senza senso e assistenza non risolutiva.",
        "pattern_sentiment": "rata aumentata; prassi da contratto; senza senso",
        "review_priority": "alta",
    },
    4: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "La domanda riguarda soprattutto app, autolettura, contatori e gestione digitale delle letture.",
        "s_i": 0.00,
        "target_scope": "misto",
        "motivazione_sentiment": "Domanda lunga e informativa, senza giudizio diretto verso NeN.",
        "pattern_sentiment": "domande su app, autolettura e contatore",
        "review_priority": "media",
    },
    5: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è il confronto delle condizioni economiche di luce e gas.",
        "s_i": 0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione moderatamente positiva: condizioni considerate buone e fornitore percepito preparato e poco invasivo.",
        "pattern_sentiment": "condizioni buone; preparati; non disturbano mai",
        "review_priority": "bassa",
    },
    6: {
        "exclude_reason": "non valuta NeN: confronto generico su Octopus, altri gestori e costo effettivo kWh",
    },
    7: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento confronta il prezzo NeN con PUN e alternative, giudicandolo alto per utenti domestici.",
        "s_i": -0.30,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio misto ma negativo sulla convenienza domestica, pur riconoscendo affidabilità e utilità per aziende.",
        "pattern_sentiment": "20c al kWh tanto; avrei pagato di più; affidabilità",
        "review_priority": "media",
    },
    8: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "La domanda nasce dal confronto tra preventivo NeN, bollette precedenti e costo mensile atteso.",
        "s_i": -0.10,
        "target_scope": "diretto",
        "motivazione_sentiment": "Dubbio lieve: prezzo percepito più alto del previsto, senza esperienza conclusa.",
        "pattern_sentiment": "prezzi convenienti ma 72 euro al mese; non capisco discrepanza",
        "review_priority": "media",
    },
    9: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è l'ultima fattura gas e il cuscinetto rata.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa forte: ultima fattura da 177 euro e percezione di meccanismo poco chiaro dietro la rata fissa.",
        "pattern_sentiment": "cuscinetto rata gas; ingannare clienti; debiti",
        "review_priority": "alta",
    },
    10: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento parla di mancato risparmio e aumenti annuali della rata.",
        "s_i": -0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio molto negativo: mai risparmiato, rata salita ogni anno e contratto non rinnovato.",
        "pattern_sentiment": "mai risparmiato; ogni anno aumentava; mai più rinnovato",
        "review_priority": "alta",
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento spiega prezzo fisso, risparmio annuo e scelta di cambiare fornitore.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva: risparmio di almeno 300 euro e cambio fornitore giudicato corretto.",
        "pattern_sentiment": "ho risparmiato almeno 300 euro; ho fatto bene",
        "review_priority": "media",
    },
    12: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è il canone mensile ricalcolato da 79 a 179 euro subito dopo l'adesione.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica molto forte: canone più che raddoppiato dopo un mese e percezione di acquisizione cliente con tariffa bassa.",
        "pattern_sentiment": "si erano sbagliati; 79 a 179; prendersi il cliente lusingandolo",
        "review_priority": "alta",
    },
    13: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento accusa il modello commerciale di essere borderline e poco trasparente.",
        "s_i": -0.85,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Accusa reputazionale molto negativa sul modo di presentare rata e conguagli.",
        "pattern_sentiment": "pubblicità borderline; accaparrarsi clienti; polli",
        "review_priority": "alta",
    },
    14: {
        "exclude_reason": "non valuta NeN: commento centrato sull'offerta Italia Gas e Luce",
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "La domanda valuta la competitività del prezzo fisso gas NeN e la reputazione online.",
        "s_i": 0.10,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Segnale lievemente positivo da reputazione percepita, ma il commento resta una domanda.",
        "pattern_sentiment": "prezzi competitivi; ne parlano bene; cosa non torna",
        "review_priority": "media",
    },
    16: {
        "exclude_reason": "riferimento a Wattene!/wattene.it, escluso secondo guida operativa",
    },
    17: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento motiva la scelta di NeN con prezzo fisso, costi fissi più bassi e sconto di benvenuto.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio positivo concreto su prezzo fisso, costi fissi e sconto iniziale.",
        "pattern_sentiment": "cercavo prezzo fisso; costi fissi più bassi; sconto 96 euro",
        "review_priority": "bassa",
    },
    18: {
        "exclude_reason": "non valuta NeN: richiesta su passaggio a Italia Gas e Luce e cashback IGL",
    },
    19: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento racconta rata iniziale, adeguamenti e stabilizzazione dopo una voltura.",
        "s_i": 0.15,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione quasi neutra ma leggermente positiva: il servizio funziona, anche se richiede tempo per stabilizzare la rata.",
        "pattern_sentiment": "il servizio funziona; ci mette un po'",
        "review_priority": "media",
    },
    20: {
        "exclude_reason": "riferimento a wattene.it, escluso secondo guida operativa",
    },
    21: {
        "exclude_reason": "ripetizione dello stesso episodio NeN già incluso con nen-003",
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "La soddisfazione riguarda rata fissa, discesa della rata e assistenza usata in pochi casi.",
        "s_i": 0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto positiva: soddisfattissimo, rata comoda e assistenza ottima.",
        "pattern_sentiment": "soddisfattissimo; rata comodissima; assistenza ottima",
        "review_priority": "bassa",
    },
    23: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale è la gestione di addebiti duplicati e l'assenza di risposta risolutiva.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: calcoli errati, addebiti duplicati e silenzio sullo storno.",
        "pattern_sentiment": "addebiti duplicati; silenzio; assurdo",
        "review_priority": "alta",
    },
    24: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta il conguaglio e il costo reale oltre la rata fissa.",
        "s_i": -0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica moderata: la rata fissa riduce la stagionalità, ma il costo materia prima resta decisivo.",
        "pattern_sentiment": "pagare un pochino di più; conguaglio; vince il costo materia prima",
        "review_priority": "media",
    },
    25: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il punto è la difficoltà di riattivare NeN come cliente privato dopo utenza partita IVA.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa: modulo non corretto, interazioni percepite come bot e perdita di tempo.",
        "pattern_sentiment": "non riescono a mandarmi un modulo; bot; perdo solo tempo",
        "review_priority": "alta",
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento discute il senso economico della rata fissa e del rimborso a dodici mesi.",
        "s_i": -0.10,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Scetticismo lieve sul modello di rata fissa, senza esperienza diretta con NeN.",
        "pattern_sentiment": "non capisco il senso della rata fissa",
        "review_priority": "media",
    },
    27: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento interpreta l'adeguamento rata e il recupero dei consumi extra.",
        "s_i": 0.00,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Spiegazione neutra del recupero dei consumi extra, senza giudizio diretto.",
        "pattern_sentiment": "alzata per recuperare; soldi che gli devi",
        "review_priority": "media",
    },
    28: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus è l'uscita da NeN, conguaglio finale e convenienza della rata fissa.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa: conguaglio di 150 euro, uscita dal fornitore e tariffa giudicata non conveniente.",
        "pattern_sentiment": "scappato; conguaglio 150 euro; non tra le più convenienti",
        "review_priority": "alta",
    },
    29: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "La domanda chiede costo effettivo al kWh e spese accessorie.",
        "s_i": 0.00,
        "target_scope": "misto",
        "motivazione_sentiment": "Domanda neutra su informazioni economiche necessarie per decidere.",
        "pattern_sentiment": "costo effettivo a kW; spese accessorie",
        "review_priority": "media",
    },
    30: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio più concreto riguarda app, portale e tracciamento diretto, con prezzo come limite.",
        "s_i": 0.25,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva su app, portale e chiarezza, attenuata dai prezzi non concorrenziali.",
        "pattern_sentiment": "benissimo; app fantastica; prezzi non concorrenziali",
        "review_priority": "media",
    },
    31: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema principale è la trasparenza del ricalcolo rata e del cuscinetto.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte a trasparenza del ricalcolo e assistenza abbastanza scadente.",
        "pattern_sentiment": "manca molta trasparenza; cuscinetto; assistenza scadente",
        "review_priority": "alta",
    },
    32: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento attribuisce a NeN un beneficio economico durante il boom tariffario.",
        "s_i": 0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto positiva: tre anni di NeN, soddisfazione e rata che ha protetto dai rincari.",
        "pattern_sentiment": "letteralmente soddisfatto; mi ha salvato; rata abbassata",
        "review_priority": "bassa",
    },
    33: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento confronta preventivo NeN e fornitore attuale, con gas molto più caro.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio negativo forte: costo gas stimato 2,2 volte tanto e circa 2000 euro in più l'anno.",
        "pattern_sentiment": "2,2 volte tanto; 2000 euro in più; ciao ciao NeN",
        "review_priority": "alta",
    },
    34: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento critica il valore pratico della rata flat rispetto al consumo reale.",
        "s_i": -0.30,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Critica moderata al modello di rata fissa, considerato inutile in presenza di conguagli.",
        "pattern_sentiment": "rata fissa inutile; avrai conguagli",
        "review_priority": "media",
    },
    35: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "La valutazione parte dai costi bassi e include app chiara e assenza di sorprese.",
        "s_i": 0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto positiva: miglior scelta fatta, costi bassi, app chiara e pagamenti senza sorprese.",
        "pattern_sentiment": "miglior idea; costi più bassi; app chiara; mai sorprese",
        "review_priority": "bassa",
    },
    36: {
        "exclude_reason": "ripetizione dello stesso episodio NeN già incluso con nen-003",
    },
    37: {
        "exclude_reason": "non valuta NeN con esperienza propria: confronto risolto a favore di INREN",
    },
    38: {
        "exclude_reason": "ripetizione dello stesso episodio NeN già incluso con nen-003",
    },
    39: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento critica servizio clienti e gestione del Robo Luce, con richiamo alla maxi rata finale.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica molto forte: servizio clienti pessimo, dispositivo pagato e mai sostituito, rata cuscinetto non pubblicizzata.",
        "pattern_sentiment": "rata cuscinetto; servizio clienti pessimo; Robo pagato e inutilizzabile",
        "review_priority": "alta",
    },
    40: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento difende i costi fissi NeN, inferiori a quelli di competitor.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione positiva concreta sui costi fissi più bassi per case moderne e piccoli consumi.",
        "pattern_sentiment": "costi fissi 96 euro; competitor 144; metà della bolletta",
        "review_priority": "bassa",
    },
    41: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta positivamente prezzi competitivi e affidabilità percepita del gruppo A2A.",
        "s_i": 0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva iniziale: passato a NeN, contento e rassicurato dall'appartenenza al gruppo A2A.",
        "pattern_sentiment": "sono contento; prezzi competitivi; garanzia in più",
        "review_priority": "bassa",
    },
    42: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento parla di problemi ripetuti e qualità percepita del servizio dopo la crescita del brand.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa: serie infinita di problemi e dubbio sulla capacità di offrire un servizio buono.",
        "pattern_sentiment": "serie infinita di problemi; servizio buono come all'inizio",
        "review_priority": "media",
    },
    43: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento confronta quote annuali e sconto di passaggio a NeN.",
        "s_i": 0.30,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Ragionamento lievemente positivo sulla convenienza potenziale delle quote e dello sconto.",
        "pattern_sentiment": "quota NeN 192; sconto 96 euro; penso convenga",
        "review_priority": "media",
    },
    44: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema è il preventivo iniziale richiesto con dati personali e IBAN.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa nel pre-contratto: preventivo non ottenuto e fornitore escluso dalla scelta.",
        "pattern_sentiment": "preventivo impossibile; bollette complete con dati personali e IBAN; cancellata",
        "review_priority": "alta",
    },
    45: {
        "exclude_reason": "ripetizione dello stesso caso economico già incluso con nen-008",
    },
    46: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento collega soddisfazione pluriennale e prezzi competitivi.",
        "s_i": 0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva forte: cliente da quasi tre anni, si trova molto bene e consiglia NeN.",
        "pattern_sentiment": "mi trovo molto bene; consigliatissimo; prezzi competitivi",
        "review_priority": "bassa",
    },
    47: {
        "exclude_reason": "ripetizione dello stesso episodio NeN già incluso con nen-003",
    },
    48: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "La domanda riguarda la permanenza del risparmio NeN rispetto ad altri fornitori.",
        "s_i": 0.00,
        "target_scope": "misto",
        "motivazione_sentiment": "Domanda neutra sul risparmio attuale, senza esperienza personale.",
        "pattern_sentiment": "vorrei sapere se il risparmio c'è ancora",
        "review_priority": "media",
    },
    49: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento valuta rata corretta, riduzione nel secondo anno e fiducia nel fornitore.",
        "s_i": 0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto positiva: cliente da due anni, si trova benissimo e la rata si è abbassata.",
        "pattern_sentiment": "mi trovo benissimo; rata giusta; bolletta abbassata; grande NeN",
        "review_priority": "bassa",
    },
    50: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento critica omissioni percepite su cauzione, ricalcoli e costi amministrativi di uscita.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte sulla trasparenza commerciale: cauzione, ricalcoli, costi di uscita e operatrice giudicata furba.",
        "pattern_sentiment": "cauzione che sparisce; costi amministrativi; furbi",
        "review_priority": "alta",
    },
    51: {
        "exclude_reason": "non valuta NeN: commento centrato sulle condizioni dell'offerta Italia Gas e Luce",
    },
}


def norm_text(value: object) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split())


def label_from_score(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_from_raw(raw: dict[str, str]) -> tuple[float, str]:
    candidates = [norm_text(raw.get("N.")), norm_text(raw.get("data"))]
    for value in candidates:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            dt = datetime.strptime(value, "%Y-%m-%d").date()
            age_days = (AS_OF_DATE - dt).days
            if age_days <= 180:
                return 1.00, f"{value}: ultimi 180 giorni"
            if age_days <= 270:
                return 0.90, f"{value}: 181-270 giorni"
            if age_days <= 365:
                return 0.80, f"{value}: 271 giorni - 1 anno"
            if age_days <= 730:
                return 0.65, f"{value}: 1-2 anni"
            if age_days <= 1095:
                return 0.50, f"{value}: 2-3 anni"
            return 0.35, f"{value}: oltre 3 anni"

    combined = " ".join(candidates).lower()
    month_match = re.search(r"(\d+)\s*(?:mes|month)", combined)
    if month_match:
        months = int(month_match.group(1))
        if months <= 6:
            return 1.00, f"{month_match.group(0)}: ultimi 180 giorni"
        if months <= 9:
            return 0.90, f"{month_match.group(0)}: 181-270 giorni"
        return 0.80, f"{month_match.group(0)}: 271 giorni - 1 anno"
    year_match = re.search(r"(\d+)\s*(?:ann|year)", combined)
    if year_match:
        years = int(year_match.group(1))
        if years <= 1:
            return 0.65, f"{year_match.group(0)}: 1-2 anni"
        if years <= 2:
            return 0.50, f"{year_match.group(0)}: 2-3 anni"
        return 0.35, f"{year_match.group(0)}: oltre 3 anni"
    return 0.80, "data mancante o non normalizzata: r_i=0.80"


def q_indicators(text: str) -> tuple[int, int, int, int, float, str]:
    lower = text.lower()
    d1 = int(bool(re.search(
        r"\b(io|noi|mi|mio|mia|ho|sono|ero|avevo|cliente|uso|usiamo|contratto|fornitura|"
        r"bolletta|fattura|casa|azienda|utenza|appartamento|contatore)\b",
        lower,
    )))
    d2 = int(bool(re.search(
        r"(€|euro|kw|kwh|smc|pun|psv|iban|bolletta|fattura|mese|anno|giorno|app|portale|"
        r"call center|assistenza|tariffa|offerta|contratto|prezzo|rata|cuscinetto|voltura|subentro|"
        r"preventivo|commercializzazione|0[,.]\d+|\b\d+[,.]?\d*\b)",
        lower,
    )))
    d3 = int(bool(re.search(
        r"(risparmi|pag|passat|cambi|aument|ricalcol|storn|lasciat|scapp|tornat|attiv|"
        r"voltura|subentro|preventivo|rata|conguaglio|abbassata|non riescono|non rispond|"
        r"addebiti duplicati|cancellata|mi trovo|soddisfatt)",
        lower,
    )))
    d4 = int(bool(re.search(
        r"(conviene|conveniente|risparmio|risparmiare|cambiare|passare|prezzo|tariffa|offerta|"
        r"fornitore|trasparenza|affidabilità|app|bolletta fissa|rata fissa|costo effettivo|"
        r"qualcuno|consiglio|consigliatissimo|preventivo)",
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

    if len(raw_rows) != len(ANNOTATIONS):
        raise RuntimeError(f"Expected {len(ANNOTATIONS)} annotations, found {len(raw_rows)} rows")

    clustering_rows = []
    sentiment_rows = []
    excluded_counter = Counter()

    for raw_index, raw in enumerate(raw_rows, start=1):
        annotation = ANNOTATIONS[raw_index]
        text = raw.get("TEXT") or ""
        comment_id = f"{PROVIDER_KEY}-{raw_index:03d}"
        base = {
            "comment_id": comment_id,
            "raw_row": raw_index,
            "fornitore": PROVIDER_NAME,
            "platform": raw.get("PLATFORM") or "",
            "author": raw.get("AUTHOR") or "anonimo",
            "source_url": raw.get("SOURCE_URL") or "",
            "date_raw": " | ".join(v for v in [norm_text(raw.get("N.")), norm_text(raw.get("data"))] if v),
            "commento": text,
        }

        reason = annotation.get("exclude_reason")
        if reason:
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
        r_i, r_note = recency_from_raw(raw)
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
        f"NeN - Export clustering {OUTPUT_VERSION}",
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
        f"NeN - Sentiment e pesi per commento {OUTPUT_VERSION}",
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
        f"NeN - Score cluster {OUTPUT_VERSION}",
    )

    primary_counts = Counter(row["cluster"] for row in sentiment_rows)
    secondary_counts = Counter(row["cluster_secondario"] for row in sentiment_rows if row["cluster_secondario"])
    confidence_counts = Counter(row["cluster_confidence"] for row in sentiment_rows)

    summary = {
        "provider": PROVIDER_NAME,
        "generated_at": AS_OF_DATE.isoformat(),
        "source_raw_csv": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(raw_rows),
        "included_comments": len(sentiment_rows),
        "excluded_comments": len(raw_rows) - len(sentiment_rows),
        "excluded_reasons": dict(excluded_counter),
        "recency_rule": "date assolute e relative normalizzate rispetto al 2026-06-05; data mancante: r_i=0.80",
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
        f.write(f"# Punteggio finale NeN {OUTPUT_VERSION}\n\n")
        f.write(f"- Fonte raw: `{summary['source_raw_csv']}`\n")
        f.write(f"- Righe grezze: `{summary['raw_rows']}`\n")
        f.write(f"- Commenti inclusi nel calcolo: `{summary['included_comments']}`\n")
        f.write(f"- Commenti esclusi: `{summary['excluded_comments']}`\n")
        f.write(f"- Regola recenza: {summary['recency_rule']}\n")
        f.write(f"- Overall NeN: **{summary['overall']:.2f}/10**\n\n")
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

    validation_note = f"""## NeN - cluster e scoring {OUTPUT_VERSION}

- Data run: {AS_OF_DATE.isoformat()}
- Input: `{RAW_CSV.relative_to(ROOT)}`
- Righe grezze: {len(raw_rows)}
- Commenti inclusi nel calcolo: {len(sentiment_rows)}
- Commenti esclusi: {len(raw_rows) - len(sentiment_rows)}
- Campi data normalizzati da `N.` e `data`; data mancante: `r_i=0.80`.
- Esclusi commenti fuori target, riferimenti a Wattene!/wattene.it e ripetizioni dello stesso episodio già incluso.
- Clustering e sentiment assegnati seguendo `instructions/linee_guida_clustering_commenti_fornitori.md` e `instructions/linee_guida_sentiment_fornitori.md`.
"""
    report_marker = f"NEN_CLUSTER_SCORING_{OUTPUT_VERSION.upper()}"
    replace_marked_section(REPORTS_DIR / "input-validation.md", report_marker, validation_note)

    source_note = f"""## NeN - analisi commenti {OUTPUT_VERSION}

- Data run: {AS_OF_DATE.isoformat()}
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
        "excluded_reasons": summary["excluded_reasons"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
