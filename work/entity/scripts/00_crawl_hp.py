"""Step 00 — crawl live della sola homepage papernest.it per il seed hop-1.

Estrae i link del body editoriale (esclude header/nav/footer) e li salva in
.tmp/hp_links.json. Funzione pura: extract_editorial_links(html). main() fa il fetch.
"""
import pathlib
import sys
import time

from bs4 import BeautifulSoup

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _lib import is_internal, normalize_url, save_json

HOMEPAGE = "https://www.papernest.it/"
USER_AGENT = "papernest-entity-mapper/1.0 (internal SEO IA mapping)"
TMP_DIR = pathlib.Path(__file__).resolve().parent.parent / ".tmp"


def extract_editorial_links(html):
    """Ritorna la lista deduplicata di URL interni nel body, esclusi header/nav/footer."""
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    for tag in body.find_all(["header", "nav", "footer"]):
        tag.decompose()
    seen = set()
    result = []
    for a in body.find_all("a", href=True):
        href = a["href"].strip()
        if href.startswith("//"):
            href = "https:" + href
        elif href.startswith("/"):
            href = "https://www.papernest.it" + href
        if not is_internal(href):
            continue
        url = normalize_url(href)
        if url not in seen:
            seen.add(url)
            result.append(url)
    return result


def fetch_homepage(retries=3):
    """Scarica la homepage. Retry 3x. Solleva RuntimeError se fallisce del tutto."""
    import httpx

    last_err = None
    for attempt in range(1, retries + 1):
        try:
            resp = httpx.get(
                HOMEPAGE,
                headers={"User-Agent": USER_AGENT},
                timeout=20.0,
                follow_redirects=True,
            )
            resp.raise_for_status()
            return resp.text
        except Exception as err:  # noqa: BLE001
            last_err = err
            print(f"  tentativo {attempt}/{retries} fallito: {err}", file=sys.stderr)
            if attempt < retries:
                time.sleep(2)
    raise RuntimeError(f"Fetch homepage fallito dopo {retries} tentativi: {last_err}")


def main():
    print("Step 00 — crawl homepage")
    html = fetch_homepage()
    links = extract_editorial_links(html)
    if not links:
        print("ERRORE: nessun link editoriale estratto dalla homepage.", file=sys.stderr)
        sys.exit(1)
    TMP_DIR.mkdir(exist_ok=True)
    out = TMP_DIR / "hp_links.json"
    save_json(out, {"homepage": HOMEPAGE, "n_links": len(links), "links": links})
    print(f"  {len(links)} link editoriali -> {out}")
    print("  NOTA: verifica manuale — la lista deve contenere link di contenuto, non la nav.")


if __name__ == "__main__":
    main()
