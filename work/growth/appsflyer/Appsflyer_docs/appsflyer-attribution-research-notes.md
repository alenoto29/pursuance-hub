# AppsFlyer attribution research — working notes

Internal reference for continuing this analysis. Not a polished deliverable — see
`appsflyer-attribution-by-channel.docx` for the presentable version.

## Goal

Map, channel by channel and OS by OS, exactly how AppsFlyer attributes an app install
and connects it back to `ppn_id` (our internal Customer User ID) via the AppsFlyer ID
(`af_id`). Google Ads x Android was mapped first and is used as the **reference model**
— every other channel is described as a diff against it, not from scratch.

## Current deliverable

- `appsflyer-attribution-by-channel.docx` — latest version. Structure:
  - Intro: scope, referrer vs no-referrer, ATT dual-consent stats
  - Section 1 = Google Ads (reference model), with Step 1-9 subsections, each split
    Android / Apple where they differ
  - Section 2 = Meta Ads (comparison, flagged NEEDS FURTHER RESEARCH)
  - Section 3 = Apple Ads / Apple Search Ads (comparison, flagged NEEDS FURTHER RESEARCH)
  - Section 4 = Organic installs (Play Store / App Store) — confirmed, no gap
  - Section 5 = Organic SEO & owned channels / OneLink (flagged NEEDS FURTHER RESEARCH)
  - Section 6 = Offline QR codes (flagged NEEDS FURTHER RESEARCH)
  - Section 7 = Play Store Ads — confirmed identical to Google Ads, no gap
  - Glossary
- Diagrams (embedded in the doc, also standalone): `diagram_android.png` /
  `diagram_android_v2.svg`, `diagram_ios.png` / `diagram_ios_v2.svg`. Same phase
  numbering as the doc's Step 1-9. Boxes: Publisher App → Google Ads → Store →
  App (AppsFlyer SDK, + Firebase/ODM SDK on iOS) → AppsFlyer → PPN DB, plus an
  Apple/SKAdNetwork box on the iOS diagram with a separate direct arrow into
  Google Ads (bypasses AppsFlyer). Bidirectional arc uses
  `orient="auto-start-reverse"` on the arrow marker so both arrowheads point
  into their boxes.
- Build scripts (`build_*.js`, docx-js) are throwaway/regenerable, not deliverables.

## Google Ads x Android — confirmed mechanics (Step 1-9)

1. Click inside a publisher app (Search/YouTube/Display) → publisher app reads GAID
   locally via Play Services (no consent needed) → reports click + GAID to Google Ads
   over HTTP → Google generates gclid, logs {gclid, GAID, campaign} together in its
   own click log.
2. Google Ads redirects to Play Store, appending encrypted referrer (carries gclid +
   campaign params) to the install URL.
3. Play Store caches the referrer locally, tied to the package. No processing.
4. First launch: AppsFlyer SDK reads GAID (Play Services, local) and referrer
   (Play Install Referrer API, local) — both instant, no network call needed for
   either read. Generates `af_id`. Sends {af_id, GAID, referrer} to AppsFlyer's
   servers (this is the first network call in the whole flow that isn't a
   click-tracking ping).
5. AppsFlyer's **server** (not the SDK) queries Google via the **Link ID**
   integration, sending GAID as primary key (gclid = fallback only, used when GAID
   missing). Google looks up its click log and returns a claim (campaign, ad group,
   keyword) or no claim. Google never sends the GAID back — the app already has it.
6. Login → SDK `setCustomerUserId(ppn_id)` → af_id/ppn_id pairing sent to AppsFlyer.
   Platform-agnostic.
7. Backend → AppsFlyer S2S Events API, with af_id (mandatory) + any custom fields
   (e.g. CRM-derived LTV). Platform-agnostic. Note: what you can push to AppsFlyer
   is NOT the same as what a network's postback schema will accept (see step 8).
