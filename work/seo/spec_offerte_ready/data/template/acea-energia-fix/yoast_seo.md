# Yoast SEO — Acea Energia Fix

**Pagina**: Acea Energia Fix (dual fuel luce + gas, prezzo fisso 12 mesi)
**Data**: 2026-04-13
**Status**: pronta per deploy WP (da incollare nei campi Yoast)

---

## 0. H1 — Titolo della pagina WordPress

In WordPress il campo "Title" del post/page diventa l'H1 visibile della pagina (gestito dal theme Papernest). Va tenuto **diverso dal SEO Title** per massimizzare copertura keyword.

### H1 principale (consigliato)
```
Acea Energia Fix: luce 100% rinnovabile e gas a prezzo bloccato 12 mesi
```
→ **71 caratteri** — include focus keyphrase + USP sostenibilità + durata

### Alternative

**Alt A — più compatto, focus prezzo**:
```
Acea Energia Fix: offerta luce e gas a prezzo fisso 12 mesi
```
→ 59 caratteri

**Alt B — focus sostenibilità**:
```
Acea Energia Fix: l'offerta luce e gas a prezzo fisso 100% sostenibile
```
→ 70 caratteri

**Alt C — più caldo/marketing**:
```
Acea Energia Fix: 12 mesi di prezzo bloccato su luce green e gas con compensazione CO2
```
→ 86 caratteri (ai limiti, meglio non superare 90)

### Regole
- **Un solo H1 per pagina** (il Post Title WP). I 9 H2 del `codice_testo.html` vengono dopo e non entrano in conflitto.
- **Focus keyphrase "acea energia fix" DEVE essere all'inizio** dell'H1 (entro le prime 5 parole).
- **Non ripetere verbatim il SEO Title** (Yoast dà warning). Il consigliato sopra differisce dal SEO Title "Acea Energia Fix: luce e gas prezzo fisso 12 mesi".

---

## 1. Snippet (Google preview)

### SEO Title (max 60 caratteri — hard cap Yoast)
```
Acea Energia Fix: luce e gas prezzo fisso 12 mesi
```
→ **50 caratteri** ✓

**Alternativa A** (se il brand "papernest" è obbligatorio nel title):
```
Acea Energia Fix: luce e gas a prezzo fisso | papernest
```
→ **55 caratteri** ✓

**Alternativa B** (focus su green):
```
Acea Energia Fix: luce rinnovabile a prezzo fisso
```
→ **49 caratteri** ✓

### Meta Description (max 156 caratteri — Yoast sweet spot 140-156)
```
Acea Energia Fix blocca il prezzo di luce e gas per 12 mesi: 0,181 €/kWh + 96 €/anno. Luce 100% rinnovabile e gas con compensazione CO2.
```
→ **139 caratteri** ✓

**Alternativa** (più CTA-focus):
```
Scopri Acea Energia Fix: prezzo luce 0,181 €/kWh e gas 0,660 €/Smc bloccati 12 mesi. Energia green certificata. Attiva online con papernest.
```
→ **143 caratteri** ✓

