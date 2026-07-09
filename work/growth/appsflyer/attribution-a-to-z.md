# Attribution A→Z — iOS/Android, SKAN, warehouse join, allocazione statistica

> Sessione 2026-07-08/09. Companion visuale: `attribution-flow-map.html` (stessa cartella).
> Contesto: capire come le migliori app tracciano dal click ad → contratto firmato → € reale, e come applicarlo a papernest (app + contratti energia).

## 1. Problema base iOS (post-ATT)

- iOS 14.5+ (ATT): IDFA solo con consenso esplicito. Opt-in globale ~13-35% (Adjust Q2 2025: 35%; Singular Q2 2024: 13,85%).
- Attribution deterministica device-level NON è più la base affidabile su iOS.
- Android: GAID ancora vivo, no SKAN → user-level deterministico standard via MMP.
- Client-side tracking (Pixel/browser) perde 20-40% del segnale (ITP, ad blocker) → spina dorsale 2026 = **server-side + first-party**.

## 2. I tre layer che i team forti triangolano

Nessun tool singolo dà la verità. Si triangola:

1. **User-level deterministico** — dove esiste un segnale certo (ATT opt-in, deep link match, Apple Search Ads token, PII match)
2. **SKAN aggregato** — Apple truth per campagna (volumi + conversionValue), no user singolo
3. **Incrementality / MMM** — verità causale ROAS (geo holdout), calibra tutto il resto

## 3. Identificatori — chi è chi

| ID | Chi lo genera | Scope |
|---|---|---|
| `appsflyer_id` | AppsFlyer SDK al primo open | ID attribution per install, persistente |
| `customer_user_id` | NOI via `setCustomerUserId()` | user_id interno backend — **LA COLLA** SDK↔backend |
| `gclid` | Google al click | lega click Google → conversione |
| `fbclid` + `fbp`/`fbc` | Meta al click / Pixel | lega click Meta → conversione |
| IDFV | Apple, per-vendor | stabile tra app stesso publisher, no cross-app |
| IDFA | Apple, cross-app | solo con consenso ATT |
| AdServices token | Apple Search Ads | deterministico ANCHE senza ATT |

**PII** = Personally Identifiable Information (email, telefono, nome, CF, indirizzo). Papernest la ha sempre (serve per il contratto luce/gas) → vantaggio raro: match deterministico via hashed PII dove il 90% delle app è cieco.

## 4. Matrice canale × OS → cosa vedi

| Canale | user-level? | Note |
|---|---|---|
| Apple Search Ads (iOS) | ✅ quasi pieno | AdServices token deterministico senza ATT. Caso migliore iOS. Asterisco: granularità keyword fine può degradare |
| Google Ads (iOS) | ⚠️ MISTO | slice determ. (ATT + deeplink + PII/Enhanced Conv) + slice SKAN aggregato. SRN: self-reporting, AppsFlyer riconcilia |
| Meta (iOS) | ⚠️ MISTO | identica struttura. PII via CAPI (EMQ score). Finestra 7gg click = rischio con ciclo contratto lungo |
| Google/Meta (Android) | ✅ | GAID, deterministico standard |
| SEO / organico | ✅ con asterisco | attribuito "organic"; rischio cannibalizzazione (user SEO che clicca ad → rubato dal paid). Serve incrementality per separare |
| iOS view-through | ❌ quasi buio | no click ID, solo SKAN/modeling piattaforma |

**Correzione concettuale chiave (errore comune):** iOS ≠ "solo volumi". È misto: user-level sullo slice deterministico, aggregato SKAN sul resto. E: SSOT ≠ PII match — sono livelli separati (SSOT deduplica dentro AppsFlyer; PII match migliora ottimizzazione/report DENTRO Meta/Google). La ricostruzione A→Z user-per-user vera si fa NEL WAREHOUSE, non te la regala nessun tool.

## 5. Google vs Meta — stessa architettura, dettagli diversi

| | Google Ads | Meta |
|---|---|---|
| Click ID | `gclid` (auto-tagging) | `fbclid` + `fbp`/`fbc` |
| S2S API | Enhanced Conversions + Ads API offline conv | Conversions API (CAPI) |
| Match key | hashed email/phone, gclid | hashed email/phone, fbp/fbc, external_id |
| Dedup | gclid | `event_id` (Pixel⇄CAPI — senza = doppio conteggio) |
| SKAN dependency | media (compensa con search intent + first-party graph) | alta (AEO/Advantage+ sensibile a CV mapping e soglia privacy) |
| Finestra | data-driven, view-through minore | 7d click / 1d view — view-through pesa (feed/reel) |
| Metrica salute | — | EMQ score (Events Manager, /10): più PII mandi più sale |

