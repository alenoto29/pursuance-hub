# Clipping CRM board

## Why

The current Clip desk combines a task list, a campaign queue, a long clip feed and an inbox. It does not give Alessandro a quick, trustworthy view of which local duration profile is working, which clips are ready for review, what is blocked, or what must happen before a clip can be posted. The current long-running job also updates its visible progress too coarsely to support decisions while away from the Mac.

## What changes

- Turn the local Clip desk into a campaign-first operations board with a concise live overview, four sequential duration-profile worker cards, and a clip pipeline from candidate through review, approval, publishing and payout tracking.
- Persist explicit per-profile progress and timestamps and refresh the board from the local server, without claiming activity that the worker has not reported.
- Give each clip one place for preview, profile, campaign rules, review state, publishing URL/date and platform performance/payout values.
- Surface blockers and approval requests prominently, keeping export and external publishing behind a human decision.
- Add an account/setup checklist for the current campaign, including publishing account, campaign compliance, payout details and private remote access.

## Non-goals

- No automatic login, account creation, clip upload, post scheduling, campaign submission, view boosting or engagement manipulation.
- No public internet exposure; remote viewing remains a separate private Tailscale setup.
- No parallel model inference on the 16 GB Mac. Four duration profiles remain independent work lanes but run sequentially through the single local model.
- No Instagram-native monetization assumptions. Campaign payout is tracked separately from platform eligibility.

## Success criteria

- From the first screen, Alessandro can distinguish idle, queued, running, review-needed, blocked and failed profile/clip work, with last update and next action.
- Profile progress is persisted and remains accurate after page reload or worker restart.
- Clips can be filtered by campaign, target duration and production/publishing state; each preview links to its review and performance record.
- An unreviewed clip cannot be exported or marked as published.
- Existing local campaign data and previews remain readable and are migrated without losing review, metrics, tasks or inbox history.
