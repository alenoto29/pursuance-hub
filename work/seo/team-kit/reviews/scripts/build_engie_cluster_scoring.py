#!/usr/bin/env python3
"""Build ENGIE clustering, sentiment, and scoring exports from the raw CSV."""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data/raw/commenti social fornitori - ENGIE.csv"

CLUSTER_DIR = ROOT / "runs/engie/clustering"
SENTIMENT_DIR = ROOT / "runs/engie/sentiment"
SCORING_DIR = ROOT / "runs/engie/scoring"

PROVIDER = "ENGIE"
VERSION = "v6"
TODAY = date(2026, 5, 26)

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


ANNOTATIONS = {1: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Assistenza e cambio tariffa',
     'confidence': 'alta',
     's_i': -0.75,
     'target_scope': 'diretto',
     'q_i': 0.75,
     'cluster_reason': "Il tema centrale e' il rinnovo dopo 24 mesi diventato molto caro.",
     'sentiment_reason': 'Esperienza diretta negativa: contratto rinnovato e definito salasso.'},
 2: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Assistenza e cambio tariffa',
     'confidence': 'alta',
     's_i': -0.1,
     'target_scope': 'diretto',
     'q_i': 1.0,
     'cluster_reason': "Il focus e' il confronto fra tariffa sottoscritta, prezzi scesi e offerte migliori.",
     'sentiment_reason': "In origine conveniente, ma ora l'utente cerca alternative piu competitive."},
 3: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Assistenza e cambio tariffa',
     'confidence': 'alta',
     's_i': -0.75,
     'target_scope': 'diretto',
     'q_i': 1.0,
     'cluster_reason': 'Rinnovo a cifre fuori mercato, con assistenza e letture come tema secondario.',
     'sentiment_reason': 'Prezzo di rinnovo fuori mercato, letture sbagliate e sconsiglio esplicito.'},
 4: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Attivazione e cambio fornitore',
     'confidence': 'alta',
     's_i': 0.15,
     'target_scope': 'indiretto',
     'q_i': 0.5,
     'cluster_reason': 'Domanda pre-attivazione centrata su prezzo fisso e quota mensile.',
     'sentiment_reason': "Offerta descritta come la piu conveniente, con cautela prima dell'attivazione."},
 5: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Attivazione e cambio fornitore',
     'confidence': 'alta',
     's_i': -0.55,
     'target_scope': 'diretto',
     'q_i': 0.75,
     'cluster_reason': "Il problema principale e' la bolletta percepita come gonfiata.",
     'sentiment_reason': 'Bolletta gonfiata e valutazione di cambio fornitore.'},
 6: {'cluster': 'Assistenza e cambio tariffa',
     'secondary': 'Tariffe e risparmio',
     'confidence': 'alta',
     's_i': -0.55,
     'target_scope': 'diretto',
     'q_i': 1.0,
     'cluster_reason': 'Il commento ruota sul rinnovo e sul costo del cambio tariffa interno.',
     'sentiment_reason': 'Tariffa iniziale buona, ma rinnovo meno conveniente e costo di 12 euro per cambiare.'},
 7: {'cluster': 'Assistenza e cambio tariffa',
     'secondary': 'Tariffe e risparmio',
     'confidence': 'alta',
     's_i': 0.25,
     'target_scope': 'diretto',
     'q_i': 0.75,
     'cluster_reason': 'Conferma telefonica di passaggio a una nuova tariffa.',
     'sentiment_reason': 'Operatore conferma il cambio tariffa con data effettiva.'},
 8: {'cluster': 'Tariffe e risparmio',
     'secondary': 'Assistenza e cambio tariffa',
     'confidence': 'alta',
     's_i': 0.2,
     'target_scope': 'indiretto',
     'q_i': 1.0,
     'cluster_reason': 'Valutazione di prezzo, costi fissi e rischio di blocco tariffario.',
     'sentiment_reason': 'Tariffa definita ottima sulla carta e buon prezzo, ma con cautela sui futuri cali.'},
 9: {'cluster': 'Tariffe e risparmio',
     'secondary': '',
     'confidence': 'alta',
     's_i': -0.15,
     'target_scope': 'diretto',
     'q_i': 0.75,
     'cluster_reason': 'Tariffa scaduta e raddoppio del prezzo sono il cuore del commento.',
     'sentiment_reason': 'La tariffa ha protetto in passato, ma poi risulta quasi raddoppiata.'},
 10: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'media',
      's_i': 0.2,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Giudizio positivo attenuato dalla gestione dei cambi tariffa.',
      'sentiment_reason': 'Engie viene definita positiva, con riserva sulla gestione dei cambi tariffa.'},
 11: {'cluster': 'Reputazione e trasparenza',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': 0.7,
      'target_scope': 'misto',
      'q_i': 0.5,
      'cluster_reason': 'Il commento consiglia ENGIE per trasparenza e affidabilita percepita.',
      'sentiment_reason': 'Consiglio esplicito: trasparenti e di solito con tariffe buone.'},
 12: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Attivazione e cambio fornitore',
      'confidence': 'alta',
      's_i': 0.65,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': 'Cambio di sei utenze motivato da prezzi luce/gas specifici.',
      'sentiment_reason': 'Passaggio di molte utenze a ENGIE con tariffe numeriche competitive.'},
 13: {'cluster': 'App, bolletta e digitale',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'media',
      's_i': -0.45,
      'target_scope': 'indiretto',
      'q_i': 0.25,
      'cluster_reason': 'Segnalazione indiretta di problemi informatici.',
      'sentiment_reason': 'Hearsay negativo: ENGIE descritta nel pallone per problemi informatici.'},
 14: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.45,
      'target_scope': 'indiretto',
      'q_i': 0.75,
      'cluster_reason': 'Confronto offerte con prezzo bloccato luce/gas.',
      'sentiment_reason': 'ENGIE indicata come miglior prezzo trovato per tariffa bloccata.'},
 15: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': -0.65,
      'target_scope': 'indiretto',
      'q_i': 1.0,
      'cluster_reason': 'Commento ironico sui prezzi PLACET luce e gas.',
      'sentiment_reason': 'Tono sarcastico su prezzi molto alti rispetto a competitor.'},
 16: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.35,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'ENGIE citata tra realta preferibili per serieta.',
      'sentiment_reason': 'Indicata come alternativa migliore fra fornitori piu piccoli.'},
 17: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': -0.2,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Informazione sul costo del cambio tariffa interno.',
      'sentiment_reason': 'Cambio tariffa possibile, ma con costo di 12 euro.'},
 18: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.45,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Valutazione di competitivita economica per consumi medio-alti.',
      'sentiment_reason': 'ENGIE indicata fra le offerte piu competitive.'},
 19: {'excluded': True,
      'exclude_reason': 'Non valuta ENGIE: suggerisce solo di verificare eventuali richieste di switch.'},
 20: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.3,
      'target_scope': 'indiretto',
      'q_i': 0.75,
      'cluster_reason': 'Confronto offerte con ENGIE terza per costo annuo.',
      'sentiment_reason': 'ENGIE risulta terza a pochi euro dalle prime offerte.'},
 21: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.35,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Offerta ENGIE citata tra le piu basse disponibili.',
      'sentiment_reason': 'ENGIE indicata come uno dei prezzi piu bassi osservati.'},
 22: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.3,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Commento centrato su una tariffa bloccata competitiva.',
      'sentiment_reason': 'Tariffa ENGIE citata come una delle poche sotto una soglia conveniente.'},
 23: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Attivazione e cambio fornitore',
      'confidence': 'alta',
      's_i': 0.35,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Consiglio basato su prezzi medi/bassi.',
      'sentiment_reason': 'ENGIE consigliata per prezzi medio-bassi in un contesto di costi alti.'},
 24: {'cluster': 'Reputazione e trasparenza',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'media',
      's_i': 0.3,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': "ENGIE e' inclusa nella rosa di fornitori considerati affidabili per il fisso.",
      'sentiment_reason': 'Presenza in una shortlist selettiva di fornitori guardati per tariffe fisse.'},
 25: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.6,
      'target_scope': 'diretto',
      'q_i': 0.5,
      'cluster_reason': 'Il commento consiglia ENGIE per prezzo fisso e basse spese mensili.',
      'sentiment_reason': 'Giudizio positivo diretto su prezzo fisso e spese mensili contenute.'},
 26: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': -0.85,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': "Il problema e' una bolletta anomala contestata senza soluzione dagli operatori.",
      'sentiment_reason': 'Bollette anomale ripetute, consumi elevati e assistenza senza soluzione.'},
 27: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': -0.9,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': 'Reclamo su bolletta gas anomala, importo ridotto solo parzialmente e nuovo reclamo.',
      'sentiment_reason': 'Bolletta da 800 euro, rettifica parziale, nuovo reclamo e cambio gestore.'},
 28: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': '',
      'confidence': 'alta',
      's_i': -0.9,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Attesa oltre due mesi per sostituzione miscelatore e giudizio sul servizio.',
      'sentiment_reason': 'Servizio definito pessimo in modo ripetuto e netto.'},
 29: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.75,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Esperienza pluriennale positiva centrata sul risparmio.',
      'sentiment_reason': 'Cliente da tre anni con risparmio dichiarato in modo netto.'},
 30: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': 0.1,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': 'Contatto per adeguamento tariffario e proposta non conveniente, con giudizio sul personale.',
      'sentiment_reason': 'Azienda seria e personale preparato, ma condizioni economiche non vantaggiose e switch '
                          'avviato.'},
 31: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.35,
      'target_scope': 'diretto',
      'q_i': 0.5,
      'cluster_reason': 'Giudizio generale positivo dopo oltre un anno con luce e gas.',
      'sentiment_reason': 'Cliente da piu di un anno dichiara di trovarsi bene.'},
 32: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.75,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Valutazione di serieta aziendale e assenza di problemi in diversi anni.',
      'sentiment_reason': 'Diversi anni senza malintesi, societa definita seria e grande.'},
 33: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': 0.3,
      'target_scope': 'misto',
      'q_i': 1.0,
      'cluster_reason': 'Prezzo basso con avvertenza sul ricalcolo e sulla lettura delle condizioni.',
      'sentiment_reason': "ENGIE e' indicata come la piu bassa, azienda seria, ma con cautela sulle CTE."},
 34: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': 0.9,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': 'Esperienza di tre anni con bolletta mensile scesa e regole spiegate alla stipula.',
      'sentiment_reason': 'Cliente molto contenta, mai problemi e bollette scese da 225 a 98 euro mensili.'},
 35: {'cluster': 'Attivazione e cambio fornitore',
      'secondary': 'App, bolletta e digitale',
      'confidence': 'alta',
      's_i': 0.15,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': "Attivazione online dell'offerta Light 3.0 con pagamento online.",
      'sentiment_reason': "Attivazione completata, ma l'utente rimanda il giudizio ai consumi futuri."},
 36: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': -0.25,
      'target_scope': 'indiretto',
      'q_i': 1.0,
      'cluster_reason': 'Analisi tariffaria gas con costo fisso annuo e confronto col tutelato.',
      'sentiment_reason': "Costo fisso da 78 euro rende l'offerta superiore al tutelato fino a 2000 mc."},
 37: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.6,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Conferma di convenienza tramite portale ARERA.',
      'sentiment_reason': 'ENGIE definita attualmente la migliore secondo controllo sul portale ARERA.'},
 38: {'cluster': 'App, bolletta e digitale',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'media',
      's_i': 0.25,
      'target_scope': 'diretto',
      'q_i': 0.5,
      'cluster_reason': 'Il commento valuta la prima bolletta ricevuta dopo attivazione recente.',
      'sentiment_reason': 'Prima bolletta non dispiace, giudizio positivo lieve ma ancora iniziale.'},
 39: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.35,
      'target_scope': 'diretto',
      'q_i': 0.5,
      'cluster_reason': 'Giudizio generale positivo dopo alcuni mesi da cliente.',
      'sentiment_reason': 'Cliente da novembre dichiara di trovarsi bene.'},
 40: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.25,
      'target_scope': 'indiretto',
      'q_i': 0.5,
      'cluster_reason': 'Affidabilita dedotta dalla presenza tra i gestori consigliati sul sito ARERA.',
      'sentiment_reason': 'ENGIE associata a possibile affidabilita per segnalazione ARERA.'},
 41: {'cluster': 'Tariffe e risparmio',
      'secondary': '',
      'confidence': 'alta',
      's_i': 0.35,
      'target_scope': 'diretto',
      'q_i': 0.5,
      'cluster_reason': 'Cliente luce ENGIE riferisce prezzi considerati buoni dal gruppo.',
      'sentiment_reason': 'Prezzi buoni secondo confronto con altre persone del gruppo.'},
 42: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Attivazione e cambio fornitore',
      'confidence': 'alta',
      's_i': 0.25,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Cambio verso ENGIE motivato da maggiore convenienza rispetto alla tariffa precedente.',
      'sentiment_reason': 'ENGIE scelta per convenienza attuale, con giudizio ancora da verificare nei mesi '
                          'successivi.'},
 43: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': 0.8,
      'target_scope': 'diretto',
      'q_i': 1.0,
      'cluster_reason': 'Esperienza pluriennale con piu contratti, risposta rapida e nessun problema.',
      'sentiment_reason': 'Cinque contratti, tre anni senza problemi e assistenza che risponde subito.'},
 44: {'cluster': 'Assistenza e cambio tariffa',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'alta',
      's_i': 0.55,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': "Valutazione centrata sull'ottimo servizio clienti durante la permanenza.",
      'sentiment_reason': 'Servizio clienti definito ottimo, con caveat che conta anche la tariffa proposta.'},
 45: {'cluster': 'Attivazione e cambio fornitore',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'media',
      's_i': 0.25,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Fornitura gas e luce attivata da poco, senza problemi iniziali.',
      'sentiment_reason': 'Cliente da maggio/giugno senza problemi finora.'},
 46: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': 0.60,
      'target_scope': 'diretto',
      'q_i': 1.00,
      'cluster_reason': 'Esperienza positiva con prezzi luce e gas molto competitivi indicati nel commento.',
      'sentiment_reason': 'Utente si e trovato bene e cita tariffe luce/gas convenienti nel periodo di mercato critico.'},
 47: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.35,
      'target_scope': 'diretto',
      'q_i': 0.50,
      'cluster_reason': 'Giudizio generale positivo da cliente attivo da ottobre.',
      'sentiment_reason': 'Cliente da alcuni mesi dichiara di trovarsi bene.'},
 48: {'cluster': 'Reputazione e trasparenza',
      'secondary': 'Tariffe e risparmio',
      'confidence': 'media',
      's_i': 0.45,
      'target_scope': 'indiretto',
      'q_i': 0.50,
      'cluster_reason': 'ENGIE viene descritta come fornitore in evidenza e consigliabile, con cautela sui contratti abbinati.',
      'sentiment_reason': 'Consiglio positivo: Engie in hit parade e vai in scioltezza, con nota operativa non negativa.'},
 49: {'cluster': 'Tariffe e risparmio',
      'secondary': 'Reputazione e trasparenza',
      'confidence': 'alta',
      's_i': 0.65,
      'target_scope': 'diretto',
      'q_i': 0.75,
      'cluster_reason': 'Esperienza pluriennale positiva con offerta definita ottima.',
      'sentiment_reason': 'Cliente da 3/4 anni, si trova abbastanza bene e giudica ottima l offerta.'},
 50: {'cluster': 'Reputazione e trasparenza',
      'secondary': '',
      'confidence': 'media',
      's_i': 0.70,
      'target_scope': 'diretto',
      'q_i': 0.50,
      'cluster_reason': 'Giudizio generale molto positivo dopo anni con ENGIE.',
      'sentiment_reason': 'Cliente da anni, giudizio netto sempre al top.'}}


