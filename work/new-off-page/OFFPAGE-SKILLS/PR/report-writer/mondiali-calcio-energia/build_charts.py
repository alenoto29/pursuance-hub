"""build_charts.py — Generates branded charts for the report.

Reads from numbers.json and styles using references/brand.py.
Outputs charts/chart_01_grouped_bar.png and grapher_log.json.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
sys.path.append(str(HERE.parent / "references"))

import brand

def format_it(val, key):
    """Format values using Italian decimal (comma) and thousands (dot) separators."""
    if isinstance(val, int):
        return f"{val:,}".replace(",", ".")
    elif isinstance(val, float):
        if "ratio" in key or "years" in key:
            s = f"{val:.2f}"
            return s.replace(".", ",")
        elif "eur" in key:
            s = f"{val:,.2f}"
            parts = s.split(".")
            parts[0] = parts[0].replace(",", ".")
            return ",".join(parts)
        else:
            s = f"{val:,.2f}"
            parts = s.split(".")
            parts[0] = parts[0].replace(",", ".")
            return ",".join(parts)
    return str(val)

def main():
    # Load numbers
    numbers_path = HERE / "numbers.json"
    with open(numbers_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    report_keys = data["report_keys"]
    
    # Initialize log
    grapher_log = {}
    keys_needed = [
        "usa_lighting_kwh", "usa_screens_kwh", "usa_hvac_kwh", "usa_aux_kwh",
        "seriea_lighting_kwh", "seriea_screens_kwh", "seriea_hvac_kwh", "seriea_aux_kwh"
    ]
    for key in keys_needed:
        val = report_keys[key]
        grapher_log[key] = {
            "value": val,
            "formatted": format_it(val, key)
        }
        
    # Write log
    log_path = HERE / "grapher_log.json"
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(grapher_log, f, indent=2, ensure_ascii=False)
    
    # Prepare charts directory
    charts_dir = HERE / "charts"
    os.makedirs(charts_dir, exist_ok=True)
    
    # Apply brand style
    brand.apply_style()
    
    # Data for the chart
    labels = ["Illuminazione", "Maxischermi", "Aria Condizionata", "Servizi Ausiliari"]
    usa_values = [
        report_keys["usa_lighting_kwh"],
        report_keys["usa_screens_kwh"],
        report_keys["usa_hvac_kwh"],
        report_keys["usa_aux_kwh"]
    ]
    italy_values = [
        report_keys["seriea_lighting_kwh"],
        report_keys["seriea_screens_kwh"],
        report_keys["seriea_hvac_kwh"],
        report_keys["seriea_aux_kwh"]
    ]
    
    x = np.arange(len(labels))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Render bars with brand colors (MetLife/USA uses Navy, San Siro/IT uses Grey/Teal)
    rects1 = ax.bar(x - width/2, usa_values, width, label="Mondiale USA (MetLife Stadium)", color=brand.PRIMARY)
    rects2 = ax.bar(x + width/2, italy_values, width, label="Serie A Italia (San Siro)", color="#a0a0b0")
    
    # Titles and labels
    ax.set_title("Scomposizione dei Consumi Energetici a Partita (kWh)\nMondiale USA vs Serie A", pad=20, fontsize=14, weight="bold")
    ax.set_ylabel("Consumo Elettrico (kWh)", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10)
    ax.legend(loc="upper right", frameon=False)
    
    # Add values on top of the bars formatted Italian style
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            # Format label with Italian format
            label_text = f"{int(height):,}".replace(",", ".")
            ax.annotate(label_text,
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9, fontweight='bold')
            
    autolabel(rects1)
    autolabel(rects2)
    
    # Add a footnote source
    plt.figtext(0.1, 0.01, "Fonte: ARERA, EIA, eGRID & Terna. Stime basate su specifiche tecniche stadi. papernest.it", 
                ha="left", fontsize=8, color="#555555", style="italic")
    
    plt.tight_layout()
    chart_path = charts_dir / "chart_01_grouped_bar.png"
    plt.savefig(chart_path, dpi=150, bbox_inches="tight")
    plt.close()
    
    print(f"OK — charts/chart_01_grouped_bar.png e grapher_log.json generati correttamente.")

if __name__ == "__main__":
    main()
