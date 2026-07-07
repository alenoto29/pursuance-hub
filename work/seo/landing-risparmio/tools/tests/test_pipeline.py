"""Test pipeline build_comparator_data.py (task 2.5, add-verivox-comparator).

Nota su assert numerici: gli esempi originali di implementation-guide.md
(Engie 30.63 €/mese, Iren 47.36 €/mese) erano calcolati su una versione
precedente di "Italy O&R __ Ops offers overview.xlsx". Il foglio e' stato
aggiornato (Last update 2026-07-03) prima dell'esecuzione di questa change:
CCV Iren passato da 13 a 13.25, e l'offerta Engie "Ok Punto Fisso Luce" e'
ora "Punto Fisso Luce" con prezzo/CCV diversi. Deciso con Alessandro
(2026-07-07): ricalcolare gli assert dal foglio live invece di congelare un
fixture, cosi' il test valida sempre la formula contro i dati Ops correnti.

Esegue: python3 tools/tests/test_pipeline.py (nessuna dipendenza pytest)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS_DIR))

import build_comparator_data as bcd  # noqa: E402

FAILURES: list[str] = []


def check(label: str, cond: bool, detail: str = "") -> None:
    status = "OK" if cond else "FAIL"
    print(f"[{status}] {label}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(label)


def main() -> None:
    # 1. Run riproducibile: doppio run, output byte-identico (generated_at è
    # deterministico = snapshot_date, non now()).
    r1 = subprocess.run([sys.executable, str(TOOLS_DIR / "build_comparator_data.py")], capture_output=True, text=True)
    check("run 1 termina senza errori", r1.returncode == 0, r1.stderr[-2000:])
    data1 = (TOOLS_DIR / ".tmp" / "comparator_data.json").read_text(encoding="utf-8")
    r2 = subprocess.run([sys.executable, str(TOOLS_DIR / "build_comparator_data.py")], capture_output=True, text=True)
    check("run 2 termina senza errori", r2.returncode == 0, r2.stderr[-2000:])
    data2 = (TOOLS_DIR / ".tmp" / "comparator_data.json").read_text(encoding="utf-8")
    check("doppio run produce output byte-identico", data1 == data2)

    d = json.loads(data1)

    # 2. Snapshot vuoto (2026-06-29) saltato, usato ultimo non vuoto
    check(
        "snapshot vuoto 2026-06-29 saltato, usato 2026-06-22",
        d["config"]["snapshot_date"] == "2026-06-22",
        d["config"]["snapshot_date"],
    )

    # 3. Divergenze prezzo partner loggate
    divergence_logs = [line for line in d["_run_log"] if "divergenza prezzo partner" in line]
    check("almeno una divergenza partner ARERA vs O&R loggata", len(divergence_logs) > 0)

    # 4. Commenti senza fonte esclusi: ogni commento nel dataset finale ha source_url
    all_comments = [c for p in d["providers"] for c in p.get("comments", [])]
    check("tutti i commenti hanno source_url", all(c.get("source_url") for c in all_comments), f"{len(all_comments)} commenti totali")

    # 5. Validazione totali metodologia bolletta ±0.5€ (234.26 luce / 74.44 gas)
    #    già enforced (SystemExit) dentro parse_or_methodology: se run 1 non e'
    #    fallito, la validazione e' passata. Verifica esplicita sui valori registrati.
    val = d["config"]["regulated"]["validazione_totali"]
    check("totale luce entro ±0.5€ da 234.26", abs(val["luce"] - 234.26) <= 0.5, str(val["luce"]))
    check("totale gas entro ±0.5€ da 74.44", abs(val["gas"] - 74.44) <= 0.5, str(val["gas"]))

    # 6. Esempi numerici formula (RICALCOLATI su foglio O&R live, vedi docstring)
    def find_offer(offer_id: str) -> dict:
        return next(o for o in d["offers"] if o["id"] == offer_id)

    iren = find_offer("iren-luce-variabile")
    check("Iren luce variabile selezionata = 'Iren 10x3 Luce Verde Variabile'", iren["name"] == "Iren 10x3 Luce Verde Variabile", iren["name"])
    iren_annua = (bcd.PUN + iren["spread"]) * 2700 + iren["ccv_month"] * 12
    iren_mese = round(iren_annua / 12, 2)
    check(f"Iren 10x3 Luce Verde Variabile a 2700 kWh/anno = {iren_mese} €/mese (atteso 47.61, spread={iren['spread']} ccv={iren['ccv_month']})", iren_mese == 47.61, str(iren_mese))

    engie = find_offer("engie-luce-fisso")
    check("Engie luce fisso selezionata = 'Punto Fisso Luce'", engie["name"] == "Punto Fisso Luce", engie["name"])
    engie_annua = engie["unit_price"] * 2700 + engie["ccv_month"] * 12
    engie_mese = round(engie_annua / 12, 2)
    check(f"Engie Punto Fisso Luce a 2700 kWh/anno = {engie_mese} €/mese (atteso 32.68)", engie_mese == 32.68, str(engie_mese))

    # 7. Tab Prezzo: totale bolletta > sola quota energia (sample su prima offerta luce)
    luce_offer = next(o for o in d["offers"] if o["commodity"] == "luce" and o["pricing_type"] == "fisso")
    quota_energia_mese = (luce_offer["unit_price"] * 2700 + luce_offer["ccv_month"] * 12) / 12
    reg = d["config"]["regulated"]["luce"]
    consumo_mese = 2700 / 12
    trasporto = reg["trasporto_fixed_fee_month"] + reg["trasporto_power_charge_per_kw_month"] * reg["potenza_standard_kw"] + reg["trasporto_energy_fee_per_kwh"] * consumo_mese
    oneri = reg["oneri_sistema_per_kwh"] * consumo_mese
    eccedente = max(0, consumo_mese - reg["imposte_esenzione_kwh_month"])
    imposte = eccedente * reg["imposte_per_kwh_eccedente"]
    subtotale = quota_energia_mese + trasporto + oneri + imposte
    iva = subtotale * reg["iva_pct"]
    totale = subtotale + iva
    check(f"totale bolletta stimata ({totale:.2f}) > sola quota energia ({quota_energia_mese:.2f})", totale > quota_energia_mese)

    print()
    if FAILURES:
        print(f"{len(FAILURES)} check falliti: {FAILURES}")
        sys.exit(1)
    print("Tutti i check passati.")


if __name__ == "__main__":
    main()
