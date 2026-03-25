---
name: sentiment
description: "Analisi sentiment e classificazione tematica dei commenti Instagram sul settore mutuelle francese via Claude Code. Input: cleaned_comments.csv. Output: analyzed_comments.csv con sentiment, tema, pain_point, intensità, verbatim flag. Attivare dopo il cleaning o quando l'utente dice 'analizza', 'sentiment', 'classifica i commenti'."
---

# Sentiment Analyzer — Mutuelle France

Classifica ogni commento con sentiment, tema, pain point, intensità emotiva e flag per verbatim/ads. L'analisi viene eseguita direttamente da Claude Code in conversazione.

## Intent

- **Obiettivo:** classificare ogni commento con accuratezza >= 95% su sentiment e tema, producendo dati direttamente utilizzabili per estrazione pain point e creative briefs
- **Ottimizza per:** accuratezza classificazione e qualità dei pain point estratti > velocità o costo
- **Sacrifica:** costo — meglio spendere $1 in più che avere classificazioni imprecise
- **Successo:** i pain point estratti sono coerenti con una lettura manuale dei commenti, i verbatim selezionati sono effettivamente rappresentativi
- **Fallimento:** classificazioni incoerenti, pain point generici, verbatim irrilevanti selezionati

## Gotchas
- **Ironia/sarcasmo francese**: "super service 👏" puo essere sarcasmo. Se il contesto del post e negativo e il commento sembra troppo positivo, flaggare come AMBIGUOUS.
- **Batch troppo grandi**: processare 500+ commenti in un singolo prompt degrada la qualita. Max 50 commenti per batch.
- **Pain point troppo generici**: "mauvais service" non e un pain point — e un sentiment. Il pain point deve essere specifico: "delai de remboursement trop long", "impossible de joindre le service client".

## Runtime Rules

1. L'analisi viene eseguita direttamente da Claude Code in conversazione (no API key necessaria)
2. I commenti vengono processati in batch leggendo il CSV
3. Controllare `processed_data/registry.json` per non ri-analizzare commenti già processati
4. Salvare risultati in `analyzed_comments.csv` al termine dell'analisi
5. Log in `logs/session_{YYYYMMDD}.log`

## Test Prompt

### Test 1 — Batch minimo
Input: 10 commenti francesi sul tema mutuelle.
Comportamento atteso: ogni commento ha tutti i campi compilati, sentiment coerente con il testo, temi appropriati.

### Test 2 — Commenti ambigui
Input: 5 commenti sarcastici/ironici in francese.
Comportamento atteso: sentiment = opposto del letterale, intensità coerente col tono reale. Nessun crash.

### Test 3 — Volume reale
Input: `cleaned_comments.csv` con ~500 commenti.
Comportamento atteso: tutti analizzati, distribuzione sentiment plausibile (non > 80% su un valore), file di output valido.

## Input

- **File:** `processed_data/cleaned_comments.csv`
- **Colonne richieste:** `comment_id`, `text_clean`, `post_url`, `source_account`
- **Volume atteso:** 2.000-5.000 commenti per run completa, 1.000-2.500 per test run

## Workflow

### Step 1 — Caricamento e validazione

1. Caricare `cleaned_comments.csv`
2. Verificare colonne obbligatorie: `comment_id`, `text_clean`
3. Scartare righe con `text_clean` vuoto (log count)
4. Caricare `registry.json` per escludere commenti già analizzati
5. Log: "Commenti da analizzare: N (N già analizzati, N nuovi)"

### Step 2 — Batching

Raggruppare i commenti in batch da 50.

Motivazione batch size 50:
- < 30: troppe chiamate, overhead token di prompt ripetuto
- 50: buon equilibrio — prompt + 50 commenti ~4.000 token input
- \> 60: rischio degradazione qualità sui commenti in coda

### Step 3 — Analisi in conversazione

Claude Code legge i commenti dal CSV e li classifica direttamente, producendo per ognuno:
- sentiment, tema, sottotema, pain_point, intensita_emotiva, verbatim_notevole, usabile_in_ads

