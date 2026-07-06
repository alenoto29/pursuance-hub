---
name: grill-me
description: Interview the user relentlessly about a plan, design, or chosen report insights until reaching shared understanding, resolving each branch of the decision tree. Use when user wants to stress-test a plan, get grilled on their design, lock the focus of chosen report insights, or mentions "grill me".
---

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

Ask the questions one at a time.

If a question can be answered by exploring the codebase, explore the codebase instead.

## Report insights focus mode

When grilling to lock the focus of report insights chosen by the user:

- For each insight the user chose, asking 5 questions first is mandatory.
- If you do not have at least 96% understanding of the user's intention for that insight, keep asking until you reach it.
- One question at a time, recommended answer each, before moving to the next insight.

<!--
REPO SOURCE-OF-TRUTH for the global grill-me skill.
The Skill tool loads from ~/.claude/skills/grill-me/SKILL.md (machine-specific, outside repo).
Install once per laptop:  cp personal/skills/grill-me/SKILL.md ~/.claude/skills/grill-me/SKILL.md
Base = verbatim Matt Pocock (mattpocock/skills/skills/productivity/grill-me) + report focus mode.
Used as step 3b of the report-writer pipeline (work/seo/new-off-page/.../PR/report-writer/CLAUDE.md).
-->
