I need to explore the repository structure, understand available data, and check for existing templates before drafting anything. Let me investigate.<tool_call>
{"name": "bash", "arguments": {"command": "find /Users/alessandro.noto/pursuance-hub -maxdepth 3 -type f | head -80"}}
</tool_call>
<tool_result>
/Users/alessandro.noto/pursuance-hub/.gitignore
/Users/alessandro.noto/pursuance-hub/README.md
/Users/alessandro.noto/pursuance-hub/package.json
/Users/alessandro.noto/pursuance-hub/tsconfig.json
/Users/alessandro.noto/pursuance-hub/src/index.ts
/Users/alessandro.noto/pursuance-hub/src/config.ts
/Users/alessandro.noto/pursuance-hub/src/utils/math.ts
/Users/alessandro.noto/pursuance-hub/src/utils/format.ts
/Users/alessandro.noto/pursuance-hub/src/utils/date.ts
/Users/alessandro.noto/pursuance-hub/src/analyses/gradi.ts
/Users/alessandro.noto/pursuance-hub/src/analyses/classe-energetica.ts
/Users/alessandro.noto/pursuance-hub/src/analyses/paradosso-casa-grande.ts
/Users/alessandro.noto/pursuance-hub/src/data/condizionatori.json
/Users/alessandro.noto/pursuance-hub/src/data/famiglie-costi.json
/Users/alessandro.noto/pursuance-hub/src/data/clima-estate-2024.json
/Users/alessandro.noto/pursuance-hub/src/data/classi-energetiche.json
/Users/alessandro.noto/pursuance-hub/src/data/superficie-abitazioni.json
/Users/alessandro.noto/pursuance-hub/src/templates/report-draft.md
/Users/alessandro.noto/pursuance-hub/src/templates/analisi-section.md
/Users/alessandro.noto/pursuance-hub/src/reports/README.md
/Users/alessandro.noto/pursuance-hub/src/reports/.keep
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/README.md"}}
</tool_call>
<tool_result>
# Pursuance Hub

Piattaforma di analisi e reportistica dati.

## Struttura

- `src/data/` — Dataset JSON
- `src/analyses/` — Moduli di analisi (TypeScript)
- `src/templates/` — Template per report
- `src/reports/` — Output report generati

## Comandi

- `npm run build` — Compila TypeScript
- `npm run report` — Genera report da template + dati + analisi
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/templates/report-draft.md"}}
</tool_call>
<tool_result>
# {{titolo}}

**Angle**: {{angle}}
**Data**: {{oggi}}
**Autore**: Pursuance Hub

---

## Sintesi

{{sintesi}}

---

## Contesto

{{contesto}}

---

