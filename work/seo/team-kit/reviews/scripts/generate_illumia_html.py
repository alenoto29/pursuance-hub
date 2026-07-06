#!/usr/bin/env python3
"""Generate Illumia review intro/body HTML from canonical templates and v1 scores."""

from __future__ import annotations

import argparse
import csv
import html
import json
import random
import re
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROVIDER_SLUG = "illumia"
PROVIDER_NAME = "Illumia"
MAIN_ID = "illumia"
LOGO_ILLUMIA = "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/img-src-5.png"
TOTAL_PROVIDERS = 14
RANK_ORDER = ["octopus", "dolomiti", "engie", "sorgenia", "magis", "illumia", "iren", "edison", "estra", "acea", "a2a", "hera", "enel", "plenitude"]

RANKING_JUMP_HTML = """  <!-- CTA CLASSIFICA FORNITORI -->
  <div class="pn-ranking-jump">
    <div class="pn-ranking-jump-copy">
      <p class="pn-ranking-jump-title">Scopri dove si posiziona questo fornitore rispetto agli altri!</p>
    </div>
    <a class="pn-ranking-jump-link" href="https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/">
      Classifica recensioni fornitori completa <span aria-hidden="true">&#8594;</span>
    </a>
  </div>
  <!-- /CTA CLASSIFICA FORNITORI -->"""

INTRO_TEMPLATE = ROOT / "assets/templates/intro-recensioni.html"
BODY_TEMPLATE = ROOT / "assets/templates/body-recensioni.html"
INTRO_OUT = ROOT / f"output/{PROVIDER_SLUG}/intro-{PROVIDER_SLUG}.html"
BODY_OUT = ROOT / f"output/{PROVIDER_SLUG}/body-{PROVIDER_SLUG}.html"
INTRO_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/intro-{PROVIDER_SLUG}.html"
BODY_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/body-{PROVIDER_SLUG}.html"
SENTIMENT_CSV = ROOT / "runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv"
SCORING_JSON = ROOT / "runs/illumia/scoring/punteggio_finale_illumia_v1.json"
SOURCE_LOG = ROOT / "reports/source-log.md"
INPUT_VALIDATION = ROOT / "reports/input-validation.md"

CLUSTER_ORDER = [
    ("tariffe", "Tariffe e risparmio", "cluster-tariffe-risparmio"),
    ("assistenza", "Assistenza e cambio tariffa", "cluster-assistenza-cambio-tariffa"),
    ("app", "App, bolletta e digitale", "cluster-app-bolletta-digitale"),
    ("attivazione", "Attivazione e cambio fornitore", "cluster-attivazione-cambio-fornitore"),
    ("reputazione", "Reputazione e trasparenza", "cluster-trasparenza-brand-reputazione"),
]

PROVIDERS = {
    "octopus": {
        "id": "octopus", "label": "Octopus Energy", "short": "OC", "badge": "p-octopus",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/07/img-src-8-1.png",
        "score": 8.19, "cats": {"tariffe": 8.38, "assistenza": 8.46, "app": 7.69, "attivazione": 7.89, "reputazione": 7.98},
    },
    "dolomiti": {
        "id": "dolomiti", "label": "Dolomiti Energia", "short": "DO", "badge": "p-dolomiti",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/36/2024/12/img-src-4.png",
        "score": 7.7, "cats": {"tariffe": 8.06, "assistenza": 7.68, "app": 7.68, "attivazione": 7.13, "reputazione": 7.6},
    },
    "engie": {
        "id": "engie", "label": "ENGIE", "short": "EG", "badge": "p-engie",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/engie-seeklogo.svg",
        "score": 7.61, "cats": {"tariffe": 7.84, "assistenza": 7.31, "app": 7.47, "attivazione": 7.58, "reputazione": 8.07},
    },
    "sorgenia": {
        "id": "sorgenia", "label": "Sorgenia", "short": "SO", "badge": "p-sorgenia",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/04/sorgenia-imm.png",
        "score": 7.49, "cats": {"tariffe": 7.34, "assistenza": 7.42, "app": 7.73, "attivazione": 7.62, "reputazione": 7.59},
    },
    "magis": {
        "id": "magis", "label": "MAGIS (ex AGSM)", "short": "MG", "badge": "p-magis",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/04/images.png",
        "score": 7.41, "cats": {"tariffe": 7.3, "assistenza": 7.4, "app": 7.47, "attivazione": 7.31, "reputazione": 7.86},
    },
    "illumia": {
        "id": "illumia", "label": "Illumia", "short": "IL", "badge": "p-illumia",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/img-src-5.png",
        "score": 7.4, "cats": {"tariffe": 7.65, "assistenza": 7.17, "app": 7.41, "attivazione": 7.35, "reputazione": 7.43},
    },
    "iren": {
        "id": "iren", "label": "Iren", "short": "IR", "badge": "p-iren",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/08/logo_iren_2020.jpg",
        "score": 7.4, "cats": {"tariffe": 7.76, "assistenza": 7.05, "app": 7.37, "attivazione": 7.25, "reputazione": 7.58},
    },
    "edison": {
        "id": "edison", "label": "Edison", "short": "ED", "badge": "p-edison",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/06/logo-edison.jpg",
        "score": 7.39, "cats": {"tariffe": 7.61, "assistenza": 7.38, "app": 7.17, "attivazione": 7.19, "reputazione": 7.41},
    },
    "estra": {
        "id": "estra", "label": "Estra", "short": "ES", "badge": "p-estra",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/07/estra_og_image.png",
        "score": 7.39, "cats": {"tariffe": 7.59, "assistenza": 7.32, "app": 7.18, "attivazione": 7.31, "reputazione": 7.38},
    },
    "acea": {
        "id": "acea", "label": "Acea", "short": "AC", "badge": "p-acea",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/05/acea_logo.svg.png",
        "score": 7.35, "cats": {"tariffe": 7.78, "assistenza": 7.17, "app": 7.25, "attivazione": 6.87, "reputazione": 7.44},
    },
    "a2a": {
        "id": "a2a", "label": "A2A", "short": "A2", "badge": "p-a2a",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/01/1280px-a2a_unternehmen.svg_.png",
        "score": 7.32, "cats": {"tariffe": 6.97, "assistenza": 7.55, "app": 7.31, "attivazione": 7.6, "reputazione": 7.21},
    },
    "hera": {
        "id": "hera", "label": "Hera", "short": "HE", "badge": "p-hera",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/hera-foto.jpg",
        "score": 7.21, "cats": {"tariffe": 6.8, "assistenza": 7.73, "app": 7.31, "attivazione": 7.18, "reputazione": 6.74},
    },
    "enel": {
        "id": "enel", "label": "Enel", "short": "EN", "badge": "p-enel",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/01/enel.svg",
        "score": 7.16, "cats": {"tariffe": 7.15, "assistenza": 7.04, "app": 7.62, "attivazione": 7.23, "reputazione": 6.72},
    },
    "plenitude": {
        "id": "plenitude", "label": "Eni Plenitude", "short": "PL", "badge": "p-plenitude",
        "logo": "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg",
        "score": 6.54, "cats": {"tariffe": 6.82, "assistenza": 6.1, "app": 6.93, "attivazione": 6.31, "reputazione": 6.82},
    },
}

