"""
07_cluster.py
Clusterizza i commenti cleaned.json per fornitore.

Cluster:
  PREZZI_TARIFFE       — Costo kWh, offerte, fisso/variabile, convenienza
  BOLLETTA_FATTURAZIONE — Lettura bolletta, voci, errori, conguagli, importo
  CAMBIO_FORNITORE     — Switching, disdetta, attivazione, voltura, contratto
  ASSISTENZA_CLIENTI   — Customer service, call center, qualità servizio
  TRUFFE_PRATICHE      — Truffe, contratti ingannevoli, aumenti unilaterali
  CONTATORE_LETTURE    — Contatore, autolettura, POD, PDR, consumi anomali
  APP_PORTALE          — App mobile, area clienti online, digitale
  MERCATO_LIBERO       — Mercato libero vs tutelato, passaggio tutela
  FOTOVOLTAICO         — Pannelli, accumulo, autoproduzione
  FUORI_SCOPE          — Fibra internet, colonnine EV, non-energia

Output:
  processed_data/{supplier}/clusters.json
  processed_data/clusters_SUMMARY.md

Usage:
  python3 scripts/07_cluster.py
  python3 scripts/07_cluster.py --supplier enel
"""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent

with open(ROOT / "config.json") as f:
    config = json.load(f)

parser = argparse.ArgumentParser()
parser.add_argument("--supplier", choices=list(config["suppliers"].keys()))
args = parser.parse_args()

suppliers_to_run = (
    {args.supplier: config["suppliers"][args.supplier]}
    if args.supplier
    else config["suppliers"]
)

# ─── Regole cluster (ordine = priorità) ───────────────────────────────────────
# Ogni regola: (nome_cluster, [kw_testo], [kw_contesto_fuori_scope])
# Matching: any() dei kw nel testo.lower() o source_context.lower()

FUORI_SCOPE_CONTEXT_PATTERNS = [
    # Enel Fibra / internet
    "fibra", "modem", "wifi", "wi-fi", "internet", "adsl", "fttc", "ftth",
    "open fiber", "openfiber", "ping", "download", "upload", "mbps", "gbps",
    "tim ", " tim", "iliad", "vodafone", "fastweb", "windtre",
    # Plenitude colonnine / EV
    "colonnin", "ricarica auto", "auto elettrica", "ev ", "kw ac", "kw dc",
    "bump app", "bump ", "electrove", "electra ", "ionity",
    # Fotovoltaico (da contesto video)
    "fotovoltaico", "impianto fotovoltaico", "pannelli solari",
    "inverter", "accumulo batterie", "off grid", "off-grid", "isola",
    "scambio sul posto", "gse",
]

FUORI_SCOPE_TEXT_STRONG = [
    # Enel Fibra
    "enel fibra", "fibra enel", "modem enel", "contratto fibra",
    # Plenitude colonnine
    "plenitude colonnin", "colonnin", "ricarica auto", "ricarico l'auto",
    "auto elettrica", "macchina elettrica",
    # Internet vario
    "velocità internet", "velocità fibra", "migrazione fibra",
]

CLUSTERS = [
    # (nome, keyword_testo)
    ("TRUFFE_PRATICHE", [
        "truffa", "fregatura", "fregati", "raggiro", "scam", "illegale",
        "illegalmente", "mi hanno fregato", "ladri", "ladro", "rubato",
        "rubano", "truffati", "contratto non richiesto", "non richiesto",
        "senza consenso", "operatore truffa", "call center truffa",
        "rescissione", "penale", "clausola", "clausole",
        "aumentato il prezzo", "aumentano le tariffe", "stangata",
        "antitrust", "multa antitrust", "pratica scorretta",
    ]),
    ("ASSISTENZA_CLIENTI", [
        "assistenza", "servizio clienti", "customer service", "call center",
        "operatore", "risposta clienti", "non rispondono", "risponde",
        "chat", "reclamo", "rimborso", "nessuno risponde",
        "impossibile contattare", "ore di attesa", "attesa infinita",
        "lamentela", "problema non risolto",
    ]),
    ("CAMBIO_FORNITORE", [
        "cambiare fornitore", "cambio fornitore", "cambio gestore",
        "cambiare gestore", "passare a", "passato a", "disdetta",
        "rescissione", "attivazione", "voltura", "subentro",
        "nuovo contratto", "ha accettato", "migrazione",
        "hai disdetto", "vuoi cambiare", "conviene cambiare",
        "offerta migliore", "altro fornitore", "altro gestore",
        "cambierei", "cambierò", "cambiereste", "cambierete",
    ]),
    ("BOLLETTA_FATTURAZIONE", [
        "bolletta", "bollette", "fattura", "fatturazione", "importo",
        "conguaglio", "bimestre", "bimestrale", "mensile",
        "voci in bolletta", "voce in bolletta", "addebito",
        "pagamento", "pagare", "stai pagando", "pago", "paghi",
        "quanto pago", "costo bolletta", "spesa bolletta",
        "lettura bolletta", "come si legge", "capire bolletta",
        "oneri di sistema", "canone rai", "spese fisse",
    ]),
    ("PREZZI_TARIFFE", [
        "prezzo", "prezzo fisso", "prezzo variabile", "tariff",
        "offerta", "cent al kwh", "centesimi al kw", "costo del kwh",
        "euro al kwh", "costo energia", "prezzo energia",
        "conveniente", "conviene", "troppo cara", "cara",
        "fisso o variabile", "pun", "bioraria", "monoraria",
        "tariffa", "tariffa flat", "prezzo bloccato",
        "mercato libero prezzo", "indicizzato",
    ]),
    ("CONTATORE_LETTURE", [
        "contatore", "autolettura", "lettura", "pod", "pdr",
        "consumo anomalo", "consumo strano", "kw attivi",
        "fasce", "f1", "f2", "f3", "a1", "a2", "a3",
        "consumi anomali", "consumi gonfiati", "consumi stimati",
        "stima consumi", "lettura effettiva", "lettura stimata",
    ]),
    ("APP_PORTALE", [
        "app enel", "applicazione enel", "app plenitude", "app iren",
        "area clienti", "portale clienti", "sito enel", "sito plenitude",
        "area personale", "app della luce", "app del gas",
        "funziona l'app", "app funziona", "app non funziona",
        "accesso portale",
    ]),
    ("MERCATO_LIBERO", [
        "mercato libero", "mercato tutelato", "tutela graduale",
        "tutele graduali", "passaggio mercato", "fine tutela",
        "tutela precedente", "era tutelato", "servizio elettrico nazionale",
        "SEN ", " sen ", "mercato di tutela", "mercato protetto",
    ]),
    ("FOTOVOLTAICO", [
        "fotovoltaico", "pannelli solari", "pannelli fotovoltaici",
        "impianto fotovoltaico", "fotovoltaici", "pannello solare",
        "accumulo", "batteria accumulo", "batterie accumulo",
        "scambio sul posto", "gse", "inverter", "off grid",
        "autoproduzione", "autosufficienza energetica",
    ]),
]