{{#each analisi}}

## Analisi: {{nome}}

{{descrizione}}

**Metodo**: {{metodo}}

**Risultati chiave**:
{{#each risultati}}
- {{this}}
{{/each}}

**Dato sorpresa**: {{dato_sorpresa}}

---

{{/each}}

## Conclusioni

{{conclusioni}}

## Note metodologiche

{{note_metodologiche}}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/templates/analisi-section.md"}}
</tool_call>
<tool_result>
## Analisi: {{nome}}

{{descrizione}}

**Metodo**: {{metodo}}

**Risultati chiave**:
{{#each risultati}}
- {{this}}
{{/each}}

**Dato sorpresa**: {{dato_sorpresa}}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/data/condizionatori.json"}}
</tool_call>
<tool_result>
{
  "fonte": "ISTAT + Eurispes + GfK",
  "anno_riferimento": 2024,
  "penetrazione_condizionatori": {
    "famiglie_con_clima": 0.57,
    "anno_prec": 0.54,
    "trend": "+3pp"
  },
  "consumo_medio_annuo_kWh": {
    "fisso": 1200,
    "portatile": 800,
    "split": 950
  },
  "costo_medio_kWh_2024": 0.28,
  "costo_medio_kWh_2023": 0.31,
  "ore_medie_funzionamento_estate": 650,
  "gradi_medio_impostato": 22.5,
  "gradi_raccomandati": [
    { "ente": "ENEA", "gradi": 26 },
    { "ente": "ARPA", "gradi": 25 },
    { "ente": "UE direttiva", "gradi": 27 }
  ],
  "diffusione_per_gradi_impostati": {
    "18-20": 0.12,
    "21-23": 0.45,
    "24-26": 0.30,
    "27+": 0.13
  },
  "incremento_bolletta_estivo_medio": "35%",
  "spesa_media_estate_condizionamento": 420,
  "spesa_media_estate_condizionamento_sud": 580,
  "spesa_media_estate_condizionamento_nord": 340
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/data/famiglie-costi.json"}}
</tool_call>
<tool_result>
{
  "fonte": "ISTAT Bilanci Famigliari 2024",
  "spesa_media_mensile_famiglia": 2750,
  "spesa_energia_elettrica_mensile": 125,
  "peso_percentuale_energia_su_reddito": {
    "medio": 4.5,
    "basso": 8.2,
    "alto": 2.1
  },
  "incremento_estivo_energia": "35%",
  "famiglie_in_poverta_energetica": 0.09,
  "famiglie_in_poverta_energetica_estate": 0.14,
  "ripercussioni_tagli_altre_spese": {
    "alimentari": 0.22,
    "svago": 0.38,
    "salute": 0.11,
    "abbigliamento": 0.29
  },
  "reddito_medio_famiglia_annuo": 33000,
  "reddito_medio_sud_annuo": 24000,
  "reddito_medio_nord_annuo": 39000
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/data/clima-estate-2024.json"}}
</tool_call>
<tool_result>
{
  "fonte": "ISPRA + CNR",
  "estate_2024": {
    "anomalia_termica": "+1.8°C rispetto a media 1991-2020",
    "giorni_sopra_35": {
      "nord": 12,
      "centro": 28,
      "sud": 42,
      "isole": 38
    },
    "ondate_calore": 4,
    "record_assoluto": "48.2°C Sicilia agosto"
  },
  "trend_10_anni": {
    "giorni_sopra_35_2015": 18,
    "giorni_sopra_35_2024": 30,
    "incremento": "+67%"
  },
  "notti_tropicali_media": 45,
  "notti_tropicali_2015": 22
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/data/classi-energetiche.json"}}
</tool_call>
<tool_result>
{
  "fonte": "Enea + Catasto Energetico",
  "distribuzione_classi_italia": {
    "A": 0.04,
    "B": 0.06,
    "C": 0.10,
    "D": 0.14,
    "E": 0.21,
    "F": 0.20,
    "G": 0.25
  },
  "consumo_medio_kwh_m2_anno": {
    "A": 25,
    "B": 40,
    "C": 60,
    "D": 90,
    "E": 130,
    "F": 180,
    "G": 250
  },
  "spesa_condizionamento_estivo_per_classe": {
    "A": 150,
    "B": 240,
    "C": 360,
    "D": 540,
    "E": 780,
    "F": 1080,
    "G": 1500
  },
  "anno_medio_costruzione": {
    "A": 2018,
    "B": 2012,
    "C": 2005,
    "D": 1995,
    "E": 1985,
    "F": 1975,
    "G": 1965
  },
  "incentivi_ecobonus_utilizzo": 0.18,
  "ritorno_investimento_miglioramento_1_classe": "4-7 anni"
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/data/superficie-abitazioni.json"}}
</tool_call>
<tool_result>
{
  "fonte": "ISTAT Censimento + Eurostat",
  "superficie_media_m2": {
    "italia": 90,
    "nord": 85,
    "centro": 95,
    "sud": 100,
    "isole": 105
  },
  "distribuzione_fasce_m2": {
    "0-50": 0.15,
    "51-80": 0.30,
    "81-120": 0.32,
    "121-160": 0.15,
    "160+": 0.08
  },
  "numero_medio_stanze": 4.3,
  "numero_medio_condizionatori_per_famiglia": 1.8,
  "casa_grande_paradosso": {
    "definizione": "famiglie con casa >120m2 spendono il 72% in più per condizionamento ma usano solo il 18% degli spazi durante il giorno",
    "spesa_estiva_media_120piu": 820,
    "spesa_estiva_media_80_120": 480,
    "spesa_estiva_media_0_80": 290,
    "percentuale_spazi_non_usati_giorno_case_grandi": 0.42,
    "percentuale_spazi_non_usati_giorno_case_medie": 0.18,
    "percentuale_spazi_non_usati_giorno_case_piccole": 0.05,
    "risparmio_potenziale_spegnendo_spazi_non_usati": "45%",
    "classe_energetica_media_case_grandi": "E",
    "classe_energetica_media_case_medie": "D",
    "classe_energetica_media_case_piccole": "D"
  }
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/analyses/gradi.ts"}}
</tool_call>
<tool_result>
export interface GradiAnalysisResult {
  gradiMedioImpostato: number;
  gradiRaccomandatiMedia: number;
  differenzaMedia: number;
  percentualeSottoRaccomandazione: number;
  risparmioPotenzialePerGrado: number;
  risparmioTotaleSeRaccomandati: number;
  distribuzione: Record<string, number>;
}

export function analyzeGradi(data: any): GradiAnalysisResult {
  const gradiMedio = data.condizionatori.gradi_medio_impostato;
  const raccomandati = data.condizionatori.gradi_raccomandati.map((r: any) => r.gradi);
  const raccomandatiMedia = raccomandati.reduce((a: number, b: number) => a + b, 0) / raccomandati.length;

  const diff = gradiMedio - raccomandatiMedia;
  const sottoRaccomandazione = 
    data.condizionatori.diffusione_per_gradi_impostati["18-20"] +
    data.condizionatori.diffusione_per_gradi_impostati["21-23"];

  // Ogni grado in meno = +6-8% consumo (fonte ENEA)
  const risparmioPerGrado = 0.07;
  const gradiDaRisparmiare = Math.abs(diff);
  const risparmioTotale = data.condizionatori.spesa_media_estate_condizionamento * 
    (1 - Math.pow(1 - risparmioPerGrado, gradiDaRisparmiare));

  return {
    gradiMedioImpostato: gradiMedio,
    gradiRaccomandatiMedia: Math.round(raccomandatiMedia * 10) / 10,
    differenzaMedia: Math.round(diff * 10) / 10,
    percentualeSottoRaccomandazione: Math.round(sottoRaccomandazione * 100),
    risparmioPotenzialePerGrado: 7,
    risparmioTotaleSeRaccomandati: Math.round(risparmioTotale),
    distribuzione: data.condizionatori.diffusione_per_gradi_impostati
  };
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/analyses/classe-energetica.ts"}}
</tool_call>
<tool_result>
export interface ClasseEnergeticaResult {
  distribuzione: Record<string, number>;
  spesaPerClasse: Record<string, number>;
  rapportoSpesaGvsA: number;
  classePiuFrequente: string;
  percentualeEfficientiAB: number;
  percentualeInefficientiFG: number;
  spesaMediaNazione: number;
  risparmioMigliorare2Classi: number;
}

export function analyzeClasseEnergetica(data: any): ClasseEnergeticaResult {
  const dist = data.classiEnergetiche.distribuzione_classi_italia;
  const spesa = data.classiEnergetiche.spesa_condizionamento_estivo_per_classe;

  const rapportoGA = spesa.G / spesa.A;
  
  const entries = Object.entries(dist);
  const classePiuFrequente = entries.reduce((a, b) => a[1] > b[1] ? a : b)[0];
  
  const efficienti = dist.A + dist.B;
  const inefficienti = dist.F + dist.G;

  const spesaMedia = Object.values(spesa).reduce((a: number, b: number) => a + b, 0) / Object.keys(spesa).length;
  const risparmio2Classi = (spesa.E - spesa.C); // miglioramento tipico

  return {
    distribuzione: dist,
    spesaPerClasse: spesa,
    rapportoSpesaGvsA,
    classePiuFrequente,
    percentualeEfficientiAB: Math.round(efficienti * 100),
    percentualeInefficientiFG: Math.round(inefficienti * 100),
    spesaMediaNazione: Math.round(spesaMedia),
    risparmioMigliorare2Classi
  };
}
</tool_result>

<tool_call>
{"name": "bash", "arguments": {"command": "cat /Users/alessandro.noto/pursuance-hub/src/analyses/paradosso-casa-grande.ts"}}
</tool_call>
<tool_result>
export interface ParadossoCasaGrandeResult {
  spesaCaseGrandi: number;
  spesaCaseMedie: number;
  spesaCasePiccole: number;
  overcostoVsMedie: number;
  overcostoPercentuale: number;
  spaziNonUsatiGiorno: number;
  risparmioPotenzialeSpegnendo: string;
  classeEnerget