import subprocess
import json
import requests
from bs4 import BeautifulSoup
import re
import sys
import os

urls = [
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energia-base-trieste/numero-verde-contatti-assistenza/",
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/eicom-energia/numero-verde-contatti-assistenza/",
    "https://www.papernest.it/luce-gas/distributori/acegas-aps-amga/numero-verde-contatti-assistenza/",
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/energit/numero-verde-contatti-assistenza/",
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/umbria-energy/numero-verde-contatti-assistenza/",
    "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/duferco/numero-verde-contatti-assistenza/"
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36"
}

os.makedirs("output", exist_ok=True)
results = {}

for u in urls:
    slug = u.strip('/').split('/')[-2] if "distributori" not in u and "fornitori-energia-elettrica" not in u.strip('/').split('/')[-1] else u.strip('/').split('/')[-2]
    # Wait, the slug should be something like "energia-base-trieste-numero-verde-contatti-assistenza"
    parts = [p for p in u.strip('/').split('/') if p]
    slug = parts[-2] + "-" + parts[-1]
    
    print(f"Fetching {u} (slug: {slug})")
    try:
        r = requests.get(u, headers=headers, timeout=10)
        r.raise_for_status()
    except Exception as e:
        print(f"Error fetching {u}: {e}")
        continue
        
    soup = BeautifulSoup(r.text, 'html.parser')
    
    h1 = soup.find('h1')
    h1_text = h1.get_text(separator=' ', strip=True) if h1 else ""
    
    h2s = soup.find_all('h2')
    h2_texts = [h2.get_text(separator=' ', strip=True) for h2 in h2s]
    
    # Text
    paragraphs = soup.find_all('p')
    text = "\n".join([p.get_text(separator=' ', strip=True) for p in paragraphs])
    
    # Links
    links = soup.find_all('a', href=True)
    internal_links = []
    for l in links:
        href = l['href']
        if "papernest.it" in href or href.startswith('/'):
            anchor = l.get_text(separator=' ', strip=True)
            internal_links.append({"href": href, "anchor": anchor})
            
    results[slug] = {
        "url": u,
        "h1": h1_text,
        "h2s": h2_texts,
        "text": text[:2000] + "..." if len(text) > 2000 else text, # truncation for display
        "internal_links_count": len(internal_links),
        "internal_links_sample": internal_links[:10]
    }
    
    # Write full text to a file so we can run compute_gulpease.py on it
    with open(f"scratch_{slug}_text.txt", "w", encoding="utf-8") as f:
        f.write(text)
        
    # JSON for score headings
    with open(f"scratch_{slug}_headings.json", "w", encoding="utf-8") as f:
        json.dump({
            "h1": h1_text,
            "h2s": h2_texts,
            "primary_keyword": ""
        }, f)

print("Done generating scratch files.")