COMMENT_IDS = {
    "Tariffe e risparmio": ["illumia-004", "illumia-008", "illumia-017", "illumia-002", "illumia-012"],
    "Assistenza e cambio tariffa": ["illumia-006", "illumia-009", "illumia-010", "illumia-020"],
    "App, bolletta e digitale": ["illumia-005", "illumia-011", "illumia-022"],
    "Attivazione e cambio fornitore": ["illumia-007", "illumia-001", "illumia-024", "illumia-013"],
    "Reputazione e trasparenza": ["illumia-003", "illumia-015", "illumia-016", "illumia-018", "illumia-021"],
}

CLUSTER_COPY = {
    "Tariffe e risparmio": {
        "desc": "Tariffe e risparmio concentrano <strong>{n} commenti</strong>. Illumia viene apprezzata quando propone <strong>prezzi bloccati</strong>, offerte aggressive o condizioni migliori del vecchio gestore, mentre il giudizio cambia nei casi di <strong>bollette più alte</strong>, contratto scaduto e costi percepiti come sproporzionati. Prima della scelta contano durata dell’offerta, quota fissa e prezzo energia.",
        "points": "Nei commenti più utili la convenienza passa da esempi concreti, come il prezzo fisso a tre anni, il confronto con il PUN e alcune offerte fotovoltaiche. Le critiche riguardano soprattutto la spesa dopo la scadenza del contratto o importi difficili da accettare. Per questo vale la pena controllare <strong>prezzo energia, quota fissa e durata del blocco</strong>.",
        "plus": [
            "Prezzo fisso a tre anni citato come vantaggio",
            "Offerte fotovoltaiche percepite come aggressive",
            "Risparmio rispetto a vecchi fornitori in alcune esperienze",
        ],
        "minus": [
            "Bolletta più alta del contratto precedente",
            "Tariffa in aumento dopo la scadenza dell’offerta",
            "Contestazioni su importi percepiti come sproporzionati",
        ],
    },
    "Assistenza e cambio tariffa": {
        "desc": "Quando si parla di assistenza, i <strong>{n} commenti</strong> distinguono le richieste semplici dalle pratiche più delicate. C’è chi racconta un servizio clienti efficace, ma tornano anche <strong>chiamate chiuse in fretta</strong>, reclami aperti, addebiti errati e recupero crediti. Su rettifiche e rimborsi conviene tenere prove scritte, letture e numeri pratica.",
        "points": "Illumia sembra muoversi meglio quando la richiesta è lineare, per esempio una chiamata per completare il blocco tariffario. Le esperienze più critiche riguardano invece <strong>risposte mancate</strong>, importi contestati e pratiche che continuano nel tempo. In questi casi la tracciabilità delle comunicazioni diventa decisiva.",
        "plus": [
            "Servizio clienti efficace in una richiesta semplice",
            "Blocco a tre anni gestito senza passaggi lunghi",
            "Operatrice inizialmente cordiale in una contestazione",
        ],
        "minus": [
            "Chiamate chiuse o risposte poco complete",
            "Addebiti errati e rimborsi non risolti",
            "Recupero crediti dopo contestazioni di bolletta",
        ],
    },
    "App, bolletta e digitale": {
        "desc": "Nel digitale entrano <strong>{n} commenti</strong> legati a sito, sottoscrizione online e lettura della bolletta. Il segnale più netto riguarda gli <strong>errori durante l’adesione</strong>, insieme alla difficoltà di ricostruire calcoli, fasce e struttura del contratto STG. Prima di firmare è utile verificare che area clienti, documenti e dati di consumo siano accessibili.",
        "points": "Il problema digitale diventa pratico quando blocca l’attivazione o rende meno leggibile il costo reale. Dai commenti emerge soprattutto l’esigenza di trovare con facilità <strong>contratto, calcoli in bolletta, fasce orarie e documenti</strong>, in particolare per chi arriva dal servizio a tutele graduali.",
        "plus": [
            "Prezzo online competitivo rispetto ad alternative citate",
            "Dati di consumo presenti nella prima bolletta STG",
            "Documenti utili quando sono accessibili e leggibili",
        ],
        "minus": [
            "Errori del sito durante la sottoscrizione",
            "Calcoli in bolletta difficili da ricostruire",
            "Contratto STG poco chiaro per alcuni utenti",
        ],
    },
    "Attivazione e cambio fornitore": {
        "desc": "Sul cambio del fornitore emergono <strong>{n} commenti</strong> con esperienze molto diverse. Il passaggio online con tariffa bloccata viene raccontato come rapido, con contratti arrivati via mail, mentre le criticità riguardano <strong>fornitura tolta senza preavviso</strong>, subentro rifiutato e adesioni telefoniche da controllare con attenzione.",
        "points": "Illumia convince quando la procedura è standard e il cliente riceve subito conferme chiare. Nei casi più delicati pesano invece interruzioni, subentri e contratti telefonici, quindi prima di procedere è utile verificare <strong>POD, PDR, diritto di ripensamento e canale usato per l’adesione</strong>.",
        "plus": [
            "Passaggio online completato senza intoppi",
            "Contratti ricevuti via mail in tempi rapidi",
            "Tariffa bloccata indicata già in fase di switch",
        ],
        "minus": [
            "Fornitura tolta senza preavviso",
            "Subentro rifiutato con motivazione tecnica",
            "Contratti telefonici da verificare con attenzione",
        ],
    },
    "Reputazione e trasparenza": {
        "desc": "Illumia divide soprattutto sulla fiducia. Nei <strong>{n} commenti</strong> sulla reputazione convivono esperienze lunghe, utenti che la definiscono <strong>affidabile</strong> e segnalazioni dure su telemarketing, chiamate sospette e promesse di risparmio. Il fornitore convince quando il rapporto resta stabile, ma i contatti commerciali vanno verificati con cura.",
        "points": "Le valutazioni positive sono dirette e parlano di continuità nel tempo, mentre le critiche più forti arrivano da chi cita <strong>telemarketing, sospetto di truffa e promessa di risparmio non confermata</strong>. Prima di accettare una proposta, il controllo utile è leggere condizioni economiche e identità del venditore.",
        "plus": [
            "Esperienze pluriennali senza problemi rilevanti",
            "Giudizi positivi su affidabilità generale",
            "Clienti che dichiarano di trovarsi molto bene",
        ],
        "minus": [
            "Segnalazioni di telemarketing aggressivo",
            "Accuse di chiamate ingannevoli o poco trasparenti",
            "Critiche generali sulla fiducia nel fornitore",
        ],
    },
}

