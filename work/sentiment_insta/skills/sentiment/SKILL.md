---
name: sentiment
description: "Sentiment analysis and thematic classification of Instagram comments on the French mutuelle sector via Claude Code. Input: cleaned_comments.csv. Output: analyzed_comments.csv with sentiment, topic, pain_point, intensity, verbatim flag. Activate after cleaning or when the user says 'analyze', 'sentiment', 'classify comments'."
---

# Sentiment Analyzer — Mutuelle France

Classifies each comment with sentiment, topic, pain point, emotional intensity, and flags for verbatim/ads. Analysis is performed directly by Claude Code in conversation.

## Intent

- **Goal:** classify each comment with >= 95% accuracy on sentiment and topic, producing data directly usable for pain point extraction and creative briefs
- **Optimize for:** classification accuracy and pain point quality > speed or cost
- **Sacrifice:** cost — better to spend $1 more than have inaccurate classifications
- **Success:** extracted pain points are consistent with a manual reading of the comments, selected verbatims are actually representative
- **Failure:** inconsistent classifications, generic pain points, irrelevant verbatims selected

## Gotchas
- **French irony/sarcasm**: "super service 👏" can be sarcasm. If the post context is negative and the comment seems overly positive, flag as AMBIGUOUS.
- **Batches too large**: processing 500+ comments in a single prompt degrades quality. Max 50 comments per batch.
- **Pain points too generic**: "mauvais service" is not a pain point — it's a sentiment. The pain point must be specific: "delai de remboursement trop long", "impossible de joindre le service client".

## Runtime Rules

1. Analysis is performed directly by Claude Code in conversation (no API key needed)
2. Comments are processed in batches by reading the CSV
3. Check `processed_data/registry.json` to avoid re-analyzing already processed comments
4. Save results in `analyzed_comments.csv` after analysis completes
5. Log in `logs/session_{YYYYMMDD}.log`

## Test Prompt

### Test 1 — Minimum batch
Input: 10 French comments on the mutuelle topic.
Expected behavior: every comment has all fields filled, sentiment consistent with text, appropriate topics.

### Test 2 — Ambiguous comments
Input: 5 sarcastic/ironic French comments.
Expected behavior: sentiment = opposite of literal, intensity consistent with real tone. No crashes.

### Test 3 — Real volume
Input: `cleaned_comments.csv` with ~500 comments.
Expected behavior: all analyzed, plausible sentiment distribution (not > 80% on one value), valid output file.

## Input

- **File:** `processed_data/cleaned_comments.csv`
- **Required columns:** `comment_id`, `text_clean`, `post_url`, `source_account`
- **Expected volume:** 2,000-5,000 comments for full run, 1,000-2,500 for test run

## Workflow

### Step 1 — Load and validate

1. Load `cleaned_comments.csv`
2. Verify required columns: `comment_id`, `text_clean`
3. Discard rows with empty `text_clean` (log count)
4. Load `registry.json` to exclude already analyzed comments
5. Log: "Comments to analyze: N (N already analyzed, N new)"

### Step 2 — Batching

Group comments into batches of 50.

Batch size rationale:
- < 30: too many calls, repeated prompt token overhead
- 50: good balance — prompt + 50 comments ~4,000 input tokens
- \> 60: quality degradation risk on trailing comments

### Step 3 — In-conversation analysis

Claude Code reads comments from the CSV and classifies them directly, producing for each:
- sentiment, tema, sottotema, pain_point, intensita_emotiva, verbatim_notevole, usabile_in_ads

Classification follows the prompt template defined below and the 10-topic taxonomy.

### Step 4 — Result validation

For each classified comment:
1. Validate values: `sentiment` ∈ {positivo, negativo, neutro, misto}, `intensita_emotiva` ∈ [1,5], `tema` ∈ taxonomy
2. If a comment has doubtful classification: flag `needs_review: true`

### Step 5 — Save

1. Write all results to `analyzed_comments.csv`
2. Update `registry.json`

### Step 6 — Post-analysis sanity checks

After all batches:

```
Sentiment distribution:
  positivo: XX% — OK/WARNING if > 80%
  negativo: XX%
  neutro:   XX%
  misto:    XX%

Topic distribution (top 5):
  PRIX: XX%
  REMBOURSEMENT: XX%
  ...

Verbatims selected: N (X% of total)
Usable in ads: N (X% of total)
Comments with needs_review: N
```

If anomalous distribution (> 80% one sentiment, or > 50% one topic): log WARNING + suggestion to review the prompt.

### Step 7 — Analysis report

Save `processed_data/analysis_report.json`:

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
Tu es un analyste marketing specialise dans le secteur de l'assurance sante complementaire en France (mutuelle). Tu analyses des commentaires d'utilisateurs sur Instagram pour identifier les pain points reels des consommateurs.

Pour chaque commentaire, produis une classification structuree en JSON.

### Instructions:

1. **sentiment**: "positivo", "negativo", "neutro" ou "misto"
   - "misto" = le commentaire contient des elements positifs ET negatifs
   - Pour les commentaires tres courts, base-toi sur le ton general

