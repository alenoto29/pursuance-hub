#!/usr/bin/env python3
"""
Generate full TESTO HTML for all 8 X-or-Y pages.
Reads each RTF, replaces old Servizio clienti + reviews with H3 + carousel,
fixes deal links, adds carousel CSS.
"""

import json
import html
import os
import subprocess
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
XY_DIR = os.path.dirname(os.path.dirname(SKILL_DIR))
DATA_PATH = os.path.join(SKILL_DIR, "data", "reviews.json")
OUTPUT_DIR = os.path.join(XY_DIR, "output")

PAGES = [
    {
        "rtf": "ENEL O EDISON.rtf",
        "key_a": "enel", "key_b": "edison",
        "name_a": "Enel Energia", "name_b": "Edison Energia",
        "slug_a": "enel", "slug_b": "edison",
        "h3": "Opinioni reali su Enel Energia e Edison Energia: cosa dicono i clienti",
        "output": "ENEL-O-EDISON_TESTO.html",
    },
    {
        "rtf": "ENEL O HERA.rtf",
        "key_a": "enel", "key_b": "hera",
        "name_a": "Enel Energia", "name_b": "Hera Comm",
        "slug_a": "enel", "slug_b": "hera",
        "h3": "Esperienze clienti Enel Energia e Hera Comm: opinioni dal web",
        "output": "ENEL-O-HERA_TESTO.html",
    },
    {
        "rtf": "ENEL O ESTRA.rtf",
        "key_a": "enel", "key_b": "estra",
        "name_a": "Enel Energia", "name_b": "Estra Energie",
        "slug_a": "enel", "slug_b": "estra",
        "h3": "Enel Energia o Estra Energie: le opinioni di chi li ha provati",
        "output": "ENEL-O-ESTRA_TESTO.html",
    },
    {
        "rtf": "ENEL O ACEA.rtf",
        "key_a": "acea", "key_b": "enel",
        "name_a": "Acea Energia", "name_b": "Enel Energia",
        "slug_a": "acea", "slug_b": "enel",
        "h3": "Acea Energia e Enel Energia: recensioni e opinioni degli utenti",
        "output": "ACEA-O-ENEL_TESTO.html",
    },
    {
        "rtf": "ENEL O IREN.rtf",
        "key_a": "enel", "key_b": "iren",
        "name_a": "Enel Energia", "name_b": "Iren Luce Gas",
        "slug_a": "enel", "slug_b": "iren",
        "h3": "Enel Energia e Iren Luce Gas: cosa ne pensano i clienti",
        "output": "ENEL-O-IREN_TESTO.html",
    },
    {
        "rtf": "ENEL O DOLOMITI.rtf",
        "key_a": "enel", "key_b": "dolomiti",
        "name_a": "Enel Energia", "name_b": "Dolomiti Energia",
        "slug_a": "enel", "slug_b": "dolomiti-energia",
        "h3": "Opinioni su Enel Energia e Dolomiti Energia: esperienze a confronto",
        "output": "ENEL-O-DOLOMITI_TESTO.html",
    },
    {
        "rtf": "A2A O HERA.rtf",
        "key_a": "a2a", "key_b": "hera",
        "name_a": "A2A Energia", "name_b": "Hera Comm",
        "slug_a": "a2a", "slug_b": "hera",
        "h3": "A2A Energia e Hera Comm: le esperienze reali dei clienti",
        "output": "A2A-O-HERA_TESTO.html",
    },
    {
        "rtf": "ENI O SORGENIA.rtf",
        "key_a": "eni", "key_b": "sorgenia",
        "name_a": "Eni Plenitude", "name_b": "Sorgenia",
        "slug_a": "eni", "slug_b": "sorgenia",
        "h3": "Eni Plenitude o Sorgenia: opinioni e recensioni degli utenti",
        "output": "ENI-O-SORGENIA_TESTO.html",
    },
]

ICONS = {
    "x": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12z"/></svg>',
    "reddit": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 0C5.373 0 0 4.373 0 9.757c0 3.39 2.006 6.4 5.088 8.243-.055.672-.42 2.428-1.658 3.662 0 0 2.59-.424 4.588-1.913A13.2 13.2 0 0 0 12 20.514c6.627 0 12-4.373 12-9.757S18.627 0 12 0zm5.293 11.293a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm-6.586 4a5.2 5.2 0 0 0 6.586 0 .5.5 0 1 1 .632.775 6.2 6.2 0 0 1-7.85 0 .5.5 0 0 1 .632-.775zm-4-4a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>',
}
LABELS = {"x": "X", "youtube": "YouTube", "reddit": "Reddit", "facebook": "Facebook"}

