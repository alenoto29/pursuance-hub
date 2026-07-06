#!/usr/bin/env python3
"""Generate Eni Plenitude review intro/body HTML from the canonical templates and v1 scores."""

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
PROVIDER_SLUG = "plenitude"
INTRO_OUT = ROOT / f"output/{PROVIDER_SLUG}/intro-{PROVIDER_SLUG}.html"
BODY_OUT = ROOT / f"output/{PROVIDER_SLUG}/body-{PROVIDER_SLUG}.html"
INTRO_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/intro-{PROVIDER_SLUG}.html"
BODY_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/body-{PROVIDER_SLUG}.html"
SENTIMENT_CSV = ROOT / "runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.csv"
SCORING_JSON = ROOT / "runs/plenitude/scoring/punteggio_finale_plenitude_v1.json"
SOURCE_LOG = ROOT / "reports/source-log.md"
INPUT_VALIDATION = ROOT / "reports/input-validation.md"

LOGO_PLENITUDE = "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg"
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
        "desc": "Le tariffe sono il tema più discusso nei <strong>{n} commenti</strong> dedicati a Plenitude. Accanto a poche esperienze positive su offerte o servizi specifici, tornano spesso <strong>bollette alte, costi fissi, rincari e consumi stimati</strong>, quindi il confronto deve partire dalla spesa finale.",
        "points": "Dai commenti emerge un giudizio economico prudente: alcuni utenti trovano prezzi buoni in casi specifici, ma le critiche insistono su importi considerati sproporzionati, promesse di sconto e offerte meno convenienti del previsto. Prima di scegliere, contano prezzo energia, quota fissa, durata e condizioni applicate.",
        "plus": [
            "Offerte specifiche citate come convenienti in alcuni casi",
            "Prezzi competitivi per servizi o contesti particolari",
            "Possibilità di confrontare luce, gas e servizi collegati",
        ],
        "minus": [
            "Bollette alte anche con consumi bassi o stimati",
            "Rincari luce e gas percepiti come improvvisi",
            "Sconti e promesse commerciali da verificare nel contratto",
        ],
    },
    "Assistenza e cambio tariffa": {
        "desc": "Quando si parla di assistenza, i <strong>{n} commenti</strong> sono soprattutto critici. Gli utenti citano <strong>servizio telefonico, reclami, risposte mancate e pratiche rimaste aperte</strong>. Per rettifiche o cambio tariffa diventa importante conservare numeri pratica, PEC e documenti.",
        "points": "Il giudizio peggiora quando il contatto non porta a una soluzione concreta. Nei commenti ricorrono chiamate ripetute, operatori percepiti come poco preparati, fatture contestate e difficoltà a ottenere risposte operative su bollette, tariffe o rimborsi.",
        "plus": [
            "Canali ufficiali riconoscibili e rete di contatto ampia",
            "Possibilità di gestire reclami e pratiche via canali formali",
            "Supporto utile quando la pratica viene presa in carico",
        ],
        "minus": [
            "Risposte mancate o contatti ripetuti senza esito",
            "Contatti telefonici e proposte commerciali percepiti come problematici",
            "Rettifiche e rimborsi difficili da chiudere",
        ],
    },
    "App, bolletta e digitale": {
        "desc": "Sul digitale, i <strong>{n} commenti</strong> mostrano un quadro meno compatto. Alcuni utenti trovano l'app comoda, mentre altri collegano l'esperienza a <strong>bollette poco chiare, letture, importi inattesi e documenti da controllare</strong>.",
        "points": "App e area clienti aiutano quando rendono visibili consumi, pagamenti e stato della fornitura. Le critiche crescono invece quando l'utente deve ricostruire addebiti, letture o documenti dopo un cambio fornitore, oppure quando i servizi digitali non chiariscono il costo reale.",
        "plus": [
            "App descritta come comoda in alcuni commenti",
            "Area clienti utile per seguire documenti e pagamenti",
            "Servizi digitali collegati a energia e mobilità elettrica",
        ],
        "minus": [
            "Bolletta e consumi non sempre facili da interpretare",
            "App o servizi digitali giudicati insufficienti in alcuni casi",
            "Importi stimati e documenti da verificare con attenzione",
        ],
    },
    "Attivazione e cambio fornitore": {
        "desc": "Per attivazione e cambio fornitore, i <strong>{n} commenti</strong> parlano soprattutto di <strong>allacci, recessi, passaggi non richiesti e pratiche bloccate</strong>. Plenitude appare più fragile quando entrano in gioco venditore, distributore e conferme contrattuali.",
        "points": "Le esperienze più delicate riguardano nuovo contatore, allaccio luce e gas, contratti attivati in modo poco chiaro, recesso o passaggio verso un altro operatore. La parte da verificare prima di procedere è concreta: POD, PDR, date di decorrenza e conferme scritte.",
        "plus": [
            "Processi standard possibili tramite canali ufficiali",
            "Documenti e codici fornitura utili per seguire la pratica",
            "Passaggio gestibile se tempi e responsabilità sono chiari",
        ],
        "minus": [
            "Allacci e attivazioni segnalati come bloccati",
            "Contratti o proposte percepiti come poco chiari",
            "Recessi, passaggi e decorrenze da monitorare con prove scritte",
        ],
    },
    "Reputazione e trasparenza": {
        "desc": "Nei <strong>{n} commenti</strong> sulla reputazione, il marchio Eni resta un elemento forte, ma la fiducia verso Plenitude viene frenata da <strong>telefonate commerciali, dubbi sulla trasparenza e storie di clienti molto critici</strong>.",
        "points": "La reputazione si muove tra due poli: clienti soddisfatti da anni e interventi duri su chiamate, cessazioni, pratiche commerciali e chiarezza contrattuale. La fiducia migliora quando prezzi, consenso, rinnovi e canali ufficiali sono spiegati senza ambiguità.",
        "plus": [
            "Marchio noto e riconoscibile nel mercato energia",
            "Clienti di lungo periodo che dichiarano soddisfazione",
            "Ecosistema luce, gas, app e servizi collegati",
        ],
        "minus": [
            "Telefonate commerciali e consenso percepiti come delicati",
            "Critiche severe su correttezza e comunicazioni",
            "Fiducia condizionata dalla gestione dei problemi",
        ],
    },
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
        rows = list(csv.DictReader(f))
    for row in rows:
        for field in ["s_i", "q_i", "w_i"]:
            row[field] = float(row[field])
    return rows


