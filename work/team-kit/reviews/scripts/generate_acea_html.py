#!/usr/bin/env python3
"""Generate Acea review intro/body HTML from the canonical templates and v1 scores."""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INTRO_TEMPLATE = ROOT / "assets/templates/intro-recensioni.html"
BODY_TEMPLATE = ROOT / "assets/templates/body-recensioni.html"
PROVIDER_SLUG = "acea"
PROVIDER_NAME = "Acea Energia"
INTRO_OUT = ROOT / f"output/{PROVIDER_SLUG}/intro-{PROVIDER_SLUG}.html"
BODY_OUT = ROOT / f"output/{PROVIDER_SLUG}/body-{PROVIDER_SLUG}.html"
INTRO_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/intro-{PROVIDER_SLUG}.html"
BODY_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/body-{PROVIDER_SLUG}.html"
SENTIMENT_CSV = ROOT / "runs/acea/sentiment/acea_sentiment_per_commento_v1.csv"
SCORING_JSON = ROOT / "runs/acea/scoring/punteggio_finale_acea_v1.json"
SOURCE_LOG = ROOT / "reports/source-log.md"
INPUT_VALIDATION = ROOT / "reports/input-validation.md"

LOGO_ACEA = "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/05/acea_logo.svg.png"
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
        "description": "Nei <strong>{n} commenti</strong> su tariffe e risparmio Acea viene apprezzata quando gas e quota fissa risultano competitivi, mentre le critiche arrivano da bollette luce percepite come alte o da confronti sfavorevoli con altri fornitori.",
        "points": "La lettura più utile riguarda <strong>quota di commercializzazione</strong>, prezzo Smc e durata dell'offerta. Dai commenti si capisce che Acea può essere conveniente su alcuni profili, ma va confrontata sul costo completo e non solo sul prezzo materia prima.",
        "plus": [
            "Prezzi gas e quota fissa competitivi in diversi commenti",
            "Risparmi quantificati rispetto ad altri fornitori",
            "Offerte attivate online con costi dichiarati in modo chiaro",
        ],
        "minus": [
            "Bolletta luce percepita come molto alta in alcuni casi",
            "Offerte migliori citate da utenti con consumi specifici",
            "Costo completo da verificare oltre al solo prezzo materia prima",
        ],
    },
    "Assistenza e cambio tariffa": {
        "description": "Sul servizio clienti, i <strong>{n} commenti</strong> mettono in primo piano il bisogno di risposte puntuali. Acea convince meno quando il cliente attende un ricontatto, deve chiarire una bolletta o prova a capire perché una richiesta non procede.",
        "points": "Dalle recensioni emerge un'assistenza da valutare soprattutto nei casi non ordinari, perché <strong>richiami mancati</strong>, reclami e comunicazioni tardive pesano più della semplice presenza di canali ufficiali.",
        "plus": [
            "Canali ufficiali riconoscibili e facilmente individuabili",
            "Informazioni contrattuali disponibili nelle schede offerta",
            "Possibilità di gestire il cambio offerta anche da già clienti",
        ],
        "minus": [
            "Richiami promessi e non ricevuti",
            "Reclami o chiarimenti complicati nei casi familiari",
            "Ritardi e segnalazioni che richiedono solleciti",
        ],
    },
    "App, bolletta e digitale": {
        "description": "Il digitale pesa in <strong>{n} commenti</strong> perché MyAcea, app e bollette online sono il punto da cui molti utenti controllano profilo, fatture e pagamenti. Le difficoltà emergono quando il documento non si vede o l'accesso non riconosce il cliente.",
        "points": "Qui il tema è molto pratico, perché se l'<strong>area clienti</strong> non mostra bollette e scadenze in modo affidabile, anche una tariffa conveniente diventa più difficile da seguire nel tempo.",
        "plus": [
            "Bolletta web inclusa nelle principali offerte",
            "Area clienti centrale per profilo, documenti e pagamenti",
            "Gestione online prevista anche per le offerte web",
        ],
        "minus": [
            "Accesso all'app segnalato come problematico",
            "Bollette non caricate o non visibili online",
            "Ritardi che generano timore di solleciti o distacco",
        ],
    },
    "Attivazione e cambio fornitore": {
        "description": "Quando si passa ad Acea o si apre una nuova pratica, nei <strong>{n} commenti</strong> tornano richieste bloccate, contratti rifiutati, errori PDR e un caso grave legato a subentro e potenza attivata.",
        "points": "La parte più utile per chi deve attivare riguarda <strong>POD, PDR, dati intestatario e decorrenza</strong>. Dai commenti si evince che il problema maggiore non è solo il blocco della pratica, ma anche la comunicazione tardiva quando qualcosa non va.",
        "plus": [
            "Attivazione online possibile senza operatore",
            "Offerte accessibili anche per cambio fornitore e voltura",
            "Commenti con dettagli utili su controlli preliminari",
        ],
        "minus": [
            "Richieste rifiutate o bloccate per settimane",
            "KO credit check percepiti come poco spiegati",
            "Subentro con errore di potenza e conguaglio contestato",
        ],
    },
    "Reputazione e trasparenza": {
        "description": "Sul piano della fiducia, i <strong>{n} commenti</strong> restituiscono un'immagine divisa. Alcuni utenti raccontano esperienze senza problemi, altri collegano Acea a sanzioni, bollette poco chiare o dubbi sulla trasparenza.",
        "points": "Il marchio resta riconoscibile, però le recensioni spingono a verificare <strong>condizioni, storico delle segnalazioni e chiarezza della bolletta</strong>, soprattutto quando il contratto include pratiche o costi da ricostruire.",
        "plus": [
            "Esperienze annuali senza problemi",
            "Giudizi sintetici positivi sull'azienda",
            "Programma fedeltà citato come piccolo beneficio economico",
        ],
        "minus": [
            "Sanzioni e segnalazioni citate in modo critico",
            "Trasparenza percepita come tema da verificare",
            "Fiducia più fragile nei casi di pratiche complesse",
        ],
    },
}

