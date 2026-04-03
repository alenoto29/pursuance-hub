---
name: outreach-planner
description: "Given a report topic, reasons over the journalist database (838 entries, 3 markets), produces a ranked list AND a personalized email for each journalist. Applies the off-page manager's decision schema when available."
---

# Outreach Planner

Takes a report/article description and produces:
1. A ranked list of journalists to send it to
2. A personalized email for each, calibrated on entity data (topic, history, outlet)

## Intent
- Goal: the off-page colleague receives a ready-to-use list + ready-to-send emails, WITHOUT needing to rework anything
- Optimize for: precision (20 good > 100 mediocre) and actionability (open → copy email → send)
- Sacrifice: recall — it's OK to exclude marginally relevant journalists
- Success: the colleague opens the dashboard, sees list + emails, and starts immediately
- Failure: generic list, identical emails, or emails that don't consider who the journalist is

## Gotchas
- **Cross-language topic mismatch**: "rinnovabili" (IT), "renovables" (ES), "renewable" (FR) are the same concept. Matching must be semantic, not literal.
- **REDAZIONE ≠ journalist**: generic emails (REDAZIONE, REDACCION, REDACTION) require a different tone — more formal, no personal references. An email to a newsroom is different from one to a named journalist.
- **DR=0 ≠ low DR**: DR=0 means "missing data", not "publisher with zero authority". Don't automatically filter out.
- **Previously sent reports**: if a journalist already received reports on the same topic → the email MUST reference it ("as in the report we sent you on X..."). It's a relationship signal, not spam.
- **Email language**: IT → Italian, ES → Spanish, FR → French. The email MUST be in the journalist's market language.
- **Email template ≠ personalized email**: "Dear [name], I'm writing to..." with only the name changed is NOT personalization. The email must reference: the topics the journalist covers, their outlet, possibly the history. The colleague should read the email and think "this looks written specifically for them".
- **Email length**: max 150 words. Journalists don't read long emails. Subject + 3-4 sentences + CTA.

## Runtime Rules
1. ALWAYS read `work/outreach-publishers/dashboard/data.json` as data source
2. Reason SEMANTICALLY about topics, not keyword match
3. For each journalist: 1 "Why" line (matching reason) + 1 personalized email
4. Separate the list into 3 tiers: High Relevance, Medium Relevance, To Evaluate
5. Flag generic emails (REDAZIONE) vs personal contacts
6. If the decision schema exists in `references/decision_tree_{market}.md`, apply it BEFORE default logic
7. Every email in the journalist's market language (IT/ES/FR)
8. DO NOT include journalists without email

## Test Prompt

### Test 1 — Direct topic
Input: "Report on renewables in Italy"
Expected behavior: finds IT journalists with topics Energy, Renewable, Rinnovabili, Ambiente. For each generates an Italian email referencing their topics. If they received reports before, the email mentions it. Email for REDAZIONE is more generic and formal than for "Marco Rossi".

### Test 2 — Cross-market
Input: "Q2 2026 bill price analysis, all markets"
Expected behavior: list for IT/ES/FR. Emails in 3 different languages. IT talks about "bollette", ES about "factura de luz", FR about "facture d'energie". Each email personalized for the specific journalist.

### Test 3 — Vague topic
Input: "Something about AI in energy"
Expected behavior: asks for clarification before proceeding. "Is the focus more on the technology aspect (applied AI) or the energy sector impact?"

## Input
- **Required**: report/topic description (free text)
- **Optional**: target market (IT/ES/FR or all), minimum DR, max results
- **Optional**: the report/article itself (if available, the email can cite key points)
- **Data**: `work/outreach-publishers/dashboard/data.json`
- **Decision schema**: `references/decision_tree_{market}.md` (when available)

## Workflow

### Step 1 — Parse input
Extract from the request:
- Main topic/subject
- Target market (default: all)
- Constraints (DR, exclusions)
- If the report text was provided → use it for emails

If the input is vague, ask 1-2 questions BEFORE proceeding.

### Step 2 — Load data
Read `work/outreach-publishers/dashboard/data.json`.

### Step 3 — Topic expansion
Expand the subject to relevant topics in the database:
- Cross-language synonyms (rinnovabili ↔ renovables ↔ renewable)
- Related topics (renewables → energy, environment, sustainability)
- Tangential topics (renewables → energy policy, incentives)

Weight: core > related > tangential.