def classify(text: str, source_ctx: str) -> str:
    t = text.lower()
    ctx = source_ctx.lower()
    combined = t + " " + ctx

    # 1. Fuori scope — testo forte
    if any(kw in t for kw in FUORI_SCOPE_TEXT_STRONG):
        return "FUORI_SCOPE"

    # 2. Fuori scope — contesto video chiaramente off-topic
    fuori_ctx_hits = sum(1 for kw in FUORI_SCOPE_CONTEXT_PATTERNS if kw in ctx)
    if fuori_ctx_hits >= 2:
        return "FUORI_SCOPE"

    # 3. Match cluster in ordine priorità
    for cluster_name, keywords in CLUSTERS:
        if any(kw in t for kw in keywords):
            return cluster_name

    # 4. Fallback: se non matchato nessun cluster ma non fuori scope
    return "ALTRO"


# ─── Main ─────────────────────────────────────────────────────────────────────
all_stats = {}

for supplier_key, supplier_cfg in suppliers_to_run.items():
    display = supplier_cfg["display_name"]
    print(f"\n{'='*55}")
    print(f"[{display}]")

    in_file = ROOT / "processed_data" / supplier_key / "cleaned.json"
    comments = json.loads(in_file.read_text(encoding="utf-8"))

    cluster_counts = {}
    results = []

    for c in comments:
        cl = classify(c["text"], c.get("source_context", ""))
        c["cluster"] = cl
        results.append(c)
        cluster_counts[cl] = cluster_counts.get(cl, 0) + 1

    # Salva
    out_file = ROOT / "processed_data" / supplier_key / "clusters.json"
    out_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    # Stampa distribuzione
    in_scope = sum(v for k, v in cluster_counts.items() if k != "FUORI_SCOPE")
    out_scope = cluster_counts.get("FUORI_SCOPE", 0)
    print(f"  Totale: {len(results)} | In-scope: {in_scope} | Fuori-scope: {out_scope}")
    for cl, cnt in sorted(cluster_counts.items(), key=lambda x: -x[1]):
        bar = "█" * (cnt // 2)
        print(f"    {cl:<25} {cnt:3}  {bar}")

    all_stats[supplier_key] = {
        "display": display,
        "total": len(results),
        "cluster_counts": cluster_counts,
        "in_scope": in_scope,
    }
    print(f"  [OK] → {out_file}")

# ─── SUMMARY ──────────────────────────────────────────────────────────────────
cluster_names = [c[0] for c in CLUSTERS] + ["ALTRO", "FUORI_SCOPE"]
lines = [
    "# Cluster Summary",
    "",
    "| Cluster | " + " | ".join(s["display"] for s in all_stats.values()) + " |",
    "|---|" + "|".join("---" for _ in all_stats) + "|",
]
for cl in cluster_names:
    row = f"| {cl} |"
    for sk, s in all_stats.items():
        row += f" {s['cluster_counts'].get(cl, 0)} |"
    lines.append(row)
lines += [
    "|---|" + "|".join("---" for _ in all_stats) + "|",
    "| **In-scope** |" + "|".join(f" **{s['in_scope']}** " for s in all_stats.values()) + "|",
]

summary_path = ROOT / "processed_data" / "clusters_SUMMARY.md"
summary_path.write_text("\n".join(lines), encoding="utf-8")
print(f"\n[OK] Cluster SUMMARY → {summary_path}")
print("\n[DONE] Clustering completato.")
