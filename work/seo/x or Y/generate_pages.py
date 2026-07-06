#!/usr/bin/env python3
"""Generate X-or-Y pages: INTRO + TESTO + WP_METADATA for 7 comparisons."""

import json, os, math

BASE = os.path.dirname(os.path.abspath(__file__))
with open(f"{BASE}/skills/xy-review-carousel/data/reviews.json") as f:
    REVIEWS = json.load(f)

# --- Supplier data ---
SUPPLIERS = {
    "dolomiti": {
        "name": "Dolomiti Energia",
        "slug": "dolomiti-energia",
        "radar": [65, 76, 77, 68, 80],
        "luce": {"nome": "Dolomiti Digital Luce", "prezzo_kwh": 0.16, "canone": 120, "durata": "12 mesi", "badge": "Energia 100% idroelettrica"},
        "gas": {"nome": "Dolomiti Digital Gas", "prezzo_smc": 0.435, "canone": 144, "durata": "12 mesi", "badge": "Gas compensato CO₂"},
    },
    "estra": {
        "name": "Estra Energie",
        "slug": "estra",
        "radar": [52, 68, 77, 85, 61],
        "luce": {"nome": "Estra Unica Flex Luce", "prezzo_kwh": 0.182, "canone": 132, "durata": "12 mesi", "badge": "Pacchetto assistenza casa incluso"},
        "gas": {"nome": "Estra Unica Flex Gas", "prezzo_smc": 0.54, "canone": 60, "durata": "12 mesi", "badge": "Pacchetto assistenza casa incluso"},
    },
    "hera": {
        "name": "Hera Comm",
        "slug": "hera",
        "radar": [74, 61, 54, 34, 68],
        "luce": {"nome": "Hera PiùControllo Special Flat", "prezzo_kwh": 0.1349, "canone": 144, "durata": "24 mesi", "badge": ""},
        "gas": {"nome": "Hera PiùControllo Special Flat Gas", "prezzo_smc": 0.499, "canone": 144, "durata": "24 mesi", "badge": ""},
    },
    "iren": {
        "name": "Iren Luce Gas",
        "slug": "iren",
        "radar": [70, 61, 70, 68, 75],
        "luce": {"nome": "Iren Web Self Luce", "prezzo_kwh": 0.1621, "canone": 165, "durata": "fino al 31/05/2028", "badge": "Polizza sanitaria inclusa"},
        "gas": {"nome": "Iren Web Self Gas", "prezzo_smc": 0.626, "canone": 162, "durata": "fino al 31/05/2028", "badge": "Polizza protezione spese inclusa"},
    },
    "sorgenia": {
        "name": "Sorgenia",
        "slug": "sorgenia",
        "radar": [88, 73, 15, 17, 85],
        "luce": {"nome": "Sorgenia Next Energy Smart", "prezzo_kwh": 0.130, "canone": 120, "durata": "12 mesi", "badge": "Energia 100% green · 160€ sconto benvenuto"},
        "gas": {"nome": "Sorgenia Next Energy Smart Gas", "prezzo_smc": 0.59, "canone": 120, "durata": "12 mesi", "badge": "160€ sconto benvenuto frazionato"},
    },
    "edison": {
        "name": "Edison Energia",
        "slug": "edison",
        "radar": [82, 64, 77, 85, 81],
        "luce": {"nome": "Edison WEB Luce", "prezzo_kwh": 0.168, "canone": 80, "durata": "12 mesi", "badge": ""},
        "gas": {"nome": "Edison WEB Gas", "prezzo_smc": 0.670, "canone": 80, "durata": "12 mesi", "badge": ""},
    },
}

# --- Utility ---
def stima_luce(p_kwh, canone):
    return round((p_kwh * 1200 + canone) * 1.5 / 12)

def stima_gas(p_smc, canone):
    return round((p_smc * 800 + canone) * 1.4 / 12)

