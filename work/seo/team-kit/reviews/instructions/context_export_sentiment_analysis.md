# Context Export - Sentiment Analysis (MD Focus)

## 1) Obiettivo di questo export
Riassumere il contesto operativo attuale con focus su:
1. guida `md` per il voto sentiment dei commenti
2. collegamento alla formula complessiva solo come spiegazione metodologica
3. parametri e convenzioni oggi in uso
4. file già prodotti e loro ruolo

## 2) File MD principali da usare

### A) Guida sentiment (file principale)
- `instructions/linee_guida_sentiment_fornitori.md`
- Focus: assegnazione `s_i` del singolo commento (`-1` a `+1`)
- Contiene:
  1. scala di voto sentiment
  2. lessico positivo/negativo
  3. regole su negazioni, avversative (`ma/però`), casi misti
  4. pattern prioritari emersi da audit
  5. errori comuni da evitare

### B) Spiegazione formula complessiva
- `instructions/metodo_punteggio_commenti_spiegazione_estesa.md`
- Focus: come il sentiment entra nel punteggio finale
- Contiene:
  1. `q_i`, `r_i`, `w_i`
  2. aggregazione cluster e overall
  3. robustezza (`lambda`)

## 3) Convenzioni sentiment correnti (singolo commento)

### 3.1 Variabile sentiment
- `s_i` in `[-1,+1]`
- Label consigliate:
  1. positivo se `s_i > 0.15`
  2. negativo se `s_i < -0.15`
  3. neutro altrimenti

### 3.2 Scala pratica suggerita
1. `+1.00` positivo molto forte
2. `+0.70` positivo forte
3. `+0.40` positivo moderato
4. `+0.20` positivo lieve
5. `0.00` neutro
6. `-0.20` negativo lieve
7. `-0.40` negativo moderato
8. `-0.70` negativo forte
9. `-1.00` negativo molto forte

### 3.3 Pattern prioritari (da audit)
Applicare prima questi pattern, poi il lessico generale.
1. `tutto ok` + `grande vantaggio` + beneficio concreto -> positivo (`+0.30` a `+0.60`)
2. `spendo meno della metà` -> positivo forte (`+0.60` a `+0.90`)
3. `cambia oggi senza pensarci` / call-to-action forte -> positivo (`+0.40` a `+0.70`)
4. `non il massimo della trasparenza` (con contesto prezzi/IVA) -> negativo moderato/forte (`-0.45` a `-0.75`)
5. dubbi forti su claim credibilità -> negativo moderato (`-0.40` a `-0.70`)
6. `miglior fornitore` / elogio assoluto -> positivo forte (`+0.70` a `+1.00`)

### 3.4 Casi misti pro+contro
Esempio: "mi sono trovato bene ma sono passato a X per tariffe"
1. non classificare come positivo forte
2. usare vicino al neutro, spesso lieve negativo (`-0.20` a `-0.05`)
3. se prevale elogio reale senza critica operativa, possibile lieve positivo (`+0.05` a `+0.20`)

## 4) Collegamento con formula complessiva (solo spiegazione)
Il sentiment non è il punteggio finale: è l'input principale che viene poi pesato.

Passaggi logici:
1. assegno `s_i` (sentiment)
2. assegno qualità `q_i` e recenza `r_i`
3. calcolo peso commento `w_i`
4. aggrego in `mu_k` per cluster
5. applico robustezza e ottengo score cluster/finale

Versione formula usata nelle ultime analisi comparative:
1. `w_i = 0.35 + 0.45*q_i + 0.20*r_i`
2. `Bonus_k_raw = 2.5 + 2.5*mu_k`
3. `lambda_k = n_k/(n_k+10)`
4. `Bonus_k = lambda_k*Bonus_k_raw + (1-lambda_k)*2.5`
5. `Score_k = 5 + Bonus_k`

Nota: questa parte è qui solo per contesto. La guida sentiment resta separata e indipendente.

## 5) Dataset e file di lavoro usati

### Dataset commenti (clusterizzati)
1. `data/clustered/octopus_commenti_master_backup_per_cluster.md`
2. `data/clustered/commenti_enel_cluster.md`
3. `data/clustered/plenitude_commenti_cluster.md`
4. `data/clustered/sorgenia_commenti_cluster.md`

### Output principali già generati
1. `runs/octopus/sentiment/octopus_sentiment_scores_with_comments.xlsx`
   - contiene commenti Octopus con score sentiment e colonne review
2. `runs/octopus/sentiment/octopus_sentiment_scores_revised_v2.xlsx`
   - contiene old vs new score su Octopus (revalutazione pattern)
3. `experiments/formula-tests/analisi_new_method_4brand_B2_5_m10.md`
   - confronto 4 brand con metodo corrente
4. `instructions/linee_guida_sentiment_fornitori.md`
   - guida operativa sentiment (file di riferimento)

## 6) Decisioni metodologiche già emerse
1. Il sentiment del singolo commento deve essere separato da qualità/recenza.
2. I falsi neutri sono un problema ricorrente (varianti linguistiche e pattern impliciti).
3. I casi misti vanno tenuti vicino allo zero, non agli estremi.
4. Le regole pattern-based aiutano a correggere errori sistematici del lessico puro.

## 7) Limiti noti
1. lessico statico può perdere sfumature (ironia, contesto implicito)
2. rischio mismatch su varianti morfologiche se il dizionario non viene aggiornato
3. con pochi commenti servono regole conservative nella fase di aggregazione

## 8) Uso consigliato da ora
1. usare `linee_guida_sentiment_fornitori.md` come standard per `s_i`
2. fare revisione manuale dei casi borderline (`|s_i|` tra `0.05` e `0.25`)
3. tracciare override in excel (`override_score`, `review_note`)
4. aggiornare periodicamente dizionario e pattern dalla casistica reale

## 9) Quick start operativo
1. apri `runs/octopus/sentiment/octopus_sentiment_scores_revised_v2.xlsx`
2. controlla `delta` e note nei casi modificati
3. aggiorna la guida sentiment se emergono nuovi pattern
4. solo dopo, ricalcola formula aggregata

---
Export creato il 2026-05-14 (Europe/Madrid) con focus su contesto MD per sentiment analysis.
