"""
06_report.py
Genera il report finale: summary, verbatim e insight per Papernest.
Output: insights/summary.md, insights/verbatim_selection.csv
"""

import sys
from datetime import datetime
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent.parent
INPUT_FILE = ROOT / "processed_data" / "analyzed_comments.csv"
OUTPUT_DIR = ROOT / "insights"
OUTPUT_DIR.mkdir(exist_ok=True)

if not INPUT_FILE.exists():
    sys.exit(f"ERROR: {INPUT_FILE} non trovato — eseguire prima 05_analyze.py")

df = pd.read_csv(INPUT_FILE, encoding="utf-8")
df = df[df["sentiment"] != "ERROR"]

TODAY = datetime.now().strftime("%Y-%m-%d")
TOTAL = len(df)


def pct(n, tot=TOTAL):
    return f"{n/tot*100:.1f}%" if tot > 0 else "N/A"


# ── Calcoli aggregati ──────────────────────────────────────────────────────────

pref = df["preferenza_espressa"].value_counts()
sentiment_dist = df["sentiment"].value_counts()
tema_dist = df["tema"].value_counts()

df_pref = df[df["preferenza_espressa"].isin(["fisso", "variabile"])]
pref_sentiment = df_pref.groupby(["preferenza_espressa", "sentiment"]).size().unstack(fill_value=0)

by_source = df.groupby(["source", "preferenza_espressa"]).size().unstack(fill_value=0)

verbatim = df[df["verbatim_notevole"] == True].sort_values("intensita_emotiva", ascending=False)

# ── Summary report ─────────────────────────────────────────────────────────────

lines = [
    f"# Sentiment Analysis — Offerte Energia Elettrica: Fisso vs Variabile",
    f"**Data analisi:** {TODAY}  ",
    f"**Totale commenti analizzati:** {TOTAL}",
    f"",
    "---",
    "",
    "## Executive Summary",
    "",
]

# Preferenza principale
fisso_n = pref.get("fisso", 0)
variabile_n = pref.get("variabile", 0)
non_espressa_n = pref.get("non_espressa", 0)
indiff_n = pref.get("indifferente", 0)

lines += [
    f"- **{pct(fisso_n)}** degli utenti esprime preferenza per il **prezzo fisso** ({fisso_n} commenti)",
    f"- **{pct(variabile_n)}** esprime preferenza per il **prezzo variabile** ({variabile_n} commenti)",
    f"- **{pct(non_espressa_n + indiff_n)}** non esprime una preferenza chiara",
    f"",
    "---",
    "",
    "## Distribuzione preferenze",
    "",
    "| Preferenza | N | % |",
    "|---|---|---|",
]
for k, v in pref.items():
    lines.append(f"| {k} | {v} | {pct(v)} |")

lines += [
    "",
    "## Distribuzione sentiment",
    "",
    "| Sentiment | N | % |",
    "|---|---|---|",
]
for k, v in sentiment_dist.items():
    lines.append(f"| {k} | {v} | {pct(v)} |")

lines += [
    "",
    "## Temi più discussi",
    "",
    "| Tema | N | % |",
    "|---|---|---|",
]
for k, v in tema_dist.items():
    lines.append(f"| {k} | {v} | {pct(v)} |")

lines += [
    "",
    "## Sentiment per preferenza (solo chi esprime una preferenza)",
    "",
]
lines.append(pref_sentiment.to_markdown() if hasattr(pref_sentiment, 'to_markdown') else str(pref_sentiment))

lines += [
    "",
    "## Breakdown per piattaforma",
    "",
]
lines.append(by_source.to_markdown() if hasattr(by_source, 'to_markdown') else str(by_source))

lines += [
    "",
    "## Top verbatim (intensità emotiva ≥ 4)",
    "",
]
top_verbatim = verbatim[verbatim["intensita_emotiva"] >= 4].head(20)
for _, row in top_verbatim.iterrows():
    lines += [
        f"> \"{row['text'][:300]}\"",
        f"*Fonte: {row['source']} | Tema: {row['tema']} | Preferenza: {row['preferenza_espressa']} | Intensità: {row['intensita_emotiva']}/5*",
        ""
    ]

lines += [
    "",
    "---",
    "## Implicazioni per Papernest",
    "",
    "*(da compilare manualmente sulla base dei dati sopra)*",
    "",
    "- **Framing offerte fisso:** ...",
    "- **Pain point principale:** ...",
    "- **Copy angle consigliato:** ...",
]

summary_file = OUTPUT_DIR / "summary.md"
summary_file.write_text("\n".join(lines), encoding="utf-8")
print(f"[OK] Report salvato in {summary_file}")

# ── Verbatim CSV ───────────────────────────────────────────────────────────────

verbatim_cols = ["source", "text", "tema", "sentiment", "preferenza_espressa", "intensita_emotiva", "url", "created_at"]
available_cols = [c for c in verbatim_cols if c in verbatim.columns]
verbatim_csv = OUTPUT_DIR / "verbatim_selection.csv"
verbatim[available_cols].to_csv(verbatim_csv, index=False, encoding="utf-8")
print(f"[OK] {len(verbatim)} verbatim notevoli salvati in {verbatim_csv}")

# ── Stats finali ───────────────────────────────────────────────────────────────
print(f"\n{'='*50}")
print(f"RISULTATO FINALE — {TOTAL} commenti")
print(f"  Fisso:     {fisso_n} ({pct(fisso_n)})")
print(f"  Variabile: {variabile_n} ({pct(variabile_n)})")
print(f"  N/A:       {non_espressa_n + indiff_n} ({pct(non_espressa_n + indiff_n)})")
print(f"{'='*50}")
