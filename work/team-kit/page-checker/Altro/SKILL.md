---
name: verifica-informazioni
description: "Audit rigoroso pagina papernest.it: heading AI/spam, fact-check (priorità 1), internal linking. No CTA. No Pilastro Italiano salvo flag /lang. Trigger: 'check page', 'controlla pagina', 'verifica informazioni', URL papernest.it."
---

# Verifica Informazioni

## ⛔ Pre-check obbligatorio (PRIMA di tool call)

1. Caveman attivo? Se NO → STOP. Output: `⛔ Skill richiede caveman attivo. Lancia /caveman ultra poi riprova.`
2. URL papernest.it valido? Se NO → STOP.
3. Caveman conferma: leggere `Caveman/skills/caveman/SKILL.md` se modalità incerta.

## Output Rules

- Solo finding negativi. Zero "✓ confermato", zero positivi.
- No rewrite proposte salvo richiesta.
- No CTA, no Trustpilot papernest, no claim "X clienti" papernest, no orari papernest.
- Fonti finali: sì (link a fonti primarie usate per fact-check).
- Caveman ultra forzato. Lista puntata, no tabelle verbose.

## Output Template

```
**[CRITICO]** Titolo — posizione — fix una riga.
**[MEDIO]** ...
**[BASSO]** ...

---
X critici | Y medi | Z bassi — Verdetto: [Pubblicabile ✓ | Fix necessari ⚠ | Da revisionare ✗]

Fonti: [Nome](URL) · [Nome](URL)
```

## Gotchas (solo questi, resto nei reference)

- **Hera/EstEnergy migrazione 07/2024**: numeri verdi cambiati (es. 800.995.900). Sospetto su pagine Hera-related.
- **Prezzi senza data validità** = Medio automatico (mai accettare "si capisce").
- **Target linking ≥10 in-body**, conta esclude header/footer/breadcrumb e link esterni.
- **Pool stale**: se `link_pool.json` > 30gg, flag.

## Pilastro 1: Heading AI/Spam

Riferimento: `references/spam-ai-detection.md` (lazy, leggi se sospetto).
Check rapido: superlativi stack, query-like, near-duplicate (stesse 5 parole iniziali), >80ch, <15ch, emoji in heading, "guida completa"/"tutti i contatti" AI filler.
Report solo H1/H2 YELLOW/RED.

## Pilastro 2: Fact-Check (PRIORITÀ 1)

### Step 1 — Estrazione claim per sezione

Per ogni H2/sezione estrai: telefoni, WhatsApp, fax, email, PEC, orari, prezzi €/kWh €/Smc, riferimenti normativi (delibere ARERA/MIMIT — citare articolo), procedure dichiarate, claim comparativi ("nessun altro"), dati aziendali (anno, n. clienti, certificazioni), date validità.

Non saltare claim "ovvi" — numeri principali sempre verificati.

### Step 2 — Gerarchia fonti

| Stato | Significato |
|---|---|
| ✓ Confermato | Fonte primaria (sito fornitore, PDF delibera) **o** primaria + segugio.it/facile.it |
| ~ Approssimato | Vero sostanza, impreciso dettaglio |
| ⚠ Non confermato | Solo fonte secondaria non qualificata (selectra, mondomobileweb, luce-gas.it) o nessuna |
| ✗ Errato | Fonte contraddice |
| ⏰ Obsoleto | Era vero, ora no |

**Regole speciali:**
- Telefoni → verifica primaria obbligatoria. Se nascosto nel sito ufficiale: `✓ ma nascosto in [sezione]`.
- Normativi → PDF delibera obbligatorio, articolo esatto. Analisi studi legali = non qualificata.
- Comparativi → check facile/segugio/luce-gas/SOStariffe. ✓ solo se 0 competitor lo citano.
- Prezzi senza data esplicita → ⚠ automatico.
- **Cerca sempre news 2025/2026** prima di validare.

### Step 3 — Pass 2

Se 0 finding al pass 1: claim impliciti, unità misura, citazioni datate, versioni aggiornate delibere. Silenzioso (no doc se 0 risultati).

## Pilastro 3: Italiano (OPZIONALE)

Default: SKIP. Solo se utente lancia con flag `/lang` o errori gramm evidenti a colpo d'occhio.
Riferimento lazy: `references/italian-patterns.md`.

## Pilastro 4: Internal Linking

Riferimento: `references/internal-linking-rules.md` + `references/link_pool.json`.

Check:
- Conta link in-body (escludi nav/footer/breadcrumb/esterni).
- Target ≥10. Se <10 → Medio fisso + proporre `10 - N` link con posizione esatta (H2/frase/anchor).
- L1: target esiste in pool? No → Critico (broken).
- L2: anchor fingerprint overlap ≥0.60. Sotto → Medio.
- L3: anchor generico ("clicca qui", "scopri", "leggi") → Medio.
- Cannibalization: pool entry condivide ≥3 token con H1 → flag.

## Runtime

1. Caveman check (vedi sopra).
2. WebFetch URL + WebSearch fornitore parallelo.
3. Eventuale WebFetch sito ufficiale per claim critici.
4. Grep link_pool.json per verifica link.
5. Compose report compact secondo Output Template.

## On error

404/timeout → STOP, segnala URL.
Pool mancante → segnala, no audit P4.