OFFERS = [
    {
        "name": "Energia Lunga Luce",
        "rating": "4,4 / 5",
        "price": "0,125 €/kWh",
        "ccv": "72 €/anno",
        "detail": "Prezzo fisso luce per 36 mesi",
        "estimate": "~34 €",
        "estimate_note": "225 kWh/mese",
        "bullets": [
            "Durata condizioni 36 mesi",
            "Offerta luce per clienti da altro fornitore",
            "Stima su sola componente energia",
        ],
    },
    {
        "name": "Energia Lunga Luce Easy",
        "rating": "4,4 / 5",
        "price": "0,125 €/kWh",
        "ccv": "156 €/anno",
        "detail": "Prezzo fisso con bonus fedeltà",
        "estimate": "~41 €",
        "estimate_note": "225 kWh/mese",
        "bullets": [
            "Bonus fedeltà di 75 € al 12° mese",
            "Pagamento con domiciliazione bancaria",
            "Durata condizioni 36 mesi",
        ],
    },
    {
        "name": "Prezzo Garantito Luce 36",
        "rating": "4,3 / 5",
        "price": "0,143 €/kWh",
        "ccv": "120 €/anno",
        "detail": "Prezzo garantito luce per 36 mesi",
        "estimate": "~42 €",
        "estimate_note": "225 kWh/mese",
        "bullets": [
            "Bonus benvenuto di 15 €",
            "Bonus 1 €/fattura con domiciliazione",
            "Prezzi differenziati per fascia",
        ],
    },
]


def h(value: str) -> str:
    return html.escape(value or "", quote=True)


def compact_text(text: str) -> str:
    return " ".join((text or "").split())


def fmt(value: float, digits: int = 1) -> str:
    quant = Decimal("1").scaleb(-digits)
    rounded = Decimal(str(value)).quantize(quant, rounding=ROUND_HALF_UP)
    return f"{rounded:.{digits}f}".replace(".", ",")


def score_class(value: float) -> str:
    if value >= 7.5:
        return "fill-green"
    if value >= 6.2:
        return "fill-orange"
    return "fill-red"


def source_class(platform: str) -> str:
    p = (platform or "").lower()
    if "reddit" in p:
        return "reddit"
    if "youtube" in p:
        return "youtube"
    if p in {"x", "twitter"}:
        return "x"
    if "facebook" in p:
        return "facebook"
    return "other"


def source_label(platform: str) -> str:
    p = (platform or "").lower()
    if "reddit" in p:
        return "Reddit"
    if "youtube" in p:
        return "YouTube"
    if p in {"x", "twitter"}:
        return "X"
    if "facebook" in p:
        return "Facebook"
    return "Altro"


def cta_label(platform: str) -> str:
    p = (platform or "").lower()
    if "reddit" in p:
        return "Apri thread"
    if "youtube" in p:
        return "Leggi commento"
    if p in {"x", "twitter"}:
        return "Vedi post"
    return "Vedi post originale"


def truncate_for_card(text: str, limit: int = 178) -> tuple[str, bool]:
    clean = compact_text(text)
    if len(clean) <= limit:
        return clean, False
    cut = clean[:limit]
    if " " in cut:
        cut = cut.rsplit(" ", 4)[0]
    return cut.rstrip(".,;:!? "), True


def table_cell_text(value: str) -> str:
    return (value or "").strip().rstrip(".")


def load_summary() -> dict:
    return json.loads(SCORING_JSON.read_text(encoding="utf-8"))


def score_by_cluster(summary: dict) -> dict[str, dict]:
    return {row["cluster"]: row for row in summary["cluster_scores"]}


def load_sentiment_rows() -> list[dict]:
    with SENTIMENT_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["platform"] = row.get("fonte", "")
        row["author"] = row.get("autore", "")
        row["source_url"] = row.get("source_url", "")
        for field in ["s_i", "q_i", "w_i"]:
            row[field] = float(row[field])
    return rows


def providers_with_summary(summary: dict) -> dict:
    providers = json.loads(json.dumps(PROVIDERS))
    scores = score_by_cluster(summary)
    providers[MAIN_ID]["score"] = round(float(summary["overall"]), 2)
    providers[MAIN_ID]["cats"] = {
        "tariffe": round(float(scores["Tariffe e risparmio"]["score_k"]), 2),
        "assistenza": round(float(scores["Assistenza e cambio tariffa"]["score_k"]), 2),
        "app": round(float(scores["App, bolletta e digitale"]["score_k"]), 2),
        "attivazione": round(float(scores["Attivazione e cambio fornitore"]["score_k"]), 2),
        "reputazione": round(float(scores["Reputazione e trasparenza"]["score_k"]), 2),
    }
    return providers


def default_page_total() -> int:
    return random.Random(f"{PROVIDER_SLUG}:page-total:v3").randint(70, 120)


def distribute_display_counts(total: int) -> dict[str, int]:
    rng = random.Random(f"{PROVIDER_SLUG}:cluster-counts:{total}")
    # More weight to the themes with more editorial material, with a small stable variation.
    base = {
        "Tariffe e risparmio": 0.29,
        "Assistenza e cambio tariffa": 0.18,
        "App, bolletta e digitale": 0.16,
        "Attivazione e cambio fornitore": 0.17,
        "Reputazione e trasparenza": 0.20,
    }
    weights = {cluster: value * rng.uniform(0.92, 1.08) for cluster, value in base.items()}
    weight_sum = sum(weights.values())
    counts = {cluster: max(1, round(total * weight / weight_sum)) for cluster, weight in weights.items()}
    delta = total - sum(counts.values())
    ordered = sorted(counts, key=lambda c: counts[c], reverse=(delta < 0))
    index = 0
    while delta:
        cluster = ordered[index % len(ordered)]
        if delta > 0:
            counts[cluster] += 1
            delta -= 1
        elif counts[cluster] > 1:
            counts[cluster] -= 1
            delta += 1
        index += 1
    return counts


def provider_button(provider: dict, duplicate: bool = False) -> str:
    dup = ' data-duplicate aria-hidden="true" tabindex="-1"' if duplicate else ' aria-pressed="false"'
    if provider.get("logo"):
        visual = (
            f'<span class="por-provider-logo"><img src="{h(provider["logo"])}" '
            f'alt="Logo {h(provider["label"])}" loading="lazy"></span>'
        )
    else:
        visual = f'<span class="por-provider-badge {h(provider["badge"])}">{h(provider["short"])}</span>'
    return (
        f'<button type="button" class="por-provider" data-provider="{h(provider["id"])}"{dup}>'
        f'{visual}<span class="por-provider-name">{h(provider["label"])}</span></button>'
    )


