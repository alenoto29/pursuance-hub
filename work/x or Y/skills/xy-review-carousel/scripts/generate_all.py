#!/usr/bin/env python3
"""Generate review carousel HTML blocks for all 8 X-or-Y pages."""

import json
import html
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(SKILL_DIR, "data", "reviews.json")
OUTPUT_DIR = os.path.join(os.path.dirname(SKILL_DIR), "..", "output")

PAGES = [
    ("enel", "edison", "Enel Energia", "Edison Energia"),
    ("enel", "hera", "Enel Energia", "Hera Comm"),
    ("enel", "estra", "Enel Energia", "Estra Energie"),
    ("acea", "enel", "Acea Energia", "Enel Energia"),
    ("enel", "iren", "Enel Energia", "Iren Luce Gas"),
    ("enel", "dolomiti", "Enel Energia", "Dolomiti Energia"),
    ("a2a", "hera", "A2A Energia", "Hera Comm"),
    ("eni", "sorgenia", "Eni Plenitude", "Sorgenia"),
]

ICONS = {
    "x": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12z"/></svg>',
    "reddit": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M12 0C5.373 0 0 4.373 0 9.757c0 3.39 2.006 6.4 5.088 8.243-.055.672-.42 2.428-1.658 3.662 0 0 2.59-.424 4.588-1.913A13.2 13.2 0 0 0 12 20.514c6.627 0 12-4.373 12-9.757S18.627 0 12 0zm5.293 11.293a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm-6.586 4a5.2 5.2 0 0 0 6.586 0 .5.5 0 1 1 .632.775 6.2 6.2 0 0 1-7.85 0 .5.5 0 0 1 .632-.775zm-4-4a1 1 0 1 1 0 2 1 1 0 0 1 0-2z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>',
}

LABELS = {"x": "X", "youtube": "YouTube", "reddit": "Reddit", "facebook": "Facebook"}

CSS = """<style>
.ppn-reviews-carousel-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  margin-top: 18px;
  margin-bottom: 24px;
}
.ppn-review-carousel {
  display: flex;
  align-items: center;
  gap: 12px;
}
.ppn-review-arrow {
  width: 32px;
  height: 32px;
  min-width: 32px;
  border: none;
  border-radius: 8px;
  background: #5a52ff;
  color: #fff;
  cursor: pointer;
  font-size: 14px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s ease;
  padding: 0;
  line-height: 1;
}
.ppn-review-arrow:hover {
  background: #3e38b2;
}
.ppn-review-box {
  flex: 1;
  min-width: 0;
  background: #fff;
  border: 1px solid #e7eaff;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(27, 33, 68, 0.06);
  padding: 16px;
  position: relative;
}
.ppn-review-box__title {
  font-family: 'Inter', sans-serif;
  font-size: 17px;
  font-weight: 800;
  color: #1f2440;
  margin: 0 0 14px;
  line-height: 1.3;
}
.ppn-review-box__track {
  position: relative;
}
.ppn-review-slide {
  display: none;
}
.ppn-review-slide--active {
  display: block;
}
.ppn-review-source {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
  padding: 4px 10px;
  border-radius: 6px;
  font-family: 'Inter', sans-serif;
  font-size: 12px;
  font-weight: 700;
  line-height: 1;
}
.ppn-review-source--x {
  background: #0f1419;
  color: #fff;
}
.ppn-review-source--youtube {
  background: #ff0000;
  color: #fff;
}
.ppn-review-source--reddit {
  background: #ff4500;
  color: #fff;
}
.ppn-review-source--facebook {
  background: #1877F2;
  color: #fff;
}
.ppn-review-source svg {
  width: 14px;
  height: 14px;
  fill: currentColor;
  flex-shrink: 0;
}
.ppn-review-text {
  font-family: 'Inter', sans-serif;
  font-size: 15px;
  line-height: 1.6;
  color: #2f3557;
  margin: 0 0 4px;
}
.ppn-review-expand {
  border: none;
  padding: 0;
  margin: 0 0 4px;
}
.ppn-review-expand summary {
  font-family: 'Inter', sans-serif;
  font-size: 13px;
  color: #5a52ff;
  cursor: pointer;
  list-style: none;
  font-weight: 700;
  display: inline-block;
}
.ppn-review-expand summary::-webkit-details-marker { display: none; }
.ppn-review-expand[open] summary {
  display: none;
}
.ppn-review-expand .ppn-review-text--full {
  font-family: 'Inter', sans-serif;
  font-size: 15px;
  line-height: 1.6;
  color: #2f3557;
  margin: 0;
}
.ppn-review-author {
  font-family: 'Inter', sans-serif;
  font-size: 13px;
  color: #63697f;
  font-weight: 700;
  margin-top: 10px;
}
.ppn-review-link {
  font-family: 'Inter', sans-serif;
  font-size: 12px;
  color: #5a52ff;
  text-decoration: none;
  font-weight: 600;
  margin-top: 6px;
  display: inline-block;
}
.ppn-review-link:hover {
  text-decoration: underline;
}
.ppn-review-counter {
  font-family: 'Inter', sans-serif;
  font-size: 11px;
  color: #81859a;
  text-align: center;
  margin-top: 10px;
}
@media (max-width: 768px) {
  .ppn-reviews-carousel-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  .ppn-review-box {
    padding: 14px;
  }
  .ppn-review-box__title {
    font-size: 16px;
  }
  .ppn-review-arrow {
    width: 28px;
    height: 28px;
    min-width: 28px;
    font-size: 12px;
  }
}
</style>"""

