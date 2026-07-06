# Istruzioni Manuali WordPress — Pagina "Migliori Offerte Gas"

URL: https://www.papernest.it/luce-gas/compara/offerte-gas/

---

## 1. TITLE TAG (Yoast/RankMath)

**Attuale**: Migliori Offerte Gas: quali sono le tariffe più convenienti ora?
**Nuovo**: Migliori Offerte Gas Casa $italy_mese_anno$: confronta le tariffe | Papernest

> Se il CMS non supporta variabili nel title, usare manualmente: "Migliori Offerte Gas Casa Marzo 2026: confronta le tariffe | Papernest" e aggiornare ogni mese.

---

## 2. META DESCRIPTION (Yoast/RankMath)

**Attuale**: Quali sono e come trovare le migliori tariffe gas per la propria utenza di casa? Scopriamo di più sulle proposte convenienti per risparmiare!
**Nuova**: Confronta le migliori offerte gas casa di $italy_mese_anno$: Acea, Eni, Edison e altri. Prezzo fisso da 0,375 €/Smc. Classifica aggiornata + guida alla scelta.

---

## 3. H1 (template pagina, se modificabile da WP)

**Attuale**: Le migliori offerte gas: un confronto delle tariffe più convenienti del momento - L'analisi di Papernest (104 chars)
**Nuovo**: Migliori offerte gas casa: le tariffe più convenienti di $italy_mese_anno$ (~70 chars)

> Se l'H1 viene dal template e non e modificabile nel content editor, chiedere al dev team di aggiornarlo.

---

## 4. SCHEMA MARKUP (JSON-LD)

### 4a. AGGIUNGERE — FAQPage
Aggiungere questo blocco nel campo schema o nel template della pagina. Le risposte devono corrispondere al testo delle FAQ nel contenuto.

```json
{
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Qual è la migliore offerta gas per risparmiare?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "A $italy_mese_anno$ la migliore offerta gas è Acea Sprint Web con prezzo variabile indicizzato e contributo fisso di 8 €/mese. Per chi preferisce il prezzo fisso, Edison Web Gas offre il corrispettivo gas più basso del mercato."
      }
    },
    {
      "@type": "Question",
      "name": "Qual è il fornitore gas più conveniente?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "I fornitori gas più convenienti di $italy_mese_anno$ sono Acea Energia (Sprint Web), Edison (Web Gas) e Engie (VedoChiaro). La scelta dipende dal profilo di consumo e dalla preferenza tra prezzo fisso e variabile."
      }
    },
    {
      "@type": "Question",
      "name": "Quanto costa il gas al metro cubo nel 2026?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Il prezzo del gas al metro cubo dipende dal tipo di offerta. L'indice PSV (Punto di Scambio Virtuale), riferimento per il prezzo all'ingrosso in Italia, si attesta intorno a 0,53 €/Smc a marzo 2026. Le migliori offerte a prezzo fisso partono da circa 0,37 €/Smc."
      }
    },
    {
      "@type": "Question",
      "name": "Meglio prezzo fisso o variabile per il gas?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Il prezzo fisso garantisce stabilità: sai quanto paghi per 12-24 mesi. Il prezzo variabile (indicizzato PSV) segue il mercato e può essere più economico nei periodi di ribasso. Se il PSV è alto e le offerte fisse sono competitive, conviene il fisso. Se il PSV è basso e in calo, il variabile può far risparmiare."
      }
    },
    {
      "@type": "Question",
      "name": "Come cambiare fornitore gas?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Cambiare fornitore gas è gratuito e semplice: 1) Confronta le offerte disponibili, 2) Scegli il nuovo fornitore e attiva online o telefonicamente, 3) Il passaggio avviene in automatico entro 1-2 mesi, senza interruzione del servizio e senza costi."
      }
    },
    {
      "@type": "Question",
      "name": "Qual è il fornitore luce e gas più economico nel 2026?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Per un'offerta combinata luce e gas, i fornitori più economici di $italy_mese_anno$ includono Acea, Edison e Sorgenia. Le tariffe dual (luce + gas insieme) possono offrire sconti aggiuntivi rispetto alle attivazioni singole."
      }
    }
  ]
}
```

### 4b. AGGIUNGERE — Article
```json
{
  "@type": "Article",
  "headline": "Migliori offerte gas casa: le tariffe più convenienti di $italy_mese_anno$",
  "author": {
    "@type": "Person",
    "name": "Daniele Pjetri",
    "url": "https://www.papernest.it/redazione/daniele-pjetri/"
  },
  "publisher": {
    "@type": "Organization",
    "name": "Papernest.it"
  },
  "datePublished": "2025-07-23",
  "dateModified": "2026-03-23"
}
```

### 4c. FIX — BreadcrumbList
Aggiungere il 4° livello:
```json
{ "@type": "ListItem", "position": 4, "name": "Offerte Gas", "item": "https://www.papernest.it/luce-gas/compara/offerte-gas/" }
```

### 4d. FIX — WebPage URL
Cambiare `"url": "https://www.papernest.it/offerte-gas/"` in:
```json
"url": "https://www.papernest.it/luce-gas/compara/offerte-gas/"
```

### 4e. RIMUOVERE — SoftwareApplication
Eliminare il blocco `SoftwareApplication` dallo schema, non è pertinente per questa pagina.

---

## 5. SITEMAP XML

Verificare che questi URL NON siano nella sitemap:
- /luce-gas/compara/offerte-gas/#top-3
- /luce-gas/compara/offerte-gas/#migliori-offerte
- /luce-gas/compara/offerte-gas/#prezzo-fisso
- /luce-gas/compara/offerte-gas/#prezzo-variabile

Se presenti, rimuoverli. Questi fragment generano 21K impressions con 0 click e cannibalizzano la pagina principale.

---

## 6. OG IMAGE

L'immagine OG attuale (804x300) è generica. Valutare aggiornamento con immagine che mostri confronto offerte/prezzi per aumentare CTR da social.

---

## 7. AGGIORNAMENTO MENSILE

Ogni mese, aggiornare:
- Title tag (mese + anno)
- Meta description (mese + anno + best offer)
- dateModified nello schema Article
- Prezzi e offerte nel contenuto
