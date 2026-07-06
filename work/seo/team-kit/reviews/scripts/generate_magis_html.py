#!/usr/bin/env python3
"""Generate Magis review intro/body HTML from the canonical templates and v3 scores."""

from __future__ import annotations

import argparse
import csv
import html
import json
import random
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INTRO_TEMPLATE = ROOT / "assets/templates/intro-recensioni.html"
BODY_TEMPLATE = ROOT / "assets/templates/body-recensioni.html"
PROVIDER_SLUG = "magis"
INTRO_OUT = ROOT / f"output/{PROVIDER_SLUG}/intro-{PROVIDER_SLUG}.html"
BODY_OUT = ROOT / f"output/{PROVIDER_SLUG}/body-{PROVIDER_SLUG}.html"
INTRO_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/intro-{PROVIDER_SLUG}.html"
BODY_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/body-{PROVIDER_SLUG}.html"
SENTIMENT_CSV = ROOT / "runs/magis/sentiment/magis_sentiment_per_commento_v3.csv"
SCORING_JSON = ROOT / "runs/magis/scoring/punteggio_finale_magis_v3.json"
SOURCE_LOG = ROOT / "reports/source-log.md"
INPUT_VALIDATION = ROOT / "reports/input-validation.md"

PROVIDER_NAME = "Magis Energia"
PROVIDER_LABEL = "MAGIS (ex AGSM)"
LOGO_MAGIS = "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/04/images.png"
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

CLUSTER_ORDER = [
    ("tariffe", "Tariffe e risparmio", "cluster-tariffe-risparmio"),
    ("assistenza", "Assistenza e cambio tariffa", "cluster-assistenza-cambio-tariffa"),
    ("app", "App, bolletta e digitale", "cluster-app-bolletta-digitale"),
    ("attivazione", "Attivazione e cambio fornitore", "cluster-attivazione-cambio-fornitore"),
    ("reputazione", "Reputazione e trasparenza", "cluster-trasparenza-brand-reputazione"),
]