def label_for(score: float) -> str:
    if score > 0.15:
        return "positivo"
    if score < -0.15:
        return "negativo"
    return "neutro"


def recency_score(date_text: str) -> float:
    if not date_text:
        return 0.80
    normalized = date_text.strip().lower()
    if "mese" in normalized or "mesi" in normalized:
        months = int(normalized.split()[0])
        if months <= 5:
            return 1.00
        if months <= 9:
            return 0.90
        return 0.80
    if "anno" in normalized or "anni" in normalized:
        years = int(normalized.split()[0])
        if years <= 1:
            return 0.80
        if years <= 2:
            return 0.65
        if years <= 3:
            return 0.50
        return 0.35
    if "-" in date_text:
        parts = date_text.split("-")
        if len(parts[0]) == 4:
            comment_date = date.fromisoformat(date_text)
        else:
            day, month, year = map(int, parts)
            comment_date = date(year, month, day)
    else:
        comment_date = date.fromisoformat(date_text)
    age = (TODAY - comment_date).days
    if age <= 180:
        return 1.00
    if age <= 270:
        return 0.90
    if age <= 365:
        return 0.80
    if age <= 730:
        return 0.65
    if age <= 1095:
        return 0.50
    return 0.35


def load_rows() -> list[dict]:
    rows = []
    with RAW_CSV.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader)
        for idx, row in enumerate(reader, 1):
            ann = ANNOTATIONS[idx]
            base = {
                "comment_id": f"ENGIE-{idx:02d}",
                "row_id": idx,
                "fornitore": PROVIDER,
                "commento": row[0],
                "autore": row[1],
                "social": row[2],
                "link_commento": row[3],
                "data_approssimata": row[4],
                "source": row[5],
                "note": row[6],
            }
            if ann.get("excluded"):
                rows.append({**base, "excluded": True, "exclude_reason": ann["exclude_reason"]})
                continue
            s_i = float(ann["s_i"])
            q_i = float(ann["q_i"])
            r_i = recency_score(row[4])
            w_i = 0.35 + 0.45 * q_i + 0.20 * r_i
            rows.append(
                {
                    **base,
                    "excluded": False,
                    "cluster": ann["cluster"],
                    "cluster_secondario": ann["secondary"],
                    "cluster_confidence": ann["confidence"],
                    "cluster_motivo": ann["cluster_reason"],
                    "s_i": s_i,
                    "label_sentiment": label_for(s_i),
                    "target_scope": ann["target_scope"],
                    "motivazione_sentiment": ann["sentiment_reason"],
                    "q_i": q_i,
                    "r_i": r_i,
                    "w_i": w_i,
                }
            )
    return rows


