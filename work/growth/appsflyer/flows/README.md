# Attribution flows — 6 scenari canale × OS

Tracciatura A→Z per scenario: click (o discovery) → install → attribution → eventi → contratto → S2S ritorno → riga BigQuery. Spina dorsale = viaggio dati; per ogni step anche config richiesta e failure mode.

Doc madre (glossario + concetti, una sola fonte per concetto): [`../attribution-a-to-z.md`](../attribution-a-to-z.md)

## Matrice scenari

| # | Scenario | Tipo attribution | Spec (fatti bloccati) | Flow doc | Nota distintiva |
|---|----------|------------------|----------------------|----------|-----------------|
| 01 | Google Ads × Android | deterministico | [specs/01](specs/01-gads-android.md) | `01-gads-android.md` | caso base: install referrer = ponte |
| 02 | Meta × Android | deterministico | [specs/02](specs/02-meta-android.md) | `02-meta-android.md` | referrer criptato → decryption key |
| 03 | Apple Search Ads × iOS | deterministico quasi pieno | [specs/03](specs/03-asa-ios.md) | `03-asa-ios.md` | AdServices token, no ATT, no SKAN |
| 04 | Google Ads × iOS | MISTO | [specs/04](specs/04-gads-ios.md) | `04-gads-ios.md` | split determ/SKAN, gap allocation |
| 05 | Meta × iOS | MISTO | [specs/05](specs/05-meta-ios.md) | `05-meta-ios.md` | il più difficile: SKAN-dipendente + finestra 7d vs ciclo lungo |
| 06 | Organic × store | residuale | [specs/06](specs/06-organic.md) | `06-organic.md` | bucket di default, bivio OneLink, baseline incrementality |

Ordine di lettura consigliato = ordine numerico (dal semplice al difficile; i misti iOS assumono digeriti i deterministici).

## Pipeline di produzione

```
[Claude]  specs/ (fatti bloccati)  ← FATTO
    ↓
[GLM loop — GLM-RUNBOOK-1.md]  6 flow doc MD, 1 per iterazione, 1 commit ciascuno
    ↓
[review Claude → review Alessandro]  gate umano
    ↓
[GLM — GLM-RUNBOOK-2.md]  attribution-flows.html (visuale unico, selettore 6 scenari)
```

Regole vincolanti per l'esecutore: nei runbook. Struttura obbligatoria dei flow doc: [`specs/TEMPLATE.md`](specs/TEMPLATE.md).

I marker `[DA VERIFICARE: ...]` negli spec/doc = debito informativo dichiarato: punti dove le fonti 2026 non bastavano — da risolvere con doc ufficiale o test sul campo, MAI di fantasia.