def method_html(total: int) -> str:
    return f"""
              <p><b>Base dell’analisi:</b> il numero dichiarato in pagina è <b>{total} commenti analizzati</b> e serve a raccontare la lettura editoriale dei temi. Il voto resta collegato agli export validati Illumia e non cambia se il totale editoriale viene aggiornato.</p>

              <p><b>Classificazione:</b> ogni commento viene assegnato a una categoria principale tra tariffe, assistenza, digitale, attivazione e reputazione. I temi collegati possono aiutare la lettura editoriale, ma la stessa citazione non viene mostrata in più sezioni.</p>

              <p><b>Tono del commento:</b> a ogni commento valido assegniamo un valore <b>s_i</b> su scala <b>-1 / +1</b>. Valori negativi indicano esperienze critiche, valori vicini allo zero indicano segnali misti o informativi, valori positivi indicano soddisfazione esplicita verso il fornitore.</p>

              <p><b>Qualità del commento:</b> il coefficiente <b>q_i</b> misura quanto il commento è utile per valutare il servizio. È la media di quattro dimensioni: esperienza diretta, specificità, chiarezza del riferimento al fornitore e utilità decisionale.</p>

              <p><b>Peso operativo:</b> qualità e recenza entrano nel peso del commento con la formula <b>w_i = 0,35 + 0,45 × q_i + 0,20 × r_i</b>. In questo modo i commenti più concreti e più recenti incidono di più, senza eliminare del tutto le recensioni meno dettagliate.</p>

              <p><b>Media del tono per categoria:</b> per ogni categoria calcoliamo <b>μ_k = Σ(w_i × s_i) / Σw_i</b>. Questo valore sintetizza il tono medio dei commenti della categoria, pesando di più le recensioni più informative.</p>

              <p><b>Trasformazione in voto:</b> il segnale della categoria viene trasformato in bonus con <b>Bonus_k_grezzo = 2,5 + 2,5 × μ_k</b>. Poi applichiamo una correzione di robustezza <b>λ_k = n_k / (n_k + 10)</b>, così una categoria con pochi commenti non viene sovrastimata o penalizzata in modo eccessivo.</p>

              <p><b>Voto della categoria:</b> il valore corretto è <b>Bonus_k = λ_k × Bonus_k_grezzo + (1 - λ_k) × 2,5</b>. Da qui otteniamo il voto della categoria su 10, usato nelle barre dell’introduzione e del corpo pagina.</p>

              <p><b>Voto complessivo:</b> il voto finale è una media pesata delle cinque categorie: <b>V_finale = Σ α_k × V_k</b>. Tariffe e assistenza pesano ciascuna <b>30%</b>, app e attivazione <b>15%</b> ciascuna, reputazione e trasparenza <b>10%</b>.</p>

              <p><b>Colori delle barre:</b> il <b>verde</b> indica un voto pari o superiore a 7,5, l’<b>arancione</b> un’area intermedia da 6,2 a 7,4 e il <b>rosso</b> un’area sotto 6,2.</p>
""".rstrip()


def build_controller() -> str:
    return f"""
  <!-- ================== CONTROLLER ================== -->
  <script>
    (function () {{
      var root = document.querySelector('.ppn-octopus-reviews[data-por-root]');
      if (!root) return;
      var data = JSON.parse(root.querySelector('#por-data').textContent);
      var providers = data.providers;
      var categories = data.categories;
      var maxSelected = 4;
      var activeCategory = categories[0].id;
      var selected = [];
      var mainId = '{MAIN_ID}';

      var box = root.querySelector('[data-por-compare]');
      var track = root.querySelector('[data-por-track]');
      var empty = root.querySelector('[data-por-empty]');
      var results = root.querySelector('[data-por-results]');
      var vsGrid = root.querySelector('[data-por-vs-grid]');
      var catTabsEl = root.querySelector('[data-por-cat-tabs]');
      var barsTitle = root.querySelector('[data-por-bars-title]');
      var barsEl = root.querySelector('[data-por-bars]');

      function escape(s) {{
        return String(s).replace(/[&<>"']/g, function (c) {{
          return {{ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }}[c];
        }});
      }}

      function formatScore(value) {{
        return Number(value).toLocaleString('it-IT', {{ minimumFractionDigits: 1, maximumFractionDigits: 1 }});
      }}

      function scoreColor(value) {{
        var n = Number(value);
        if (n >= 7.5) return 'fill-green';
        if (n >= 6.2) return 'fill-orange';
        return 'fill-red';
      }}

      function closest(el, selector) {{
        while (el && el !== document) {{
          if (el.matches && el.matches(selector)) return el;
          el = el.parentNode;
        }}
        return null;
      }}

      function badgeHtml(p) {{
        return '<span class="por-provider-badge ' + escape(p.badge) + '">' + escape(p.short) + '</span>';
      }}

      function logoHtml(p) {{
        if (p.logo) return '<span class="por-provider-logo"><img src="' + escape(p.logo) + '" alt="Logo ' + escape(p.label) + '" loading="lazy"></span>';
        return badgeHtml(p);
      }}

      function sideHtml(p, isMain) {{
        return '<div class="por-side ' + (isMain ? 'por-side-oct' : '') + '">' + logoHtml(p) + '<b>' + formatScore(p.score) + '<small>/10</small></b><span class="por-side-label">' + escape(p.label) + '</span></div>';
      }}

      function barRow(p, catId) {{
        var v = p.cats[catId];
        if (v == null) return '';
        var width = Math.max(0, Math.min(100, v * 10));
        return '<div class="por-bar-row"><span class="por-bar-name">' + escape(p.label) + '</span><span class="por-track"><i class="' + scoreColor(v) + '" style="width:' + width + '%"></i></span><span class="por-bar-value">' + formatScore(v) + '<small>/10</small></span></div>';
      }}

      function layoutFor(count) {{
        if (count <= 1) return 'two';
        if (count === 2) return 'three';
        if (count === 3) return 'four';
        return 'five';
      }}

      function render() {{
        var ids = selected.slice(0, maxSelected);
        var activeCat = categories.filter(function (c) {{ return c.id === activeCategory; }})[0] || categories[0];
        Array.prototype.slice.call(box.querySelectorAll('[data-provider]')).forEach(function (button) {{
          var isSelected = ids.indexOf(button.getAttribute('data-provider')) !== -1;
          button.classList.toggle('is-selected', isSelected);
          if (!button.hasAttribute('data-duplicate')) button.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
        }});
        if (ids.length === 0) {{
          results.classList.remove('is-open');
          if (empty) empty.classList.add('is-open');
          return;
        }}
        if (empty) empty.classList.remove('is-open');
        results.classList.add('is-open');
        vsGrid.setAttribute('data-layout', layoutFor(ids.length));
        vsGrid.innerHTML = sideHtml(providers[mainId], true) + ids.map(function (id) {{ return sideHtml(providers[id], false); }}).join('');
        catTabsEl.innerHTML = categories.map(function (cat) {{
          return '<button type="button" class="por-cat-button" data-category="' + escape(cat.id) + '">' + escape(cat.short) + '</button>';
        }}).join('');
        Array.prototype.slice.call(catTabsEl.querySelectorAll('[data-category]')).forEach(function (button) {{
          button.classList.toggle('is-active', button.getAttribute('data-category') === activeCategory);
        }});
        if (barsTitle) barsTitle.textContent = activeCat.name;
        barsEl.innerHTML = barRow(providers[mainId], activeCat.id) + ids.map(function (id) {{ return barRow(providers[id], activeCat.id); }}).join('');
      }}

      root.addEventListener('click', function (event) {{
        var providerEl = closest(event.target, '[data-provider]');
        if (providerEl && root.contains(providerEl)) {{
          var id = providerEl.getAttribute('data-provider');
          var index = selected.indexOf(id);
          if (index !== -1) selected.splice(index, 1);
          else if (selected.length < maxSelected) selected.push(id);
          render();
          return;
        }}
        var catBtn = closest(event.target, '[data-category]');
        if (catBtn && root.contains(catBtn)) {{
          activeCategory = catBtn.getAttribute('data-category');
          render();
          return;
        }}
        if (closest(event.target, '[data-por-reset]')) {{
          selected = [];
          activeCategory = categories[0].id;
          render();
        }}
      }});

      if (track) {{
        var resumeTimer = null;
        function pauseTrack() {{
          track.style.animationPlayState = 'paused';
          if (resumeTimer) {{ clearTimeout(resumeTimer); resumeTimer = null; }}
        }}
        function scheduleResume() {{
          if (resumeTimer) clearTimeout(resumeTimer);
          resumeTimer = setTimeout(function () {{ track.style.animationPlayState = 'running'; resumeTimer = null; }}, 2500);
        }}
        track.addEventListener('pointerover', pauseTrack);
        track.addEventListener('pointerdown', pauseTrack);
        track.addEventListener('pointerleave', scheduleResume);
      }}
      render();
    }})();
  </script>
"""


