# SEO Audit & ARERA Data

**Cohesion:** 0.21 | **Nodes:** 14

## Nodes

- **ARERA Gotchas (encoding latin-1, delimiter variabile, prezzi zero)**  
  
- **ARERA Data Warehouse (snapshot luce/gas)**  
  
- **ARERA Snapshot Structure (XML + CSV per data)**  
  
- **Audit Podi (8 Brief SEO WordPress)**  
  
- **Audit SEO Pagine Comparatore Energia**  
  
- **Gotcha #3: Naming ambigui — rigenera per nuovi added**  
  
- **Gotcha #4: Fuzzy match DEVE pre-filtrare per fornitore**  
  
- **Gotcha #1: Mai generare Title con PIVA (supplier name cascade)**  
  
- **Gotcha #2: simplify_supplier usa tokenize MAI .replace()**  
  
- **Costanti WP Pipeline (prezzi energia papernest.it)**  
  
- **Schema CSV Costanti WP (20 colonne A-T)**  
  
- **Gate anomalie fuzzy match (0.75-0.85 richiede review umana)**  
  
- **Output Contract: costanti-updater (report.json → 3 CSV output)**  
  
- **Costanti Updater Skill**  
  

## Internal Edges

- ARERA Data Warehouse (snapshot luce/gas) **—references→** ARERA Snapshot Structure (XML + CSV per data) [EXTRACTED]
- ARERA Data Warehouse (snapshot luce/gas) **—references→** ARERA Gotchas (encoding latin-1, delimiter variabile, prezzi zero) [EXTRACTED]
- ARERA Data Warehouse (snapshot luce/gas) **—references→** Costanti WP Pipeline (prezzi energia papernest.it) [EXTRACTED]
- ARERA Data Warehouse (snapshot luce/gas) **—shares_data_with→** Audit SEO Pagine Comparatore Energia [EXTRACTED]
- ARERA Data Warehouse (snapshot luce/gas) **—references→** Costanti Updater Skill [EXTRACTED]
- ARERA Gotchas (encoding latin-1, delimiter variabile, prezzi zero) **—semantically_similar_to→** Gotcha #1: Mai generare Title con PIVA (supplier name cascade) [INFERRED]
- Audit SEO Pagine Comparatore Energia **—references→** Audit Podi (8 Brief SEO WordPress) [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—references→** Schema CSV Costanti WP (20 colonne A-T) [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—rationale_for→** Gotcha #1: Mai generare Title con PIVA (supplier name cascade) [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—rationale_for→** Gotcha #2: simplify_supplier usa tokenize MAI .replace() [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—rationale_for→** Gotcha #3: Naming ambigui — rigenera per nuovi added [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—rationale_for→** Gotcha #4: Fuzzy match DEVE pre-filtrare per fornitore [EXTRACTED]
- Costanti WP Pipeline (prezzi energia papernest.it) **—implements→** Costanti Updater Skill [EXTRACTED]
- Gotcha #1: Mai generare Title con PIVA (supplier name cascade) **—references→** Costanti Updater Skill [EXTRACTED]
- Gotcha #2: simplify_supplier usa tokenize MAI .replace() **—references→** Costanti Updater Skill [EXTRACTED]
- Gotcha #3: Naming ambigui — rigenera per nuovi added **—references→** Costanti Updater Skill [EXTRACTED]
- Gotcha #4: Fuzzy match DEVE pre-filtrare per fornitore **—references→** Costanti Updater Skill [EXTRACTED]
- Costanti Updater Skill **—implements→** Gate anomalie fuzzy match (0.75-0.85 richiede review umana) [EXTRACTED]
- Costanti Updater Skill **—implements→** Output Contract: costanti-updater (report.json → 3 CSV output) [EXTRACTED]

[← Back to index](../index.md)