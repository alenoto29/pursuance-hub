# Input contracts

All timestamps are interpreted in `Europe/Paris`; monetary values must be EUR unless AppsFlyer supplies `Event Revenue EUR`.

| Source | Required fields | Authority |
| --- | --- | --- |
| Apple workbook | `Export report - Manual`: Date, Spend, Impressions, Taps, Installs (Total) | native spend/delivery |
| AppsFlyer paid installs | Install Time, Media Source, AppsFlyer ID, Country Code, Platform | paid cohort attribution |
| AppsFlyer paid events | Install Time, Event Time, Event Name, AppsFlyer ID, Media Source; purchase also Event Revenue EUR/currency | attributed registration/purchase |
| Google/Meta canonical costs | date, spend_eur, impressions, clicks, installs, campaign | future native costs |
| Product/BI outcomes | user_id, event_time, event_type, role; `credit_used` additionally edl_id, credit_origin, purchase_id | credits, roles, agency identity/outcomes |

`credit_used` means exactly one consumed credit/EDL. `credit_origin` is `welcome`, `referral`, or `purchased`; roles are only `agency`, `landlord`, `b2c`, `unknown`. The pipeline never infers a role from campaign, keyword, creative, or behaviour. Purchase catalogue: EUR 4.99 = one credit; EUR 19.99 = five credits. Raw identifiers (IP, advertising/device IDs, customer IDs and user-level rows) remain local only.
