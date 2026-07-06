# Reflection V3 (coerente col file precedente + accuratezza aumentata)

Dataset: `/Users/alessandro.noto/Desktop/nuovotranscript.csv`

Coerenza: stessi denominatori base del run precedente (associazione in apertura con keyword literal).
Accuratezza aumentata: primary intent-first + multi-label + overlap matrix.

## Rank 2 | Voltura, subentro, allaccio e guasti (IVR-04)
- Totale associati: **80**
- Successful: **19**
- Non successful: **61**
- Negativi caricati (50% positivi): **9**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank2_ivr04_primary_macrocluster_counts_v3.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank2_ivr04_primary_subcluster_counts_v3.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank2_ivr04_multilabel_subcluster_counts_v3.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank2_ivr04_subcluster_overlap_matrix_v3.csv`
- Transcript file: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank2_ivr04_transcripts_positivi_all_negativi50_v3.txt`

### Primary Macro Cluster
| Macro | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cantiere/B2B | 3 | 1 | 2 | 33.3% | 66.7% |
| Dati tecnici identificativi | 45 | 11 | 34 | 24.4% | 75.6% |
| Guasti tecnici | 8 | 0 | 8 | 0.0% | 100.0% |
| Operazioni contrattuali | 23 | 7 | 16 | 30.4% | 69.6% |
| Altro | 1 | 0 | 1 | 0.0% | 100.0% |

### Primary Subcluster
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 3 | 0 | 3 | 0.0% | 100.0% |
| Voltura | 11 | 2 | 9 | 18.2% | 81.8% |
| Allaccio/nuovo contatore | 9 | 5 | 4 | 55.6% | 44.4% |
| Guasto/assenza luce | 8 | 0 | 8 | 0.0% | 100.0% |
| Cantiere | 3 | 1 | 2 | 33.3% | 66.7% |
| Contatore/POD/PDR tecnico | 45 | 11 | 34 | 24.4% | 75.6% |
| Altro in apertura | 1 | 0 | 1 | 0.0% | 100.0% |

### Multi-label Subcluster (reflection anti-shadowing)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 7 | 2 | 5 | 28.6% | 71.4% |
| Voltura | 12 | 2 | 10 | 16.7% | 83.3% |
| Allaccio/nuovo contatore | 11 | 6 | 5 | 54.5% | 45.5% |
| Guasto/assenza luce | 14 | 1 | 13 | 7.1% | 92.9% |
| Cantiere | 5 | 2 | 3 | 40.0% | 60.0% |
| Contatore/POD/PDR tecnico | 64 | 17 | 47 | 26.6% | 73.4% |

## Rank 3 | Bolletta alta o importo anomalo (IVR-02)
- Totale associati: **116**
- Successful: **30**
- Non successful: **86**
- Negativi caricati (50% positivi): **15**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank3_ivr02_primary_macrocluster_counts_v3.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank3_ivr02_primary_subcluster_counts_v3.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank3_ivr02_multilabel_subcluster_counts_v3.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank3_ivr02_subcluster_overlap_matrix_v3.csv`
- Transcript file: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank3_ivr02_transcripts_positivi_all_negativi50_v3.txt`

### Primary Macro Cluster
| Macro | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Costo/importi | 110 | 27 | 83 | 24.5% | 75.5% |
| Recapito e canali | 4 | 2 | 2 | 50.0% | 50.0% |
| Reclamo e contestazione | 0 | 0 | 0 | 0.0% | 0.0% |
| Verifica tecnica fattura | 0 | 0 | 0 | 0.0% | 0.0% |
| Altro | 2 | 1 | 1 | 50.0% | 50.0% |

### Primary Subcluster
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 110 | 27 | 83 | 24.5% | 75.5% |
| Contestazione/reclamo | 0 | 0 | 0 | 0.0% | 0.0% |
| Mancata ricezione bolletta/canale | 4 | 2 | 2 | 50.0% | 50.0% |
| Verifica conguaglio/letture | 0 | 0 | 0 | 0.0% | 0.0% |
| Altro in apertura | 2 | 1 | 1 | 50.0% | 50.0% |