### Slug (URL)
```
acea-energia-fix
```
→ URL completa: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/acea-energia-fix/`

### Breadcrumbs Title
```
Acea Energia Fix
```

---

## 2. Focus Keyphrase

### Principale
```
acea energia fix
```
- **Volume Ahrefs**: n/d diretto (kw branded + offerta)
- **Serp intent**: transactional
- **Presenza nel testo**: H1 (1×), SEZ.1 H2 (1×), SEZ.5 H2 (1×), testo body (35+×)

### Sinonimi/varianti (Yoast "Keyphrase synonyms" — sotto focus keyphrase)
```
acea fix, acea energia fix luce, offerta acea fix
```

### Additional Keyphrases (Yoast Premium — 1 per box)

1. **`acea fix luce`** (Volume 450)
   - Presenza: SEZ.1 table, SEZ.5 H3, FAQ 1, FAQ 2
2. **`acea fix luce e gas`** (Volume 300)
   - Presenza: H1, SEZ.6 H2, SEZ.7 H2
3. **`acea fix luce recensioni`** (Volume 60)
   - Presenza: SEZ.3 H2 ("Esperienze e recensioni di chi ha scelto Acea Energia Fix")
4. **`acea fix recensioni`** (volume stimato n/d)
   - Presenza: SEZ.3 body + review cards
5. **`offerta acea fix luce`** (Volume n/d)
   - Presenza: SEZ.8 H2 ("Attivazione Acea Energia Fix")

---

## 3. Social — Open Graph (Facebook, LinkedIn, WhatsApp)

### Facebook Title
```
Acea Energia Fix: luce e gas a prezzo fisso 12 mesi | papernest
```
→ **62 caratteri** (OG admette fino a ~95, ok)

### Facebook Description
```
Scopri Acea Energia Fix: luce 100% rinnovabile a 0,181 €/kWh e gas con compensazione CO2 a 0,660 €/Smc, prezzi bloccati 12 mesi. Attivazione online con papernest.
```
→ **165 caratteri** (OG admette fino a ~300, ok)

### Facebook Image
**Dimensione consigliata**: 1200×630 px
**Contenuto suggerito**: logo Acea Energia + claim "Prezzo fisso 12 mesi, 100% rinnovabile"
**Nome file WP**: `acea-energia-fix-og-1200x630.jpg`
**Alt text**: "Acea Energia Fix — offerta luce e gas a prezzo fisso 12 mesi su papernest"

*Action: chiedere al designer l'asset, oppure usare il logo Acea Energia su background lilac papernest (`--pn-lilac`).*

---

## 4. Social — Twitter Cards

### Twitter Title (stesso del FB è ok)
```
Acea Energia Fix: luce e gas a prezzo fisso 12 mesi | papernest
```

### Twitter Description
```
Luce 100% rinnovabile a 0,181 €/kWh e gas con compensazione CO2, bloccati 12 mesi. Attiva Acea Energia Fix online con papernest.
```
→ **131 caratteri** (Twitter cap 200)

### Twitter Card Type
```
summary_large_image
```

### Twitter Image
Stessa OG image (1200×630 va bene anche per Twitter Large Image)

---

## 5. Advanced (Yoast > Advanced tab)

### Meta Robots
```
Index: Yes
Follow: Yes
```

### Canonical URL
```
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/offerte/acea-energia-fix/
```

### Redirect da URL legacy
**Action**: verificare se esiste già una pagina `/luce-gas/fornitori-energia-elettrica/acea/offerte/acea-fix/` o simile. Se sì, impostare 301 redirect verso la canonical sopra.

---

## 6. Yoast Readability + SEO score target

| Metrica | Target | Note |
|---|---|---|
| Yoast SEO score | 🟢 Good (verde) | Focus keyphrase presente in H1, meta, intro, URL, alt; density 0.8-1.5% |
| Readability score | 🟢 Good | Frasi <20 parole 75%+, voce passiva <10%, paragrafi <150 parole |
| Keyphrase density | 0.8-1.5% | "acea energia fix" apparirà ~35+ volte su ~4.300 parole = 0.8% ✓ |
| Meta description length | 120-156 | 139 ✓ |
| Title length | 40-60 | 50 ✓ |
| Images with alt text | 100% | review stars + logo fornitore devono avere alt |
| Internal links | ≥3 | 14 presenti ✓ |
| Outbound links | ≥1 | link ufficiale aceaenergia.it + ARERA ✓ |

---

## 7. Schema / Structured Data

⚠️ **Per decisione del manager Papernest il JSON-LD è rimosso da queste pagine** (vedi CLAUDE.md di spec_offerte_ready). Yoast Schema va impostato a:

```
Page type: Web Page
Article type: None (disabilita il blocco Article di Yoast)
```

Non aggiungere Product schema, FAQPage schema, o Offer schema manualmente.

---

## 8. Taxonomy & category

**Categoria WP suggerita**: `Offerte luce e gas` o `Offerte Acea Energia` (se esiste come child)
**Tag WP suggeriti**: `acea-energia`, `offerta-fissa`, `luce-gas`, `12-mesi`, `rinnovabile`

---

## 9. Checklist pre-pubblicazione

- [ ] **H1 (Post Title WP)** copiato dalla sez. 0 — `Acea Energia Fix: luce 100% rinnovabile e gas a prezzo bloccato 12 mesi`
- [ ] Focus keyphrase `acea energia fix` salvata in Yoast
- [ ] SEO title 50 car. incollato
- [ ] Meta description 139 car. incollata
- [ ] Slug `acea-energia-fix` verificato
- [ ] Canonical URL impostata
- [ ] OG image 1200×630 caricata in media library
- [ ] Alt text OG image
- [ ] Twitter card type = summary_large_image
- [ ] Robots: index, follow
- [ ] Yoast Article type = None (no JSON-LD Article)
- [ ] Categoria + tag assegnati
- [ ] 5 additional keyphrases inserite (Yoast Premium)
- [ ] Anteprima snippet Google verificata
- [ ] Redirect 301 da eventuali URL legacy impostata
- [ ] Yoast SEO score 🟢 + Readability 🟢