CAROUSEL_CSS = """
.ppn-info-hover-wrap { margin: 12px 0 20px; text-align: right; }
.ppn-info-hover { display: inline-block; position: relative; }
.ppn-info-hover__trigger { background: none; border: 1px solid #dfe3ff; border-radius: 6px; padding: 4px 10px; font-size: 12px; font-weight: 700; color: #5a52ff; cursor: pointer; font-family: 'Inter', sans-serif; }
.ppn-info-hover__content { display: none; position: absolute; right: 0; top: 100%; margin-top: 6px; width: 320px; padding: 12px 14px; background: #fff; border: 1px solid #e7eaff; border-radius: 10px; box-shadow: 0 8px 24px rgba(27, 33, 68, 0.08); font-size: 13px; line-height: 1.55; color: #5e6487; font-family: 'Inter', sans-serif; z-index: 10; }
.ppn-info-hover:hover .ppn-info-hover__content, .ppn-info-hover:focus-within .ppn-info-hover__content { display: block; }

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
.ppn-review-counter { font-family: 'Inter', sans-serif; font-size: 11px; color: #81859a; text-align: center; margin-top: 10px; }"""

CAROUSEL_CSS_MOBILE = """
.ppn-reviews-carousel-grid { grid-template-columns: 1fr; gap: 16px; }
.ppn-review-box { padding: 14px; max-width: 100%; min-height: 260px; }
.ppn-review-box__title { font-size: 16px; }
.ppn-review-arrow { width: 28px; height: 28px; min-width: 28px; font-size: 12px; }
.ppn-info-hover__content { width: 260px; right: -20px; }"""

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


def esc(text):
    return (html.escape(text, quote=True)
            .replace("\u2019", "&rsquo;").replace("\u2018", "&lsquo;")
            .replace("\u2026", "&hellip;").replace("\u2014", "&mdash;")
            .replace("\u20ac", "&euro;"))


def build_slide(review, is_first):
    src = review["source"]
    icon = ICONS.get(src, "")
    label = LABELS.get(src, src)
    text_short = esc(review["text"])
    text_full = esc(review["text_full"])
    author = esc(review["author"])
    url = review["source_url"]
    active = " ppn-review-slide--active" if is_first else ""

    parts = [f'<div class="ppn-review-slide{active}">']
    parts.append(f'  <div class="ppn-review-source ppn-review-source--{src}">{icon} {label}</div>')

    if text_full != text_short and len(review["text_full"]) > len(review["text"]) + 10:
        parts.append(f'  <p class="ppn-review-text">&ldquo;{text_short}&rdquo;</p>')
        parts.append(f'  <details class="ppn-review-expand">')
        parts.append(f'    <summary>Leggi tutto</summary>')
        parts.append(f'    <p class="ppn-review-text--full">&ldquo;{text_full}&rdquo;</p>')
        parts.append(f'  </details>')
    else:
        parts.append(f'  <p class="ppn-review-text">&ldquo;{text_full}&rdquo;</p>')

    parts.append(f'  <div class="ppn-review-author">&mdash; {author}</div>')
    parts.append(f'  <a class="ppn-review-link" href="{url}" target="_blank" rel="noopener noreferrer">Scopri di pi&ugrave;</a>')
    parts.append('</div>')
    return "\n".join(parts)


def build_carousel_html(name, reviews, carousel_id):
    if not reviews:
        return f'<!-- No reviews for {name} -->'
    slides = "\n".join(build_slide(r, i == 0) for i, r in enumerate(reviews))
    total = len(reviews)
    return f"""<div class="ppn-review-carousel">
    <button class="ppn-review-arrow" data-dir="prev" aria-label="Recensione precedente">&#9664;</button>
    <div class="ppn-review-box" data-carousel="{carousel_id}">
      <h3 class="ppn-review-box__title">Recensioni {esc(name)}</h3>
      <div class="ppn-review-box__track">
{slides}
      </div>
      <div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">{total}</span></div>
    </div>
    <button class="ppn-review-arrow" data-dir="next" aria-label="Recensione successiva">&#9654;</button>
  </div>"""


def rtf_to_text(rtf_path):
    result = subprocess.run(
        ["textutil", "-convert", "txt", rtf_path, "-stdout"],
        capture_output=True, text=True
    )
    return result.stdout


def fix_deal_links(text, slug_a, slug_b):
    """Replace old deal CTAs with single link to /fornitori-energia-elettrica/{slug}/offerte/"""
    # Find ppn-deal elements and fix them
    # Remove is-cta-right-displayed and cta-right-* attributes
    text = re.sub(r'\s*is-cta-right-displayed=""', '', text)
    text = re.sub(r'\s*cta-right-color="[^"]*"', '', text)
    text = re.sub(r'\s*cta-right-text="[^"]*"', '', text)
    # Fix left CTA text
    text = text.replace('cta-left-text="Contattaci subito"', 'cta-left-text="Scopri l\'offerta"')
    return text