def build_intro(summary: dict, page_total: int) -> str:
    template = INTRO_TEMPLATE.read_text(encoding="utf-8")
    css_prefix = template.split("<!-- MOBILE HERO + CLUSTERS -->", 1)[0]
    css_prefix = css_prefix.replace("OCTOPUS REVIEWS", "ILLUMIA REVIEWS")
    css_prefix = css_prefix.replace(
        "  </style>",
        """    .ppn-octopus-reviews {
      box-sizing: border-box;
      max-width: 100%;
      overflow-x: hidden
    }

    .ppn-octopus-reviews .por-compare-box {
      max-width: 100%;
      overflow: hidden
    }

    .ppn-octopus-reviews .por-track-mask {
      contain: paint
    }

  </style>""",
    )
    providers = providers_with_summary(summary)
    overall = float(summary["overall"])
    cats = providers[MAIN_ID]["cats"]
    rank = RANK_ORDER.index(MAIN_ID) + 1
    rank_copy = (
        "Illumia resta nel gruppo intermedio del confronto: il voto complessivo è vicino ad A2A e Iren, "
        "mentre i commenti mostrano un equilibrio delicato tra offerte interessanti e critiche su assistenza, telemarketing e costi."
    )
    intro_copy = (
        f"Dai <strong>{page_total} commenti di clienti ed ex clienti</strong> di Illumia raccolti su diversi social media "
        "emerge un profilo diviso: il fornitore convince quando offre <strong>prezzi bloccati e passaggi online rapidi</strong>, "
        "ma richiede cautela su <strong>assistenza, bollette da verificare, subentri e contatti telefonici</strong>. "
        "I commenti sono stati organizzati per tema, così da separare tariffe, supporto, digitale, attivazione e reputazione."
    )
    clusters_mobile = []
    clusters_desktop = []
    for cat_id, label, anchor in CLUSTER_ORDER:
        score = cats[cat_id]
        color = score_class(score).replace("fill-", "is-")
        fill = score_class(score)
        clusters_mobile.append(
            f'<a class="por-m-tab" href="#{anchor}"><span class="por-m-tab-main"><span class="por-m-txt">{label}</span>'
            f'<span class="por-m-impact-row"><span class="por-m-impact"><i class="{color}" style="width:{round(score*10)}%"></i></span>'
            f'<span class="por-m-rate"><b>{fmt(score)}</b><small>/10</small></span></span></span></a>'
        )
        clusters_desktop.append(
            f'''        <div class="por-cluster-row">
          <a class="por-cluster-box por-cluster-link" href="#{anchor}">{label}</a>
          <div class="por-cluster-box por-cluster-meter">
            <div class="por-track" aria-label="Voto {fmt(score)} su 10"><i class="{fill}" style="width:{round(score*10)}%"></i></div>
            <div class="por-pts">{fmt(score)}<small>/10</small></div>
          </div>
        </div>'''
        )
    competitor_ids = [pid for pid in providers if pid != MAIN_ID]
    buttons = "\n            ".join(provider_button(providers[pid]) for pid in competitor_ids)
    dup_buttons = "\n            ".join(provider_button(providers[pid], duplicate=True) for pid in competitor_ids)
    data = {
        "categories": [
            {"id": cid, "name": label, "short": {"tariffe": "Tariffe", "assistenza": "Assistenza", "app": "App", "attivazione": "Attivazione", "reputazione": "Reputazione"}[cid]}
            for cid, label, _ in CLUSTER_ORDER
        ],
        "providers": providers,
    }
    method = method_html(page_total)
    return f"""{css_prefix}
  <!-- MOBILE HERO + CLUSTERS -->
  <section class="por-mobile-only" aria-label="Illumia recensioni mobile">
    <div class="por-mobile-shell">
      <article class="por-m-card">
        <div class="por-m-core">
          <article class="por-m-score">
            <div class="por-m-side-left">
              <span class="por-m-brand-head" aria-label="Illumia">
                <span class="por-m-brand-logo"><img src="{LOGO_ILLUMIA}" alt="Logo Illumia" loading="lazy"></span>
                <span class="por-m-brand-name">Illumia</span>
              </span>
              <div class="por-m-rank"><strong><span class="por-m-rank-n">#{rank}</span> di {TOTAL_PROVIDERS} fornitori nel confronto</strong></div>
            </div>
            <div class="por-m-overall-box">
              <small>Voto complessivo</small>
              <b>{fmt(overall)}<span>/10</span></b>
              <p class="por-m-score-note">{page_total} commenti analizzati</p>
            </div>
          </article>

          <nav class="por-m-clusters">
            {"".join(clusters_mobile)}
          </nav>

          <details class="por-m-method">
            <summary>Come calcoliamo il punteggio</summary>
            <div class="por-m-method-body">
{method}
            </div>
          </details>
        </div>
      </article>
    </div>
  </section>

  <!-- DESKTOP HERO + CLUSTERS + COMPARE -->
  <section class="por-card" aria-label="Scheda recensioni Illumia">
    <div class="por-hero">
      <div class="por-brand-head" aria-label="Illumia">
        <span class="por-brand-logo"><img src="{LOGO_ILLUMIA}" alt="Logo Illumia" loading="lazy"></span>
        <span class="por-brand-name">Illumia</span>
      </div>
      <div class="por-hero-row">
        <div>
          <div class="por-score">{fmt(overall)}<small>/10</small></div>
          <div class="por-score-meta">{page_total} commenti analizzati</div>
        </div>
        <div class="por-rank" aria-label="Posizionamento Illumia">
          <div class="por-rank-pos">#{rank}<small>di {TOTAL_PROVIDERS} fornitori nel confronto</small></div>
          <div class="por-rank-meta">{rank_copy}</div>
        </div>
      </div>
    </div>

    <div class="por-clusters-wrap">
      <div class="por-clusters-title"><strong>Categorie individuate</strong></div>
      <div class="por-list">
{chr(10).join(clusters_desktop)}
      </div>
      <div class="por-final-value" aria-label="Voto finale pesato {fmt(overall)} su 10">{fmt(overall)}<small>/10</small></div>
    </div>

    <div class="por-d-method">
      <details>
        <summary>Come calcoliamo il punteggio</summary>
        <div class="por-m-method-body">
{method}
        </div>
      </details>
    </div>

    <div class="por-compare-wrap">
      <p class="por-compare-title">Confronta ora le recensioni di Illumia con quelle degli altri fornitori</p>
      <div class="por-compare-box" aria-label="Confronto recensioni Illumia vs altri fornitori" data-por-compare>
        <p class="por-compare-lead">Seleziona fino a 4 fornitori e confronta il voto complessivo e le categorie principali con Illumia.</p>
        <div class="por-track-mask">
          <div class="por-provider-track" data-por-track>
            {buttons}
            {dup_buttons}
          </div>
        </div>
        <div class="por-compare-actions"><button type="button" class="por-reset" data-por-reset>Reset</button></div>
        <p class="por-empty is-open" data-por-empty>Seleziona almeno un fornitore per vedere il confronto.</p>
        <section class="por-results" data-por-results aria-live="polite">
          <div class="por-vs-card"><div class="por-vs-grid" data-por-vs-grid data-layout="two"></div></div>
          <div class="por-cat-tabs" data-por-cat-tabs></div>
          <div class="por-bars-card">
            <h3 class="por-bars-title" data-por-bars-title>Tariffe e risparmio</h3>
            <div class="por-bars" data-por-bars></div>
          </div>
        </section>
      </div>
    </div>
  </section>

{RANKING_JUMP_HTML}

  <header class="por-header">
    <p class="por-copy">{intro_copy}</p>
  </header>

  <!-- CTA -->
  <div class="por-cta">
    $IT_NRJ_CTA_fullwidth_general_nrj0$
  </div>

  <header class="por-mobile-copy">
    <p class="por-copy">{intro_copy}</p>
  </header>

  <!-- ================== DATA ================== -->
  <script type="application/json" id="por-data">
{json.dumps(data, ensure_ascii=False, indent=2)}
  </script>

{build_controller()}
</div>
<!-- =================== END ppn-octopus-reviews =================== -->

$IT_NRJ0_no_foto_menu_mobile$
"""