La classificazione segue il prompt template definito sotto e la tassonomia dei 10 temi.

### Step 4 — Validazione risultati

Per ogni commento classificato:
1. Validare valori: `sentiment` ∈ {positivo, negativo, neutro, misto}, `intensita_emotiva` ∈ [1,5], `tema` ∈ tassonomia
2. Se un commento ha classificazione dubbia: flag `needs_review: true`

### Step 5 — Salvataggio

1. Scrivere tutti i risultati in `analyzed_comments.csv`
2. Aggiornare `registry.json`

### Step 6 — Sanity checks post-analisi

Dopo tutti i batch:

```
Distribuzione sentiment:
  positivo: XX% — OK/WARNING se > 80%
  negativo: XX%
  neutro:   XX%
  misto:    XX%

Distribuzione temi (top 5):
  PRIX: XX%
  REMBOURSEMENT: XX%
  ...

Verbatim selezionati: N (X% del totale)
Usabili in ads: N (X% del totale)
Commenti con needs_review: N
```

Se distribuzione anomala (> 80% un sentiment, o > 50% un tema): log WARNING + suggerimento di rivedere il prompt.

### Step 7 — Report di analisi

Salvare `processed_data/analysis_report.json`:

```json
{
  "total_analyzed": 4200,
  "sentiment_distribution": {"positivo": 0.25, "negativo": 0.40, "neutro": 0.20, "misto": 0.15},
  "theme_distribution": {"PRIX": 0.22, "REMBOURSEMENT": 0.18, ...},
  "avg_intensity": 3.1,
  "verbatim_selected": 87,
  "usable_in_ads": 52,
  "needs_review": 12,
  "batches_processed": 84,
  "batches_failed": 0,
  "api_cost_estimate_usd": 3.15
}
```

## Prompt Template

```
Tu es un analyste marketing spécialisé dans le secteur de l'assurance santé complémentaire en France (mutuelle). Tu analyses des commentaires d'utilisateurs sur Instagram pour identifier les pain points réels des consommateurs.

Pour chaque commentaire, produis une classification structurée en JSON.

### Instructions:

1. **sentiment**: "positivo", "negativo", "neutro" ou "misto"
   - "misto" = le commentaire contient des éléments positifs ET négatifs
   - Pour les commentaires très courts, base-toi sur le ton général

2. **tema**: un des thèmes suivants:
   - PRIX: coût, cotisation, augmentation, cher
   - REMBOURSEMENT: remboursement refusé/lent/partiel, reste à charge
   - SERVICE_CLIENT: contact difficile, attente, opérateurs
   - COUVERTURE: lacunes, exclusions, plafonds bas
   - ADMINISTRATIVE: complexité, paperasse, formulaires
   - DIGITAL: app, site, espace client, bugs
   - MEDECIN: accès médecins, réseau, spécialistes
   - RESILIATION: résiliation difficile, engagement, renouvellement auto
   - TRANSPARENCE: conditions cachées, surprises, petites lignes
   - AUTRE: tout le reste

3. **sottotema**: description libre plus spécifique (en français, max 5 mots)

4. **pain_point**: description synthétique du problème exprimé (null si positif/neutre sans plainte). En italien.

5. **intensita_emotiva**: 1-5
   - 1 = légère insatisfaction
   - 2 = plainte modérée
   - 3 = frustration claire
   - 4 = forte indignation
   - 5 = rage/désespoir

6. **verbatim_notevole**: true si le commentaire est représentatif, détaillé, ou particulièrement éloquent — le genre de citation qu'on mettrait dans une présentation

7. **usabile_in_ads**: true si ce commentaire peut directement inspirer un copy publicitaire — il exprime un besoin clair, une frustration universelle, ou une aspiration commune

### Cas particuliers:
- Sarcasme/ironie: le sentiment est l'OPPOSÉ du sens littéral
- Commentaires très courts ("nul", "scandaleux"): classifiables, intensité 3-4
- Expériences personnelles détaillées: presque toujours verbatim_notevole=true
- Spam/promo: sentiment=neutro, tema=AUTRE, intensité=1

### Exemples:

[CM001]: "Franchement j'en ai marre, ça fait 3 mois que j'attends mon remboursement et personne ne répond au téléphone"
→ {"comment_id":"CM001","sentiment":"negativo","tema":"REMBOURSEMENT","sottotema":"délai remboursement + injoignabilité","pain_point":"Rimborso in attesa da 3 mesi, servizio clienti irraggiungibile","intensita_emotiva":4,"verbatim_notevole":true,"usabile_in_ads":true}

[CM002]: "Super satisfaite de ma mutuelle, les remboursements sont rapides et le service client très réactif 👍"
→ {"comment_id":"CM002","sentiment":"positivo","tema":"REMBOURSEMENT","sottotema":"satisfaction globale","pain_point":null,"intensita_emotiva":1,"verbatim_notevole":false,"usabile_in_ads":false}

[CM003]: "L'appli est pratique pour suivre ses remboursements mais elle bugue tout le temps, c'est insupportable"
→ {"comment_id":"CM003","sentiment":"misto","tema":"DIGITAL","sottotema":"app utile mais instable","pain_point":"App utile ma con bug frequenti che la rendono frustrante","intensita_emotiva":3,"verbatim_notevole":true,"usabile_in_ads":true}

[CM004]: "Quelqu'un sait si on peut changer de mutuelle en cours d'année ?"
→ {"comment_id":"CM004","sentiment":"neutro","tema":"RESILIATION","sottotema":"question changement mutuelle","pain_point":null,"intensita_emotiva":1,"verbatim_notevole":false,"usabile_in_ads":false}

### Commentaires à analyser:

{comments}

### Réponds UNIQUEMENT avec un array JSON valide. Chaque élément: comment_id, sentiment, tema, sottotema, pain_point, intensita_emotiva, verbatim_notevole, usabile_in_ads.
```