def process_page(page, data):
    rtf_path = os.path.join(XY_DIR, page["rtf"])
    if not os.path.exists(rtf_path):
        print(f"  SKIP {page['rtf']} (not found)")
        return

    raw = rtf_to_text(rtf_path)

    # Extract TESTO portion
    if "CODICE TESTO" in raw:
        testo = raw.split("CODICE TESTO", 1)[1].strip()
    else:
        testo = raw.strip()

    # Find the "Servizio clienti" H2 and split there
    # Pattern: <h2><strong>Servizio clienti
    split_marker = "<h2><strong>Servizio clienti"
    if split_marker not in testo:
        # Try alternate pattern
        split_marker = "<h2>Servizio clienti"

    if split_marker not in testo:
        print(f"  WARN {page['rtf']}: no 'Servizio clienti' H2 found")
        return

    before_servizio = testo.split(split_marker, 1)[0]
    after_servizio = testo.split(split_marker, 1)[1]

    # Find the expert card (review-card) in after_servizio - keep everything from there
    expert_marker = '<div class="review-card">'
    if expert_marker in after_servizio:
        expert_and_rest = expert_marker + after_servizio.split(expert_marker, 1)[1]
    else:
        expert_and_rest = ""
        print(f"  WARN {page['rtf']}: no expert card found")

    # Remove old review CSS from the style block and add new carousel CSS
    # Remove old .ppn-reviews-grid and related rules
    old_css_patterns = [
        r'\.ppn-reviews-grid\s*\{[^}]+\}',
        r'\.ppn-review-box\s*\{[^}]+\}',
        r'\.ppn-review-box\s+h3\s*\{[^}]+\}',
        r'\.ppn-review-item\s*\{[^}]+\}',
        r'\.ppn-review-item:last-child\s*\{[^}]+\}',
        r'\.ppn-stars\s*\{[^}]+\}',
        r'\.ppn-meta\s*\{[^}]+\}',
    ]
    for pattern in old_css_patterns:
        before_servizio = re.sub(pattern, '', before_servizio)

    # Remove .ppn-reviews-grid from mobile media query
    before_servizio = before_servizio.replace('.ppn-reviews-grid,\n', '')
    before_servizio = before_servizio.replace('.ppn-reviews-grid,', '')
    before_servizio = re.sub(r',\s*\.ppn-reviews-grid', '', before_servizio)

    # Add carousel CSS before the closing </style>
    # Find the last </style> in before_servizio
    last_style_close = before_servizio.rfind('</style>')
    if last_style_close != -1:
        # Find the @media block end to inject carousel mobile CSS
        # Insert carousel CSS before </style>
        # Also need to inject mobile rules into existing @media block

        # Simple approach: inject all carousel CSS before </style>
        # and the mobile part inside a new @media block
        inject_css = CAROUSEL_CSS + "\n" + f"@media (max-width: 768px) {{{CAROUSEL_CSS_MOBILE}\n}}\n"
        before_servizio = before_servizio[:last_style_close] + inject_css + before_servizio[last_style_close:]

    # Fix deal links
    before_servizio = fix_deal_links(before_servizio, page["slug_a"], page["slug_b"])

    # Add href to first supplier deals (find first ppn-deal and second ppn-deal)
    # Add cta-left-href for supplier A
    href_a = f'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{page["slug_a"]}/offerte/'
    href_b = f'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{page["slug_b"]}/offerte/'

    # Replace ppn-deal instances - first two are luce, second two are gas
    # Each ppn-deals-row has two ppn-deal elements
    deal_count = 0
    result_parts = []
    for part in before_servizio.split('<ppn-deal '):
        if deal_count > 0:
            # This is a ppn-deal element
            # Odd deals (1st, 3rd) = supplier A, Even deals (2nd, 4th) = supplier B
            href = href_a if (deal_count % 2 == 1) else href_b
            if 'cta-left-href=' not in part:
                part = part.replace('cta-left-color=', f'cta-left-href="{href}" cta-left-color=', 1)
            result_parts.append('<ppn-deal ' + part)
        else:
            result_parts.append(part)
        deal_count += 1
    before_servizio = ''.join(result_parts)

    # Build carousel HTML
    reviews_a = data.get(page["key_a"], [])
    reviews_b = data.get(page["key_b"], [])
    carousel_a = build_carousel_html(page["name_a"], reviews_a, "supplier-a")
    carousel_b = build_carousel_html(page["name_b"], reviews_b, "supplier-b")

    h3_title = page["h3"]

    new_section = f"""<h3>{h3_title}</h3>

<div class="ppn-reviews-carousel-grid">
  {carousel_a}

  {carousel_b}
</div>

{CAROUSEL_JS}

"""

    # Assemble final TESTO
    final = before_servizio + new_section + expert_and_rest

    # Write output
    output_path = os.path.join(OUTPUT_DIR, page["output"])
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(final)

    n_a = len(reviews_a)
    n_b = len(reviews_b)
    print(f"  {page['output']}  ({n_a} + {n_b} reviews)")


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("Generating full TESTO files...\n")
    for page in PAGES:
        process_page(page, data)

    print(f"\nDone! {len(PAGES)} files in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
