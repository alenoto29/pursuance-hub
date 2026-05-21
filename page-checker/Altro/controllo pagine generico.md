---
description: "Audit universale pagine papernest.it su 5 pilastri. Trigger: 'audit generico', 'controlla pagina', URL papernest.it."
---

**PRIMA DI QUALSIASI COSA**: leggi `Caveman/CLAUDE.md` e attiva caveman ultra per tutto l'output di questa skill.

# Controllo Pagine Generico

## Output Rules (PRIORITÀ MASSIMA)

- **Solo finding negativi.** Zero commenti positivi, zero "tutto ok", zero "confermato ✓".
- **No rewrite proposte** salvo richiesta esplicita.
- **No CTA analysis** — ignorare completamente box CTA, numeri e orari papernest, pulsanti papernest, rating Trustpilot papernest, claim "X milioni di clienti" papernest.
- **Formato compatto**: lista puntata, non tabelle. Frasi brevi. Niente intestazioni verbose.
- **Riepilogo finale**: solo conteggio (X critici, Y medi, Z bassi) + verdetto.

## Output Template

```
**[CRITICO]** Titolo finding — posizione — fix in una riga.
**[MEDIO]** ...
**[BASSO]** ...

---
X critici | Y medi | Z bassi — Verdetto: [Fix necessari ⚠ | Da revisionare ✗]
```

## 5 Pilastri

### 1. Fact Check (PRIORITÀ 1)
- Cerca news "[fornitore] 2025 2026" prima di validare claim.
- Ogni numero tel, prezzo, procedura: verifica fonte ufficiale.
- Prezzi senza data validità = finding Medio automatico.
- Verdetto per claim: solo ✗ Errato o ⏰ Obsoleto o ⚠ Non confermato (non riportare ✓).

### 2. Italiano (Grammatica + Sintassi)
- Riferimenti: `[italian-patterns.md]`, `[italian-exemplars.md]`.
- Flag: concordanze errate, congiuntivi sbagliati, reggenze, articoli, accenti/apostrofi.
- Punto decimale inglese (0.11) in testo italiano = Basso.
- Registro: tu costante. Mismatch tu/Lei = Critico.
- Gulpease: calcola su 3 campioni. Riporta solo se fuori range 55-70.

### 3. AI/Spam Detection
- Riferimento: `[spam-ai-detection.md]`.
- Flag: H2 near-duplicate (stesse prime 5 parole), H2 troppo corta (<15ch) o troppo lunga (>80ch), title case eccessivo, frasi AI-filler, trattino `-` usato come virgola.
- Riporta solo H2 con verdict YELLOW/RED.
- Structural: repeated_h2_starter solo se ≥40% + ≥3 H2.

### 4. Internal Linking
- Riferimento: `[link_pool.json]` + `[internal-linking-rules.md]`.
- Target: ≥10 link in-body. Se <10: finding Medio + N proposte con posizione (H2+frase+anchor).
- Flag: broken link (Critico), anchor generico ("clicca qui", "scopri"), anchor irrilevante (<0.30 match).
- Cannibalization: flag se altra pagina pool condivide ≥3 token con H1.
- Proposte: min `max(10-N, 5)`. Formato: `Anchor → URL — sotto [H2], [frase]`.

### 5. Mobile UX
- Flag: tabelle senza wrapper (overflow risk), muri di testo >200 parole senza heading/grassetto, testo dentro callout/card con poco spazio.

## Anti-complacency
Pass 2 silenzioso se pilastro produce 0 finding. Non documentarlo nel report salvo se trova qualcosa.

## On Error
Vedi `[retry.md]`.
