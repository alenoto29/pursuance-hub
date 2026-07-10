# Attribution flows — 6 scenari canale × OS

Tracciatura A→Z per scenario: click (o discovery) → install → attribution → eventi → contratto → S2S ritorno → riga BigQuery. Spina dorsale = viaggio dati; per ogni step anche config richiesta e failure mode.

Doc madre (glossario + concetti, una sola fonte per concetto): [`../attribution-a-to-z.md`](../attribution-a-to-z.md)

## Matrice scenari

| # | Scenario | Tipo attribution | Spec (fatti bloccati) | Flow doc | Nota distintiva |
|---|----------|------------------|----------------------|----------|-----------------|
| 01 | Google Ads × Android | deterministico | [specs/01](specs/01-gads-android.md) | `01-gads-android.md` | caso base: install referrer = ponte |
| 02 | Meta × Android | deterministico | [specs/02](specs/02-meta-android.md) | `02-meta-android.md` | referrer criptato → decryption key |
| 03 | Apple Search Ads × iOS | deterministico quasi pieno | [specs/03](specs/03-asa-ios.md) | `03-asa-ios.md` | AdServices token senza ATT (primario); dal 2025 anche quota SKAN complementare |
| 04 | Google Ads × iOS | MISTO | [specs/04](specs/04-gads-ios.md) | `04-gads-ios.md` | split determ/SKAN, gap allocation |
| 05 | Meta × iOS | MISTO | [specs/05](specs/05-meta-ios.md) | `05-meta-ios.md` | il più difficile: SKAN-dipendente + finestra 7d vs ciclo lungo |
| 06 | Organic × store | residuale | [specs/06](specs/06-organic.md) | `06-organic.md` | bucket di default, bivio OneLink, baseline incrementality |

Ordine di lettura consigliato = ordine numerico (dal semplice al difficile; i misti iOS assumono digeriti i deterministici).

## Pipeline di produzione

```
[Claude]  specs/ (fatti bloccati)  ← FATTO
    ↓
[6 flow doc MD]  01-06 = SOURCE OF TRUTH (contenuto verbatim)
    ↓
[generate_flows_html.py]  genera il blocco SCENARIOS di attribution-flows.html dai 6 MD
    ↓
[review Claude → review Alessandro]  gate umano
```

**HTML generato, non editato a mano** (decisione 2026-07-10, ADR `../../../../vault/decisions/2026-07-10_appsflyer-warehouse-4-object-model.md`). Per modificare l'HTML si editano i 6 MD e si rigenera:

```bash
python3 generate_flows_html.py            # rigenera attribution-flows.html dai 6 MD
python3 generate_flows_html.py --check     # sync check: FAIL se HTML ≠ f(MD)
python3 check_invariants.py                # invarianti modello 4 oggetti (ADR)
```

Il blocco `const SCENARIOS = ...` in `attribution-flows.html` è marcato "GENERATO — NON editare a mano". Template/CSS/render JS restano manuali. `flussi-per-manager.html` è un doc separato (registro manager), fuori dal generatore.

Regole vincolanti per l'esecutore storico: nei runbook GLM. Struttura obbligatoria dei flow doc: [`specs/TEMPLATE.md`](specs/TEMPLATE.md).

I marker `[DA VERIFICARE: ...]` negli spec/doc = debito informativo dichiarato: punti dove le fonti non bastavano — da risolvere con doc ufficiale (fonti primarie in [`../attribution-a-to-z.md`](../attribution-a-to-z.md) § Fonti) o test sul campo, MAI di fantasia. Regola: ogni marker deve dichiarare motivo + fonte mancante + owner + trigger di revisione.