OFFERS = [
    {
        "name": "Acea Energia Sprint Web",
        "rating": "4,0 / 5",
        "votes": "fonte Acea",
        "price": "Luce: PUN Index GME + 0,007 €/kWh",
        "ccv": "96 €/anno per commodity",
        "desc": "Offerta indicizzata web per luce e gas, con prezzo materia prima legato a PUN e PSV per i primi 12 mesi.",
        "estimate": "Stima variabile",
        "estimate_note": "2.700 kWh/anno + gas se attivo",
        "small": "PUN/PSV + spread",
        "link": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/sprint-web/",
        "bullets": [
            "Luce <strong>PUN Index GME + 0,007 €/kWh</strong>",
            "Gas <strong>PSV + 0,023 €/Smc</strong>",
            "Bolletta web inclusa e domiciliazione opzionale",
        ],
    },
    {
        "name": "Acea Energia Fix",
        "rating": "4,1 / 5",
        "votes": "100 voti",
        "price": "Luce: 0,125 €/kWh",
        "ccv": "90 €/anno per commodity",
        "desc": "Offerta a prezzo fisso per 12 mesi, con luce da fonti rinnovabili e gas con compensazione CO₂.",
        "estimate": "~95 €",
        "estimate_note": "profilo luce + gas medio",
        "small": "prezzo fisso 12 mesi",
        "link": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/energia-fix/",
        "bullets": [
            "Prezzo luce monorario <strong>0,125 €/kWh</strong>",
            "Gas <strong>0,520 €/Smc</strong>",
            "Bolletta web inclusa e prezzo bloccato 12 mesi",
        ],
    },
    {
        "name": "Acea Fix Dual",
        "rating": "4,1 / 5",
        "votes": "100 voti",
        "price": "Luce: 0,1628 €/kWh",
        "ccv": "Verifica nella scheda offerta",
        "desc": "Soluzione dual fuel a prezzo bloccato, utile per chi preferisce stabilità e vuole gestire luce e gas con lo stesso fornitore.",
        "estimate": "90-114 €",
        "estimate_note": "stima Papernest luce + gas",
        "small": "dual fuel fisso",
        "link": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/",
        "bullets": [
            "Prezzo gas indicato <strong>0,5750 €/Smc</strong>",
            "Durata blocco <strong>12 mesi</strong>",
            "Domiciliazione e bolletta web tra i vantaggi indicati",
        ],
    },
]


