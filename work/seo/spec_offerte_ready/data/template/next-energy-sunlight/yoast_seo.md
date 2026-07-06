# Yoast SEO — Sorgenia Next Energy Sunlight

**Pagina**: Sorgenia Next Energy Sunlight Luce e Gas (dual fuel indicizzata PUN+0,006 / PSV+0,05, spread bloccato 12 mesi, bonus benvenuto 80 €, 100% green GO GSE)
**Data**: 2026-04-17
**Status**: pronta per deploy WP (da incollare nei campi Yoast)

---

## 0. H1 — Titolo della pagina WordPress

In WordPress il campo "Title" del post/page diventa l'H1 visibile della pagina (gestito dal theme Papernest). Va tenuto **diverso dal SEO Title**.

### H1 principale (consigliato)
```
Sorgenia Next Energy Sunlight: luce e gas indicizzati 100% green con bonus 80 €
```
→ **78 caratteri** — focus keyphrase + USP green + bonus

### Alternative

**Alt A — focus spread minimo**:
```
Sorgenia Next Energy Sunlight: spread luce 0,006 €/kWh bloccato 12 mesi
```
→ 71 caratteri (numeri concreti = rich snippet friendly)

**Alt B — focus dual fuel**:
```
Sorgenia Next Energy Sunlight Luce e Gas: indicizzata PUN e PSV con bonus 80 €
```
→ 78 caratteri

**Alt C — focus bonus benvenuto**:
```
Sorgenia Next Energy Sunlight: 80 € di bonus benvenuto e luce 100% rinnovabile
```
→ 78 caratteri

### Regole
- **Un solo H1 per pagina** (Post Title WP). I 9 H2 del `codice_testo.html` vengono dopo.
- **Focus keyphrase "sorgenia next energy sunlight" all'inizio** dell'H1 (entro le prime 4 parole).
- **Non ripetere verbatim il SEO Title**.
- Valutare Alt A se Google rich snippet con numeri è desiderato (testi con cifre hanno +12% CTR su query transazionali secondo studi Ahrefs 2024).

---

## 1. Snippet (Google preview)

### SEO Title (max 60 caratteri)
```
Sorgenia Next Energy Sunlight: luce e gas green
```
→ **47 caratteri** ✓

**Alternativa A** (con brand papernest):
```
Next Energy Sunlight Sorgenia: luce e gas | papernest
```
→ **53 caratteri** ✓

**Alternativa B** (focus spread basso):
```
Sorgenia Next Energy Sunlight: spread 0,006 €/kWh
```
→ **49 caratteri** ✓

### Meta Description (max 156 caratteri)
```
Sorgenia Next Energy Sunlight: luce PUN+0,006 €/kWh e gas PSV+0,05 €/Smc, spread bloccato 12 mesi. Bonus benvenuto 80 €, 100% green GO GSE. Solo online.
```
→ **155 caratteri** ✓

**Alternativa** (più CTA-focus):
```
Scopri Sorgenia Next Energy Sunlight: indicizzata dual fuel con spread 0,006 €/kWh, bonus 80 €, sconto fedeltà fino al 20%. Attiva online con papernest.
```
→ **150 caratteri** ✓

### Slug (URL)
```
next-energy-sunlight
```
→ URL completa: `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/sorgenia/offerte/next-energy-sunlight/`

### Breadcrumbs Title
```
Next Energy Sunlight
```

---

## 2. Focus Keyphrase

### Principale
```
sorgenia next energy sunlight
```
- **Volume Ahrefs**: 300 (Italia, branded transactional)
- **Serp intent**: transactional/commercial branded
- **Presenza nel testo**: H1 (1×), SEZ.1 H2 (1×), SEZ.3 H2 (1×), SEZ.5 H2 + SEZ.7 H2, body (35+×)

### Sinonimi/varianti (Yoast "Keyphrase synonyms")
```
next energy sunlight, sunlight sorgenia, offerta sorgenia next energy sunlight
```

### Additional Keyphrases (Yoast Premium — 1 per box)

1. **`sorgenia next energy sunlight luce e gas`** (Volume 150)
   - Presenza: H1, SEZ.1 tabella dual fuel, SEZ.5 H2
2. **`next energy sunlight sorgenia`** (Volume 60)
   - Presenza: SEZ.1 H2, SEZ.7 body
3. **`sorgenia next energy sunlight luce`** (Volume 40)
   - Presenza: SEZ.4 H3 card "Next Energy Sunlight Luce"
4. **`sorgenia next energy sunlight luce e gas recensioni`** (Volume 40)
   - Presenza: SEZ.3 H2 ("cosa dicono i clienti") + 5 review cards
5. **`sorgenia next energy sunlight recensioni`** (Volume 20)
   - Presenza: SEZ.3 H2 + body recensioni
6. **`sorgenia next energy sunlight gas`** (Volume 10)
   - Presenza: SEZ.1 tabella riga gas (PSV+0,05), SEZ.5 H3 spread gas

---

## 3. Social — Open Graph (Facebook, LinkedIn, WhatsApp)

### Facebook Title
```
Sorgenia Next Energy Sunlight: luce e gas 100% green | papernest
```
→ **64 caratteri**

