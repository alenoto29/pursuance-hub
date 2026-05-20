#!/usr/bin/env python3
import os
import re
import html
from html.parser import HTMLParser
from pathlib import Path

class PLiTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tag_stack = []
        self.current_text = []
        self.items = [] # list of (tag, text)

    def handle_starttag(self, tag: str, attrs) -> None:
        tag_lower = tag.lower()
        if tag_lower in {"p", "li"} or self.tag_stack:
            self.tag_stack.append(tag_lower)

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if self.tag_stack:
            # Pop until we match the tag or stack is empty
            while self.tag_stack:
                t = self.tag_stack.pop()
                if t == tag_lower:
                    break
            
            # If we closed the main p or li tag, save the text
            if tag_lower in {"p", "li"} and not self.tag_stack:
                text = "".join(self.current_text).strip()
                # Clean extra whitespaces and unescape html
                text = html.unescape(text)
                text = re.sub(r'\s+', ' ', text)
                if text:
                    self.items.append((tag_lower, text))
                self.current_text = []

    def handle_data(self, data: str) -> None:
        if self.tag_stack:
            self.current_text.append(data)

def normalize_text(text: str) -> str:
    # Lowercase, strip punctuation and extra spaces for matching
    text = text.replace("’", "'").lower()
    text = re.sub(r"[^a-z0-9àèéìòù']+", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def analyze_pages(builds_dir: Path):
    axes = ["gas", "luce", "prezzo-fisso", "prezzo-variabile"]
    page_data = {}

    for axis in axes:
        axis_dir = builds_dir / axis
        if not axis_dir.exists():
            print(f"Directory {axis_dir} non trovata.")
            continue
        
        intro_file = axis_dir / "codice_intro.html"
        testo_file = axis_dir / "codice_testo.html"
        
        raw_html = ""
        if intro_file.exists():
            raw_html += intro_file.read_text(encoding="utf-8", errors="ignore") + "\n"
        if testo_file.exists():
            raw_html += testo_file.read_text(encoding="utf-8", errors="ignore") + "\n"
            
        parser = PLiTextParser()
        parser.feed(raw_html)
        
        page_data[axis] = parser.items
        print(f"Asse '{axis}': estratti {len(parser.items)} elementi (<p> o <li>).")

    print("\n--- ANALISI DUPLICATI TRA ASSI (p e li) ---\n")
    
    # We compare every pair of axes
    for i, axis1 in enumerate(axes):
        for axis2 in enumerate(axes[i+1:], start=i+1):
            axis2 = axes[axis2[0]] # Get string name
            
            items1 = page_data.get(axis1, [])
            items2 = page_data.get(axis2, [])
            
            norm_map1 = {normalize_text(txt): txt for tag, txt in items1}
            norm_map2 = {normalize_text(txt): txt for tag, txt in items2}
            
            duplicates = set(norm_map1.keys()) & set(norm_map2.keys())
            
            # Filter out generic boilerplate / short expressions / placeholder lines
            filtered_duplicates = []
            for d in duplicates:
                original = norm_map1[d]
                # Skip if it is a placeholder or very short (less than 4 words)
                if len(original.split()) < 4:
                    continue
                # Skip placeholders like "$IT_..."
                if "$" in original:
                    continue
                # Skip the stima bullet points if they are identical (they are regulated formula standard)
                if "materia energia" in original.lower() or "trasporto e gestione" in original.lower() or "oneri di sistema" in original.lower() or "imposte" in original.lower() or "sconti" in original.lower() or "iva" in original.lower():
                    continue
                # Skip standard regulatory bullet points about stima
                if "consumo medio italiano" in original.lower():
                    continue
                
                filtered_duplicates.append(original)
            
            print(f"Confronto: {axis1} vs {axis2}")
            if filtered_duplicates:
                print(f"⚠️  Trovati {len(filtered_duplicates)} paragrafi/liste IDENTICI:")
                for dup in sorted(filtered_duplicates):
                    print(f"  - \"{dup}\"")
            else:
                print("✅ Nessun duplicato significativo rilevato.")
            print("-" * 50)

if __name__ == "__main__":
    import sys
    builds_path = Path("/Users/alessandro.noto/Desktop/pursuance-hub/work/pag-verticali-offerte/fornitori-vert/iren/builds")
    analyze_pages(builds_path)