### Multi-label Subcluster (reflection anti-shadowing)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 114 | 29 | 85 | 25.4% | 74.6% |
| Contestazione/reclamo | 3 | 3 | 0 | 100.0% | 0.0% |
| Mancata ricezione bolletta/canale | 25 | 9 | 16 | 36.0% | 64.0% |
| Verifica conguaglio/letture | 4 | 1 | 3 | 25.0% | 75.0% |

## Rank 1 + Rank 5 | Cambio fornitore rapido + Preventivo/confronto (IVR-08 + IVR-03)
- Totale associati: **34**
- Successful: **14**
- Non successful: **20**
- Negativi caricati (50% positivi): **7**
- Primary macro CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank1plus5_ivr08_ivr03_primary_macrocluster_counts_v3.csv`
- Primary sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank1plus5_ivr08_ivr03_primary_subcluster_counts_v3.csv`
- Multi-label sub CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank1plus5_ivr08_ivr03_multilabel_subcluster_counts_v3.csv`
- Overlap matrix CSV: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank1plus5_ivr08_ivr03_subcluster_overlap_matrix_v3.csv`
- Transcript file: `/Users/alessandro.noto/Documents/New project/outputs_multi_agent_ivr/nuovotranscript_rank_analysis_v3_reflection_consistent/rank1plus5_ivr08_ivr03_transcripts_positivi_all_negativi50_v3.txt`

### Primary Macro Cluster
| Macro | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intent combinato high-intent | 17 | 7 | 10 | 41.2% | 58.8% |
| Intent confronto economico | 17 | 7 | 10 | 41.2% | 58.8% |
| Intent preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Intent switching | 0 | 0 | 0 | 0.0% | 0.0% |

### Primary Subcluster
| Subcluster | Total | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 17 | 7 | 10 | 41.2% | 58.8% |
| Cambio esplicito gestore | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta spesa annuale/quanto pago | 0 | 0 | 0 | 0.0% | 0.0% |
| Confronto risparmio/offerta | 17 | 7 | 10 | 41.2% | 58.8% |

### Multi-label Subcluster (reflection anti-shadowing)
| Subcluster | Mentions | Successful | Non successful | %Succ | %Non |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 20 | 9 | 11 | 45.0% | 55.0% |
| Cambio esplicito gestore | 14 | 6 | 8 | 42.9% | 57.1% |
| Richiesta preventivo | 7 | 4 | 3 | 57.1% | 42.9% |
| Richiesta spesa annuale/quanto pago | 2 | 2 | 0 | 100.0% | 0.0% |
| Confronto risparmio/offerta | 19 | 7 | 12 | 36.8% | 63.2% |



---

# Sezione Aggiuntiva: Solo Apertura (Opening Only)

Perimetro: **solo primi 1200 caratteri del transcript** per associazione e clusterizzazione.

## Numeri per cluster/sotto-cluster con Successful vs Non successful

## Rank 2 | Voltura, subentro, allaccio e guasti (IVR-04)
- Totale associati in apertura: **80**
- Successful: **19**
- Non successful: **61**

### Cluster (Primary Macro, apertura)
| Cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cantiere/B2B | 3 | 1 | 2 | 33.3% | 66.7% |
| Dati tecnici identificativi | 45 | 11 | 34 | 24.4% | 75.6% |
| Guasti tecnici | 8 | 0 | 8 | 0.0% | 100.0% |
| Operazioni contrattuali | 23 | 7 | 16 | 30.4% | 69.6% |
| Altro | 1 | 0 | 1 | 0.0% | 100.0% |

### Sotto-cluster (Primary, apertura)
| Sotto-cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 3 | 0 | 3 | 0.0% | 100.0% |
| Voltura | 11 | 2 | 9 | 18.2% | 81.8% |
| Allaccio/nuovo contatore | 9 | 5 | 4 | 55.6% | 44.4% |
| Guasto/assenza luce | 8 | 0 | 8 | 0.0% | 100.0% |
| Cantiere | 3 | 1 | 2 | 33.3% | 66.7% |
| Contatore/POD/PDR tecnico | 45 | 11 | 34 | 24.4% | 75.6% |
| Altro in apertura | 1 | 0 | 1 | 0.0% | 100.0% |

