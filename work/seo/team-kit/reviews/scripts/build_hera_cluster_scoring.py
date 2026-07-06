#!/usr/bin/env python3
"""Build Hera clustering, sentiment and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - HERA.csv"

PROVIDER_KEY = "hera"
PROVIDER_NAME = "Hera"
VERSION = "v3"

CLUSTER_DIR = ROOT / f"runs/{PROVIDER_KEY}/clustering"
SENTIMENT_DIR = ROOT / f"runs/{PROVIDER_KEY}/sentiment"
SCORING_DIR = ROOT / f"runs/{PROVIDER_KEY}/scoring"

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
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus e la bolletta gas raddoppiata e la ricerca di un gestore piu economico.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa su costo gas molto aumentato, con richiesta esplicita di alternativa piu economica.",
        "pattern_sentiment": "bolletta gas doppia; gestore piu economico",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    2: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "L'accusa reputazionale nasce dal prezzo luce giudicato eccessivo.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio molto negativo sul prezzo luce, con avvertimento esplicito contro Hera.",
        "pattern_sentiment": "prezzo luce da ladri; attenti",
        "review_priority": "bassa",
        "d": [0, 0, 0, 1],
    },
    3: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "media",
        "cluster_motivo": "Il beneficio distintivo e il presidio territoriale, lo sportello e la risoluzione del problema contatore.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza complessivamente positiva con Hera, pur con prezzi non sempre bassi e rinnovi annuali da gestire.",
        "pattern_sentiment": "mi trovo bene; problema risolto; sportello; app migliorata",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    4: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento confronta capillarita territoriale e costi alti, con prevalenza sul prezzo.",
        "s_i": -0.35,
        "target_scope": "diretto",
        "motivazione_sentiment": "Assistenza territoriale riconosciuta, ma offerta a prezzo fisso giudicata tra le piu costose.",
        "pattern_sentiment": "capillare; tra le piu costose",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    5: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Il segnale piu specifico riguarda telefonate moleste, quindi pratica commerciale/percezione del brand.",
        "s_i": 0.10,
        "target_scope": "diretto",
        "motivazione_sentiment": "Il giudizio finale resta quasi positivo, ma e compensato dalla criticita sulle telefonate moleste.",
        "pattern_sentiment": "telefonate moleste; tutto bene",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    6: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "media",
        "cluster_motivo": "Partono bollette indecifrabili, sito in manutenzione e profili web/app separati; assistenza e costi sono secondari forti.",
        "s_i": -0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa con bollette poco leggibili, sito instabile, organizzazione interna e penali.",
        "pattern_sentiment": "bollette indecifrabili; sito in manutenzione; profili separati; sconsiglio",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    7: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il caso concreto riguarda aumento potenza e preventivo da app non rispettato.",
        "s_i": 0.05,
        "target_scope": "diretto",
        "motivazione_sentiment": "Cliente in parte soddisfatto, ma con criticita concreta su aumento potenza e spese finali superiori.",
        "pattern_sentiment": "soddisfatto tranne; aumento potenza; preventivo farlocco",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    8: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Avvertimento generale a stare lontani dal brand, senza tema operativo piu specifico.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Sconsiglio netto e molto negativo, anche se senza dettagli verificabili.",
        "pattern_sentiment": "stare lontano; ulteriore distanza",
        "review_priority": "bassa",
        "d": [0, 0, 0, 1],
    },
    9: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il confronto con le tutele graduali e i consumi elevati rende centrale la convenienza.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Consiglio negativo su Hera in chiave economica, specie rispetto alle tutele graduali.",
        "pattern_sentiment": "non cambiare dalle tutele graduali; lascia stare Hera",
        "review_priority": "media",
        "d": [0, 0, 0, 1],
    },
    10: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "L'accusa di scarsa correttezza domina su reclami, letture e documenti di bolletta.",
        "s_i": -0.95,
        "target_scope": "diretto",
        "motivazione_sentiment": "Accusa molto dura, con reclami ripetuti, ritardi, letture contestate e documenti obbligatori mancanti.",
        "pattern_sentiment": "carrozzone; associazione a delinquere; reclami; falsa lettura",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    11: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "App, bolletta e digitale",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il beneficio principale e il risparmio rispetto a Enel, con bollette semplici come supporto.",
        "s_i": 0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto positiva: paga meno della meta, nessun problema, bollette facili e costi bassi.",
        "pattern_sentiment": "meno della meta; nessun problema; costi bassi",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    12: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il punto centrale e l'accusa di disonesta e il rifiuto totale del brand.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio reputazionale estremamente negativo, anche davanti a ipotetici prezzi molto bassi.",
        "pattern_sentiment": "non mi avra mai piu; disonesti",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    13: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Confronto diretto tra tariffe Hera e altro operatore.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Tariffe Hera giudicate alte rispetto ad altri operatori, con passaggio ad alternativa valutata bene.",
        "pattern_sentiment": "tariffe alte; altro operatore",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    14: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il motivo specifico della fuga e la presenza di bollette piene di errori.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa su bollette errate, risolta cambiando fornitore.",
        "pattern_sentiment": "scappa; bollette piene di errori; Enel piu precisi",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    15: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "La motivazione indicata e l'aumento progressivo dei costi anno dopo anno.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Cliente andata via per costi sempre piu alti.",
        "pattern_sentiment": "scappata; sempre piu alti",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    16: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Giudizio generale di preferenza verso Hera, con spiegazione sui consumi invernali.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione positiva netta del fornitore, pur dentro una discussione sui consumi e sul clima.",
        "pattern_sentiment": "per me Hera e la migliore",
        "review_priority": "bassa",
        "d": [1, 0, 0, 1],
    },
    17: {
        "cluster": "Assistenza e cambio tariffa",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "media",
        "cluster_motivo": "Il segnale operativo piu concreto e la possibilita di rateizzare fino a 9 rate.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Hera viene descritta come seria e capace di offrire rateizzazione piu ampia, con consiglio prudente.",
        "pattern_sentiment": "molto seri; rateizzazione in 9 rate",
        "review_priority": "bassa",
        "d": [0, 1, 1, 1],
    },
    18: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il passaggio di fornitore e motivato dal fatto che con Hera pagava il doppio.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica forte: dopo il cambio pagava molto meno rispetto a Hera.",
        "pattern_sentiment": "ho cambiato; pagavo il doppio",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    19: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il vantaggio principale indicato e l'app per vedere la bolletta e controllare le utenze.",
        "s_i": 0.60,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza positiva con app Hera, bolletta immediata, risparmio sulle spese e controllo utenze.",
        "pattern_sentiment": "scaricare app; bolletta subito; risparmi; tutto sotto controllo",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    20: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il racconto ruota intorno a bollette gas molto alte, reclami e cambio operatore.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: gas da 600 euro a salire, reclami, circa 2000 euro spesi e sollievo dopo il cambio.",
        "pattern_sentiment": "600 euro; reclamo; 2000 euro; cambio operatore",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    21: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il tema centrale e il costo gas percepito come insostenibile.",
        "s_i": -0.80,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica molto forte: bolletta gas alta e Hera definita la piu cara in assoluto.",
        "pattern_sentiment": "400 euro gas; piu cara in assoluto; altro fornitore",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    22: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento collega offerta, letture, stime e importo pagato.",
        "s_i": 0.05,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esito economico non negativo, ma con forte cautela su letture stimate e necessita di seguire il fornitore.",
        "pattern_sentiment": "offerta bloccata; non paghiamo molto; stime; bisogna stargli addosso",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    23: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento difende Hera da contestazioni automatiche e invita a controllare contatori e voci di costo.",
        "s_i": 0.20,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione lievemente positiva: ha provato altri operatori ed e tornato a Hera, pur criticando le voci di sistema.",
        "pattern_sentiment": "magari il problema fosse Hera; tornato ad Hera; controllate le voci",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    24: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Reputazione e trasparenza",
        "cluster_confidence": "alta",
        "cluster_motivo": "La ragione esplicita dell'uscita e il prezzo troppo alto.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa per prezzo troppo alto e confronto migliore con un altro fornitore.",
        "pattern_sentiment": "andata via; troppo cara; Plenitude meglio",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    25: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Critica diretta a tariffe, quote fisse e parte gas.",
        "s_i": -0.70,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio economico negativo su tariffe altissime, quote fisse e gas ancora peggiore.",
        "pattern_sentiment": "tariffe altissime; quote fisse; gas peggio",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    26: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Commento informativo sul prezzo medio pagato con Hera.",
        "s_i": 0.20,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale lievemente positivo per prezzo unitario indicato, senza elogio esplicito.",
        "pattern_sentiment": "con Hera pago 0.23/0.27",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    27: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "media",
        "cluster_motivo": "Esperienza complessiva negativa senza tema operativo piu specifico.",
        "s_i": -0.40,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio diretto negativo ma generico: non si e trovato bene.",
        "pattern_sentiment": "non mi sono trovato bene",
        "review_priority": "bassa",
        "d": [1, 0, 0, 1],
    },
    28: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Tariffe e risparmio",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale e l'attivazione luce associata a un POD non suo, con costo gas alto come tema secondario.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: passaggio a Hera con costo gas elevato e attivazione luce su contatore errato.",
        "pattern_sentiment": "passata ad Hera; costo elevato gas; POD non mio",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    29: {
        "cluster": "Attivazione e cambio fornitore",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "La criticita nasce da un contratto seconda casa impostato come residenziale e da dati contrattuali errati.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: contratto e indirizzo sbagliati, correzione lenta e canoni Rai non rimborsati.",
        "pattern_sentiment": "pasticcioni; contratto residenziale; indirizzo sbagliato; mai rimborsato",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    30: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il dato principale e la prima bolletta Hera con importo e consumi indicati.",
        "s_i": 0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Segnale positivo su prima bolletta dopo passaggio a Hera nelle tutele graduali, con importo e consumi espliciti.",
        "pattern_sentiment": "passata a Hera; prima bolletta 50,77 euro; 244,390 kWh",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    31: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il giudizio negativo e motivato dall'importo della bolletta gas raddoppiato dopo il passaggio.",
        "s_i": -0.75,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica forte: Hera definita tra i peggiori, bolletta gas mensile con importo raddoppiato del 50%.",
        "pattern_sentiment": "i peggiori; passato da poco; importo raddoppiato",
        "review_priority": "media",
        "d": [1, 1, 1, 1],
    },
    32: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Il cambio e legato alla mancata convenienza percepita dell'offerta.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio negativo sulla convenienza: hanno cambiato subito perche l'offerta non era vantaggiosa come dichiarato.",
        "pattern_sentiment": "subito cambiato; non vantaggioso",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    33: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento usa un'accusa reputazionale netta e cita l'uscita dal fornitore come esito.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio molto negativo con accusa diretta e abbandono del fornitore.",
        "pattern_sentiment": "ladroni; sono scappata",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
    34: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il problema principale e la mancata ricezione delle bollette, con solleciti e spese come conseguenza.",
        "s_i": -0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza negativa: bollette non ricevute e poi solleciti con costi aggiuntivi.",
        "pattern_sentiment": "bollette non arrivano; solleciti con spese",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    35: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il focus e l'app Hera per scaricare bollette, gestire cartaceo e ricevere avvisi di pagamento.",
        "s_i": 0.65,
        "target_scope": "diretto",
        "motivazione_sentiment": "Valutazione positiva dell'app, descritta come piu semplice e utile per controllo e avvisi.",
        "pattern_sentiment": "app piu semplice; scarica bolletta; tutto sotto controllo",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    36: {
        "cluster": "App, bolletta e digitale",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento riguarda una bolletta non pervenuta neanche tramite app.",
        "s_i": -0.45,
        "target_scope": "diretto",
        "motivazione_sentiment": "Criticita negativa ma circoscritta sulla mancata disponibilita della bolletta in app.",
        "pattern_sentiment": "non arrivati neanche su app; bolletta non pervenuta",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    37: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il cuore del commento e il confronto economico tra bolletta Hera e importo dopo il cambio.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Critica economica molto forte: 1200 euro con Hera contro 300 dopo il cambio.",
        "pattern_sentiment": "Hera carissima; 1200 in un mese; adesso 300",
        "review_priority": "bassa",
        "d": [1, 1, 1, 1],
    },
    38: {
        "cluster": "Tariffe e risparmio",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il racconto ruota intorno a bollette cresciute molto, reclamo non riscontrato e cambio fornitore.",
        "s_i": -0.95,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza estremamente negativa: bollette da 7000 euro, reclamo senza risposta e sportello percepito come inutile.",
        "pattern_sentiment": "bollette astronomiche; 7000 euro; reclamo mai riscontrato; vergogna",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    39: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "L'accusa di truffa e il rifiuto netto del brand sono il tema prevalente.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio reputazionale molto negativo con accusa diretta e consiglio di scegliere altri fornitori.",
        "pattern_sentiment": "mai e poi mai; truffatori; consiglio competitor",
        "review_priority": "media",
        "d": [0, 0, 0, 1],
    },
    40: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Il commento riporta un'esperienza familiare negativa e una fuga dal fornitore, senza dettaglio operativo specifico.",
        "s_i": -0.55,
        "target_scope": "indiretto",
        "motivazione_sentiment": "Esperienza negativa riferita alla sorella, con passaggio a Hera seguito da abbandono.",
        "pattern_sentiment": "passata a Hera; scappata anche da Hera",
        "review_priority": "media",
        "d": [1, 0, 1, 1],
    },
    41: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il commento critica la priorita aziendale verso azionisti invece che utenti.",
        "s_i": -0.50,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio reputazionale negativo sulla percezione degli interessi aziendali.",
        "pattern_sentiment": "interesse degli azionisti; non degli utenti",
        "review_priority": "bassa",
        "d": [0, 0, 0, 1],
    },
    42: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "La pratica commerciale descritta avrebbe fatto uscire l'utente dalla tutela graduale, con aumento della bolletta.",
        "s_i": -0.90,
        "target_scope": "diretto",
        "motivazione_sentiment": "Esperienza molto negativa: cambio contratto telefonico percepito come ingannevole e bolletta aumentata.",
        "pattern_sentiment": "mi hanno comunicato telefonicamente; sono uscita dalla tutela graduale; imbroglioni",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    43: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Assistenza e cambio tariffa",
        "cluster_confidence": "alta",
        "cluster_motivo": "Il punto centrale e il telemarketing insistente collegato al tentativo di cambio tariffa.",
        "s_i": -0.85,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio negativo forte per chiamate ripetute e proposta percepita come trappola.",
        "pattern_sentiment": "chiama 4 volte al giorno; cambiare tariffa; non cadete nella trappola",
        "review_priority": "alta",
        "d": [1, 1, 1, 1],
    },
    44: {
        "cluster": "Reputazione e trasparenza",
        "cluster_secondario": "Attivazione e cambio fornitore",
        "cluster_confidence": "media",
        "cluster_motivo": "Valutazione complessiva negativa del fornitore, con uscita come esito.",
        "s_i": -0.55,
        "target_scope": "diretto",
        "motivazione_sentiment": "Giudizio negativo sintetico: Hera viene definita una delusione e l'utente e uscito.",
        "pattern_sentiment": "delusione; uscito quasi un anno fa",
        "review_priority": "bassa",
        "d": [1, 0, 1, 1],
    },
}


def recency_score(raw_date: str) -> float:
    value = (raw_date or "").strip().lower()
    if not value:
        return 0.80
    if "mese" in value or "mesi" in value:
        number = int(value.split()[0])
        if number <= 6:
            return 1.00
        if number <= 9:
            return 0.90
        return 0.80
    if "anno" in value:
        return 0.80
    if "anni" in value:
        return 0.65
    return 0.80


def label_for(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def read_raw() -> list[dict]:
    with RAW_CSV.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    out = []
    for idx, row in enumerate(rows, 1):
        text = (row.get("TEXT") or "").strip()
        if not text:
            continue
        out.append(
            {
                "raw_row": idx,
                "comment_id": f"{PROVIDER_KEY}-{idx:03d}",
                "fornitore": PROVIDER_NAME,
                "platform": (row.get("PLATFORM") or "").strip(),
                "author": (row.get("AUTHOR") or "").strip(),
                "source_url": (row.get("SOURCE_URL") or "").strip(),
                "data_commento": (row.get("data") or "").strip(),
                "commento": text,
            }
        )
    return out


def enrich_rows(raw_rows: list[dict]) -> list[dict]:
    enriched = []
    for row in raw_rows:
        raw_row = row["raw_row"]
        if raw_row not in ANNOTATIONS:
            raise RuntimeError(f"Missing annotation for raw row {raw_row}")
        ann = dict(ANNOTATIONS[raw_row])
        d1, d2, d3, d4 = ann.pop("d")
        s_i = float(ann["s_i"])
        q_i = round((d1 + d2 + d3 + d4) / 4, 4)
        r_i = recency_score(row["data_commento"])
        enriched_row = {
            **row,
            **ann,
            "review_cluster": "false",
            "excluded": "false",
            "exclude_reason": "",
            "label_sentiment": label_for(s_i),
            "d1_esperienza_diretta": d1,
            "d2_dettaglio_verificabile": d2,
            "d3_esito_concreto": d3,
            "d4_utilita_decisionale": d4,
            "q_i": q_i,
            "r_i": r_i,
            "w_i": round(0.35 + 0.45 * q_i + 0.20 * r_i, 4),
            "q_note": f"d1={d1}, d2={d2}, d3={d3}, d4={d4}",
        }
        enriched.append(enriched_row)
    return enriched


def calc_scores(rows: list[dict]) -> tuple[list[dict], dict]:
    included = [r for r in rows if str(r["excluded"]).lower() != "true"]
    score_rows = []
    for cluster in CLUSTERS:
        items = [r for r in included if r["cluster"] == cluster]
        if not items:
            raise RuntimeError(f"No comments for cluster: {cluster}")
        weight_sum = sum(float(r["w_i"]) for r in items)
        mu = sum(float(r["w_i"]) * float(r["s_i"]) for r in items) / weight_sum
        n = len(items)
        bonus_raw = B + B * mu
        lambda_k = n / (n + M)
        bonus = lambda_k * bonus_raw + (1 - lambda_k) * B
        score = 5 + bonus
        counts = Counter(r["label_sentiment"] for r in items)
        score_rows.append(
            {
                "cluster": cluster,
                "alpha": ALPHA[cluster],
                "n_k": n,
                "sum_w": round(weight_sum, 4),
                "mu_k": round(mu, 4),
                "bonus_raw": round(bonus_raw, 4),
                "lambda_k": round(lambda_k, 4),
                "bonus_k": round(bonus, 4),
                "Score_k": round(score, 4),
                "positivi": counts["positivo"],
                "neutri": counts["neutro"],
                "negativi": counts["negativo"],
            }
        )
    overall = sum(row["alpha"] * row["Score_k"] for row in score_rows)
    primary_counts = Counter(r["cluster"] for r in included)
    secondary_counts = Counter(r["cluster_secondario"] for r in included if r["cluster_secondario"])
    summary = {
        "fornitore": PROVIDER_NAME,
        "provider_key": PROVIDER_KEY,
        "version": VERSION,
        "input": str(RAW_CSV.relative_to(ROOT)),
        "raw_rows": len(rows),
        "included_comments": len(included),
        "excluded_comments": len(rows) - len(included),
        "recency_rule": "data mancante=0.80; 1-6 mesi=1.00; 7-9 mesi=0.90; 1 anno=0.80",
        "overall": round(overall, 4),
        "primary_cluster_counts": {cluster: primary_counts[cluster] for cluster in CLUSTERS},
        "secondary_cluster_counts": {cluster: secondary_counts[cluster] for cluster in CLUSTERS},
        "cluster_scores": score_rows,
    }
    return score_rows, summary


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def md_cell(value: object) -> str:
    return str(value).replace("\n", "<br>").replace("|", "\\|")


def write_markdown(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["| " + " | ".join(fields) + " |", "| " + " | ".join(["---"] * len(fields)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(md_cell(row.get(field, "")) for field in fields) + " |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_xlsx(path: Path, rows: list[dict], fields: list[str], title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append(fields)
    header_fill = PatternFill("solid", fgColor="1F4E79")
    header_font = Font(color="FFFFFF", bold=True)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in rows:
        ws.append([row.get(field, "") for field in fields])
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for idx, field in enumerate(fields, 1):
        values = [str(field)] + [str(row.get(field, "")) for row in rows[:80]]
        width = min(max(len(v) for v in values) + 2, 70)
        ws.column_dimensions[get_column_letter(idx)].width = width
    ws.freeze_panes = "A2"
    wb.save(path)


def write_summary_markdown(path: Path, summary: dict) -> None:
    lines = [
        f"# Punteggio finale {PROVIDER_NAME} {VERSION}",
        "",
        f"- Input: `{summary['input']}`",
        f"- Commenti grezzi validi: {summary['raw_rows']}",
        f"- Commenti inclusi nel calcolo: {summary['included_comments']}",
        f"- Commenti esclusi: {summary['excluded_comments']}",
        f"- Overall: {summary['overall']}",
        f"- Regola recenza: {summary['recency_rule']}",
        "",
        "## Conteggi cluster primari",
        "",
    ]
    for cluster in CLUSTERS:
        lines.append(f"- {cluster}: {summary['primary_cluster_counts'][cluster]}")
    lines.extend(["", "## Conteggi cluster secondari", ""])
    for cluster in CLUSTERS:
        lines.append(f"- {cluster}: {summary['secondary_cluster_counts'][cluster]}")
    lines.extend(
        [
            "",
            "## Score cluster",
            "",
            "| Cluster | n_k | mu_k | lambda_k | Score_k | Positivi | Neutri | Negativi |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in summary["cluster_scores"]:
        lines.append(
            f"| {row['cluster']} | {row['n_k']} | {row['mu_k']} | {row['lambda_k']} | "
            f"{row['Score_k']} | {row['positivi']} | {row['neutri']} | {row['negativi']} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    raw_rows = read_raw()
    rows = enrich_rows(raw_rows)
    score_rows, summary = calc_scores(rows)

    cluster_fields = [
        "raw_row",
        "comment_id",
        "fornitore",
        "platform",
        "author",
        "source_url",
        "data_commento",
        "commento",
        "cluster",
        "cluster_confidence",
        "cluster_secondario",
        "cluster_motivo",
        "review_cluster",
        "excluded",
        "exclude_reason",
    ]
    sentiment_fields = cluster_fields + [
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
        "r_i",
        "w_i",
        "q_note",
    ]
    score_fields = [
        "cluster",
        "alpha",
        "n_k",
        "sum_w",
        "mu_k",
        "bonus_raw",
        "lambda_k",
        "bonus_k",
        "Score_k",
        "positivi",
        "neutri",
        "negativi",
    ]

    write_csv(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}.csv", rows, cluster_fields)
    write_markdown(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}.md", rows, cluster_fields)
    write_xlsx(CLUSTER_DIR / f"{PROVIDER_KEY}_clustering_export_{VERSION}_readable.xlsx", rows, cluster_fields, "clustering")

    write_csv(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.csv", rows, sentiment_fields)
    write_markdown(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}.md", rows, sentiment_fields)
    write_xlsx(SENTIMENT_DIR / f"{PROVIDER_KEY}_sentiment_per_commento_{VERSION}_readable.xlsx", rows, sentiment_fields, "sentiment")

    write_csv(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}.csv", score_rows, score_fields)
    write_markdown(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}.md", score_rows, score_fields)
    write_xlsx(SCORING_DIR / f"{PROVIDER_KEY}_score_cluster_{VERSION}_readable.xlsx", score_rows, score_fields, "scoring")

    (SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{VERSION}.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_summary_markdown(SCORING_DIR / f"punteggio_finale_{PROVIDER_KEY}_{VERSION}.md", summary)

    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
