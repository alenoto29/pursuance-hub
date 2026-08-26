## 1. Input contract

- [x] 1.1 Parse AppsFlyer credit-used widget rows at day × platform × media source grain
- [x] 1.2 Require and classify separate iOS and Android widget exports
- [x] 1.3 Add the files to the generated local manifest and export checklist

## 2. Estimation

- [x] 2.1 Normalize widget source names without overwriting the raw value
- [x] 2.2 Calculate the positive common-window BigQuery residual
- [x] 2.3 Allocate the residual by authoritative install share, excluding Meta and referral
- [x] 2.4 Preserve observed, allocated and estimated components in aggregate output

## 3. Dashboard

- [x] 3.1 Add a filter-aware cost-per-estimated-credit-used panel
- [x] 3.2 Show spend and all denominator components in the tooltip
- [x] 3.3 Preserve source/platform independence of the existing BigQuery cost panel

## 4. Verification

- [x] 4.1 Add parser, reconciliation, Meta-exclusion and rendered-contract tests
- [x] 4.2 Update input/output/dashboard documentation and coverage copy
- [x] 4.3 Validate OpenSpec, run the complete test suite and regenerate the dashboard
- [x] 4.4 Verify desktop/mobile rendering and privacy scan
