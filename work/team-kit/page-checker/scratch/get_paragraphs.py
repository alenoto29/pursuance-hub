import sys
from bs4 import BeautifulSoup

def extract_text(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        html = f.read()
    soup = BeautifulSoup(html, 'html.parser')
    paragraphs = soup.find_all('p')
    for p in paragraphs[:5]: # just the first 5
        print(p.get_text())

if __name__ == "__main__":
    extract_text(sys.argv[1])