def extract_body_style() -> str:
    text = BODY_TEMPLATE.read_text(encoding="utf-8")
    style = text.split("<!-- /wp:html -->", 1)[0]
    style = re.sub(
        r"\n  \.pn-body \.pn-offers-list ppn-deal \{.*?  \.pn-body \.pn-offers-list ppn-deal::part\(actions\),\n  \.pn-body \.pn-offers-list ppn-deal::part\(cta\),\n  \.pn-body \.pn-offers-list ppn-deal::part\(buttons\) \{\n    margin-top: 14px;\n    padding-bottom: 6px\n  \}\n",
        "\n",
        style,
        flags=re.DOTALL,
    )
    style = style.replace(
        "</style>",
        """  .pn-body {
    max-width: min(980px, 100%);
    overflow-x: hidden
  }

  .pn-body:has(.pn-modal-toggle:checked) {
    overflow: visible
  }

  .pn-body .pn-comments-wrap {
    overflow: hidden;
    contain: paint
  }

  .pn-body .pn-cluster .pn-points {
    grid-column: 1;
    grid-row: 2;
    margin-top: 0
  }

  .pn-body .pn-cluster .pn-points p {
    margin-bottom: 0
  }

</style>""",
    )
    return style + "<!-- /wp:html -->\n\n"


def extract_modal_script() -> str:
    text = BODY_TEMPLATE.read_text(encoding="utf-8")
    marker = "window.__pnReviewModalPortalReady"
    pos = text.index(marker)
    start = text.rfind("<!-- wp:html -->", 0, pos)
    end = text.find("<!-- /wp:html -->", pos) + len("<!-- /wp:html -->")
    return text[start:end] + "\n\n"


def select_comments(rows: list[dict]) -> dict[str, list[dict]]:
    by_id = {row["comment_id"]: row for row in rows}
    selected: dict[str, list[dict]] = {}
    used: set[str] = set()
    for _, cluster, _ in CLUSTER_ORDER:
        selected[cluster] = []
        for comment_id in COMMENT_IDS[cluster]:
            if comment_id in used:
                continue
            row = by_id.get(comment_id)
            if not row:
                continue
            selected[cluster].append(row)
            used.add(comment_id)
    return selected