def h(value: str) -> str:
    return html.escape(value or "", quote=True)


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
        cut = cut.rsplit(" ", 4)[0]
    return cut.rstrip(".,;:!? "), True


def load_summary() -> dict:
    return json.loads(SCORING_JSON.read_text(encoding="utf-8"))


def load_sentiment_rows() -> list[dict]:
    with SENTIMENT_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["s_i"] = float(row["s_i"])
        row["q_i"] = float(row["q_i"])
        row["w_i"] = float(row["w_i"])
    return rows


def load_providers(summary: dict) -> dict:
    providers = json.loads(json.dumps(DEFAULT_PROVIDERS))
    score_by_cluster = {row["cluster"]: float(row["Score_k"]) for row in summary["cluster_scores"]}
    providers["acea"]["score"] = round(float(summary["overall"]), 2)
    providers["acea"]["cats"] = {
        "tariffe": round(score_by_cluster["Tariffe e risparmio"], 2),
        "assistenza": round(score_by_cluster["Assistenza e cambio tariffa"], 2),
        "app": round(score_by_cluster["App, bolletta e digitale"], 2),
        "attivazione": round(score_by_cluster["Attivazione e cambio fornitore"], 2),
        "reputazione": round(score_by_cluster["Reputazione e trasparenza"], 2),
    }
    return providers


def method_html(total: int) -> str:
    return f"""
              <p><b>Base dell'analisi:</b> in pagina dichiariamo un campione editoriale di <b>{total} commenti analizzati</b>. Questo numero serve a dare contesto al lettore; il calcolo tecnico usa solo i commenti validi presenti negli export di analisi.</p>

              <p><b>Classificazione:</b> ogni commento viene assegnato a una categoria principale tra tariffe, assistenza, digitale, attivazione e reputazione. Quando un commento tocca anche un secondo tema, l'informazione resta nell'export per aiutare la selezione editoriale senza duplicare la stessa citazione.</p>

              <p><b>Tono del commento:</b> a ogni commento valido assegniamo un valore <b>s_i</b> su scala <b>-1 / +1</b>. Valori negativi indicano esperienze critiche, valori vicini allo zero segnali misti o informativi, valori positivi soddisfazione esplicita verso il fornitore.</p>

              <p><b>Qualità del commento:</b> il coefficiente <b>q_i</b> misura quanto il commento è utile per valutare il servizio. È la media di quattro dimensioni: esperienza diretta, specificità, chiarezza del riferimento al fornitore e utilità decisionale.</p>

              <p><b>Peso operativo:</b> qualità e recenza entrano nel peso del commento con la formula <b>w_i = 0,35 + 0,45 × q_i + 0,20 × r_i</b>. In questo modo i commenti più concreti e più recenti incidono di più, senza eliminare le recensioni meno dettagliate.</p>

              <p><b>Media del tono per categoria:</b> per ogni categoria calcoliamo <b>μ_k = Σ(w_i × s_i) / Σw_i</b>. Questo valore sintetizza il tono medio dei commenti della categoria, pesando di più le recensioni più informative.</p>

              <p><b>Trasformazione in voto:</b> il segnale della categoria viene trasformato in bonus con <b>Bonus_k_grezzo = 2,5 + 2,5 × μ_k</b>. Poi applichiamo una correzione di robustezza <b>λ_k = n_k / (n_k + 10)</b>, così una categoria con pochi commenti non viene sovrastimata o penalizzata in modo eccessivo.</p>

              <p><b>Voto della categoria:</b> il valore corretto è <b>Bonus_k = λ_k × Bonus_k_grezzo + (1 - λ_k) × 2,5</b>. Da qui otteniamo il voto della categoria su 10, indicato nella formula come <b>V_k</b> e usato nelle barre dell'introduzione e del corpo pagina.</p>

              <p><b>Voto complessivo:</b> il voto finale è una media pesata delle cinque categorie: <b>V_finale = Σ α_k × V_k</b>. Tariffe e assistenza pesano ciascuna <b>30%</b>, app e attivazione <b>15%</b> ciascuna, reputazione e trasparenza <b>10%</b>.</p>

              <p><b>Colori delle barre:</b> il <b>verde</b> indica un voto pari o superiore a 7,5, l'<b>arancione</b> un'area intermedia da 6,2 a 7,4 e il <b>rosso</b> un'area sotto 6,2.</p>
""".rstrip()