### Facebook Description
```
Sorgenia Next Energy Sunlight: spread luce 0,006 €/kWh (PUN) e gas 0,05 €/Smc (PSV), bloccati 12 mesi. Bonus benvenuto 80 €, 100% rinnovabile GO GSE, gas CO₂ neutro. Solo online.
```
→ **183 caratteri**

### Facebook Image
**Dimensione consigliata**: 1200×630 px
**Contenuto suggerito**: logo Sorgenia (verde `#00C389`) + claim "Bonus 80 € + spread 0,006 €/kWh, 100% green"
**Nome file WP**: `sorgenia-next-energy-sunlight-og-1200x630.jpg`
**Alt text**: "Sorgenia Next Energy Sunlight — offerta luce e gas indicizzata PUN/PSV con bonus benvenuto su papernest"

---

## 4. Social — Twitter Cards

### Twitter Title
```
Sorgenia Next Energy Sunlight: luce e gas 100% green | papernest
```

### Twitter Description
```
Spread luce 0,006 €/kWh + gas 0,05 €/Smc bloccati 12 mesi. Bonus 80 €, 100% rinnovabile GO GSE. Attiva Next Energy Sunlight con papernest.
```
→ **138 caratteri**

### Twitter Card Type
```
summary_large_image
```

### Twitter Image
Stessa OG image (1200×630)

---

## 5. Advanced (Yoast > Advanced tab)

### Meta Robots
```
Index: Yes
Follow: Yes
```

### Canonical URL
```
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/sorgenia/offerte/next-energy-sunlight/
```

### Redirect da URL legacy
**Action**: verificare se esistono pagine preesistenti tipo `/sorgenia/next-energy-sunlight/` o `/sorgenia-sunlight/`; impostare 301 verso canonical se necessario.

---

## 6. Yoast Readability + SEO score target

| Metrica | Target | Note |
|---|---|---|
| Yoast SEO score | 🟢 Good | Focus keyphrase in H1, meta, intro, URL, alt; density 0.8-1.5% |
| Readability score | 🟢 Good | Frasi <20 parole 75%+, voce passiva <10% |
| Keyphrase density | 0.8-1.5% | "sorgenia next energy sunlight" ~35× sul body |
| Meta description length | 120-156 | 155 ✓ |
| Title length | 40-60 | 47 ✓ |
| Internal links | ≥3 | presenti ✓ |
| Outbound links | ≥1 | sorgenia.it + ARERA ✓ |

---

## 7. Schema / Structured Data

⚠️ **JSON-LD rimosso per decisione manager**. Yoast Schema:

```
Page type: Web Page
Article type: None
```

Non aggiungere Product/FAQPage/Offer schema manualmente.

---

## 8. Taxonomy & category

**Categoria WP suggerita**: `Offerte luce e gas` o `Offerte Sorgenia` (child se esiste)
**Tag WP suggeriti**: `sorgenia`, `offerta-indicizzata`, `pun`, `psv`, `luce-gas`, `100-rinnovabile`, `bonus-benvenuto`, `dual-fuel`

---

## 9. Checklist pre-pubblicazione

- [ ] **H1 (Post Title WP)** copiato dalla sez. 0 — `Sorgenia Next Energy Sunlight: luce e gas indicizzati 100% green con bonus 80 €`
- [ ] Focus keyphrase `sorgenia next energy sunlight` salvata in Yoast
- [ ] SEO title 47 car. incollato
- [ ] Meta description 155 car. incollata
- [ ] Slug `next-energy-sunlight` verificato
- [ ] Canonical URL impostata
- [ ] OG image 1200×630 caricata in media library
- [ ] Alt text OG image
- [ ] Twitter card type = summary_large_image
- [ ] Robots: index, follow
- [ ] Yoast Article type = None (no JSON-LD Article)
- [ ] Categoria + tag assegnati
- [ ] 6 additional keyphrases inserite (Yoast Premium)
- [ ] Anteprima snippet Google verificata
- [ ] Redirect 301 da eventuali URL legacy impostata
- [ ] Yoast SEO score 🟢 + Readability 🟢

---

## 10. Note formula prezzi

- **Luce**: PUN + 0,006 €/kWh (spread minimo del segmento indicizzato), quota fissa 80,40 €/anno (6,70 €/mese). Stima effettiva marzo 2026: 0,1204 €/kWh (PUN 0,1144 + 0,006).
- **Gas**: PSV + 0,05 €/Smc, quota fissa 80,40 €/anno. Stima effettiva: 0,517 €/Smc (PSV 0,467 + 0,05).
- **Spread 2° anno**: luce passa a 0,03 €/kWh (5×), gas a 0,20 €/Smc (4×). Comunicare sempre la salita post-12 mesi.
- **Sconto fedeltà**: 5% (1° anno) → 10% → 15% → 20% (dal 4°) sulla quota fissa, mitiga aumento spread.
- **Bonus benvenuto**: 80 € totali in bolletta (non cumulabile con altre promo).
- **Energia**: 100% rinnovabile certificata GO GSE; gas con compensazione CO₂.
- **Tariffa**: solo monoraria (no bioraria/multioraria per questa offerta).
