"""Generate mock_reviews.xlsx fixture matching real fornitori_recensioni.xlsx schema.

Run once: python3 _gen_mock_reviews.py
Schema: multi-sheet (1 per fornitore), cols = TEXT, AUTHOR, PLATFORM, SOURCE_URL, SOURCE_CONTEXT, ORIGIN.
"""
from pathlib import Path
import openpyxl

OUT = Path(__file__).parent / "mock_reviews.xlsx"

HEADER = ["TEXT", "AUTHOR", "PLATFORM", "SOURCE_URL", "SOURCE_CONTEXT", "ORIGIN"]

DATA = {
    "RIEPILOGO": [
        ["FORNITORE", "N° RECENSIONI", "ORIGINI"],
        ["A2A", 12, "xy-carousel"],
        ["Enel", 3, "landing-summary"],
    ],
    "A2A": [
        HEADER,
        ["Ho A2A da 3 anni, mai un problema.", "u/Milano", "reddit", "https://reddit.com/r/a/1", None, "xy-carousel"],
        ["App MyA2A meglio di Enel.", "@Risparmio", "youtube", "https://youtube.com/w?v=1", None, "xy-carousel"],
        ["Switch tranquillo, bolletta chiara.", "u/EnergiaSmart", "reddit", "https://reddit.com/r/a/2", None, "xy-carousel"],
        ["Penali recesso 25€, dovrebbero specificarlo.", "@bollette", "x", "https://x.com/123", None, "xy-carousel"],
        ["Voto 7/10, customer care ok.", "u/Brescia", "reddit", "https://reddit.com/r/a/3", None, "xy-carousel"],
        ["Green 100% verificato in App.", "@TecnoCasa", "youtube", "https://youtube.com/w?v=2", None, "xy-carousel"],
        ["Bolletta confusa nei primi mesi.", "u/MilanoBis", "reddit", "https://reddit.com/r/a/4", None, "xy-carousel"],
        ["Buon prezzo bloccato.", "@Energia", "youtube", "https://youtube.com/w?v=3", None, "xy-carousel"],
        ["Voltura veloce, 5gg.", "u/Roma", "reddit", "https://reddit.com/r/a/5", None, "landing-summary"],
        ["Scelta solida.", "Marco", "facebook", "https://fb.com/p/1", None, "landing-summary"],
        ["A2A ottimo.", "Luigi", "facebook", "https://fb.com/p/2", None, "landing-summary"],
        ["Tutto ok dopo switch.", "@grid", "x", "https://x.com/456", None, "xy-carousel"],
        [None, None, None, None, None, None],
    ],
    "ENEL": [
        HEADER,
        ["Enel risponde male.", "u/Roma", "reddit", "https://reddit.com/r/e/1", None, "xy-carousel"],
        ["Servizio clienti lento.", "@RomaTec", "youtube", "https://youtube.com/w?v=99", None, "xy-carousel"],
        [None, None, None, None, None, None],
    ],
}


def main():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sheet_name, rows in DATA.items():
        ws = wb.create_sheet(sheet_name)
        for row in rows:
            ws.append(row)
    wb.save(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