### Sotto-cluster (Multi-label, apertura - overlap reale)
| Sotto-cluster | Mentions | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Subentro | 7 | 2 | 5 | 28.6% | 71.4% |
| Voltura | 12 | 2 | 10 | 16.7% | 83.3% |
| Allaccio/nuovo contatore | 11 | 6 | 5 | 54.5% | 45.5% |
| Guasto/assenza luce | 14 | 1 | 13 | 7.1% | 92.9% |
| Cantiere | 5 | 2 | 3 | 40.0% | 60.0% |
| Contatore/POD/PDR tecnico | 64 | 17 | 47 | 26.6% | 73.4% |

## Rank 3 | Bolletta alta o importo anomalo (IVR-02)
- Totale associati in apertura: **116**
- Successful: **30**
- Non successful: **86**

### Cluster (Primary Macro, apertura)
| Cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Costo/importi | 110 | 27 | 83 | 24.5% | 75.5% |
| Recapito e canali | 4 | 2 | 2 | 50.0% | 50.0% |
| Reclamo e contestazione | 0 | 0 | 0 | 0.0% | 0.0% |
| Verifica tecnica fattura | 0 | 0 | 0 | 0.0% | 0.0% |
| Altro | 2 | 1 | 1 | 50.0% | 50.0% |

### Sotto-cluster (Primary, apertura)
| Sotto-cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 110 | 27 | 83 | 24.5% | 75.5% |
| Contestazione/reclamo | 0 | 0 | 0 | 0.0% | 0.0% |
| Mancata ricezione bolletta/canale | 4 | 2 | 2 | 50.0% | 50.0% |
| Verifica conguaglio/letture | 0 | 0 | 0 | 0.0% | 0.0% |
| Altro in apertura | 2 | 1 | 1 | 50.0% | 50.0% |

### Sotto-cluster (Multi-label, apertura - overlap reale)
| Sotto-cluster | Mentions | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bolletta alta/importo anomalo | 114 | 29 | 85 | 25.4% | 74.6% |
| Contestazione/reclamo | 3 | 3 | 0 | 100.0% | 0.0% |
| Mancata ricezione bolletta/canale | 25 | 9 | 16 | 36.0% | 64.0% |
| Verifica conguaglio/letture | 4 | 1 | 3 | 25.0% | 75.0% |

## Rank 1 + Rank 5 | Cambio fornitore rapido + Preventivo/confronto (IVR-08 + IVR-03)
- Totale associati in apertura: **34**
- Successful: **14**
- Non successful: **20**

### Cluster (Primary Macro, apertura)
| Cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Intent combinato high-intent | 17 | 7 | 10 | 41.2% | 58.8% |
| Intent confronto economico | 17 | 7 | 10 | 41.2% | 58.8% |
| Intent preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Intent switching | 0 | 0 | 0 | 0.0% | 0.0% |

### Sotto-cluster (Primary, apertura)
| Sotto-cluster | Total | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 17 | 7 | 10 | 41.2% | 58.8% |
| Cambio esplicito gestore | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta preventivo | 0 | 0 | 0 | 0.0% | 0.0% |
| Richiesta spesa annuale/quanto pago | 0 | 0 | 0 | 0.0% | 0.0% |
| Confronto risparmio/offerta | 17 | 7 | 10 | 41.2% | 58.8% |

### Sotto-cluster (Multi-label, apertura - overlap reale)
| Sotto-cluster | Mentions | Successful | Non successful | %Succ | %Non succ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cambio + preventivo | 20 | 9 | 11 | 45.0% | 55.0% |
| Cambio esplicito gestore | 14 | 6 | 8 | 42.9% | 57.1% |
| Richiesta preventivo | 7 | 4 | 3 | 57.1% | 42.9% |
| Richiesta spesa annuale/quanto pago | 2 | 2 | 0 | 100.0% | 0.0% |
| Confronto risparmio/offerta | 19 | 7 | 12 | 36.8% | 63.2% |
