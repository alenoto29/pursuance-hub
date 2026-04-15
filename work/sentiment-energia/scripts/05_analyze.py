"""
05_analyze.py
Prepara i commenti in batch da classificare in conversazione con Claude Code.
L'analisi viene fatta manualmente in chat — nessuna API key necessaria.

Uso:
  python3 05_analyze.py              → stampa il primo batch non classificato
  python3 05_analyze.py --batch N    → stampa il batch N specifico
  python3 05_analyze.py --import results.json → importa classificazioni da file JSON
  python3 05_analyze.py --stats      → mostra statistiche sui dati già classificati
"""

import argparse
import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).parent.parent
INPUT_FILE = ROOT / "processed_data" / "cleaned_comments.csv"
OUTPUT_FILE = ROOT / "processed_data" / "analyzed_comments.csv"
BATCH_SIZE = 25

SCHEMA = """Per ogni commento classifica:
- sentiment: "positivo" | "negativo" | "neutro" | "misto"
- preferenza_espressa: "fisso" | "variabile" | "indifferente" | "non_espressa"
- tema: "PREZZO" | "CERTEZZA" | "RISPARMIO" | "VOLATILITA" | "FORNITORE" | "MERCATO_LIBERO" | "TRUFFE" | "BUROCRAZIA" | "ALTRO"
- contesto: stringa max 15 parole
- verbatim_notevole: true/false
- intensita_emotiva: 1-5"""

parser = argparse.ArgumentParser()
parser.add_argument("--batch", type=int, default=None)
parser.add_argument("--import", dest="import_file", type=str, default=None)
parser.add_argument("--stats", action="store_true")
args = parser.parse_args()

if not INPUT_FILE.exists():
    sys.exit(f"ERROR: {INPUT_FILE} non trovato — eseguire prima 04_clean.py")

df = pd.read_csv(INPUT_FILE, encoding="utf-8")

# ── STATS ──────────────────────────────────────────────────────────────────────
if args.stats:
    if not OUTPUT_FILE.exists():
        print("Nessuna analisi ancora salvata.")
        sys.exit(0)
    analyzed = pd.read_csv(OUTPUT_FILE, encoding="utf-8")
    total = len(df)
    done = len(analyzed)
    print(f"Progresso: {done}/{total} ({done/total*100:.1f}%)")
    print(f"\nPreferenza espressa:\n{analyzed['preferenza_espressa'].value_counts().to_string()}")
    print(f"\nSentiment:\n{analyzed['sentiment'].value_counts().to_string()}")
    print(f"\nTemi:\n{analyzed['tema'].value_counts().to_string()}")
    sys.exit(0)

# ── IMPORT classificazioni ─────────────────────────────────────────────────────
if args.import_file:
    import_path = Path(args.import_file)
    if not import_path.exists():
        sys.exit(f"ERROR: {import_path} non trovato")
    with open(import_path, encoding="utf-8") as f:
        new_data = json.load(f)
    df_new = pd.DataFrame(new_data)

    # Sostituisce testi troncati con il testo completo dal CSV originale
    # Match per prefisso (80 char) per gestire troncamenti da --batch
    prefix_to_full = {row["text"][:80]: row["text"] for _, row in df.iterrows()}
    matched = 0
    for i, row in df_new.iterrows():
        prefix = row["text"][:80]
        if prefix in prefix_to_full and len(prefix_to_full[prefix]) > len(row["text"]):
            df_new.at[i, "text"] = prefix_to_full[prefix]
            matched += 1
    if matched:
        print(f"[info] Testi espansi al completo: {matched}")

    if OUTPUT_FILE.exists():
        existing = pd.read_csv(OUTPUT_FILE, encoding="utf-8")
        df_final = pd.concat([existing, df_new], ignore_index=True).drop_duplicates(subset="text")
    else:
        df_final = df_new
    df_final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"[OK] Importati {len(df_new)} record. Totale: {len(df_final)}/{len(df)}")
    sys.exit(0)

# ── STAMPA BATCH per classificazione in chat ───────────────────────────────────
already_done = set()
if OUTPUT_FILE.exists():
    existing = pd.read_csv(OUTPUT_FILE, encoding="utf-8")
    already_done = set(existing["text"].tolist())

df_todo = df[~df["text"].isin(already_done)].copy().reset_index(drop=True)
total_batches = (len(df_todo) + BATCH_SIZE - 1) // BATCH_SIZE

if df_todo.empty:
    print(f"[OK] Tutti i {len(df)} commenti sono già stati classificati.")
    print(f"     Esegui: python3 06_report.py")
    sys.exit(0)

batch_num = args.batch if args.batch is not None else 0
if batch_num >= total_batches:
    print(f"Batch {batch_num} non esiste. Totale batch: {total_batches} (0–{total_batches-1})")
    sys.exit(1)

start = batch_num * BATCH_SIZE
end = min(start + BATCH_SIZE, len(df_todo))
batch = df_todo.iloc[start:end]

print(f"\n{'='*60}")
print(f"BATCH {batch_num + 1}/{total_batches} — commenti {start+1}–{end} di {len(df_todo)} da classificare")
print(f"{'='*60}")
print(f"\n{SCHEMA}\n")
print("Commenti:")
for i, row in batch.iterrows():
    print(f"\n[{i - start + 1}] ({row['source']}) {row['text'][:400]}")

print(f"\n{'='*60}")
print("Copia qui sopra in chat a Claude e chiedi di classificare.")
print(f"Poi salva la risposta JSON in un file e importa con:")
print(f"  python3 05_analyze.py --import <file.json>")
print(f"\nBatch successivo: python3 05_analyze.py --batch {batch_num + 1}")
print(f"{'='*60}")
