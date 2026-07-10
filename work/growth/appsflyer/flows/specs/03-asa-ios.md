# SPEC 03 — Apple Search Ads × iOS

Meta:
- OS: iOS · Canale: Apple Search Ads (ASA — ads dentro App Store: search results, Today tab, product pages)
- Tipo attribution: **deterministico quasi pieno** — il caso migliore su iOS
- Gemello: nessun gemello diretto; contrasto utile = 04-gads-ios (per mostrare quanto ASA è privilegiato)
- Output file: `flows/03-asa-ios.md`

## Fatti vincolati — viaggio dati

### Step 1 — Tap sull'ad (niente redirect: sei GIÀ nello store)
- User cerca nell'App Store → ad in cima ai risultati → tap. Non c'è click ID esterno, non c'è redirect, non c'è OneLink: il "click" avviene dentro l'ecosistema Apple.
- Per questo lo scenario ha uno step in meno: click e store visit coincidono.
- Dove lo vedi: Apple Ads console (tap/impression).

### Step 2 — Install + primo open + AdServices token
- Al primo open l'SDK AppsFlyer interroga il framework **AdServices** di Apple → riceve un **attribution token**.
- Il token viene mandato all'API di attribution Apple → risposta: payload con campaignId, adGroupId, keywordId, conversionType (download/redownload).
- **Deterministico e ATT NON richiesto**: funziona anche con opt-in negato. Questo è il privilegio strutturale di ASA (Apple attribuisce se stessa).
- Asterisco granularità: con ATT granted il payload è più ricco ("detailed"), senza resta "standard" — a granularità keyword fine i dettagli possono degradare (a-to-z §4). [DA VERIFICARE: lista esatta campi standard vs detailed payload 2026]
- Il token ha finestra di validità limitata per il claim [DA VERIFICARE durata esatta].
- Dove lo vedi: AppsFlyer dashboard con media_source ASA, campaign/adgroup/keyword user-level.
- Config: SDK AppsFlyer con supporto AdServices (versioni moderne: automatico); NIENTE da configurare lato ATT per avere l'attribution base.

### Step 3 — SKAN: NON in gioco
- SKAN serve agli ad network per install attribuiti da app terze; ASA usa AdServices, canale proprio Apple. Niente postback SKAN, niente conversionValue, niente soglia privacy per questo canale.
- Conseguenza warehouse: gli install ASA NON entrano nel gap SKAN — sono quasi tutti deterministici.

### Step 4 — setCustomerUserId
- Identico agli altri: colla, failure mode portante (a-to-z §3/§7).

### Step 5 — Eventi in-app
- Eventi → AppsFlyer, user-level (attribution già risolta). Nessun forwarding "di ottimizzazione" verso Apple paragonabile a Google/Meta: Apple Ads non ha un event-based optimization engine equivalente [DA VERIFICARE: stato ottimizzazione conversion-based Apple Ads 2026].
- Dove lo vedi: AppsFlyer in-app events per media_source ASA.

### Step 6 — Contratto firmato
- Backend, come sempre.

### Step 7 — S2S ritorno (QUI la differenza grossa)
- **Non esiste una "CAPI di Apple"**: niente hashed PII da rimandare, niente EMQ, niente offline conversion import.
- Il loop di ritorno è: warehouse → ROAS per keyword/campagna → **decisioni di bidding** (manuali o via Apple Ads API) su keyword/adgroup. Il "ritorno" è umano/strategico, non un feed di segnale automatico.
- (a) AppsFlyer S2S `contratto_firmato` comunque: alimenta cohort LTV per media_source ASA.
- Dove lo vedi: Apple Ads console (spend/tap per keyword) + warehouse (€ reali per keyword).
- Config: Apple Ads ↔ AppsFlyer integration per cost data (spend per campagna → ROAS in cohort report).

### Step 8 — Warehouse
- Riga esempio (da a-to-z §7): `af-733 | paolo_03 | asa | brand_fr | ios | 48€ | determ. (AdServices)`
- Caratteristica: iOS MA deterministico — media_source popolato, keyword-level. È la prova che "iOS = buio" è falso: dipende dal canale.
- ASA è anche il canale naturale per il **brand** su iOS (difesa brand search nello store) → occhio cannibalizzazione organico (stesso tema di 06-organic).

## Failure modes

1. **SDK vecchio senza AdServices** → si perde l'attribution deterministica → ASA finisce in organic. Sintomo: spend ASA > 0 ma install ASA ≈ 0 in AppsFlyer.
2. **setCustomerUserId mancante** → identico agli altri.
3. **Cost data non collegata** → hai install e contratti ma non ROAS per keyword → bidding cieco.

## Differenze vs 04-gads-ios (contrasto, non gemello)

- ASA: deterministico senza ATT; Google iOS: misto determ+SKAN.
- ASA: no SKAN, no CV, no soglia privacy; Google iOS: SKAN centrale.
- ASA: no S2S di ritorno; Google iOS: Enhanced Conversions/offline + CV mapping.
- Take: su iOS il mix canale CAMBIA la qualità di misura — ASA è l'unico posto dove compri iOS user-level quasi pieno.

## View-through

ASA search results = click-driven; formati Today tab/product page hanno impression ma l'attribution resta AdServices-based. Menzione 1 frase [DA VERIFICARE meccanica view-through ASA].

## Rimandi doc madre

- a-to-z §3 (AdServices token in tabella ID), §4 (matrice: ASA riga migliore iOS), §7 (riga paolo_03).