def compute(rows: list[dict]) -> tuple[dict, float, float]:
    valid = [r for r in rows if not r["excluded"]]
    by_cluster = defaultdict(list)
    for row in valid:
        by_cluster[row["cluster"]].append(row)

    clusters = {}
    for cluster in CLUSTERS:
        arr = by_cluster[cluster]
        n = len(arr)
        sum_w = sum(r["w_i"] for r in arr)
        mu = sum(r["w_i"] * r["s_i"] for r in arr) / sum_w if sum_w else 0.0
        avg_s = sum(r["s_i"] for r in arr) / n if n else 0.0
        avg_q = sum(r["q_i"] for r in arr) / n if n else 0.0
        bonus_raw = B + 2.5 * mu
        lambda_k = n / (n + M) if n else 0.0
        bonus = lambda_k * bonus_raw + (1 - lambda_k) * B if n else B
        score = 5 + bonus
        clusters[cluster] = {
            "n": n,
            "pos": sum(1 for r in arr if r["s_i"] > 0.15),
            "neu": sum(1 for r in arr if -0.15 <= r["s_i"] <= 0.15),
            "neg": sum(1 for r in arr if r["s_i"] < -0.15),
            "avg_s": avg_s,
            "mu_k": mu,
            "avg_q": avg_q,
            "sum_w": sum_w,
            "bonus_raw": bonus_raw,
            "raw_score": 5 + bonus_raw,
            "lambda_k": lambda_k,
            "bonus": bonus,
            "score": score,
        }

    raw_overall = sum(ALPHA[c] * clusters[c]["raw_score"] for c in CLUSTERS)
    overall = sum(ALPHA[c] * clusters[c]["score"] for c in CLUSTERS)
    return clusters, overall, raw_overall


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def write_markdown_table(path: Path, rows: list[dict], fields: list[str], title: str) -> None:
    lines = [f"# {title}", ""]
    lines.append("| " + " | ".join(fields) + " |")
    lines.append("| " + " | ".join(["---"] * len(fields)) + " |")
    for row in rows:
        vals = []
        for field in fields:
            val = row.get(field, "")
            if isinstance(val, float):
                val = f"{val:.3f}"
            vals.append(str(val).replace("\n", " ").replace("|", "\\|"))
        lines.append("| " + " | ".join(vals) + " |")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    for directory in (CLUSTER_DIR, SENTIMENT_DIR, SCORING_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    rows = load_rows()
    clusters, overall, raw_overall = compute(rows)
    valid = [r for r in rows if not r["excluded"]]
    excluded = [r for r in rows if r["excluded"]]

    clustering_fields = [
        "comment_id",
        "cluster",
        "cluster_confidence",
        "cluster_secondario",
        "cluster_motivo",
        "excluded",
        "exclude_reason",
        "commento",
    ]
    sentiment_fields = [
        "comment_id",
        "cluster",
        "s_i",
        "label_sentiment",
        "target_scope",
        "q_i",
        "r_i",
        "w_i",
        "motivazione_sentiment",
        "commento",
    ]
    cluster_fields = [
        "cluster",
        "n",
        "pos",
        "neu",
        "neg",
        "avg_s",
        "mu_k",
        "avg_q",
        "sum_w",
        "raw_score",
        "lambda_k",
        "score",
    ]

    cluster_rows = [{"cluster": name, **clusters[name]} for name in CLUSTERS]
    write_csv(CLUSTER_DIR / f"engie_clustering_export_{VERSION}.csv", rows, clustering_fields)
    write_markdown_table(
        CLUSTER_DIR / f"engie_clustering_export_{VERSION}.md",
        rows,
        clustering_fields,
        f"Clustering ENGIE {VERSION}",
    )
    write_csv(SENTIMENT_DIR / f"engie_sentiment_per_commento_{VERSION}.csv", valid, sentiment_fields)
    write_markdown_table(
        SENTIMENT_DIR / f"engie_sentiment_per_commento_{VERSION}.md",
        valid,
        sentiment_fields,
        f"Sentiment ENGIE {VERSION}",
    )
    write_csv(SCORING_DIR / f"engie_score_cluster_{VERSION}.csv", cluster_rows, cluster_fields)
    write_markdown_table(
        SCORING_DIR / f"engie_score_cluster_{VERSION}.md",
        cluster_rows,
        cluster_fields,
        f"Score cluster ENGIE {VERSION}",
    )

    dist = Counter(r["label_sentiment"] for r in valid)
    output = {
        "fornitore": PROVIDER,
        "version": VERSION,
        "date": TODAY.isoformat(),
        "method": {"B": B, "m": M, "alpha": ALPHA},
        "comments": {
            "raw": len(rows),
            "included": len(valid),
            "excluded": len(excluded),
            "excluded_rows": [
                {
                    "comment_id": r["comment_id"],
                    "row_id": r["row_id"],
                    "reason": r["exclude_reason"],
                }
                for r in excluded
            ],
            "sentiment_distribution": {
                "positivo": dist["positivo"],
                "neutro": dist["neutro"],
                "negativo": dist["negativo"],
            },
        },
        "raw_overall": raw_overall,
        "overall": overall,
        "clusters": clusters,
    }
    (SCORING_DIR / f"punteggio_finale_engie_{VERSION}.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    lines = [
        f"# Punteggio finale ENGIE {VERSION}",
        "",
        f"- Commenti grezzi: {len(rows)}",
        f"- Commenti validi: {len(valid)}",
        f"- Commenti esclusi: {len(excluded)}",
        f"- Pos/Neu/Neg: {dist['positivo']}/{dist['neutro']}/{dist['negativo']}",
        f"- Raw senza robustezza: {raw_overall:.3f}/10",
        f"- Overall: {overall:.3f}/10",
        f"- Parametri: `B={B}`, `m={M}`, pesi cluster standard.",
        "",
        "## Score cluster",
        "",
        "| Cluster | n | Pos/Neu/Neg | Raw | Lambda | Finale |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for cluster in CLUSTERS:
        c = clusters[cluster]
        lines.append(
            f"| {cluster} | {c['n']} | {c['pos']}/{c['neu']}/{c['neg']} | "
            f"{c['raw_score']:.2f} | {c['lambda_k']:.3f} | {c['score']:.2f} |"
        )
    lines.extend(
        [
            "",
            "## Esclusioni",
            "",
        ]
    )
    for r in excluded:
        lines.append(f"- {r['comment_id']}: {r['exclude_reason']}")
    lines.append("")
    (SCORING_DIR / f"punteggio_finale_engie_{VERSION}.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print(f"ENGIE included={len(valid)} excluded={len(excluded)} raw={raw_overall:.3f} overall={overall:.3f}")
    for cluster in CLUSTERS:
        c = clusters[cluster]
        print(f"{cluster}: n={c['n']} pos/neu/neg={c['pos']}/{c['neu']}/{c['neg']} score={c['score']:.3f}")


if __name__ == "__main__":
    main()
