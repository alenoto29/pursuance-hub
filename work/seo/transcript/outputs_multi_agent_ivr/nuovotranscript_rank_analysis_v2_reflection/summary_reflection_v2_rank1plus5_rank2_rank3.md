# Reflection V2 - Cluster e sotto-cluster (accuratezza alta)

Dataset: `/Users/alessandro.noto/Desktop/nuovotranscript.csv`

Metodo accurato usato:
- Opening-only (primi 1200 caratteri).
- Primary cluster intent-first (assegnazione unica).
- Multi-label subcluster (conteggio reale con overlap).
- Matrix overlap per verificare collisioni tra intent.

## Rank 2 | Voltura, subentro, allaccio e guasti (IVR-04)
- Totale associati: **122**
- Successful: **30**
- Non successful: **92**
- Negativi caricati (50% positivi): **15**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank2_ivr04_primary_macrocluster_counts_v2.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank2_ivr04_primary_subcluster_counts_v2.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank2_ivr04_multilabel_subcluster_counts_v2.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank2_ivr04_subcluster_overlap_matrix_v2.csv`
- Transcript (positivi + negativi 50%): `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank2_ivr04_transcripts_positivi_all_negativi50_v2.txt`

### Primary Macro Cluster (assegnazione unica)
| Macro cluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cantiere/B2B | 3 | 1 | 2 | 33.3% | 66.7% |
| Dati tecnici identificativi | 86 | 22 | 64 | 25.6% | 74.4% |
| Guasti tecnici | 9 | 0 | 9 | 0.0% | 100.0% |
| Operazioni contrattuali | 24 | 7 | 17 | 29.2% | 70.8% |

### Primary Subcluster (assegnazione unica)
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 5 | 1 | 4 | 20.0% | 80.0% |
| Voltura | 11 | 2 | 9 | 18.2% | 81.8% |
| Allaccio/nuovo contatore | 8 | 4 | 4 | 50.0% | 50.0% |
| Guasto/assenza luce | 9 | 0 | 9 | 0.0% | 100.0% |
| Cantiere | 3 | 1 | 2 | 33.3% | 66.7% |
| Contatore/POD/PDR tecnico | 86 | 22 | 64 | 25.6% | 74.4% |

### Multi-label Subcluster (conteggio reale con overlap)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 7 | 2 | 5 | 28.6% | 71.4% |
| Voltura | 12 | 2 | 10 | 16.7% | 83.3% |
| Allaccio/nuovo contatore | 11 | 6 | 5 | 54.5% | 45.5% |
| Guasto/assenza luce | 15 | 1 | 14 | 6.7% | 93.3% |
| Cantiere | 5 | 2 | 3 | 40.0% | 60.0% |
| Contatore/POD/PDR tecnico | 106 | 28 | 78 | 26.4% | 73.6% |

## Rank 3 | Bolletta alta o importo anomalo (IVR-02)
- Totale associati: **195**
- Successful: **45**
- Non successful: **150**
- Negativi caricati (50% positivi): **22**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank3_ivr02_primary_macrocluster_counts_v2.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank3_ivr02_primary_subcluster_counts_v2.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank3_ivr02_multilabel_subcluster_counts_v2.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank3_ivr02_subcluster_overlap_matrix_v2.csv`
- Transcript (positivi + negativi 50%): `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank3_ivr02_transcripts_positivi_all_negativi50_v2.txt`

### Primary Macro Cluster (assegnazione unica)
| Macro cluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Costo/importi | 101 | 25 | 76 | 24.8% | 75.2% |
| Recapito e canali | 24 | 7 | 17 | 29.2% | 70.8% |
| Reclamo e contestazione | 1 | 0 | 1 | 0.0% | 100.0% |
| Verifica tecnica fattura | 69 | 13 | 56 | 18.8% | 81.2% |

### Primary Subcluster (assegnazione unica)
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 101 | 25 | 76 | 24.8% | 75.2% |
| Contestazione/reclamo | 1 | 0 | 1 | 0.0% | 100.0% |
| Mancata ricezione bolletta/canale | 24 | 7 | 17 | 29.2% | 70.8% |
| Verifica conguaglio/letture | 69 | 13 | 56 | 18.8% | 81.2% |

### Multi-label Subcluster (conteggio reale con overlap)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 114 | 29 | 85 | 25.4% | 74.6% |
| Contestazione/reclamo | 4 | 3 | 1 | 75.0% | 25.0% |
| Mancata ricezione bolletta/canale | 49 | 15 | 34 | 30.6% | 69.4% |
| Verifica conguaglio/letture | 136 | 28 | 108 | 20.6% | 79.4% |

## Rank 1 + Rank 5 | Cambio fornitore rapido + Preventivo/confronto (IVR-08 + IVR-03)
- Totale associati: **44**
- Successful: **17**
- Non successful: **27**
- Negativi caricati (50% positivi): **8**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank1plus5_ivr08_ivr03_primary_macrocluster_counts_v2.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank1plus5_ivr08_ivr03_primary_subcluster_counts_v2.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank1plus5_ivr08_ivr03_multilabel_subcluster_counts_v2.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank1plus5_ivr08_ivr03_subcluster_overlap_matrix_v2.csv`
- Transcript (positivi + negativi 50%): `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v2_reflection/rank1plus5_ivr08_ivr03_transcripts_positivi_all_negativi50_v2.txt`

### Primary Macro Cluster (assegnazione unica)
| Macro cluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intent combinato high-intent | 17 | 7 | 10 | 41.2% | 58.8% |
| Intent confronto economico | 27 | 10 | 17 | 37.0% | 63.0% |
| Intent preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Intent switching | 0 | 0 | 0 | 0.0% | 0.0% |

### Primary Subcluster (assegnazione unica)
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 17 | 7 | 10 | 41.2% | 58.8% |
| Cambio esplicito gestore | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta spesa annuale/quanto pago | 0 | 0 | 0 | 0.0% | 0.0% |
| Confronto risparmio/offerta | 27 | 10 | 17 | 37.0% | 63.0% |

### Multi-label Subcluster (conteggio reale con overlap)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 20 | 9 | 11 | 45.0% | 55.0% |
| Cambio esplicito gestore | 14 | 6 | 8 | 42.9% | 57.1% |
| Richiesta preventivo | 7 | 4 | 3 | 57.1% | 42.9% |
| Richiesta spesa annuale/quanto pago | 2 | 2 | 0 | 100.0% | 0.0% |
| Confronto risparmio/offerta | 29 | 10 | 19 | 34.5% | 65.5% |

