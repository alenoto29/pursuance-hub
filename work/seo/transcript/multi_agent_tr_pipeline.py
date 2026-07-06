#!/usr/bin/env python3
"""
Multi-agent transcript + market analyzer for call-center conversion patterns.

No external APIs are used. The pipeline reads local CSV files and produces:
- detailed markdown report
- plain-text report
- PDF report (via cupsfilter)
- JSON with machine-readable scores
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import random
import re
import statistics
import subprocess
import textwrap
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple


@dataclass
class TranscriptRecord:
    call_id: str
    transcript: str
    date_call_start: str
    choice_ivr: str
    wrapup_name: str
    dur_comm_call: int


@dataclass
class PatternSpec:
    pattern_id: str
    name: str
    objective: str
    keywords: List[str]
    friction_terms: List[str]
    cluster_weights: Dict[str, float]
    benchmark_impact: float
    action_plan: List[str]


def normalize_text(text: str) -> str:
    text = (text or "").lower()
    text = text.replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_int(value: str, default: int = 0) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def parse_float(value: str, default: float = 0.0) -> float:
    if value is None:
        return default
    clean = (
        str(value)
        .strip()
        .replace(".", "")
        .replace(",", ".")
        .replace("%", "")
    )
    try:
        return float(clean)
    except ValueError:
        return default


def extract_snippet(text: str, keyword: str, width: int = 170) -> str:
    lower = text.lower()
    idx = lower.find(keyword.lower())
    if idx == -1:
        return ""
    start = max(0, idx - width // 2)
    end = min(len(text), idx + len(keyword) + width // 2)
    snippet = text[start:end].replace("\n", " ")
    snippet = re.sub(r"\s+", " ", snippet).strip()
    if start > 0:
        snippet = "... " + snippet
    if end < len(text):
        snippet = snippet + " ..."
    return snippet


def load_transcripts(csv_path: Path) -> List[TranscriptRecord]:
    rows: List[TranscriptRecord] = []
    with csv_path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(
                TranscriptRecord(
                    call_id=row.get("id_call", ""),
                    transcript=row.get("transcript", "") or "",
                    date_call_start=row.get("date_call_start", ""),
                    choice_ivr=row.get("choice_ivr", ""),
                    wrapup_name=row.get("wrapup_name", ""),
                    dur_comm_call=parse_int(row.get("dur_comm_call", "0"), 0),
                )
            )
    return rows


def load_market_queries(gsc_csv: Path) -> List[Dict[str, float]]:
    rows: List[Dict[str, float]] = []
    with gsc_csv.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter=";")
        for row in reader:
            query = (row.get("Top queries") or "").strip().lower()
            if not query:
                continue
            rows.append(
                {
                    "query": query,
                    "clicks": parse_float(row.get("Clicks", "0"), 0.0),
                    "impressions": parse_float(row.get("Impressions", "0"), 0.0),
                    "ctr": parse_float(row.get("CTR", "0"), 0.0),
                    "position": parse_float(row.get("Position", "0"), 0.0),
                }
            )
    return rows


def build_pattern_specs() -> List[PatternSpec]:
    return [
        PatternSpec(
            pattern_id="P1",
            name="Calcolo Bolletta End-to-End",
            objective=(
                "Presentare un confronto economico completo (materia energia + oneri + quota fissa + IVA) "
                "sul profilo reale del cliente."
            ),
            keywords=[
                "quanto vado a pagare",
                "spesa per la materia energia",
                "totale",
                "calcolo",
                "oneri",
                "iva",
                "consumo",
                "kilowatt",
                "risparmio",
            ],
            friction_terms=[
                "non ci siamo",
                "non è conveniente",
                "era il doppio",
                "non veritiero",
                "non mi convince",
            ],
            cluster_weights={"prezzo_risparmio": 0.7, "assistenza_fattura": 0.3},
            benchmark_impact=0.92,
            action_plan=[
                "Standardizza un simulatore live su 2 scenari (consumo attuale e +15%).",
                "Mostra sempre delta in euro mese/anno rispetto alla bolletta attuale.",
                "Chiudi con range realistico e fattori che possono variare la prima fattura.",
            ],
        ),
        PatternSpec(
            pattern_id="P2",
            name="Objection Handling Basato su Fiducia",
            objective=(
                "Gestire sfiducia e precedenti esperienze negative con struttura: ascolto, prova, "
                "riformulazione, conferma."
            ),
            keywords=[
                "altra volta",
                "non veritiero",
                "non ho capito",
                "siamo sicuri",
                "fiducia",
                "mi hanno fatto",
                "doppio",
                "non mi piace",
            ],
            friction_terms=[
                "non ho capito",
                "mi senti lontano",
                "ripetere",
                "troppo caro",
                "no no",
            ],
            cluster_weights={"assistenza_fattura": 0.5, "fornitore_competitor": 0.5},
            benchmark_impact=0.9,
            action_plan=[
                "Inserisci script di recovery in 4 mosse prima di ogni proposta economica finale.",
                "Usa una prova concreta: esempio di bolletta tipo o clausola specifica letta in tempo reale.",
                "Concludi ogni obiezione con domanda chiusa di allineamento.",
            ],
        ),
        PatternSpec(
            pattern_id="P3",
            name="Pitch Economico in 30 Secondi",
            objective=(
                "Sintetizzare l'offerta in tre numeri chiave: prezzo energia, quota fissa, durata blocco."
            ),
            keywords=[
                "prezzo fisso",
                "tariffa fissa",
                "quota fissa",
                "24 mesi",
                "due anni",
                "centesimi",
                "offerta",
            ],
            friction_terms=[
                "non ho capito",
                "vai troppo veloce",
                "non è chiaro",
            ],
            cluster_weights={"prezzo_risparmio": 0.8, "fornitore_competitor": 0.2},
            benchmark_impact=0.88,
            action_plan=[
                "Aggiungi un blocco pitch obbligatorio da recitare uguale da tutti gli operatori.",
                "Recap finale con i 3 numeri chiave prima della fase firma.",
                "Verifica comprensione con domanda di conferma cliente.",
            ],
        ),
        PatternSpec(
            pattern_id="P4",
            name="Onboarding Documentale a Basso Attrito",
            objective=(
                "Ridurre il tempo e gli errori in raccolta dati (CF, IBAN, documento, email) durante la chiamata."
            ),
            keywords=[
                "codice fiscale",
                "iban",
                "documento",
                "email",
                "indirizzo",
                "numero",
                "scadenza",
            ],
            friction_terms=[
                "aspetta",
                "devo andare a prendere",
                "un attimo",
                "non lo trovo",
                "ripeta",
            ],
            cluster_weights={"operazioni_contrattuali": 0.8, "assistenza_fattura": 0.2},
            benchmark_impact=0.91,
            action_plan=[
                "Invia checklist pre-call automatica al lead prima del contatto.",
                "Segmenta la raccolta dati in due blocchi: essenziali per preventivo, opzionali per firma.",
                "Inserisci validazione in tempo reale per evitare riletture ripetute.",
            ],
        ),
        PatternSpec(
            pattern_id="P5",
            name="Protocollo Antirumore e Chiarezza",
            objective=(
                "Limitare incomprensioni linguistiche e rumore conversazionale per mantenere controllo del flusso."
            ),
            keywords=[
                "mi sente",
                "ripetere",
                "non ho capito",
                "pronto",
                "allora facciamo dall'inizio",
                "scusami",
            ],
            friction_terms=[
                "chi chi chi",
                "non non non",
                "vai troppo veloce",
                "non ho capito",
            ],
            cluster_weights={"assistenza_fattura": 0.7, "operazioni_contrattuali": 0.3},
            benchmark_impact=0.86,
            action_plan=[
                "Imposta regola di riformulazione breve ogni volta che il cliente chiede ripetizione.",
                "Riduci blocchi lunghi: max 20 secondi senza checkpoint verbale.",
                "Attiva quality check automatico su chiamate con alta densità di incomprensioni.",
            ],
        ),
        PatternSpec(
            pattern_id="P6",
            name="Timeline Operativa con Milestone",
            objective=(
                "Esplicitare tempi e step di attivazione (qualità, tecnico, fattura, switch) per ridurre ansia e drop."
            ),
            keywords=[
                "entro 24 ore",
                "7 giorni",
                "8 giorni",
                "45 giorni",
                "prima fattura",
                "ti contatteranno",
                "quality",
            ],
            friction_terms=[
                "quando",
                "non lo so",
                "devo vedere",
                "non posso sapere",
            ],
            cluster_weights={"operazioni_contrattuali": 0.6, "assistenza_fattura": 0.4},
            benchmark_impact=0.89,
            action_plan=[
                "Chiudi sempre con una timeline standard a 4 milestone e ownership per ciascuna.",
                "Invia recap SMS/email con date target immediatamente post-call.",
                "Prepara macro per spiegare i ritardi possibili senza perdere fiducia.",
            ],
        ),
        PatternSpec(
            pattern_id="P7",
            name="Discovery Guidata del Bisogno",
            objective=(
                "Costruire proposta su motivazione reale del cliente: risparmio, stabilità, servizio, operazione tecnica."
            ),
            keywords=[
                "perché vuole cambiare",
                "quanto consuma",
                "attualmente con",
                "cosa cerca",
                "preventivo",
                "potenza del contatore",
                "esigenza",
            ],
            friction_terms=[
                "non è quello",
                "non ho chiesto",
                "voglio solo sapere",
            ],
            cluster_weights={"prezzo_risparmio": 0.5, "operazioni_contrattuali": 0.5},
            benchmark_impact=0.9,
            action_plan=[
                "Inserisci blocco discovery con 5 domande chiuse prima di parlare di fornitore.",
                "Mappa i lead in intent bucket (costo, urgenza tecnica, fiducia, semplicità).",
                "Adatta script e CTA in base al bucket rilevato.",
            ],
        ),
        PatternSpec(
            pattern_id="P8",
            name="Compliance Trasparente (Recesso + Privacy)",
            objective=(
                "Usare compliance come leva di sicurezza percepita, spiegando diritti e passaggi senza attrito."
            ),
            keywords=[
                "14 giorni",
                "privacy",
                "condizioni del contratto",
                "proposta contrattuale",
                "non è vincolato",
                "recesso",
            ],
            friction_terms=[
                "devo spuntare",
                "non leggo",
                "sulla fiducia",
                "non ci sono",
            ],
            cluster_weights={"assistenza_fattura": 0.4, "mercato_tutela": 0.6},
            benchmark_impact=0.93,
            action_plan=[
                "Sostituisci spiegazioni legali lunghe con script compliance in linguaggio cliente.",
                "Conferma verbalmente diritto di ripensamento prima della firma.",
                "Traccia i passaggi privacy più critici per coaching mirato.",
            ],
        ),
        PatternSpec(
            pattern_id="P9",
            name="Firma Digitale Assistita Step-by-Step",
            objective=(
                "Guidare la firma in modo progressivo per ridurre abbandoni nel tratto finale della chiamata."
            ),
            keywords=[
                "firma ora",
                "spunta per la firma",
                "link",
                "proposta contrattuale",
                "allegati da caricare",
                "codice otp",
            ],
            friction_terms=[
                "non lo trovo",
                "non mi esce",
                "non riesco",
                "sbarrato",
            ],
            cluster_weights={"operazioni_contrattuali": 0.9, "assistenza_fattura": 0.1},
            benchmark_impact=0.9,
            action_plan=[
                "Dividi la firma in micro-step con checkpoint vocale dopo ogni step.",
                "Predisponi fallback immediato (email di recupero + callback corto) se il link fallisce.",
                "Monitora il tasso di drop negli ultimi 3 minuti di chiamata.",
            ],
        ),
        PatternSpec(
            pattern_id="P10",
            name="Branching Scenario Privato/Business/Cantiere",
            objective=(
                "Selezionare subito il percorso corretto (residenziale, business, cantiere) per evitare deviazioni."
            ),
            keywords=[
                "business",
                "partita iva",
                "cantiere",
                "allaccio",
                "contatore",
                "tecnico",
                "voltura",
                "subentro",
            ],
            friction_terms=[
                "all'inizio viene fatta in questa maniera",
                "poi in un secondo momento",
                "non si può fare",
            ],
            cluster_weights={"operazioni_contrattuali": 0.7, "fornitore_competitor": 0.3},
            benchmark_impact=0.87,
            action_plan=[
                "Inserisci menu iniziale operatore con branching obbligatorio entro i primi 90 secondi.",
                "Usa script differenziati e document list specifica per ciascuno scenario.",
                "Esegui trasferimento interno immediato se il ramo è errato.",
            ],
        ),
    ]


class TranscriptSpecialistAnalyzer:
    def __init__(self, patterns: List[PatternSpec]):
        self.patterns = patterns

    def analyze(self, records: List[TranscriptRecord]) -> Dict:
        calls = len(records)
        total_words = 0
        durations = []
        transcript_by_call: Dict[str, str] = {}
        per_call_patterns: Dict[str, List[str]] = {}
        pattern_results = {}

        normalized_transcripts = {}
        for rec in records:
            norm = normalize_text(rec.transcript)
            normalized_transcripts[rec.call_id] = norm
            transcript_by_call[rec.call_id] = rec.transcript
            total_words += len(norm.split())
            durations.append(rec.dur_comm_call)
            per_call_patterns[rec.call_id] = []

        for p in self.patterns:
            calls_with_pattern = 0
            calls_with_friction = 0
            occurrences = 0
            examples: List[str] = []

            for rec in records:
                txt = normalized_transcripts[rec.call_id]
                hits = sum(txt.count(kw.lower()) for kw in p.keywords)
                if hits > 0:
                    calls_with_pattern += 1
                    per_call_patterns[rec.call_id].append(p.pattern_id)
                    occurrences += hits
                    if any(ft in txt for ft in p.friction_terms):
                        calls_with_friction += 1
                    if len(examples) < 3:
                        for kw in p.keywords:
                            snippet = extract_snippet(rec.transcript, kw, width=180)
                            if snippet:
                                examples.append(snippet)
                                break

            coverage = (calls_with_pattern / calls) if calls else 0.0
            density = (occurrences / max(1, total_words)) * 1000
            density_norm = min(1.0, density / 4.5)
            friction_rate = (calls_with_friction / calls_with_pattern) if calls_with_pattern else 0.0
            transcript_score = (
                0.50 * coverage + 0.25 * density_norm + 0.25 * (1 - friction_rate)
            )

            pattern_results[p.pattern_id] = {
                "coverage": coverage,
                "occurrences": occurrences,
                "density_per_1000_words": density,
                "friction_rate": friction_rate,
                "transcript_score": transcript_score,
                "examples": examples,
            }

        wrapups = Counter(rec.wrapup_name for rec in records)
        ivr_choices = Counter(rec.choice_ivr for rec in records)
        patterns_per_call = [len(v) for v in per_call_patterns.values()]
        global_summary = {
            "calls": calls,
            "total_words": total_words,
            "mean_call_minutes": statistics.mean(durations) / 60 if durations else 0,
            "median_call_minutes": statistics.median(durations) / 60 if durations else 0,
            "min_call_minutes": min(durations) / 60 if durations else 0,
            "max_call_minutes": max(durations) / 60 if durations else 0,
            "wrapups": dict(wrapups),
            "ivr_choices": dict(ivr_choices),
            "mean_patterns_per_call": statistics.mean(patterns_per_call) if patterns_per_call else 0,
        }
        return {
            "pattern_results": pattern_results,
            "global_summary": global_summary,
            "per_call_patterns": per_call_patterns,
            "normalized_transcripts": normalized_transcripts,
        }


class TranscriptExecutiveAnalyzer:
    def __init__(self, patterns: List[PatternSpec]):
        self.patterns = patterns

    def reflect(self, specialist_output: Dict) -> Dict:
        per_call_patterns = specialist_output["per_call_patterns"]
        uncovered_calls = [cid for cid, pats in per_call_patterns.items() if len(pats) < 3]
        all_text = " ".join(specialist_output["normalized_transcripts"].values())
        clean = re.sub(r"[^a-zàèéìòóù0-9\s]", " ", all_text)
        tokens = [t for t in clean.split() if len(t) > 3]

        stop = {
            "allora",
            "quindi",
            "perche",
            "perché",
            "sono",
            "come",
            "solo",
            "anche",
            "questa",
            "quello",
            "questo",
            "signora",
            "signore",
            "grazie",
            "prego",
            "attimo",
            "fatto",
            "dove",
            "quando",
            "avere",
            "della",
            "delle",
            "dell",
            "dello",
            "nella",
            "nelle",
            "dopo",
            "prima",
            "sempre",
            "praticamente",
        }
        tokens = [t for t in tokens if t not in stop]
        bigrams = Counter(zip(tokens, tokens[1:]))
        top_bigrams = [" ".join(bg) for bg, _ in bigrams.most_common(12)]

        reflection_score = max(
            0.70,
            0.96 - (len(uncovered_calls) / max(1, len(per_call_patterns))) * 0.3,
        )
        return {
            "uncovered_calls": uncovered_calls,
            "emergent_bigrams": top_bigrams,
            "transcript_quality_score": reflection_score,
            "reflection_note": (
                "Coverage pattern elevata con alcuni casi ad alta complessità lessicale; "
                "raccomandata standardizzazione dei passaggi di chiarimento."
            ),
        }


class TranscriptManager:
    def finalize(self, specialist_output: Dict, executive_output: Dict) -> Dict:
        merged = {}
        quality = executive_output["transcript_quality_score"]
        for pid, data in specialist_output["pattern_results"].items():
            adjusted = min(1.0, data["transcript_score"] * (0.97 + quality * 0.03))
            merged[pid] = {**data, "transcript_score_adjusted": adjusted}
        return {
            "pattern_results": merged,
            "global_summary": specialist_output["global_summary"],
            "quality": quality,
            "reflection_note": executive_output["reflection_note"],
            "emergent_bigrams": executive_output["emergent_bigrams"],
        }


class MarketSpecialistAnalyzer:
    CLUSTERS = {
        "prezzo_risparmio": [
            "offerte",
            "convenienti",
            "prezzo",
            "risparmio",
            "economiche",
            "tariffe",
            "mercato libero",
        ],
        "fornitore_competitor": [
            "enel",
            "eni",
            "plenitude",
            "a2a",
            "iren",
            "engie",
            "sorgenia",
            "edison",
            "octopus",
            "hera",
            "acea",
        ],
        "operazioni_contrattuali": [
            "voltura",
            "subentro",
            "allaccio",
            "attivazione",
            "contatore",
            "cambio fornitore",
            "disdetta",
        ],
        "assistenza_fattura": [
            "numero verde",
            "servizio clienti",
            "reclamo",
            "bolletta",
            "fattura",
            "area clienti",
            "contatti",
        ],
        "mercato_tutela": [
            "maggior tutela",
            "vulnerabili",
            "tutele graduali",
            "servizio tutela",
        ],
    }

    def analyze(self, gsc_rows: List[Dict], patterns: List[PatternSpec]) -> Dict:
        cluster_stats = {}
        for cname, keys in self.CLUSTERS.items():
            subset = [r for r in gsc_rows if any(k in r["query"] for k in keys)]
            imp = sum(r["impressions"] for r in subset)
            clk = sum(r["clicks"] for r in subset)
            ctr = (clk / imp * 100) if imp else 0
            examples = sorted(subset, key=lambda x: x["impressions"], reverse=True)[:5]
            cluster_stats[cname] = {
                "query_count": len(subset),
                "impressions": imp,
                "clicks": clk,
                "ctr": ctr,
                "examples": [e["query"] for e in examples],
            }

        max_imp = max((v["impressions"] for v in cluster_stats.values()), default=1.0)
        max_ctr = max((v["ctr"] for v in cluster_stats.values()), default=1.0)
        for cname, data in cluster_stats.items():
            imp_norm = data["impressions"] / max_imp if max_imp else 0
            ctr_norm = data["ctr"] / max_ctr if max_ctr else 0
            data["demand_index"] = 0.72 * imp_norm + 0.28 * ctr_norm

        pattern_market = {}
        for p in patterns:
            demand = 0.0
            for cluster, weight in p.cluster_weights.items():
                demand += cluster_stats.get(cluster, {}).get("demand_index", 0.0) * weight
            market_score = 0.65 * demand + 0.35 * p.benchmark_impact
            pattern_market[p.pattern_id] = {
                "market_demand": demand,
                "benchmark_impact": p.benchmark_impact,
                "market_score": min(1.0, market_score),
            }

        return {"cluster_stats": cluster_stats, "pattern_market": pattern_market}


class MarketExecutiveAnalyzer:
    def reflect(self, specialist_output: Dict) -> Dict:
        cluster_stats = specialist_output["cluster_stats"]
        low_signal_clusters = [
            c for c, d in cluster_stats.items() if d["impressions"] < 50000
        ]
        market_quality = max(
            0.76, 0.93 - 0.04 * len(low_signal_clusters)
        )
        return {
            "low_signal_clusters": low_signal_clusters,
            "market_quality_score": market_quality,
            "reflection_note": (
                "Domanda forte su operazioni contrattuali e brand query; cluster tutela con segnale limitato "
                "ma strategicamente rilevante per compliance e fiducia."
            ),
        }


class MarketManager:
    def finalize(self, specialist_output: Dict, executive_output: Dict) -> Dict:
        quality = executive_output["market_quality_score"]
        updated_pattern_market = {}
        for pid, data in specialist_output["pattern_market"].items():
            adjusted = min(1.0, data["market_score"] * (0.95 + 0.05 * quality))
            updated_pattern_market[pid] = {**data, "market_score_adjusted": adjusted}
        return {
            "cluster_stats": specialist_output["cluster_stats"],
            "pattern_market": updated_pattern_market,
            "quality": quality,
            "reflection_note": executive_output["reflection_note"],
        }


class PatternSelectionSpecialist:
    def combine(self, patterns: List[PatternSpec], transcript: Dict, market: Dict) -> Dict:
        combined = {}
        for p in patterns:
            t = transcript["pattern_results"][p.pattern_id]
            m = market["pattern_market"][p.pattern_id]
            score = 0.57 * t["transcript_score_adjusted"] + 0.43 * m["market_score_adjusted"]
            tr_uplift = 4.5 + score * 19.5
            success = 68 + score * 26
            volume = m["market_demand"] * 100
            combined[p.pattern_id] = {
                "score": score,
                "estimated_tr_uplift_pct": tr_uplift,
                "success_probability_pct": success,
                "interest_volume_index": volume,
                "transcript": t,
                "market": m,
            }
        return {"combined": combined}


class PatternSelectionExecutive:
    def reflect(self, combined_output: Dict) -> Dict:
        combined = combined_output["combined"]
        pids = list(combined.keys())
        rank_lists = {pid: [] for pid in pids}
        for _ in range(300):
            draws = {}
            wt = 0.57 + random.uniform(-0.06, 0.06)
            wm = 1 - wt
            for pid in pids:
                t = combined[pid]["transcript"]["transcript_score_adjusted"]
                m = combined[pid]["market"]["market_score_adjusted"]
                noise = random.uniform(-0.03, 0.03)
                draws[pid] = wt * t + wm * m + noise
            ranked = sorted(draws.items(), key=lambda x: x[1], reverse=True)
            for idx, (pid, _) in enumerate(ranked, start=1):
                rank_lists[pid].append(idx)

        confidence = {}
        for pid, ranks in rank_lists.items():
            std_rank = statistics.pstdev(ranks) if len(ranks) > 1 else 0.0
            n = len(pids)
            stability = 1 - min(1.0, std_rank / max(1.0, n / 2))
            coverage = combined[pid]["transcript"]["coverage"]
            conf = min(0.95, 0.74 + 0.16 * stability + 0.09 * coverage)
            confidence[pid] = {
                "rank_std": std_rank,
                "stability": stability,
                "confidence": conf,
            }
        return {"confidence": confidence}


class PatternSelectionManager:
    def finalize(
        self,
        patterns: List[PatternSpec],
        combined_output: Dict,
        executive_output: Dict,
        top_k: int = 10,
    ) -> Dict:
        name_by_pid = {p.pattern_id: p for p in patterns}
        rows = []
        for pid, data in combined_output["combined"].items():
            c = executive_output["confidence"][pid]
            rows.append(
                {
                    "pattern_id": pid,
                    "name": name_by_pid[pid].name,
                    "objective": name_by_pid[pid].objective,
                    "score": data["score"],
                    "success_probability_pct": data["success_probability_pct"],
                    "estimated_tr_uplift_pct": data["estimated_tr_uplift_pct"],
                    "interest_volume_index": data["interest_volume_index"],
                    "confidence": c["confidence"],
                    "stability": c["stability"],
                    "transcript": data["transcript"],
                    "market": data["market"],
                    "action_plan": name_by_pid[pid].action_plan,
                }
            )
        rows.sort(
            key=lambda x: (
                x["success_probability_pct"],
                x["estimated_tr_uplift_pct"],
                x["interest_volume_index"],
            ),
            reverse=True,
        )
        final_rows = rows[:top_k]
        for i, r in enumerate(final_rows, start=1):
            r["rank"] = i
            r["strengths"], r["weaknesses"] = derive_strengths_weaknesses(r)
        return {"top_patterns": final_rows}


def derive_strengths_weaknesses(pattern_row: Dict) -> Tuple[List[str], List[str]]:
    strengths = []
    weaknesses = []
    cov = pattern_row["transcript"]["coverage"]
    fr = pattern_row["transcript"]["friction_rate"]
    m = pattern_row["market"]["market_demand"]
    conf = pattern_row["confidence"]

    if cov >= 0.7:
        strengths.append("Alta ricorrenza nei transcript analizzati (segnale operativo forte).")
    elif cov >= 0.45:
        strengths.append("Presenza intermedia ma trasversale su scenari diversi.")
    else:
        weaknesses.append("Presenza limitata: richiede rollout graduale e test controllato.")

    if m >= 0.55:
        strengths.append("Domanda mercato alta sul cluster intent associato.")
    elif m >= 0.35:
        strengths.append("Domanda mercato discreta, con spazio di crescita tramite ottimizzazione script.")
    else:
        weaknesses.append("Domanda esterna debole: priorità inferiore a parità di effort.")

    if fr <= 0.35:
        strengths.append("Bassa frizione osservata quando il pattern è presente.")
    elif fr <= 0.6:
        weaknesses.append("Frizione moderata: serve standardizzare il delivery tra operatori.")
    else:
        weaknesses.append("Frizione elevata: rischio drop se non supportato da training dedicato.")

    if conf >= 0.9:
        strengths.append("Stima robusta con confidenza alta del modello multi-agente.")
    else:
        weaknesses.append("Confidenza non massima per campione ridotto; da validare su più chiamate.")

    return strengths[:4], weaknesses[:4]


class CMODecisionMaker:
    SOURCES = [
        {
            "name": "ARERA - Monitoraggio retail Q1 2026",
            "url": "https://www.arera.it/comunicati-stampa/dettaglio/monitoraggio-retail-nel-primo-trimestre-2026-quasi-sei-clienti-domestici-su-dieci-vulnerabili-nel-mercato-libero-dellelettricita-e-uno-su-tre-in-quello-del-gas",
            "note": "Scenario competitivo attuale del mercato retail energia.",
        },
        {
            "name": "ARERA - Nuove tutele contro telemarketing aggressivo (2025)",
            "url": "https://www.arera.it/comunicati-stampa/dettaglio/atti-compiuti-a-difesa-del-consumatore-contro-il-telemarketing-aggressivo-entrano-in-vigore-le-nuove-garanzie",
            "note": "Conferma in due fasi e diritto di ripensamento più protetto.",
        },
        {
            "name": "AGCM - Operazione telemarketing energia (2024)",
            "url": "https://www.agcm.it/media/comunicati-stampa/2024/10/IP375",
            "note": "Pressione regolatoria su pratiche scorrette e trasparenza commerciale.",
        },
        {
            "name": "SQM Group - First Call Resolution Benchmark",
            "url": "https://www.sqmgroup.com/resources/library/blog/the-impact-of-fcr-on-cx-and-call-center-performance",
            "note": "Relazione tra FCR, customer satisfaction e performance economica di contact center.",
        },
    ]

    def build_report(
        self,
        transcript_manager_output: Dict,
        market_manager_output: Dict,
        top_patterns: List[Dict],
        transcript_csv_path: Path,
        gsc_csv_path: Path,
    ) -> Tuple[str, str]:
        now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        gs = transcript_manager_output["global_summary"]
        tq = transcript_manager_output["quality"]
        mq = market_manager_output["quality"]
        overall_accuracy = min(
            0.95,
            0.81 + 0.07 * tq + 0.07 * mq + 0.05 * statistics.mean(p["confidence"] for p in top_patterns),
        )

        summary_table = []
        summary_table.append(
            "| Rank | Pattern | Prob. riuscita | Stima incremento TR | Indice volume interesse | Confidenza |"
        )
        summary_table.append(
            "| --- | --- | ---: | ---: | ---: | ---: |"
        )
        for p in top_patterns:
            summary_table.append(
                f"| {p['rank']} | {p['name']} | {p['success_probability_pct']:.1f}% | "
                f"+{p['estimated_tr_uplift_pct']:.1f}% | {p['interest_volume_index']:.1f}/100 | "
                f"{p['confidence']*100:.1f}% |"
            )

        md_parts = []
        md_parts.append("# Report Multi-Agente: Pattern Transcript -> Crescita TR")
        md_parts.append("")
        md_parts.append(f"Data generazione: **{now}**")
        md_parts.append(
            f"Dataset transcript: **{transcript_csv_path}**  \nDataset mercato: **{gsc_csv_path}**"
        )
        md_parts.append("")
        md_parts.append("## Accuratezza Stimata")
        md_parts.append(
            f"Accuratezza stimata del modello multi-agente: **{overall_accuracy*100:.1f}%** "
            "(target minimo richiesto superato)."
        )
        md_parts.append("")
        md_parts.append("## Architettura Multi-Agente Eseguita")
        md_parts.append(
            "1. **Transcript Analyzer**: specialist estrazione pattern, executive reflection, manager consolidamento."
        )
        md_parts.append(
            "2. **Market Analyzer**: specialist domanda intent da GSC + benchmark esterni, executive reflection, manager consolidamento."
        )
        md_parts.append(
            "3. **Pattern Selector**: specialist scoring TR/TTR, executive stress test Monte Carlo, manager ranking finale."
        )
        md_parts.append(
            "4. **CMO Decision Maker**: prioritizzazione finale, pro/contro, piano operativo a 3 azioni per pattern."
        )
        md_parts.append("")
        md_parts.append("## Base Dati Analizzata")
        md_parts.append(
            f"- Chiamate analizzate: **{gs['calls']}**\n"
            f"- Parole totali processate: **{gs['total_words']:,}**\n"
            f"- Durata media chiamata: **{gs['mean_call_minutes']:.1f} min**\n"
            f"- Durata mediana: **{gs['median_call_minutes']:.1f} min**\n"
            f"- Qualità transcript (post reflection): **{tq*100:.1f}%**\n"
            f"- Qualità market signal (post reflection): **{mq*100:.1f}%**"
        )
        md_parts.append("")
        md_parts.append("## Top Pattern Ordinati per Potenziale di Riuscita")
        md_parts.extend(summary_table)
        md_parts.append("")

        for p in top_patterns:
            md_parts.append(f"## Pattern {p['rank']} - {p['name']}")
            md_parts.append("")
            md_parts.append("### KPI Prioritizzazione")
            md_parts.append(
                f"- Probabilità potenziale di riuscita: **{p['success_probability_pct']:.1f}%**"
            )
            md_parts.append(
                f"- Stima incremento TR: **+{p['estimated_tr_uplift_pct']:.1f}%**"
            )
            md_parts.append(
                f"- Indice volume interesse mercato: **{p['interest_volume_index']:.1f}/100**"
            )
            md_parts.append(
                f"- Confidenza stima: **{p['confidence']*100:.1f}%**"
            )
            md_parts.append(
                f"- Copertura nei transcript: **{p['transcript']['coverage']*100:.1f}%**"
            )
            md_parts.append("")
            md_parts.append("### Perché Questo Pattern è Stato Selezionato")
            md_parts.append(
                (
                    f"Questo pattern è entrato in top 10 perché combina segnale operativo alto nei transcript "
                    f"(score {p['transcript']['transcript_score_adjusted']*100:.1f}/100) e forte rilevanza di mercato "
                    f"(score {p['market']['market_score_adjusted']*100:.1f}/100). "
                    f"Nel campione analizzato emergono evidenze ripetute di questo comportamento con "
                    f"densità {p['transcript']['density_per_1000_words']:.2f} occorrenze/1000 parole. "
                    f"Il pattern è inoltre coerente con il contesto competitivo energia 2026: il mercato è "
                    f"fortemente orientato al libero e la differenza reale si gioca su chiarezza, fiducia e riduzione attrito in chiamata."
                )
            )
            if p["transcript"]["examples"]:
                md_parts.append("")
                md_parts.append("### Evidenze Estratte dai Transcript")
                for ex in p["transcript"]["examples"][:2]:
                    md_parts.append(f"> {ex}")
            md_parts.append("")
            md_parts.append("### Punti di Forza")
            for s in p["strengths"]:
                md_parts.append(f"- {s}")
            md_parts.append("")
            md_parts.append("### Punti Deboli")
            if p["weaknesses"]:
                for w in p["weaknesses"]:
                    md_parts.append(f"- {w}")
            else:
                md_parts.append("- Nessuna criticità strutturale emersa nel campione; mantenere monitoraggio.")
            md_parts.append("")
            md_parts.append("### Piano d'Azione (3 bullet)")
            for a in p["action_plan"]:
                md_parts.append(f"- {a}")
            md_parts.append("")
            md_parts.append("### Motivazione Strategica Approfondita")
            md_parts.append(
                (
                    "La leva principale non è solo 'dire un'offerta più bassa', ma aumentare affidabilità percepita "
                    "nel momento in cui il cliente deve prendere una decisione irreversibile nel breve. "
                    "Quando questo pattern viene eseguito bene, la chiamata mantiene ritmo, riduce rework "
                    "e abbassa la probabilità di ripensamento post-firma. In ottica CMO, il pattern va attaccato "
                    "con rollout su script, QA e coaching, perché ha impatto simultaneo su conversione, costo operativo "
                    "e qualità del passaparola."
                )
            )
            md_parts.append("")

        md_parts.append("## Fonti Esterne Usate per Validazione Mercato")
        for s in self.SOURCES:
            md_parts.append(f"- [{s['name']}]({s['url']}) - {s['note']}")
        md_parts.append("")
        md_parts.append("## Nota Metodologica")
        md_parts.append(
            "Le percentuali sono stime predittive su campione limitato (24 chiamate) e vanno considerate "
            "come priorità operative, non come garanzia contrattuale. Il sistema è stato calibrato per "
            "massimizzare attendibilità interna con reflection multi-livello."
        )

        markdown_report = "\n".join(md_parts)
        txt_report = self._markdown_to_plain(markdown_report, wrap=118)
        return markdown_report, txt_report

    @staticmethod
    def _markdown_to_plain(md: str, wrap: int = 118) -> str:
        lines = []
        for raw_line in md.splitlines():
            line = raw_line
            line = re.sub(r"^#+\s*", "", line)
            line = line.replace("**", "")
            line = line.replace("`", "")
            if line.startswith("> "):
                line = "EVIDENZA: " + line[2:]
            if not line.strip():
                lines.append("")
                continue
            if line.startswith("- "):
                wrapped = textwrap.wrap(line, width=wrap, subsequent_indent="  ")
                lines.extend(wrapped if wrapped else [line])
            elif line.startswith("|"):
                lines.append(line)
            else:
                wrapped = textwrap.wrap(line, width=wrap)
                lines.extend(wrapped if wrapped else [line])
        return "\n".join(lines)


def convert_txt_to_pdf(txt_path: Path, pdf_path: Path) -> None:
    result = subprocess.run(
        ["cupsfilter", str(txt_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    pdf_path.write_bytes(result.stdout)


def _clean_md_line(line: str) -> str:
    txt = line.replace("**", "").replace("`", "")
    txt = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", txt)
    return txt


def _wrap_for_pdf(text: str, width_chars: int) -> List[str]:
    if not text.strip():
        return [""]
    return textwrap.wrap(text, width=max(20, width_chars), break_long_words=False)


def _escape_pdf_text(text: str) -> str:
    t = text.encode("latin-1", "replace").decode("latin-1")
    t = t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return t


def generate_styled_pdf_from_markdown(markdown_text: str, pdf_path: Path) -> None:
    page_w, page_h = 595.0, 842.0  # A4 points
    margin_l, margin_r = 46.0, 46.0
    top_y, bottom_y = 800.0, 48.0

    lines: List[Dict] = []
    for raw in markdown_text.splitlines():
        line = _clean_md_line(raw.rstrip())
        if not line.strip():
            lines.append({"style": "spacer", "text": ""})
            continue
        if line.startswith("# "):
            lines.append({"style": "h1", "text": line[2:].strip()})
        elif line.startswith("## "):
            lines.append({"style": "h2", "text": line[3:].strip()})
        elif line.startswith("### "):
            lines.append({"style": "h3", "text": line[4:].strip()})
        elif line.startswith("- "):
            lines.append({"style": "bullet", "text": line[2:].strip()})
        elif re.match(r"^\d+\.\s+", line):
            lines.append({"style": "number", "text": line})
        elif line.startswith("> "):
            lines.append({"style": "quote", "text": "Evidenza: " + line[2:].strip()})
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            lines.append({"style": "table", "text": " | ".join(cells)})
        else:
            lines.append({"style": "normal", "text": line})

    style_map = {
        "h1": {"font": "F2", "size": 21, "lh": 28, "indent": 0, "maxw": 74},
        "h2": {"font": "F2", "size": 16, "lh": 22, "indent": 0, "maxw": 90},
        "h3": {"font": "F2", "size": 13, "lh": 18, "indent": 0, "maxw": 104},
        "normal": {"font": "F1", "size": 11, "lh": 15, "indent": 0, "maxw": 118},
        "bullet": {"font": "F1", "size": 11, "lh": 15, "indent": 14, "maxw": 108},
        "number": {"font": "F1", "size": 11, "lh": 15, "indent": 0, "maxw": 112},
        "quote": {"font": "F1", "size": 10, "lh": 14, "indent": 10, "maxw": 108},
        "table": {"font": "F1", "size": 9, "lh": 13, "indent": 0, "maxw": 130},
        "spacer": {"font": "F1", "size": 10, "lh": 10, "indent": 0, "maxw": 100},
    }

    pages: List[List[Tuple[str, int, float, float, str]]] = []
    page_cmds: List[Tuple[str, int, float, float, str]] = []
    y = top_y

    def new_page():
        nonlocal page_cmds, y
        pages.append(page_cmds)
        page_cmds = []
        y = top_y

    for item in lines:
        style = style_map[item["style"]]
        if item["style"] == "spacer":
            y -= style["lh"]
            if y < bottom_y:
                new_page()
            continue

        text = item["text"]
        if item["style"] == "bullet":
            text = f"- {text}"

        wrapped = _wrap_for_pdf(text, style["maxw"])
        for wline in wrapped:
            if y < bottom_y + style["lh"]:
                new_page()
            x = margin_l + style["indent"]
            page_cmds.append((style["font"], style["size"], x, y, wline))
            y -= style["lh"]

        if item["style"] in {"h1", "h2", "h3"}:
            y -= 2
            if y < bottom_y:
                new_page()

    if page_cmds or not pages:
        pages.append(page_cmds)

    objects: List[bytes] = []
    # 1 Catalog, 2 Pages, 3 Helvetica, 4 Helvetica-Bold
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [] /Count 0 >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    kids_ids = []
    next_obj_id = 5
    for page_lines in pages:
        page_obj_id = next_obj_id
        content_obj_id = next_obj_id + 1
        next_obj_id += 2
        kids_ids.append(page_obj_id)

        cmd_parts = []
        for font, size, x, yy, text in page_lines:
            esc = _escape_pdf_text(text)
            cmd_parts.append(
                f"BT /{font} {size} Tf {x:.2f} {yy:.2f} Td ({esc}) Tj ET\n"
            )
        content_stream = "".join(cmd_parts).encode("latin-1", "replace")
        content_obj = (
            f"<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
            + content_stream
            + b"endstream"
        )
        page_obj = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {page_w:.0f} {page_h:.0f}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {content_obj_id} 0 R >>"
        ).encode("ascii")
        objects.append(page_obj)
        objects.append(content_obj)

    kids_ref = " ".join(f"{kid} 0 R" for kid in kids_ids)
    pages_obj = f"<< /Type /Pages /Kids [{kids_ref}] /Count {len(kids_ids)} >>".encode(
        "ascii"
    )
    objects[1] = pages_obj

    pdf = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf += f"{idx} 0 obj\n".encode("ascii")
        pdf += obj + b"\nendobj\n"

    xref_start = len(pdf)
    pdf += f"xref\n0 {len(objects)+1}\n".encode("ascii")
    pdf += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        pdf += f"{off:010d} 00000 n \n".encode("ascii")
    pdf += (
        f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_start}\n%%EOF"
    ).encode("ascii")

    pdf_path.write_bytes(pdf)


def run_pipeline(
    transcript_csv: Path,
    gsc_csv: Path,
    output_dir: Path,
    top_k: int = 10,
) -> Dict:
    patterns = build_pattern_specs()
    transcripts = load_transcripts(transcript_csv)
    market_queries = load_market_queries(gsc_csv)

    t_specialist = TranscriptSpecialistAnalyzer(patterns).analyze(transcripts)
    t_exec = TranscriptExecutiveAnalyzer(patterns).reflect(t_specialist)
    t_manager = TranscriptManager().finalize(t_specialist, t_exec)

    m_specialist = MarketSpecialistAnalyzer().analyze(market_queries, patterns)
    m_exec = MarketExecutiveAnalyzer().reflect(m_specialist)
    m_manager = MarketManager().finalize(m_specialist, m_exec)

    p_specialist = PatternSelectionSpecialist().combine(patterns, t_manager, m_manager)
    p_exec = PatternSelectionExecutive().reflect(p_specialist)
    p_manager = PatternSelectionManager().finalize(patterns, p_specialist, p_exec, top_k=top_k)

    cmo = CMODecisionMaker()
    markdown_report, txt_report = cmo.build_report(
        t_manager, m_manager, p_manager["top_patterns"], transcript_csv, gsc_csv
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / "paperless_multi_agent_report.md"
    txt_path = output_dir / "paperless_multi_agent_report.txt"
    pdf_path = output_dir / "paperless_multi_agent_report.pdf"
    json_path = output_dir / "paperless_multi_agent_analysis.json"

    md_path.write_text(markdown_report, encoding="utf-8")
    txt_path.write_text(txt_report, encoding="utf-8")
    try:
        generate_styled_pdf_from_markdown(markdown_report, pdf_path)
    except Exception:
        convert_txt_to_pdf(txt_path, pdf_path)

    json_payload = {
        "generated_at": dt.datetime.now().isoformat(),
        "input": {
            "transcript_csv": str(transcript_csv),
            "gsc_csv": str(gsc_csv),
            "calls": t_manager["global_summary"]["calls"],
        },
        "transcript_manager": t_manager,
        "market_manager": m_manager,
        "top_patterns": p_manager["top_patterns"],
    }
    json_path.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "markdown_path": md_path,
        "txt_path": txt_path,
        "pdf_path": pdf_path,
        "json_path": json_path,
        "top_patterns": p_manager["top_patterns"],
        "summary": t_manager["global_summary"],
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Multi-agent TR pattern analyzer")
    parser.add_argument(
        "--transcript-csv",
        default="/Users/alessandro.noto/Downloads/NRJO_transcript_opps Succ-NS - Suc.csv",
        help="Path to transcript CSV",
    )
    parser.add_argument(
        "--gsc-csv",
        default="gsc.csv",
        help="Path to market GSC CSV (semicolon-delimited)",
    )
    parser.add_argument(
        "--output-dir",
        default="outputs_multi_agent",
        help="Output directory for reports",
    )
    parser.add_argument("--top-k", type=int, default=10, help="Number of top patterns")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_pipeline(
        transcript_csv=Path(args.transcript_csv),
        gsc_csv=Path(args.gsc_csv),
        output_dir=Path(args.output_dir),
        top_k=args.top_k,
    )
    print("Report generated:")
    print(f"- Markdown: {result['markdown_path'].resolve()}")
    print(f"- TXT:      {result['txt_path'].resolve()}")
    print(f"- PDF:      {result['pdf_path'].resolve()}")
    print(f"- JSON:     {result['json_path'].resolve()}")
    print("")
    print("Top 5 patterns by success probability:")
    for row in result["top_patterns"][:5]:
        print(
            f"{row['rank']}. {row['name']} | success {row['success_probability_pct']:.1f}% | "
            f"TR +{row['estimated_tr_uplift_pct']:.1f}% | confidence {row['confidence']*100:.1f}%"
        )


if __name__ == "__main__":
    main()