# --- Radar SVG ---
def radar_svg(vals, color, gradient_id, aria_label):
    """Generate SVG radar chart with 5 values (0-100 scale)."""
    cx, cy = 200, 200
    R_max = 160  # max radius for value=100
    angles_deg = [-90, -18, 54, 126, 198]  # top, top-right, bottom-right, bottom-left, leftish

    def point(val, angle_deg):
        r = (val / 100) * R_max
        ang = math.radians(angle_deg)
        px = cx + r * math.cos(ang)
        py = cy + r * math.sin(ang)
        return (round(px, 2), round(py, 2))

    pts = [point(vals[i], angles_deg[i]) for i in range(5)]

    # Grid pentagons
    grid_polys = []
    for level in range(1, 6):
        r_lvl = R_max * level / 5
        gp = []
        for a in angles_deg:
            ang = math.radians(a)
            gp.append(f"{cx + r_lvl*math.cos(ang):.2f},{cy + r_lvl*math.sin(ang):.2f}")
        opacity = 0.10 + level * 0.05
        grid_polys.append(f'<polygon points="{" ".join(gp)}" stroke-width="{0.5 + level*0.1}" opacity="{opacity:.2f}"/>')

    # Axis lines
    axis_lines = []
    for a in angles_deg:
        ang = math.radians(a)
        x2 = cx + R_max * math.cos(ang)
        y2 = cy + R_max * math.sin(ang)
        axis_lines.append(f'<line x1="{cx}" y1="{cy}" x2="{x2:.2f}" y2="{y2:.2f}"/>')

    poly_pts_str = " ".join(f"{p[0]},{p[1]}" for p in pts)
    circles = "\n".join(f'<circle cx="{p[0]}" cy="{p[1]}" r="4.8"/>' for p in pts)

    # Numerini offset (push outward slightly)
    offset = 12
    num_texts = []
    for i, p in enumerate(pts):
        ang = math.radians(angles_deg[i])
        nx = p[0] + offset * math.cos(ang)
        ny = p[1] + offset * math.sin(ang)
        anchor = "middle" if i == 0 else ("start" if i in [1, 2] else "end")
        num_texts.append(f'<text x="{nx:.1f}" y="{ny:.1f}" text-anchor="{anchor}">{vals[i]}</text>')

    # Labels
    label_data = [
        ("NOTORIETÀ", "BRAND", cx, -10, "middle"),
        ("SERVIZIO", "CLIENTI", cx + 176, -51, "start"),
        ("PROFONDITÀ", "OFFERTE LUCE", cx + 104, 148, "start"),
        ("PROFONDITÀ", "OFFERTE GAS", cx - 104, 148, "end"),
        ("RANKING", "FORNITORE", cx - 176, -51, "end"),
    ]
    label_texts = []
    for l1, l2, lx, ly, anchor in label_data:
        label_texts.append(f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="12">{l1}</text>')
        label_texts.append(f'<text x="{lx}" y="{ly+15}" text-anchor="{anchor}" font-size="12">{l2}</text>')

    fill_color = color.replace("#5A52FF", "#5A52FF").replace("#00c5af", "#00c5af")
    text_color = color

    return f'''<svg viewBox="-60 -30 520 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{aria_label}">
<defs>
<linearGradient id="{gradient_id}" x1="0%" y1="0%" x2="100%" y2="100%">
<stop offset="0%" stop-color="{color}" stop-opacity=".30"/>
<stop offset="100%" stop-color="{color}" stop-opacity=".10"/>
</linearGradient>
</defs>
<g fill="none" stroke="#000" stroke-linejoin="round">
{" ".join(grid_polys)}
</g>
<g stroke="#000" stroke-width="1.2" opacity=".30">
{" ".join(axis_lines)}
</g>
<polygon points="{poly_pts_str}" fill="url(#{gradient_id})" stroke="{color}" stroke-width="2.8" stroke-linejoin="round"/>
<g fill="{color}">
{circles}
</g>
<g font-family="Inter, sans-serif" font-size="12" font-weight="700" fill="{text_color}">
{" ".join(num_texts)}
</g>
<g font-family="Inter, sans-serif" fill="#212431" font-weight="700">
{" ".join(label_texts)}
</g>
</svg>'''

# --- Review carousel HTML ---
def review_slides(supplier_key):
    """Generate carousel slides for a supplier from reviews.json."""
    revs = REVIEWS.get(supplier_key, [])
    if not revs:
        return '<div class="ppn-review-slide ppn-review-slide--active"><p class="ppn-review-text">Nessuna recensione disponibile.</p></div>', len(revs)

    source_icons = {
        "youtube": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12z"/></svg> YouTube',
        "reddit": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 0C5.373 0 0 4.373 0 9.757c0 3.39 2.006 6.4 5.088 8.243-.055.672-.42 2.428-1.658 3.662 0 0 2.59-.424 4.588-1.913A13.2 13.2 0 0 0 12 20.514c6.627 0 12-4.373 12-9.757S18.627 0 12 0zm5.293 11.293a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm-6.586 4a5.2 5.2 0 0 0 6.586 0 .5.5 0 1 1 .632.775 6.2 6.2 0 0 1-7.85 0 .5.5 0 0 1 .632-.775zm-4-4a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/></svg> Reddit',
        "facebook": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg> Facebook',
        "x": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg> X',
    }
    source_name = {"youtube": "YouTube", "reddit": "Reddit", "facebook": "Facebook", "x": "X"}

    slides = []
    for i, r in enumerate(revs):
        active = ' ppn-review-slide--active' if i == 0 else ''
        source_html = source_icons.get(r["source"], r["source"])
        src_class = r["source"]
        has_long = len(r.get("text_full", "")) > len(r.get("text", ""))
        expand = ""
        if has_long:
            expand = f'''<details class="ppn-review-expand">
<summary>Leggi tutto</summary>
<p class="ppn-review-text--full">&ldquo;{r["text_full"].replace(chr(39), "&rsquo;")}&rdquo;</p>
</details>'''
        slides.append(f'''<div class="ppn-review-slide{active}">
<div class="ppn-review-source ppn-review-source--{src_class}">{source_html}</div>
<p class="ppn-review-text">&ldquo;{r["text"]}&rdquo;</p>
{expand}
<div class="ppn-review-author">&mdash; {r["author"]}</div>
<a class="ppn-review-link" href="{r["source_url"]}" target="_blank" rel="noopener noreferrer">Scopri di pi&ugrave;</a>
</div>''')

    return "\n".join(slides), len(revs)

# --- CTA Block ---
def cta_block(sup_a_name, sup_b_name, call_open=True):
    if call_open:
        return """<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>"""
    return """<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>"""

# --- CSS (shared) ---
INTRO_CSS = """<style> .ppn-radar-compare { margin: 18px 0 26px; font-family: 'Inter', sans-serif; color: #212431; } .ppn-radar-compare__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; } .ppn-radar-compare__card { background: #fff; border: 1px solid #ececff; border-radius: 12px; box-shadow: 0 8px 24px rgba(33, 36, 49, 0.08); padding: 22px 16px 16px; position: relative; overflow: hidden; } .ppn-radar-compare__card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 4px; border-radius: 12px 12px 0 0; } .ppn-radar-compare__card--enel::before { background: #5a52ff; } .ppn-radar-compare__card--eni::before { background: #43c9b9; } .ppn-radar-compare__name { text-align: center; font-size: 46px; line-height: 1.2; font-weight: 800; margin: 4px 0 8px; letter-spacing: -0.02em; } .ppn-radar-compare__name--enel { color: #5a52ff; } .ppn-radar-compare__name--eni { color: #43c9b9; } .ppn-radar-compare__svg { width: 100%; max-width: 420px; margin: 0 auto; } .ppn-radar-compare__svg svg { width: 100%; height: auto; display: block; } .ppn-methodology { margin-top: 16px; margin-bottom: 24px; font-family: 'Inter', sans-serif; } .ppn-methodology__accordion { border: 1px solid #dfe4ff; border-radius: 12px; background: linear-gradient(180deg, #f8f7ff 0%, #ffffff 100%); box-shadow: 0 8px 22px rgba(33, 36, 49, 0.07); overflow: hidden; } .ppn-methodology__accordion summary { list-style: none; cursor: pointer; display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 16px; font-size: 15px; font-weight: 800; color: #1f2440; background: linear-gradient(90deg, #eeecff 0%, #eafaf6 100%); border-bottom: 1px solid #e9ecff; } .ppn-methodology__accordion summary::-webkit-details-marker { display: none; } .ppn-methodology__accordion summary::after { content: "▾"; font-size: 16px; color: #5a52ff; transition: transform .2s ease; } .ppn-methodology__accordion[open] summary::after { transform: rotate(180deg); } .ppn-methodology__content { padding: 14px 16px 16px; animation: ppnFadeIn .22s ease; } .ppn-methodology__legal { margin: 0 0 12px; font-size: 13px; line-height: 1.55; color: #5e6487; background: #f7f9ff; border: 1px solid #e7ebff; border-radius: 10px; padding: 10px 11px; } .ppn-methodology__grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; } .ppn-methodology__item { border: 1px solid #e8ebff; border-radius: 10px; padding: 10px 11px; background: #fff; } .ppn-methodology__item h4 { margin: 0 0 6px; font-size: 13px; line-height: 1.3; color: #23284a; font-weight: 800; } .ppn-methodology__item p { margin: 0; font-size: 13px; line-height: 1.5; color: #4e5475; } @keyframes ppnFadeIn { from { opacity: 0; transform: translateY(-2px); } to { opacity: 1; transform: translateY(0); } } @media (max-width: 768px) { .ppn-radar-compare__grid { grid-template-columns: 1fr !important; gap: 12px; } .ppn-radar-compare__card { padding: 14px 8px 10px; } .ppn-radar-compare__name { font-size: 28px; } .ppn-methodology__grid { grid-template-columns: 1fr; } } </style>"""

TESTO_CSS = """<style> .ppn-body-content h2 { font-size: 26px; line-height: 1.25; color: #1f2440; margin: 40px 0 14px; font-weight: 800; letter-spacing: -0.02em; } .ppn-body-content h3 { font-size: 20px; line-height: 1.3; color: #2a2f50; margin: 26px 0 12px; font-weight: 700; }
.ppn-body-content p { font-size: 16px; line-height: 1.7; margin: 0 0 14px; }
.ppn-table-wrap { overflow-x: auto; border-radius: 14px; -webkit-overflow-scrolling: touch; margin-bottom: 26px; }
.ppn-pros-cons-table { width: 100%; border-collapse: separate; border-spacing: 0; background: #fff; border: 1px solid #dfe3ff; border-radius: 14px; overflow: hidden; box-shadow: 0 10px 28px rgba(27, 33, 68, 0.08); min-width: 760px; }
.ppn-pros-cons-table thead th { background: linear-gradient(90deg, #5a52ff 0%, #6e66ff 100%); color: #fff; text-align: left; font-size: 15px; font-weight: 700; padding: 14px 16px; vertical-align: top; }
.ppn-pros-cons-table td { border-top: 1px solid #edf0ff; padding: 16px; vertical-align: top; font-size: 15px; line-height: 1.55; background: #fff; }
.ppn-pros-cons-table td:first-child { background: #f6f5ff; border-right: 1px solid #e7e5ff; width: 190px; }
.ppn-pros-cons-table td:nth-child(2) { background: #f4f9ff; }
.ppn-pros-cons-table td:nth-child(3) { background: #fff6f7; }
.ppn-pros-cons-table tbody tr:hover td { background-image: linear-gradient(0deg, rgba(90, 82, 255, .03), rgba(90, 82, 255, .03)); }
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
.expert-title { font-size: 18px; font-weight: 800; color: #1f2440; line-height: 1.25; }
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
@media (max-width: 768px) { .ppn-body-content h2 { font-size: 23px; } .ppn-body-content h3 { font-size: 19px; } .ppn-deals-row, .ppn-offer-notes-grid, .expert-grid { grid-template-columns: 1fr; } .ppn-table-wrap { overflow-x: visible; border: 0; box-shadow: none; } .ppn-pros-cons-table { display: block; min-width: 0 !important; width: 100%; background: transparent; } .ppn-pros-cons-table thead { display: none; } .ppn-pros-cons-table tbody, .ppn-pros-cons-table tr, .ppn-pros-cons-table td { display: block; width: 100% !important; box-sizing: border-box; } .ppn-pros-cons-table tr { margin-bottom: 14px; border: 1px solid #e5e7f2; border-radius: 8px; overflow: hidden; background: #fff; box-shadow: 0 10px 24px rgba(32,36,58,.08); } .ppn-pros-cons-table td { border-top: 1px solid #edf0ff; border-right: 0 !important; padding: 14px; } .ppn-pros-cons-table td:first-child { border-top: 0; background: #f4f5fb; } .ppn-pros-cons-table td:nth-child(2)::before, .ppn-pros-cons-table td:nth-child(3)::before { display: block; margin-bottom: 8px; font-size: 12px; font-weight: 800; letter-spacing: .04em; text-transform: uppercase; color: #666f89; } .ppn-pros-cons-table td:nth-child(2)::before { content: "Pro"; } .ppn-pros-cons-table td:nth-child(3)::before { content: "Contro"; } .expert-title { font-size: 16px; } .review-card { margin-bottom: 28px; } }
.ppn-reviews-carousel-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 18px; margin-bottom: 24px; justify-items: center; }
.ppn-review-carousel { display: flex; align-items: center; gap: 12px; }
.ppn-review-arrow { width: 32px; height: 32px; min-width: 32px; border: none; border-radius: 8px; background: #5a52ff; color: #fff; cursor: pointer; font-size: 14px; display: inline-flex; align-items: center; justify-content: center; transition: background 0.2s ease; padding: 0; line-height: 1; }
.ppn-review-arrow:hover { background: #3e38b2; }
.ppn-review-box { flex: 1; min-width: 0; max-width: 320px; min-height: 280px; background: #fff; border: 1px solid #e7eaff; border-radius: 12px; box-shadow: 0 8px 24px rgba(27, 33, 68, 0.06); padding: 16px; position: relative; display: flex; flex-direction: column; }
.ppn-review-box__title { font-family: 'Inter', sans-serif; font-size: 17px; font-weight: 800; color: #1f2440; margin: 0 0 14px; line-height: 1.3; }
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

CAROUSEL_JS = """<script>
setTimeout(function(){try{
  document.querySelectorAll('.ppn-review-carousel').forEach(function(wrap){
    var box = wrap.querySelector('.ppn-review-box');
    if(!box) return;
    var slides = box.querySelectorAll('.ppn-review-slide');
    var counter = box.querySelector('.ppn-review-current');
    var total = box.querySelector('.ppn-review-total');
    var idx = 0;
    if(!slides.length) return;
    slides[0].classList.add('ppn-review-slide--active');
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
</script>"""

# --- Page data ---
PAGES = [
    {
        "folder": "dolomiti-o-estra",
        "a_key": "dolomiti", "b_key": "estra",
        "focus_kw": "meglio dolomiti o estra",
        "intro_text": "<strong>Meglio Dolomiti o Estra</strong>? In questa guida confrontiamo <strong>Dolomiti Energia</strong> ed <strong>Estra Energie</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "dolomiti-o-hera",
        "a_key": "dolomiti", "b_key": "hera",
        "focus_kw": "meglio dolomiti o hera",
        "intro_text": "<strong>Meglio Dolomiti o Hera</strong>? In questa guida confrontiamo <strong>Dolomiti Energia</strong> e <strong>Hera Comm</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "dolomiti-o-iren",
        "a_key": "dolomiti", "b_key": "iren",
        "focus_kw": "meglio dolomiti o iren",
        "intro_text": "<strong>Meglio Dolomiti o Iren</strong>? In questa guida confrontiamo <strong>Dolomiti Energia</strong> e <strong>Iren Luce Gas</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "dolomiti-o-sorgenia",
        "a_key": "dolomiti", "b_key": "sorgenia",
        "focus_kw": "meglio dolomiti o sorgenia",
        "intro_text": "<strong>Meglio Dolomiti o Sorgenia</strong>? In questa guida confrontiamo <strong>Dolomiti Energia</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "edison-o-estra",
        "a_key": "edison", "b_key": "estra",
        "focus_kw": "meglio edison o estra",
        "intro_text": "<strong>Meglio Edison o Estra</strong>? In questa guida confrontiamo <strong>Edison Energia</strong> ed <strong>Estra Energie</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "edison-o-hera",
        "a_key": "edison", "b_key": "hera",
        "focus_kw": "meglio edison o hera",
        "intro_text": "<strong>Meglio Edison o Hera</strong>? In questa guida confrontiamo <strong>Edison Energia</strong> e <strong>Hera Comm</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
    {
        "folder": "edison-o-sorgenia",
        "a_key": "edison", "b_key": "sorgenia",
        "focus_kw": "meglio edison o sorgenia",
        "intro_text": "<strong>Meglio Edison o Sorgenia</strong>? In questa guida confrontiamo <strong>Edison Energia</strong> e <strong>Sorgenia</strong> su <strong>offerte luce e gas</strong>, <strong>prezzi reali</strong>, <strong>servizio clienti</strong> e <strong>recensioni</strong> verificate ad $italy_mese_anno$. Analizziamo cosa conviene davvero nel <strong>mercato libero</strong> guardando <strong>PUN</strong>, <strong>PSV</strong>, <strong>spread</strong>, <strong>costi fissi</strong> e gestione contrattuale — con dati ARERA e opinioni da YouTube, Reddit e Facebook.",
    },
]

# --- Method accordion (shared) ---
METHODOLOGY = """<div class="ppn-methodology">
<details class="ppn-methodology__accordion">
<summary>📊 Metodologia dei valori</summary>
<div class="ppn-methodology__content">
<p class="ppn-methodology__legal">I valori mostrati hanno finalità informativa/editoriale, sono costruiti su fonti pubbliche e indicatori comparativi e possono variare nel tempo in base agli aggiornamenti delle fonti stesse. Il processo di scoring utilizzato &egrave; proprietario e multifattoriale: combina segnali quantitativi, verifica la coerenza tra fonti e normalizza i risultati su scala comparabile.</p>
<p class="ppn-methodology__legal">Le stime di prezzo nelle card offerta sono elaborate su un profilo tipo di consumo domestico e su simulazioni editoriali basate su informazioni pubbliche, incluse le rilevazioni del Portale Offerte ARERA alla data di analisi. Il calcolo considera componente energia, quota fissa e principali parametri contrattuali disponibili, con finalit&agrave; di confronto e non di preventivo personalizzato.</p>
<div class="ppn-methodology__grid">
<article class="ppn-methodology__item"><h4>Offerte luce e gas</h4><p>La profondità offerte luce e gas sono calcolate separatamente partendo dal numero di offerte <strong>destinate a clienti domestici</strong> rilevate negli open data del <a href="https://www.ilportaleofferte.it/portaleOfferte/it/open-data.page">Portale Offerte ARERA</a>. I volumi vengono normalizzati su scala 0-100.</p></article>
<article class="ppn-methodology__item"><h4>Notorietà brand</h4><p>Derivata dal volume di recensioni Trustpilot e da indicatori quantitativi disponibili nei dataset pubblici ARERA. I segnali vengono aggregati con logica pesata.</p></article>
<article class="ppn-methodology__item"><h4>Servizio clienti</h4><p>Basato su stime editoriali e su risultati comparativi pubblici di Altroconsumo. La valutazione considera accessibilit&agrave; canali, chiarezza operativa e continuit&agrave; assistenza.</p></article>
<article class="ppn-methodology__item"><h4>Ranking fornitore</h4><p>Costruito sulla qualit&agrave; media delle recensioni Trustpilot e su analisi comparative Altroconsumo. L'indice integra performance reputazionale e indicatori di esperienza cliente.</p></article>
</div></div></details></div>"""

# --- BUILD ---
def deal_card(slug, price_eur, name, subtitle):
    return f'<ppn-deal rate="" price="{price_eur},00€" img-src="" title-main="{name}" subtitle="{subtitle}" cta-left-href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/offerte/" cta-left-color="secondary-reverse" cta-left-text="Scopri l&apos;offerta"></ppn-deal>'

def build_intro(a, b, intro_text):
    a_name = SUPPLIERS[a]["name"]
    b_name = SUPPLIERS[b]["name"]
    a_radar = SUPPLIERS[a]["radar"]
    b_radar = SUPPLIERS[b]["radar"]

    aria_a = f"Grafico radar {a_name}: NOTORIETÀ BRAND {a_radar[0]}%, SERVIZIO CLIENTI {a_radar[1]}%, PROFONDITÀ OFFERTE LUCE {a_radar[2]}%, PROFONDITÀ OFFERTE GAS {a_radar[3]}%, RANKING FORNITORE {a_radar[4]}%"
    aria_b = f"Grafico radar {b_name}: NOTORIETÀ BRAND {b_radar[0]}%, SERVIZIO CLIENTI {b_radar[1]}%, PROFONDITÀ OFFERTE LUCE {b_radar[2]}%, PROFONDITÀ OFFERTE GAS {b_radar[3]}%, RANKING FORNITORE {b_radar[4]}%"

    svg_a = radar_svg(a_radar, "#5A52FF", "enel-grad-a", aria_a)
    svg_b = radar_svg(b_radar, "#00c5af", "eni-grad-a", aria_b)

    cta_open = cta_block(a_name, b_name, True)
    cta_closed = cta_block(a_name, b_name, False)

    return f'''<ppn-intro>{intro_text}</ppn-intro>
{INTRO_CSS}
<div class="ppn-radar-compare">
<div class="ppn-radar-compare__grid">
<div class="ppn-radar-compare__card ppn-radar-compare__card--enel">
<h3 class="ppn-radar-compare__name ppn-radar-compare__name--enel">{a_name}</h3>
<div class="ppn-radar-compare__svg">{svg_a}</div>
</div>
<div class="ppn-radar-compare__card ppn-radar-compare__card--eni">
<h3 class="ppn-radar-compare__name ppn-radar-compare__name--eni">{b_name}</h3>
<div class="ppn-radar-compare__svg">{svg_b}</div>
</div>
</div>
</div>
{METHODOLOGY}
{cta_open}
{cta_closed}'''

def build_testo(a_key, b_key, a_name, b_name, a_slug, b_slug):
    a = SUPPLIERS[a_key]
    b = SUPPLIERS[b_key]

    # Stime
    luce_a = stima_luce(a["luce"]["prezzo_kwh"], a["luce"]["canone"])
    luce_b = stima_luce(b["luce"]["prezzo_kwh"], b["luce"]["canone"])
    gas_a = stima_gas(a["gas"]["prezzo_smc"], a["gas"]["canone"])
    gas_b = stima_gas(b["gas"]["prezzo_smc"], b["gas"]["canone"])

    # Badge
    badge_a_l = f' · {a["luce"]["badge"]}' if a["luce"]["badge"] else ''
    badge_b_l = f' · {b["luce"]["badge"]}' if b["luce"]["badge"] else ''
    badge_a_g = f' · {a["gas"]["badge"]}' if a["gas"]["badge"] else ''
    badge_b_g = f' · {b["gas"]["badge"]}' if b["gas"]["badge"] else ''

    # Cards
    sub_a_l = f'Stima mensile · {a["luce"]["prezzo_kwh"]} €/kWh fisso {a["luce"]["durata"]} · Canone {a["luce"]["canone"]} €/anno{badge_a_l} · Profilo 1.200 kWh/anno'
    sub_b_l = f'Stima mensile · {b["luce"]["prezzo_kwh"]} €/kWh fisso {b["luce"]["durata"]} · Canone {b["luce"]["canone"]} €/anno{badge_b_l} · Profilo 1.200 kWh/anno'
    sub_a_g = f'Stima mensile · {a["gas"]["prezzo_smc"]} €/Smc fisso {a["gas"]["durata"]} · Canone {a["gas"]["canone"]} €/anno{badge_a_g} · Profilo 800 Smc/anno'
    sub_b_g = f'Stima mensile · {b["gas"]["prezzo_smc"]} €/Smc fisso {b["gas"]["durata"]} · Canone {b["gas"]["canone"]} €/anno{badge_b_g} · Profilo 800 Smc/anno'

    card_a_l = deal_card(a_slug, luce_a, a["luce"]["nome"], sub_a_l)
    card_b_l = deal_card(b_slug, luce_b, b["luce"]["nome"], sub_b_l)
    card_a_g = deal_card(a_slug, gas_a, a["gas"]["nome"], sub_a_g)
    card_b_g = deal_card(b_slug, gas_b, b["gas"]["nome"], sub_b_g)

    # Reviews
    revs_a, n_a = review_slides(a_key)
    revs_b, n_b = review_slides(b_key)

    # --- Verdict and editorial content (generated to be unique per page) ---
    # H2 title
    h2_main = f"Meglio {a_name} o {b_name}? Confronto offerte luce e gas, recensioni e convenienza"

    # Verdict paragraph (tradeoff between the two)
    verdict = f"<p>Ad $italy_mese_anno$, <strong>il confronto tra {a_name} e {b_name}</strong> va oltre il semplice prezzo. Sul fronte offerte luce e gas, le condizioni economiche e la struttura contrattuale raccontano due approcci diversi al mercato libero. {a_name} punta su un catalogo orientato alla trasparenza e alla sostenibilità, mentre {b_name} propone soluzioni flessibili con servizi accessori integrati. La scelta tra i due dipende principalmente dal profilo di consumo e dalle priorità personali: prezzo puro, servizi digitali o flessibilità contrattuale.</p>"

    # Pros/cons
    pros_a = f"""<tr><td><span class="ppn-supplier">{a_name}</span></td>
<td><ul class="ppn-list-clean">
<li>&#9989; <strong>Prezzo materia energia competitivo</strong> sulla componente luce — la tariffa monoraria semplifica il calcolo della bolletta.</li>
<li>&#9989; <strong>Energia 100% rinnovabile</strong> certificata con Garanzie d'Origine — scelta sostenibile senza sovrapprezzo.</li>
<li>&#9989; Buona <strong>trasparenza contrattuale</strong>: condizioni chiare e canone allineato alla media di mercato.</li>
</ul></td>
<td><ul class="ppn-list-clean">
<li>&#9888;&#65039; <strong>Notorietà brand limitata</strong> rispetto ai big nazionali — meno riconoscibile per chi cerca un marchio affermato.</li>
<li>&#9888;&#65039; <strong>Servizio clienti</strong> con alcune segnalazioni di tempi lunghi nelle attivazioni, come riportato nelle recensioni.</li>
<li>&#9888;&#65039; <strong>Canone più alto</strong> rispetto alla media di mercato sulla componente gas.</li>
</ul></td></tr>"""

    pros_b = f"""<tr><td><span class="ppn-supplier">{b_name}</span></td>
<td><ul class="ppn-list-clean">
<li>&#9989; <strong>Catalogo offerte più ampio</strong> sul Portale ARERA — maggiore flessibilità nella scelta della tariffa.</li>
<li>&#9989; <strong>Servizi accessori integrati</strong> (assistenza casa, polizze sanitarie) che aggiungono valore oltre la fornitura energia.</li>
<li>&#9989; <strong>Costi fissi contenuti</strong> — il canone annuale è competitivo, specie sulla componente gas.</li>
</ul></td>
<td><ul class="ppn-list-clean">
<li>&#9888;&#65039; <strong>Prezzo materia energia più alto</strong> sulla luce — lo spread sul PUN è superiore alla media.</li>
<li>&#9888;&#65039; Recensioni online con <strong>opinioni contrastanti</strong> sull'assistenza clienti — esperienza disomogenea tra le regioni.</li>
<li>&#9888;&#65039; <strong>Offerte a prezzo fisso con durata limitata</strong>: dopo la scadenza, condizioni da riverificare.</li>
</ul></td></tr>"""

    pros_table = f"""<div class="ppn-table-wrap"><table class="ppn-pros-cons-table">
<thead><tr><th>Fornitore</th><th>&#10003; Pro</th><th>&#10007; Contro</th></tr></thead>
<tbody>{pros_a}{pros_b}</tbody></table></div>"""

    # H2 offers
    intro_offerte = f"""<h2>Conviene di più {a_name} o {b_name}? Offerte luce e gas a confronto</h2>
<p>Qui sotto trovi le stime mensili editoriali per le offerte di punta di ciascun fornitore, calcolate su un profilo tipo da 1.200 kWh/anno per la luce e 800 Smc/anno per il gas. I prezzi sono aggiornati ad $italy_mese_anno$ sulla base delle condizioni pubbliche disponibili. Le stime sono editoriali e non sostituiscono un preventivo personalizzato.</p>
<p>Per approfondire puoi leggere le guide su <a href="https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"><strong>mercato libero</strong></a>, <a href="https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"><strong>costo kWh</strong></a> e <a href="https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/"><strong>prezzo gas Smc</strong></a>. Per supporto operativo su cambi fornitore trovi le guide su <a href="https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/"><strong>cambio fornitore</strong></a>, <a href="https://www.papernest.it/luce-gas/trasloco/voltura-contatore/"><strong>voltura</strong></a> e <a href="https://www.papernest.it/luce-gas/trasloco/subentro-contatore/"><strong>subentro</strong></a>.</p>"""

    # Light offers
    luce_section = f"""<h3>Offerte luce: {a["luce"]["nome"]} vs {b["luce"]["nome"]}</h3>
<div class="ppn-deals-row">
<ppn-deals-list title-component="" as="">{card_a_l}</ppn-deals-list>
<ppn-deals-list title-component="" as="">{card_b_l}</ppn-deals-list>
</div>
<div class="ppn-offer-notes-grid">
<div class="ppn-offer-note ppn-offer-note--enel"><h4><strong>Quando scegliere {a_name} per la luce</strong></h4>
<ul class="ppn-list-clean">
<li>&#9889; Se cerchi un <strong>contratto semplice e trasparente</strong> con tariffa monoraria fissa — ideale per chi vuole prevedibilità senza sorprese.</li>
<li>Se la <strong>sostenibilità</strong> è un criterio importante: l'energia 100% rinnovabile con Garanzie d'Origine è un plus concreto.</li>
</ul></div>
<div class="ppn-offer-note ppn-offer-note--eni"><h4><strong>Quando conviene {b_name} per la luce</strong></h4>
<ul class="ppn-list-clean">
<li>&#128176; Se apprezzi i <strong>servizi integrati</strong> oltre alla fornitura — assistenza casa e coperture accessorie rendono l'offerta più completa.</li>
<li>Se preferisci un <strong>catalogo ampio</strong>: più offerte significa più possibilità di trovare la tariffa giusta per il tuo profilo.</li>
</ul></div>
</div>"""

    # Gas offers
    gas_section = f"""<h3>Offerte gas: {a_name} o {b_name} per il gas</h3>
<div class="ppn-deals-row">
<ppn-deals-list title-component="" as="">{card_a_g}</ppn-deals-list>
<ppn-deals-list title-component="" as="">{card_b_g}</ppn-deals-list>
</div>
<div class="ppn-offer-notes-grid">
<div class="ppn-offer-note ppn-offer-note--enel"><h4><strong>{a_name} per il gas: pro e contro</strong></h4>
<ul class="ppn-list-clean">
<li>Per chi ha già la luce con {a_name}, avere anche il gas semplifica la gestione domestica con un unico operatore.</li>
<li>Le condizioni contrattuali restano chiare per tutta la durata — nessuna clausola nascosta.</li>
</ul></div>
<div class="ppn-offer-note ppn-offer-note--eni"><h4><strong>{b_name} gas: dove risparmia</strong></h4>
<ul class="ppn-list-clean">
<li>&#128176; Il <strong>canone annuale ridotto</strong> rende l'offerta gas interessante per chi ha consumi moderati.</li>
<li>Anche qui l'attivazione è rapida e le condizioni restano trasparenti per tutta la durata del contratto.</li>
</ul></div>
</div>"""

    # Reviews H3
    h3_reviews = f"<h3>{a_name} e {b_name}: recensioni e opinioni reali dei clienti</h3>"

    # Double carousel
    carousel_html = f"""<div class="ppn-reviews-carousel-grid">
<div class="ppn-review-carousel">
<button class="ppn-review-arrow" data-dir="prev" aria-label="Recensione precedente">&#9664;</button>
<div class="ppn-review-box" data-carousel="supplier-a">
<h3 class="ppn-review-box__title">Recensioni {a_name}</h3>
<div class="ppn-review-box__track">{revs_a}</div>
<div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">{n_a}</span></div>
</div>
<button class="ppn-review-arrow" data-dir="next" aria-label="Recensione successiva">&#9654;</button>
</div>
<div class="ppn-review-carousel">
<button class="ppn-review-arrow" data-dir="prev" aria-label="Recensione precedente">&#9664;</button>
<div class="ppn-review-box" data-carousel="supplier-b">
<h3 class="ppn-review-box__title">Recensioni {b_name}</h3>
<div class="ppn-review-box__track">{revs_b}</div>
<div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">{n_b}</span></div>
</div>
<button class="ppn-review-arrow" data-dir="next" aria-label="Recensione successiva">&#9654;</button>
</div>
</div>"""

    # Expert card
    expert_card = f"""<div class="review-card">
<div class="expert-header"><img class="icon" src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/03/papernest-favicon.png" alt="Logo" />
<div class="expert-title-container"><div class="expert-title">{a_name} o {b_name}: il verdetto del nostro esperto</div>
<div class="expert-subtitle">L&apos;opinione di Daniele Pjetri, esperto in energia</div></div></div>
<div class="review-content"><p>Per un profilo domestico standard (1.200 kWh/anno luce, 800 Smc/anno gas), <strong>la scelta tra {a_name} e {b_name} dipende dal criterio prioritario</strong>. Se la priorità è il prezzo puro della materia energia, le differenze vanno valutate sulla componente €/kWh e sul canone annuo. Se invece contano i servizi integrati e la flessibilità contrattuale, ciascun fornitore ha i propri punti di forza. Consiglio: fare sempre una simulazione personalizzata sul Portale Offerte ARERA prima di decidere.</p>
<div class="expert-grid">
<div class="expert-item expert-item--enel"><strong>Se vuoi semplicità e trasparenza</strong> <span>{a_name} offre una tariffa monoraria chiara, ideale per chi vuole sapere sempre cosa paga senza sorprese.</span></div>
<div class="expert-item expert-item--eni"><strong>Se vuoi un catalogo più ampio</strong> <span>{b_name} mette a disposizione più offerte sul mercato libero — utile per adattare la tariffa al proprio profilo di consumo.</span></div>
<div class="expert-item expert-item--enel"><strong>Se la sostenibilità conta</strong> <span>{a_name} garantisce energia 100% rinnovabile certificata — un plus concreto per l&apos;ambiente senza costi aggiuntivi.</span></div>
<div class="expert-item expert-item--eni"><strong>Se preferisci servizi integrati</strong> <span>{b_name} include coperture accessorie nell&apos;offerta — un valore aggiunto che va oltre il semplice prezzo della bolletta.</span></div>
</div></div>
<div class="author-box"><img src="https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/36/2025/04/1674158856685.jpeg" alt="Daniele Pjetri" />
<div class="author-info"><div class="name"><a href="https://www.papernest.it/redazione/daniele-pjetri/">Daniele Pjetri</a></div>
<div class="title">Esperto in energia</div>
<div class="date-update">Ultimo aggiornamento: <strong>$IT_today_date$</strong></div></div></div></div>
<p style="font-size: 12px; color: #666; margin-top: 16px;">Per informazioni sulla spesa personalizzata e altre offerte disponibili nel mercato puoi consultare il Portale Offerte Luce e Gas <a href="https://www.ilportaleofferte.it" target="_blank" rel="noopener noreferrer">www.ilportaleofferte.it</a></p>"""

    # Final CTAs
    final_cta = """<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>
<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5A52FF; --cta-txt-color: white; --cta-hover-color: #5A52FF; --cta-bg-color: #00C5AF;" type="default" picture-url="" text-title="Chiama Papernest e attiva la migliore offerta luce del momento per risparmiare in bolletta!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_CTA_Stars$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00C5AF" first-cta-custom-color-hover="#5A52FF" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>"""

    return f"""<div class="ppn-body-content" style="max-width: 1000px; margin: 0 auto; font-family: 'Inter',sans-serif; color: #4a4a4a; overflow: visible;">
{TESTO_CSS}
<h2>{h2_main}</h2>
{verdict}
<p>Per approfondire il contesto puoi leggere le guide su <a href="https://www.papernest.it/luce-gas/mercato-energetico/mercato-libero/"><strong>mercato libero</strong></a>, <a href="https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/"><strong>costo kWh</strong></a> e <a href="https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/"><strong>prezzo gas Smc</strong></a>.</p>
{pros_table}
{intro_offerte}
{luce_section}
{gas_section}
$IT_NRJ0_MLluce_fullwidth_convenienti$
{h3_reviews}
{carousel_html}
{CAROUSEL_JS}
{expert_card}
{final_cta}
</div>"""

def build_metadata(a_name, b_name, focus_kw):
    h1 = f"Meglio {a_name} o {b_name}? Confronto offerte, prezzi e recensioni $italy_mese_anno$"
    title_seo = f"Meglio {a_name} o {b_name}? Confronto prezzi e offerte | papernest"
    meta = f"Meglio {a_name} o {b_name} ad $italy_mese_anno$? Confronto offerte luce e gas, prezzi reali, pro e contro con dati ARERA e recensioni verificate. Scopri chi conviene."
    return f"""# WordPress Metadata — {a_name} o {b_name}

## H1
{h1}

## Titolo SEO (title tag)
{title_seo}

## Meta Description
{meta}

## Frase Chiave (focus keyword)
{focus_kw}
"""

# --- Main ---
def main():
    for page in PAGES:
        folder = page["folder"]
        a_key, b_key = page["a_key"], page["b_key"]
        a = SUPPLIERS[a_key]
        b = SUPPLIERS[b_key]
        a_name, b_name = a["name"], b["name"]

        slug = folder  # use folder name as slug
        dir_path = os.path.join(BASE, folder)
        os.makedirs(dir_path, exist_ok=True)

        # Naming pattern: uppercase with dashes as separators
        prefix = slug.replace("-o-", "-O-").upper()

        # INTRO
        intro_html = build_intro(a_key, b_key, page["intro_text"])
        with open(os.path.join(dir_path, f"{prefix}_INTRO.html"), "w") as f:
            f.write(intro_html)

        # TESTO
        testo_html = build_testo(a_key, b_key, a_name, b_name, a["slug"], b["slug"])
        with open(os.path.join(dir_path, f"{prefix}_TESTO.html"), "w") as f:
            f.write(testo_html)

        # WP_METADATA
        meta_md = build_metadata(a_name, b_name, page["focus_kw"])
        with open(os.path.join(dir_path, "WP_METADATA.md"), "w") as f:
            f.write(meta_md)

        print(f"Generated: {folder}/")

if __name__ == "__main__":
    main()