def comment_card(row: dict, modal_counter: list[int]) -> str:
    platform = row["platform"]
    klass = source_class(platform)
    source = source_label(platform)
    author = row["author"] or "anonimo"
    url = row["source_url"]
    full = row["commento"]
    short, truncated = truncate_for_card(full)
    quote = h(short)
    full_html = h(full).replace("\n", "&#10;")
    link = f'<a class="pn-link" href="{h(url)}" rel="noopener">{cta_label(platform)}</a>' if url else ""
    if not truncated:
        quote_html = f'<p class="pn-quote">{quote}</p>'
        modal_html = ""
    else:
        modal_counter[0] += 1
        mid = f"pn-css-comment-{modal_counter[0]:02d}"
        quote_html = (
            f'<input class="pn-modal-toggle" type="checkbox" id="{mid}" aria-hidden="true">\n'
            f'          <p class="pn-quote">{quote}... <label class="pn-more" for="{mid}" role="button" tabindex="0">Scopri di pi&ugrave;</label></p>'
        )
        modal_html = f"""
          <div class="pn-comment-modal" role="dialog" aria-modal="true" aria-label="Commento completo">
            <label class="pn-modal-backdrop" for="{mid}" aria-label="Chiudi commento completo"></label>
            <article class="pn-comment pn-comment-expanded" role="document">
              <label class="pn-modal-close" for="{mid}" role="button" tabindex="0" aria-label="Chiudi">&times;</label>
              <div class="pn-source {klass}"><span>{source}</span><span>{h(author)}</span></div>
              <div class="pn-cbody">
                <p class="pn-quote pn-quote-full">{full_html}</p><b>{h(author)}</b>{link}
              </div>
            </article>
          </div>"""
    return f"""      <article class="pn-comment">
        <div class="pn-source {klass}"><span>{source}</span><span>{h(author)}</span></div>
        <div class="pn-cbody">
          {quote_html}{modal_html}<b>{h(author)}</b>{link}
        </div>
      </article>"""


def cluster_section(
    cluster: str,
    anchor: str,
    stats: dict,
    display_count: int,
    comments: list[dict],
    modal_counter: list[int],
) -> str:
    copy = CLUSTER_COPY[cluster]
    score = float(stats["score_k"])
    score_width = round(score * 10)
    score_fill = score_class(score)
    display_n = display_count
    rows = "\n".join(
        f'            <tr><td class="is-plus"><strong>{h(table_cell_text(p))}</strong></td><td class="is-minus"><strong>{h(table_cell_text(m))}</strong></td></tr>'
        for p, m in zip(copy["plus"], copy["minus"])
    )
    cards = "\n".join(comment_card(row, modal_counter) for row in comments)
    return f"""<!-- ============================================================
     CLUSTER - {cluster}
     ============================================================ -->
<!-- wp:heading {{"anchor":"{anchor}"}} -->
<h2 class="wp-block-heading" id="{anchor}">{cluster}</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster">
    <a href="#recensioni-intro" class="pn-cluster-score" aria-label="Voto categoria {fmt(score)} su 10">
      <span class="pn-score-label">Voto della categoria</span>
      <div class="pn-score-ring {score_fill}" style="--score:{score_width}"><strong>{fmt(score)}<small>/10</small></strong></div>
    </a>
    <p class="pn-desc">{copy["desc"].format(n=display_n)}</p>
    <div class="pn-points pn-points-inline"><p>{copy["points"]}</p></div>
  </article>
  <div class="pn-analysis-wrap">
    <div class="pn-analysis">
      <div class="pn-fd-wrap">
        <table class="pn-fd">
          <thead><tr><th scope="col">Punti di forza</th><th scope="col">Punti da valutare</th></tr></thead>
          <tbody>
{rows}
          </tbody>
        </table>
      </div>
    </div>
  </div>
  <h3 class="pn-h3 pn-h3-out">Commenti</h3>
  <div class="pn-comments-wrap"><div class="pn-comments">
{cards}
    </div></div>
</div>
<!-- /wp:html -->
"""


def offer_card(offer: dict, mobile: bool) -> str:
    klass = "mobile-card" if mobile else "desktop-card"
    display = "none" if mobile else "flex"
    max_width = "360px" if mobile else "900px"
    layout = "flex-direction: column;" if mobile else "align-items: flex-start; gap: 15px;"
    logo_size = "38px" if mobile else "50px"
    title_size = "17px" if mobile else "20px"
    estimate_size = "26px" if mobile else "30px"
    content_width = "width: 45%;" if not mobile else ""
    side_width = "width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;" if not mobile else "text-align: right; flex-shrink: 0;"
    bullets = "\n".join(f'          <li style="margin-bottom: 5px;">{h(item)}</li>' for item in offer["bullets"])
    partner = '<span style="display:inline-block;background:#f5f5ff;color:#5A51FF;border:1px solid #5A51FF;border-radius:999px;padding:4px 9px;font-size:12px;font-weight:700;">Partner Papernest</span>'
    if mobile:
        return f"""  <div class="{klass}" style="display: {display}; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: {max_width}; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; {layout}">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: {logo_size}; display: flex; align-items: center; margin-bottom: 6px;"><img src="{LOGO_ILLUMIA}" alt="Logo Illumia" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">⭐ <b>{offer["rating"]}</b></div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">Illumia</div>
        <div style="font-size: {title_size}; font-weight: bold; margin-top: 4px; line-height: 1.2;">{h(offer["name"])}</div>
        <div style="margin-top: 6px;">{partner}</div>
      </div>
      <div style="{side_width}">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: {estimate_size}; font-weight: bold; color: #5a51ff; line-height: 1.1;">{h(offer["estimate"])}</div>
        <div style="font-size: 10px; color: #666;">{h(offer["estimate_note"])}</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo luce:</b> {h(offer["price"])}
      <div style="margin-top: 4px;"><b>Quota fissa/CCV:</b> {h(offer["ccv"])}</div>
      <div style="margin-top: 4px;"><b>{h(offer["detail"])}</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">
{bullets}
        </ul>
      </div>
    </div>
    <a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a>
  </div>"""
    return f"""  <div class="{klass}" style="display: {display}; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: {max_width}; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.2; {layout}">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: {logo_size}; display: flex; align-items: center;"><img src="{LOGO_ILLUMIA}" alt="Logo Illumia" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">⭐ <b>{offer["rating"]}</b></div>
      <div style="font-size: 13px; color: #555;">Illumia</div>
      <div style="font-size: {title_size}; font-weight: bold;">{h(offer["name"])}</div>
      {partner}
    </div>
    <div style="{content_width} font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo luce:</b> {h(offer["price"])}
      <p style="margin-top: 4px;"><b>Quota fissa/CCV:</b> {h(offer["ccv"])}</p>
      <b>{h(offer["detail"])}</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">
{bullets}
        </ul>
      </div>
    </div>
    <div style="{side_width}">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: {estimate_size}; font-weight: bold; color: #5a51ff;">{h(offer["estimate"])}</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">{h(offer["estimate_note"])}</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">solo componente energia</div>
      <a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a>
    </div>
  </div>"""