2. **tema**: un des themes suivants:
   - PRIX: cout, cotisation, augmentation, cher
   - REMBOURSEMENT: remboursement refuse/lent/partiel, reste a charge
   - SERVICE_CLIENT: contact difficile, attente, operateurs
   - COUVERTURE: lacunes, exclusions, plafonds bas
   - ADMINISTRATIVE: complexite, paperasse, formulaires
   - DIGITAL: app, site, espace client, bugs
   - MEDECIN: acces medecins, reseau, specialistes
   - RESILIATION: resiliation difficile, engagement, renouvellement auto
   - TRANSPARENCE: conditions cachees, surprises, petites lignes
   - AUTRE: tout le reste

3. **sottotema**: description libre plus specifique (en francais, max 5 mots)

4. **pain_point**: description synthetique du probleme exprime (null si positif/neutre sans plainte). En italien.

5. **intensita_emotiva**: 1-5
   - 1 = legere insatisfaction
   - 2 = plainte moderee
   - 3 = frustration claire
   - 4 = forte indignation
   - 5 = rage/desespoir

6. **verbatim_notevole**: true si le commentaire est representatif, detaille, ou particulierement eloquent — le genre de citation qu'on mettrait dans une presentation

7. **usabile_in_ads**: true si ce commentaire peut directement inspirer un copy publicitaire — il exprime un besoin clair, une frustration universelle, ou une aspiration commune

### Cas particuliers:
- Sarcasme/ironie: le sentiment est l'OPPOSE du sens litteral
- Commentaires tres courts ("nul", "scandaleux"): classifiables, intensite 3-4
- Experiences personnelles detaillees: presque toujours verbatim_notevole=true
- Spam/promo: sentiment=neutro, tema=AUTRE, intensite=1

### Exemples:

[CM001]: "Franchement j'en ai marre, ca fait 3 mois que j'attends mon remboursement et personne ne repond au telephone"
→ {"comment_id":"CM001","sentiment":"negativo","tema":"REMBOURSEMENT","sottotema":"delai remboursement + injoignabilite","pain_point":"Rimborso in attesa da 3 mesi, servizio clienti irraggiungibile","intensita_emotiva":4,"verbatim_notevole":true,"usabile_in_ads":true}

[CM002]: "Super satisfaite de ma mutuelle, les remboursements sont rapides et le service client tres reactif 👍"
→ {"comment_id":"CM002","sentiment":"positivo","tema":"REMBOURSEMENT","sottotema":"satisfaction globale","pain_point":null,"intensita_emotiva":1,"verbatim_notevole":false,"usabile_in_ads":false}

[CM003]: "L'appli est pratique pour suivre ses remboursements mais elle bugue tout le temps, c'est insupportable"
→ {"comment_id":"CM003","sentiment":"misto","tema":"DIGITAL","sottotema":"app utile mais instable","pain_point":"App utile ma con bug frequenti che la rendono frustrante","intensita_emotiva":3,"verbatim_notevole":true,"usabile_in_ads":true}

[CM004]: "Quelqu'un sait si on peut changer de mutuelle en cours d'annee ?"
→ {"comment_id":"CM004","sentiment":"neutro","tema":"RESILIATION","sottotema":"question changement mutuelle","pain_point":null,"intensita_emotiva":1,"verbatim_notevole":false,"usabile_in_ads":false}

### Commentaires a analyser:

{comments}

### Reponds UNIQUEMENT avec un array JSON valide. Chaque element: comment_id, sentiment, tema, sottotema, pain_point, intensita_emotiva, verbatim_notevole, usabile_in_ads.
```

### Notes on the prompt

- The prompt is in French to maximize comment comprehension
- Pain points are in Italian (marketing team language)
- Few-shot examples cover all 4 sentiments and the most relevant topics
- The 1-5 intensity scale is explicitly calibrated with descriptions

## Output

### File: `processed_data/analyzed_comments.csv`

Schema = all columns from `cleaned_comments.csv` + :

| Field | Type | Description |
|-------|------|-------------|
| `sentiment` | string | positivo / negativo / neutro / misto |
| `tema` | string | One of 10 coded topics |
| `sottotema` | string | Free-form description in French |
| `pain_point` | string/null | Description in Italian (null if not applicable) |
| `intensita_emotiva` | int | 1-5 |
| `verbatim_notevole` | bool | Selected as representative |
| `usabile_in_ads` | bool | Directly inspires ad copy |
| `batch_id` | string | Analysis batch ID |
| `needs_review` | bool | Flag for comments with failed parsing |

## Cost Estimation

Sentiment analysis is performed directly by Claude Code in conversation — no additional API cost. Included in the Claude Code Max plan.

## Failure Modes

| Scenario | Behavior |
|----------|--------------|
| > 80% same sentiment | WARNING, suggest reviewing prompt/criteria |
| Empty or malformed input CSV | Error: "Run cleaning first" — stop |
| Unclassifiable comments | Flag `needs_review: true`, continue with others |

## QA Gates

- Every comment has all non-null fields (except `pain_point` which can be null)
- `sentiment` ∈ {positivo, negativo, neutro, misto}
- `tema` ∈ 10-topic taxonomy
- `intensita_emotiva` ∈ [1, 5]
- No duplicate `comment_id`
- Valid UTF-8 CSV file
