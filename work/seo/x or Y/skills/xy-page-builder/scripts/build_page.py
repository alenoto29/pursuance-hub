#!/usr/bin/env python3
"""One-shot generator for X-or-Y pages.
Based on the canonical INTRO/TESTO/YOAST structure."""
import os, math, json, shutil
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[3])
PARTNER_SLUGS = {"iren", "engie", "magis-energia", "illumia"}
OFFERTE_SLUGS = {"a2a", "acea", "edison", "enel", "engie", "eni-plenitude", "hera", "iren", "sorgenia"}
SUPPLIER_PAGE_BASE = "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/"

def supplier_cta(slug):
    """Return the only CTA allowed for a ppn-deal under partner rules."""
    if slug in PARTNER_SLUGS:
        return {
            "href": "tel:0282953724",
            "color": "primary",
            "text": "Chiama per confrontare le offerte",
        }
    suffix = "/offerte/" if slug in OFFERTE_SLUGS else "/"
    return {
        "href": f"{SUPPLIER_PAGE_BASE}{slug}{suffix}",
        "color": "secondary-reverse",
        "text": "Scopri l&#39;offerta",
    }

def deal_card(price, title, subtitle, slug):
    cta = supplier_cta(slug)
    return (
        f'<ppn-deal rate="" price="{price}" img-src="" title-main="{title}" subtitle="{subtitle}" '
        f'cta-left-href="{cta["href"]}" cta-left-href-app="{cta["href"]}" '
        f'cta-left-color="{cta["color"]}" cta-left-text="{cta["text"]}"></ppn-deal>'
    )

def legal_note(name_a, slug_a, name_b, slug_b):
    partners = [name for name, slug in [(name_a, slug_a), (name_b, slug_b)] if slug in PARTNER_SLUGS]
    non_partners = [name for name, slug in [(name_a, slug_a), (name_b, slug_b)] if slug not in PARTNER_SLUGS]
    if partners and non_partners:
        return f"Papernest &egrave; partner di {', '.join(partners)} e non &egrave; partner di {', '.join(non_partners)}."
    if partners:
        return f"Papernest &egrave; partner di {', '.join(partners)}."
    return f"Papernest non &egrave; partner di {name_a} n&eacute; di {name_b}."

def radar_points(vals):
    """5-axis pentagon radar polygon points string."""
    cx, cy, R = 200, 200, 160
    angles_deg = [90, 18, -54, -126, 162]
    pts = []
    for v, ad in zip(vals, angles_deg):
        r = R * v / 100
        ar = math.radians(ad)
        x = cx + r * math.cos(ar)
        y = cy - r * math.sin(ar)
        pts.append(f"{x:.2f},{y:.2f}")
    return " ".join(pts)

def label_xy(ad, offset=22):
    """Label position outside the axis endpoint."""
    cx, cy, R = 200, 200, 160
    ar = math.radians(ad)
    x = cx + (R+offset) * math.cos(ar)
    y = cy - (R+offset) * math.sin(ar)
    return x, y

# ---- REVIEW CAROUSEL (from generate_all.py patterns) ----
ICONS = {
    "x": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12z"/></svg>',
    "reddit": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 0C5.373 0 0 4.373 0 9.757c0 3.39 2.006 6.4 5.088 8.243-.055.672-.42 2.428-1.658 3.662 0 0 2.59-.424 4.588-1.913A13.2 13.2 0 0 0 12 20.514c6.627 0 12-4.373 12-9.757S18.627 0 12 0zm5.293 11.293a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm-6.586 4a5.2 5.2 0 0 0 6.586 0 .5.5 0 1 1 .632.775 6.2 6.2 0 0 1-7.85 0 .5.5 0 0 1 .632-.775zm-4-4a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>',
}
LABELS = {"x":"X","youtube":"YouTube","reddit":"Reddit","facebook":"Facebook"}

def review_slide(r, is_first):
    src = r["source"]
    icon = ICONS[src]
    label = LABELS[src]
    active = " ppn-review-slide--active" if is_first else ""
    expand = ""
    if r["text_full"] and r["text_full"] != r["text"]:
        expand = f'''<details class="ppn-review-expand"><summary>Leggi tutto</summary><p class="ppn-review-text--full">&ldquo;{r["text_full"]}&rdquo;</p></details>'''
    return f'''<div class="ppn-review-slide{active}">
  <div class="ppn-review-source ppn-review-source--{src}">{icon} {label}</div>
  <p class="ppn-review-text">&ldquo;{r["text"]}&rdquo;</p>
  {expand}
  <div class="ppn-review-author">&mdash; {r["author"]}</div>
  <a class="ppn-review-link" href="{r["source_url"]}" target="_blank" rel="noopener noreferrer">Scopri di pi&ugrave;</a>
</div>'''

def build_carousel(supplier_label, reviews, slot):
    slides = "\n".join(review_slide(r, i==0) for i, r in enumerate(reviews))
    return f'''  <div class="ppn-review-carousel">
    <button class="ppn-review-arrow" data-dir="prev" aria-label="Recensione precedente">&#9664;</button>
    <div class="ppn-review-box" data-carousel="{slot}">
      <h3 class="ppn-review-box__title">Recensioni {supplier_label}</h3>
      <div class="ppn-review-box__track">
{slides}
      </div>
      <div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">{len(reviews)}</span></div>
    </div>
    <button class="ppn-review-arrow" data-dir="next" aria-label="Recensione successiva">&#9654;</button>
  </div>'''

# ---- INTRO BUILDER ----
INTRO_CSS = """<style> .ppn-radar-compare { margin: 18px 0 26px; font-family: 'Inter', sans-serif; color: #212431; } .ppn-radar-compare__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; } .ppn-radar-compare__card { background: #fff; border: 1px solid #ececff; border-radius: 12px; box-shadow: 0 8px 24px rgba(33, 36, 49, 0.08); padding: 22px 16px 16px; position: relative; overflow: hidden; } .ppn-radar-compare__card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px; border-radius: 12px 12px 0 0; } .ppn-radar-compare__card--enel::before { background: #5a52ff; } .ppn-radar-compare__card--eni::before { background: #43c9b9; } .ppn-radar-compare__name { text-align: center; font-size: 46px; line-height: 1.2; font-weight: 800; margin: 4px 0 8px; letter-spacing: -0.02em; } .ppn-radar-compare__name--enel { color: #5a52ff; } .ppn-radar-compare__name--eni { color: #43c9b9; } .ppn-radar-compare__svg { width: 100%; max-width: 420px; margin: 0 auto; } .ppn-radar-compare__svg svg { width: 100%; height: auto; display: block; } .ppn-methodology { margin-top: 16px; margin-bottom: 24px; font-family: 'Inter', sans-serif; } .ppn-methodology__accordion { border: 1px solid #dfe4ff; border-radius: 12px; background: linear-gradient(180deg, #f8f7ff 0%, #ffffff 100%); box-shadow: 0 8px 22px rgba(33, 36, 49, 0.07); overflow: hidden; } .ppn-methodology__accordion summary { list-style: none; cursor: pointer; display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 16px; font-size: 15px; font-weight: 700; color: #1f2440; background: linear-gradient(90deg, #eeecff 0%, #eafaf6 100%); border-bottom: 1px solid #e9ecff; } .ppn-methodology__accordion summary::-webkit-details-marker { display: none; } .ppn-methodology__accordion summary::after { content: "\\25be"; font-size: 16px; color: #5a52ff; transition: transform .2s ease; } .ppn-methodology__accordion[open] summary::after { transform: rotate(180deg); } .ppn-methodology__content { padding: 14px 16px 16px; animation: ppnFadeIn .22s ease; } .ppn-methodology__legal { margin: 0 0 12px; font-size: 13px; line-height: 1.55; color: #5e6487; background: #f7f9ff; border: 1px solid #e7ebff; border-radius: 10px; padding: 10px 11px; } .ppn-methodology__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; } .ppn-methodology__item { border: 1px solid #e8ebff; border-radius: 10px; padding: 10px 11px; background: #fff; } .ppn-methodology__item h4 { margin: 0 0 6px; font-size: 13px; line-height: 1.3; color: #23284a; font-weight: 700; } .ppn-methodology__item p { margin: 0; font-size: 13px; line-height: 1.5; color: #4e5475; } @keyframes ppnFadeIn { from { opacity: 0; transform: translateY(-2px); } to { opacity: 1; transform: translateY(0); } } @media (max-width: 768px) { .ppn-radar-compare__grid { grid-template-columns: 1fr !important; gap: 12px; } .ppn-radar-compare__card { padding: 14px 8px 10px; } .ppn-radar-compare__name { font-size: 28px; } .ppn-methodology__grid { grid-template-columns: 1fr; } } </style>"""

def radar_svg(vals, color, grad_id, name):
    pts = radar_points(vals)
    cx, cy, R = 200, 200, 160
    angles_deg = [90, 18, -54, -126, 162]
    label_offsets = [(0,-10,'middle'),(12,-2,'start'),(8,19,'start'),(-10,14,'end'),(-12,-2,'end')]
    numerini = []
    circles = []
    for v, ad, (dx, dy, anchor) in zip(vals, angles_deg, label_offsets):
        r = R * v / 100
        ar = math.radians(ad)
        px = cx + r * math.cos(ar)
        py = cy - r * math.sin(ar)
        circles.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4.8"/>')
        x = px + dx
        y = py + dy
        numerini.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}">{v}</text>')
    circles_block = '\n        '.join(circles)
    numerini_block = '\n        '.join(numerini)
    return f'''<svg viewBox="-60 -30 520 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Grafico radar {name}"> <defs> <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%"> <stop offset="0%" stop-color="{color}" stop-opacity=".30"/> <stop offset="100%" stop-color="{color}" stop-opacity=".10"/> </linearGradient> </defs> <g fill="none" stroke="#000" stroke-linejoin="round"> <polygon points="200,168 230.43,190.11 218.81,225.89 181.19,225.89 169.57,190.11" stroke-width="0.7" opacity=".18"/> <polygon points="200,136 260.87,180.22 237.62,251.78 162.38,251.78 139.13,180.22" stroke-width="0.9" opacity=".22"/> <polygon points="200,104 291.3,170.33 256.43,277.67 143.57,277.67 108.7,170.33" stroke-width="1.1" opacity=".28"/> <polygon points="200,72 321.74,160.45 275.24,303.55 124.76,303.55 78.26,160.45" stroke-width="1.4" opacity=".35"/> <polygon points="200,40 352.17,150.56 294.05,329.44 105.95,329.44 47.83,150.56" stroke-width="1.8" opacity=".50"/> </g> <g stroke="#000" stroke-width="1.2" opacity=".30"> <line x1="200" y1="200" x2="200" y2="40"/> <line x1="200" y1="200" x2="352.17" y2="150.56"/> <line x1="200" y1="200" x2="294.05" y2="329.44"/> <line x1="200" y1="200" x2="105.95" y2="329.44"/> <line x1="200" y1="200" x2="47.83" y2="150.56"/> </g> <polygon points="{pts}" fill="url(#{grad_id})" stroke="{color}" stroke-width="2.8" stroke-linejoin="round"/> <g fill="{color}">
        {circles_block}
      </g> <g font-family="Inter, sans-serif" font-size="15" font-weight="700" fill="{color}">
        {numerini_block}
      </g> <g font-family="Inter, sans-serif" fill="#212431" font-weight="700"> <text x="200" y="0" text-anchor="middle" font-size="12">NOTORIET&Agrave; BRAND</text> <text x="376" y="149" font-size="12">SERVIZIO</text> <text x="376" y="164" font-size="12">CLIENTI</text> <text x="304" y="348" font-size="12">PROFONDIT&Agrave;</text> <text x="304" y="363" font-size="12">OFFERTE LUCE</text> <text x="96" y="348" text-anchor="end" font-size="12">PROFONDIT&Agrave;</text> <text x="96" y="363" text-anchor="end" font-size="12">OFFERTE GAS</text> <text x="24" y="149" text-anchor="end" font-size="12">RANKING</text> <text x="24" y="164" text-anchor="end" font-size="12">FORNITORE</text> </g> </svg>'''


METHODOLOGY_BLOCK = '''<div class="ppn-methodology"> <details class="ppn-methodology__accordion"> <summary>&#128202; Metodologia dei valori</summary> <div class="ppn-methodology__content"> <p class="ppn-methodology__legal"> I valori mostrati hanno finalit&agrave; informativa/editoriale, sono costruiti su fonti pubbliche e indicatori comparativi e possono variare nel tempo in base agli aggiornamenti delle fonti stesse. Il processo di scoring utilizzato &egrave; proprietario e multifattoriale: combina segnali quantitativi, verifica la coerenza tra fonti e normalizza i risultati su scala comparabile. Ogni indicatore viene aggiornato quando cambiano i dataset o le evidenze pubbliche disponibili. </p> <p class="ppn-methodology__legal">Le stime di prezzo nelle card offerta sono elaborate su un profilo tipo di consumo domestico e su simulazioni editoriali basate su informazioni pubbliche, incluse le rilevazioni del Portale Offerte ARERA alla data di analisi. Il calcolo considera componente energia, quota fissa e principali parametri contrattuali disponibili, con finalit&agrave; di confronto e non di preventivo personalizzato. Le condizioni economiche reali possono cambiare in funzione di area geografica, profilo d&#39;uso e aggiornamenti commerciali del fornitore.</p> <div class="ppn-methodology__grid"> <article class="ppn-methodology__item"> <h4>Offerte luce e gas</h4>
      <p>La profondit&agrave; offerte luce e gas viene calcolata separatamente. Il conteggio parte dalle offerte <strong>destinate a clienti domestici</strong> negli open data del <a href="https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page">Portale Offerte ARERA</a>. Sono escluse le offerte business e condominio. I volumi vengono normalizzati su scala 0-100.</p> </article>
<article class="ppn-methodology__item">
  <h4>Notoriet&agrave; brand</h4>
  <p>Derivata dal volume di recensioni Trustpilot e da indicatori quantitativi disponibili nei dataset pubblici ARERA. I segnali vengono aggregati con una logica pesata per distinguere notoriet&agrave; percepita e presenza effettiva nel mercato. Il risultato finale &egrave; espresso su scala comparativa per consentire una lettura omogenea del confronto.</p>
</article>
<article class="ppn-methodology__item">
  <h4>Servizio clienti</h4>
  <p>Basato su stime editoriali e su risultati comparativi pubblici di Altroconsumo, ove disponibili. La valutazione considera accessibilit&agrave; dei canali, chiarezza operativa e continuit&agrave; dell&#39;assistenza nelle casistiche ricorrenti. Lo score sintetico deriva da una media pesata dei segnali verificabili raccolti nel periodo di riferimento.</p>
</article>
<article class="ppn-methodology__item">
  <h4>Ranking fornitore</h4>
  <p>Costruito sulla qualit&agrave; media delle recensioni Trustpilot e su analisi comparative Altroconsumo. L&#39;indice integra performance reputazionale e indicatori di esperienza cliente, riducendo l&#39;effetto di variazioni isolate attraverso normalizzazione statistica. Il ranking &egrave; quindi un indicatore composito di confronto, non una certificazione assoluta del fornitore.</p>
</article>
</div> </div> </details> </div>'''

def methodology_block(name_a, name_b):
    return f'''<div class="ppn-methodology"> <details class="ppn-methodology__accordion"> <summary>&#128202; Metodologia dei valori</summary> <div class="ppn-methodology__content"> <p class="ppn-methodology__legal">Il radar mette a confronto {name_a} e {name_b} su segnali pubblici e comparabili: ampiezza del catalogo domestico, riconoscibilit&agrave; del brand, canali di assistenza e coerenza delle condizioni economiche disponibili. I punteggi aiutano a leggere il confronto, ma non sostituiscono la scheda economica del contratto.</p> <p class="ppn-methodology__legal">Le stime in pagina usano un profilo domestico standard e dati pubblici disponibili al momento dell'analisi. Prima di firmare, controlla sempre prezzo materia prima, quota fissa, durata del prezzo bloccato e condizioni di rinnovo sul sito del fornitore.</p> <div class="ppn-methodology__grid"> <article class="ppn-methodology__item"> <h4>Offerte luce e gas</h4><p>Il confronto separa luce e gas per evitare medie fuorvianti: un fornitore pu&ograve; essere forte sulla luce e meno competitivo sul gas.</p> </article> <article class="ppn-methodology__item"> <h4>Notoriet&agrave; brand</h4><p>La notoriet&agrave; misura presenza e riconoscibilit&agrave; sul mercato, non la convenienza automatica della singola tariffa.</p> </article> <article class="ppn-methodology__item"> <h4>Servizio clienti</h4><p>App, telefono, sportelli e gestione reclami pesano soprattutto se prevedi volture, subentri o pratiche non standard.</p> </article> <article class="ppn-methodology__item"> <h4>Ranking fornitore</h4><p>Il ranking &egrave; una sintesi editoriale: va letto insieme a prezzo, canone e durata dell'offerta.</p> </article> </div> </div> </details> </div>'''

def cta_block(supplier_a, supplier_b):
    return "$IT_NRJ_CTA_fullwidth_general_nrj0$"

def build_intro(intro_text, name_a, name_b, vals_a, vals_b):
    svg_a = radar_svg(vals_a, "#5A52FF", "grad-a", f"{name_a}")
    svg_b = radar_svg(vals_b, "#00c5af", "grad-b", f"{name_b}")
    cards = f'''<div class="ppn-radar-compare"> <div class="ppn-radar-compare__grid"> <div class="ppn-radar-compare__card ppn-radar-compare__card--enel"> <h3 class="ppn-radar-compare__name ppn-radar-compare__name--enel">{name_a}</h3> <div class="ppn-radar-compare__svg"> {svg_a} </div> </div> <div class="ppn-radar-compare__card ppn-radar-compare__card--eni"> <h3 class="ppn-radar-compare__name ppn-radar-compare__name--eni">{name_b}</h3> <div class="ppn-radar-compare__svg"> {svg_b} </div> </div> </div> </div>'''
    return f'''<ppn-intro>{intro_text}</ppn-intro>

{INTRO_CSS} {INTRO_POLISH_CSS} {cards} {methodology_block(name_a, name_b)}

{cta_block(name_a, name_b)}'''

INTRO_POLISH_CSS = """<style>
.ppn-radar-compare {
  --xy-a: #5148e8;
  --xy-b: #009f91;
  --xy-ink: #20243a;
  --xy-muted: #636b84;
  margin: 22px 0 30px;
}
.ppn-radar-compare__grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}
.ppn-radar-compare__card {
  border-radius: 8px;
  border-color: #e5e7f5;
  box-shadow: 0 16px 38px rgba(32, 36, 58, .10);
  padding: 18px 14px 12px;
  isolation: isolate;
}
.ppn-radar-compare__card::after {
  content: "";
  position: absolute;
  inset: 4px;
  z-index: -1;
  border-radius: 6px;
  background: radial-gradient(circle at 28% 8%, rgba(81, 72, 232, .08), transparent 34%), radial-gradient(circle at 88% 20%, rgba(0, 159, 145, .08), transparent 30%);
}
.ppn-radar-compare__card--enel::before { background: var(--xy-a); }
.ppn-radar-compare__card--eni::before { background: var(--xy-b); }
.ppn-radar-compare__name {
  color: var(--xy-ink);
  font-size: clamp(26px, 4vw, 40px);
  line-height: 1.08;
  letter-spacing: 0;
  text-wrap: balance;
}
.ppn-radar-compare__name--enel { color: var(--xy-a); }
.ppn-radar-compare__name--eni { color: var(--xy-b); }
.ppn-radar-compare__svg { max-width: 390px; }
.ppn-radar-compare__svg text {
  font-variant-numeric: tabular-nums;
  paint-order: stroke fill;
}
.ppn-methodology__accordion {
  border-radius: 8px;
  box-shadow: 0 12px 30px rgba(32, 36, 58, .08);
}
.ppn-methodology__accordion summary {
  background: #f4f5fb;
  color: var(--xy-ink);
}
.ppn-methodology__accordion summary:focus-visible {
  outline: 3px solid rgba(81, 72, 232, .28);
  outline-offset: 2px;
}
.ppn-methodology__item {
  border-radius: 8px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.75);
}
@media (max-width: 768px) {
  .ppn-radar-compare__grid { grid-template-columns: 1fr !important; }
  .ppn-radar-compare__card { padding: 14px 8px 10px; }
}
</style>"""