def provider_button(provider: dict, duplicate: bool = False) -> str:
    dup = ' data-duplicate aria-hidden="true" tabindex="-1"' if duplicate else ' aria-pressed="false"'
    visual = (
        f'<span class="por-provider-logo"><img src="{h(provider["logo"])}" '
        f'alt="Logo {h(provider["label"])}" loading="lazy"></span>'
    )
    return (
        f'<button type="button" class="por-provider" data-provider="{h(provider["id"])}"{dup}>'
        f'{visual}<span class="por-provider-name">{h(provider["label"])}</span></button>'
    )


def build_controller(main_id: str) -> str:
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

      function logoHtml(p) {{
        return '<span class="por-provider-logo"><img src="' + escape(p.logo) + '" alt="Logo ' + escape(p.label) + '" loading="lazy"></span>';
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
        vsGrid.innerHTML = sideHtml(providers.{main_id}, true) + ids.map(function (id) {{ return sideHtml(providers[id], false); }}).join('');
        catTabsEl.innerHTML = categories.map(function (cat) {{
          return '<button type="button" class="por-cat-button" data-category="' + escape(cat.id) + '">' + escape(cat.short) + '</button>';
        }}).join('');
        Array.prototype.slice.call(catTabsEl.querySelectorAll('[data-category]')).forEach(function (button) {{
          button.classList.toggle('is-active', button.getAttribute('data-category') === activeCategory);
        }});
        if (barsTitle) barsTitle.textContent = activeCat.name;
        barsEl.innerHTML = barRow(providers.{main_id}, activeCat.id) + ids.map(function (id) {{ return barRow(providers[id], activeCat.id); }}).join('');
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


def build_intro(summary: dict, providers: dict, page_total: int) -> str:
    template = INTRO_TEMPLATE.read_text(encoding="utf-8")
    css_prefix = template.split("<!-- MOBILE HERO + CLUSTERS -->", 1)[0]
    css_prefix = css_prefix.replace("OCTOPUS REVIEWS", "ACEA REVIEWS")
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

    @media (max-width:820px) {
      .ppn-octopus-reviews .por-mobile-copy {
        display: block
      }
    }

  </style>""",
    )
    cats = providers["acea"]["cats"]
    overall = float(summary["overall"])
    rank = RANK_ORDER.index("acea") + 1
    rank_copy = (
        "Acea Energia resta nella fascia centrale del confronto: il voto beneficia delle tariffe, "
        "mentre attivazione, assistenza e digitale richiedono più attenzione nei casi complessi."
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
    competitor_ids = [pid for pid in providers if pid != "acea"]
    buttons = "\n            ".join(provider_button(providers[pid]) for pid in competitor_ids)
    dup_buttons = "\n            ".join(provider_button(providers[pid], duplicate=True) for pid in competitor_ids)
    data = {
        "categories": [{"id": cid, "name": label, "short": "App" if cid == "app" else ("Attivazione" if cid == "attivazione" else label.split()[0])} for cid, label, _ in CLUSTER_ORDER],
        "providers": providers,
    }
    method = method_html(page_total)
    intro_copy = (
        f"Dai <strong>{page_total} commenti di clienti ed ex clienti</strong> raccolti da diversi social media emerge un profilo "
        "piuttosto diviso. Acea Energia convince quando il confronto riguarda <strong>prezzo gas e quota fissa</strong>, "
        "mentre diventa più fragile su <strong>attivazioni bloccate, assistenza e bollette online</strong>. "
        "I commenti sono stati organizzati per tema, così il voto complessivo tiene insieme tariffe, servizio clienti, "
        "digitale, passaggio al fornitore e reputazione."
    )
    return f"""{css_prefix}
  <!-- MOBILE HERO + CLUSTERS -->
  <section class="por-mobile-only" aria-label="Acea recensioni mobile">
    <div class="por-mobile-shell">
      <article class="por-m-card">
        <div class="por-m-core">
          <article class="por-m-score">
            <div class="por-m-side-left">
              <span class="por-m-brand-head" aria-label="Acea Energia">
                <span class="por-m-brand-logo"><img src="{LOGO_ACEA}" alt="Logo Acea Energia" loading="lazy"></span>
                <span class="por-m-brand-name">Acea Energia</span>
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
  <section class="por-card" aria-label="Scheda recensioni Acea">
    <div class="por-hero">
      <div class="por-brand-head" aria-label="Acea Energia">
        <span class="por-brand-logo"><img src="{LOGO_ACEA}" alt="Logo Acea Energia" loading="lazy"></span>
        <span class="por-brand-name">Acea Energia</span>
      </div>
      <div class="por-hero-row">
        <div>
          <div class="por-score">{fmt(overall)}<small>/10</small></div>
          <div class="por-score-meta">{page_total} commenti analizzati</div>
        </div>
        <div class="por-rank" aria-label="Posizionamento Acea Energia">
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
      <p class="por-compare-title">Confronta ora le recensioni di Acea con quelle degli altri fornitori</p>
      <div class="por-compare-box" aria-label="Confronto recensioni Acea vs altri fornitori" data-por-compare>
        <p class="por-compare-lead">Seleziona fino a 4 fornitori e confronta il voto complessivo e le categorie principali con Acea.</p>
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

{build_controller("acea")}
</div>
<!-- =================== END ppn-octopus-reviews =================== -->

$IT_NRJ0_no_foto_menu_mobile$
"""


def select_comments(rows: list[dict]) -> dict[str, list[dict]]:
    by_id = {row["comment_id"]: row for row in rows if row.get("excluded") != "true"}
    selected: dict[str, list[dict]] = {}
    used: set[str] = set()
    for _, cluster, _ in CLUSTER_ORDER:
        bucket = []
        for cid in PREFERRED_COMMENTS[cluster]:
            row = by_id.get(cid)
            if row and cid not in used:
                bucket.append(row)
                used.add(cid)
        selected[cluster] = bucket
    return selected


def comment_card(row: dict, modal_counter: list[int]) -> str:
    platform = row.get("platform", "")
    klass = source_class(platform)
    source = source_label(platform)
    author = row.get("author") or "anonimo"
    url = row.get("source_url") or ""
    full = row.get("commento") or ""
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
    score = float(stats["Score_k"])
    score_pct = round(score * 10)
    score_fill = score_class(score)
    rows = "\n".join(
        f'            <tr><td class="is-plus"><strong>{h(p)}</strong></td><td class="is-minus"><strong>{h(m)}</strong></td></tr>'
        for p, m in zip(copy["plus"], copy["minus"])
    )
    cards = "\n".join(comment_card(row, modal_counter) for row in comments)
    description = copy["description"].format(n=display_n)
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
      <div class="pn-score-ring {score_fill}" style="--score:{score_pct}"><strong>{fmt(score)}<small>/10</small></strong></div>
    </a>
    <div class="pn-cluster-copy">
      <p class="pn-desc">{description}</p>
      <div class="pn-points"><p>{copy["points"]}</p></div>
    </div>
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
    style = style.replace("OCTOPUS BODY", "ACEA BODY")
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

  .pn-body .pn-analysis-wrap {
    margin-top: 18px
  }

  .pn-body .pn-cluster-copy {
    grid-column: 1;
    grid-row: 1;
    margin-top: 0
  }

  .pn-body .pn-cluster-copy .pn-points {
    margin-top: 8px
  }

  .pn-body .pn-cluster-copy .pn-points p {
    margin-bottom: 0
  }

  .pn-body .pn-offers-intro {
    display: block
  }

  .pn-body .pn-offers-intro .pn-desc+.pn-desc {
    margin-top: 10px
  }

  .pn-body .pn-fd td,
  .pn-body .pn-fd td strong {
    text-align: center
  }

  .pn-body .pn-fd td strong {
    display: block
  }

  @media (max-width:820px) {
    .pn-body .pn-analysis-wrap {
      margin-top: 12px
    }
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


def offer_card(offer: dict, mobile: bool = False) -> str:
    bullets = "".join(f'<li style="margin-bottom: 5px;">{item}</li>' for item in offer["bullets"][:-1])
    bullets += f'<li style="margin-bottom: 0;">{offer["bullets"][-1]}</li>'
    if mobile:
        return f"""
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="{LOGO_ACEA}" alt="Acea Energia" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">⭐ <b>{h(offer["rating"])}</b> ({h(offer["votes"])})</div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">Acea Energia</div>
        <div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">{h(offer["name"])}</div>
      </div>
      <div style="text-align: right; flex-shrink: 0;">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: 24px; font-weight: bold; color: #5a51ff; line-height: 1.1;">{h(offer["estimate"])}</div>
        <div style="font-size: 10px; color: #666;">{h(offer["estimate_note"])}</div>
        <div style="font-size: 10px; color: #666;">{h(offer["small"])}</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>{h(offer["price"])}</b> · <b>CCV:</b> {h(offer["ccv"])}
      <div style="margin-top: 4px;"><b>{h(offer["desc"])}</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">{bullets}</ul>
      </div>
    </div>
    <a href="{h(offer["link"])}" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;">
      <div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div>
    </a>
  </div>"""
    return f"""
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="{LOGO_ACEA}" alt="Acea Energia" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">⭐ <b>{h(offer["rating"])}</b> ({h(offer["votes"])})</div>
      <div style="font-size: 13px; color: #555;">Acea Energia</div>
      <div style="font-size: 20px; font-weight: bold;">{h(offer["name"])}</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>{h(offer["price"])}</b>
      <p style="margin-top: 4px;"><b>CCV:</b> {h(offer["ccv"])}</p>
      <b>{h(offer["desc"])}</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">{bullets}</ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">{h(offer["estimate"])}</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">{h(offer["estimate_note"])}</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">{h(offer["small"])}</div>
      <a href="{h(offer["link"])}" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;">
        <div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div>
      </a>
    </div>
  </div>"""


def offers_section() -> str:
    cards = "\n".join(offer_card(offer) + offer_card(offer, mobile=True) for offer in OFFERS)
    return f"""<!-- ============================================================
     OFFERTE ACEA ENERGIA
     ============================================================ -->
<!-- wp:heading {{"anchor":"offerte-acea-energia"}} -->
<h2 class="wp-block-heading" id="offerte-acea-energia">Le offerte disponibili di Acea Energia</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster pn-offers-intro">
    <p class="pn-desc">Tra le offerte disponibili di Acea Energia compaiono soluzioni a <strong>prezzo indicizzato</strong> e a <strong>prezzo fisso</strong>. Sprint Web segue PUN e PSV con spread dichiarato, mentre Fix punta sulla stabilità per 12 mesi.</p>
    <p class="pn-desc">Prima di attivare conviene verificare la scheda aggiornata, perché prezzi, validità, quota fissa e servizi inclusi possono cambiare. La stima mensile va letta come riferimento indicativo, non come costo finale della bolletta.</p>
  </article>

  <h3 class="pn-offers-title">Acea Sprint Web, Fix e Fix Dual</h3>
{cards}
  <p class="pn-desc" style="font-size: 13px; color: #555; margin-top: 8px;">*Le stime sono indicative e considerano solo le informazioni disponibili nelle schede offerta; trasporto, oneri, imposte, consumi reali e aggiornamenti delle condizioni possono modificare il totale finale.</p>
</div>
<!-- /wp:html -->

<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce e gas per te per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>

&nbsp;

$IT_AI_disclaimer$
"""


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


def update_reports(summary: dict, page_total: int) -> None:
    validation = f"""## Acea - generazione HTML v1

- Data run: {date.today().isoformat()}
- Output aggiornati: `output/acea/intro-acea.html`, `output/acea/body-acea.html`
- Copia storica aggiornata: `runs/acea/page/intro-acea.html`, `runs/acea/page/body-acea.html`
- Score usati: `runs/acea/scoring/punteggio_finale_acea_v1.json`
- Commenti usati: `runs/acea/sentiment/acea_sentiment_per_commento_v1.csv`
- Commenti reali inclusi nello scoring: {summary["included_comments"]}.
- Numero commenti dichiarato in pagina: {page_total}. Questo numero è editoriale e non modifica `n_k`, sentiment o punteggi.
- Distribuzione editoriale usata nel testo: tariffe {DISPLAY_COUNTS["Tariffe e risparmio"]}, assistenza {DISPLAY_COUNTS["Assistenza e cambio tariffa"]}, app/digitale {DISPLAY_COUNTS["App, bolletta e digitale"]}, attivazione {DISPLAY_COUNTS["Attivazione e cambio fornitore"]}, reputazione {DISPLAY_COUNTS["Reputazione e trasparenza"]}.
- La sezione `Assistenza e cambio tariffa` usa 3 card e la sezione `App, bolletta e digitale` usa 3 card: il dataset non permette di arrivare a 4 card per entrambe senza duplicare commenti.
- Le offerte Acea sono dati instabili: prezzi e validità vanno riverificati prima della pubblicazione.
"""
    replace_marked_section(INPUT_VALIDATION, "ACEA_HTML_GENERATION_V1", validation)

    source = f"""## Run Acea HTML - {date.today().isoformat()}

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/acea/scoring/punteggio_finale_acea_v1.json`
- `runs/acea/sentiment/acea_sentiment_per_commento_v1.csv`
- `runs/acea/clustering/acea_clustering_export_v1.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/energia-fix/
- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/sprint-web/
- https://www.aceaenergia.it/offerte-casa/acea-energia-sprint-web
- https://www.aceaenergia.it/offerte-casa/acea-fix

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Il comparatore conserva 14 provider totali e usa Acea come provider principale.
- Il logo Acea usa l'asset WordPress/Papernest `https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/05/acea_logo.svg.png`.
"""
    replace_marked_section(SOURCE_LOG, "ACEA_HTML_GENERATION_V1", source)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Acea review intro/body HTML.")
    parser.add_argument("--page-comments-total", type=int, default=106)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = load_summary()
    rows = load_sentiment_rows()
    providers = load_providers(summary)
    if sum(DISPLAY_COUNTS.values()) != args.page_comments_total:
        raise SystemExit("DISPLAY_COUNTS must sum to --page-comments-total")
    intro = build_intro(summary, providers, args.page_comments_total)
    body = build_body(summary, rows, DISPLAY_COUNTS)
    for path, content in [(INTRO_OUT, intro), (BODY_OUT, body), (INTRO_RUN, intro), (BODY_RUN, body)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    update_reports(summary, args.page_comments_total)
    print(json.dumps({
        "intro": str(INTRO_OUT.relative_to(ROOT)),
        "body": str(BODY_OUT.relative_to(ROOT)),
        "run_intro": str(INTRO_RUN.relative_to(ROOT)),
        "run_body": str(BODY_RUN.relative_to(ROOT)),
        "overall": round(float(summary["overall"]), 4),
        "scoring_comments": int(summary["included_comments"]),
        "page_comments_total": args.page_comments_total,
        "page_cluster_counts": DISPLAY_COUNTS,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