JS = """<script>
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


def esc(text: str) -> str:
    """Escape text for safe HTML embedding, preserving accented chars as entities."""
    return html.escape(text, quote=True).replace("\u2019", "&rsquo;").replace("\u2018", "&lsquo;").replace("\u2026", "&hellip;").replace("\u2014", "&mdash;").replace("\u20ac", "&euro;")


def build_slide(review: dict, is_first: bool) -> str:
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


def build_carousel(supplier_name: str, reviews: list, carousel_id: str) -> str:
    slides = "\n".join(build_slide(r, i == 0) for i, r in enumerate(reviews))
    total = len(reviews)
    return f"""<div class="ppn-review-carousel">
  <button class="ppn-review-arrow" data-dir="prev" aria-label="Recensione precedente">&#9664;</button>
  <div class="ppn-review-box" data-carousel="{carousel_id}">
    <h3 class="ppn-review-box__title">Recensioni {esc(supplier_name)}</h3>
    <div class="ppn-review-box__track">
{slides}
    </div>
    <div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">{total}</span></div>
  </div>
  <button class="ppn-review-arrow" data-dir="next" aria-label="Recensione successiva">&#9654;</button>
</div>"""


def build_page(key_a, key_b, name_a, name_b, data):
    reviews_a = data.get(key_a, [])
    reviews_b = data.get(key_b, [])
    if not reviews_a and not reviews_b:
        return None

    carousel_a = build_carousel(name_a, reviews_a, "supplier-a") if reviews_a else f'<!-- No reviews for {name_a} -->'
    carousel_b = build_carousel(name_b, reviews_b, "supplier-b") if reviews_b else f'<!-- No reviews for {name_b} -->'

    return f"""{CSS}

<div class="ppn-reviews-carousel-grid">
  {carousel_a}
  {carousel_b}
</div>

{JS}"""


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for key_a, key_b, name_a, name_b in PAGES:
        content = build_page(key_a, key_b, name_a, name_b, data)
        if content:
            filename = f"{key_a}-vs-{key_b}-reviews.html"
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            n_a = len(data.get(key_a, []))
            n_b = len(data.get(key_b, []))
            print(f"  {filename}  ({n_a} + {n_b} reviews)")

    print(f"\nDone! {len(PAGES)} files in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