# ---- TESTO BUILDER ----
TESTO_CSS = """<style> .ppn-body-content h2 { font-size: 26px; line-height: 1.25; color: #1f2440; margin: 40px 0 14px; font-weight: 700; letter-spacing: -0.02em; } .ppn-body-content h3 { font-size: 20px; line-height: 1.3; color: #2a2f50; margin: 26px 0 12px; font-weight: 700; }
.ppn-body-content p { font-size: 16px; line-height: 1.7; margin: 0 0 14px; }
.ppn-table-wrap { overflow-x: auto; border-radius: 14px; -webkit-overflow-scrolling: touch; margin-bottom: 26px; }
.ppn-pros-cons-table { width: 100%; border-collapse: separate; border-spacing: 0; background: #fff; border: 1px solid #dfe3ff; border-radius: 14px; overflow: hidden; box-shadow: 0 10px 28px rgba(27, 33, 68, 0.08); min-width: 760px; }
.ppn-pros-cons-table thead th { background: linear-gradient(90deg, #5a52ff 0%, #6e66ff 100%); color: #fff; text-align: left; font-size: 15px; font-weight: 700; padding: 14px 16px; vertical-align: top; }
.ppn-pros-cons-table td { border-top: 1px solid #edf0ff; padding: 16px; vertical-align: top; font-size: 15px; line-height: 1.55; background: #fff; }
.ppn-pros-cons-table td:first-child { background: #f6f5ff; border-right: 1px solid #e7e5ff; width: 190px; }
.ppn-pros-cons-table td:nth-child(2) { background: #f4f9ff; }
.ppn-pros-cons-table td:nth-child(3) { background: #fff6f7; }
.ppn-pros-cons-table .ppn-supplier { display: inline-block; font-weight: 700; color: #1f2440; background: #ffffff; border: 1px solid #d9ddff; border-radius: 999px; padding: 6px 10px; white-space: nowrap; }
.ppn-list-clean { list-style: none; margin: 0; padding: 0; }
.ppn-list-clean li { margin: 0 0 7px; line-height: 1.45; font-size: 14px; }
.ppn-deals-row { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-bottom: 12px; align-items: stretch; }
.ppn-deals-row ppn-deals-list { display: block; border: 1px solid #ececff; border-radius: 12px; box-shadow: 0 8px 24px rgba(27, 33, 68, 0.06); padding: 12px; min-width: 0; background: #fff; }
.ppn-deals-row ppn-deals-list:first-child { background: #f3f1ff; border-color: #dfd9ff; }
.ppn-deals-row ppn-deals-list:last-child { background: #edfbf8; border-color: #ccefe9; }
.ppn-offer-notes-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 22px; }
.ppn-offer-note { border-radius: 12px; padding: 12px 14px; font-size: 15px; line-height: 1.55; border: 1px solid transparent; }
.ppn-offer-note h4 { margin: 0 0 8px; font-size: 15px; color: #1f2440; }
.ppn-offer-note--enel { background: #f3f1ff; border-color: #dfd9ff; }
.ppn-offer-note--eni { background: #edfbf8; border-color: #ccefe9; }
.review-card { margin-top: 18px; margin-bottom: 34px; border: 1px solid #dfe3ff; border-radius: 14px; background: #fff; box-shadow: 0 10px 28px rgba(27, 33, 68, 0.08); overflow: hidden; }
.expert-header { display: flex; align-items: center; gap: 12px; padding: 14px 16px; background: linear-gradient(90deg, #f3f2ff 0%, #eefbf8 100%); border-bottom: 1px solid #e8ecff; }
.expert-header .icon { width: 28px; height: 28px; border-radius: 50%; flex: 0 0 28px; }
.expert-title-container { display: flex; flex-direction: column; }
.expert-title { font-size: 18px; font-weight: 700; color: #1f2440; line-height: 1.25; }
.expert-subtitle { font-size: 13px; color: #5a52ff; font-weight: 700; margin-top: 2px; }
.review-content { padding: 16px; font-size: 15px; line-height: 1.6; color: #2f3557; }
.expert-grid { margin-top: 12px; display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.expert-item { border-radius: 10px; border: 1px solid #e5e9ff; padding: 10px 11px; background: #fff; }
.expert-item--enel { background: #f5f3ff; border-color: #e0dbff; }
.expert-item--eni { background: #eefbf8; border-color: #d6f3ed; }
.expert-item strong { display: block; margin-bottom: 4px; color: #1f2440; }
.author-box { display: flex; align-items: center; gap: 12px; border-top: 1px solid #ecefff; background: #fbfcff; padding: 12px 16px; }
.author-box img { width: 48px; height: 48px; border-radius: 50%; object-fit: cover; flex: 0 0 48px; }
.author-info .name a { color: #1f2440; font-weight: 700; text-decoration: none; }
.author-info .title { font-size: 13px; color: #5b6282; }
.author-info .date-update { font-size: 12px; color: #6b7397; }
@media (max-width: 768px) { .ppn-body-content h2 { font-size: 23px; } .ppn-body-content h3 { font-size: 19px; } .ppn-deals-row, .ppn-offer-notes-grid, .expert-grid { grid-template-columns: 1fr; } .ppn-table-wrap { overflow-x: visible; } .ppn-pros-cons-table { min-width: 0; } .expert-title { font-size: 16px; } .review-card { margin-bottom: 28px; } }
.ppn-reviews-carousel-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 18px; margin-bottom: 24px; justify-items: center; }
.ppn-review-carousel { display: flex; align-items: center; gap: 12px; }
.ppn-review-arrow { width: 32px; height: 32px; min-width: 32px; border: none; border-radius: 8px; background: #5a52ff; color: #fff; cursor: pointer; font-size: 14px; display: inline-flex; align-items: center; justify-content: center; transition: background 0.2s ease; padding: 0; line-height: 1; }
.ppn-review-arrow:hover { background: #3e38b2; }
.ppn-review-box { flex: 1; min-width: 0; max-width: 320px; min-height: 280px; background: #fff; border: 1px solid #e7eaff; border-radius: 12px; box-shadow: 0 8px 24px rgba(27, 33, 68, 0.06); padding: 16px; position: relative; display: flex; flex-direction: column; }
.ppn-review-box__title { font-family: 'Inter', sans-serif; font-size: 17px; font-weight: 700; color: #1f2440; margin: 0 0 14px; line-height: 1.3; }
.ppn-review-box__track { position: relative; flex: 1; }
.ppn-review-slide { display: none; }
.ppn-review-slide--active { display: block; }
.ppn-review-source { display: inline-flex; align-items: center; gap: 6px; margin-bottom: 10px; padding: 4px 10px; border-radius: 6px; font-family: 'Inter', sans-serif; font-size: 12px; font-weight: 700; line-height: 1; }
.ppn-review-source--x { background: #0f1419; color: #fff; }
.ppn-review-source--youtube { background: #ff0000; color: #fff; }
.ppn-review-source--reddit { background: #ff4500; color: #fff; }
.ppn-review-source--facebook { background: #1877F2; color: #fff; }
.ppn-review-source svg { width: 14px; height: 14px; fill: currentColor; flex-shrink: 0; }
.ppn-review-text { font-family: 'Inter', sans-serif; font-size: 15px; line-height: 1.6; color: #2f3557; margin: 0 0 4px; }
.ppn-review-expand { border: none; padding: 0; margin: 0 0 4px; }
.ppn-review-expand summary { font-family: 'Inter', sans-serif; font-size: 13px; color: #5a52ff; cursor: pointer; list-style: none; font-weight: 700; display: inline-block; }
.ppn-review-expand summary::-webkit-details-marker { display: none; }
.ppn-review-expand[open] summary { display: none; }
.ppn-review-expand .ppn-review-text--full { font-family: 'Inter', sans-serif; font-size: 15px; line-height: 1.6; color: #2f3557; margin: 0; }
.ppn-review-author { font-family: 'Inter', sans-serif; font-size: 13px; color: #63697f; font-weight: 700; margin-top: 10px; }
.ppn-review-link { font-family: 'Inter', sans-serif; font-size: 12px; color: #5a52ff; text-decoration: none; font-weight: 600; margin-top: 6px; display: inline-block; }
.ppn-review-link:hover { text-decoration: underline; }
.ppn-review-counter { font-family: 'Inter', sans-serif; font-size: 11px; color: #81859a; text-align: center; margin-top: 10px; }
@media (max-width: 768px) { .ppn-reviews-carousel-grid { grid-template-columns: 1fr; gap: 16px; } .ppn-review-box { padding: 14px; max-width: 100%; min-height: 260px; } .ppn-review-box__title { font-size: 16px; } .ppn-review-arrow { width: 28px; height: 28px; min-width: 28px; font-size: 12px; } }
</style>"""

TESTO_POLISH_CSS = """<style>
.ppn-body-content {
  --xy-a: #5148e8;
  --xy-b: #009f91;
  --xy-ink: #20243a;
  --xy-text: #3d4358;
  --xy-muted: #666f89;
  --xy-line: #e5e7f2;
  --xy-surface: #ffffff;
  --xy-soft: #f7f8fc;
  max-width: 1040px !important;
  color: var(--xy-text) !important;
  font-variant-numeric: tabular-nums;
}
.ppn-body-content h2,
.ppn-body-content h3 {
  color: var(--xy-ink);
  letter-spacing: 0;
  text-wrap: balance;
}
.ppn-body-content h2 {
  padding-top: 4px;
  border-top: 1px solid var(--xy-line);
}
.ppn-body-content p {
  max-width: none;
  text-wrap: pretty;
}
.ppn-body-content a {
  color: var(--xy-a);
  text-decoration-thickness: 1px;
  text-underline-offset: 3px;
}
.ppn-body-content a:focus-visible,
.ppn-review-arrow:focus-visible,
.ppn-review-expand summary:focus-visible {
  outline: 3px solid rgba(81, 72, 232, .28);
  outline-offset: 3px;
}
.ppn-review-carousel,
.ppn-review-box,
.ppn-review-slide,
.review-card {
  box-sizing: border-box;
  max-width: 100%;
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.ppn-review-text,
.ppn-review-text--full,
.review-content p {
  overflow-wrap: anywhere;
  word-break: break-word;
}
.ppn-table-wrap {
  border-radius: 8px;
  border: 1px solid var(--xy-line);
  box-shadow: 0 14px 34px rgba(32, 36, 58, .08);
}
.ppn-pros-cons-table {
  border: 0;
  border-radius: 0;
  box-shadow: none;
}
.ppn-pros-cons-table thead th {
  background: #282d46;
  font-weight: 800;
}
.ppn-pros-cons-table td {
  padding: 18px;
}
.ppn-pros-cons-table .ppn-supplier {
  border-radius: 6px;
  border-color: var(--xy-line);
  box-shadow: 0 1px 0 rgba(255,255,255,.8) inset;
}
.ppn-list-clean li {
  position: relative;
  margin-bottom: 9px;
}
.ppn-deals-row {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.ppn-deals-row ppn-deals-list {
  border-radius: 8px;
  box-shadow: 0 12px 30px rgba(32, 36, 58, .08);
  transition: transform .2s ease, box-shadow .2s ease;
}
.ppn-deals-row ppn-deals-list:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 38px rgba(32, 36, 58, .12);
}
.ppn-deals-row ppn-deal { display: block; min-width: 0; }
.ppn-offer-note {
  border-radius: 8px;
  box-shadow: inset 0 1px 0 rgba(255,255,255,.65);
}
.ppn-offer-note h4 {
  font-size: 16px;
  line-height: 1.35;
  text-wrap: balance;
}
.ppn-reviews-carousel-grid {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  align-items: stretch;
  justify-items: stretch;
}
.ppn-review-carousel {
  width: 100%;
  gap: 10px;
}
.ppn-review-box {
  max-width: none;
  min-height: 300px;
  border-radius: 8px;
  border-color: var(--xy-line);
  box-shadow: 0 14px 34px rgba(32, 36, 58, .08);
}
.ppn-review-box__title {
  color: var(--xy-ink);
  text-wrap: balance;
}
.ppn-review-arrow {
  background: var(--xy-ink);
  border-radius: 8px;
  box-shadow: 0 8px 18px rgba(32, 36, 58, .16);
  transition: transform .18s ease, background .18s ease, box-shadow .18s ease;
}
.ppn-review-arrow:hover {
  background: var(--xy-a);
  transform: translateY(-1px);
}
.ppn-review-arrow:active {
  transform: translateY(0) scale(.98);
}
.ppn-review-source {
  border-radius: 5px;
}
.ppn-review-text,
.ppn-review-expand .ppn-review-text--full {
  color: var(--xy-text);
  text-wrap: pretty;
}
.ppn-review-link {
  color: var(--xy-a);
  margin-top: auto;
}
.review-card {
  border-radius: 8px;
  border-color: var(--xy-line);
  box-shadow: 0 16px 40px rgba(32, 36, 58, .10);
}
.expert-header {
  background: #f4f5fb;
}
.expert-title {
  color: var(--xy-ink);
  text-wrap: balance;
}
.expert-item {
  border-radius: 8px;
}
.author-box {
  background: var(--xy-soft);
}
@media (max-width: 768px) {
  .ppn-body-content { padding: 0 2px; }
  .ppn-body-content h2 { font-size: 22px; margin-top: 34px; }
  .ppn-body-content h3 { font-size: 18px; }
  .ppn-table-wrap {
    margin-left: 0;
    margin-right: 0;
    overflow-x: visible;
    border: 0;
    box-shadow: none;
  }
  .ppn-pros-cons-table {
    display: block;
    min-width: 0 !important;
    width: 100%;
    background: transparent;
  }
  .ppn-pros-cons-table thead {
    display: none;
  }
  .ppn-pros-cons-table tbody,
  .ppn-pros-cons-table tr,
  .ppn-pros-cons-table td {
    display: block;
    width: 100% !important;
    box-sizing: border-box;
  }
  .ppn-pros-cons-table tr {
    margin-bottom: 14px;
    border: 1px solid var(--xy-line);
    border-radius: 8px;
    overflow: hidden;
    background: #fff;
    box-shadow: 0 10px 24px rgba(32, 36, 58, .08);
  }
  .ppn-pros-cons-table td {
    border-top: 1px solid #edf0ff;
    border-right: 0 !important;
    padding: 14px;
  }
  .ppn-pros-cons-table td:first-child {
    border-top: 0;
    background: #f4f5fb;
  }
  .ppn-pros-cons-table td:nth-child(2)::before,
  .ppn-pros-cons-table td:nth-child(3)::before {
    display: block;
    margin-bottom: 8px;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .04em;
    text-transform: uppercase;
    color: var(--xy-muted);
  }
  .ppn-pros-cons-table td:nth-child(2)::before { content: "Pro"; }
  .ppn-pros-cons-table td:nth-child(3)::before { content: "Contro"; }
  .ppn-deals-row,
  .ppn-offer-notes-grid,
  .ppn-reviews-carousel-grid,
  .expert-grid { grid-template-columns: 1fr; }
  .ppn-review-carousel { max-width: 100%; }
  .ppn-review-box { min-height: 270px; }
}
</style>"""

CAROUSEL_SCRIPT = '''<script>
setTimeout(function(){try{
  document.querySelectorAll('.ppn-review-carousel').forEach(function(wrap){
    var box = wrap.querySelector('.ppn-review-box');
    if(!box) return;
    var slides = box.querySelectorAll('.ppn-review-slide');
    var counter = box.querySelector('.ppn-review-current');
    var total = box.querySelector('.ppn-review-total');
    var idx = 0;
    if(!slides.length) return;
    if(total) total.textContent = slides.length;
    if(counter) counter.textContent = '1';
    wrap.querySelectorAll('.ppn-review-arrow').forEach(function(btn){
      btn.addEventListener('click', function(){
        slides[idx].classList.remove('ppn-review-slide--active');
        if(btn.getAttribute('data-dir')==='next'){
          idx = (idx+1) % slides.length;
        } else {
          idx = (idx-1+slides.length) % slides.length;
        }
        slides[idx].classList.add('ppn-review-slide--active');
        if(counter) counter.textContent = (idx+1).toString();
      });
    });
  });
}catch(e){}},300);
</script>'''

def build_testo(cfg):
    """cfg dict with all page-specific strings."""
    a = cfg["name_a"]; b = cfg["name_b"]
    slug_a = cfg["slug_a"]; slug_b = cfg["slug_b"]
    body_open = '''<div class="ppn-body-content" style="max-width: 1000px; margin: 0 auto; font-family: 'Inter',sans-serif; color: #4a4a4a; overflow: visible;">'''

    reviews_a = cfg["reviews_a"]
    reviews_b = cfg["reviews_b"]
    carousel_a = build_carousel(a, reviews_a, "supplier-a")
    carousel_b = build_carousel(b, reviews_b, "supplier-b")
    luce_a_deal = deal_card(cfg["luce_a_price"], cfg["luce_a_title"], cfg["luce_a_sub"], slug_a)
    luce_b_deal = deal_card(cfg["luce_b_price"], cfg["luce_b_title"], cfg["luce_b_sub"], slug_b)
    gas_a_deal = deal_card(cfg["gas_a_price"], cfg["gas_a_title"], cfg["gas_a_sub"], slug_a)
    gas_b_deal = deal_card(cfg["gas_b_price"], cfg["gas_b_title"], cfg["gas_b_sub"], slug_b)

    return f'''{body_open} {TESTO_CSS} {TESTO_POLISH_CSS} <h2>{cfg["h2_main"]}</h2>

<p>{cfg["p_intro_1"]}</p>

<p>Per approfondire il contesto puoi leggere le guide su <a href="https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"><strong>mercato libero dell&rsquo;energia</strong></a>, <a href="https://www.papernest.it/luce-gas/guida/calcolo-costo-luce/"><strong>quanto paghi ogni kWh</strong></a> e <a href="https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/"><strong>prezzo del gas in €/Smc</strong></a>.</p>

<div class="ppn-table-wrap"> <table class="ppn-pros-cons-table"> <thead> <tr> <th>Fornitore</th> <th>&#10003; Pro</th> <th>&#10007; Contro</th> </tr> </thead> <tbody> <tr> <td><span class="ppn-supplier">{a}</span></td> <td> <ul class="ppn-list-clean">{cfg["pro_a"]}</ul> </td> <td> <ul class="ppn-list-clean">{cfg["con_a"]}</ul> </td> </tr> <tr> <td><span class="ppn-supplier">{b}</span></td> <td> <ul class="ppn-list-clean">{cfg["pro_b"]}</ul> </td> <td> <ul class="ppn-list-clean">{cfg["con_b"]}</ul> </td> </tr> </tbody> </table> </div>
</div>
$IT_NRJ_CTA_fullwidth_general_nrj0$

{body_open}
<h2>{cfg["h2_offerte"]}</h2>

<p>{cfg["p_offerte_1"]}</p>

<p>Per supporto operativo trovi le guide su <a href="https://www.papernest.it/?post_type=nrj-0&p=15395"><strong>tempi per il cambio fornitore luce</strong></a>, <a href="https://www.papernest.it/luce-gas/trasloco/voltura-contatore/"><strong>voltura luce e gas</strong></a> e <a href="https://www.papernest.it/luce-gas/trasloco/subentro-contatore/"><strong>subentro</strong></a>.</p>

<h3>{cfg["h3_luce"]}</h3> <div class="ppn-deals-row"> <ppn-deals-list title-component="" as=""> {luce_a_deal} </ppn-deals-list> <ppn-deals-list title-component="" as=""> {luce_b_deal} </ppn-deals-list> </div> <div class="ppn-offer-notes-grid"> <div class="ppn-offer-note ppn-offer-note--enel"> <h4><strong>Quando scegliere {a} per la luce</strong></h4> <ul class="ppn-list-clean">{cfg["note_luce_a"]}</ul> </div> <div class="ppn-offer-note ppn-offer-note--eni"> <h4><strong>Quando conviene {b} per la luce</strong></h4> <ul class="ppn-list-clean">{cfg["note_luce_b"]}</ul> </div> </div>

<h3>{cfg["h3_gas"]}</h3> <div class="ppn-deals-row"> <ppn-deals-list title-component="" as=""> {gas_a_deal} </ppn-deals-list> <ppn-deals-list title-component="" as=""> {gas_b_deal} </ppn-deals-list> </div> <div class="ppn-offer-notes-grid"> <div class="ppn-offer-note ppn-offer-note--enel"> <h4><strong>{a} per il gas: pro e contro</strong></h4> <ul class="ppn-list-clean">{cfg["note_gas_a"]}</ul> </div> <div class="ppn-offer-note ppn-offer-note--eni"> <h4><strong>{b} gas: dove conviene</strong></h4> <ul class="ppn-list-clean">{cfg["note_gas_b"]}</ul> </div> </div>

<h3>{cfg["h3_reviews"]}</h3>

<div class="ppn-reviews-carousel-grid">
{carousel_a}

{carousel_b}
</div>

{CAROUSEL_SCRIPT}

<div class="review-card"> <div class="expert-header"><img class="icon" src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/03/papernest-favicon.png" alt="Logo" /> <div class="expert-title-container"> <div class="expert-title">{a} o {b}: il verdetto del nostro esperto</div> <div class="expert-subtitle">L&#39;opinione di Daniele Pjetri, esperto in energia</div> </div> </div> <div class="review-content"><p>{cfg["expert_p"]}</p> <div class="expert-grid"> <div class="expert-item expert-item--enel"><strong>{cfg["expert_box1_title"]}</strong> <span>{cfg["expert_box1_text"]}</span></div> <div class="expert-item expert-item--eni"><strong>{cfg["expert_box2_title"]}</strong> <span>{cfg["expert_box2_text"]}</span></div> <div class="expert-item expert-item--enel"><strong>{cfg["expert_box3_title"]}</strong> <span>{cfg["expert_box3_text"]}</span></div> <div class="expert-item expert-item--eni"><strong>{cfg["expert_box4_title"]}</strong> <span>{cfg["expert_box4_text"]}</span></div> </div> </div> <div class="author-box"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/36/2025/04/1674158856685.jpeg" alt="Daniele Pjetri" /> <div class="author-info"> <div class="name"><a href="https://www.papernest.it/redazione/daniele-pjetri/">Daniele Pjetri</a></div> <div class="title">Esperto in energia</div> <div class="date-update">Ultimo aggiornamento: <strong>$IT_today_date$</strong></div> </div> </div> </div> <p style="font-size: 12px; color: #666; margin-top: 16px;">Per informazioni sulla spesa personalizzata e altre offerte disponibili sul mercato puoi consultare il Portale Offerte Luce e Gas <a href="https://www.ilportaleofferte.it" target="_blank" rel="noopener noreferrer">www.ilportaleofferte.it</a>. Nota compliance: {legal_note(a, slug_a, b, slug_b)}</p>
</div>

{cta_block(a, b)}'''

# ---- LOAD REVIEWS ----
with open(os.path.join(BASE, "skills/xy-review-carousel/data/reviews.json")) as f:
    REVIEWS = json.load(f)

# ==================== PAGE 1: ENI O ACEA ====================
IDENTITY_BLOCK_ENI_ACEA = '''<h3>Eni Plenitude e Acea Energia: sono dello stesso gruppo?</h3>

<p>Una delle domande pi&ugrave; comuni quando si confrontano questi due fornitori riguarda il loro rapporto societario: <strong>Eni Plenitude e Acea Energia sono due entit&agrave; distinte</strong>, con propriet&agrave; e governance separate. <strong>Acea Energia</strong> fa parte del gruppo Acea S.p.A., quotato in Borsa Italiana e controllato dal Comune di Roma. <strong>Eni Plenitude</strong> &egrave; invece la societ&agrave; di vendita di energia retail del gruppo Eni S.p.A., quotato in Borsa Italiana con azionariato diffuso. Sono quindi due competitor del mercato libero che si confrontano alla pari, non societ&agrave; dello stesso gruppo. Per aggiornamenti societari ufficiali consigliamo di consultare la sezione Investor Relations di <a href="https://www.acea.it/investitori" target="_blank" rel="noopener noreferrer">acea.it</a> e i comunicati stampa di <a href="https://www.eni.com/it-IT/media/comunicati-stampa.html" target="_blank" rel="noopener noreferrer">eni.com</a>.</p>
'''

CALC_BLOCK_ENI_ACEA = '''<h3>Bolletta annua a confronto: quanto costano davvero Eni Plenitude e Acea</h3>

<div class="ppn-deals-row" style="grid-template-columns: 1fr 1fr 1fr;"> <div class="ppn-offer-note ppn-offer-note--enel"> <h4><strong>Eni Plenitude</strong> (luce + gas)</h4> <p style="font-size: 14px; margin: 6px 0;">27,00 &#8364; luce &times; 12<br>51,25 &#8364; gas &times; 12</p> <p style="font-size: 20px; font-weight: 700; color: #5a52ff; margin: 8px 0 0;">= 939 &#8364;/anno</p> </div> <div class="ppn-offer-note ppn-offer-note--eni"> <h4><strong>Acea Energia</strong> (luce + gas)</h4> <p style="font-size: 14px; margin: 6px 0;">23,70 &#8364; luce &times; 12<br>21,50 &#8364; gas &times; 12</p> <p style="font-size: 20px; font-weight: 700; color: #00bda8; margin: 8px 0 0;">= 542 &#8364;/anno</p> </div> <div class="ppn-offer-note" style="background: #fff6f7; border-color: #ffd9dc;"> <h4><strong>Differenza annua</strong></h4> <p style="font-size: 14px; margin: 6px 0;">Su profilo domestico 1.200 kWh + 800 Smc/anno &mdash; stime editoriali $italy_mese_anno$</p> <p style="font-size: 20px; font-weight: 700; color: #d32f2f; margin: 8px 0 0;">Acea risparmia ~397 &#8364;</p> </div> </div>

<p>Sulla base delle <strong>stime mensili editoriali</strong> delle card offerta, Acea Energia risulta pi&ugrave; economica di Eni Plenitude di circa <strong>397 &#8364;/anno</strong> su un profilo domestico standard &mdash; un delta rilevante che si spiega soprattutto con il prezzo materia prima del gas (0,175 &#8364;/Smc di Acea vs 0,6935 &#8364;/Smc di Eni Plenitude) e, in misura minore, con la stima luce pi&ugrave; bassa. Il trade-off reale non &egrave; prezzo contro prezzo: Eni Plenitude paga uno sconto sulla bolletta con <strong>notoriet&agrave; brand doppia</strong> (score 89 vs 62 nel nostro indice), un ecosistema digitale pi&ugrave; maturo e una reputazione nazionale consolidata. Se il tuo criterio prevalente &egrave; il risparmio, la scelta &egrave; Acea; se ti pesano affidabilit&agrave; percepita e qualit&agrave; dell&#39;app, Eni Plenitude resta un&#39;opzione solida nonostante il gap economico.</p>
'''

