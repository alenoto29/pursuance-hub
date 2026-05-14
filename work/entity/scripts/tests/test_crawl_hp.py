import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
crawl = importlib.import_module("00_crawl_hp")

MOCK_HTML = """
<html><body>
  <header><a href="https://www.papernest.it/chi-siamo/">Chi siamo</a></header>
  <nav><a href="https://www.papernest.it/luce-gas/">Luce e gas NAV</a></nav>
  <main>
    <a href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/">Fornitori</a>
    <a href="/luce-gas/bolletta/">Bolletta relativa</a>
    <a href="https://www.google.com/">Esterno</a>
    <a href="#sezione">Ancora</a>
  </main>
  <footer><a href="https://www.papernest.it/contatti/">Contatti</a></footer>
</body></html>
"""


def test_extract_editorial_links_only_main_content():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert "https://www.papernest.it/luce-gas/fornitori-energia-elettrica/" in links
    assert "https://www.papernest.it/luce-gas/bolletta/" in links  # relativo risolto


def test_extract_editorial_links_excludes_header_nav_footer():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert "https://www.papernest.it/chi-siamo/" not in links
    assert "https://www.papernest.it/luce-gas/" not in links  # solo nel nav
    assert "https://www.papernest.it/contatti/" not in links


def test_extract_editorial_links_excludes_external_and_fragments():
    links = crawl.extract_editorial_links(MOCK_HTML)
    assert all("papernest.it" in u for u in links)
    assert not any("#" in u for u in links)


def test_extract_editorial_links_deduplicates():
    html = '<body><main><a href="/x/">a</a><a href="/x/">b</a></main></body>'
    links = crawl.extract_editorial_links(html)
    assert links.count("https://www.papernest.it/x/") == 1


def test_extract_editorial_links_handles_protocol_relative():
    html = '<body><main><a href="//www.papernest.it/luce-gas/proto/">p</a></main></body>'
    links = crawl.extract_editorial_links(html)
    assert "https://www.papernest.it/luce-gas/proto/" in links


def test_extract_editorial_links_excludes_nav_nested_in_main():
    html = (
        '<body><main>'
        '<a href="/offerte-luce/">editorial</a>'
        '<nav><a href="/luce-gas/">nav-in-main</a></nav>'
        '</main></body>'
    )
    links = crawl.extract_editorial_links(html)
    assert "https://www.papernest.it/offerte-luce/" in links
    assert "https://www.papernest.it/luce-gas/" not in links


def test_extract_editorial_links_include_nav():
    links = crawl.extract_editorial_links(MOCK_HTML, include_nav=True)
    assert "https://www.papernest.it/luce-gas/" in links        # nav link kept
    assert "https://www.papernest.it/chi-siamo/" in links       # header link kept
    assert "https://www.papernest.it/contatti/" not in links    # footer still excluded


if __name__ == "__main__":
    test_extract_editorial_links_only_main_content()
    test_extract_editorial_links_excludes_header_nav_footer()
    test_extract_editorial_links_excludes_external_and_fragments()
    test_extract_editorial_links_deduplicates()
    test_extract_editorial_links_handles_protocol_relative()
    test_extract_editorial_links_excludes_nav_nested_in_main()
    test_extract_editorial_links_include_nav()
    print("test_crawl_hp: PASS")
