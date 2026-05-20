import re, html
from pathlib import Path
from html.parser import HTMLParser

class VisibleTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag.lower() in {'style', 'script', 'noscript', 'svg', 'template'}:
            self._skip_depth += 1
    def handle_endtag(self, tag):
        if tag.lower() in {'style', 'script', 'noscript', 'svg', 'template'} and self._skip_depth:
            self._skip_depth -= 1
    def handle_data(self, data):
        if not self._skip_depth:
            self.parts.append(data)

def visible_text(p):
    raw = p.read_text(encoding='utf-8', errors='ignore')
    raw = re.sub(r'<script\b[^>]*type=[\"\']application/ld\+json[\"\'][\s\S]*?</script>', ' ', raw, flags=re.IGNORECASE)
    parser = VisibleTextParser()
    parser.feed(raw)
    text = html.unescape(' '.join(parser.parts))
    text = re.sub(r'\$[A-Z0-9_]+\$', ' ', text)
    text = re.sub(r'https?://\S+', ' ', text)
    text = text.replace('’', "'").lower()
    text = re.sub(r"[^a-zàèéìòù0-9']+", " ", text)
    return re.sub(r'\s+', ' ', text).strip()

def make_words(text):
    return tuple(w for w in text.split() if w)

def make_shingles(words, ngram=4):
    if len(words) < ngram: return set()
    return {tuple(words[i : i + ngram]) for i in range(len(words) - ngram + 1)}

p1 = Path('work/pag-verticali-offerte/fornitori-vert/iren/builds/prezzo-fisso/codice_intro.html')
p2 = Path('work/pag-verticali-offerte/fornitori-vert/iren/builds/prezzo-variabile/codice_intro.html')

w1 = make_words(visible_text(p1))
w2 = make_words(visible_text(p2))

s1 = make_shingles(w1)
s2 = make_shingles(w2)

union = s1 | s2
inter = s1 & s2
sim = len(inter) / len(union) if union else 0.0

print(f'Words P1: {len(w1)}, Shingles P1: {len(s1)}')
print(f'Words P2: {len(w2)}, Shingles P2: {len(s2)}')
print(f'Overlap shingles: {len(inter)}')
print(f'Jaccard Similarity (4-shingle): {sim:.4f} ({sim * 100:.2f}%)')