PAGE1 = {
    "folder": "eni-o-acea",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Acea Energia", "slug_b": "acea",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [68, 59, 70, 76, 52],
    "intro": "<strong>Meglio Eni Plenitude o Acea</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>Acea Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Meglio Eni Plenitude o Acea Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Eni Plenitude Fixa Time Smart e Acea Energia Fix risultano sostanzialmente equivalenti</strong> sulle stime mensili editoriali per un profilo domestico standard. Eni Plenitude &egrave; leggermente pi&ugrave; conveniente sulla luce grazie allo sconto canone del primo anno, mentre Acea Energia &egrave; leggermente pi&ugrave; conveniente sul gas grazie al prezzo materia prima pi&ugrave; basso. La scelta tra i due si gioca quindi pi&ugrave; sui fattori non economici: Eni Plenitude ha un brand pi&ugrave; riconoscibile a livello nazionale, Acea ha presidio storico nel Centro Italia e un programma fedelt&agrave; con piccoli bonus in bolletta.",
    "pro_a": '<li>&#9989; <strong>Sconto canone primo anno</strong>: 84 &#8364; di sconto sulla quota fissa di commercializzazione su Fixa Time Smart, con bonus aggiuntivo in buono spesa al momento dell&#39;attivazione.</li> <li>&#9989; <strong>Prezzo bloccato 12 mesi</strong> sia luce che gas: protezione dalle oscillazioni di mercato per tutta la durata promozionale.</li> <li>&#9989; Catalogo di offerte domestiche attive sul Portale Offerte ARERA, con presenza nazionale omogenea su tutte le regioni italiane.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong> di Acea Energia, gap che pesa sulla bolletta gas a parit&agrave; di profilo di consumo.</li> <li>&#9888;&#65039; <strong>Sconto canone valido solo il primo anno</strong>: dal secondo anno la quota fissa risale al canone pieno, riducendo il vantaggio iniziale.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale, verifica sempre il primo consuntivo.</li>',
    "pro_b": '<li>&#9989; <strong>Prezzo materia prima gas competitivo</strong> rispetto a Eni Plenitude, con vantaggio strutturale sulla bolletta gas a parit&agrave; di profilo.</li> <li>&#9989; <strong>Canoni stabili</strong> per luce e gas, senza sconti promozionali soggetti a scadenza nel primo anno.</li> <li>&#9989; <strong>Doppia opzione tariffaria</strong>: possibilit&agrave; di scegliere tra monoraria e multioraria a fasce, con condizioni contrattuali lineari.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Prezzo materia prima luce</strong> leggermente pi&ugrave; alto di Eni Plenitude, sommato al canone non scontato il primo anno pesa sulla stima totale.</li> <li>&#9888;&#65039; <strong>Canone non scontato</strong>: vantaggio Eni Plenitude sul canone luce vale solo per il primo anno, dal secondo si inverte.</li> <li>&#9888;&#65039; <strong>Copertura territoriale</strong> storicamente concentrata nel Centro Italia, con presidio commerciale principale nel Lazio.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni Plenitude o Acea? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e Acea Energia ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Le due offerte sono molto vicine sul totale ma con un&#39;asimmetria interessante: Eni Plenitude vince sulla luce grazie allo sconto canone primo anno, Acea Energia vince sul gas grazie al prezzo materia prima pi&ugrave; basso. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart Luce vs Acea Energia Fix Luce",
    "luce_a_price": "37,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1958 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Acea Energia Fix Luce",
    "luce_b_sub": "Stima mensile &middot; 0,181 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 96 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta significativamente sui primi 12 mesi, con bonus aggiuntivo in buono spesa.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li> <strong>Prezzo monoraria competitivo</strong>, in linea con Eni Plenitude sul lato componente energia.</li> <li> Possibilit&agrave; di scegliere tra <strong>tariffa monoraria o multioraria</strong> a fasce, condizioni contrattuali lineari.</li> <li> Programma fedelt&agrave; Acea con piccoli bonus in bolletta, segnalato positivamente su forum utenti.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Acea per il gas",
    "gas_a_price": "75,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7300 &#8364;/Smc fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "73,00&#8364;",
    "gas_b_title": "Acea Energia Fix Gas",
    "gas_b_sub": "Stima mensile &middot; 0,66 &#8364;/Smc fisso 12 mesi &middot; Canone 96 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima leggermente sopra Acea</strong>: gap di qualche euro al mese sulla bolletta gas su profilo domestico standard.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo materia prima competitivo</strong> rispetto a Eni Plenitude, vantaggio strutturale sulla bolletta gas a parit&agrave; di profilo di consumo.</li> <li> Canone in linea con la media del settore, prezzo bloccato per 12 mesi.</li> <li> Bolletta web e gestione contrattuale digitale inclusa nell&#39;offerta.</li>',
    "h3_reviews": "Eni Plenitude e Acea Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["acea"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Eni Plenitude Fixa Time Smart e Acea Energia Fix sono praticamente equivalenti sul totale annuo</strong> secondo le stime editoriali. La differenza si gioca sui dettagli: Eni Plenitude vince sulla luce per via dello sconto canone primo anno e ha un brand pi&ugrave; riconoscibile a livello nazionale, Acea Energia vince sul gas per il prezzo materia prima pi&ugrave; basso e ha un presidio storico nel Centro Italia. Il mio consiglio: se cerchi semplicit&agrave; e brand consolidato scegli Eni Plenitude, se vivi nel Lazio o vuoi privilegiare il fattore gas scegli Acea.",
    "expert_box1_title": "Se vuoi gestire tutto da app",
    "expert_box1_text": "L&#39;app <strong>Plenitude</strong> di Eni ti permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.",
    "expert_box2_title": "Se vuoi risparmiare sul gas",
    "expert_box2_text": "<strong>Acea Energia Fix Gas</strong> ha prezzo materia prima pi&ugrave; basso di Eni Plenitude, vantaggio strutturale sul gas per profili di consumo standard.",
    "expert_box3_title": "Se vuoi un brand nazionale",
    "expert_box3_text": "<strong>Eni Plenitude</strong> &egrave; tra i marchi del mercato libero italiano con copertura nazionale omogenea e reputazione consolidata.",
    "expert_box4_title": "Se sei nel Centro Italia",
    "expert_box4_text": "<strong>Acea</strong> ha presidio storico a Roma e nel Lazio con rete locale consolidata, vantaggio di prossimit&agrave; per eventuali problematiche operative.",
    "_unused": '''<h3>Domande frequenti su Eni Plenitude e Acea Energia</h3>

<details class="ppn-faq"><summary>Quanto si risparmia scegliendo Acea Energia rispetto a Eni Plenitude?</summary><div class="ppn-faq__answer">Sulla base delle stime mensili editoriali ad $italy_mese_anno$, su un profilo domestico standard (1.200 kWh/anno luce + 800 Smc/anno gas) Acea Energia &egrave; pi&ugrave; conveniente di Eni Plenitude di circa <strong>397 &#8364;/anno</strong>. Il gap si concentra sul gas (Acea SOLUZIONE SEMPLICE a 0,175 &#8364;/Smc contro Eni Plenitude Fixa Time Smart Gas a 0,6935 &#8364;/Smc), mentre sulla luce il vantaggio Acea &egrave; pi&ugrave; contenuto (~3 &#8364;/mese). Le stime sono editoriali e non sostituiscono un preventivo personalizzato: il dato reale dipende da area geografica, profilo d&#39;uso e aggiornamenti commerciali del fornitore.</div></details>

<details class="ppn-faq"><summary>Quale fornitore ha il servizio clienti migliore tra Eni Plenitude e Acea Energia?</summary><div class="ppn-faq__answer">Nessuno dei due ha un servizio clienti senza criticit&agrave;. Eni Plenitude raccoglie diverse segnalazioni su YouTube e Reddit per <strong>letture presunte in apertura contratto</strong> (l&#39;utente @gaspy75 descrive addebiti su 100 mc contro un consumo reale di 3 mc/mese) e tempi di risposta lunghi del call center. Acea Energia ha una base di recensioni pi&ugrave; ridotta ma include anche feedback positivi sul <strong>programma fedelt&agrave;</strong> con bonus in bolletta, mentre alcuni reclami pi&ugrave; specifici sono concentrati sulla bolletta dell&#39;acqua (ramo separato dal mercato luce/gas). Il consiglio: in entrambi i casi conserva sempre la prima fattura per verificare addebiti e consumi presunti.</div></details>

<details class="ppn-faq"><summary>Conviene cambiare da Eni Plenitude ad Acea Energia (o viceversa)?</summary><div class="ppn-faq__answer">Cambiare da Eni Plenitude ad Acea ha senso se il tuo criterio prevalente &egrave; il <strong>risparmio in bolletta</strong>: il delta annuo di ~397 &#8364; su profilo standard &egrave; significativo, soprattutto sul gas. Cambiare in direzione opposta (da Acea a Eni Plenitude) ha senso se valorizzi <strong>brand recognition</strong>, ecosistema digitale e copertura nazionale &mdash; ma stai pagando questi vantaggi con una bolletta sensibilmente pi&ugrave; alta. La procedura di switch &egrave; gratuita, automatica e non comporta interruzione del servizio: trovi i dettagli nella nostra guida <a href="https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/">cambio fornitore luce e gas</a>. Tipicamente il nuovo contratto entra in vigore entro 1-2 mesi dalla firma.</div></details>

<details class="ppn-faq"><summary>Eni Plenitude ha acquistato Acea Energia? Sono dello stesso gruppo?</summary><div class="ppn-faq__answer">No, Eni Plenitude e Acea Energia sono due entit&agrave; completamente separate. <strong>Acea Energia</strong> &egrave; controllata da Acea S.p.A., gruppo quotato in Borsa Italiana con azionariato di riferimento del Comune di Roma. <strong>Eni Plenitude</strong> &egrave; invece la societ&agrave; di vendita di energia retail del gruppo Eni S.p.A., quotato in Borsa Italiana con azionariato diffuso. Al momento della redazione di questa guida ($italy_mese_anno$) non risultano operazioni di acquisizione tra i due gruppi: per verificare eventuali aggiornamenti societari recenti puoi consultare la sezione Investor Relations di <a href="https://www.acea.it/investitori" target="_blank" rel="noopener noreferrer">acea.it</a> e i comunicati stampa di <a href="https://www.eni.com/it-IT/media/comunicati-stampa.html" target="_blank" rel="noopener noreferrer">eni.com</a>.</div></details>

<details class="ppn-faq"><summary>Cosa significa il codice LUCEBUSINESSESSENTIAL nelle offerte Acea?</summary><div class="ppn-faq__answer">&laquo;LUCEBUSINESSESSENTIAL&raquo; &egrave; il <strong>codice tecnico identificativo</strong> con cui Acea Energia registra l&#39;offerta sul Portale Offerte ARERA: gli operatori del mercato libero devono associare a ogni proposta commerciale un codice univoco per consentire il confronto sulla piattaforma istituzionale. La presenza di &laquo;BUSINESS&raquo; nel codice non implica che l&#39;offerta sia riservata alle partite IVA: pu&ograve; essere attivabile anche da utenza domestica. Il nome commerciale che vedi sul sito Acea pu&ograve; essere diverso dal codice tecnico: in caso di dubbio, verifica direttamente sul <a href="https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page" target="_blank" rel="noopener noreferrer">Portale Offerte ARERA</a> filtrando per fornitore Acea + tipo cliente domestico.</div></details>
''',
}

# ==================== PAGE 2: ENEL O A2A ====================
IDENTITY_BLOCK_ENEL_A2A = '''<h3>Enel ed A2A sono la stessa cosa? La differenza tra i due gruppi</h3>

<p>Una delle confusioni pi&ugrave; ricorrenti tra utenti del mercato libero riguarda il rapporto tra Enel e A2A: i nomi sono entrambi noti a livello nazionale ma <strong>i due fornitori non hanno nulla in comune sul piano societario</strong>. <strong>Enel Energia</strong> &egrave; la societ&agrave; di vendita del gruppo Enel S.p.A., leader storico del mercato elettrico italiano, quotato in Borsa Italiana con azionariato diffuso. <strong>A2A Energia</strong> &egrave; invece la societ&agrave; di vendita di A2A S.p.A., multiutility nata nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, partecipata dai Comuni di Milano e Brescia e quotata in Borsa Italiana, con un perimetro operativo concentrato nel Nord Italia. Sono due gruppi indipendenti con governance, strategia e copertura territoriale differenti: il confronto di questa guida &egrave; quindi tra competitor del mercato libero, non tra societ&agrave; dello stesso gruppo.</p>
'''

CALC_BLOCK_ENEL_A2A = '''<h3>Bolletta annua Enel vs A2A: quanto si risparmia davvero</h3>

<div class="ppn-deals-row" style="grid-template-columns: 1fr 1fr 1fr;"> <div class="ppn-offer-note ppn-offer-note--enel"> <h4><strong>Enel Energia</strong> (luce + gas)</h4> <p style="font-size: 14px; margin: 6px 0;">34,00 &#8364; luce &times; 12<br>40,00 &#8364; gas &times; 12</p> <p style="font-size: 20px; font-weight: 700; color: #5a52ff; margin: 8px 0 0;">= 888 &#8364;/anno</p> </div> <div class="ppn-offer-note ppn-offer-note--eni"> <h4><strong>A2A Energia</strong> (luce + gas)</h4> <p style="font-size: 14px; margin: 6px 0;">22,00 &#8364; luce &times; 12<br>20,85 &#8364; gas &times; 12</p> <p style="font-size: 20px; font-weight: 700; color: #00bda8; margin: 8px 0 0;">= 514 &#8364;/anno</p> </div> <div class="ppn-offer-note" style="background: #fff6f7; border-color: #ffd9dc;"> <h4><strong>Differenza annua</strong></h4> <p style="font-size: 14px; margin: 6px 0;">Su profilo domestico 1.200 kWh + 800 Smc/anno &mdash; stime editoriali $italy_mese_anno$</p> <p style="font-size: 20px; font-weight: 700; color: #d32f2f; margin: 8px 0 0;">A2A risparmia ~374 &#8364;</p> </div> </div>

<p>Sulla base delle <strong>stime mensili editoriali</strong> delle card offerta, A2A Energia risulta pi&ugrave; economica di Enel Energia di circa <strong>374 &#8364;/anno</strong> su un profilo domestico standard. Il gap &egrave; distribuito quasi equamente tra luce (12 &#8364;/mese in meno) e gas (circa 19 &#8364;/mese in meno) e si spiega con il prezzo kWh molto basso di A2A Smart Business+ (0,02000 &#8364;/kWh vs 0,135 di Enel) e con la materia prima gas a 0,12000 &#8364;/Smc contro 0,420 di Enel. Detto questo, Enel Energia ha vantaggi che non si vedono in bolletta: <strong>catalogo con 41 offerte luce attive</strong> sul Portale Offerte ARERA (il pi&ugrave; ampio del mercato), app tra le pi&ugrave; complete del settore, rete capillare di <strong>Spazio Enel</strong> per chi preferisce il contatto umano e copertura nazionale omogenea. Il verdetto dipende dal tuo criterio prevalente: massimo risparmio &rarr; A2A, massima affidabilit&agrave; percepita e assistenza fisica &rarr; Enel.</p>
'''