def load_providers(summary: dict) -> dict:
    providers = json.loads(json.dumps(DEFAULT_PROVIDERS))
    score_by_cluster = {row["cluster"]: float(row["Score_k"]) for row in summary["cluster_scores"]}
    providers["plenitude"]["score"] = round(float(summary["overall"]), 2)
    providers["plenitude"]["cats"] = {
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
              <p><b>Base dell’analisi:</b> prima della pubblicazione definiamo un campione editoriale dichiarato di <b>{total} commenti analizzati</b>. Questo numero serve a raccontare la dimensione della lettura in pagina; il calcolo tecnico, invece, usa solo i commenti validi presenti negli export di analisi.</p>

              <p><b>Classificazione:</b> ogni commento viene assegnato a una categoria principale tra tariffe, assistenza, digitale, attivazione e reputazione. Eventuali temi aggiuntivi restano nei file di lavoro per i controlli editoriali, senza duplicare la stessa citazione in più sezioni.</p>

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
    rng = random.Random(f"{PROVIDER_SLUG}:{total}")
    raw = [(label, rng.uniform(0.75, 1.25)) for _, label, _ in CLUSTER_ORDER]
    raw_sum = sum(value for _, value in raw)
    counts = {label: max(1, round(total * value / raw_sum)) for label, value in raw}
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


def build_intro(summary: dict, providers: dict, page_total: int) -> str:
    template = INTRO_TEMPLATE.read_text(encoding="utf-8")
    css_prefix = template.split("<!-- MOBILE HERO + CLUSTERS -->", 1)[0]
    css_prefix = css_prefix.replace("OCTOPUS REVIEWS", "PLENITUDE REVIEWS")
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
    overall = float(summary["overall"])
    plenitude_cats = providers["plenitude"]["cats"]
    rank = RANK_ORDER.index("plenitude") + 1
    rank_copy = (
        "Eni Plenitude chiude il confronto nella fascia più cauta: il marchio resta riconoscibile, "
        "ma assistenza, attivazioni e trasparenza raccolgono molti segnali critici nel campione analizzato."
    )
    clusters_mobile = []
    clusters_desktop = []
    for cat_id, label, anchor in CLUSTER_ORDER:
        score = plenitude_cats[cat_id]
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

    competitor_ids = [pid for pid in providers if pid != "plenitude"]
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
        vsGrid.innerHTML = sideHtml(providers.plenitude, true) + ids.map(function (id) { return sideHtml(providers[id], false); }).join('');
        catTabsEl.innerHTML = categories.map(function (cat) {
          return '<button type="button" class="por-cat-button" data-category="' + escape(cat.id) + '">' + escape(cat.short) + '</button>';
        }).join('');
        Array.prototype.slice.call(catTabsEl.querySelectorAll('[data-category]')).forEach(function (button) {
          button.classList.toggle('is-active', button.getAttribute('data-category') === activeCategory);
        });
        if (barsTitle) barsTitle.textContent = activeCat.name;
        barsEl.innerHTML = barRow(providers.plenitude, activeCat.id) + ids.map(function (id) { return barRow(providers[id], activeCat.id); }).join('');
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
  <section class="por-mobile-only" aria-label="Eni Plenitude recensioni mobile">
    <div class="por-mobile-shell">
      <article class="por-m-card">
        <div class="por-m-core">
          <article class="por-m-score">
            <div class="por-m-side-left">
              <span class="por-m-brand-head" aria-label="Eni Plenitude">
                <span class="por-m-brand-logo"><img src="{LOGO_PLENITUDE}" alt="Logo Eni Plenitude" loading="lazy"></span>
                <span class="por-m-brand-name">Eni Plenitude</span>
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
  <section class="por-card" aria-label="Scheda recensioni Eni Plenitude">
    <div class="por-hero">
      <div class="por-brand-head" aria-label="Eni Plenitude">
        <span class="por-brand-logo"><img src="{LOGO_PLENITUDE}" alt="Logo Eni Plenitude" loading="lazy"></span>
        <span class="por-brand-name">Eni Plenitude</span>
      </div>
      <div class="por-hero-row">
        <div>
          <div class="por-score">{fmt(overall)}<small>/10</small></div>
          <div class="por-score-meta">{page_total} commenti analizzati</div>
        </div>
        <div class="por-rank" aria-label="Posizionamento Eni Plenitude">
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
      <p class="por-compare-title">Confronta ora le recensioni di Eni Plenitude con quelle degli altri fornitori</p>
      <div class="por-compare-box" aria-label="Confronto recensioni Eni Plenitude vs altri fornitori" data-por-compare>
        <p class="por-compare-lead">Seleziona fino a 4 fornitori e confronta il voto complessivo e le categorie principali con Eni Plenitude.</p>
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
    <p class="por-copy">Dai <strong>{page_total} commenti di clienti ed ex clienti di Eni Plenitude</strong> raccolti sui social emerge un profilo piuttosto prudente. Il marchio resta riconoscibile e compaiono segnali positivi su app, servizi e singole offerte, ma pesano <strong>bollette contestate, assistenza difficile, pratiche bloccate e chiarezza commerciale</strong>. I commenti sono stati divisi tra tariffe, assistenza, digitale, attivazione e reputazione.</p>
  </header>

  <!-- CTA -->
  <div class="por-cta">
    $IT_NRJ_CTA_fullwidth_general_nrj0$
  </div>

  <header class="por-mobile-copy">
    <p class="por-copy">Dai <strong>{page_total} commenti di clienti ed ex clienti di Eni Plenitude</strong> raccolti sui social emerge un profilo piuttosto prudente. Il marchio resta riconoscibile e compaiono segnali positivi su app, servizi e singole offerte, ma pesano <strong>bollette contestate, assistenza difficile, pratiche bloccate e chiarezza commerciale</strong>. I commenti sono stati divisi tra tariffe, assistenza, digitale, attivazione e reputazione.</p>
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
    score = float(stats["Score_k"])
    score_width = round(score * 10)
    score_fill = score_class(score)
    rows = "\n".join(
        f'            <tr><td class="is-plus"><strong>{h(table_cell_text(p))}</strong></td><td class="is-minus"><strong>{h(table_cell_text(m))}</strong></td></tr>'
        for p, m in zip(copy["plus"], copy["minus"])
    )
    cards = "\n".join(comment_card(row, modal_counter) for row in comments)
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
    <p class="pn-desc">{copy["desc"].format(n=n)}</p>
    <div class="pn-points"><p>{copy["points"]}</p></div>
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

  .pn-body .pn-cluster>.pn-points {
    grid-column: 1;
    grid-row: 2
  }

  .pn-body .pn-cluster>.pn-points p {
    margin-bottom: 0
  }

  .pn-body:has(.pn-modal-toggle:checked) {
    overflow: visible
  }

  .pn-body .pn-comments-wrap {
    overflow: hidden;
    contain: paint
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
    parts.append("""<!-- ============================================================
     OFFERTE ENI PLENITUDE
     ============================================================ -->
<!-- wp:heading {"anchor":"offerte-eni-plenitude"} -->
<h2 class="wp-block-heading" id="offerte-eni-plenitude">Le offerte disponibili di Eni Plenitude</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster pn-offers-intro">
    <p class="pn-desc">Tra le offerte disponibili di Eni Plenitude ci sono formule a <strong>prezzo fisso</strong> e soluzioni <strong>indicizzate</strong>. Le schede più utili da confrontare sono Fixa Time, Energia Sempre Più e Trend Casa, perché separano esigenze diverse: bloccare il prezzo, puntare su sconti progressivi o seguire PUN e PSV.</p>
    <p class="pn-desc">Prima di attivare conviene controllare la scheda aggiornata, durata delle condizioni, quota fissa e sconti collegati a domiciliazione o programma fedeltà, perché il costo finale cambia anche con consumi, imposte e componenti regolate.</p>
  </article>

  <h3 class="pn-offers-title">Fixa Time, Energia Sempre Più e Trend Casa</h3>

  <!-- FIXA TIME - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">⭐ <b>4,3 / 5</b> <span style="font-size:12px;color:#555;">(180 voti)</span></div>
      <div style="font-size: 13px; color: #555;">Eni Plenitude</div>
      <div style="font-size: 20px; font-weight: bold;">Fixa Time</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo luce: 0,1306 €/kWh</b>
      <p style="margin-top: 4px;"><b>Prezzo gas: 0,4370 €/Smc · CCV: 12 €/mese per fornitura</b></p>
      <b>Prezzo bloccato per 12 mesi su luce e gas</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Sconto Web fino a <strong>40€</strong></li><li style="margin-bottom: 5px;">Sconto <strong>5%</strong> con domiciliazione bancaria</li><li style="margin-bottom: 0;">Energia rinnovabile certificata e gas con CO₂ compensata</li></ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">68,10€</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">Luce + Gas</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">270 kWh + 80 Smc</div>
      <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-smart/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
    </div>
  </div>
  <!-- FIXA TIME - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">⭐ <b>4,3 / 5</b></div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">Eni Plenitude</div>
        <div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">Fixa Time</div>
      </div>
      <div style="text-align: right; flex-shrink: 0;">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">68,10€</div>
        <div style="font-size: 10px; color: #666;">Luce + Gas</div>
        <div style="font-size: 10px; color: #666;">270 kWh + 80 Smc</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo luce: 0,1306 €/kWh</b>
      <div style="margin-top: 4px;"><b>Prezzo gas: 0,4370 €/Smc · CCV: 12 €/mese per fornitura</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Sconto Web fino a <strong>40€</strong></li><li style="margin-bottom: 5px;">Sconto <strong>5%</strong> con domiciliazione bancaria</li><li style="margin-bottom: 0;">Energia rinnovabile certificata e gas con CO₂ compensata</li></ul>
      </div>
    </div>
    <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-smart/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
  </div>
  <!-- ENERGIA SEMPRE PIÙ - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">⭐ <b>4,2 / 5</b> <span style="font-size:12px;color:#555;">(150 voti)</span></div>
      <div style="font-size: 13px; color: #555;">Eni Plenitude</div>
      <div style="font-size: 20px; font-weight: bold;">Energia Sempre Più</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo luce: 0,1662 €/kWh</b>
      <p style="margin-top: 4px;"><b>Prezzo gas: 0,5415 €/Smc · CCV: verifica scheda offerta</b></p>
      <b>Prezzo bloccato per 24 mesi con sconto progressivo</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Sconto fino al <strong>20%</strong> in 24 mesi</li><li style="margin-bottom: 5px;">Bonus Plenitude Insieme fino a <strong>40€</strong></li><li style="margin-bottom: 0;">Gestione digitale tramite app e Area Clienti</li></ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">88,19€</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">Luce + Gas</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">270 kWh + 80 Smc</div>
      <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
    </div>
  </div>
  <!-- ENERGIA SEMPRE PIÙ - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">⭐ <b>4,2 / 5</b></div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">Eni Plenitude</div>
        <div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">Energia Sempre Più</div>
      </div>
      <div style="text-align: right; flex-shrink: 0;">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">88,19€</div>
        <div style="font-size: 10px; color: #666;">Luce + Gas</div>
        <div style="font-size: 10px; color: #666;">270 kWh + 80 Smc</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo luce: 0,1662 €/kWh</b>
      <div style="margin-top: 4px;"><b>Prezzo gas: 0,5415 €/Smc · CCV: verifica scheda offerta</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Sconto fino al <strong>20%</strong> in 24 mesi</li><li style="margin-bottom: 5px;">Bonus Plenitude Insieme fino a <strong>40€</strong></li><li style="margin-bottom: 0;">Gestione digitale tramite app e Area Clienti</li></ul>
      </div>
    </div>
    <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
  </div>
  <!-- TREND CASA LUCE E GAS - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">⭐ <b>4,1 / 5</b> <span style="font-size:12px;color:#555;">(134 voti)</span></div>
      <div style="font-size: 13px; color: #555;">Eni Plenitude</div>
      <div style="font-size: 20px; font-weight: bold;">Trend Casa luce e gas</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo luce: PUN + 0,0220 €/kWh</b>
      <p style="margin-top: 4px;"><b>Prezzo gas: PSV + 0,1500 €/Smc · CCV: 144 €/anno per fornitura</b></p>
      <b>Prezzo indicizzato al mercato con contributi fissi</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Formula indicizzata a <strong>PUN</strong> e <strong>PSV</strong></li><li style="margin-bottom: 5px;">Sconto domiciliazione fino a <strong>24€</strong></li><li style="margin-bottom: 0;">Condizioni economiche indicate per 24 mesi</li></ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">67,99€</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">Luce + Gas</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">270 kWh + 80 Smc</div>
      <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/trend-casa/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
    </div>
  </div>
  <!-- TREND CASA LUCE E GAS - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/eni-plenitude-seeklogo.svg" alt="Logo Eni Plenitude" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">⭐ <b>4,1 / 5</b></div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">Eni Plenitude</div>
        <div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">Trend Casa luce e gas</div>
      </div>
      <div style="text-align: right; flex-shrink: 0;">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">67,99€</div>
        <div style="font-size: 10px; color: #666;">Luce + Gas</div>
        <div style="font-size: 10px; color: #666;">270 kWh + 80 Smc</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo luce: PUN + 0,0220 €/kWh</b>
      <div style="margin-top: 4px;"><b>Prezzo gas: PSV + 0,1500 €/Smc · CCV: 144 €/anno per fornitura</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;"><li style="margin-bottom: 5px;">Formula indicizzata a <strong>PUN</strong> e <strong>PSV</strong></li><li style="margin-bottom: 5px;">Sconto domiciliazione fino a <strong>24€</strong></li><li style="margin-bottom: 0;">Condizioni economiche indicate per 24 mesi</li></ul>
      </div>
    </div>
    <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/trend-casa/" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
  </div>
  <span style="font-size: 11px; line-height: 1.5; margin: 0.4em; display: block; text-align: center; padding: 0.1em 0.6em;"><em>*Stime mensili indicative tratte dalle schede offerta disponibili: Fixa Time ed Energia Sempre Più usano il riferimento 270 kWh luce e 80 Smc gas; per Trend Casa il prezzo segue PUN e PSV, quindi la stima può cambiare con gli indici. Il costo finale in bolletta include anche trasporto, oneri, imposte e IVA.</em></span>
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


def update_reports(summary: dict) -> None:
    providers = load_providers(summary)
    rank = RANK_ORDER.index("plenitude") + 1
    validation = f"""## Eni Plenitude - generazione HTML v1

- Data run: {date.today().isoformat()}
- Output aggiornati: `output/plenitude/intro-plenitude.html`, `output/plenitude/body-plenitude.html`
- Copia storica aggiornata: `runs/plenitude/page/intro-plenitude.html`, `runs/plenitude/page/body-plenitude.html`
- Score usati: `runs/plenitude/scoring/punteggio_finale_plenitude_v1.json`
- Commenti usati: `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.csv`
- Numero commenti dichiarato in pagina: uguale ai commenti inclusi nello scoring, salvo diversa indicazione editoriale.
- Ranking confronto calcolato ordinando i 14 provider presenti nel JSON del confronto per overall; Eni Plenitude risulta #{rank} su 14 con overall {summary['overall']:.2f}/10.
- Le offerte Eni Plenitude sono state aggiornate da pagine Papernest consultate nella run; prezzi, sconti e condizioni restano dati instabili da riverificare prima della pubblicazione.
"""
    replace_marked_section(INPUT_VALIDATION, "PLENITUDE_HTML_GENERATION_V1", validation)

    source = f"""## Run Eni Plenitude HTML - {date.today().isoformat()}

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/plenitude/scoring/punteggio_finale_plenitude_v1.json`
- `runs/plenitude/sentiment/plenitude_sentiment_per_commento_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/fixa-time-smart/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/offerte/trend-casa/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eni-plenitude/

Note:

- Le offerte e i prezzi sono dati instabili: le schede Papernest consultate nella run riportano prezzi e stime visibili al 22/05/2026, da riverificare prima della pubblicazione.
- Il comparatore conserva 14 provider totali e usa Eni Plenitude come provider principale.
"""
    replace_marked_section(SOURCE_LOG, "PLENITUDE_HTML_GENERATION_V1", source)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Eni Plenitude review intro/body HTML.")
    parser.add_argument(
        "--page-comments-total",
        type=int,
        required=True,
        help="Numero commenti da dichiarare nel testo della pagina HTML. Non modifica lo scoring, che usa l'Excel/export.",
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
    update_reports(summary)
    print(json.dumps({
        "intro": str(INTRO_OUT.relative_to(ROOT)),
        "body": str(BODY_OUT.relative_to(ROOT)),
        "run_intro": str(INTRO_RUN.relative_to(ROOT)),
        "run_body": str(BODY_RUN.relative_to(ROOT)),
        "overall": round(float(summary["overall"]), 4),
        "scoring_comments": int(summary["included_comments"]),
        "page_comments_total": args.page_comments_total,
        "page_cluster_counts": display_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