Entrambe = SRN (Self-Reporting Network): non danno raw click-level all'MMP; AppsFlyer riconcilia self-report + SKAN.

## 6. Flusso A→Z (stack completo)

```
[AD click]  gclid/fbclid + campaign params
   ↓
[OneLink AppsFlyer]  deferred deep link porta i param oltre lo store
   ↓
[Install / primo open]  appsflyer_id nasce
   ├─ slice deterministico: ATT / deeplink / ASA token → legato a campagna
   └─ slice SKAN: postback aggregato Apple ("campagna X: +1 install")
   ↓
[setCustomerUserId(user_id)]  ← LA COLLA. Senza, warehouse join impossibile
   ↓
[Eventi in-app]  signup, bolletta caricata, preventivo
   (evento precoce ad alto valore = segnale DENTRO finestra 7gg Meta)
   ↓
[Contratto firmato]  backend: user_id, valore €, offerta, PII
   ↓
[S2S send-back]
   ├─ Meta CAPI (hashed PII + event_id dedup, monitora EMQ)
   ├─ Google Enhanced Conversions + offline conv (gclid + timestamp click)
   ├─ AppsFlyer S2S (alimenta SSOT + cohort LTV)
   └─ SKAN conversionValue mappato su evento precoce
   ↓
[BigQuery]  AppsFlyer raw export + backend + ad spend → JOIN → verità
   ↓
[MMM + incrementality]  geo holdout = giudice causale, calibra i pesi
```

## 7. Warehouse join (il "quaderno")

Tre export in BigQuery:
1. **AppsFlyer raw data**: appsflyer_id, media_source, campaign, install, eventi (+ SKAN report aggregato)
2. **Backend**: user_id, contratto, valore €, data firma (PII resta interna, mai raw fuori)
3. **Ad spend**: costi campagna da API Google/Meta/ASA (per ROAS)

Join su `appsflyer_id ⇄ customer_user_id`:

| appsflyer_id | user_id | media_source | campaign | os | € | tipo |
|---|---|---|---|---|---|---|
| af-847 | marco_01 | google_ads | it_luce_search | android | 40 | determ. |
| af-912 | lucia_02 | meta | it_gas_adv+ | ios | 55 | determ. (PII/deeplink) |
| af-733 | paolo_03 | asa | brand_it | ios | 48 | determ. (AdServices) |
| af-518 | anna_04 | **NULL** | **NULL** | ios | 62 | **slice SKAN** |

Riga NULL = buco iOS: contratto visibile (è nostro), campagna no → si recupera ad **allocazione statistica** (mai user-level).

## 8. Allocazione statistica dei NULL (SKAN gap allocation)

Principio: allocare conteggi/€ attesi a granularità **campagna × giorno**, colonna `attribution_type='skan_modeled'`, SEMPRE separata dal deterministico.

### Metodo base — gap proporzionale

| | SKAN (Apple truth) | Determ. già attribuito | Gap |
|---|---|---|---|
| Campagna A | 100 install | 30 | 70 |
| Campagna B | 50 install | 10 | 40 |

Gap = install visti da SKAN ma non matchati user-level. 22 contratti NULL:
- quota A = 22 × 70/110 = 14
- quota B = 22 × 40/110 = 8

**Perché il gap e non il totale SKAN**: allocare sul totale = doppio conteggio (i 30 determ. di A già contati). Dedup prima, alloca dopo (= ciò che fa AppsFlyer SSOT internamente).

### Upgrade — pesare per qualità (conversionValue)

Assunzione debole del metodo base: tutte le campagne convertono uguale. SKAN CV corregge: % postback con CV alto (es. "preventivo generato") per campagna.

| | Gap | % CV "preventivo" | Peso = gap × CV% |
|---|---|---|---|
| A | 70 | 40% | 28 |
| B | 40 | 10% | 4 |

→ quota A = 22 × 28/32 = 19, quota B = 3. (vs 14/8 flat — cambia parecchio)

### SQL sketch (adattare ai nomi export AppsFlyer)

