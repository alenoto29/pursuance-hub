# Attribution A→Z — iOS/Android, SKAN, warehouse join, allocazione statistica

> Sessione 2026-07-08/09. Companion visuale: `attribution-flow-map.html` (stessa cartella).
> Contesto: capire come le migliori app tracciano dal click ad → contratto firmato → € reale, e come applicarlo a papernest (app + contratti énergie).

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

**PII** = Personally Identifiable Information (email, telefono, nome, CF, indirizzo). Papernest la ha sempre (serve per il contratto électricité/gaz) → vantaggio raro: match deterministico via hashed PII dove il 90% delle app è cieco.

## 4. Matrice canale × OS → cosa vedi

| Canale | user-level? | Note |
|---|---|---|
| Apple Search Ads (iOS) | ✅ quasi pieno | AdServices token deterministico senza ATT resta il canale primario. Caso migliore iOS. Dal 10 apr 2025 Apple Ads manda ANCHE postback SKAN (ingeriti da AppsFlyer) → non è più "zero SKAN", ma la quota SKAN è complementare al deterministico. Asterisco: granularità keyword fine può degradare |
| Google Ads (iOS) | ⚠️ MISTO | slice determ. (ATT + deeplink + PII/Enhanced Conv) + slice SKAN aggregato. SRN: self-reporting, AppsFlyer riconcilia. Google ICM/ODM (2026) NON attivo in EEA — per FR/IT il regime resta SKAN-centrico |
| Meta (iOS) | ⚠️ MISTO | slice determ. (ATT + PII via CAPI) + SKAN + **AEM** (Aggregate Event Measurement: attribuisce install ed eventi in-app anche senza IDFA, claim probabilistici click/view, finestra 24h, richiede Advanced Data Sharing). EMQ score. Finestra 7gg click = rischio con ciclo contratto lungo |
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
[identity bridge]  setCustomerUserId(user_id) + getAppsFlyerUID()→backend (§7)
   (senza almeno una delle due vie → bridge vuoto → warehouse join impossibile)
   ↓
[Eventi in-app]  signup, facture chargée, devis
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

## 7. Warehouse — modello a 4 oggetti (il "quaderno")

> ADR: `vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md` (stato: Proposta). Regola portante: **osservato, arricchito deterministico e stimato non convivono mai nella stessa riga.**

Input sempre tre (AppsFlyer raw export, backend contratti, ad spend API) — ma il modello è a **quattro oggetti**, non una tabella unica.

### 1 — fact user-level AppsFlyer (solo osservato)

Raw export, un evento per riga. `media_source_raw` = valore export così com'è, **anche vuoto/NULL** (i report raw organici non popolano i campi attribution — mai falsificare il raw). `media_source_normalized` = `COALESCE(NULLIF(media_source_raw, ''), 'organic')` — derivata, regola dichiarata, mai NULL per costruzione: è la colonna che usano query e invarianti. `attribution_observed_status` = derivata dal normalized (`organic` → `unattributed`); non è una media source e qui non entra mai un valore modellato.

| appsflyer_id | media_source_raw | media_source_norm | campaign_raw | observed_status | os |
|---|---|---|---|---|---|
| af-847 | googleadwords_int | googleadwords_int | fr_elec_search | attributed | android |
| af-912 | meta | meta | fr_gaz_adv+ | attributed | ios |
| af-733 | Apple Search Ads | Apple Search Ads | brand_fr | attributed | ios |
| af-518 | *(vuoto)* | organic | — | unattributed | ios |

Riga af-518: AppsFlyer non ha riconosciuto la campagna → raw vuoto (report organico), normalizzato a `organic`. Organico vero o paid iOS non riconosciuto? **A livello riga è indecidibile per costruzione** — la quota paid dentro gli unattributed si stima solo nel mart (oggetto 4).

### 2 — identity bridge first-party (arricchimento deterministico)

`appsflyer_id ⇄ user_id` con origine e validità. Bridge **temporale, potenzialmente M:N** (più install/device per utente; più account per device) — NON un lookup 1:1.