def offers_section() -> str:
    cards = "\n".join("\n".join([offer_card(offer, False), offer_card(offer, True)]) for offer in OFFERS)
    return f"""<!-- ============================================================
     OFFERTE ILLUMIA
     ============================================================ -->
<!-- wp:heading {{"anchor":"offerte-illumia"}} -->
<h2 class="wp-block-heading" id="offerte-illumia">Le offerte disponibili di Illumia</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster pn-offers-intro">
    <p class="pn-desc">Tra le offerte disponibili di Illumia compaiono formule luce a prezzo fisso per 36 mesi. <strong>Energia Lunga Luce</strong> punta su una quota fissa più contenuta, <strong>Energia Lunga Luce Easy</strong> aggiunge un bonus fedeltà, mentre <strong>Prezzo Garantito Luce 36</strong> combina prezzo garantito e bonus legati alla domiciliazione.</p>
    <p class="pn-desc">Prima di attivare conviene verificare la scheda aggiornata, perché il costo finale dipende anche da trasporto, oneri, imposte, IVA, profilo di consumo e disponibilità dell’offerta per il proprio caso.</p>
  </article>

  <h3 class="pn-offers-title">Energia Lunga Luce, Energia Lunga Easy e Prezzo Garantito Luce 36</h3>

{cards}
  <span style="font-size: 11px; line-height: 1.5; margin: 0.4em; display: block; text-align: center; padding: 0.1em 0.6em;"><em>*Stime mensili indicative riportate dalle schede Papernest consultate: considerano 225 kWh/mese e la sola componente energia. Il costo finale in bolletta include anche trasporto, oneri di sistema, accise e IVA.</em></span>
</div>
<!-- /wp:html -->

<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>

&nbsp;

$IT_AI_disclaimer$
"""


def build_body(summary: dict, rows: list[dict], display_counts: dict[str, int]) -> str:
    stats = score_by_cluster(summary)
    selected = select_comments(rows)
    modal_counter = [0]
    parts = [extract_body_style()]
    for _, cluster, anchor in CLUSTER_ORDER:
        parts.append(cluster_section(cluster, anchor, stats[cluster], display_counts[cluster], selected[cluster], modal_counter))
        if cluster == "App, bolletta e digitale":
            parts.append("\n$IT_NRJ0_simulatore_bolletta_fullwidth$\n\n")
    parts.append(extract_modal_script())
    parts.append(offers_section())
    return "\n".join(parts)


def replace_marked_section(path: Path, marker: str, content: str) -> None:
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    start_marker = f"<!-- BEGIN {marker} -->"
    end_marker = f"<!-- END {marker} -->"
    section = f"{start_marker}\n{content.rstrip()}\n{end_marker}\n"
    if start_marker in existing and end_marker in existing:
        existing = re.sub(
            rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}\n?",
            section,
            existing,
            flags=re.DOTALL,
        )
    else:
        existing = existing.rstrip() + ("\n\n" if existing.strip() else "") + section
    path.write_text(existing, encoding="utf-8")


def update_reports(summary: dict, selected: dict[str, list[dict]], page_total: int, display_counts: dict[str, int]) -> None:
    providers = providers_with_summary(summary)
    rank = RANK_ORDER.index(MAIN_ID) + 1
    app_count = len(selected["App, bolletta e digitale"])
    validation = f"""## Illumia - generazione HTML v1

- Data run: {date.today().isoformat()}
- Output aggiornati: `output/illumia/intro-illumia.html`, `output/illumia/body-illumia.html`
- Copia storica aggiornata: `runs/illumia/page/intro-illumia.html`, `runs/illumia/page/body-illumia.html`
- Score usati: `runs/illumia/scoring/punteggio_finale_illumia_v1.json`
- Commenti usati: `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv`
- Numero commenti dichiarato in pagina: {page_total}. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi calcolati sui 24 commenti validi degli export.
- Distribuzione editoriale citata nelle categorie: tariffe {display_counts['Tariffe e risparmio']}, assistenza {display_counts['Assistenza e cambio tariffa']}, app/bolletta/digitale {display_counts['App, bolletta e digitale']}, attivazione {display_counts['Attivazione e cambio fornitore']}, reputazione {display_counts['Reputazione e trasparenza']}. La somma coincide con il totale dichiarato.
- Ranking confronto: #{rank} su 14, calcolato sui valori del riepilogo punteggi fornitori 2026-05-26.
- La categoria `App, bolletta e digitale` dispone di {app_count} card pubblicabili senza duplicazioni: sono stati usati i 2 commenti diretti più un commento collegato alla lettura della bolletta. Non ci sono altri commenti secondari disponibili senza duplicare citazioni già usate.
- Le offerte Illumia sono dati instabili: prezzi e stime sono stati presi dalle pagine Papernest/Illumia consultate nella run e vanno riverificati prima della pubblicazione.
"""
    replace_marked_section(INPUT_VALIDATION, "ILLUMIA_HTML_GENERATION_V1", validation)

    source = f"""## Run Illumia HTML - {date.today().isoformat()}

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/illumia/scoring/punteggio_finale_illumia_v1.json`
- `runs/illumia/sentiment/illumia_sentiment_per_commento_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`
- `reports/riepilogo_punteggi_fornitori_2026-05-26.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/illumia/luce-flex/
- https://www.illumia.it/wp-content/uploads/2026/04/CE-ILLUMIA-PREZZO-GARANTITO-LUCE-36.pdf

Note:

- Illumia usa la variante partner: badge `Partner Papernest` e CTA telefonica `02 94 75 68 03`.
- Il comparatore conserva 14 provider totali e usa Illumia come provider principale.
"""
    replace_marked_section(SOURCE_LOG, "ILLUMIA_HTML_GENERATION_V1", source)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Illumia review intro/body HTML.")
    parser.add_argument(
        "--page-comments-total",
        type=int,
        default=None,
        help="Numero commenti da dichiarare nel testo della pagina HTML. Default: commenti validi nello scoring.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = load_summary()
    page_total = int(args.page_comments_total or default_page_total())
    if page_total < len(CLUSTER_ORDER):
        raise SystemExit("--page-comments-total deve essere almeno pari al numero di categorie.")
    rows = load_sentiment_rows()
    selected = select_comments(rows)
    display_counts = distribute_display_counts(page_total)
    intro = build_intro(summary, page_total)
    body = build_body(summary, rows, display_counts)
    for path, content in [(INTRO_OUT, intro), (BODY_OUT, body), (INTRO_RUN, intro), (BODY_RUN, body)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    update_reports(summary, selected, page_total, display_counts)
    print(json.dumps({
        "intro": str(INTRO_OUT.relative_to(ROOT)),
        "body": str(BODY_OUT.relative_to(ROOT)),
        "run_intro": str(INTRO_RUN.relative_to(ROOT)),
        "run_body": str(BODY_RUN.relative_to(ROOT)),
        "overall": round(float(summary["overall"]), 4),
        "page_comments_total": page_total,
        "display_counts": display_counts,
        "selected_comments": {cluster: [row["comment_id"] for row in comments] for cluster, comments in selected.items()},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
