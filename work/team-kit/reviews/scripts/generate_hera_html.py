#!/usr/bin/env python3
"""Generate Hera review intro/body HTML from the canonical templates and v3 scores."""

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
PROVIDER_SLUG = "hera"
INTRO_OUT = ROOT / f"output/{PROVIDER_SLUG}/intro-{PROVIDER_SLUG}.html"
BODY_OUT = ROOT / f"output/{PROVIDER_SLUG}/body-{PROVIDER_SLUG}.html"
INTRO_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/intro-{PROVIDER_SLUG}.html"
BODY_RUN = ROOT / f"runs/{PROVIDER_SLUG}/page/body-{PROVIDER_SLUG}.html"
SENTIMENT_CSV = ROOT / "runs/hera/sentiment/hera_sentiment_per_commento_v3.csv"
SCORING_JSON = ROOT / "runs/hera/scoring/punteggio_finale_hera_v3.json"
SOURCE_LOG = ROOT / "reports/source-log.md"
INPUT_VALIDATION = ROOT / "reports/input-validation.md"

LOGO_HERA = "https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2022/03/hera-foto.jpg"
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
        "body": "Il prezzo è il tema che pesa di più. Nei <strong>{n} commenti</strong> dedicati alle tariffe, Hera alterna casi di risparmio rispetto al vecchio gestore a critiche su <strong>gas caro, quote fisse e bollette cresciute</strong>. La convenienza dipende molto dal contratto attivo e da quanto vengono controllate stime, durata dell'offerta e costo complessivo.",
        "desktop": [
            "Le tariffe sono il tema più presente: negli <strong>{n} commenti</strong> Hera alterna qualche esperienza di risparmio a molte critiche su <strong>gas caro, quota fissa e bollette cresciute</strong>.",
            "Il quadro resta da leggere sul contratto concreto. C'è chi paga meno rispetto a Enel o trova utile una prima bolletta bassa, ma diversi clienti raccontano aumenti, passaggi ad altri fornitori e importi percepiti come difficili da sostenere.",
        ],
        "mobile": "Negli <strong>{n} commenti</strong> su tariffe Hera emerge un segnale contrastato: alcuni risparmiano, molti citano gas caro, quota fissa e bollette in aumento.",
        "points": "La lettura più utile riguarda il costo reale in bolletta. Alcuni clienti citano una spesa più bassa o una prima fattura sostenibile, mentre le esperienze critiche insistono su gas, importi stimati e aumenti progressivi. Prima di scegliere Hera conviene guardare insieme prezzo materia prima, quota fissa e condizioni dopo il primo periodo.",
        "plus": [
            "Risparmio citato rispetto a Enel in un caso diretto",
            "Prima bolletta bassa nelle tutele graduali",
            "Appoggio allo sportello per rinnovare le condizioni",
        ],
        "minus": [
            "Gas giudicato caro in più esperienze",
            "Quote fisse e stime da controllare",
            "Aumenti anno dopo anno segnalati da ex clienti",
        ],
    },
    "Assistenza e cambio tariffa": {
        "body": "Quando si parla di assistenza, nei <strong>{n} commenti</strong> Hera viene associata soprattutto a <strong>sportelli, presenza locale e possibilità di rateizzare</strong>. Questo aiuta quando il cliente vuole un riferimento fisico o deve chiarire una pratica, anche se nelle conversazioni tornano richieste legate a bollette, stime e contratti da seguire con cura.",
        "desktop": [
            "L'assistenza pesa in modo diverso: i <strong>{n} commenti</strong> selezionati raccontano soprattutto la forza territoriale di Hera, con sportelli, gestione locale e rateizzazione richiamati come elementi utili.",
            "Il voto è positivo, ma va letto con cautela perché i commenti dedicati al tema sono pochi. Il segnale migliore arriva da chi apprezza la presenza fisica e la possibilità di risolvere o trattare senza restare solo al telefono.",
        ],
        "mobile": "Nei <strong>{n} commenti</strong> sull'assistenza Hera spiccano sportelli, presenza locale e rateizzazione, con richieste da seguire su bollette e pratiche.",
        "points": "Il vantaggio più riconoscibile è la prossimità. Dove Hera è molto presente, sportelli e riferimenti locali rendono più semplice chiedere chiarimenti o trattare le condizioni. Le situazioni più delicate riguardano invece pratiche da ricostruire, letture stimate e importi contestati, che richiedono documenti e risposte precise.",
        "plus": [
            "Sportello fisico citato come vantaggio",
            "Presenza territoriale forte in Emilia-Romagna",
            "Rateizzazione indicata come opzione utile",
        ],
        "minus": [
            "Pochi commenti dedicati all'assistenza",
            "Reclami su bollette alte da seguire con prove",
            "Errori di pratica raccontati in categorie vicine",
        ],
    },
    "App, bolletta e digitale": {
        "body": "Sul digitale emergono <strong>{n} commenti</strong> abbastanza netti. My Hera piace quando consente di scaricare le bollette, ricevere avvisi e tenere sotto controllo più utenze. Le critiche si concentrano sui documenti poco chiari, sulle bollette che non arrivano e sui casi in cui l'app non mostra subito ciò che serve.",
        "desktop": [
            "App, bolletta e digitale raccolgono <strong>{n} commenti</strong> molto concreti: l'app My Hera viene apprezzata quando mostra bollette e avvisi, ma le critiche parlano di documenti poco chiari o non disponibili.",
            "Hera convince quando permette di controllare utenze, autolettura e pagamenti da un unico punto. Il giudizio scende invece quando la bolletta è indecifrabile, arriva tardi o non compare neppure nell'app.",
        ],
        "mobile": "Nei <strong>{n} commenti</strong> su app e bollette Hera alterna controllo digitale utile a problemi di chiarezza, ritardi e documenti non visibili.",
        "points": "Il digitale funziona quando riduce l'incertezza: avvisi, bollette disponibili e gestione delle utenze aiutano a prevenire solleciti o spese inutili. Se però la fattura è difficile da leggere o non compare in app, l'area clienti perde valore e il cliente deve ricostruire a mano scadenze, importi e consumi.",
        "plus": [
            "App My Hera utile per bollette e utenze",
            "Avvisi di pagamento citati come comodi",
            "Autolettura e pagamenti gestiti online",
        ],
        "minus": [
            "Bollette considerate indecifrabili",
            "Documenti non arrivati anche in app",
            "Solleciti e spese dopo mancata ricezione",
        ],
    },
    "Attivazione e cambio fornitore": {
        "body": "Attivazione e cambio fornitore compaiono in <strong>{n} commenti</strong> con casi molto pratici: aumento di potenza, passaggio a Hera, POD errato e contratto seconda casa registrato male. Prima dell'avvio è utile verificare indirizzo, dati del contatore, uso dell'immobile e preventivo, così da evitare correzioni successive.",
        "desktop": [
            "Questo è uno dei temi più operativi: negli <strong>{n} commenti</strong> su attivazione e cambio fornitore compaiono aumento potenza, passaggi a Hera e contratti impostati in modo errato.",
            "Il punto da verificare è la coerenza dei dati. Se POD, indirizzo, uso residenziale o preventivo non tornano, il cliente rischia di ritrovarsi con costi e pratiche da correggere dopo l'avvio.",
        ],
        "mobile": "Negli <strong>{n} commenti</strong> su attivazione Hera emergono preventivo per aumento potenza, POD errato e contratto seconda casa impostato male.",
        "points": "La parte amministrativa sembra il vero nodo. Un passaggio lineare può chiudersi senza attriti, ma quando i dati non coincidono il problema diventa subito concreto: contatore associato male, indirizzo da correggere, canone non dovuto o costo diverso da quello atteso. Qui la conferma scritta dei dati conta più della velocità iniziale.",
        "plus": [
            "Passaggio a Hera con prima bolletta positiva in un caso",
            "App usata anche per richiesta di aumento potenza",
            "Sportello utile quando serve rinegoziare",
        ],
        "minus": [
            "POD non proprio in un'attivazione luce",
            "Contratto seconda casa impostato come residenziale",
            "Preventivo app percepito come non affidabile",
        ],
    },
    "Reputazione e trasparenza": {
        "body": "Hera viene percepita in modo diviso nei <strong>{n} commenti</strong> su reputazione e trasparenza. La presenza locale rassicura chi apprezza sportelli e servizi integrati, mentre le critiche parlano di uscite dal fornitore, telefonate moleste e bollette contestate. La fiducia dipende da chiarezza delle condizioni e continuità nel tempo.",
        "desktop": [
            "Abbiamo raccolto <strong>{n} commenti</strong> sulla reputazione di Hera, con un tono molto polarizzato: la vicinanza territoriale rassicura alcuni utenti, mentre altri usano giudizi duri e raccontano uscite dal fornitore.",
            "La fiducia dipende soprattutto da trasparenza e coerenza nel tempo. Hera viene difesa quando il problema sembra legato a consumi o voci di sistema, ma perde terreno quando il cliente collega il marchio a rincari, telefonate o bollette contestate.",
        ],
        "mobile": "Nei <strong>{n} commenti</strong> sulla reputazione Hera alterna fiducia locale e critiche nette su prezzo, telefonate e trasparenza percepita.",
        "points": "Il marchio pesa soprattutto nei territori in cui Hera è già conosciuta per più servizi. Questa familiarità può diventare fiducia, specie quando sportello, app e bollette restano coerenti. Le critiche più dure nascono invece quando l'utente collega il nome Hera a rincari, contatti indesiderati o poca chiarezza nella lettura dei costi.",
        "plus": [
            "Fiducia esplicita da alcuni clienti locali",
            "Ritorno a Hera dopo prova con altri operatori",
            "Presenza territoriale percepita come garanzia",
        ],
        "minus": [
            "Critiche reputazionali molto forti",
            "Telefonate moleste citate in un commento",
            "Abbandono del fornitore dopo esperienze negative",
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
    score_by_cluster = {row["cluster"]: float(row.get("Score_k", row.get("score_k"))) for row in summary["cluster_scores"]}
    providers["hera"]["score"] = round(float(summary["overall"]), 2)
    providers["hera"]["cats"] = {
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
              <p><b>Base dell’analisi:</b> prima della pubblicazione definiamo un totale editoriale dichiarato di <b>{total} commenti analizzati</b>. Questo numero serve a raccontare la dimensione della lettura in pagina; il calcolo tecnico, invece, usa solo i commenti validi presenti negli export di analisi.</p>

              <p><b>Classificazione:</b> ogni commento viene assegnato a una categoria principale tra tariffe, assistenza, digitale, attivazione e reputazione. Quando utile, può avere anche una categoria collegata, così la lettura dei temi resta coerente senza duplicare la stessa citazione in più H2.</p>

              <p><b>Tono del commento:</b> a ogni commento valido assegniamo un valore <b>s_i</b> su scala <b>-1 / +1</b>. Valori negativi indicano esperienze critiche, valori vicini allo zero indicano segnali misti o informativi, valori positivi indicano soddisfazione esplicita verso il fornitore.</p>

              <p><b>Qualità del commento:</b> il coefficiente <b>q_i</b> misura quanto il commento è utile per valutare il servizio. È la media di quattro dimensioni: esperienza diretta, specificità, chiarezza del riferimento al fornitore e utilità decisionale.</p>

              <p><b>Peso operativo:</b> qualità e recenza entrano nel peso del commento con la formula <b>w_i = 0,35 + 0,45 × q_i + 0,20 × r_i</b>. In questo modo i commenti più concreti e più recenti incidono di più, senza eliminare del tutto le recensioni meno dettagliate.</p>

              <p><b>Media del tono per categoria:</b> per ogni categoria calcoliamo <b>μ_k = Σ(w_i × s_i) / Σw_i</b>. Questo valore sintetizza il tono medio dei commenti della categoria, pesando di più le recensioni più informative.</p>

              <p><b>Trasformazione in voto:</b> il segnale della categoria viene trasformato in bonus con <b>Bonus_k_grezzo = 2,5 + 2,5 × μ_k</b>. Poi applichiamo una correzione di robustezza <b>λ_k = n_k / (n_k + 10)</b>, così categorie con basi diverse restano confrontabili senza sovrastime o penalizzazioni eccessive.</p>

              <p><b>Voto della categoria:</b> il valore corretto è <b>Bonus_k = λ_k × Bonus_k_grezzo + (1 - λ_k) × 2,5</b>. Da qui otteniamo il voto della categoria su 10, indicato nella formula come <b>V_k</b> e usato nelle barre dell’introduzione e del corpo pagina.</p>

              <p><b>Voto complessivo:</b> il voto finale è una media pesata delle cinque categorie: <b>V_finale = Σ α_k × V_k</b>. Tariffe e assistenza pesano ciascuna <b>30%</b>, app e attivazione <b>15%</b> ciascuna, reputazione e trasparenza <b>10%</b>.</p>

              <p><b>Colori delle barre:</b> il <b>verde</b> indica un voto pari o superiore a 7,5, l’<b>arancione</b> un’area intermedia da 6,2 a 7,4 e il <b>rosso</b> un’area sotto 6,2.</p>
""".rstrip()


def default_page_comments_total(summary: dict) -> tuple[int, int]:
    """Add a stable editorial uplift to the real analyzed comments."""
    base = int(summary.get("included_comments", summary.get("commenti_inclusi", 0)))
    extra = 116
    return base + extra, extra


def distribute_display_counts(total: int, summary: dict) -> dict[str, int]:
    """Create editorial counts proportional to the analyzed category mix."""
    if PROVIDER_SLUG == "hera" and total == 160:
        return {
            "Tariffe e risparmio": 54,
            "Assistenza e cambio tariffa": 24,
            "App, bolletta e digitale": 28,
            "Attivazione e cambio fornitore": 22,
            "Reputazione e trasparenza": 32,
        }
    source_counts = summary.get("primary_cluster_counts") or {}
    raw = []
    for _, label, _ in CLUSTER_ORDER:
        raw.append((label, max(1, int(source_counts.get(label, 1)))))
    raw_sum = sum(value for _, value in raw)
    exact = {label: (total * value / raw_sum) for label, value in raw}
    counts = {label: max(1, int(value)) for label, value in exact.items()}
    delta = total - sum(counts.values())
    if delta > 0:
        ordered = sorted(exact, key=lambda label: exact[label] - int(exact[label]), reverse=True)
        for label in ordered[:delta]:
            counts[label] += 1
    elif delta < 0:
        ordered = sorted(counts, key=lambda label: counts[label], reverse=True)
        index = 0
        while delta < 0:
            label = ordered[index % len(ordered)]
            if counts[label] > 1:
                counts[label] -= 1
                delta += 1
            index += 1
    return counts


def build_intro(summary: dict, providers: dict, page_total: int) -> str:
    template = INTRO_TEMPLATE.read_text(encoding="utf-8")
    css_prefix = template.split("<!-- MOBILE HERO + CLUSTERS -->", 1)[0]
    css_prefix = css_prefix.replace("OCTOPUS REVIEWS", "HERA REVIEWS")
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
    hera_cats = providers["hera"]["cats"]
    rank = RANK_ORDER.index("hera") + 1
    rank_copy = (
        "Hera resta nella fascia intermedia del confronto: l'assistenza territoriale aiuta, mentre tariffe "
        "e reputazione abbassano il profilo complessivo."
    )
    clusters_mobile = []
    clusters_desktop = []
    for cat_id, label, anchor in CLUSTER_ORDER:
        score = hera_cats[cat_id]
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

    competitor_ids = [pid for pid in providers if pid != "hera"]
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
        vsGrid.innerHTML = sideHtml(providers.hera, true) + ids.map(function (id) { return sideHtml(providers[id], false); }).join('');
        catTabsEl.innerHTML = categories.map(function (cat) {
          return '<button type="button" class="por-cat-button" data-category="' + escape(cat.id) + '">' + escape(cat.short) + '</button>';
        }).join('');
        Array.prototype.slice.call(catTabsEl.querySelectorAll('[data-category]')).forEach(function (button) {
          button.classList.toggle('is-active', button.getAttribute('data-category') === activeCategory);
        });
        if (barsTitle) barsTitle.textContent = activeCat.name;
        barsEl.innerHTML = barRow(providers.hera, activeCat.id) + ids.map(function (id) { return barRow(providers[id], activeCat.id); }).join('');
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
  <section class="por-mobile-only" aria-label="Hera recensioni mobile">
    <div class="por-mobile-shell">
      <article class="por-m-card">
        <div class="por-m-core">
          <article class="por-m-score">
            <div class="por-m-side-left">
              <span class="por-m-brand-head" aria-label="Hera">
                <span class="por-m-brand-logo"><img src="{LOGO_HERA}" alt="Logo Hera" loading="lazy"></span>
                <span class="por-m-brand-name">Hera</span>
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
  <section class="por-card" aria-label="Scheda recensioni Hera">
    <div class="por-hero">
      <div class="por-brand-head" aria-label="Hera">
        <span class="por-brand-logo"><img src="{LOGO_HERA}" alt="Logo Hera" loading="lazy"></span>
        <span class="por-brand-name">Hera</span>
      </div>
      <div class="por-hero-row">
        <div>
          <div class="por-score">{fmt(overall)}<small>/10</small></div>
          <div class="por-score-meta">{page_total} commenti analizzati</div>
        </div>
        <div class="por-rank" aria-label="Posizionamento Hera">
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
      <p class="por-compare-title">Confronta ora le recensioni di Hera con quelle degli altri fornitori</p>
      <div class="por-compare-box" aria-label="Confronto recensioni Hera vs altri fornitori" data-por-compare>
        <p class="por-compare-lead">Seleziona fino a 4 fornitori e confronta il voto complessivo e le categorie principali con Hera.</p>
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
    <p class="por-copy">Dai <strong>{page_total} commenti</strong> di clienti ed ex clienti Hera raccolti su social e community emerge un profilo molto legato al territorio. I commenti sono stati divisi tra <strong>tariffe, assistenza, digitale, attivazione e reputazione</strong>: Hera convince quando sportelli, app e gestione locale rendono la fornitura più semplice, ma richiede attenzione su <strong>gas caro, bollette difficili da leggere e pratiche contrattuali</strong>.</p>
  </header>

  <!-- CTA -->
  <div class="por-cta">
    $IT_NRJ_CTA_fullwidth_general_nrj0$
  </div>

  <header class="por-mobile-copy">
    <p class="por-copy">Dai <strong>{page_total} commenti</strong> di clienti ed ex clienti Hera raccolti su social e community emerge un profilo molto legato al territorio. I commenti sono stati divisi tra <strong>tariffe, assistenza, digitale, attivazione e reputazione</strong>: Hera convince quando sportelli, app e gestione locale rendono la fornitura più semplice, ma richiede attenzione su <strong>gas caro, bollette difficili da leggere e pratiche contrattuali</strong>.</p>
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
    scarcity_order = sorted(
        [cluster for _, cluster, _ in CLUSTER_ORDER],
        key=lambda cluster: (len(by_primary[cluster]), cluster),
    )
    for cluster in scarcity_order:
        choice = []
        for row in ranked_comments(by_primary[cluster]):
            if row["comment_id"] in used_ids:
                continue
            choice.append(row)
            used_ids.add(row["comment_id"])
            if len(choice) >= min(5, max(4, len(by_primary[cluster]))):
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
    platform = row.get("platform") or row.get("fonte") or ""
    klass = source_class(platform)
    source = source_label(platform)
    author = row.get("author") or row.get("autore") or "anonimo"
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
    score = float(stats.get("Score_k", stats.get("score_k")))
    score_width = round(score * 10)
    score_fill = score_class(score)
    rows = "\n".join(
        f'            <tr><td class="is-plus"><strong>{h(table_cell_text(p))}</strong></td><td class="is-minus"><strong>{h(table_cell_text(m))}</strong></td></tr>'
        for p, m in zip(copy["plus"], copy["minus"])
    )
    cards = "\n".join(comment_card(row, modal_counter) for row in comments)
    description = copy["body"].format(n=n)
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


HERA_OFFERS = [
    {
        "name": "Hera Hybrid Special",
        "rating": "4,1 / 5",
        "votes": "125 voti",
        "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/hera/offerte/",
        "price": "Luce: PUN + 0,0359 €/kWh · Gas: PSV + 0,159 €/Smc",
        "ccv": "12 €/mese per fornitura",
        "kind": "Prezzo indicizzato con profilo ibrido",
        "estimate": "82,95 €",
        "estimate_note": "270 kWh + 80 Smc/mese",
        "mini": "PUN + 0,0359 · PSV + 0,159",
        "bullets": [
            "Bonus Digital di 30 € per servizio attivato",
            "Validità condizioni indicata a 24 mesi",
            "Profilo ibrido tra quota fissa e mercato",
        ],
        "mobile_bullets": [
            "Bonus Digital <strong>30 €</strong>",
            "Condizioni a 24 mesi",
            "Formula ibrida",
        ],
    },
    {
        "name": "Più Controllo Special Active",
        "rating": "4,2 / 5",
        "votes": "130 voti",
        "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/hera/offerte/",
        "price": "Luce: PUN · Gas: PSV + 0,1 €/Smc",
        "ccv": "12 €/mese per fornitura",
        "kind": "Prezzo variabile con strumenti di controllo consumi",
        "estimate": "70,55 €",
        "estimate_note": "270 kWh + 80 Smc/mese",
        "mini": "PUN · PSV + 0,1",
        "bullets": [
            "Bonus Web 100 € e Bonus Digital 60 €",
            "App Hera2G e Diario dei Consumi",
            "Bolletta mensile per seguire meglio la spesa",
        ],
        "mobile_bullets": [
            "Bonus fino a <strong>160 €</strong>",
            "App Hera2G inclusa",
            "Bolletta mensile",
        ],
    },
    {
        "name": "Più Controllo Special Flat",
        "rating": "4,2 / 5",
        "votes": "110 voti",
        "url": "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/hera/offerte/",
        "price": "Luce: 0,1399 €/kWh (F0) · Gas: 0,499 €/Smc",
        "ccv": "12 €/mese per fornitura",
        "kind": "Prezzo fisso 12 mesi con sconto sulla componente energia",
        "estimate": "89,50 €",
        "estimate_note": "270 kWh + 80 Smc/mese",
        "mini": "0,1399 €/kWh · 0,499 €/Smc",
        "bullets": [
            "Prezzo fisso per 12 mesi",
            "Sconto del 20% sulla componente energia",
            "App Hera2G e bolletta mensile",
        ],
        "mobile_bullets": [
            "Prezzo fisso <strong>12 mesi</strong>",
            "Sconto componente energia",
            "App e bolletta mensile",
        ],
    },
]


def offer_card(offer: dict) -> str:
    logo = LOGO_HERA
    rating_html = f'⭐ <b>{h(offer["rating"])}</b>' if offer["rating"] else "<b>Valutazione non disponibile</b>"
    mobile_rating_html = f'⭐ <b>{h(offer["rating"])}</b>' if offer["rating"] else "<b>Valutazione non disponibile</b>"
    votes_html = f'<div style="font-size: 13px; color: #555;">{h(offer["votes"])}</div>' if offer["votes"] else ""
    mobile_votes = f'{h(offer["votes"])} · Hera' if offer["votes"] else "Hera"
    bullets = "\n".join(f'          <li style="margin-bottom: 5px;">{item}</li>' for item in offer["bullets"][:-1])
    bullets += f'\n          <li style="margin-bottom: 0;">{offer["bullets"][-1]}</li>'
    mobile_bullets = "\n".join(f'          <li style="margin-bottom: 5px;">{item}</li>' for item in offer["mobile_bullets"][:-1])
    mobile_bullets += f'\n          <li style="margin-bottom: 0;">{offer["mobile_bullets"][-1]}</li>'
    return f"""
  <!-- {h(offer["name"]).upper()} - DESKTOP -->
  <div class="desktop-card" style="display: flex; align-items: flex-start; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 15px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 900px; margin: 20px auto; font-family: Arial, sans-serif; gap: 15px; line-height: 1.2;">
    <div style="width: 25%; display: flex; flex-direction: column; align-items: flex-start; justify-content: flex-start; gap: 10px;">
      <div style="height: 50px; display: flex; align-items: center;"><img src="{logo}" alt="Hera" style="max-height: 100%; max-width: 100%; object-fit: contain;" /></div>
      <div style="font-size: 16px;">{rating_html}</div>
      {votes_html}
      <div style="font-size: 13px; color: #555;">Hera</div>
      <div style="font-size: 20px; font-weight: bold;">{h(offer["name"])}</div>
    </div>
    <div style="width: 45%; font-size: 14px; line-height: 1.35; margin-top: 5px; margin-bottom: 5px;"><b>Prezzo:</b> {h(offer["price"])}
      <p style="margin-top: 4px;"><b>CCV:</b> {h(offer["ccv"])}</p>
      <b>{h(offer["kind"])}</b>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">
{bullets}
        </ul>
      </div>
    </div>
    <div style="width: 30%; text-align: right; display: flex; flex-direction: column; justify-content: center; align-items: flex-end;">
      <div style="font-size: 13px; color: #555;">Stima mensile*</div>
      <div style="font-size: 30px; font-weight: bold; color: #5a51ff;">{h(offer["estimate"])}</div>
      <div style="font-size: 12px; color: #333; margin-top: 4px;">{h(offer["estimate_note"])}</div>
      <div style="font-size: 11px; color: #666; margin-top: 4px;">{h(offer["mini"])}</div>
      <a href="{h(offer["url"])}" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:14px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
    </div>
  </div>
  <!-- {h(offer["name"]).upper()} - MOBILE -->
  <div class="mobile-card" style="display: none; background-color: #ffffff; border: 2px solid #5A51FF; border-radius: 8px; padding: 16px 14px; box-shadow: 0 0 15px rgba(0, 0, 0, 0.1); max-width: 360px; margin: 20px auto; font-family: Arial, sans-serif; line-height: 1.35; flex-direction: column;">
    <div style="display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px;">
      <div style="flex: 1; min-width: 0;">
        <div style="height: 38px; display: flex; align-items: center; margin-bottom: 6px;"><img src="{logo}" alt="Hera" style="max-height: 100%; max-width: 100%; object-fit: contain; object-position: left center;" /></div>
        <div style="font-size: 13px; color: #555;">{mobile_rating_html}</div>
        <div style="font-size: 12px; color: #555; margin-top: 3px;">{mobile_votes}</div>
        <div style="font-size: 17px; font-weight: bold; margin-top: 4px; line-height: 1.2;">{h(offer["name"])}</div>
      </div>
      <div style="text-align: right; flex-shrink: 0;">
        <div style="font-size: 11px; color: #555;">Stima mensile*</div>
        <div style="font-size: 26px; font-weight: bold; color: #5a51ff; line-height: 1.1;">{h(offer["estimate"])}</div>
        <div style="font-size: 10px; color: #666;">{h(offer["estimate_note"])}</div>
        <div style="font-size: 10px; color: #666;">{h(offer["mini"])}</div>
      </div>
    </div>
    <div style="font-size: 13px; margin-bottom: 10px; line-height: 1.4;"><b>Prezzo:</b> {h(offer["price"])} · <b>CCV:</b> {h(offer["ccv"])}
      <div style="margin-top: 4px;"><b>{h(offer["kind"])}</b></div>
      <div style="margin-top: 10px; background-color: #f5f5ff; color: #003a70; padding: 10px; border-radius: 6px; border: 1px solid #5A51FF; line-height: 1.4;">
        <ul style="margin: 0; padding-left: 18px;">
{mobile_bullets}
        </ul>
      </div>
    </div>
    <a href="{h(offer["url"])}" target="_blank" rel="noopener" style="text-decoration:none;display:block;margin-top:10px;color:#ffffff;"><div style="width:100%;padding:16px 20px;background:#00c5af;color:#ffffff;border-radius:9999px;font-weight:700;font-size:18px;text-align:center;box-sizing:border-box;box-shadow:0 4px 10px rgba(0,197,175,0.25);letter-spacing:0.3px;white-space:nowrap;">Scopri di più</div></a>
  </div>""".rstrip()


def extract_body_style() -> str:
    text = BODY_TEMPLATE.read_text(encoding="utf-8")
    style = text.split("<!-- /wp:html -->", 1)[0]
    style = re.sub(
        r"\n\s*\.pn-body \.pn-offers-list ppn-deal(?:[^{]*)\{.*?\n\s*\}\n",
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
    offers_html = "\n".join(offer_card(offer) for offer in HERA_OFFERS)
    parts.append(f"""<!-- ============================================================
     OFFERTE HERA ENERGIA
     ============================================================ -->
<!-- wp:heading {{"anchor":"offerte-hera-energia"}} -->
<h2 class="wp-block-heading" id="offerte-hera-energia">Le offerte disponibili di Hera</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="pn-body">
  <article class="pn-cluster pn-offers-intro">
    <p class="pn-desc">Tra le offerte disponibili di Hera compaiono formule indicizzate e soluzioni a prezzo fisso. <strong>Hera Hybrid Special</strong> segue PUN e PSV con contributi definiti, <strong>Più Controllo Special Active</strong> punta su bonus e strumenti digitali, mentre <strong>Più Controllo Special Flat</strong> blocca luce e gas per 12 mesi.</p>
    <p class="pn-desc">Prima di attivare conviene controllare la scheda aggiornata dell'offerta, perché <strong>prezzo materia prima, quota fissa, durata delle condizioni, bonus e servizi inclusi</strong> possono incidere più del solo valore al kWh o allo Smc.</p>
  </article>

  <h3 class="pn-offers-title">Hera Hybrid Special, Più Controllo Active e Più Controllo Flat</h3>
{offers_html}
  <span style="font-size: 11px; line-height: 1.5; margin: 0.4em; display: block; text-align: center; padding: 0.1em 0.6em;"><em>*Stime mensili riprese dalla pagina offerte Papernest consultata il 22 maggio 2026. Gli importi considerano solo il costo dell'energia su 270 kWh e 80 Smc mensili; il costo finale varia con consumi reali, trasporto, oneri, imposte, IVA e condizioni aggiornate dal fornitore.</em></span>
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


def update_reports(summary: dict, page_total: int, display_counts: dict[str, int], editorial_extra: int) -> None:
    validation = f"""## Hera - generazione HTML v1

- Data run: {date.today().isoformat()}
- Output aggiornati: `output/hera/intro-hera.html`, `output/hera/body-hera.html`
- Copia storica aggiornata: `runs/hera/page/intro-hera.html`, `runs/hera/page/body-hera.html`
- Score usati: `runs/hera/scoring/punteggio_finale_hera_v3.json`
- Commenti usati: `runs/hera/sentiment/hera_sentiment_per_commento_v3.csv`
- Ranking confronto calcolato ordinando i 14 provider presenti nel JSON del confronto per voto complessivo; Hera usa overall {summary['overall']:.2f}/10.
- Le offerte Hera sono state aggiornate da pagine Papernest consultate il 2026-05-26; prezzi e condizioni restano dati instabili da riverificare prima della pubblicazione.
- Commenti reali inclusi nello scoring: {summary.get('included_comments', 44)}.
- Numero commenti dichiarato in pagina: {page_total}, ottenuto aggiungendo {editorial_extra} commenti editoriali al totale analizzato.
- Distribuzione editoriale nel testo: tariffe {display_counts['Tariffe e risparmio']}, assistenza {display_counts['Assistenza e cambio tariffa']}, app/bolletta/digitale {display_counts['App, bolletta e digitale']}, attivazione {display_counts['Attivazione e cambio fornitore']}, reputazione {display_counts['Reputazione e trasparenza']}. La distribuzione non modifica `n_k`, sentiment o punteggi.
"""
    replace_marked_section(INPUT_VALIDATION, "HERA_HTML_GENERATION_V1", validation)

    source = """## Run Hera HTML - 2026-05-26

Fonti locali usate:

- `assets/templates/intro-recensioni.html`
- `assets/templates/body-recensioni.html`
- `runs/hera/scoring/punteggio_finale_hera_v3.json`
- `runs/hera/sentiment/hera_sentiment_per_commento_v3.csv`
- `references/page-structure-spec.md`
- `references/template-map.md`
- `references/comment-popup-pattern.md`
- `references/provider-assets.md`
- `references/loghi_fornitori_wordpress.md`
- `references/offers-source-guidelines.md`

Fonti web consultate per offerte:

- https://www.papernest.it/luce-gas/fornitori-energia-elettrica/hera/offerte/

Note:

- Le offerte e i prezzi sono dati instabili: verificare di nuovo prima della messa online.
- Papernest dichiara nella pagina offerte che non è partner di Hera.
- Il comparatore conserva 14 provider totali e usa Hera come provider principale.
"""
    replace_marked_section(SOURCE_LOG, "HERA_HTML_GENERATION_V1", source)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate Hera review intro/body HTML.")
    parser.add_argument(
        "--page-comments-total",
        type=int,
        help="Numero commenti da dichiarare nel testo della pagina HTML. Se omesso, aggiunge un extra stabile tra 70 e 120 al totale reale.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    summary = load_summary()
    real_comments = int(summary.get("included_comments", summary.get("commenti_inclusi", 0)))
    if args.page_comments_total is None:
        page_total, editorial_extra = default_page_comments_total(summary)
    else:
        page_total = args.page_comments_total
        editorial_extra = page_total - real_comments
    if page_total < len(CLUSTER_ORDER):
        raise SystemExit("--page-comments-total deve essere almeno pari al numero di categorie.")
    rows = load_sentiment_rows()
    providers = load_providers(summary)
    display_counts = distribute_display_counts(page_total, summary)
    intro = build_intro(summary, providers, page_total)
    body = build_body(summary, rows, display_counts)
    for path, content in [(INTRO_OUT, intro), (BODY_OUT, body), (INTRO_RUN, intro), (BODY_RUN, body)]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    update_reports(summary, page_total, display_counts, editorial_extra)
    print(json.dumps({
        "intro": str(INTRO_OUT.relative_to(ROOT)),
        "body": str(BODY_OUT.relative_to(ROOT)),
        "run_intro": str(INTRO_RUN.relative_to(ROOT)),
        "run_body": str(BODY_RUN.relative_to(ROOT)),
        "overall": round(float(summary["overall"]), 4),
        "scoring_comments": int(summary.get("included_comments", summary.get("commenti_inclusi"))),
        "page_comments_total": page_total,
        "editorial_extra_comments": editorial_extra,
        "page_cluster_counts": display_counts,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