PAGE2 = {
    "folder": "enel-o-a2a",
    "name_a": "Enel Energia", "slug_a": "enel",
    "name_b": "A2A Energia", "slug_b": "a2a",
    "vals_a": [96, 57, 85, 85, 72],
    "vals_b": [85, 62, 62, 68, 72],
    "intro": "<strong>Meglio Enel o A2A</strong>? In questa guida confrontiamo <strong>Enel Energia</strong> e <strong>A2A Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube e Reddit.",
    "h2_main": "Meglio Enel Energia o A2A Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>A2A Click risulta pi&ugrave; conveniente di Enel Fix Web Luce e Gas</strong> su un profilo domestico standard, con il gap distribuito tra luce e gas e maggiormente concentrato sul gas. Il punto &egrave; che il prezzo non racconta tutta la storia. Enel Energia ha un catalogo di offerte ampio sul mercato libero, un&#39;app strutturata e la rete capillare di Spazio Enel per chi vuole un punto fisico. In pratica: se il tuo criterio &egrave; la bolletta pi&ugrave; leggera, A2A Click &egrave; la scelta razionale. Se cerchi brand nazionale, ampiezza di catalogo e assistenza fisica, Enel Energia resta un&#39;opzione solida.",
    "pro_a": '<li>&#9989; <strong>Catalogo offerte ampio</strong> sul Portale Offerte ARERA per clienti domestici, tra i pi&ugrave; estesi del mercato libero italiano sia su luce che su gas.</li> <li>&#9989; <strong>App Enel Energia</strong>: autolettura, gestione contratto, pagamento bolletta e monitoraggio consumi disponibili da smartphone senza chiamare il call center.</li> <li>&#9989; <strong>Rete Spazio Enel</strong> con presenza fisica sul territorio italiano per chi preferisce parlare con un operatore di persona &mdash; A2A non offre la stessa copertura nazionale.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Bolletta totale stimata pi&ugrave; alta</strong> di A2A Click su un profilo domestico standard, con gap distribuito su entrambe le componenti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong> di A2A Click Gas, gap che pesa di pi&ugrave; per chi ha consumi gas elevati.</li> <li>&#9888;&#65039; <strong>Servizio clienti</strong>: diverse recensioni online segnalano tempi di risoluzione lenti e difficolt&agrave; nel contatto con il call center.</li>',
    "pro_b": '<li>&#9989; <strong>Bolletta totale pi&ugrave; leggera</strong> di Enel Fix Web sulle stime editoriali per un profilo domestico standard, con vantaggio principale concentrato sul gas.</li> <li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione completamente online senza costi.</li> <li>&#9989; <strong>Presidio storico in Lombardia</strong>: gruppo nato nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, partecipato dai Comuni di Milano e Brescia.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Catalogo offerte ridotto</strong>: poche offerte attive sul Portale Offerte ARERA per clienti domestici rispetto al catalogo Enel.</li> <li>&#9888;&#65039; <strong>Copertura fisica concentrata nel Nord Italia</strong>: fuori dal bacino A2A la rete territoriale &egrave; meno capillare rispetto a Enel.</li> <li>&#9888;&#65039; <strong>Pratiche commerciali post-disdetta</strong>: alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla chiusura del contratto.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Enel o A2A? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Enel Energia e A2A ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. A2A Click batte Enel Fix Web sia sulla luce che sul gas: il gap pi&ugrave; ampio si registra sul gas, dove la materia prima A2A &egrave; significativamente pi&ugrave; bassa. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Enel Fix Web Luce vs A2A Click Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Enel Fix Web Luce",
    "luce_a_sub": "Stima mensile &middot; 0,138 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "35,00&#8364;",
    "luce_b_title": "A2A Click Luce",
    "luce_b_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Ecosistema digitale completo</strong>: l&#39;app Enel Energia permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.</li> <li> <strong>Rete Spazio Enel</strong>: punti fisici sul territorio dove parlare con un operatore di persona, fattore distintivo per utenti che non si affidano solo al digitale.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutto il periodo promozionale.</li>',
    "note_luce_b": '<li>&#128176; <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi sul contatore.</li> <li> Possibilit&agrave; di scegliere tra <strong>tariffa monoraria o multioraria</strong> a fasce, con prezzi competitivi sulla F2-F3.</li> <li> Canone nella media del settore per offerte fisse, gestione completamente digitale.</li>',
    "h3_gas": "Offerte gas: Enel o A2A per il gas",
    "gas_a_price": "73,00&#8364;",
    "gas_a_title": "Enel Fix Web Gas",
    "gas_a_sub": "Stima mensile &middot; 0,60 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "59,00&#8364;",
    "gas_b_title": "A2A Click Gas",
    "gas_b_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Enel, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima sopra A2A Click Gas</strong>: gap che pesa di pi&ugrave; per chi ha consumi gas elevati su un profilo annuo standard.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo materia prima competitivo</strong> sulle offerte a prezzo fisso del mercato libero, vantaggio strutturale sul gas rispetto ai principali competitor nazionali.</li> <li> Stesso canone di Click Luce, gestione contratto unificata se si attivano entrambe le forniture.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li>',
    "h3_reviews": "Enel Energia e A2A Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["enel"],
    "reviews_b": REVIEWS["a2a"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>A2A Click risulta pi&ugrave; conveniente di Enel Fix Web Luce e Gas</strong> secondo le stime mensili editoriali. Il gap si concentra soprattutto sul gas, dove la materia prima A2A &egrave; significativamente pi&ugrave; bassa di quella Enel. Ma se per te contano gestione digitale matura, ampiezza del catalogo, capillarit&agrave; dei punti fisici e un ecosistema completo, <strong>Enel Energia ha un vantaggio strutturale</strong> che va oltre il prezzo &mdash; soprattutto per chi vuole un brand nazionale con reputazione consolidata e la rete Spazio Enel per il contatto umano.",
    "expert_box1_title": "Se vuoi gestire tutto da app",
    "expert_box1_text": "L&#39;app <strong>Enel Energia</strong> permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.",
    "expert_box2_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box2_text": "<strong>A2A Click</strong> ha bolletta totale stimata pi&ugrave; leggera di Enel Fix Web sulle stime editoriali, con il gap pi&ugrave; ampio concentrato sul gas.",
    "expert_box3_title": "Se preferisci un punto fisico",
    "expert_box3_text": "La rete <strong>Spazio Enel</strong> ti permette di parlare con un operatore di persona &mdash; A2A non offre la stessa capillarit&agrave; a livello nazionale.",
    "expert_box4_title": "Se vuoi energia 100% green",
    "expert_box4_text": "<strong>A2A Click Luce</strong> eroga energia da fonti rinnovabili al 100% con prezzo bloccato 12 mesi e attivazione completamente online.",
    "_unused": '''<h3>Domande frequenti su Enel Energia e A2A Energia</h3>

<details class="ppn-faq"><summary>Quanto si risparmia scegliendo A2A Energia rispetto a Enel?</summary><div class="ppn-faq__answer">Sulla base delle stime mensili editoriali ad $italy_mese_anno$, su un profilo domestico standard (1.200 kWh/anno luce + 800 Smc/anno gas) A2A Energia &egrave; pi&ugrave; conveniente di Enel Energia di circa <strong>374 &#8364;/anno</strong>. Il gap &egrave; distribuito quasi equamente tra luce (~12 &#8364;/mese in meno) e gas (~19 &#8364;/mese in meno), grazie a A2A Smart Business+ Luce a 0,02000 &#8364;/kWh contro 0,135 di Enel Fix Web Luce e A2A Smart Casa+ Gas a 0,12000 &#8364;/Smc contro 0,420 di Enel. Le stime sono editoriali: il preventivo personalizzato varia in base ad area geografica e profilo d&#39;uso.</div></details>

<details class="ppn-faq"><summary>Qual &egrave; il fornitore con la copertura territoriale pi&ugrave; ampia tra Enel e A2A?</summary><div class="ppn-faq__answer">Enel Energia ha <strong>copertura nazionale omogenea</strong> in tutte le regioni italiane, con la rete Spazio Enel distribuita capillarmente sul territorio &mdash; un fattore distintivo per chi preferisce parlare di persona con un operatore. A2A Energia ha <strong>presidio storico nel Nord Italia</strong>, in particolare in Lombardia (gruppo nato nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, partecipato dai Comuni di Milano e Brescia): pur essendo attivo a livello nazionale sul mercato libero, il radicamento territoriale e la rete fisica sono concentrati nel bacino lombardo. Per chi vive fuori dal Nord, Enel offre un servizio strutturalmente pi&ugrave; capillare.</div></details>

<details class="ppn-faq"><summary>L&#39;app Enel Energia o l&#39;app A2A: quale &egrave; migliore per la gestione quotidiana?</summary><div class="ppn-faq__answer">L&#39;<strong>app Enel Energia</strong> &egrave; tra le pi&ugrave; complete del settore: permette autolettura, pagamento bollette, gestione contratto, monitoraggio consumi e simulazione spesa &mdash; tutto da smartphone, senza chiamare il call center. L&#39;app A2A Energia copre le funzioni essenziali (consultazione bollette, autolettura, gestione contratto) ma con un&#39;esperienza meno fluida secondo le valutazioni store. Per chi vuole gestire tutto in autonomia digitale, Enel ha un vantaggio strutturale; per chi privilegia l&#39;essenzialit&agrave; e magari preferisce contattare l&#39;assistenza, A2A &egrave; comunque sufficiente.</div></details>

<details class="ppn-faq"><summary>Enel ed A2A sono la stessa cosa? Sono dello stesso gruppo?</summary><div class="ppn-faq__answer"><strong>No, sono due gruppi completamente distinti</strong>. <strong>Enel Energia</strong> &egrave; la societ&agrave; di vendita del gruppo Enel S.p.A., leader storico del mercato elettrico italiano, quotato in Borsa Italiana con azionariato diffuso. <strong>A2A Energia</strong> &egrave; invece la societ&agrave; di vendita di A2A S.p.A., multiutility nata nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, partecipata dai Comuni di Milano e Brescia e anch&#39;essa quotata in Borsa Italiana. Sono due competitor del mercato libero con governance, strategia e copertura territoriale differenti: Enel ha presenza nazionale omogenea, A2A &egrave; concentrata nel Nord Italia.</div></details>

<details class="ppn-faq"><summary>L&#39;offerta A2A Smart Business+ Luce &egrave; disponibile anche per uso domestico?</summary><div class="ppn-faq__answer">Il nome commerciale &laquo;Smart <strong>Business</strong>+ Luce&raquo; pu&ograve; trarre in inganno chi cerca un&#39;offerta per la casa, ma A2A Energia commercializza questa formula <strong>anche per clientela residenziale domestica</strong>, non solo per partite IVA. Il termine &laquo;Business&raquo; nel nome &egrave; legato alla struttura tariffaria a fasce orarie (F1/F2/F3) e non al target obbligato. Per evitare ambiguit&agrave; in fase di attivazione, prima di firmare verifica direttamente sul sito <a href="https://www.a2aenergia.eu" target="_blank" rel="noopener noreferrer">a2aenergia.eu</a> nella sezione &laquo;Offerte casa&raquo; che la stessa formula sia listata, oppure contatta il servizio clienti A2A per conferma scritta. Stesso discorso non si pone per Smart Casa+ Gas, dove il nome &egrave; coerente col target residenziale.</div></details>
''',
}

# ==================== PAGE IREN O A2A ====================
PAGE_IREN_A2A = {
    "folder": "iren-o-a2a",
    "name_a": "Iren", "slug_a": "iren",
    "name_b": "A2A Energia", "slug_b": "a2a",
    "vals_a": [70, 61, 70, 68, 75],
    "vals_b": [85, 62, 62, 68, 72],
    "intro": "<strong>Meglio Iren o A2A Energia</strong>? In questa guida confrontiamo <strong>Iren</strong> e <strong>A2A Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube e Reddit.",
    "h2_main": "Meglio Iren o A2A Energia? Il confronto tra due multiutility del Nord Italia",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>A2A Click risulta pi&ugrave; leggera di Iren Revolution Salute sia sulla luce che sul gas</strong> per un profilo domestico standard. Ma il confronto non si esaurisce in bolletta: Iren e A2A sono due <strong>multiutility territoriali</strong> con radici industriali simili e vocazioni diverse. Iren nasce dalla tradizione dei servizi pubblici di Torino, Genova, Reggio Emilia e Parma, con un forte legame col ciclo idrico e con offerte che affiancano l&#39;energia a servizi non-commodity (polizze assistenza sanitaria, manutenzioni). A2A &egrave; la multiutility lombarda nata nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, con un posizionamento pi&ugrave; digital-first e un&#39;offerta commerciale essenziale. Due modelli diversi di presidio territoriale.",
    "pro_a": '<li>&#9989; <strong>Radicamento territoriale storico</strong> su Torino, Genova, Reggio Emilia e Parma con sportelli fisici e rete distributiva diretta nei bacini del Nord-Ovest e dell&#39;Emilia.</li> <li>&#9989; <strong>Offerte non-commodity integrate</strong>: il flagship Iren Revolution Salute include polizza di assistenza sanitaria con teleconsulti medici e rete convenzionata abbinata all&#39;offerta energetica.</li> <li>&#9989; <strong>Prezzo bloccato fino al $italy_mese_anno$</strong> su Iren Revolution Salute: una durata pi&ugrave; lunga rispetto ai classici 12 mesi della maggior parte dei competitor.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone mensile elevato</strong>: la quota di commercializzazione su Iren Revolution Salute pesa di pi&ugrave; rispetto ad A2A Click sulla stima mensile totale.</li> <li>&#9888;&#65039; <strong>Processo post-attivazione macchinoso</strong>: alcuni utenti segnalano attese lunghe per la prima bolletta e difficolt&agrave; a ricevere comunicazioni chiare dopo la sottoscrizione del contratto.</li> <li>&#9888;&#65039; <strong>Migrazione forzata ad app mobile</strong> per la gestione dell&#39;area clienti, senza comunicazione preventiva su alcune utenze &mdash; criticit&agrave; segnalata da utenti abituati alla gestione desktop.</li>',
    "pro_b": '<li>&#9989; <strong>Bolletta totale pi&ugrave; leggera</strong> di Iren Revolution Salute sulle stime editoriali per un profilo domestico standard, con vantaggio distribuito su luce e gas.</li> <li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi, con attivazione completamente online.</li> <li>&#9989; <strong>Gestione full digital</strong>: attivazione, fatturazione e area clienti completamente online, senza passaggi cartacei o necessit&agrave; di sportelli.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Copertura fisica concentrata in Lombardia</strong>: fuori dal bacino A2A la rete territoriale &egrave; meno strutturata rispetto al presidio Iren sul Nord-Ovest e sull&#39;Emilia.</li> <li>&#9888;&#65039; <strong>Catalogo commerciale essenziale</strong>: A2A offre un numero ridotto di formule rispetto al ventaglio Iren, che include bundle con servizi non-commodity.</li> <li>&#9888;&#65039; <strong>Pratiche commerciali post-disdetta</strong>: alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla chiusura del contratto.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Iren o A2A? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Iren e A2A Energia ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. A2A Click risulta pi&ugrave; leggera sia sulla luce che sul gas, con un gap che si spiega soprattutto con il canone annuo pi&ugrave; basso e con una materia prima gas pi&ugrave; competitiva. Iren gioca la sua partita su un altro terreno: la durata pi&ugrave; lunga del prezzo bloccato e l&#39;inclusione di servizi non-commodity come l&#39;assistenza sanitaria nel bundle Revolution Salute. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Iren Revolution Salute Luce vs A2A Click Luce",
    "luce_a_price": "45,00&#8364;",
    "luce_a_title": "Iren Revolution Salute Luce Prezzo Fisso",
    "luce_a_sub": "Stima mensile &middot; 0,1621 &#8364;/kWh monoraria prezzo bloccato fino al $italy_mese_anno$ &middot; Canone 165 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "35,00&#8364;",
    "luce_b_title": "A2A Click Luce",
    "luce_b_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Prezzo bloccato fino al $italy_mese_anno$</strong>: durata pi&ugrave; lunga rispetto ai tipici 12 mesi, protezione estesa contro le oscillazioni del PUN.</li> <li> <strong>Assistenza sanitaria inclusa</strong>: teleconsulti medici, servizi veterinari e rete convenzionata abbinati al contratto energia.</li> <li> <strong>Presidio territoriale con sportelli fisici</strong> nei bacini storici di Torino, Genova, Reggio Emilia e Parma.</li>',
    "note_luce_b": '<li>&#127793; <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi sul contatore.</li> <li> <strong>Canone pi&ugrave; leggero</strong> di Iren Revolution Salute di circa 51 &#8364;/anno sulla quota fissa di commercializzazione.</li> <li> Gestione full digital: attivazione, area clienti e bollette senza passaggi cartacei.</li>',
    "h3_gas": "Offerte gas: Iren o A2A per il gas",
    "gas_a_price": "63,00&#8364;",
    "gas_a_title": "Iren Web Self Gas Prezzo Fisso",
    "gas_a_sub": "Stima mensile &middot; 0,53 &#8364;/Smc prezzo fisso online &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "59,00&#8364;",
    "gas_b_title": "A2A Click Gas",
    "gas_b_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Attivazione online autonoma</strong> sul canale digitale Iren, in pochi minuti e senza intermediari.</li> <li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Iren, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Materia prima gas leggermente sopra A2A Click</strong>: il gap pesa su profili di consumo gas medi o alti.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo materia prima competitivo</strong> sulle offerte a prezzo fisso del mercato libero, tra i pi&ugrave; bassi rilevati sulle flagship nazionali.</li> <li> Stesso canone di Click Luce, gestione contratto unificata se si attivano entrambe le forniture dual fuel.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li>',
    "h3_reviews": "Iren e A2A Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["iren"],
    "reviews_b": REVIEWS["a2a"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>A2A Click risulta pi&ugrave; leggera di Iren Revolution Salute sia sulla luce che sul gas</strong> secondo le stime mensili editoriali. Ma il confronto tra queste due multiutility si gioca soprattutto sul <strong>modello di presidio territoriale</strong>: Iren &egrave; un operatore a vocazione tradizionale, con sportelli fisici nei bacini storici, prezzo bloccato a lunga durata e bundle che affiancano all&#39;energia servizi non-commodity come l&#39;assistenza sanitaria. A2A &egrave; digital-first, con un&#39;offerta commerciale essenziale ma leggera sulla bolletta. La scelta dipende da cosa cerchi: se privilegi il risparmio puro e la gestione full digital &rarr; A2A; se vivi nei bacini Iren e cerchi continuit&agrave; col fornitore storico dei servizi pubblici locali, con bundle articolati e sportelli fisici &rarr; Iren.",
    "expert_box1_title": "Se vivi nei bacini storici Iren",
    "expert_box1_text": "<strong>Iren</strong> mantiene sportelli fisici e presidio diretto su Torino, Genova, Reggio Emilia e Parma, con legame storico ai servizi pubblici locali.",
    "expert_box2_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box2_text": "<strong>A2A Click</strong> ha stima mensile totale pi&ugrave; leggera di Iren Revolution Salute sia sulla luce che sul gas, con canone di commercializzazione pi&ugrave; contenuto.",
    "expert_box3_title": "Se vuoi prezzo bloccato a lunga durata",
    "expert_box3_text": "<strong>Iren Revolution Salute Luce</strong> blocca il prezzo fino al $italy_mese_anno$, una durata pi&ugrave; estesa rispetto ai classici 12 mesi dei competitor.",
    "expert_box4_title": "Se vuoi energia 100% green",
    "expert_box4_text": "<strong>A2A Click Luce</strong> eroga energia da fonti rinnovabili al 100% con prezzo bloccato 12 mesi e attivazione completamente online.",
}

# ==================== PAGE 3: ENEL O SORGENIA ====================
PAGE3 = {
    "folder": "enel-o-sorgenia",
    "name_a": "Enel Energia", "slug_a": "enel",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "vals_a": [96, 57, 85, 85, 72],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio Enel Energia o Sorgenia</strong>? In questa guida confrontiamo <strong>Enel Energia</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Meglio Enel Energia o Sorgenia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>Enel Fix Web e Sorgenia Next Energy Smart sono allineati sulla luce</strong> mentre <strong>Enel ha un vantaggio di circa 16 &#8364;/mese sul gas</strong> per un profilo domestico standard. Il trade-off non si gioca solo sul prezzo: Sorgenia propone energia 100% green certificata e gestione completamente digitale, Enel Energia offre un catalogo offerte pi&ugrave; ampio, la rete Spazio Enel per il contatto fisico e un brand storicamente radicato a livello nazionale.",
    "pro_a": '<li>&#9989; <strong>Catalogo offerte ampio</strong> sul Portale Offerte ARERA per clienti domestici, con molteplici formule fisse e indicizzate sia su luce che su gas.</li> <li>&#9989; <strong>App Enel Energia</strong>: autolettura, gestione contratto, pagamento bolletta e monitoraggio consumi disponibili da smartphone senza chiamare il call center.</li> <li>&#9989; <strong>Rete Spazio Enel</strong> con presenza fisica sul territorio italiano per chi preferisce parlare con un operatore di persona &mdash; Sorgenia non offre assistenza fisica.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Fix Web non &egrave; 100% green</strong> nella formula flagship: per chi cerca energia da fonti rinnovabili certificate Enel propone altre offerte, ma non la versione pi&ugrave; promossa online.</li> <li>&#9888;&#65039; <strong>Canone annuo pi&ugrave; alto</strong> di Sorgenia Next Energy Smart di circa 24 &#8364;/anno sulla quota fissa di commercializzazione.</li> <li>&#9888;&#65039; <strong>Servizio clienti</strong>: alcuni utenti segnalano tempi di risoluzione lunghi e difficolt&agrave; nel contatto col call center nei casi di contenzioso.</li>',
    "pro_b": '<li>&#9989; <strong>Energia 100% green certificata</strong>: Next Energy Smart Luce e Gas erogano energia da fonti rinnovabili con prezzo bloccato 12 mesi e garanzia d&#39;origine.</li> <li>&#9989; <strong>Gestione completamente digitale</strong>: dal preventivo all&#39;attivazione, dalle bollette al servizio clienti, tutto avviene online o in app senza passaggi cartacei.</li> <li>&#9989; <strong>Canone flagship pi&ugrave; basso</strong> di Enel Fix Web (120 &#8364;/anno contro 144 &#8364;/anno), con sconto benvenuto per attivazioni online.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong> di Enel Fix Web, gap che pesa di pi&ugrave; su profili di consumo gas elevati.</li> <li>&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza esclusivamente online e telefonica, chi vuole parlare di persona con un operatore non trova sportelli Sorgenia sul territorio.</li> <li>&#9888;&#65039; <strong>Gestione reclami</strong>: alcuni utenti segnalano criticit&agrave; nei tempi di risposta e nella risoluzione di contenziosi specifici.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Enel o Sorgenia? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Enel Energia e Sorgenia ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Le due offerte luce sono sostanzialmente allineate sulla stima mensile; sul gas Enel ha un vantaggio strutturale grazie al prezzo materia prima pi&ugrave; basso. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Enel Fix Web Luce vs Sorgenia Next Energy Smart Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Enel Fix Web Luce",
    "luce_a_sub": "Stima mensile &middot; 0,138 &#8364;/kWh fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Ecosistema digitale completo</strong>: l&#39;app Enel Energia permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.</li> <li> <strong>Rete Spazio Enel</strong>: punti fisici sul territorio dove parlare con un operatore di persona, fattore distintivo per utenti che non si affidano solo al digitale.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutto il periodo promozionale.</li>',
    "note_luce_b": '<li>&#127793; <strong>Energia 100% green certificata</strong> da fonti rinnovabili con garanzia d&#39;origine, prezzo bloccato 12 mesi e attivazione completamente online.</li> <li> <strong>Canone pi&ugrave; leggero</strong> di Enel Fix Web sulla quota fissa di commercializzazione, con sconto benvenuto per chi attiva online.</li> <li> Gestione full digital dal preventivo alla fatturazione, nessun passaggio cartaceo richiesto.</li>',
    "h3_gas": "Offerte gas: Enel o Sorgenia per il gas",
    "gas_a_price": "73,00&#8364;",
    "gas_a_title": "Enel Fix Web Gas",
    "gas_a_sub": "Stima mensile &middot; 0,60 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Prezzo materia prima gas competitivo</strong> sulle offerte flagship a prezzo fisso, vantaggio strutturale rispetto a Sorgenia Next Energy Smart Gas su profili domestici standard.</li> <li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Enel, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li>',
    "note_gas_b": '<li>&#127793; <strong>Gas abbinato a offerta 100% green</strong>: Next Energy Smart &egrave; dual fuel con la componente luce da fonti rinnovabili certificate.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima sensibilmente sopra Enel Fix Web Gas</strong>: il gap pesa di pi&ugrave; su profili di consumo gas standard o elevati.</li>',
    "h3_reviews": "Enel Energia e Sorgenia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["enel"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Enel Fix Web risulta pi&ugrave; conveniente di Sorgenia Next Energy Smart</strong> secondo le stime mensili editoriali, con il gap concentrato sul gas (~16 &#8364;/mese) mentre la luce &egrave; sostanzialmente allineata. Sorgenia vince per&ograve; su due fattori non economici importanti: <strong>energia 100% green certificata</strong> e <strong>gestione completamente digitale</strong> dal preventivo alla bolletta. Enel Energia ha dalla sua un catalogo offerte pi&ugrave; ampio, un brand nazionale consolidato e la rete Spazio Enel per il contatto fisico. La scelta dipende dal tuo criterio prevalente: risparmio in bolletta e assistenza fisica &rarr; Enel; sostenibilit&agrave; green e full digital &rarr; Sorgenia.",
    "expert_box1_title": "Se vuoi energia 100% green",
    "expert_box1_text": "<strong>Sorgenia Next Energy Smart</strong> eroga energia da fonti rinnovabili certificate con prezzo bloccato 12 mesi e attivazione completamente online.",
    "expert_box2_title": "Se vuoi risparmiare sul gas",
    "expert_box2_text": "<strong>Enel Fix Web Gas</strong> ha prezzo materia prima pi&ugrave; basso di Sorgenia, vantaggio strutturale sul gas per profili di consumo standard.",
    "expert_box3_title": "Se vuoi gestione full digital",
    "expert_box3_text": "<strong>Sorgenia</strong> &egrave; nata come operatore online: preventivo, attivazione, bollette e gestione contratto avvengono sul sito o in app senza passaggi cartacei.",
    "expert_box4_title": "Se preferisci un punto fisico",
    "expert_box4_text": "La rete <strong>Spazio Enel</strong> permette di parlare con un operatore di persona &mdash; Sorgenia non offre assistenza fisica sul territorio italiano.",
}

# ==================== PAGE 4: ENI O A2A ====================
PAGE4 = {
    "folder": "eni-o-a2a",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "A2A Energia", "slug_b": "a2a",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [85, 62, 62, 68, 72],
    "intro": "<strong>Meglio Eni Plenitude o A2A</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>A2A Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Meglio Eni Plenitude o A2A Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>A2A Click risulta pi&ugrave; conveniente di Eni Plenitude Fixa Time Smart</strong> su un profilo domestico standard, con il gap distribuito su luce e gas. Entrambe le offerte erogano energia certificata 100% da fonti rinnovabili e sono a prezzo bloccato per 12 mesi. Il trade-off non si gioca solo sul prezzo: Eni Plenitude ha un brand pi&ugrave; riconoscibile a livello nazionale, uno sconto canone di 84 &#8364;/anno il primo anno e un ecosistema app maturo, A2A Energia ha un presidio storico in Lombardia con radici pubbliche (Comuni di Milano e Brescia) e un canone full pi&ugrave; leggero.",
    "pro_a": '<li>&#9989; <strong>Sconto canone primo anno</strong>: 84 &#8364; di sconto sulla quota fissa di commercializzazione su Fixa Time Smart, con ulteriore 5% sui corrispettivi a consumo in caso di addebito diretto.</li> <li>&#9989; <strong>Energia 100% green certificata</strong> con garanzie d&#39;origine europee, prezzo bloccato 12 mesi sia su luce che su gas.</li> <li>&#9989; <strong>Ecosistema app Plenitude</strong>: autolettura, gestione contratto, pagamento bollette e monitoraggio consumi disponibili senza chiamare il call center.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone pieno pi&ugrave; alto</strong> di A2A Click (144 &#8364;/anno contro 114 &#8364;/anno), lo sconto di 84 &#8364; vale solo il primo anno, dal secondo la quota fissa risale.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas sopra A2A Click Gas</strong>: gap che pesa di pi&ugrave; per chi ha consumi gas elevati su profilo annuo standard.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale, verifica sempre il primo consuntivo.</li>',
    "pro_b": '<li>&#9989; <strong>Bolletta totale pi&ugrave; leggera</strong> di Eni Plenitude Fixa Time Smart sulle stime editoriali per un profilo domestico standard, con vantaggio principale concentrato sul gas.</li> <li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione completamente online senza costi aggiuntivi.</li> <li>&#9989; <strong>Radici pubbliche in Lombardia</strong>: gruppo nato nel $italy_mese_anno$ dalla fusione tra AEM Milano e ASM Brescia, partecipato dai Comuni di Milano e Brescia, quotato in Borsa Italiana.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Nessuno sconto canone primo anno</strong>: canone full fin dal mese 1, nessuna promozione di benvenuto comparabile allo sconto 84 &#8364; di Eni Plenitude.</li> <li>&#9888;&#65039; <strong>Copertura fisica concentrata nel Nord Italia</strong>: fuori dal bacino A2A la rete territoriale &egrave; meno capillare rispetto al presidio nazionale di Eni Plenitude.</li> <li>&#9888;&#65039; <strong>Pratiche commerciali post-disdetta</strong>: alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla chiusura del contratto.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni Plenitude o A2A? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e A2A Energia ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. A2A Click batte Eni Plenitude Fixa Time Smart sia sulla luce che sul gas, con il gap pi&ugrave; ampio registrato sul gas dove la materia prima A2A &egrave; significativamente pi&ugrave; bassa. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart Luce vs A2A Click Luce",
    "luce_a_price": "37,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1958 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "35,00&#8364;",
    "luce_b_title": "A2A Click Luce",
    "luce_b_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta di 84 &#8364; sui primi 12 mesi, con ulteriore 5% sui corrispettivi a consumo per chi sceglie l&#39;addebito diretto.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale, energia 100% green certificata con garanzie d&#39;origine.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li>&#128176; <strong>Prezzo monoraria competitivo</strong>, canone full pi&ugrave; leggero del canone pieno di Eni Plenitude (114 &#8364; contro 144 &#8364; a regime dal secondo anno).</li> <li>&#127793; <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi.</li> <li> Possibilit&agrave; di scegliere tra <strong>tariffa monoraria o multioraria</strong> a fasce, con prezzi competitivi sulla F2-F3.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o A2A per il gas",
    "gas_a_price": "75,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7300 &#8364;/Smc fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "59,00&#8364;",
    "gas_b_title": "A2A Click Gas",
    "gas_b_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas sopra A2A Click Gas</strong>: gap di qualche euro al mese sulla bolletta gas su profilo domestico standard.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo materia prima competitivo</strong> sulle offerte a prezzo fisso del mercato libero, vantaggio strutturale sul gas rispetto ai principali competitor nazionali.</li> <li> Stesso canone di Click Luce (114 &#8364;/anno), gestione contratto unificata se si attivano entrambe le forniture.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li>',
    "h3_reviews": "Eni Plenitude e A2A Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["a2a"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>A2A Click risulta pi&ugrave; conveniente di Eni Plenitude Fixa Time Smart</strong> secondo le stime mensili editoriali, con il gap pi&ugrave; ampio concentrato sul gas dove la materia prima A2A &egrave; significativamente pi&ugrave; bassa. Entrambe le offerte erogano energia certificata 100% green e bloccano il prezzo per 12 mesi, quindi sul fattore sostenibilit&agrave; non c&#39;&egrave; vincitore. Il mio consiglio: se vuoi la bolletta pi&ugrave; leggera e non ti serve un brand nazionale scegli A2A Click; se valorizzi lo sconto canone del primo anno, l&#39;ecosistema digitale pi&ugrave; maturo e la riconoscibilit&agrave; del brand scegli Eni Plenitude Fixa Time Smart.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box1_text": "<strong>A2A Click</strong> ha bolletta totale stimata pi&ugrave; leggera di Eni Plenitude Fixa Time Smart sulle stime editoriali, con il gap pi&ugrave; ampio concentrato sul gas.",
    "expert_box2_title": "Se vuoi uno sconto di benvenuto",
    "expert_box2_text": "<strong>Eni Plenitude Fixa Time Smart</strong> offre 84 &#8364; di sconto canone sul primo anno pi&ugrave; un 5% sui corrispettivi a consumo con addebito diretto.",
    "expert_box3_title": "Se vuoi gestire tutto da app",
    "expert_box3_text": "L&#39;app <strong>Plenitude</strong> di Eni permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.",
    "expert_box4_title": "Se vivi in Lombardia",
    "expert_box4_text": "<strong>A2A Energia</strong> ha presidio storico in Lombardia con radici pubbliche (Comuni di Milano e Brescia), vantaggio di prossimit&agrave; per eventuali problematiche operative.",
}

# ==================== PAGE ENI O IREN ====================
PAGE_ENI_IREN = {
    "folder": "eni-o-iren",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Iren", "slug_b": "iren",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [70, 61, 70, 68, 75],
    "intro": "<strong>Meglio Eni Plenitude o Iren</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>Iren</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Meglio Eni Plenitude o Iren? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, sulla base delle stime mensili editoriali, <strong>Eni Plenitude Fixa Time Smart e Iren Revolution si giocano la scelta su criteri diversi</strong>. Eni Plenitude vince sulla luce grazie allo sconto canone del primo anno e ha un brand con copertura nazionale omogenea. Iren Revolution ha una durata del blocco prezzo pi&ugrave; lunga (fino al $italy_mese_anno$) e include polizze sanitarie e protezione spese nel canone. Sul gas le due offerte sono sostanzialmente allineate sulle stime mensili per un profilo domestico standard. La scelta tra i due si gioca quindi pi&ugrave; sui fattori non economici e sulla durata contrattuale che sul prezzo istantaneo.",
    "pro_a": '<li>&#9989; <strong>Sconto canone primo anno</strong>: 84 &#8364; di sconto sulla quota fissa di commercializzazione su Fixa Time Smart, con bonus aggiuntivo Telepass Base e voucher pedaggi.</li> <li>&#9989; <strong>Prezzo bloccato 12 mesi</strong> sia luce che gas: protezione dalle oscillazioni di mercato per tutta la durata promozionale, rinnovabile alla scadenza.</li> <li>&#9989; Catalogo di offerte domestiche attive sul Portale Offerte ARERA, con presenza nazionale omogenea su tutte le regioni italiane.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Sconto canone valido solo il primo anno</strong>: dal secondo anno la quota fissa risale al canone pieno, riducendo il vantaggio iniziale rispetto a Iren.</li> <li>&#9888;&#65039; <strong>Durata blocco prezzo pi&ugrave; corta</strong> di Iren Revolution (12 mesi contro blocco fino al $italy_mese_anno$), con esposizione pi&ugrave; frequente al rinnovo tariffario.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale, verifica sempre il primo consuntivo.</li>',
    "pro_b": '<li>&#9989; <strong>Blocco prezzo di lungo periodo</strong>: Iren Revolution mantiene il prezzo fisso fino al 31/05/2028, una durata significativamente pi&ugrave; lunga dei 12 mesi delle offerte concorrenti.</li> <li>&#9989; <strong>Polizza sanitaria inclusa</strong>: l&#39;offerta Revolution Salute Luce include teleconsulti medici e accesso a rete convenzionata nel canone.</li> <li>&#9989; <strong>Presidio storico nel Nord Italia</strong>: multiutility con radici in Piemonte, Liguria ed Emilia-Romagna, partecipata da diversi Comuni del Nord.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Canone flagship pi&ugrave; alto</strong> di Eni Plenitude sulle offerte Revolution: la quota fissa mensile pesa di pi&ugrave; sul totale bolletta rispetto alla versione scontata del primo anno di Eni.</li> <li>&#9888;&#65039; <strong>Copertura fisica concentrata al Nord</strong>: fuori dal bacino storico Iren la rete territoriale &egrave; meno capillare rispetto ai competitor nazionali.</li> <li>&#9888;&#65039; <strong>Gestione reclami</strong>: alcuni utenti segnalano criticit&agrave; nei tempi di risposta del servizio clienti su contenziosi specifici.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni Plenitude o Iren? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e Iren ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Eni Plenitude Fixa Time Smart Luce &egrave; pi&ugrave; leggera di Iren Revolution Salute Luce sulla stima mensile grazie allo sconto canone primo anno; sul gas le due offerte sono sostanzialmente allineate. Iren controbilancia con un blocco prezzo di lungo periodo (fino al $italy_mese_anno$) e polizze incluse nel canone. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart Luce vs Iren Revolution Salute Luce",
    "luce_a_price": "37,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1958 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "45,00&#8364;",
    "luce_b_title": "Iren Revolution Salute Luce Prezzo Fisso",
    "luce_b_sub": "Stima mensile &middot; 0,1621 &#8364;/kWh fisso fino al 31/05/2028 &middot; Canone 165 &#8364;/anno &middot; Polizza sanitaria inclusa &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta significativamente sui primi 12 mesi, con bonus Telepass Base e voucher 50 &#8364; per pedaggi.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale, rinnovabile alla scadenza.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li> <strong>Blocco prezzo di lungo periodo</strong>: prezzo kWh invariato fino al 31/05/2028, protezione contro oscillazioni del PUN su orizzonte pi&ugrave; ampio rispetto alle offerte annuali.</li> <li> <strong>Polizza sanitaria inclusa</strong> nel canone: teleconsulti medico generico, specialisti, veterinario e accesso a rete convenzionata.</li> <li>&#9888;&#65039; <strong>Canone pi&ugrave; alto</strong> di Eni Plenitude nel primo anno, compensato dalla durata del blocco e dai servizi inclusi.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Iren per il gas",
    "gas_a_price": "75,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7300 &#8364;/Smc fisso 12 mesi &middot; Canone 60 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "77,00&#8364;",
    "gas_b_title": "Iren Revolution Spese Protette Gas Prezzo Fisso",
    "gas_b_sub": "Stima mensile &middot; 0,626 &#8364;/Smc fisso fino al 31/05/2028 &middot; Canone 162 &#8364;/anno &middot; Polizza protezione spese inclusa &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti.</li> <li> <strong>Sconto canone primo anno</strong>: la quota fissa di commercializzazione risulta pi&ugrave; bassa rispetto al canone pieno di Iren Revolution Spese Protette Gas.</li>',
    "note_gas_b": '<li> <strong>Prezzo materia prima bloccato a lungo termine</strong>: il prezzo Smc resta invariato fino al 31/05/2028, copertura su orizzonte pluriennale contro oscillazioni del PSV.</li> <li>&#9888;&#65039; <strong>Canone pi&ugrave; alto</strong> di Eni Plenitude nel primo anno: la quota fissa mensile pesa sulla stima totale rispetto alla versione scontata di Fixa Time Smart.</li>',
    "h3_reviews": "Eni Plenitude e Iren: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["iren"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Eni Plenitude Fixa Time Smart e Iren Revolution si giocano la scelta su orizzonti temporali diversi</strong>. Eni Plenitude ha la stima mensile pi&ugrave; leggera nel primo anno grazie allo sconto canone, ma il vantaggio si riduce dal secondo anno quando la quota fissa risale al canone pieno. Iren Revolution parte pi&ugrave; cara sul canone ma blocca il prezzo fino al $italy_mese_anno$ e include polizze sanitarie e protezione spese: un vantaggio concreto per chi vuole certezza tariffaria di lungo periodo. Il mio consiglio: se ragioni su 12 mesi e ti interessa il brand nazionale scegli Eni Plenitude, se vuoi stabilit&agrave; pluriennale e servizi inclusi scegli Iren.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera il primo anno",
    "expert_box1_text": "<strong>Eni Plenitude Fixa Time Smart</strong> ha lo sconto canone 84 &#8364; sul primo anno, che porta la stima luce a circa 37 &#8364;/mese contro i 45 &#8364; di Iren Revolution Salute.",
    "expert_box2_title": "Se vuoi stabilit&agrave; pluriennale",
    "expert_box2_text": "<strong>Iren Revolution</strong> blocca il prezzo fino al 31/05/2028: una durata significativamente pi&ugrave; lunga dei 12 mesi delle offerte concorrenti, utile per chi vuole programmare.",
    "expert_box3_title": "Se cerchi un brand nazionale",
    "expert_box3_text": "<strong>Eni Plenitude</strong> ha copertura nazionale omogenea su tutte le regioni italiane e un ecosistema digitale con app matura per la gestione contratto.",
    "expert_box4_title": "Se vuoi servizi inclusi nel canone",
    "expert_box4_text": "<strong>Iren Revolution Salute</strong> include teleconsulti medici e rete convenzionata; <strong>Revolution Spese Protette Gas</strong> aggiunge la polizza di protezione spese domestiche.",
}

# ==================== PAGE EDISON O SORGENIA ====================
PAGE_EDISON_SORGENIA = {
    "folder": "edison-o-sorgenia",
    "name_a": "Edison Energia", "slug_a": "edison",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "focus_keyword": "edison o sorgenia",
    "h1": "Meglio Edison o Sorgenia? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
    "title_tag": "Meglio Edison o Sorgenia? Prezzi e offerte | papernest",
    "meta_description": "Meglio Edison o Sorgenia ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro, gestione digitale e recensioni reali.",
    "vals_a": [82, 64, 77, 85, 81],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio Edison o Sorgenia</strong>? Confrontiamo <strong>Edison Energia</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo <strong>PUN</strong>, <strong>PSV</strong>, canoni e gestione digitale. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Edison o Sorgenia: il verdetto",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Edison Web Luce e Gas parte pi&ugrave; bassa nelle stime editoriali</strong>. La luce Edison usa 0,114 &#8364;/kWh e 100 &#8364;/anno. Il gas Edison usa 0,47 &#8364;/Smc e 100 &#8364;/anno. Sorgenia Next Energy Smart punta su esperienza digitale, prezzo fisso per 12 mesi e bollette senza deposito cauzionale. Se vuoi il prezzo puro, Edison parte avanti. Se vuoi app, attivazione online e percorso digitale, Sorgenia resta coerente.",
    "pro_a": '<li>&#9989; <strong>Luce a 0,114 &#8364;/kWh</strong> con prezzo bloccato 12 mesi e canone 100 &#8364;/anno.</li> <li>&#9989; <strong>Gas a 0,47 &#8364;/Smc</strong>: la stima editoriale resta pi&ugrave; leggera di Sorgenia.</li> <li>&#9989; Energia luce da fonti rinnovabili e servizi Edison Risolve inclusi nella proposta web.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Offerta web con scadenza ravvicinata</strong>: controlla sempre la validit&agrave; prima di attivare.</li> <li>&#9888;&#65039; Alcuni utenti segnalano criticit&agrave; su bollette, conguagli e assistenza post-attivazione.</li> <li>&#9888;&#65039; I servizi aggiuntivi sono utili, ma non sostituiscono il confronto sul prezzo energia.</li>',
    "pro_b": '<li>&#9989; <strong>Gestione full digital</strong>: preventivo, contratto, bollette e consumi passano da area clienti e app.</li> <li>&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine.</li> <li>&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell&rsquo;offerta.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Prezzo finale da verificare nel preventivo</strong>: la pagina pubblica non mostra sempre tutti i valori puntuali.</li> <li>&#9888;&#65039; Alcune recensioni citano criticit&agrave; su contatore, importi e tempi di risposta.</li> <li>&#9888;&#65039; Non hai sportelli fisici: l&rsquo;assistenza resta soprattutto digitale o telefonica.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le card usano una stima editoriale su 1.200 kWh e 800 Smc, quindi servono per confrontare ordini di grandezza. Edison pubblica prezzi puntuali nella pagina Edison Web. Sorgenia mostra vantaggi, durata e vincoli principali. Il prezzo finale passa dal preventivo: verifica sempre il riepilogo prima della firma.",
    "h3_luce": "Luce: Edison Web vs Sorgenia Next Energy Smart",
    "luce_a_price": "30,00&#8364;",
    "luce_a_title": "Edison Web Luce",
    "luce_a_sub": "Stima mensile &middot; 0,114 &#8364;/kWh fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li>&#128176; <strong>Materia prima a 0,114 &#8364;/kWh</strong>: stima mensile pi&ugrave; leggera sul profilo standard.</li> <li>Prezzo bloccato per 12 mesi e canone annuo pubblicato in modo chiaro.</li> <li>&#127793; Energia elettrica certificata da fonti rinnovabili nella proposta web.</li>',
    "note_luce_b": '<li>&#127793; Energia elettrica da fonti rinnovabili certificate con Garanzie d&rsquo;Origine.</li> <li>App e area clienti aiutano a seguire bollette, consumi e pratiche senza carta.</li> <li>&#9888;&#65039; Prima di firmare, controlla il prezzo nel preventivo personalizzato.</li>',
    "h3_gas": "Gas: Edison Web vs Sorgenia Next Energy Smart",
    "gas_a_price": "56,00&#8364;",
    "gas_a_title": "Edison Web Gas",
    "gas_a_sub": "Stima mensile &middot; 0,47 &#8364;/Smc fisso 12 mesi &middot; Canone 100 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Materia prima a 0,47 &#8364;/Smc</strong>: vantaggio chiaro nei mesi con consumi gas alti.</li> <li>Stesso canone della luce Edison Web, utile se vuoi una gestione dual fuel unica.</li> <li>&#9888;&#65039; Controlla area geografica e documenti economici prima della firma.</li>',
    "note_gas_b": '<li>La gestione digitale resta il punto forte se vuoi ridurre telefonate e documenti cartacei.</li> <li>Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.</li> <li>&#9888;&#65039; La stima gas pesa pi&ugrave; di Edison sul profilo domestico standard.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["edison"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Su un profilo domestico standard, <strong>Edison Web Luce e Gas risulta pi&ugrave; leggera nelle stime editoriali di $italy_mese_anno$</strong>. Il vantaggio &egrave; netto sul gas e visibile anche sulla luce. Sorgenia resta interessante se dai priorit&agrave; a gestione digitale, app e bollette online. Il mio consiglio: scegli Edison se vuoi ridurre la spesa stimata. Scegli Sorgenia se vuoi un percorso digitale semplice e accetti di verificare il preventivo prima della firma.",
    "expert_box1_title": "Se guardi il prezzo",
    "expert_box1_text": "<strong>Edison Web</strong> parte avanti nelle stime editoriali su luce e gas, grazie a materia prima e canone pi&ugrave; leggeri.",
    "expert_box2_title": "Se vuoi tutto online",
    "expert_box2_text": "<strong>Sorgenia</strong> concentra attivazione, bollette e monitoraggio consumi in un percorso digitale senza passaggi cartacei.",
    "expert_box3_title": "Se consumi molto gas",
    "expert_box3_text": "<strong>Edison Web Gas</strong> pesa meno sul profilo da 800 Smc, soprattutto nei mesi invernali.",
    "expert_box4_title": "Se vuoi energia green",
    "expert_box4_text": "Entrambi i fornitori comunicano energia luce rinnovabile. Controlla sempre certificazioni e condizioni economiche aggiornate.",
}

def write_page(page):
    folder = os.path.join(BASE, page["folder"])
    os.makedirs(folder, exist_ok=True)
    intro = build_intro(page["intro"], page["name_a"], page["name_b"], page["vals_a"], page["vals_b"])
    testo = build_testo(page)
    intro_path = os.path.join(folder, "INTRO.html")
    testo_path = os.path.join(folder, "TESTO.html")
    with open(intro_path, "w") as f:
        f.write(intro)
    with open(testo_path, "w") as f:
        f.write(testo)
    meta_path = os.path.join(folder, "YOAST.md")
    h1 = page.get("h1", f"Meglio {page['name_a']} o {page['name_b']}? Confronto offerte, prezzi e recensioni $italy_mese_anno$")
    title = page.get("title_tag", f"Meglio {page['name_a']} o {page['name_b']}? Confronto prezzi e offerte | papernest")
    desc = page.get("meta_description", f"Meglio {page['name_a']} o {page['name_b']} ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi reali, pro e contro e recensioni verificate.")
    focus = page.get("focus_keyword", f"{page['name_a']} o {page['name_b']}".lower())
    canonical = f"https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{page['folder']}/"
    compliance = legal_note(page["name_a"], page["slug_a"], page["name_b"], page["slug_b"])
    metadata = f"""# Yoast Metadata — {page['name_a']} o {page['name_b']}

## H1
{h1}

## Title tag
{title}

## Meta description
{desc}

## Focus keyword
{focus}

## Slug
{page['folder']}

## Canonical URL
{canonical}

## Note compliance partner/non partner
{compliance}
"""
    with open(meta_path, "w") as f:
        f.write(metadata)
    archive_dir = os.path.join(folder, "_archive_pre_cleanup")
    slug_upper = page["folder"].upper()
    legacy_names = [
        f"{slug_upper}_INTRO.html",
        f"{slug_upper}_TESTO.html",
        "FINAL_INTRO.html",
        "FINAL_TESTO.html",
        "WP_METADATA.md",
    ]
    for legacy_name in legacy_names:
        src = os.path.join(folder, legacy_name)
        if not os.path.exists(src):
            continue
        os.makedirs(archive_dir, exist_ok=True)
        dest = os.path.join(archive_dir, legacy_name)
        if os.path.exists(dest):
            stem, ext = os.path.splitext(legacy_name)
            i = 2
            while os.path.exists(os.path.join(archive_dir, f"{stem}.{i}{ext}")):
                i += 1
            dest = os.path.join(archive_dir, f"{stem}.{i}{ext}")
        shutil.move(src, dest)
    print(f"Wrote {intro_path} ({len(intro)} bytes)")
    print(f"Wrote {testo_path} ({len(testo)} bytes)")
    print(f"Wrote {meta_path} ({len(metadata)} bytes)")

import sys
_arg = sys.argv[1] if len(sys.argv) > 1 else ""
if _arg == "edison-sorgenia":
    write_page(PAGE_EDISON_SORGENIA)
elif _arg == "enel-sorgenia":
    write_page(PAGE3)
elif _arg == "eni-acea":
    write_page(PAGE1)
elif _arg == "enel-a2a":
    write_page(PAGE2)
elif _arg == "eni-a2a":
    write_page(PAGE4)
elif _arg == "iren-a2a":
    write_page(PAGE_IREN_A2A)
elif _arg == "eni-iren":
    write_page(PAGE_ENI_IREN)
elif _arg == "":
    write_page(PAGE1)
    write_page(PAGE2)
print("DONE")

# ==================== PAGE A2A O EDISON ====================
PAGE_A2A_EDISON = {
    "folder": "a2a-o-edison",
    "name_a": "A2A Energia", "slug_a": "a2a",
    "name_b": "Edison Energia", "slug_b": "edison",
    "vals_a": [85, 62, 62, 68, 72],
    "vals_b": [82, 64, 77, 85, 81],
    "intro": "<strong>Meglio A2A Energia o Edison</strong>? In questa guida confrontiamo <strong>A2A Energia</strong> e <strong>Edison Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube e Reddit.",
    "h2_main": "Meglio A2A Energia o Edison Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Edison WEB conviene rispetto a A2A Click sulla luce</strong>, mentre <strong>A2A Click resta leggermente superiore sul gas</strong> grazie alla sua materia prima estremamente competitiva. Le due offerte si rivolgono a chi cerca gestione digitale e prezzi chiari, ma differiscono sul modello: Edison attacca con una componente di costi fissi (canone) molto scontata il primo anno, A2A preferisce mantenere un canone base pi&ugrave; alto compensandolo per&ograve; nel tempo con energia verde al 100%.",
    "pro_a": '<li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi, con attivazione online.</li> <li>&#9989; <strong>Materia prima gas competitiva</strong>: prezzo /Smc tra i migliori del mercato per le offerte fisse ad $italy_mese_anno$.</li> <li>&#9989; <strong>Radici pubbliche in Lombardia</strong>: gruppo solido e partecipato dai Comuni di Milano e Brescia.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone fisso piu\' alto</strong> rispetto allo sconto primo anno di Edison (114 &euro;/anno contro i circa 80 &euro;/anno di Edison).</li> <li>&#9888;&#65039; <strong>Copertura territoriale asimmetrica</strong>: concentrata fortemente nel Nord Italia.</li> <li>&#9888;&#65039; <strong>Assistenza cliente online</strong> con recensioni polarizzate, talvolta difficile raggiungere tempestivamente un operatore.</li>',
    "pro_b": '<li>&#9989; <strong>Costi fissi molto ridotti</strong> il primo anno (circa 6,67 &euro;/mese) sulle offerte Edison WEB.</li> <li>&#9989; <strong>Processo di attivazione efficace</strong> e molto chiaro per gli utenti, gestibile 100% online in pochi clic.</li> <li>&#9989; <strong>Spazio ed affidabilita\'</strong> storici nel mercato energetico italiano, con trasparenza contrattuale apprezzata nelle recensioni.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Materia prima gas piu\' cara</strong> rispetto all\'offerta aggressiva di A2A Click Gas (0,670 &euro;/Smc vs 0,490 &euro;/Smc).</li> <li>&#9888;&#65039; <strong>Sconto primo anno</strong>: il grosso del vantaggio economico di Edison WEB si perde dal dodicesimo mese quando scadono le promo sui costi fissi.</li> <li>&#9888;&#65039; <strong>Notorieta\' e fidelizzazione</strong>: minore impatto di fidelizzazione o programmi bonus a lungo termine rispetto ai competitor nazionali.</li>',
    "h2_offerte": "Conviene di pi&ugrave; A2A o Edison? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship web di A2A Energia e Edison ad $italy_mese_anno$, con le stime mensili editoriali su profilo domestico standard. Edison vince sulla luce (23,50 &euro; vs 35,00 &euro; stima mensile) poiche\' i costi fissi abbattuti al primo anno sono determinanti su profili luce standard. Sul gas invece la forbice si inverte leggermente, premiando i 0,490 &euro;/Smc di A2A contro i 0,670 &euro;/Smc di Edison sulle stime ad alti volumi. Scegli a seconda dei tuoi consumi prevalenti.",
    "h3_luce": "Offerte luce: A2A Click Luce vs Edison WEB Luce",
    "luce_a_price": "35,00&#8364;",
    "luce_a_title": "A2A Click Luce",
    "luce_a_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "23,50&#8364;",
    "luce_b_title": "Edison WEB Luce",
    "luce_b_sub": "Stima mensile &middot; 0,168 &#8364;/kWh monoraria fisso 12 mesi &middot; Quota fissa 6,67 &#8364;/mese (1&deg; anno) &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Energia 100% green</strong> e zero compromessi ambientali per la tariffa luce fissa.</li> <li> <strong>Ottimo prezzo della commodity</strong> al kWh per tutelarsi e risparmiare nel tempo.</li> <li>&#9888;&#65039; Attenzione pero\' ai <strong>costi fissi pieni (114&euro;)</strong> che alzano la stima annua rispetto allo sconto Edison.</li>',
    "note_luce_b": '<li>&#128176; <strong>Il costo annuo nel primo anno e\' tra i piu\' bassi</strong> grazie allo sconto sulla quota fissa (meno di 81&euro; all\'anno).</li> <li> Il contratto e\' semplice e chiaro fin dalle origini e si attiva in 10 minuti.</li> <li> Ricordati di valutare tra 12 mesi il rinnovo del contratto per non subire l\'aumento del canone post-promozione.</li>',
    "h3_gas": "Offerte gas: A2A Energia o Edison per il gas",
    "gas_a_price": "59,00&#8364;",
    "gas_a_title": "A2A Click Gas",
    "gas_a_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "51,00&#8364;",
    "gas_b_title": "Edison WEB Gas",
    "gas_b_sub": "Stima mensile &middot; 0,670 &#8364;/Smc fisso 12 mesi &middot; Quota fissa 6,67 &#8364;/mese (1&deg; anno) &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Materia prima competitiva: 0,49 &euro;/Smc</strong>, eccellente per chi accende i termosifoni pesantemente nei mesi invernali.</li> <li> La trasparenza di un prezzo bloccato per 12 mesi con la forza operativa della municipalizzata lombarda.</li>',
    "note_gas_b": '<li> Aderendo subito tieni giu\' le accise fisse, se hai <strong>profili d\'uso gas moderati</strong> (es. solo acqua calda o piani cottura).</li> <li>&#9888;&#65039; La materia prima a 0,670 &euro;/Smc si fa pesare decisamente se consumi pi&ugrave; dei classici 800 Smc annuali domestici medi.</li>',
    "h3_reviews": "A2A Energia e Edison Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["a2a"],
    "reviews_b": REVIEWS["edison"],
    "expert_p": "Se stiamo analizzando le tariffe ad $italy_mese_anno$ per un uso domestico classico, <strong>Edison fa una mossa intelligente per i nuovi clienti abbassando al massimo le spese fisse al primo anno</strong>. Sulla bolletta luce questo vale tanto, tanto da rendere Edison WEB un\'ottima scelta per la comodita\' e la digitalizzazione rapida. Dal canto suo <strong>A2A Click e\' la tariffa rifugio per il gas</strong>, avendo sganciato una materia prima (0,49) difficilmente battibile. Consigliamo Edison a piccoli consumatori, e A2A a chi ha alti consumi (specialmente di riscaldamento) che spingono il beneficio per il prezzo materia prima piu\' basso.",
    "expert_box1_title": "Se consumi molto gas in inverno",
    "expert_box1_text": "Scegli <strong>A2A Click Gas</strong>: con il gas a 0,490 &euro;/Smc vai ad abbattere direttamente l\'impatto pesante degli SMS prelevati nei mesi invernali.",
    "expert_box2_title": "Se vuoi costi fissi bassi fin da subito",
    "expert_box2_text": "<strong>Edison WEB</strong> e\' la regina dell\'attivazione con bassi canoni d\'ingresso il primo anno. Molto conveniente se abiti in appartamento o consumi poco.",
    "expert_box3_title": "Se vuoi attivazione veloce ed affidabile",
    "expert_box3_text": "Entrambi hanno un flusso pienamente online. <strong>Edison</strong> spunta punteggi di trasparenza spesso superiori nelle fasi di on-boarding rapido.",
    "expert_box4_title": "Se tieni all\'energia da rinnovabili",
    "expert_box4_text": "<strong>A2A Click Luce</strong> arriva con energia 100% green a marchio garantito incluso, perfetto per dare una mano all\'ambiente senza incertezze.",
}

import sys
if len(sys.argv) > 1 and sys.argv[1] == "a2a-edison":
    write_page(PAGE_A2A_EDISON)

# ==================== PAGE ENI PLENITUDE O EDISON ====================
PAGE_ENI_EDISON = {
    "folder": "eni-o-edison",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Edison Energia", "slug_b": "edison",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [82, 64, 77, 85, 81],
    "intro": "<strong>Meglio Eni Plenitude o Edison</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>Edison Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube e Reddit.",
    "h2_main": "Meglio Eni Plenitude o Edison Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Edison WEB risulta pi&ugrave; conveniente di Eni Plenitude Fixa Time Smart su entrambe le componenti</strong>, con un gap che si concentra sul gas grazie alla quota fissa abbattuta del primo anno e al costo materia prima luce contenuto. Eni Plenitude resta competitiva su notoriet&agrave; brand e copertura nazionale, ma paga uno scarto economico sensibile sulla bolletta stimata. La scelta si gioca tra <strong>risparmio immediato</strong> (Edison) e <strong>brand riconoscibile con ecosistema digitale maturo</strong> (Eni Plenitude), con due modelli tariffari diversi: Edison abbatte i costi fissi il primo anno, Eni Plenitude applica uno sconto canone pi&ugrave; contenuto ma mantiene coerenza di prezzo.",
    "pro_a": '<li>&#9989; <strong>Brand tra i pi&ugrave; riconoscibili</strong> del mercato libero italiano, con copertura nazionale omogenea e reputazione consolidata su tutte le regioni.</li> <li>&#9989; <strong>Ecosistema digitale maturo</strong>: app Plenitude per autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza passare dal call center.</li> <li>&#9989; <strong>Sconto canone primo anno</strong> su Fixa Time Smart, con bonus aggiuntivo in buono spesa all&#39;attivazione e prezzo bloccato 12 mesi su entrambe le forniture.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Bolletta totale stimata pi&ugrave; alta</strong> di Edison WEB su profilo domestico standard, con gap sensibile sia su luce che su gas.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas elevato</strong> rispetto ai competitor digitali: circa 0,705 &#8364;/Smc contro 0,670 &#8364;/Smc di Edison.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti su consumi stimati elevati nei primi mesi non corrispondenti al consumo reale, verifica sempre il primo consuntivo.</li>',
    "pro_b": '<li>&#9989; <strong>Quota fissa abbattuta il primo anno</strong>: costi fissi molto ridotti (circa 6,67 &#8364;/mese) su Edison WEB, determinanti sulla stima mensile luce.</li> <li>&#9989; <strong>Prezzo materia prima luce competitivo</strong>: 0,168 &#8364;/kWh fisso 12 mesi, inferiore all&#39;analogo prezzo bloccato Eni Plenitude.</li> <li>&#9989; <strong>Attivazione 100% online</strong>: flusso contrattuale gestibile in pochi minuti, trasparenza contrattuale apprezzata nelle recensioni.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Sconto quota fissa valido solo il primo anno</strong>: dal dodicesimo mese i costi fissi salgono al canone pieno, riducendo il vantaggio economico.</li> <li>&#9888;&#65039; <strong>Brand meno presente</strong> di Eni Plenitude sul mercato di massa: notoriet&agrave; percepita inferiore, minore impatto di fidelizzazione a lungo termine.</li> <li>&#9888;&#65039; <strong>Prezzo materia prima gas non aggressivo</strong>: 0,670 &#8364;/Smc &egrave; in linea con la media, senza vantaggio strutturale su profili di consumo gas elevati.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni Plenitude o Edison? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e Edison ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Edison WEB batte Eni Plenitude Fixa Time Smart sia sulla luce che sul gas: la differenza pi&ugrave; ampia si registra sulla luce, dove la quota fissa abbattuta del primo anno di Edison (6,67 &#8364;/mese) &egrave; significativamente pi&ugrave; bassa del canone Eni scontato. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart vs Edison WEB Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1881 &#8364;/kWh fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "23,50&#8364;",
    "luce_b_title": "Edison WEB Luce",
    "luce_b_sub": "Stima mensile &middot; 0,168 &#8364;/kWh monoraria fisso 12 mesi &middot; Quota fissa 6,67 &#8364;/mese (1&deg; anno) &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta di 54 &#8364; sui primi 12 mesi, con bonus aggiuntivo in buono spesa all&#39;attivazione.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li>&#128176; <strong>Quota fissa molto ridotta il primo anno</strong>: i costi fissi scendono a circa 80 &#8364;/anno, vantaggio economico determinante sulla stima luce.</li> <li> <strong>Prezzo bloccato 12 mesi</strong> sulla materia prima a 0,168 &#8364;/kWh, protezione contro rialzi del PUN.</li> <li>&#9888;&#65039; Ricordati di valutare il rinnovo a 12 mesi: alla scadenza dello sconto la quota fissa sale al canone pieno.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Edison per il gas",
    "gas_a_price": "76,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7050 &#8364;/Smc fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "51,00&#8364;",
    "gas_b_title": "Edison WEB Gas",
    "gas_b_sub": "Stima mensile &middot; 0,670 &#8364;/Smc fisso 12 mesi &middot; Quota fissa 6,67 &#8364;/mese (1&deg; anno) &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti con app Plenitude.</li> <li>&#9888;&#65039; <strong>Materia prima gas non competitiva</strong>: 0,7050 &#8364;/Smc &egrave; tra i pi&ugrave; alti sulle flagship digitali, gap che pesa a consumi elevati.</li>',
    "note_gas_b": '<li>&#128176; <strong>Quota fissa abbattuta</strong> anche sul gas il primo anno, bolletta totale pi&ugrave; leggera di Eni Plenitude su profilo standard 800 Smc/anno.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PSV per tutta la durata promozionale.</li> <li>&#9888;&#65039; Il vantaggio viene meno dal secondo anno quando la quota fissa risale a canone pieno: valuta il rinnovo alla scadenza.</li>',
    "h3_reviews": "Eni Plenitude e Edison Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["edison"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>Edison WEB batte Eni Plenitude Fixa Time Smart sul totale annuo</strong> grazie alla quota fissa abbattuta del primo anno, che pesa in particolare sulla stima luce. Il vantaggio Edison &egrave; concreto ma circoscritto ai primi 12 mesi: alla scadenza dello sconto il canone torna pieno e la forbice si restringe. Eni Plenitude paga il gap economico con due elementi non trascurabili: <strong>brand riconoscibile</strong>, ecosistema digitale con app matura e catalogo ampio sul Portale Offerte ARERA. Il mio consiglio: se vuoi la bolletta pi&ugrave; leggera a partire dal primo mese scegli Edison, se ti pesano brand nazionale e continuit&agrave; di servizio scegli Eni Plenitude.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera il primo anno",
    "expert_box1_text": "<strong>Edison WEB</strong> abbatte la quota fissa a 6,67 &#8364;/mese il primo anno: vantaggio economico determinante sulla stima luce, soprattutto su profili domestici standard.",
    "expert_box2_title": "Se vuoi un brand consolidato",
    "expert_box2_text": "<strong>Eni Plenitude</strong> &egrave; tra i marchi pi&ugrave; riconoscibili del mercato libero italiano con copertura nazionale omogenea e un ecosistema digitale con app matura.",
    "expert_box3_title": "Se consumi poco e vuoi contratti semplici",
    "expert_box3_text": "<strong>Edison WEB</strong> ha processo di attivazione 100% online rapido, trasparenza contrattuale e quota fissa bassa che premia profili di consumo contenuti.",
    "expert_box4_title": "Se vuoi gestire tutto da app",
    "expert_box4_text": "L&#39;app <strong>Plenitude</strong> di Eni permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.",
}

if len(sys.argv) > 1 and sys.argv[1] == "eni-plenitude-edison":
    write_page(PAGE_ENI_EDISON)

# ==================== PAGE ENI PLENITUDE O HERA ====================
PAGE_ENI_HERA = {
    "folder": "eni-o-hera",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Hera Comm", "slug_b": "hera",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [74, 61, 54, 34, 68],
    "intro": "<strong>Meglio Eni o Hera</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> e <strong>Hera Comm</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Meglio Eni o Hera? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Eni Plenitude Fixa Time Smart ed Hera Hybrid Special si rivolgono a profili diversi</strong>. Eni Plenitude compete su copertura nazionale e brand riconoscibile, con sconto canone primo anno e prezzo bloccato 12 mesi. Hera Comm &egrave; radicata in Emilia-Romagna, Veneto, Friuli-Venezia Giulia e Marche con una struttura multi-utility (luce, gas, acqua, teleriscaldamento) e una formula ibrida a 24 mesi. La scelta si gioca tra <strong>presenza nazionale omogenea</strong> (Eni Plenitude) e <strong>bundle multi-utility territoriale</strong> (Hera) &mdash; con un gap economico contenuto sulla luce e pi&ugrave; ampio sul gas.",
    "pro_a": '<li>&#9989; <strong>Sconto canone primo anno</strong>: quota fissa ridotta su Fixa Time Smart, con bonus aggiuntivo in buono spesa all&#39;attivazione e prezzo bloccato 12 mesi su entrambe le forniture.</li> <li>&#9989; <strong>Copertura nazionale omogenea</strong>: presenza commerciale su tutte le regioni italiane, senza asimmetrie territoriali.</li> <li>&#9989; <strong>Ecosistema digitale maturo</strong>: app Plenitude per autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza call center.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong> di Hera Hybrid Special: 0,7050 &#8364;/Smc contro 0,499 &#8364;/Smc, gap che pesa sulla bolletta gas a profilo standard.</li> <li>&#9888;&#65039; <strong>Sconto canone valido solo il primo anno</strong>: dal secondo anno la quota fissa risale al canone pieno.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale.</li>',
    "pro_b": '<li>&#9989; <strong>Prezzo materia prima gas competitivo</strong>: 0,499 &#8364;/Smc su Hybrid Special, vantaggio strutturale sulla bolletta gas su profili di consumo elevato.</li> <li>&#9989; <strong>Bundle multi-utility</strong>: chi ha gi&agrave; acqua o teleriscaldamento Hera pu&ograve; gestire tutte le utenze domestiche con un unico interlocutore.</li> <li>&#9989; <strong>Durata 24 mesi</strong>: condizioni economiche bloccate per due anni, orizzonte pi&ugrave; lungo dei classici 12 mesi.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Presidio territoriale asimmetrico</strong>: presenza concentrata in Emilia-Romagna, Veneto, Friuli-Venezia Giulia e Marche, minore copertura nel resto d&#39;Italia.</li> <li>&#9888;&#65039; <strong>Canone luce non scontato</strong>: quota fissa di 12 &#8364;/mese senza promozioni primo anno come Eni Plenitude.</li> <li>&#9888;&#65039; <strong>Catalogo offerte domestiche</strong> meno ampio sul Portale Offerte ARERA rispetto ai brand nazionali.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni o Hera? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude e Hera Comm ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Sulla luce le due offerte sono sostanzialmente allineate, con un leggero vantaggio Eni Plenitude grazie allo sconto canone primo anno. Sul gas il divario &egrave; pi&ugrave; netto e premia Hera Comm grazie al prezzo materia prima pi&ugrave; basso. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart vs Hera Hybrid Special Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1881 &#8364;/kWh fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "45,00&#8364;",
    "luce_b_title": "Hera Hybrid Special Luce",
    "luce_b_sub": "Stima mensile &middot; 0,1349 &#8364;/kWh ibrido 24 mesi &middot; Quota fissa 144 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta sui primi 12 mesi, con bonus aggiuntivo in buono spesa all&#39;attivazione.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li> <strong>Formula ibrida 24 mesi</strong>: prezzo bloccato sulla componente luce con orizzonte pluriennale, pi&ugrave; lungo delle classiche offerte a 12 mesi.</li> <li> <strong>Bundle multi-utility</strong>: chi ha gi&agrave; acqua o teleriscaldamento Hera pu&ograve; gestire tutte le utenze domestiche da un&#39;unica area clienti.</li> <li>&#9888;&#65039; <strong>Canone non scontato</strong>: quota fissa di 12 &#8364;/mese senza promo primo anno, incide sulla stima totale.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Hera per il gas",
    "gas_a_price": "76,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7050 &#8364;/Smc fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "57,00&#8364;",
    "gas_b_title": "Hera Hybrid Special Gas",
    "gas_b_sub": "Stima mensile &middot; 0,499 &#8364;/Smc ibrido 24 mesi &middot; Quota fissa 144 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti con app Plenitude.</li> <li>&#9888;&#65039; <strong>Materia prima gas non competitiva</strong>: 0,7050 &#8364;/Smc contro 0,499 &#8364;/Smc di Hera, gap sensibile sulla bolletta gas.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo materia prima gas tra i pi&ugrave; bassi</strong>: 0,499 &#8364;/Smc ibrido su orizzonte 24 mesi, vantaggio strutturale su profili di consumo gas elevato.</li> <li> <strong>Presidio locale della rete</strong>: Hera gestisce direttamente la distribuzione gas in molte zone dell&#39;Emilia-Romagna, vantaggio operativo per manutenzione e conoscenza infrastrutturale.</li>',
    "h3_reviews": "Eni Plenitude e Hera Comm: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["hera"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>la scelta tra Eni Plenitude ed Hera Comm dipende dal peso del gas nella bolletta e dalla tua residenza</strong>. Eni Plenitude Fixa Time Smart gioca la carta del brand nazionale e dello sconto canone primo anno, con una stima luce leggermente pi&ugrave; leggera. Hera Hybrid Special ribalta il confronto sul gas grazie a una materia prima significativamente pi&ugrave; bassa (circa 200 &#8364;/anno di risparmio a profilo standard) e offre durata 24 mesi. Il mio consiglio: se vivi in Emilia-Romagna, Veneto o Marche e consumi gas in quantit&agrave; rilevanti scegli Hera; se vuoi copertura nazionale, app matura e gestione centralizzata scegli Eni Plenitude.",
    "expert_box1_title": "Se consumi molto gas",
    "expert_box1_text": "<strong>Hera Hybrid Special Gas</strong> a 0,499 &#8364;/Smc su 24 mesi &egrave; la scelta pi&ugrave; efficace: il gap sulla materia prima diventa determinante su profili con riscaldamento a gas.",
    "expert_box2_title": "Se vuoi copertura nazionale",
    "expert_box2_text": "<strong>Eni Plenitude</strong> ha presenza commerciale omogenea su tutte le regioni italiane, senza asimmetrie territoriali tipiche dei brand multi-utility locali.",
    "expert_box3_title": "Se sei gi&agrave; cliente Hera per acqua o rifiuti",
    "expert_box3_text": "<strong>Hera Comm</strong> permette di gestire tutte le utenze domestiche con un unico interlocutore: un vantaggio operativo concreto su bolletta e assistenza.",
    "expert_box4_title": "Se vuoi gestire tutto da app",
    "expert_box4_text": "L&#39;app <strong>Plenitude</strong> di Eni permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza chiamare il call center.",
}

if len(sys.argv) > 1 and sys.argv[1] == "eni-hera":
    write_page(PAGE_ENI_HERA)

# ==================== PAGE ENI PLENITUDE O ESTRA ====================
PAGE_ENI_ESTRA = {
    "folder": "eni-o-estra",
    "name_a": "Eni Plenitude", "slug_a": "eni-plenitude",
    "name_b": "Estra", "slug_b": "estra",
    "vals_a": [93, 62, 70, 51, 77],
    "vals_b": [52, 68, 77, 85, 61],
    "intro": "<strong>Eni o Estra</strong>? In questa guida confrontiamo <strong>Eni Plenitude</strong> ed <strong>Estra</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube e Reddit.",
    "h2_main": "Eni o Estra? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Eni Plenitude Fixa Time Smart ed Estra giocano su piani diversi</strong>. Eni Plenitude punta su brand riconoscibile, copertura nazionale e sconto canone primo anno. Estra ha radici nel Centro Italia (Toscana, Umbria, Marche, Abruzzo), catalogo ampio sul Portale Offerte ARERA per il gas e offerta luce con canone pi&ugrave; alto ma prezzo materia prima competitivo. La scelta si gioca tra <strong>presenza nazionale omogenea</strong> (Eni Plenitude) e <strong>presidio territoriale con offerte gas competitive</strong> (Estra).",
    "pro_a": '<li>&#9989; <strong>Sconto canone primo anno</strong>: quota fissa ridotta su Fixa Time Smart, con bonus aggiuntivo in buono spesa all&#39;attivazione e prezzo bloccato 12 mesi su entrambe le forniture.</li> <li>&#9989; <strong>Copertura nazionale omogenea</strong>: presenza commerciale su tutte le regioni italiane, senza asimmetrie territoriali.</li> <li>&#9989; <strong>Ecosistema digitale maturo</strong>: app Plenitude per autolettura, pagamento bollette, gestione contratto e monitoraggio consumi senza call center.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Prezzo materia prima gas pi&ugrave; alto</strong> di Estra Unica Flex Gas: 0,7050 &#8364;/Smc contro 0,12 &#8364;/Smc indicizzato, gap sensibile sulla componente energia.</li> <li>&#9888;&#65039; <strong>Sconto canone valido solo il primo anno</strong>: dal secondo anno la quota fissa risale al canone pieno.</li> <li>&#9888;&#65039; <strong>Letture presunte in apertura contratto</strong>: alcuni utenti segnalano addebiti elevati nei primi mesi non corrispondenti al consumo reale.</li>',
    "pro_b": '<li>&#9989; <strong>Catalogo gas ampio</strong> sul Portale Offerte ARERA, con presenza storica e consolidata nelle regioni del Centro Italia.</li> <li>&#9989; <strong>Prezzo materia prima luce competitivo</strong>: componente energia molto bassa su Trend Pi&ugrave;, con quota canone pi&ugrave; alta ma stima mensile contenuta.</li> <li>&#9989; <strong>Onboarding lineare</strong>: processo di attivazione chiaro e gestione pratica con canali digitali dedicati.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Notoriet&agrave; brand inferiore</strong> sul mercato di massa rispetto a Eni Plenitude: minore impatto di fidelizzazione nazionale.</li> <li>&#9888;&#65039; <strong>Presidio territoriale asimmetrico</strong>: presenza storica concentrata in Toscana, Umbria, Marche e Abruzzo, copertura meno capillare in altre regioni.</li> <li>&#9888;&#65039; <strong>Canone luce pi&ugrave; alto</strong>: 264 &#8364;/anno su Trend Pi&ugrave; Luce, da valutare in funzione del profilo di consumo.</li>',
    "h2_offerte": "Conviene di pi&ugrave; Eni o Estra? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di Eni Plenitude ed Estra ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. Sulla luce Estra Trend Pi&ugrave; Luce risulta competitiva grazie al prezzo materia prima molto basso nonostante il canone pi&ugrave; alto. Sul gas Estra Unica Flex &egrave; indicizzata al PSV con canone contenuto, mentre Eni Plenitude Fixa Time Smart blocca il prezzo a 0,7050 &#8364;/Smc con sconto canone primo anno. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: Eni Plenitude Fixa Time Smart vs Estra Trend Pi&ugrave; Luce",
    "luce_a_price": "39,00&#8364;",
    "luce_a_title": "Eni Plenitude Fixa Time Smart Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1881 &#8364;/kWh fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "27,00&#8364;",
    "luce_b_title": "Estra Trend Pi&ugrave; Luce",
    "luce_b_sub": "Stima mensile &middot; 0,017 &#8364;/kWh indicizzato PUN &middot; Canone 264 &#8364;/anno &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Sconto canone primo anno</strong>: quota fissa di commercializzazione ridotta sui primi 12 mesi, con bonus aggiuntivo in buono spesa all&#39;attivazione.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale.</li> <li>&#9888;&#65039; Alcuni utenti segnalano letture presunte elevate in apertura contratto &mdash; verifica il primo consuntivo prima di pagare a fiducia.</li>',
    "note_luce_b": '<li> <strong>Prezzo indicizzato al PUN</strong>: componente energia molto bassa che si adatta alle oscillazioni del mercato, con spread contenuto.</li> <li> <strong>Canone pi&ugrave; alto</strong> (264 &#8364;/anno): pesa sulla struttura contrattuale ma compensato dal prezzo materia prima competitivo.</li> <li>&#9888;&#65039; Il prezzo indicizzato varia mensilmente con il PUN: valuta la tua tolleranza alle oscillazioni prima dell&#39;attivazione.</li>',
    "h3_gas": "Offerte gas: Eni Plenitude o Estra per il gas",
    "gas_a_price": "76,00&#8364;",
    "gas_a_title": "Eni Plenitude Fixa Time Smart Gas",
    "gas_a_sub": "Stima mensile &middot; 0,7050 &#8364;/Smc fisso 12 mesi &middot; Canone 90 &#8364;/anno (1&deg; anno scontato) &middot; Profilo 800 Smc/anno",
    "gas_b_price": "22,00&#8364;",
    "gas_b_title": "Estra Unica Flex Gas",
    "gas_b_sub": "Stima mensile &middot; 0,12 &#8364;/Smc indicizzato PSV &middot; Canone 132 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li> <strong>Gestione centralizzata</strong>: per chi ha gi&agrave; la luce con Eni Plenitude, aggiungere il gas semplifica il monitoraggio da un&#39;unica area clienti con app Plenitude.</li> <li>&#9888;&#65039; <strong>Prezzo bloccato 12 mesi</strong>: scelta indicata per chi preferisce la certezza tariffaria alle oscillazioni del PSV.</li>',
    "note_gas_b": '<li>&#128176; <strong>Prezzo indicizzato al PSV</strong>: componente energia molto bassa che segue l&#39;indice di mercato, con spread contenuto sulla componente variabile.</li> <li> <strong>Catalogo gas ampio</strong> sul Portale Offerte ARERA: presenza storica nel Centro Italia con presidio operativo consolidato.</li> <li>&#9888;&#65039; Il prezzo indicizzato varia mensilmente con il PSV: valuta la tua tolleranza alle oscillazioni prima dell&#39;attivazione.</li>',
    "h3_reviews": "Eni Plenitude ed Estra: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["eni"],
    "reviews_b": REVIEWS["estra"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>il confronto Eni Plenitude vs Estra dipende dalla tolleranza alle oscillazioni tariffarie</strong>. Eni Plenitude Fixa Time Smart blocca il prezzo per 12 mesi con sconto canone il primo anno, scelta indicata per chi vuole certezza sulla bolletta. Estra Trend Pi&ugrave; Luce ed Estra Unica Flex Gas sono invece offerte indicizzate al PUN e al PSV: componente energia molto bassa ma soggetta alle oscillazioni mensili del mercato. Il mio consiglio: se abiti nel Centro Italia, tolleri variazioni tariffarie e cerchi prezzi di mercato competitivi scegli Estra; se vuoi copertura nazionale, app matura e prezzo bloccato scegli Eni Plenitude.",
    "expert_box1_title": "Se vuoi il prezzo bloccato 12 mesi",
    "expert_box1_text": "<strong>Eni Plenitude Fixa Time Smart</strong> blocca il prezzo per 12 mesi su entrambe le forniture, con sconto canone il primo anno e protezione contro le oscillazioni.",
    "expert_box2_title": "Se tolleri oscillazioni tariffarie",
    "expert_box2_text": "<strong>Estra Trend Pi&ugrave;</strong> ed <strong>Estra Unica Flex</strong> indicizzano al PUN e al PSV: componente energia bassa ma prezzo variabile mensilmente.",
    "expert_box3_title": "Se vuoi copertura nazionale",
    "expert_box3_text": "<strong>Eni Plenitude</strong> ha presenza commerciale omogenea su tutte le regioni italiane; <strong>Estra</strong> &egrave; storicamente concentrata in Toscana, Umbria, Marche e Abruzzo.",
    "expert_box4_title": "Se vuoi gestire tutto da app",
    "expert_box4_text": "L&#39;app <strong>Plenitude</strong> di Eni permette autolettura, pagamento bollette, gestione contratto e monitoraggio consumi; Estra ha canali digitali pi&ugrave; lineari ma meno maturi.",
}

if len(sys.argv) > 1 and sys.argv[1] == "eni-estra":
    write_page(PAGE_ENI_ESTRA)

# ==================== PAGE A2A O DOLOMITI ====================
PAGE_A2A_DOLOMITI = {
    "folder": "a2a-o-dolomiti",
    "name_a": "A2A Energia", "slug_a": "a2a",
    "name_b": "Dolomiti Energia", "slug_b": "dolomiti-energia",
    "vals_a": [85, 62, 62, 68, 72],
    "vals_b": [65, 76, 77, 68, 80],
    "intro": "<strong>Meglio A2A o Dolomiti Energia</strong>? In questa guida confrontiamo <strong>A2A Energia</strong> e <strong>Dolomiti Energia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e Facebook.",
    "h2_main": "Meglio A2A Energia o Dolomiti Energia? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>A2A Click e Dolomiti Mitica Energia giocano su due piani diversi</strong>. A2A Energia &egrave; multiutility lombarda partecipata dai Comuni di Milano e Brescia, con offerta luce 100% green a prezzo fisso 12 mesi e materia prima gas tra le pi&ugrave; competitive del mercato. Dolomiti Energia &egrave; il fornitore storico del Trentino-Alto Adige, integrato verticalmente con produzione idroelettrica propria, tutta l&#39;energia certificata 100% rinnovabile con Garanzie d&#39;Origine e gas compensato CO&#8322;. La scelta si gioca tra <strong>presidio lombardo con materia prima gas aggressiva</strong> (A2A) e <strong>filiera idroelettrica trentina con servizio clienti apprezzato</strong> (Dolomiti).",
    "pro_a": '<li>&#9989; <strong>Materia prima gas competitiva</strong>: 0,49 &#8364;/Smc fisso 12 mesi su A2A Click, tra i prezzi pi&ugrave; bassi del mercato libero ad $italy_mese_anno$.</li> <li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi con attivazione online senza costi aggiuntivi sul contatore.</li> <li>&#9989; <strong>Radici pubbliche solide</strong>: gruppo partecipato dai Comuni di Milano e Brescia, quotato in Borsa Italiana, perimetro multiutility (energia, acqua, teleriscaldamento, igiene urbana).</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Copertura territoriale asimmetrica</strong>: presidio storico concentrato in Lombardia, rete commerciale meno capillare nel resto d&#39;Italia.</li> <li>&#9888;&#65039; <strong>Pratiche commerciali post-disdetta</strong>: alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla chiusura del contratto.</li> <li>&#9888;&#65039; <strong>Catalogo offerte ridotto</strong>: meno proposte domestiche sul Portale Offerte ARERA rispetto ai brand con copertura nazionale.</li>',
    "pro_b": '<li>&#9989; <strong>Filiera idroelettrica integrata</strong>: Dolomiti Energia produce energia dalle centrali idroelettriche alpine di propriet&agrave; del Gruppo Dolomiti, tutta certificata 100% rinnovabile con Garanzie d&#39;Origine.</li> <li>&#9989; <strong>Gas compensato CO&#8322;</strong>: offerte gas con compensazione delle emissioni, impatto ambientale dichiarato come azzerato.</li> <li>&#9989; <strong>Servizio clienti apprezzato</strong>: recensioni positive su trasparenza delle offerte e disponibilit&agrave; di canali di assistenza (call center + sportelli fisici nel Trentino).</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Presidio territoriale concentrato</strong>: copertura storica in Trentino-Alto Adige, fuori dal territorio di origine le offerte non risultano sempre tra le pi&ugrave; economiche del mercato libero.</li> <li>&#9888;&#65039; <strong>Notoriet&agrave; brand regionale</strong>: minore riconoscibilit&agrave; nazionale rispetto a multiutility con copertura su pi&ugrave; regioni.</li> <li>&#9888;&#65039; <strong>Catalogo offerte pi&ugrave; snello</strong>: proposte concentrate su poche tariffe flagship (Mitica Energia, Family Web, Casa Agile), meno scelta per profili atipici.</li>',
    "h2_offerte": "Conviene di pi&ugrave; A2A o Dolomiti Energia? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di A2A Energia e Dolomiti Energia ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. A2A Click gioca la carta della materia prima gas molto bassa e dell&#39;energia 100% green, Dolomiti Mitica Energia porta la filiera idroelettrica integrata con tariffa bioraria F1/F23 e canone pi&ugrave; contenuto. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: A2A Click Luce vs Dolomiti Mitica Energia",
    "luce_a_price": "35,00&#8364;",
    "luce_a_title": "A2A Click Luce",
    "luce_a_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Dolomiti Mitica Energia Luce",
    "luce_b_sub": "Stima mensile &middot; 0,16 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Energia 100% idroelettrica con Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li> <strong>Energia 100% green</strong> da fonti rinnovabili a prezzo bloccato 12 mesi, attivazione esclusivamente online senza costi aggiuntivi sul contatore.</li> <li> Possibilit&agrave; di scegliere tra <strong>tariffa monoraria o multioraria</strong> a fasce, con prezzi competitivi sulla F2-F3.</li> <li> Canone nella media del settore per offerte fisse, gestione completamente digitale.</li>',
    "note_luce_b": '<li> <strong>Filiera idroelettrica integrata</strong>: energia prodotta dalle centrali alpine del Gruppo Dolomiti con Garanzie d&#39;Origine certificate.</li> <li> <strong>Opzione bioraria F1/F23</strong>: versione bimestrale con 0,172 &#8364;/kWh in F1 e 0,145 &#8364;/kWh in F23, utile per chi concentra i consumi nelle ore serali e nel weekend.</li> <li>&#9888;&#65039; Alcuni utenti segnalano che fuori dal territorio trentino le condizioni non sempre risultano competitive rispetto ai brand nazionali.</li>',
    "h3_gas": "Offerte gas: A2A Energia o Dolomiti per il gas",
    "gas_a_price": "59,00&#8364;",
    "gas_a_title": "A2A Click Gas",
    "gas_a_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "57,00&#8364;",
    "gas_b_title": "Dolomiti Family Web Gas",
    "gas_b_sub": "Stima mensile &middot; 0,435 &#8364;/Smc fisso 12 mesi &middot; Canone 144 &#8364;/anno &middot; Gas compensato CO&#8322; &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Materia prima gas tra le pi&ugrave; basse del mercato</strong>: 0,49 &#8364;/Smc fisso 12 mesi, vantaggio strutturale per chi accende i termosifoni nei mesi invernali.</li> <li> <strong>Gestione unificata</strong>: stesso canone di A2A Click Luce, pratica contrattuale semplificata se si attivano entrambe le forniture.</li>',
    "note_gas_b": '<li>&#128176; <strong>Materia prima ancora pi&ugrave; competitiva</strong>: 0,435 &#8364;/Smc fisso, gap di circa 44 &#8364;/anno a favore di Dolomiti su profilo standard, ma compensato dal canone pi&ugrave; alto (144 &#8364;/anno).</li> <li> <strong>Gas compensato CO&#8322;</strong>: offerte con compensazione delle emissioni, coerenti con il posizionamento green del gruppo.</li> <li> <strong>Opzione Casa Agile Gas</strong>: variante indicizzata PSV + 0,2 &#8364;/Smc con canone ridotto a 72 &#8364;/anno, alternativa per profili gas contenuti.</li>',
    "h3_reviews": "A2A Energia e Dolomiti Energia: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["a2a"],
    "reviews_b": REVIEWS["dolomiti"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>la scelta tra A2A e Dolomiti dipende dalla tua residenza e dal peso del gas</strong>. A2A Click resta la scelta razionale fuori dal Trentino: materia prima gas a 0,49 &#8364;/Smc e energia 100% green a prezzo bloccato sono difficili da battere sul mercato nazionale. Dolomiti Mitica Energia conviene se vivi in Trentino-Alto Adige e vuoi filiera idroelettrica integrata con sportelli fisici per l&#39;assistenza: prezzo gas leggermente pi&ugrave; basso ma compensato da canone pi&ugrave; alto, stima mensile sovrapponibile. Il mio consiglio: A2A per Lombardia e resto d&#39;Italia, Dolomiti per chi abita nel bacino trentino e valorizza presidio locale.",
    "expert_box1_title": "Se consumi molto gas in inverno",
    "expert_box1_text": "<strong>A2A Click Gas</strong> a 0,49 &#8364;/Smc e <strong>Dolomiti Family Web Gas</strong> a 0,435 &#8364;/Smc sono le due materie prime pi&ugrave; basse del confronto: scegli A2A per canone contenuto, Dolomiti se i consumi gas sono molto elevati.",
    "expert_box2_title": "Se vivi in Trentino-Alto Adige",
    "expert_box2_text": "<strong>Dolomiti Energia</strong> ha presidio storico con sportelli fisici e filiera idroelettrica locale: vantaggio operativo concreto per assistenza e conoscenza del territorio.",
    "expert_box3_title": "Se vuoi energia 100% rinnovabile",
    "expert_box3_text": "Entrambe le offerte partono da fonti rinnovabili certificate: <strong>A2A Click Luce</strong> con garanzia di origine, <strong>Dolomiti Mitica Energia</strong> con idroelettrico di propriet&agrave; del Gruppo Dolomiti.",
    "expert_box4_title": "Se vuoi attivazione 100% online",
    "expert_box4_text": "<strong>A2A Click</strong> si attiva completamente online senza costi aggiuntivi sul contatore: flusso digitale pi&ugrave; snello rispetto a Dolomiti, che privilegia anche i canali tradizionali.",
}

if len(sys.argv) > 1 and sys.argv[1] == "a2a-dolomiti":
    write_page(PAGE_A2A_DOLOMITI)

# ==================== PAGE A2A O ESTRA ====================
PAGE_A2A_ESTRA = {
    "folder": "a2a-o-estra",
    "name_a": "A2A Energia", "slug_a": "a2a",
    "name_b": "Estra", "slug_b": "estra",
    "vals_a": [85, 62, 62, 68, 72],
    "vals_b": [52, 68, 77, 85, 61],
    "intro": "<strong>Meglio A2A o Estra</strong>? In questa guida confrontiamo <strong>A2A Energia</strong> ed <strong>Estra</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e Facebook.",
    "h2_main": "Meglio A2A Energia o Estra? Confronto offerte luce e gas, recensioni e convenienza",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>A2A Click ed Estra Unica Fix Assicura si rivolgono a territori diversi</strong>. A2A Energia &egrave; multiutility lombarda con energia 100% green a prezzo fisso e materia prima gas tra le pi&ugrave; competitive del mercato. Estra &egrave; il fornitore storico del Centro Italia (Toscana, Umbria, Marche, Abruzzo), con offerta Unica Fix Assicura che include pacchetto assistenza casa e gas. La scelta si gioca tra <strong>presidio lombardo con materia prima gas aggressiva</strong> (A2A) e <strong>presidio Centro Italia con servizi assicurativi inclusi</strong> (Estra) &mdash; con un gap economico a favore di A2A Click su entrambe le componenti.",
    "pro_a": '<li>&#9989; <strong>Materia prima gas competitiva</strong>: 0,49 &#8364;/Smc fisso 12 mesi su A2A Click, tra i prezzi pi&ugrave; bassi del mercato libero ad $italy_mese_anno$.</li> <li>&#9989; <strong>Energia 100% green</strong>: A2A Click Luce eroga energia da fonti rinnovabili a prezzo bloccato 12 mesi con attivazione online senza costi aggiuntivi sul contatore.</li> <li>&#9989; <strong>Radici pubbliche solide</strong>: gruppo partecipato dai Comuni di Milano e Brescia, quotato in Borsa Italiana, perimetro multiutility (energia, acqua, teleriscaldamento).</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Copertura territoriale asimmetrica</strong>: presidio storico concentrato in Lombardia, rete commerciale meno capillare nel Centro-Sud Italia.</li> <li>&#9888;&#65039; <strong>Pratiche commerciali post-disdetta</strong>: alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla chiusura del contratto.</li> <li>&#9888;&#65039; <strong>Catalogo offerte ridotto</strong>: meno proposte domestiche sul Portale Offerte ARERA rispetto ai brand con copertura nazionale.</li>',
    "pro_b": '<li>&#9989; <strong>Presidio Centro Italia</strong>: Estra &egrave; radicata in Toscana, Umbria, Marche e Abruzzo con catalogo ampio sul Portale Offerte ARERA e rete commerciale consolidata.</li> <li>&#9989; <strong>Pacchetto assistenza incluso</strong>: le offerte Unica Fix Assicura includono servizio di assistenza casa per piccoli guasti domestici, differenziante rispetto alle tariffe standard.</li> <li>&#9989; <strong>Energia da fonti rinnovabili</strong>: offerte luce con componente green certificata e focus su efficienza energetica.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Materia prima luce pi&ugrave; alta</strong>: 0,182 &#8364;/kWh su Unica Fix contro 0,139 &#8364;/kWh di A2A Click, gap sensibile sulla componente energia.</li> <li>&#9888;&#65039; <strong>Notoriet&agrave; brand inferiore</strong> sul mercato di massa: score Trustpilot contenuto (circa 1,7/5 da 92 recensioni), minore impatto di fidelizzazione nazionale.</li> <li>&#9888;&#65039; <strong>Copertura territoriale concentrata</strong>: presenza storica nel Centro Italia, fuori dal bacino regionale la competitivit&agrave; si riduce.</li>',
    "h2_offerte": "Conviene di pi&ugrave; A2A o Estra? Offerte luce e gas a confronto",
    "p_offerte_1": "Sotto trovi le offerte flagship di A2A Energia ed Estra ad $italy_mese_anno$ con le stime mensili editoriali su profilo domestico standard. A2A Click batte Estra Unica Fix Assicura sia sulla luce che sul gas: la materia prima A2A &egrave; pi&ugrave; bassa su entrambe le componenti, il gap si allarga sul gas dove A2A applica 0,49 &#8364;/Smc contro 0,54 &#8364;/Smc di Estra. Estra compensa in parte con il pacchetto assistenza incluso. Le stime sono editoriali e non sostituiscono un preventivo personalizzato &mdash; usa i link di scoperta per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Offerte luce: A2A Click Luce vs Estra Unica Fix Assicura Luce",
    "luce_a_price": "35,00&#8364;",
    "luce_a_title": "A2A Click Luce",
    "luce_a_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Energia 100% green &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "44,00&#8364;",
    "luce_b_title": "Estra Unica Fix Assicura Luce",
    "luce_b_sub": "Stima mensile &middot; 0,182 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 132 &#8364;/anno &middot; Pacchetto assistenza casa incluso &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li>&#128176; <strong>Materia prima competitiva</strong>: 0,139 &#8364;/kWh fisso 12 mesi, tra i prezzi pi&ugrave; bassi del mercato libero su offerte green.</li> <li> <strong>Energia 100% green</strong>: fonti rinnovabili certificate con Garanzie d&#39;Origine, attivazione 100% online.</li> <li> <strong>Prezzo bloccato 12 mesi</strong>: protezione contro oscillazioni del PUN per tutta la durata promozionale.</li>',
    "note_luce_b": '<li> <strong>Pacchetto assistenza incluso</strong>: copertura per piccoli guasti domestici (idraulico, elettricista, fabbro) inclusa nel canone mensile.</li> <li>&#9888;&#65039; <strong>Componente energia pi&ugrave; alta</strong>: 0,182 &#8364;/kWh contro 0,139 &#8364;/kWh di A2A Click, gap di circa 52 &#8364;/anno su profilo standard.</li> <li> <strong>Presidio Centro Italia</strong>: vantaggio operativo per chi vive in Toscana, Umbria, Marche o Abruzzo con rete commerciale consolidata.</li>',
    "h3_gas": "Offerte gas: A2A Energia o Estra per il gas",
    "gas_a_price": "59,00&#8364;",
    "gas_a_title": "A2A Click Gas",
    "gas_a_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "57,00&#8364;",
    "gas_b_title": "Estra Unica Fix Assicura Gas",
    "gas_b_sub": "Stima mensile &middot; 0,54 &#8364;/Smc fisso 12 mesi &middot; Canone 60 &#8364;/anno &middot; Pacchetto assistenza casa incluso &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Materia prima gas tra le pi&ugrave; basse del mercato</strong>: 0,49 &#8364;/Smc fisso 12 mesi, vantaggio strutturale per chi accende i termosifoni nei mesi invernali.</li> <li> <strong>Gestione unificata</strong>: stesso canone di A2A Click Luce, pratica contrattuale semplificata se si attivano entrambe le forniture.</li>',
    "note_gas_b": '<li> <strong>Canone gas contenuto</strong>: 60 &#8364;/anno (5 &#8364;/mese) pi&ugrave; basso dei competitor sulla parte fissa, utile su profili di consumo gas medio-basso.</li> <li> <strong>Pacchetto assistenza incluso</strong>: copertura per piccoli guasti gas (caldaia, piano cottura) integrata nel canone, differenziante rispetto alle tariffe standard.</li> <li>&#9888;&#65039; <strong>Materia prima gas superiore</strong>: 0,54 &#8364;/Smc contro 0,49 &#8364;/Smc di A2A Click, gap che pesa su profili di consumo elevato.</li>',
    "h3_reviews": "A2A Energia ed Estra: recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["a2a"],
    "reviews_b": REVIEWS["estra"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>A2A Click risulta pi&ugrave; conveniente di Estra Unica Fix Assicura su entrambe le componenti</strong>, con un gap sensibile sulla luce (circa 9 &#8364;/mese) e pi&ugrave; contenuto sul gas. Il punto &egrave; che Estra non gioca solo sul prezzo: l&#39;offerta Unica Fix Assicura include un pacchetto di assistenza casa (idraulico, elettricista, fabbro, caldaia) che rappresenta un servizio aggiuntivo non trascurabile. Il mio consiglio: A2A Click se il criterio prevalente &egrave; il risparmio in bolletta, Estra Unica Fix Assicura se valorizzi l&#39;assistenza inclusa e vivi nel Centro Italia con presidio commerciale consolidato.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box1_text": "<strong>A2A Click</strong> batte Estra Unica Fix su entrambe le componenti: materia prima luce 0,139 &#8364;/kWh e gas 0,49 &#8364;/Smc, difficili da battere sul mercato libero nazionale.",
    "expert_box2_title": "Se vuoi assistenza casa inclusa",
    "expert_box2_text": "<strong>Estra Unica Fix Assicura</strong> include copertura per piccoli guasti domestici (idraulico, elettricista, caldaia) nel canone: servizio aggiuntivo utile per famiglie con casa di propriet&agrave;.",
    "expert_box3_title": "Se vivi nel Centro Italia",
    "expert_box3_text": "<strong>Estra</strong> ha presidio storico in Toscana, Umbria, Marche e Abruzzo con rete commerciale consolidata: vantaggio operativo per assistenza e conoscenza del territorio.",
    "expert_box4_title": "Se consumi molto gas in inverno",
    "expert_box4_text": "<strong>A2A Click Gas</strong> a 0,49 &#8364;/Smc fisso 12 mesi: con il gas cos&igrave; basso abbatti direttamente l&#39;impatto pesante del riscaldamento invernale su un profilo standard.",
}

if len(sys.argv) > 1 and sys.argv[1] == "a2a-dolomiti-only":
    write_page(PAGE_A2A_DOLOMITI)
if len(sys.argv) > 1 and sys.argv[1] == "a2a-estra":
    write_page(PAGE_A2A_ESTRA)

# ==================== PAGE A2A O SORGENIA ====================
PAGE_A2A_SORGENIA = {
    "folder": "a2a-o-sorgenia",
    "name_a": "A2A Energia", "slug_a": "a2a",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "vals_a": [85, 62, 62, 68, 72],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio A2A o Sorgenia</strong>? In questa guida confrontiamo <strong>A2A Energia</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale &mdash; con dati ARERA e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "A2A o Sorgenia: il verdetto",
    "p_intro_1": "La differenza pi&ugrave; visibile &egrave; sul gas. <strong>A2A Click costa circa 30 &#8364;/mese in meno di Sorgenia Next Energy Smart</strong> ad $italy_mese_anno$, su profilo domestico standard. La materia prima A2A &egrave; 0,49 &#8364;/Smc, quella Sorgenia 0,80 &#8364;/Smc. Sulla luce il gap si stringe: circa 4 &#8364;/mese, sempre a favore di A2A. Entrambe usano fonti rinnovabili certificate e bloccano il prezzo per 12 mesi. Il trade-off vero non &egrave; il prezzo. A2A Energia ha radici pubbliche in Lombardia, partecipata dai Comuni di Milano e Brescia, con presidio multiutility sul territorio. Sorgenia &egrave; un operatore digital-first: gestione completamente online dal preventivo alla bolletta, attiva senza vincoli regionali.",
    "pro_a": '<li>&#9989; <strong>Gas a 0,49 &#8364;/Smc</strong> fisso 12 mesi: tra i prezzi pi&ugrave; competitivi del mercato libero ad $italy_mese_anno$, gap di 0,31 &#8364;/Smc sotto Sorgenia.</li> <li>&#9989; <strong>Multiutility quotata in Borsa</strong>: gruppo partecipato dai Comuni di Milano e Brescia, perimetro che copre energia, acqua e teleriscaldamento.</li> <li>&#9989; <strong>Luce da fonti rinnovabili certificate</strong> con Garanzie d&#39;Origine, prezzo bloccato 12 mesi, attivazione online senza costi aggiuntivi.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Presidio territoriale concentrato in Lombardia</strong>: rete commerciale meno capillare nel Centro-Sud rispetto ai brand nazionali.</li> <li>&#9888;&#65039; Alcuni utenti segnalano chiamate ripetute da call center esterni nei giorni successivi alla disdetta del contratto.</li> <li>&#9888;&#65039; <strong>Canone pieno fin dal primo mese</strong>: 114 &#8364;/anno senza sconto benvenuto sulla quota fissa, mentre Sorgenia parte da 120 &#8364;/anno con sconto online.</li>',
    "pro_b": '<li>&#9989; <strong>Dual fuel rinnovabile</strong>: Next Energy Smart certifica origine green sia su luce che su gas con Garanzie d&#39;Origine, prezzo bloccato 12 mesi su entrambe.</li> <li>&#9989; Operatore nato online: preventivo, attivazione, fatturazione e supporto avvengono in app senza passaggi cartacei.</li> <li>&#9989; <strong>Sconto benvenuto online</strong> sulla quota fissa, copertura nazionale uniforme senza vincoli regionali.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Gas a 0,80 &#8364;/Smc</strong>: gap di circa 30 &#8364;/mese su profilo domestico standard rispetto ad A2A Click, peso maggiore nei mesi invernali.</li> <li>&#9888;&#65039; <strong>Nessun punto fisico</strong>: assistenza solo online o telefonica, niente sportelli sul territorio.</li> <li>&#9888;&#65039; Alcuni utenti segnalano criticit&agrave; nei tempi di risposta su contenziosi specifici e nella gestione delle pratiche di subentro.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le offerte flagship di $italy_mese_anno$: A2A Click contro Sorgenia Next Energy Smart. Stime mensili editoriali, profilo domestico standard. Sulla luce il gap &egrave; contenuto, circa 4 &#8364;/mese. Sul gas si allarga a 30 &#8364;/mese a favore di A2A, grazie a una materia prima pi&ugrave; bassa. Le stime non sostituiscono un preventivo personalizzato. Usa i link qui sotto per verificare le condizioni aggiornate sul sito di ciascun fornitore.",
    "h3_luce": "Luce: A2A Click vs Sorgenia Next Energy Smart",
    "luce_a_price": "35,00&#8364;",
    "luce_a_title": "A2A Click Luce",
    "luce_a_sub": "Stima mensile &middot; 0,139 &#8364;/kWh monoraria fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Fonti rinnovabili certificate &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li>&#128176; <strong>Materia prima a 0,139 &#8364;/kWh</strong> fisso 12 mesi, gap di 0,02 &#8364;/kWh sotto Sorgenia.</li> <li>&#127793; Fonti rinnovabili con Garanzie d&#39;Origine, attivazione online.</li> <li> Protezione contro oscillazioni del PUN per tutta la durata promozionale.</li>',
    "note_luce_b": '<li>&#127793; Origine rinnovabile certificata, sconto benvenuto online sul canone.</li> <li> Gestione full digital dal preventivo alla fatturazione, copertura nazionale.</li> <li>&#9888;&#65039; <strong>Componente energia +0,02 &#8364;/kWh</strong> rispetto ad A2A Click: circa 24 &#8364;/anno in pi&ugrave; sulla bolletta luce.</li>',
    "h3_gas": "Gas: A2A Click vs Sorgenia Next Energy Smart",
    "gas_a_price": "59,00&#8364;",
    "gas_a_title": "A2A Click Gas",
    "gas_a_sub": "Stima mensile &middot; 0,49 &#8364;/Smc fisso 12 mesi &middot; Canone 114 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Materia prima gas tra le pi&ugrave; basse del mercato</strong>: 0,49 &#8364;/Smc fisso 12 mesi, vantaggio strutturale per chi accende i termosifoni nei mesi invernali.</li> <li> Stesso canone di A2A Click Luce (114 &#8364;/anno): contratto semplificato se attivi anche la luce.</li>',
    "note_gas_b": '<li>&#127793; Gas dual fuel con la componente luce da fonti rinnovabili certificate.</li> <li>&#9888;&#65039; <strong>Materia prima a 0,80 &#8364;/Smc</strong>: circa 30 &#8364;/mese in pi&ugrave; di A2A Click Gas su profilo domestico standard.</li> <li> Canone 120 &#8364;/anno e gestione digitale, ma la parte fissa non compensa il gap materia prima.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["a2a"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Per un profilo domestico standard, ad $italy_mese_anno$ <strong>A2A Click risulta pi&ugrave; conveniente di Sorgenia Next Energy Smart su entrambe le componenti</strong> secondo le stime mensili editoriali, con il gap pi&ugrave; ampio concentrato sul gas dove la materia prima A2A &egrave; significativamente pi&ugrave; bassa. Entrambe le offerte erogano energia certificata 100% green sulla luce e bloccano il prezzo per 12 mesi, quindi sul fattore sostenibilit&agrave; non c&#39;&egrave; vincitore. Il mio consiglio: scegli A2A Click se il criterio prevalente &egrave; il risparmio in bolletta e vivi in Lombardia o nel bacino A2A; scegli Sorgenia Next Energy Smart se valorizzi la gestione completamente digitale, l&#39;offerta dual fuel 100% green e l&#39;attivazione full online senza vincoli territoriali.",
    "expert_box1_title": "Se vuoi la bolletta pi&ugrave; leggera",
    "expert_box1_text": "<strong>A2A Click</strong> ha bolletta totale stimata pi&ugrave; leggera di Sorgenia Next Energy Smart su entrambe le componenti, con il gap pi&ugrave; ampio concentrato sul gas (~30 &#8364;/mese).",
    "expert_box2_title": "Se vuoi gestione full digital",
    "expert_box2_text": "<strong>Sorgenia</strong> &egrave; nata come operatore online: preventivo, attivazione, bollette e gestione contratto avvengono sul sito o in app senza passaggi cartacei.",
    "expert_box3_title": "Se consumi molto gas in inverno",
    "expert_box3_text": "<strong>A2A Click Gas</strong> a 0,49 &#8364;/Smc fisso 12 mesi: con il gas cos&igrave; basso abbatti direttamente l&#39;impatto pesante del riscaldamento invernale su un profilo standard.",
    "expert_box4_title": "Se vuoi dual fuel 100% green",
    "expert_box4_text": "<strong>Sorgenia Next Energy Smart</strong> eroga energia da fonti rinnovabili certificate sia su luce che su gas, con prezzo bloccato 12 mesi e gestione unificata in app.",
}

if len(sys.argv) > 1 and sys.argv[1] == "a2a-sorgenia":
    write_page(PAGE_A2A_SORGENIA)

# ==================== PAGE ESTRA O SORGENIA ====================
PAGE_ESTRA_SORGENIA = {
    "folder": "estra-o-sorgenia",
    "name_a": "Estra", "slug_a": "estra",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "focus_keyword": "estra o sorgenia",
    "h1": "Meglio Estra o Sorgenia? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
    "title_tag": "Meglio Estra o Sorgenia? Prezzi e offerte | papernest",
    "meta_description": "Meglio Estra o Sorgenia ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro, gestione digitale e recensioni reali.",
    "vals_a": [52, 68, 77, 85, 61],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio Estra o Sorgenia</strong>? Confrontiamo <strong>Estra</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo <strong>PUN</strong>, <strong>PSV</strong>, canoni, durata prezzo e gestione del contratto. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da YouTube, Reddit e Facebook.",
    "h2_main": "Estra o Sorgenia: il verdetto",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Estra conviene se cerchi presidio territoriale e offerte con assistenza casa inclusa</strong>. Unica Fix Assicura Luce blocca il prezzo per 12 mesi e abbina una polizza per piccoli imprevisti domestici. Sul gas, Estra Unica Flex segue il PSV con spread bloccato. Sorgenia risponde con Next Energy Smart, un percorso pi&ugrave; digitale e uniforme: prezzo fisso 12 mesi, bollette online, app e nessun deposito cauzionale con addebito automatico. La scelta dipende da cosa pesi di pi&ugrave;: presenza locale e servizi inclusi oppure gestione full digital.",
    "pro_a": '<li>&#9989; <strong>Presidio nel Centro Italia</strong>: Estra &egrave; radicata in Toscana, Umbria, Marche e Abruzzo, con store e sportelli fisici.</li> <li>&#9989; <strong>Assistenza casa inclusa</strong>: Unica Fix Assicura include una copertura per piccoli guasti domestici.</li> <li>&#9989; <strong>Catalogo ampio</strong>: offerte fisse, indicizzate e green, con canali online, telefono e sportello.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Copertura meno omogenea</strong> fuori dal bacino storico del Centro Italia.</li> <li>&#9888;&#65039; Le offerte indicizzate cambiano con PUN o PSV: il prezzo pu&ograve; oscillare mese per mese.</li> <li>&#9888;&#65039; L&rsquo;esperienza digitale &egrave; utile, ma meno centrale rispetto al posizionamento di Sorgenia.</li>',
    "pro_b": '<li>&#9989; <strong>Gestione full digital</strong>: preventivo, contratto, bollette e consumi passano da sito e app.</li> <li>&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine.</li> <li>&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell&rsquo;offerta.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Nessuno sportello fisico</strong>: l&rsquo;assistenza resta online o telefonica.</li> <li>&#9888;&#65039; La pagina pubblica rimanda spesso al preventivo per il prezzo finale personalizzato.</li> <li>&#9888;&#65039; Alcune recensioni citano criticit&agrave; su tempi di risposta e pratiche tecniche.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le card usano stime editoriali su 1.200 kWh e 800 Smc. Estra ha offerte con canoni e servizi diversi tra prezzo fisso e prezzo variabile. Sorgenia punta sulla semplicit&agrave; del prezzo fisso 12 mesi e su gestione digitale. Le stime servono per confrontare ordini di grandezza e non sostituiscono il preventivo personalizzato.",
    "h3_luce": "Luce: Estra Unica Fix Assicura vs Sorgenia Next Energy Smart",
    "luce_a_price": "36,00&#8364;",
    "luce_a_title": "Estra Unica Fix Assicura Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1595 &#8364;/kWh fisso 12 mesi &middot; Canone 60 &#8364;/anno &middot; Assistenza casa inclusa &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li>&#128176; <strong>Canone luce contenuto</strong>: 60 &#8364;/anno, pari a 5 &#8364;/mese, con prezzo bloccato 12 mesi.</li> <li>La polizza Assistenza Casa aggiunge valore se hai una casa di propriet&agrave;.</li> <li>Attivazione online, al telefono o in sportello, utile se vuoi un canale fisico.</li>',
    "note_luce_b": '<li>&#127793; Energia elettrica da fonti rinnovabili certificate con Garanzie d&rsquo;Origine.</li> <li>App e area clienti aiutano a seguire bollette, consumi e pratiche senza carta.</li> <li>&#9888;&#65039; Prima della firma, controlla il prezzo nel preventivo personalizzato.</li>',
    "h3_gas": "Gas: Estra Unica Flex vs Sorgenia Next Energy Smart",
    "gas_a_price": "70,00&#8364;",
    "gas_a_title": "Estra Unica Flex Gas",
    "gas_a_sub": "Stima mensile &middot; PSV + 0,12 &#8364;/Smc &middot; Canone 132 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li><strong>Prezzo indicizzato al PSV</strong>: segue il mercato e mantiene uno spread contrattuale bloccato.</li> <li>Pu&ograve; risultare pi&ugrave; leggero quando il PSV resta basso, soprattutto su consumi medi.</li> <li>&#9888;&#65039; Non &egrave; una tariffa fissa: valuta la tolleranza alle oscillazioni.</li>',
    "note_gas_b": '<li>Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.</li> <li>Gestione digitale coerente se vuoi luce e gas nello stesso flusso online.</li> <li>&#9888;&#65039; La stima gas pesa pi&ugrave; di Estra sul profilo domestico standard.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["estra"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Su un profilo domestico standard, <strong>Estra parte meglio se valorizzi canale fisico, presidio territoriale e servizi inclusi</strong>. La luce Unica Fix Assicura ha canone basso e polizza casa; il gas Unica Flex pu&ograve; essere competitivo, ma resta indicizzato. Sorgenia &egrave; pi&ugrave; lineare se vuoi una gestione digitale unica e prezzo fisso 12 mesi. Il mio consiglio: Estra se vivi nel Centro Italia o vuoi assistenza casa; Sorgenia se vuoi un percorso online semplice e senza sportelli.",
    "expert_box1_title": "Se vuoi sportelli fisici",
    "expert_box1_text": "<strong>Estra</strong> ha un presidio territoriale pi&ugrave; forte, soprattutto nel Centro Italia.",
    "expert_box2_title": "Se vuoi tutto online",
    "expert_box2_text": "<strong>Sorgenia</strong> concentra preventivo, firma, bollette e consumi in app e area clienti.",
    "expert_box3_title": "Se vuoi servizi inclusi",
    "expert_box3_text": "<strong>Estra Unica Fix Assicura</strong> include Assistenza Casa, un plus concreto se hai casa di propriet&agrave;.",
    "expert_box4_title": "Se vuoi prezzo stabile",
    "expert_box4_text": "<strong>Sorgenia Next Energy Smart</strong> blocca il prezzo per 12 mesi su luce e gas, mentre Estra sul gas lavora anche con formule indicizzate.",
}

# ==================== PAGE HERA O SORGENIA ====================
PAGE_HERA_SORGENIA = {
    "folder": "hera-o-sorgenia",
    "name_a": "Hera Comm", "slug_a": "hera",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "focus_keyword": "hera o sorgenia",
    "h1": "Meglio Hera o Sorgenia? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
    "title_tag": "Meglio Hera o Sorgenia? Prezzi e offerte | papernest",
    "meta_description": "Meglio Hera o Sorgenia ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro, gestione digitale e recensioni reali.",
    "vals_a": [74, 61, 54, 34, 68],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio Hera o Sorgenia</strong>? Confrontiamo <strong>Hera Comm</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo prezzi, canoni, soglie, gestione digitale e presenza territoriale. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Hera o Sorgenia: il verdetto",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Hera Hybrid Special &egrave; pi&ugrave; forte sul gas</strong>: la quota entro soglia a 0,499 &#8364;/Smc rende la stima pi&ugrave; leggera rispetto a Sorgenia Next Energy Smart. Sulla luce il confronto &egrave; pi&ugrave; vicino: Hera usa una formula ibrida con soglia fissa e prezzo variabile oltre soglia, mentre Sorgenia propone un percorso pi&ugrave; semplice e digitale a prezzo fisso 12 mesi. Hera conviene se vivi nei territori serviti dal gruppo e vuoi un interlocutore multiutility. Sorgenia &egrave; pi&ugrave; adatta se vuoi app, attivazione online e gestione senza sportelli.",
    "pro_a": '<li>&#9989; <strong>Gas competitivo</strong>: 0,499 &#8364;/Smc entro soglia, con durata 24 mesi.</li> <li>&#9989; <strong>Multiutility territoriale</strong>: energia, acqua, ambiente e teleriscaldamento nello stesso ecosistema.</li> <li>&#9989; Formula ibrida: quota a prezzo fisso e quota indicizzata oltre soglia.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone alto</strong>: commercializzazione intorno a 144 &#8364;/anno su luce e gas.</li> <li>&#9888;&#65039; La formula a soglie richiede pi&ugrave; attenzione rispetto a un prezzo fisso semplice.</li> <li>&#9888;&#65039; Presidio pi&ugrave; forte in Emilia-Romagna e aree limitrofe che nel resto d&rsquo;Italia.</li>',
    "pro_b": '<li>&#9989; <strong>Gestione full digital</strong>: attivazione, bollette e monitoraggio consumi da sito e app.</li> <li>&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine.</li> <li>&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell&rsquo;offerta.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Gas meno competitivo</strong> nella stima editoriale rispetto a Hera Hybrid Special.</li> <li>&#9888;&#65039; Nessuno sportello fisico: assistenza soprattutto digitale o telefonica.</li> <li>&#9888;&#65039; Prezzo finale da verificare nel preventivo personalizzato prima della firma.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le card confrontano Hera Hybrid Special e Sorgenia Next Energy Smart su un profilo domestico standard. Hera ha durata 24 mesi e una struttura ibrida; Sorgenia punta su prezzo fisso 12 mesi e semplicit&agrave; digitale. Per chi consuma molto gas, il vantaggio Hera diventa pi&ugrave; visibile. Per chi vuole una gestione tutta online, Sorgenia resta pi&ugrave; immediata.",
    "h3_luce": "Luce: Hera Hybrid Special vs Sorgenia Next Energy Smart",
    "luce_a_price": "45,00&#8364;",
    "luce_a_title": "Hera Hybrid Special Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1349 &#8364;/kWh entro soglia &middot; Canone 144 &#8364;/anno &middot; Durata 24 mesi &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li><strong>Prezzo entro soglia competitivo</strong>: 0,1349 &#8364;/kWh sulla quota coperta da prezzo fisso.</li> <li>Durata 24 mesi, pi&ugrave; lunga rispetto ai classici 12 mesi.</li> <li>&#9888;&#65039; Oltre soglia entra il prezzo variabile PUN con contributo sui consumi.</li>',
    "note_luce_b": '<li>&#127793; Energia elettrica da fonti rinnovabili certificate con Garanzie d&rsquo;Origine.</li> <li>Canone pi&ugrave; leggero di Hera e percorso digitale pi&ugrave; semplice.</li> <li>&#9888;&#65039; Prima della firma, verifica prezzo e sconti nel preventivo personalizzato.</li>',
    "h3_gas": "Gas: Hera Hybrid Special vs Sorgenia Next Energy Smart",
    "gas_a_price": "57,00&#8364;",
    "gas_a_title": "Hera Hybrid Special Gas",
    "gas_a_sub": "Stima mensile &middot; 0,499 &#8364;/Smc entro soglia &middot; Canone 144 &#8364;/anno &middot; Durata 24 mesi &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Gas a 0,499 &#8364;/Smc entro soglia</strong>: vantaggio netto su consumi medi e alti.</li> <li>Durata 24 mesi e bonus digitale per nuovi clienti secondo pagina ufficiale.</li> <li>&#9888;&#65039; Oltre soglia il prezzo segue il PSV con contributo sui consumi.</li>',
    "note_gas_b": '<li>Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.</li> <li>Gestione unificata luce e gas da app e area clienti.</li> <li>&#9888;&#65039; La stima gas &egrave; pi&ugrave; alta di Hera sul profilo da 800 Smc.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["hera"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Per un profilo domestico standard, <strong>Hera Hybrid Special &egrave; pi&ugrave; convincente sul gas</strong>, dove il prezzo entro soglia a 0,499 &#8364;/Smc pesa molto. Sorgenia recupera sulla semplicit&agrave;: prezzo fisso 12 mesi, app e attivazione online sono pi&ugrave; immediati da capire. Il mio consiglio: Hera se vivi nei territori del gruppo o consumi molto gas; Sorgenia se vuoi un fornitore digitale senza formule a soglie.",
    "expert_box1_title": "Se consumi molto gas",
    "expert_box1_text": "<strong>Hera Hybrid Special Gas</strong> ha una stima pi&ugrave; leggera grazie al prezzo entro soglia di 0,499 &#8364;/Smc.",
    "expert_box2_title": "Se vuoi semplicit&agrave;",
    "expert_box2_text": "<strong>Sorgenia</strong> &egrave; pi&ugrave; lineare: prezzo fisso 12 mesi e gestione digitale unica.",
    "expert_box3_title": "Se sei gi&agrave; cliente Hera",
    "expert_box3_text": "<strong>Hera Comm</strong> pu&ograve; semplificare la gestione se hai gi&agrave; altri servizi del gruppo.",
    "expert_box4_title": "Se vuoi tutto in app",
    "expert_box4_text": "<strong>Sorgenia</strong> resta pi&ugrave; coerente per chi preferisce evitare sportelli e carta.",
}

# ==================== PAGE IREN O SORGENIA ====================
PAGE_IREN_SORGENIA = {
    "folder": "iren-o-sorgenia",
    "name_a": "Iren", "slug_a": "iren",
    "name_b": "Sorgenia", "slug_b": "sorgenia",
    "focus_keyword": "iren o sorgenia",
    "h1": "Meglio Iren o Sorgenia? Confronto offerte, prezzi e recensioni $italy_mese_anno$",
    "title_tag": "Meglio Iren o Sorgenia? Prezzi e offerte | papernest",
    "meta_description": "Meglio Iren o Sorgenia ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi, pro e contro, gestione digitale e recensioni reali.",
    "vals_a": [70, 61, 70, 68, 75],
    "vals_b": [88, 73, 15, 17, 85],
    "intro": "<strong>Meglio Iren o Sorgenia</strong>? Confrontiamo <strong>Iren</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Guardiamo prezzo bloccato, canoni, servizi inclusi, app e presenza territoriale. Il confronto usa dati pubblici ARERA, pagine ufficiali e opinioni reali da YouTube, Reddit e X.",
    "h2_main": "Iren o Sorgenia: il verdetto",
    "p_intro_1": "Ad $italy_mese_anno$, <strong>Iren conviene se vuoi stabilit&agrave; lunga e servizi inclusi nel canone</strong>. Revolution Salute Luce blocca il prezzo fino al 31/05/2028 e include assistenza sanitaria. Revolution Spese Protette Gas blocca il prezzo gas fino alla stessa data e aggiunge una copertura per imprevisti sulle utenze. Sorgenia Next Energy Smart &egrave; pi&ugrave; semplice: prezzo fisso 12 mesi, energia luce rinnovabile, app e gestione tutta digitale. Iren ha pi&ugrave; struttura territoriale; Sorgenia ha pi&ugrave; immediatezza digitale.",
    "pro_a": '<li>&#9989; <strong>Prezzo bloccato fino al 31/05/2028</strong> su Revolution luce e gas.</li> <li>&#9989; <strong>Servizi inclusi</strong>: assistenza sanitaria sulla luce e protezione spese sul gas.</li> <li>&#9989; <strong>Presidio storico nel Nord Italia</strong>, con sportelli e radicamento multiutility.</li>',
    "con_a": '<li>&#9888;&#65039; <strong>Canone alto</strong>: la quota mensile pesa sulla stima per profili di consumo bassi.</li> <li>&#9888;&#65039; Copertura fisica pi&ugrave; concentrata nei bacini storici del Nord.</li> <li>&#9888;&#65039; Alcune recensioni segnalano tempi di risposta non sempre rapidi su pratiche complesse.</li>',
    "pro_b": '<li>&#9989; <strong>Gestione full digital</strong>: preventivo, contratto, bollette e consumi passano da sito e app.</li> <li>&#9989; <strong>Energia luce 100% rinnovabile</strong> certificata con Garanzie d&rsquo;Origine.</li> <li>&#9989; Nessun costo di cauzione o attivazione indicato nella pagina ufficiale dell&rsquo;offerta.</li>',
    "con_b": '<li>&#9888;&#65039; <strong>Blocco pi&ugrave; corto</strong>: 12 mesi, contro l&rsquo;orizzonte fino al $italy_mese_anno$ di Iren.</li> <li>&#9888;&#65039; Nessuno sportello fisico: assistenza soprattutto digitale o telefonica.</li> <li>&#9888;&#65039; Prezzo finale da verificare nel preventivo personalizzato prima della firma.</li>',
    "h2_offerte": "Le offerte luce e gas a confronto",
    "p_offerte_1": "Le card confrontano Iren Revolution e Sorgenia Next Energy Smart su un profilo domestico standard. Iren ha canoni pi&ugrave; alti, ma blocco prezzo lungo e servizi inclusi. Sorgenia &egrave; pi&ugrave; essenziale e digitale, con prezzo fisso 12 mesi e una struttura commerciale pi&ugrave; semplice da leggere. Il confronto va letto insieme al tuo orizzonte temporale: 12 mesi oppure stabilit&agrave; fino al $italy_mese_anno$.",
    "h3_luce": "Luce: Iren Revolution Salute vs Sorgenia Next Energy Smart",
    "luce_a_price": "45,00&#8364;",
    "luce_a_title": "Iren Revolution Salute Luce",
    "luce_a_sub": "Stima mensile &middot; 0,1621 &#8364;/kWh fisso fino al 31/05/2028 &middot; Canone 165 &#8364;/anno &middot; Polizza sanitaria inclusa &middot; Profilo 1.200 kWh/anno",
    "luce_b_price": "39,00&#8364;",
    "luce_b_title": "Sorgenia Next Energy Smart Luce",
    "luce_b_sub": "Stima mensile &middot; 0,159 &#8364;/kWh fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Garanzie d&#39;Origine &middot; Profilo 1.200 kWh/anno",
    "note_luce_a": '<li><strong>Blocco lungo</strong>: prezzo kWh invariato fino al 31/05/2028, utile se vuoi programmare.</li> <li>Assistenza sanitaria inclusa nel canone, con teleconsulti e rete convenzionata.</li> <li>&#9888;&#65039; Canone pi&ugrave; alto di Sorgenia sulla stima luce.</li>',
    "note_luce_b": '<li>&#127793; Energia elettrica da fonti rinnovabili certificate con Garanzie d&rsquo;Origine.</li> <li>Canone pi&ugrave; leggero e gestione digitale pi&ugrave; snella.</li> <li>&#9888;&#65039; Blocco prezzo di 12 mesi, pi&ugrave; corto rispetto a Iren Revolution.</li>',
    "h3_gas": "Gas: Iren Revolution Spese Protette vs Sorgenia Next Energy Smart",
    "gas_a_price": "77,00&#8364;",
    "gas_a_title": "Iren Revolution Spese Protette Gas",
    "gas_a_sub": "Stima mensile &middot; 0,626 &#8364;/Smc fisso fino al 31/05/2028 &middot; Canone 162 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "gas_b_price": "89,00&#8364;",
    "gas_b_title": "Sorgenia Next Energy Smart Gas",
    "gas_b_sub": "Stima mensile &middot; 0,80 &#8364;/Smc fisso 12 mesi &middot; Canone 120 &#8364;/anno &middot; Profilo 800 Smc/anno",
    "note_gas_a": '<li>&#128176; <strong>Gas a 0,626 &#8364;/Smc</strong> con blocco fino al 31/05/2028.</li> <li>La polizza protezione spese pu&ograve; essere utile se vuoi copertura su imprevisti domestici.</li> <li>&#9888;&#65039; Il canone resta alto rispetto alle offerte digitali pure.</li>',
    "note_gas_b": '<li>Prezzo fisso per 12 mesi, con pagamento automatico e bollette digitali.</li> <li>Gestione unificata luce e gas da app e area clienti.</li> <li>&#9888;&#65039; La stima gas &egrave; pi&ugrave; alta di Iren sul profilo da 800 Smc.</li>',
    "h3_reviews": "Recensioni e opinioni reali dei clienti",
    "reviews_a": REVIEWS["iren"],
    "reviews_b": REVIEWS["sorgenia"],
    "expert_p": "Per un profilo domestico standard, <strong>Iren &egrave; pi&ugrave; adatta a chi vuole bloccare il prezzo a lungo</strong> e apprezza servizi inclusi nel canone. Sorgenia &egrave; pi&ugrave; adatta a chi vuole un contratto digitale semplice, senza sportelli e con prezzo fisso 12 mesi. Il mio consiglio: Iren se vivi nei suoi bacini storici o vuoi stabilit&agrave; fino al $italy_mese_anno$; Sorgenia se vuoi onboarding veloce, app e gestione online senza complessit&agrave;.",
    "expert_box1_title": "Se vuoi stabilit&agrave; lunga",
    "expert_box1_text": "<strong>Iren Revolution</strong> blocca luce e gas fino al 31/05/2028.",
    "expert_box2_title": "Se vuoi tutto online",
    "expert_box2_text": "<strong>Sorgenia</strong> &egrave; pi&ugrave; semplice per preventivo, attivazione e gestione in app.",
    "expert_box3_title": "Se vuoi servizi inclusi",
    "expert_box3_text": "<strong>Iren</strong> abbina assistenza sanitaria e protezione spese alle offerte Revolution.",
    "expert_box4_title": "Se vuoi canone pi&ugrave; leggero",
    "expert_box4_text": "<strong>Sorgenia</strong> pesa meno sulla quota fissa, soprattutto sulla luce.",
}

if len(sys.argv) > 1 and sys.argv[1] == "estra-sorgenia":
    write_page(PAGE_ESTRA_SORGENIA)
if len(sys.argv) > 1 and sys.argv[1] == "hera-sorgenia":
    write_page(PAGE_HERA_SORGENIA)
if len(sys.argv) > 1 and sys.argv[1] == "iren-sorgenia":
    write_page(PAGE_IREN_SORGENIA)
