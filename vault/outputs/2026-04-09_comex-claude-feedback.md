# Claude Code — Feedback & Use Cases

## 1. Use cases (actual usage)

**Top use cases:**

- **Off-page publisher dashboard & knowledge graph** — Normalized 18 CSVs into a unified database of 2,795 journalist contacts across 1,320 publishers in 3 markets (IT/ES/FR). Interactive dashboard with 6 tabs including an explorable knowledge graph (journalists, publishers, topics, campaigns and all their connections). Already enriched 162 journalists with scraped articles and inferred topics. This allows us to craft highly personalized outreach emails for each publisher based on the specific information and connections collected about them. Next step: automated qualification ranking.

- **IVR call transcript analysis** — ~200 call center recordings analyzed through a multi-agent pipeline: one agent extracts intent patterns from transcripts, another cross-references with Google Search Console demand data, and a final one ranks the output. Result: 10 potential new IVR menu choices ranked by conversion probability, with evidence quotes from actual calls. 4 of them have already been implemented and proved profitable (CM3 > 0). Every recommendation is grounded in data — the analysis tracked how many transcripts supported each finding.

- **Sentiment analysis for energy supplier ranking** — Pipeline that scrapes real user reviews from Reddit, YouTube, X, Trustpilot, and Quora, then runs sentiment analysis via FEEL-IT (Italian BERT model for sentiment classification) to produce a score per supplier. The output feeds directly into the "Classifica Fornitori" landing page on papernest.it as social proof. Currently active on 5 suppliers (Octopus, Engie, Sorgenia, Dolomiti Energia, Eni Plenitude).

- **Bill simulator landing page** — Interactive 5-step quiz on papernest.it that estimates the user's energy bill and compares offers from 9 suppliers. Connected to a Google Sheet backend for live pricing. We also built a compact CTA version where the user completes 4 out of 5 steps, then gets redirected to the full page for the last step — this way the data loads in the background while the user finishes, and we display personalized results immediately. Recently deployed, still collecting conversion data.

**Other projects:**

- **ARERA price monitoring & content updates** — Pipeline that scrapes Italian energy market open data snapshots (~30 MB XML/CSV), compares them across time periods, and highlights what changed. Based on the analysis, Claude identifies which of our existing pages need updates and what specifically to change. The same scraping also surfaces new constants (pricing data, offer details) to import into WordPress.

- **WordPress constants weekly update** — We update WP constants (CTA blocks, pricing snippets, provider data) across hundreds of pages on a weekly basis, keeping live site content in sync with the latest market data without manual copy-pasting.

- **Supplier comparison pages ("X or Y")** — 9 SEO pages for papernest.it (e.g., "Enel o Edison?") with radar charts, real user reviews, and CTA blocks, all as WordPress-ready HTML. From scratch ~3 days/page; with Claude, all 9 in ~30 minutes with automated pre-publication SEO audit. We also created dedicated CTA components (similar to the simulator approach) to embed across other pages.

**Frequency:** daily basis — Claude runs alongside all our work throughout the day

## 2. Time & impact

- **Time saved per project:**
  - ARERA comparison: from days (n8n workflow setup) to pipeline runtime only
  - Supplier comparison pages: from ~3 days/page to ~30 min for all 9
  - Transcript analysis: from weeks of manual analyst work to one structured session
  - WP constants: from hours of manual copy-pasting to a single batch run
  BOX COSTANTI QUANTO TEMPO PER COSTANTI - MESSAGGIO JACK

## 3. "Wow" moments

- **Transcript analysis impact** — the IVR choices identified through transcript analysis contributed to reaching the highest PPs (qualified prospects) in the last 6 months. Data-driven decisions from real call patterns translated directly into business results.
- **Publisher knowledge graph** — going from 18 messy CSVs to an interactive graph where we can visually explore which journalists cover which topics, who works at the same publisher, which publishers share campaign history. A click-and-explore tool, not a static spreadsheet.
- **Pipeline reusability** — once a pipeline works (e.g., the ARERA comparator), running it again on new data is trivial. The initial investment pays off every time new data comes in.

## 4. Frictions / limits

- **Garbage in, garbage out** — when output quality was low, the root cause was always insufficient input: vague specs, missing context, unclear edge cases. We validate the final output, not every intermediate step. Claude is as good as the brief you give it. (hallucination can happen, but rarely)

## 5. Adoption & habits

- **It changed how we work.** We now think in pipelines: define the problem, write a spec, build a reusable skill, run it. Fundamentally different from doing tasks manually every time.
- **Context persistence** — every project has its full context already documented, so when we start a new task Claude has everything it needs without re-explaining the what and how each time. This alone saves significant time.
- **Spec-driven approach:** every recurring task becomes a documented "skill" with clear inputs, outputs, workflow steps, and quality gates. Reproducible and improvable over time, not ad-hoc.

## 6. Not explored (yet)

- **Tool & source integrations** — Claude can connect to multiple external tools and data sources (APIs, databases, CRMs). We haven't fully explored this yet, but the potential for automated cross-system workflows is significant.
- **Backend-dependent workflows** — building persistent tools that require a server or database beyond local scripts.

## 7. Training / support needed

- **Access to more complex problems** — the methodology works, but we're currently limited to SEO scope. Higher-impact use cases require cross-functional access.
- **Infrastructure access** — to build persistent tools beyond local scripts, some backend/infra guidance would help.
- **Use case sharing across teams** — seeing what other teams do with Claude to identify transferable patterns.

## 8. Opportunities for the company

- **If we achieved these results within the limited scope of SEO, imagine the potential when scaling this approach across teams.** The same pipeline methodology applies to RevOps (reporting), Content (auditing), Sales (lead qualification), Customer Success (call analysis).
- **The transcript analysis already proved it** — ~200 calls analyzed, 4 IVR choices implemented, profitable (CM3 > 0), highest PPs in 6 months. Running this on the full call archive quarterly could multiply the impact.
- **Permanent competitive radar** — the ARERA monitoring + publisher database + sentiment analysis stack could run continuously, not as one-off projects.
- **Claude doesn't replace people — it removes the bottleneck between "knowing what to do" and "having time to do it."** We focus on identifying the right problems; Claude accelerates the execution.
- **Important: Claude should be used as a means, not as an infallible source of truth.** The human still owns the judgment, the domain expertise, and the final validation of every output.