### Note sul prompt

- Il prompt è in francese per massimizzare la comprensione dei commenti
- I pain_point sono in italiano (lingua del team marketing)
- I few-shot examples coprono tutti e 4 i sentiment e i temi più rilevanti
- La scala di intensità 1-5 è esplicitamente calibrata con descrizioni

## Output

### File: `processed_data/analyzed_comments.csv`

Schema = tutte le colonne di `cleaned_comments.csv` + :

| Campo | Tipo | Descrizione |
|-------|------|-------------|
| `sentiment` | string | positivo / negativo / neutro / misto |
| `tema` | string | Uno dei 10 temi codificati |
| `sottotema` | string | Descrizione libera in francese |
| `pain_point` | string/null | Descrizione in italiano (null se non applicabile) |
| `intensita_emotiva` | int | 1-5 |
| `verbatim_notevole` | bool | Selezionato come rappresentativo |
| `usabile_in_ads` | bool | Ispira direttamente un copy ads |
| `batch_id` | string | ID del batch di analisi |
| `needs_review` | bool | Flag per commenti con parsing fallito |

## Cost Estimation

L'analisi sentiment viene eseguita direttamente da Claude Code in conversazione — nessun costo API aggiuntivo. Incluso nel piano Claude Code Max.

## Failure Modes

| Scenario | Comportamento |
|----------|--------------|
| > 80% stesso sentiment | WARNING, suggerire review del prompt/criteri |
| CSV input vuoto o malformato | Errore: "Eseguire prima il cleaning" — stop |
| Commenti non classificabili | Flag `needs_review: true`, continuare con gli altri |

## QA Gates

- Ogni commento ha tutti i campi non-null (tranne `pain_point` che può essere null)
- `sentiment` ∈ {positivo, negativo, neutro, misto}
- `tema` ∈ tassonomia dei 10 temi
- `intensita_emotiva` ∈ [1, 5]
- Nessun `comment_id` duplicato
- File CSV valido UTF-8