| appsflyer_id | user_id | origine | valid_from |
|---|---|---|---|
| af-518 | anna_04 | cuid_sdk | 2026-07-02 |
| af-847 | marco_01 | backend_capture | 2026-06-28 |

Due vie di alimentazione: (a) `setCustomerUserId()` — marca gli eventi **dalla chiamata in poi**, l'install NON viene retro-arricchito da AppsFlyer; (b) il backend legge `getAppsFlyerUID()` e salva la relazione. Il warehouse retro-collega l'install all'utente **deterministicamente via bridge**, senza sostenere che il raw sia cambiato.

### 3 — fact SKAN aggregata (zero identità)

Postback report SKAN/AAK, grain campagna × giorno. Per costruzione **nessun** `appsflyer_id`, CUID o user id: i postback non li contengono.

| campaign | day | skan_installs | cv_high_share |
|---|---|---|---|
| fr_gaz_adv+ | 2026-07-01 | 100 | 40% |

### 4 — mart di riconciliazione (l'unico posto dove vive la stima)

Grain aggregato dichiarato (campagna × giorno/coorte), gap allocation (§8), flag `attribution_type='skan_modeled'`. **Mai scrivere una campagna dentro la riga di una persona.**

| campaign | day | contracts_modeled | attribution_type | grain |
|---|---|---|---|---|
| fr_gaz_adv+ | 2026-07-01 | 3.2 | skan_modeled | campagna×giorno |

### La storia di anna_04, letta giusta

Contratto firmato → backend (`anna_04`, 62€). Bridge → install `af-518`, iOS: **osservato**, sappiamo con certezza chi è, quando ha installato e che ha firmato. Cosa NON sappiamo: da quale campagna arriva — quello esiste solo come stima aggregata nel mart. "Quanti contratti ha portato la campagna X?" ha sempre risposta a due componenti: **N osservati (determ.) + M stimati (skan_modeled)** — mai sommati senza flag.

## 8. Allocazione statistica degli unattributed (SKAN gap allocation)

Principio: allocare conteggi/€ attesi a granularità **campagna × giorno**, colonna `attribution_type='skan_modeled'`, SEMPRE separata dal deterministico. L'output vive SOLO nel mart (§7 oggetto 4): stima quote per campagna, **mai ricongiunta alle persone**.

### Metodo base — gap proporzionale

| | SKAN (Apple truth) | Determ. già attribuito | Gap |
|---|---|---|---|
| Campagna A | 100 install | 30 | 70 |
| Campagna B | 50 install | 10 | 40 |

Gap = install visti da SKAN ma non matchati user-level. 22 contratti unattributed iOS (pool del periodo, via bridge §7):
- quota A = 22 × 70/110 = 14
- quota B = 22 × 40/110 = 8

**Perché il gap e non il totale SKAN**: allocare sul totale = doppio conteggio (i 30 determ. di A già contati). Dedup prima, alloca dopo (= ciò che fa AppsFlyer SSOT internamente).

### Upgrade — pesare per qualità (conversionValue)

Assunzione debole del metodo base: tutte le campagne convertono uguale. SKAN CV corregge: % postback con CV alto (es. "devis généré") per campagna.

| | Gap | % CV "devis" | Peso = gap × CV% |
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
-- output nel mart: grain campagna × giorno, MAI joinato a user_id
SELECT campaign, day,
       unattributed_contracts * weight / tot AS contracts_modeled,
       unattributed_revenue   * weight / tot AS revenue_modeled
FROM w JOIN unattributed_pool USING (day)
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
- Decodifica = TUO mapping dei 6 bit (es. 37 = "signup + facture chargée").

SKAN 4 = **fino a** 3 postback per install (non garantiti tutti):

| Postback | Finestra | Granularità |
|---|---|---|
| 1° | 0-2 gg | fine (0-63) + coarse, se il tier di privacy lo consente |
| 2° | 3-7 gg | solo coarse (low/med/high), può essere omesso |
| 3° | 8-35 gg | solo coarse, può essere omesso; consegna fino a 144h dopo la chiusura della finestra |