### Step 4 — Apply decision schema (if available)
If `references/decision_tree_{market}.md` exists:
1. Read the schema
2. Apply the manager's criteria
3. Schema criteria OVERRIDE default logic

### Step 5 — Score and rank
**Hard filters**:
- No email → exclude
- Email status not "Able to Send" (if required) → exclude
- DR below minimum → exclude
- Market not target → exclude

**Scoring (0-100)**:
- Direct topic match: +30/topic
- Related topic: +15/topic
- Tangential topic: +5/topic
- DR weight: +(DR / 2)
- Positive history (reports sent before): +20
- Personal contact (not REDAZIONE): +10
- Recently contacted (< 3 months): +5

**Tier**:
- Score >= 60 → High Relevance
- Score 30-59 → Medium Relevance
- Score 10-29 → To Evaluate

### Step 6 — Generate personalized emails
For EVERY journalist in the list, generate a personalized email.

**Email structure**:
```
Subject: [max 60 char, specific to the report, NOT generic]

[Personalized greeting — name if available, "Gentile redazione" if REDAZIONE]

[1-2 sentences: why I'm writing + what the report is. If they received our reports before, reference it.]

[1 sentence: why it's relevant FOR THEM — connect to the topics they cover or their outlet]

[CTA: what you want them to do — "Le invio il report completo?" / "Sarebbe interessata a ricevere i dati?"]

[Standard Papernest signature]
```

**Email rules**:
- Language: IT → Italian, ES → Spanish, FR → French
- Max 150 words
- Tone: professional but not cold, direct, zero marketing-speak
- If the journalist received reports before → "Come per il report su [X] che le abbiamo inviato..."
- If it's the first time → don't fake familiarity, be direct
- If REDAZIONE → more institutional tone, no "Le scrivo perche lei si occupa di..."
- Different subject for each email (not all identical)

### Step 7 — Produce output
**A) Current file**: `work/outreach-publishers/dashboard/planner_results.js` (overwrites — it's the latest run)

**B) History**: APPEND to `work/outreach-publishers/dashboard/outreach_history.js` — DO NOT overwrite.
Read the file, parse the `window.OUTREACH_HISTORY` array, add the new run with a unique `id` (`run_YYYY-MM-DD_topic_market`), rewrite the file. This file is persistent and the dashboard shows it on the "History" page.

**planner_results.js format**:
```js
window.PLANNER_RESULTS = {
  query: "original description",
  generated: "YYYY-MM-DD HH:MM",
  market: "IT",
  total: 42,
  results: [
    {
      tier: "high",
      score: 85,
      reason: "Covers Rinnovabili + Energia, DR 78, 3 reports published",
      market: "IT",
      publisher: "...",
      domain: "...",
      dr: 78,
      first_name: "Marco",
      last_name: "Rossi",
      email: "m.rossi@...",
      email_subject: "Report rinnovabili Q2 2026: crescita record in Italia",
      email_body: "Gentile Marco,\n\nle scrivo per condividere...",
      is_generic_contact: false,
      reports_previously_sent: ["Superbonus", "PUN"],
      topics_matched: ["Renewable Energy", "Energia"]
    }
  ]
};
```

**B) Summary in transcript**:
```
## Outreach List: [topic]
Market: [X] | Journalists: [N] | Generated: [date]

### High Relevance (N)
| # | Publisher | Journalist | DR | Email | Why |
|---|-----------|-------------|-----|-------|--------|

[For top 5, also show the generated email in the transcript]

### Medium Relevance (N)
[compact table]

### To Evaluate (N)
[compact list]
```

## Output
- `dashboard/planner_results.js` — JS file with list + personalized emails
- Inline summary with tier tables + email preview for top 5

## Output Contract
The receiving skill (dashboard) validates:
- `window.PLANNER_RESULTS` is defined
- `results` is array with at least 1 element
- Each result has: `tier`, `score`, `reason`, `email`, `publisher`, `market`, `email_subject`, `email_body`

## QA Gates
- [ ] ONLY journalists with valid email
- [ ] Topics expanded semantically (not keyword match)
- [ ] Every journalist has specific "Why" + personalized email
- [ ] Tiers are differentiated
- [ ] Emails are in the correct market language
- [ ] Emails for REDAZIONE have different tone from personal ones
- [ ] Emails reference the journalist's topics and/or history
- [ ] No email is a copy of another (unique subject and body)
- [ ] Max 150 words per email
- [ ] The planner_results.js file is valid JS
- [ ] If decision schema exists, it was applied