```sql
WITH gap AS (
  SELECT campaign, day,
         skan_installs - det_installs AS gap_installs,
         skan_cv_high_share
  FROM skan_report JOIN det_attribution USING (campaign, day)
),
w AS (
  SELECT *, gap_installs * skan_cv_high_share AS weight,
         SUM(gap_installs * skan_cv_high_share) OVER (PARTITION BY day) AS tot
  FROM gap
)
SELECT campaign, day,
       null_contracts * weight / tot AS contracts_modeled,
       null_revenue   * weight / tot AS revenue_modeled
FROM w JOIN null_pool USING (day)
```

### Gotchas allocazione

- **Lag SKAN**: postback 24-72h dopo (finestre multiple SKAN 4) → ricalcola D-3, finestra mobile
- **Soglia privacy**: volume basso → Apple nasconde source / solo coarse → bucket `unknown`, non forzare
- **Ciclo lungo**: alloca sul giorno INSTALL (coorte), non giorno firma
- **Mai mischiare** modeled e determ. senza flag: risposta sempre "X determ + Y modeled"
- **Calibrazione**: trimestre → geo holdout; se dice che A porta meno del modellato, correggi pesi

## 9. SKAN postback — meccanica

- 1 postback = 1 **install** da campagna X. Dentro: `conversionValue` = cosa l'installer HA FATTO dopo, entro la finestra.
- Eventi in-app aggiornano il CV finché il timer non scade → Apple congela → postback (delay random privacy).
- Decodifica = TUO mapping dei 6 bit (es. 37 = "signup + bolletta caricata").

SKAN 4 = 3 postback per install:

| Postback | Finestra | Granularità |
|---|---|---|
| 1° | 0-2 gg | fine (0-63) + coarse |
| 2° | 3-7 gg | solo coarse (low/med/high) |
| 3° | 8-35 gg | solo coarse |

Il 3° è oro per contratto energia (ciclo lungo): cade in 8-35gg → almeno `coarse=high`.

**Trappola #1 (dai pezzi 2026)**: team ancora su schema SKAN 2 / CV non configurato → postback con CV vuoto → paghi il segnale e non lo leggi. Config CV = non opzionale.

SKAN 5 atteso 2026: postback in ore, incrementality built-in, retargeting privacy-safe.

## 10. Problema specifico papernest: ciclo contratto lungo

Ricerca → firma può superare finestra Meta 7gg. Fix:
1. **Evento intermedio precoce** ad alto valore ("bolletta caricata"/"preventivo") dentro finestra → segnale per ottimizzazione Meta/Google
2. SKAN conversionValue mappato sull'evento precoce, non solo sul contratto
3. Contratto finale = offline conversion S2S con timestamp del click originale (gclid)

## 11. Ordine implementazione (~4 settimane, da fonti 2026)

1. **Sett 1** — audit + architettura: eventi di valore, mappa SKAN 4 conversionValue
2. **Sett 2** — Meta CAPI + validazione EMQ in Events Manager
3. **Sett 3** — Google Enhanced Conversions
4. **Sett 4** — AppsFlyer SSOT + dedup, export warehouse
5. **Dopo** — primo incrementality test (geo holdout)

## 12. Errori da evitare (ricorrenti nei forum 2026)

- Restare su SKAN 2 invece di SKAN 4
- Solo client-side senza S2S → -20-40% segnale
- Fidarsi del report dentro Meta/Google invece di riconciliare nel warehouse
- No `event_id` dedup Pixel⇄CAPI → conversioni contate 2×
- Ottimizzare su install invece che su valore reale contratto
- GA4 sotto 300-400 conv/mese → reverte a last-click in silenzio
- Scordare `setCustomerUserId` → braccialetto verde e blu scollegati per sempre → niente join warehouse

## Fonti (verificate 2026-07-08)

- https://adlibrary.com/posts/skadnetwork — SKAN 2026 reality
- https://www.aarki.com/insights/ios-attribution-in-2026-5-things-marketers-need-to-know/
- https://geeklab.app/posts/how-to-choose-the-right-ios-attribution-setup-in-2026-skan-creative-level-attribution-or-traditional-mmp/
- https://segwise.ai/blog/meta-aem-vs-skan-2025-ios-attribution
- https://www.appsflyer.com/blog/measurement-analytics/google-ios-attribution/ — Google + AppsFlyer SSOT
- https://steerads.com/en/blog/meta-capi-vs-google-enhanced-conversions — dual implementation
- https://www.cometly.com/post/google-enhanced-conversions
- https://www.bounteous.com/insights/2026/03/02/server-side-analytics-2026-and-beyond/