Il 3° postback è la finestra utile per il contrat énergie (ciclo lungo): se arriva e se supera la soglia di privacy, può portare un `coarse` valorizzato. **Non è una garanzia**: (a) i tier bassi di volume mandano solo il primo postback; (b) il `coarse` può essere omesso da Apple sotto soglia; (c) `high` è il NOSTRO mapping dei bucket, non un esito automatico; (d) l'arrivo può ritardare fino a 144h oltre il giorno 35. Progettare il CV assumendo che spesso il 3° manchi.

**Trappola #1 (dai pezzi 2026)**: team ancora su schema SKAN 2 / CV non configurato → postback con CV vuoto → paghi il segnale e non lo leggi. Config CV = non opzionale.

SKAN 5 atteso 2026: postback in ore, incrementality built-in, retargeting privacy-safe.

## 10. Problema specifico papernest: ciclo contratto lungo

Ricerca → firma può superare finestra Meta 7gg. Fix:
1. **Evento intermedio precoce** ad alto valore ("facture chargée"/"devis") dentro finestra → segnale per ottimizzazione Meta/Google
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
- Nessuna identity capture (né `setCustomerUserId` né `getAppsFlyerUID()` salvato dal backend) → bridge vuoto → niente join warehouse. NB: il CUID non retro-arricchisce l'install — il retro-collegamento è compito del bridge (§7)

## Fonti

### Primarie (autorevoli — usare queste per config e claim di modello, verificate 2026-07-10)

- Apple — [Receiving postbacks in multiple conversion windows](https://developer.apple.com/documentation/storekit/receiving-postbacks-in-multiple-conversion-windows) — meccanica dei 3 postback SKAN 4 (finestre, "fino a", ritardi)
- AppsFlyer — [Customer User ID (CUID)](https://support.appsflyer.com/hc/en-us/articles/207032016-Customer-User-ID-field-CUID) — CUID non retroattivo, associato solo agli eventi successivi
- AppsFlyer — [Bulletin: Apple Ads now supports SKAN attribution](https://support.appsflyer.com/hc/en-us/articles/34395758837137-Bulletin-Apple-Ads-now-supports-SKAN-attribution) (postback SKAN Apple Ads da apr 2025) + [Apple Ads integration setup](https://support.appsflyer.com/hc/en-us/articles/213747963-Apple-Ads-integration-setup) (media_source `Apple Search Ads`, keyword via Cost API)
- AppsFlyer — [Meta Ads AEM for iOS](https://support.appsflyer.com/hc/en-us/articles/19228737402129-Meta-Ads-Aggregate-Event-Measurement-AEM-for-iOS) (AEM app: install + eventi, probabilistico, finestra 24h, Advanced Data Sharing) + [SKAN interoperation with Meta](https://support.appsflyer.com/hc/en-us/articles/360017095198-SKAdNetwork-SKAN-interoperation-with-Meta-ads) (interop, non solo endpoint)
- AppsFlyer — [OneLink link structure and parameters](https://support.appsflyer.com/hc/en-us/articles/207447163-About-link-structure-and-parameters) (`pid`/`c`, non "UTM" generici)
- Google — [On-device conversion measurement for iOS](https://support.google.com/google-ads/answer/12119136) (ODM inattivo in EEA/UK/CH) + [AppsFlyer & Google attribution solution (ICM, beta)](https://support.appsflyer.com/hc/en-us/articles/37857301293457) (stessa limitazione EEA)

### Secondarie (contesto/panoramica — non usare come fonte di config)

- https://www.appsflyer.com/blog/measurement-analytics/apple-search-ads-skan/ — ASA + SKAN
- https://www.appsflyer.com/blog/measurement-analytics/google-ios-attribution/ — Google + AppsFlyer SSOT
- https://www.aarki.com/insights/ios-attribution-in-2026-5-things-marketers-need-to-know/, https://segwise.ai/blog/meta-aem-vs-skan-2025-ios-attribution, https://steerads.com/en/blog/meta-capi-vs-google-enhanced-conversions
