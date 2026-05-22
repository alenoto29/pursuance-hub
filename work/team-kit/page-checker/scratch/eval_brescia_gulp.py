import sys
from bs4 import BeautifulSoup
import subprocess

def evaluate_gulpease(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    paragraphs = soup.find_all('p')
    
    long_paragraphs = [p.get_text().strip() for p in paragraphs if len(p.get_text().strip().split()) > 40]
    
    for i, p_text in enumerate(long_paragraphs[:4]):
        sample_path = f"c:/Users/diego.branzaglia/.gemini/antigravity/playground/exo-universe/page-checker/scratch/brescia_sample_{i}.txt"
        with open(sample_path, 'w', encoding='utf-8') as sf:
            sf.write(p_text)
        
        print(f"--- Sample {i+1} ---")
        subprocess.run(["py", "c:/Users/diego.branzaglia/.gemini/antigravity/playground/exo-universe/page-checker/Script pyton/compute_gulpease.py"], stdin=open(sample_path, 'r', encoding='utf-8'))

if __name__ == "__main__":
    evaluate_gulpease(sys.argv[1])