8. AppsFlyer → Google Ads postback, via Link ID (same channel as step 5, restricted
   to certified MMPs — not the public Google Ads API). Matched by GAID, gclid
   fallback, else not sent. Config lets you send postbacks for non-Google-attributed
   users too ("all media sources, including organic"). Audiences feature = separate
   mechanism to sync CRM segments to Google Ads.
9. If not from Google Ads: parallel evaluation across all connected sources at first
   launch, not sequential. No claim from anyone within lookback window → Organic.
   Downstream mechanics (af_id, CUID mapping, S2S) unaffected by attribution outcome.

Key corrections made during the session (don't regress on these):
- GAID/IDFA is the **primary** signal; gclid is the **fallback**, not the other way
  around.
- SDK never talks to Google directly — only to AppsFlyer's servers. AppsFlyer's
  server talks to Google via Link ID.
- Local reads (GAID via Play Services, referrer via Install Referrer API) need no
  network call and no device ID exchange with anyone.
- gclid is generated on **every** click regardless of whether it ends up being used
  for matching (device ID is tried first).
- Google's click log associates gclid + GAID + campaign together at click time
  because Google's own ad-serving infra already has device-level access on its own
  surfaces (Search, YouTube) — this is *not* documented in full detail by Google,
  it's the logical explanation consistent with observed behavior.
- Postback to Google Ads for mobile app installs/events goes through **Link ID**
  (private channel for certified MMPs), not the public Google Ads API. The public
  Google Ads API + OCI (Offline Conversion Import) w/ gclid is only for web/PC/
  console conversions — a separate flow, not covered in depth.

## Google Ads x iOS — confirmed mechanics (deltas vs Android)

- No install-referrer mechanism at all on iOS. Nothing passed through the App
  Store install flow (structural difference, not just a missing feature).
- IDFA (device ID) requires ATT consent, granted **per app**, not system-wide.
  IDFA itself is a single global per-device value; only *authorization to read it*
  is per-app. Comes from Apple's AdSupport framework (`ASIdentifierManager`), not
  from Google — Google is a **recipient**, not the source.
- Dual consent requirement for deterministic match: the **publisher app** (showing
  the ad) needs its own ATT consent to report IDFA at click time; the
  **advertiser's app** (once installed) needs its own separate ATT consent to read
  IDFA via the SDK. Both must be granted, in two different apps, for a
  deterministic match.
- IDFV (Identifier for Vendor) — same value across all apps from one developer on
  one device, no consent needed, but no cross-developer matching. Used as one of
  the signals for ODM.
- ODM / ICM (On-Device Measurement / Integrated Conversion Measurement): Google's
  fallback when IDFA unavailable. Two variants (per Google's own help center):
  (1) first-party data (hashed email/phone via Firebase sign-in), (2) de-identified
  event data (IP, timestamps) via Firebase Analytics SDK v11.14.0+ or a standalone
  Google ODM SDK (CocoaPods/SPM). Matching happens **on-device**, inside the
  Firebase/`GoogleAdsOnDeviceConversion` library — no identifiable data is meant to
  leave the device. Produces a non-deterministic claim: campaign + campaign ID
  only (no ad group/creative), timestamp rounded to 15-min intervals. AppsFlyer
  runs its **own independent probabilistic validation** before accepting the claim
  — exact algorithm not public. ODM inactive in EEA/UK/Switzerland.
- SKAdNetwork: fully separate from Link ID. Apple determines attribution itself and
  posts directly to Google Ads, 24-72h delay, no device ID, aggregate only.
  AppsFlyer is not in this loop at all. Apple Search Ads installs are excluded from
  the SKAdNetwork dashboard (separate reporting quirk, unverified in depth).
  **[NEEDS FURTHER RESEARCH]**: exact reconciliation between the SKAdNetwork
  postback and what AppsFlyer can see/report for that same install.
- iOS ACI Search inventory: never uses device ID (Google policy since Jan 2020,
  predates ATT). iOS ACI Display: device ID usable only with dual consent.
- Postback fallback keys on iOS: gbraid (re-engagement via deep link, aggregate,
  since Mar 2021) and odm_info (installs, aggregate, since Nov 2025) — used only
  when IDFA is unavailable AND a Play-referrer-style gclid situation doesn't apply
  (iOS has no referrer, so gbraid/odm_info are iOS-only fallbacks).

## ATT opt-in rates (for the dual-consent framing in the intro)

- Global industry average: ~35% (Q2 2025, Adjust benchmark, up from 34.5% Q2 2024).
- France: historically well above the Western Europe average — sources report
  roughly 48% (initial 2021 launch figure) up to 50-60% in some reports; used ~48-55%
  as the working range in the doc. Sources are a mix of dates (2021-2023ish),
  no single authoritative up-to-date 2026 figure found — flag if a fresher number
  is needed.
- Illustrative estimate used in the doc: naive independence assumption →
  ~50% x 50% ≈ 25% of installs would have consent in *both* apps needed for a
  deterministic match. Real figure likely somewhat higher due to correlated user
  behavior (privacy-conscious users behave consistently), but no hard data on the
  actual joint rate — flagged as an approximation, not a cited statistic.

## Other channels — status and what's left

- **Meta Ads**: same skeleton as Google Ads (SRN, own Android referrer, SKAdNetwork
  on iOS, device-ID-primary/fallback pattern). To verify: Meta's own click ID name,
  Meta's AEM (Aggregated Event Measurement) as the AEM/ODM-ICM counterpart, use of
  Facebook SDK for deep linking instead of Firebase. **NEEDS FURTHER RESEARCH.**
- **Apple Ads (Apple Search Ads)**: structurally different, not a reuse of the SRN
  pattern. Apple is both platform and network — uses its own first-party
  AdServices framework / attribution token delivered directly to the app at first
  launch, no referrer/device-ID/Link-ID round trip needed. Excluded from the
  SKAdNetwork dashboard. Needs dedicated research from scratch.
  **NEEDS FURTHER RESEARCH.**
- **Play Store Ads**: verified NOT a separate product — it's one of the
  placement/network types inside the same Google Ads App Campaign infrastructure
  (alongside Search, YouTube, Display, Discover). No further work needed.
- **Organic installs (Play Store / App Store, true organic)**: no click ever
  happens outside the store; nothing to capture even in principle. Platform
  (iOS/Android) is always known regardless (basic SDK metadata, unrelated to
  attribution). Subset of Step 9. No further work needed.
- **Organic SEO / owned channels (website, email, SMS, referrals)**: WITHOUT
  OneLink instrumentation, indistinguishable from true organic (same bucket) —
  AppsFlyer cannot tell "found via Google organic search result" apart from
  "searched directly in the store". WITH OneLink Smart Banners on the site,
  AppsFlyer itself logs the click directly (no SRN, no Link ID exchange with a
  third party) → deterministic referrer on Android, probabilistic match on iOS
  using AppsFlyer's own model (not Google's ODM/ICM). **NEEDS FURTHER RESEARCH**
  on exact OneLink/probabilistic-fingerprinting mechanics.
- **Offline QR codes**: same family as OneLink/owned channels above, assuming the
  QR encodes a OneLink. **NEEDS FURTHER RESEARCH**, likely reusable content once
  the OneLink section is written properly.

## Open technical gaps (explicit TODO list)

1. SKAdNetwork ↔ Google Ads reconciliation: how/whether AppsFlyer sees or reports
   SKAN-attributed conversions for the same install, and how that interacts with
   the traditional dashboard undercount problem noted in Step 9 (Apple).
2. AppsFlyer's internal probabilistic validation model for ODM/ICM claims — logic
   not public, currently only described as "exists, purpose is trust-but-verify."
3. Meta Ads specifics: click ID name, AEM details, FB SDK deep-linking requirement.
4. Apple Search Ads: AdServices framework / attribution token mechanics, how it
   reports to AppsFlyer, why it's excluded from SKAdNetwork dashboard.
5. OneLink / owned-channel mechanics in more depth: how AppsFlyer's own
   probabilistic (fingerprinting) attribution works on iOS for web-to-app clicks
   without an SRN in the loop.
6. QR code specifics: any technical differences vs a plain OneLink click (e.g.
   camera app vs in-app scanner, deep link handling nuances).
7. A fresher, single-sourced France ATT opt-in % for 2025/2026 would tighten the
   intro's stat (currently a range from older/mixed sources).

## Sources gathered so far

- [Self-reporting networks (SRNs) – AppsFlyer Help Center](https://support.appsflyer.com/hc/en-us/articles/360001546905-Self-reporting-networks-SRNs)
- [Google Ads (AdWords)—Integration setup for advertisers – AppsFlyer Help Center](https://support.appsflyer.com/hc/en-us/articles/115002504686-Google-Ads-AdWords-Integration-setup-for-advertisers)
- [In-app event postback configuration – AppsFlyer Help Center](https://support.appsflyer.com/hc/en-us/articles/208439256-In-app-event-postback-configuration)
- [Google Ads postback partners—Configuration – AppsFlyer Help Center](https://support.appsflyer.com/hc/en-us/articles/4411047077905-Google-Ads-postback-partners-Configuration)
- [Server-to-server events API for mobile (S2S-mobile) – AppsFlyer Help Center](https://support.appsflyer.com/hc/en-us/articles/207034486-Server-to-server-events-API-for-mobile-S2S-mobile)
- [Send Event – AppsFlyer Developer Hub](https://dev.appsflyer.com/hc/reference/post_s2s_inappevent)
- [About on-device conversion measurement for iOS App campaigns – Google Ads Help](https://support.google.com/google-ads/answer/12119136)
- [Implement on-device conversion measurement with a standalone SDK – Google Ads Help](https://support.google.com/google-ads/answer/16384720)
- [About App campaign network distribution – Google Ads Help](https://support.google.com/google-ads/answer/15400292) (confirms Play Store = placement within App Campaigns)
- [ATT opt-in rates: 2025 data & benchmarks – Adjust](https://www.adjust.com/blog/att-opt-in-rates-2025/)
- [App Tracking Transparency Opt-In Rates (2026) – Business of Apps](https://www.businessofapps.com/data/att-opt-in-rates/) (paywalled country table)
- [ATT : le taux d'opt-in serait de 48% en France – Ecran Mobile](https://www.ecranmobile.fr/ATT-le-taux-d-opt-in-serait-de-48-en-France_a69122.html)
- [Le taux de consentement ATT atteint les 48% en France – Mobsuccess](https://blog.mobsuccess.com/2021/05/06/le-taux-de-consentement-att-atteint-les-48-en-france/)
- [Applications mobiles et consentement : la particularité française – Mcfactory](https://www.mcfactory.fr/marketing-digital/applications-mobiles-et-consentement-les-francais-moins-sensibles-a-la-confidentialite-des-donnees/)

## Diagram build notes (for consistency if regenerating)

- Rendered via `cairosvg` (ImageMagick/rsvg-convert are broken in this sandbox —
  `convert file.svg out.png` fails; use `python3 -c "import cairosvg; cairosvg.svg2png(...)"`).
- Recurring gotcha: files written then immediately read/converted via bash can come
  back truncated or with trailing NUL bytes (Windows↔Linux mount sync lag). Fix:
  strip trailing NULs (`data.rstrip(b'\x00')`) and/or rewrite via the Write tool
  under a new filename rather than trusting an Edit + immediate bash read.
- Brand colors used: primary `#5A52FF`, ink `#000000`, body `#63697F`, light fill
  `#EEEDFF`, neutral grey box `#F1F1F4`/`#63697F` (for non-AppsFlyer/Google boxes
  like Apple), warning tag `#EA580C`.