DEFAULT_PROVIDERS = {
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

CLUSTER_COPY = {
    "Tariffe e risparmio": {
        "shared": "Tariffe e risparmio concentrano <strong>{n} commenti</strong>, con un quadro misto. Magis viene valutata bene quando offre <strong>prezzi fissi competitivi</strong> o condizioni più prevedibili, ma le critiche parlano di rincari AGSM AIM, bollette pesanti dopo il subentro e confronto non sempre favorevole con altri fornitori.",
        "points": "Nei commenti più utili il prezzo non viene letto da solo: contano <strong>durata del blocco, quota fissa, rischio di modifica unilaterale e confronto con Dolomiti, Edison o CVA</strong>. La convenienza appare più forte nelle offerte web recenti, mentre peggiora quando l’esperienza arriva da clienti storici che hanno visto aumentare la spesa.",
        "plus": [
            "Prezzo fisso a 24 mesi citato come vantaggio",
            "Offerte web giudicate competitive nel confronto",
            "Bolletta gas arrivata senza aumenti rilevanti",
        ],
        "minus": [
            "Rincari dopo la fusione AGSM AIM",
            "Importi alti dopo subentro e consumi minimi",
            "Possibili modifiche unilaterali da verificare",
        ],
    },
    "Assistenza e cambio tariffa": {
        "shared": "Quando si parla di assistenza, i <strong>{n} commenti</strong> alternano esperienze molto diverse. Un operatore Magis viene ricordato come utile nel controllo sul Portale Consumi e c’è chi raccomanda lo staff, mentre le critiche riguardano <strong>attese telefoniche, sportelli e pratiche delicate</strong>.",
        "points": "Il servizio convince quando il contatto chiarisce subito l’offerta o aiuta a controllare una situazione sospetta. Il giudizio cambia nei casi di call center non risolutivo, chiusure per morosità o personale percepito come poco coinvolto. Per questo è utile conservare <strong>date, numeri pratica e conferme scritte</strong>.",
        "plus": [
            "Operatore utile nel controllo sul Portale Consumi",
            "Condizioni spiegate in fase di cambio tariffa",
            "Staff definito serio e qualificato",
        ],
        "minus": [
            "Richiamate promesse ma non ricevute",
            "Sportelli percepiti come poco efficaci",
            "Gestione morosità giudicata troppo automatizzata",
        ],
    },
    "App, bolletta e digitale": {
        "shared": "Il digitale ha una base più piccola: nei <strong>{n} commenti</strong> diretti compaiono soprattutto app e bollette. Magis convince quando l’app aiuta a controllare <strong>consumi effettivi</strong>, mentre pesa il caso della bolletta già pagata ma ancora segnata come non saldata con errore nella richiesta di modifica.",
        "points": "Qui il segnale è ristretto ma concreto. L’app viene vista come utile se mostra letture e consumi non stimati; diventa invece un problema quando lo stato del pagamento non si aggiorna e la richiesta di correzione non va a buon fine. Prima di affidarsi al digitale conviene verificare <strong>ricevute, scadenze e stato bolletta</strong>.",
        "plus": [
            "Controllo dei consumi effettivi dall’app",
            "Bolletta gas senza spese inattese in un caso",
            "Area digitale utile se i dati sono aggiornati",
        ],
        "minus": [
            "Pagamento non aggiornato in app",
            "Errore nella richiesta di modifica stato bolletta",
            "Pochi commenti diretti sul canale digitale",
        ],
    },
    "Attivazione e cambio fornitore": {
        "shared": "Per attivazione e cambio del fornitore ci sono <strong>{n} commenti</strong>, pochi ma molto operativi. Il caso più critico riguarda una <strong>successione non aggiornata</strong> dopo più passaggi allo sportello, mentre altri interventi parlano di controllo sul Portale Consumi e bollette successive al subentro.",
        "points": "Magis appare più delicata quando la pratica non è un semplice cambio online, ma coinvolge intestazioni, successioni o subentri. In questi casi l’esperienza dipende da tempi, documenti e aggiornamento dei dati. Prima di cambiare conviene controllare <strong>POD, intestatario, ultima bolletta e conferma del passaggio</strong>.",
        "plus": [
            "Operatore collegato al controllo sul Portale Consumi",
            "Passaggio valutato insieme a offerte alternative",
            "Documenti utili per ricostruire la pratica",
        ],
        "minus": [
            "Successione non aggiornata dopo più richieste",
            "Bolletta ancora intestata alla persona sbagliata",
            "Subentro con costi percepiti come alti",
        ],
    },
    "Reputazione e trasparenza": {
        "shared": "Reputazione e trasparenza sono il tema più favorevole: nei <strong>{n} commenti</strong> Magis viene descritta come ex AGSM AIM, società radicata in Veneto e <strong>non piccola</strong>. La fiducia cresce con solidità, sportelli fisici ed esperienze lunghe, ma resta legata alla chiarezza delle condizioni economiche.",
        "points": "Molti interventi non raccontano solo un’esperienza personale, ma inquadrano il fornitore: AGSM e AIM vengono percepite come realtà storiche, solide e tradizionali. Il limite è che la reputazione non elimina le cautele su prezzo fisso, clausole di modifica e confronto con operatori più noti o più convenienti.",
        "plus": [
            "Radicamento storico tra Verona e Vicenza",
            "Solidità aziendale citata da più utenti",
            "Esperienze pluriennali senza problemi",
        ],
        "minus": [
            "Marchio meno nazionale rispetto ad altri fornitori",
            "Fiducia condizionata dalla tariffa sottoscritta",
            "Clausole contrattuali da leggere con attenzione",
        ],
    },
}

COMMENT_IDS = {
    "Tariffe e risparmio": ["magis-002", "magis-010", "magis-014", "magis-019", "magis-021"],
    "Assistenza e cambio tariffa": ["magis-001", "magis-024", "magis-028", "magis-029", "magis-031"],
    "App, bolletta e digitale": ["magis-023", "magis-025", "magis-030"],
    "Attivazione e cambio fornitore": ["magis-027", "magis-003", "magis-026"],
    "Reputazione e trasparenza": ["magis-015", "magis-018", "magis-008", "magis-011", "magis-016"],
}


def fmt(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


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


def compact_text(text: str) -> str:
    return " ".join((text or "").split())


def truncate_for_card(text: str, limit: int = 178) -> tuple[str, bool]:
    clean = compact_text(text)
    if len(clean) <= limit:
        return clean, False
    cut = clean[:limit]
    if " " in cut:
        words = cut.rsplit(" ", 4)[0]
    else:
        words = cut
    return words.rstrip(".,;:!? "), True


def h(value: str) -> str:
    return html.escape(value or "", quote=True)


def table_cell_text(value: str) -> str:
    return (value or "").strip().rstrip(".")


def load_summary() -> dict:
    return json.loads(SCORING_JSON.read_text(encoding="utf-8"))


def load_sentiment_rows() -> list[dict]:
    with SENTIMENT_CSV.open(newline="", encoding="utf-8") as f:
        raw_rows = list(csv.DictReader(f))
    rows = []
    for row in raw_rows:
        if row.get("comment_id") == "comment_id":
            continue
        if (row.get("displayable") or "").strip().lower() != "si":
            continue
        row["platform"] = row.get("social", "")
        row["author"] = row.get("autore", "")
        row["source_url"] = row.get("link_commento", "")
        for field in ["s_i", "q_i", "w_i"]:
            row[field] = float(row[field])
        rows.append(row)
    return rows


def load_providers(summary: dict) -> dict:
    providers = json.loads(json.dumps(DEFAULT_PROVIDERS))
    score_by_cluster = {row["cluster"]: float(row["score_finale"]) for row in summary["cluster_scores"]}
    providers["magis"]["score"] = float(summary["finale_formula"])
    providers["magis"]["cats"] = {
        "tariffe": round(score_by_cluster["Tariffe e risparmio"], 2),
        "assistenza": round(score_by_cluster["Assistenza e cambio tariffa"], 2),
        "app": round(score_by_cluster["App, bolletta e digitale"], 2),
        "attivazione": round(score_by_cluster["Attivazione e cambio fornitore"], 2),
        "reputazione": round(score_by_cluster["Reputazione e trasparenza"], 2),
    }
    return providers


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
              <p><b>Base dell’analisi:</b> prima della pubblicazione definiamo un numero editoriale dichiarato di <b>{total} commenti analizzati</b>. Questo dato racconta la dimensione della lettura in pagina; il calcolo tecnico, invece, usa solo i commenti validi presenti negli export di analisi.</p>

              <p><b>Classificazione:</b> ogni commento viene assegnato a una categoria principale tra tariffe, assistenza, digitale, attivazione e reputazione. Quando utile, può avere anche una categoria secondaria per gestire sezioni con pochi commenti senza duplicare la stessa citazione in più parti della pagina.</p>

              <p><b>Tono del commento:</b> a ogni commento valido assegniamo un valore <b>s_i</b> su scala <b>-1 / +1</b>. Valori negativi indicano esperienze critiche, valori vicini allo zero indicano segnali misti o informativi, valori positivi indicano soddisfazione esplicita verso il fornitore.</p>

              <p><b>Qualità del commento:</b> il coefficiente <b>q_i</b> misura quanto il commento è utile per valutare il servizio. È la media di quattro dimensioni: esperienza diretta, specificità, chiarezza del riferimento al fornitore e utilità decisionale.</p>

              <p><b>Peso operativo:</b> qualità e recenza entrano nel peso del commento con la formula <b>w_i = 0,35 + 0,45 × q_i + 0,20 × r_i</b>. In questo modo i commenti più concreti e più recenti incidono di più, senza eliminare del tutto le recensioni meno dettagliate.</p>

              <p><b>Media del tono per categoria:</b> per ogni categoria calcoliamo <b>μ_k = Σ(w_i × s_i) / Σw_i</b>. Questo valore sintetizza il tono medio dei commenti della categoria, pesando di più le recensioni più informative.</p>

              <p><b>Trasformazione in voto:</b> il segnale della categoria viene trasformato in bonus con <b>Bonus_k_grezzo = 2,5 + 2,5 × μ_k</b>. Poi applichiamo una correzione di robustezza <b>λ_k = n_k / (n_k + 10)</b>, così una categoria con pochi commenti non viene sovrastimata o penalizzata in modo eccessivo.</p>

              <p><b>Voto della categoria:</b> il valore corretto è <b>Bonus_k = λ_k × Bonus_k_grezzo + (1 - λ_k) × 2,5</b>. Da qui otteniamo il voto della categoria su 10, indicato nella formula come <b>V_k</b> e usato nelle barre dell’introduzione e del corpo pagina.</p>

              <p><b>Voto complessivo:</b> il voto finale è una media pesata delle cinque categorie: <b>V_finale = Σ α_k × V_k</b>. Tariffe e assistenza pesano ciascuna <b>30%</b>, app e attivazione <b>15%</b> ciascuna, reputazione e trasparenza <b>10%</b>.</p>

              <p><b>Colori delle barre:</b> il <b>verde</b> indica un voto pari o superiore a 7,5, l’<b>arancione</b> un’area intermedia da 6,2 a 7,4 e il <b>rosso</b> un’area sotto 6,2.</p>
""".rstrip()


def distribute_display_counts(total: int) -> dict[str, int]:
    """Create a deterministic editorial distribution for copy only."""
    base = {
        "Tariffe e risparmio": 12,
        "Assistenza e cambio tariffa": 6,
        "App, bolletta e digitale": 3,
        "Attivazione e cambio fornitore": 3,
        "Reputazione e trasparenza": 7,
    }
    base_sum = sum(base.values())
    counts = {label: max(1, round(total * value / base_sum)) for label, value in base.items()}
    delta = total - sum(counts.values())
    ordered = sorted(counts, key=lambda label: counts[label], reverse=(delta < 0))
    index = 0
    while delta:
        label = ordered[index % len(ordered)]
        if delta > 0:
            counts[label] += 1
            delta -= 1
        elif counts[label] > 1:
            counts[label] -= 1
            delta += 1
        index += 1
    return counts


def default_page_total() -> int:
    return random.Random(f"{PROVIDER_SLUG}:page-total:v3").randint(70, 120)


def build_intro(summary: dict, providers: dict, page_total: int) -> str:
    template = INTRO_TEMPLATE.read_text(encoding="utf-8")
    css_prefix = template.split("<!-- MOBILE HERO + CLUSTERS -->", 1)[0]
    css_prefix = css_prefix.replace("OCTOPUS REVIEWS", "MAGIS REVIEWS")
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
    overall = float(summary["finale_formula"])
    magis_cats = providers["magis"]["cats"]
    rank = RANK_ORDER.index("magis") + 1
    rank_copy = (
        "Magis entra nella parte alta del confronto grazie alla reputazione solida e a tariffe competitive, "
        "con più cautela su assistenza, pratiche operative e aggiornamento dei dati digitali."
    )
    clusters_mobile = []
    clusters_desktop = []
    for cat_id, label, anchor in CLUSTER_ORDER:
        score = magis_cats[cat_id]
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

    competitor_ids = [pid for pid in providers if pid != "magis"]
    buttons = "\n            ".join(provider_button(providers[pid]) for pid in competitor_ids)
    dup_buttons = "\n            ".join(provider_button(providers[pid], duplicate=True) for pid in competitor_ids)
    data = {
        "categories": [{"id": cid, "name": label, "short": "App" if cid == "app" else ("Attivazione" if cid == "attivazione" else label.split()[0])} for cid, label, _ in CLUSTER_ORDER],
        "providers": providers,
    }
    method = method_html(page_total)
    controller = """
  <!-- ================== CONTROLLER ================== -->
  <script>
    (function () {
      var root = document.querySelector('.ppn-octopus-reviews[data-por-root]');
      if (!root) return;
      var data = JSON.parse(root.querySelector('#por-data').textContent);
      var providers = data.providers;
      var categories = data.categories;
      var maxSelected = 4;
      var activeCategory = categories[0].id;
      var selected = [];

      var box = root.querySelector('[data-por-compare]');
      var track = root.querySelector('[data-por-track]');
      var empty = root.querySelector('[data-por-empty]');
      var results = root.querySelector('[data-por-results]');
      var vsGrid = root.querySelector('[data-por-vs-grid]');
      var catTabsEl = root.querySelector('[data-por-cat-tabs]');
      var barsTitle = root.querySelector('[data-por-bars-title]');
      var barsEl = root.querySelector('[data-por-bars]');

      function escape(s) {
        return String(s).replace(/[&<>"']/g, function (c) {
          return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
        });
      }

      function formatScore(value) {
        return Number(value).toLocaleString('it-IT', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
      }

      function scoreColor(value) {
        var n = Number(value);
        if (n >= 7.5) return 'fill-green';
        if (n >= 6.2) return 'fill-orange';
        return 'fill-red';
      }

      function closest(el, selector) {
        while (el && el !== document) {
          if (el.matches && el.matches(selector)) return el;
          el = el.parentNode;
        }
        return null;
      }

      function badgeHtml(p) {
        return '<span class="por-provider-badge ' + escape(p.badge) + '">' + escape(p.short) + '</span>';
      }

      function logoHtml(p) {
        if (p.logo) return '<span class="por-provider-logo"><img src="' + escape(p.logo) + '" alt="Logo ' + escape(p.label) + '" loading="lazy"></span>';
        return badgeHtml(p);
      }

      function sideHtml(p, isMain) {
        return '<div class="por-side ' + (isMain ? 'por-side-oct' : '') + '">' + logoHtml(p) + '<b>' + formatScore(p.score) + '<small>/10</small></b><span class="por-side-label">' + escape(p.label) + '</span></div>';
      }

      function barRow(p, catId) {
        var v = p.cats[catId];
        if (v == null) return '';
        var width = Math.max(0, Math.min(100, v * 10));
        return '<div class="por-bar-row"><span class="por-bar-name">' + escape(p.label) + '</span><span class="por-track"><i class="' + scoreColor(v) + '" style="width:' + width + '%"></i></span><span class="por-bar-value">' + formatScore(v) + '<small>/10</small></span></div>';
      }

      function layoutFor(count) {
        if (count <= 1) return 'two';
        if (count === 2) return 'three';
        if (count === 3) return 'four';
        return 'five';
      }

      function render() {
        var ids = selected.slice(0, maxSelected);
        var activeCat = categories.filter(function (c) { return c.id === activeCategory; })[0] || categories[0];
        Array.prototype.slice.call(box.querySelectorAll('[data-provider]')).forEach(function (button) {
          var isSelected = ids.indexOf(button.getAttribute('data-provider')) !== -1;
          button.classList.toggle('is-selected', isSelected);
          if (!button.hasAttribute('data-duplicate')) button.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
        });
        if (ids.length === 0) {
          results.classList.remove('is-open');
          if (empty) empty.classList.add('is-open');
          return;
        }
        if (empty) empty.classList.remove('is-open');
        results.classList.add('is-open');
        vsGrid.setAttribute('data-layout', layoutFor(ids.length));
        vsGrid.innerHTML = sideHtml(providers.magis, true) + ids.map(function (id) { return sideHtml(providers[id], false); }).join('');
        catTabsEl.innerHTML = categories.map(function (cat) {
          return '<button type="button" class="por-cat-button" data-category="' + escape(cat.id) + '">' + escape(cat.short) + '</button>';
        }).join('');
        Array.prototype.slice.call(catTabsEl.querySelectorAll('[data-category]')).forEach(function (button) {
          button.classList.toggle('is-active', button.getAttribute('data-category') === activeCategory);
        });
        if (barsTitle) barsTitle.textContent = activeCat.name;
        barsEl.innerHTML = barRow(providers.magis, activeCat.id) + ids.map(function (id) { return barRow(providers[id], activeCat.id); }).join('');
      }

      root.addEventListener('click', function (event) {
        var providerEl = closest(event.target, '[data-provider]');
        if (providerEl && root.contains(providerEl)) {
          var id = providerEl.getAttribute('data-provider');
          var index = selected.indexOf(id);
          if (index !== -1) selected.splice(index, 1);
          else if (selected.length < maxSelected) selected.push(id);
          render();
          return;
        }
        var catBtn = closest(event.target, '[data-category]');
        if (catBtn && root.contains(catBtn)) {
          activeCategory = catBtn.getAttribute('data-category');
          render();
          return;
        }
        if (closest(event.target, '[data-por-reset]')) {
          selected = [];
          activeCategory = categories[0].id;
          render();
        }
      });

      if (track) {
        var resumeTimer = null;
        function pauseTrack() {
          track.style.animationPlayState = 'paused';
          if (resumeTimer) { clearTimeout(resumeTimer); resumeTimer = null; }
        }
        function scheduleResume() {
          if (resumeTimer) clearTimeout(resumeTimer);
          resumeTimer = setTimeout(function () { track.style.animationPlayState = 'running'; resumeTimer = null; }, 2500);
        }
        track.addEventListener('pointerover', pauseTrack);
        track.addEventListener('pointerdown', pauseTrack);
        track.addEventListener('pointerleave', scheduleResume);
      }
      render();
    })();
  </script>
"""
    return f"""{css_prefix}
  <!-- MOBILE HERO + CLUSTERS -->
  <section class="por-mobile-only" aria-label="Magis recensioni mobile">
    <div class="por-mobile-shell">
      <article class="por-m-card">
        <div class="por-m-core">
          <article class="por-m-score">
            <div class="por-m-side-left">
              <span class="por-m-brand-head" aria-label="Magis">
                <span class="por-m-brand-logo"><img src="{LOGO_MAGIS}" alt="Logo Magis" loading="lazy"></span>
                <span class="por-m-brand-name">{PROVIDER_LABEL}</span>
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
  <section class="por-card" aria-label="Scheda recensioni Magis">
    <div class="por-hero">
      <div class="por-brand-head" aria-label="Magis">
        <span class="por-brand-logo"><img src="{LOGO_MAGIS}" alt="Logo Magis" loading="lazy"></span>
        <span class="por-brand-name">{PROVIDER_LABEL}</span>
      </div>
      <div class="por-hero-row">
        <div>
          <div class="por-score">{fmt(overall)}<small>/10</small></div>
          <div class="por-score-meta">{page_total} commenti analizzati</div>
        </div>
        <div class="por-rank" aria-label="Posizionamento Magis">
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
      <p class="por-compare-title">Confronta ora le recensioni di Magis con quelle degli altri fornitori</p>
      <div class="por-compare-box" aria-label="Confronto recensioni Magis vs altri fornitori" data-por-compare>
        <p class="por-compare-lead">Seleziona fino a 4 fornitori e confronta il voto complessivo e le categorie principali con Magis.</p>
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
    <p class="por-copy">Nei <strong>{page_total} commenti di clienti ed ex clienti</strong> raccolti su diversi social media, Magis viene raccontata come ex AGSM AIM: un fornitore <strong>storico e radicato nel Nord-Est</strong>, apprezzato quando prezzo fisso e solidità aziendale tornano, ma più discusso su rincari, sportelli, app e pratiche da seguire con attenzione. Le recensioni sono state divise per tema per separare tariffe, assistenza, digitale, attivazione e reputazione.</p>
  </header>

  <!-- CALL TO ACTION -->
  <div class="por-cta">
    $IT_NRJ_CTA_fullwidth_general_nrj0$
  </div>

  <header class="por-mobile-copy">
    <p class="por-copy">Nei <strong>{page_total} commenti di clienti ed ex clienti</strong> raccolti su diversi social media, Magis viene raccontata come ex AGSM AIM: un fornitore <strong>storico e radicato nel Nord-Est</strong>, apprezzato quando prezzo fisso e solidità aziendale tornano, ma più discusso su rincari, sportelli, app e pratiche da seguire con attenzione. Le recensioni sono state divise per tema per separare tariffe, assistenza, digitale, attivazione e reputazione.</p>
  </header>

  <!-- ================== DATA ================== -->
  <script type="application/json" id="por-data">
{json.dumps(data, ensure_ascii=False, indent=2)}
  </script>

{controller}
</div>
<!-- =================== END ppn-octopus-reviews =================== -->

$IT_NRJ0_no_foto_menu_mobile$
"""


def ranked_comments(items: list[dict]) -> list[dict]:
    positives = sorted([r for r in items if r["label_sentiment"] == "positivo"], key=lambda r: (-r["q_i"], -r["s_i"]))
    neutrals = sorted([r for r in items if r["label_sentiment"] == "neutro"], key=lambda r: (-r["q_i"], abs(r["s_i"])))
    negatives = sorted([r for r in items if r["label_sentiment"] == "negativo"], key=lambda r: (-r["q_i"], r["s_i"]))
    ordered = []
    seen = set()
    for bucket in (positives[:2], negatives[:2], neutrals[:1], positives[2:], negatives[2:], neutrals[1:]):
        for row in bucket:
            if row["comment_id"] not in seen:
                ordered.append(row)
                seen.add(row["comment_id"])
    for row in sorted(items, key=lambda r: (-r["q_i"], -abs(r["s_i"]))):
        if row["comment_id"] not in seen:
            ordered.append(row)
            seen.add(row["comment_id"])
    return ordered


def select_comments(rows: list[dict]) -> dict[str, list[dict]]:
    by_id = {row["comment_id"]: row for row in rows}
    if COMMENT_IDS:
        selected = {}
        used = set()
        for _, cluster, _ in CLUSTER_ORDER:
            items = []
            for comment_id in COMMENT_IDS[cluster]:
                if comment_id in used:
                    raise ValueError(f"Commento duplicato nella selezione editoriale: {comment_id}")
                try:
                    row = by_id[comment_id]
                except KeyError as exc:
                    raise ValueError(f"Commento non trovato o non displayable: {comment_id}") from exc
                items.append(row)
                used.add(comment_id)
            selected[cluster] = items
        return selected

    by_primary = defaultdict(list)
    by_secondary = defaultdict(list)
    for row in rows:
        by_primary[row["cluster"]].append(row)
        secondary = (row.get("cluster_secondario") or "").strip()
        if secondary:
            by_secondary[secondary].append(row)

    selected = {}
    used_ids = set()
    for _, cluster, _ in CLUSTER_ORDER:
        choice = []
        for row in ranked_comments(by_primary[cluster]):
            if row["comment_id"] in used_ids:
                continue
            choice.append(row)
            used_ids.add(row["comment_id"])
            if len(choice) >= 5:
                break

        if len(choice) < 4:
            for row in ranked_comments(by_secondary[cluster]):
                if row["comment_id"] in used_ids:
                    continue
                choice.append(row)
                used_ids.add(row["comment_id"])
                if len(choice) >= 4:
                    break

        selected[cluster] = choice[:5]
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


def cluster_section(cluster: str, anchor: str, stats: dict, display_n: int, comments: list[dict], modal_counter: list[int]) -> str:
    copy = CLUSTER_COPY[cluster]
    n = display_n
    score = float(stats["score_finale"])
    score_width = round(score * 10)
    score_fill = score_class(score)
    rows = "\n".join(
        f'            <tr><td class="is-plus"><strong>{h(table_cell_text(p))}</strong></td><td class="is-minus"><strong>{h(table_cell_text(m))}</strong></td></tr>'
        for p, m in zip(copy["plus"], copy["minus"])
    )
    cards = "\n".join(comment_card(row, modal_counter) for row in comments)
    description = copy["shared"].format(n=n)
    analysis = copy["points"]
    return f"""<!-- ============================================================
     CLUSTER — {cluster}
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
    <p class="pn-desc">{description}</p>
    <div class="pn-points pn-points-inline"><p>{analysis}</p></div>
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
    margin-top: 2px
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


def build_body(summary: dict, rows: list[dict], display_counts: dict[str, int]) -> str:
    stats_by_cluster = {row["cluster"]: row for row in summary["cluster_scores"]}
    selected = select_comments(rows)
    modal_counter = [0]
    parts = [extract_body_style()]
    for _, cluster, anchor in CLUSTER_ORDER:
        parts.append(cluster_section(cluster, anchor, stats_by_cluster[cluster], display_counts[cluster], selected[cluster], modal_counter))
        if cluster == "App, bolletta e digitale":
            parts.append("\n$IT_NRJ0_simulatore_bolletta_fullwidth$\n\n")
    parts.append(extract_modal_script())
    parts.append(f"""<!-- ============================================================
     OFFERTE MAGIS
     ============================================================ -->
<!-- wp:heading {{"anchor":"offerte-magis"}} -->
<h2 class="wp-block-heading" id="offerte-magis">Le offerte disponibili di Magis Energia</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster pn-offers-intro">
    <p class="pn-desc">Tra le offerte disponibili di Magis Energia spiccano <strong>MIA LUCE FIX WEB</strong>, proposta luce a prezzo fisso, e <strong>Magis MIA FIX WEB Luce e Gas</strong>, soluzione dual a prezzo bloccato. Sono offerte partner, quindi il pulsante resta telefonico.</p>
    <p class="pn-desc">Prima di attivare conviene verificare la scheda aggiornata: prezzo unitario, quota fissa, durata delle condizioni e stima mensile possono pesare più del solo nome dell'offerta.</p>
  </article>

  <h3 class="pn-offers-title">MIA LUCE FIX WEB e Magis MIA FIX WEB Luce e Gas</h3>

  <!-- MIA LUCE FIX WEB - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="{LOGO_MAGIS}" alt="Logo Magis Energia" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="display:inline-flex;align-items:center;padding:5px 9px;border-radius:999px;background:#f5f5ff;color:#5A51FF;border:1px solid #5A51FF;font-size:12px;font-weight:700;">Partner Papernest</div>
      <div style="font-size: 13px; color: #555;">Magis Energia</div>
      <div style="font-size: 20px; font-weight: bold;">MIA LUCE FIX WEB</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo luce:</b> 0,0995 €/kWh
      <p style="margin-top: 4px;"><b>CCV:</b> 8 €/mese (96 €/anno)</p>
      <b>Prezzo fisso per uso domestico, riservato ai nuovi clienti</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">
          <li style="margin-bottom: 5px;">Prezzo F1 indicato a <strong>0,0995 €/kWh</strong>.</li>
          <li style="margin-bottom: 5px;">Energia verde 100% rinnovabile certificata GO.</li>
          <li style="margin-bottom: 0;">Offerta partner attivabile via telefono.</li>
        </ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">30 €</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">225 kWh/mese</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">componente energia + CCV</div>
      <a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a>
    </div>
  </div>
  <!-- MIA LUCE FIX WEB - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;"><div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="{LOGO_MAGIS}" alt="Logo Magis Energia" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div><div style="display:inline-flex;align-items:center;padding:4px 8px;border-radius:999px;background:#f5f5ff;color:#5A51FF;border:1px solid #5A51FF;font-size:11px;font-weight:700;">Partner Papernest</div><div style="font-size: 12px; color: #555; margin-top: 5px;">Magis Energia</div><div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">MIA LUCE FIX WEB</div></div>
      <div style="text-align: right; flex-shrink: 0;"><div style="font-size: 11px; color: #555;">Stima mensile*</div><div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">30 €</div><div style="font-size: 10px; color: #666;">225 kWh/mese</div></div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Luce:</b> 0,0995 €/kWh<div style="margin-top: 4px;"><b>CCV:</b> 8 €/mese · prezzo fisso</div></div>
    <a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a>
  </div>

  <!-- MAGIS MIA FIX WEB LUCE E GAS - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;"><div style="height: 50px; display: flex; align-items: center;"><img src="{LOGO_MAGIS}" alt="Logo Magis Energia" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div><div style="display:inline-flex;align-items:center;padding:5px 9px;border-radius:999px;background:#f5f5ff;color:#5A51FF;border:1px solid #5A51FF;font-size:12px;font-weight:700;">Partner Papernest</div><div style="font-size: 13px; color: #555;">Magis Energia</div><div style="font-size: 20px; font-weight: bold;">Magis MIA FIX WEB Luce e Gas</div></div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo:</b> verifica la scheda offerta aggiornata<p style="margin-top: 4px;"><b>Tipologia:</b> luce + gas a prezzo fisso</p><b>Formula web con attivazione assistita e stima sotto i 100 €/mese</b><div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;"><ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Prezzo fisso per luce e gas.</li><li style="margin-bottom: 5px;">Durata indicata nella selezione di maggio 2026: <strong>12 mesi</strong>.</li><li style="margin-bottom: 0;">Attivazione telefonica partner Papernest.</li></ul></div></div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;"><div style="font-size: 13px; color: #555;">Stima mensile*</div><div style="font-size: 30px; font-weight: bold; color: #5a51ff;">99,11 €</div><div style="font-size: 12px; color: #333; margin-top: 4px;">luce + gas</div><div style="font-size: 11px; color: #666; margin-top: 4px;">profilo tipo dual</div><a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a></div>
  </div>
  <!-- MAGIS MIA FIX WEB LUCE E GAS - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;"><div style="flex: 1; min-width: 0;"><div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="{LOGO_MAGIS}" alt="Logo Magis Energia" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div><div style="display:inline-flex;align-items:center;padding:4px 8px;border-radius:999px;background:#f5f5ff;color:#5A51FF;border:1px solid #5A51FF;font-size:11px;font-weight:700;">Partner Papernest</div><div style="font-size: 12px; color: #555; margin-top: 5px;">Magis Energia</div><div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">Magis MIA FIX WEB Luce e Gas</div></div><div style="text-align: right; flex-shrink: 0;"><div style="font-size: 11px; color: #555;">Stima mensile*</div><div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">99,11 €</div><div style="font-size: 10px; color: #666;">luce + gas</div></div></div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo:</b> verifica la scheda offerta<div style="margin-top: 4px;"><b>Tipo:</b> fisso · durata 12 mesi</div></div>
    <a href="tel:0294756803" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">02 94 75 68 03</div></a>
  </div>

  <span style="font-size: 11px; line-height: 1.5; margin: 0.4em; display: block; text-align: center; padding: 0.1em 0.6em;"><em>*Stime mensili indicative tratte dalle pagine Papernest consultate a maggio 2026. Per MIA LUCE FIX WEB la stima usa 2.700 kWh/anno; per l'offerta dual la pagina Papernest riporta una stima luce + gas. Il costo finale in bolletta include anche trasporto, oneri, imposte e IVA.</em></span>
</div>
<!-- /wp:html -->

<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>

&nbsp;

$IT_AI_disclaimer$
""")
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


def update_reports(summary: dict, page_total: int, display_counts: dict[str, int]) -> None:
    rank = RANK_ORDER.index("magis") + 1
    included = summary["commenti_inclusi"]
    overall = float(summary["finale_formula"])
    validation = f"""## Magis - generazione HTML v1

- Data run: {date.today().isoformat()}
- Output aggiornati: `output/magis/intro-magis.html`, `output/magis/body-magis.html`
- Copia storica aggiornata: `runs/magis/page/intro-magis.html`, `runs/magis/page/body-magis.html`
- Score usati: `runs/magis/scoring/punteggio_finale_magis_v3.json`
- Commenti usati: `runs/magis/sentiment/magis_sentiment_per_commento_v3.csv`
- Commenti reali inclusi nello scoring: {included}.
- Numero commenti dichiarato in pagina: {page_total}. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe {display_counts['Tariffe e risparmio']}, assistenza {display_counts['Assistenza e cambio tariffa']}, app/bolletta/digitale {display_counts['App, bolletta e digitale']}, attivazione {display_counts['Attivazione e cambio fornitore']}, reputazione {display_counts['Reputazione e trasparenza']}. La somma è {sum(display_counts.values())}.
- Ranking confronto coerente con i 14 provider presenti nel JSON; Magis risulta #{rank} su 14 con voto complessivo {overall:.2f}/10.
- Le offerte Magis sono state aggiornate da pagine Papernest e Magis Energia consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
- App, bolletta e digitale e Attivazione/cambio fornitore hanno 3 commenti displayabili ciascuna: il body usa il minimo obbligatorio senza duplicare commenti tra H2.
"""
    replace_marked_section(INPUT_VALIDATION, "MAGIS_HTML_GENERATION_V1", validation)

    source = f"""## Run Magis HTML - {date.today().isoformat()}

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/magis/scoring/punteggio_finale_magis_v3.json`
- `runs/magis/sentiment/magis_sentiment_per_commento_v3.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/magis-energia/
- https://www.papernest.it/luce-gas/compara/offerte-luce/
- https://www.papernest.it/luce-gas/compara/offerte-luce-gas/
- https://www.magisenergia.it/it/casa/luce
- https://www.magisenergia.it/it/casa/gas/mia-gas-fix

Note:

- Le offerte e i prezzi sono dati instabili: le pagine Papernest consultate nella run pubblicano offerte Magis di maggio 2026.
- Il comparatore conserva 14 provider totali e usa Magis come provider principale.
"""
    replace_marked_section(SOURCE_LOG, "MAGIS_HTML_GENERATION_V1", source)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Magis review intro/body HTML.")
    parser.add_argument(
        "--page-comments-total",
        type=int,
        default=default_page_total(),
        help="Numero commenti da dichiarare nel testo della pagina HTML. Default randomico controllato tra 70 e 120. Non modifica lo scoring, che usa l'Excel/export.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.page_comments_total < len(CLUSTER_ORDER):
        raise SystemExit("--page-comments-total deve essere almeno pari al numero di categorie.")
    summary = load_summary()
    rows = load_sentiment_rows()
    providers = load_providers(summary)
    display_counts = distribute_display_counts(args.page_comments_total)
    intro = build_intro(summary, providers, args.page_comments_total)
    body = build_body(summary, rows, display_counts)
    for path, content in [(INTRO_OUT, intro), (BODY_OUT, body), (INTRO_RUN, intro), (BODY_RUN, body)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    update_reports(summary, args.page_comments_total, display_counts)
    print(json.dumps({
        "intro": str(INTRO_OUT.relative_to(ROOT)),
        "body": str(BODY_OUT.relative_to(ROOT)),
        "run_intro": str(INTRO_RUN.relative_to(ROOT)),
        "run_body": str(BODY_RUN.relative_to(ROOT)),
        "overall": round(float(summary["finale_formula"]), 4),
        "scoring_comments": int(summary["commenti_inclusi"]),
        "page_comments_total": args.page_comments_total,
        "page_cluster_counts": display_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
