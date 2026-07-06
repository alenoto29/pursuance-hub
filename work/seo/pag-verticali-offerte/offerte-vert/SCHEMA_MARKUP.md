# Schema Markup — pagina verticale offerte luce

Riferimento per il JSON-LD da iniettare nella pagina `/luce-gas/compara/offerte-luce-prezzo-fisso/` quando la bozza va live. **Non integrato nel codice HTML dei componenti** — questo file è la fonte canonica per quando sarà il momento di inserirlo.

## Filosofia

Schema markup = hint strutturati per Google. Ben fatti comunicano a Google **chi sei, cosa fai e cosa c'è in pagina** + abilitano rich result in SERP (FAQ, breadcrumb, stelline, prezzo, disponibilità). Mal fatti causano warning in Search Console o — peggio — manual action.

**Regola 1 — No dati inventati**: mai fabbricare dati che non siano verificabili sulla pagina visibile. Se la pagina dice "4 offerte" e lo schema dice "40 offerte", è structured data spam → penalty.

**Regola 2 — Coerenza con il visible**: uno schema markup non serve se non è coerente col contenuto visibile. Prima scrivi il contenuto, poi tagghi ciò che già esiste.

**Regola 3 — Identità prima di tutto**: il punto #1 di questa pagina è comunicare a Google che **papernest è un'organizzazione di comparazione offerte**, non un generico publisher editoriale né un fornitore. Il blocco `Organization` è l'asset più strategico — lo mettiamo prominentemente e lo cross-referenziamo da ogni altro schema via `@id`.

**Regola 4 — Pattern `@graph`**: usiamo un singolo `<script type="application/ld+json">` con **un array `@graph`** che contiene tutti i nodi (Organization, WebSite, Article, ItemList, Offer ×N, FAQPage, BreadcrumbList). Ogni nodo ha `@id` univoco e viene cross-referenziato. È il pattern più pulito e Google consolida meglio.

---

## Dove iniettare il JSON-LD in WordPress

Tutto il markup va in **un singolo `<script type="application/ld+json">`** al fondo del blocco 10 FAQ (ultima cosa prima della chiusura di `codice_testo`).

```html
<!-- Alla fine di 10_faq.html, come ultimo elemento del blocco codice_testo -->
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    { /* Organization — chi è papernest */ },
    { /* WebSite — il sito come pubblicazione */ },
    { /* WebPage — la pagina corrente */ },
    { /* Article — il contenuto editoriale */ },
    { /* ItemList — la lista ordinata delle offerte */ },
    /* Offer ×N inline dentro ItemList */
    { /* FAQPage — le 12 FAQ */ },
    { /* BreadcrumbList */ }
  ]
}
</script>
```

**Nota WP**: il Flavor editor può strippare tag `<script>` nei campi `codice_testo`. **Verificare in preview**. Se accade, inserire tramite filtro `wp_head` o plugin SEO (Rank Math / Yoast) che supporti JSON-LD custom.

---

## 1. Blocco `Organization` — **identità di papernest come comparatore**

Questo è il **nodo più strategico dell'intero schema**. Comunica a Google:

- papernest è un'**organizzazione** (non una persona, non un brand fornitore)
- Il suo **servizio core** è la comparazione di offerte energia, telco e assicurazioni
- **Copre** i domini tematici: mercato libero luce, mercato libero gas, internet, mobile, assicurazioni casa
- **Conosce** entità istituzionali come ARERA, AGCOM, PUN, GME
- **Opera** in Italia

```json
{
  "@type": "Organization",
  "@id": "https://www.papernest.it/#organization",
  "name": "papernest",
  "alternateName": "papernest Italia",
  "url": "https://www.papernest.it/",
  "logo": {
    "@type": "ImageObject",
    "@id": "https://www.papernest.it/#logo",
    "url": "{URL_LOGO_PAPERNEST}",
    "width": 600,
    "height": 60,
    "caption": "papernest"
  },
  "image": { "@id": "https://www.papernest.it/#logo" },
  "description": "papernest è un servizio italiano di comparazione di offerte luce, gas, internet e telefonia mobile del mercato libero. Aiutiamo i consumatori a confrontare, scegliere e attivare le tariffe più convenienti sulla base di dati ufficiali ARERA, PUN del GME e listini aggiornati dei fornitori.",
  "slogan": "Confronta, risparmia, attiva — tutto in un posto",
  "foundingDate": "2015",
  "areaServed": {
    "@type": "Country",
    "name": "Italia",
    "sameAs": "https://it.wikipedia.org/wiki/Italia"
  },
  "knowsAbout": [
    "Comparazione offerte luce mercato libero",
    "Comparazione offerte gas mercato libero",
    "Offerte luce a prezzo fisso",
    "Offerte luce a prezzo variabile indicizzato",
    "PUN (Prezzo Unico Nazionale)",
    "GME (Gestore dei Mercati Energetici)",
    "ARERA (Autorità di Regolazione per Energia Reti e Ambiente)",
    "Fine del mercato tutelato",
    "Cambio fornitore energia elettrica",
    "Tariffe monorarie, biorarie e multiorarie",
    "Voci di bolletta energia elettrica",
    "Offerte internet fibra FTTH e FTTC",
    "Offerte telefonia mobile"
  ],
  "knowsLanguage": [
    { "@type": "Language", "name": "Italian", "alternateName": "it" }
  ],
  "makesOffer": {
    "@type": "Offer",
    "name": "Servizio di comparazione gratuita offerte energia e telco",
    "description": "Comparazione gratuita e indipendente delle tariffe del mercato libero italiano, senza costi per l'utente finale.",
    "price": "0",
    "priceCurrency": "EUR",
    "availability": "https://schema.org/InStock",
    "areaServed": { "@type": "Country", "name": "Italia" }
  },
  "serviceType": [
    "Comparazione offerte energia elettrica",
    "Comparazione offerte gas naturale",
    "Comparazione offerte internet",
    "Comparazione offerte telefonia mobile",
    "Assistenza al cambio fornitore"
  ],
  "sameAs": [
    "{URL_LINKEDIN_PAPERNEST}",
    "{URL_FACEBOOK_PAPERNEST}",
    "{URL_INSTAGRAM_PAPERNEST}",
    "{URL_YOUTUBE_PAPERNEST}",
    "https://www.papernest.com/"
  ]
}
```

### Note sul blocco Organization

- **`@type: Organization`** è la scelta safest. Alternativa più specifica: `["Organization", "ProfessionalService"]` — supportato da Google ma può generare warning se non abbiamo campi obbligatori `ProfessionalService` (indirizzo, telefono, ecc.). **Iniziare con solo `Organization`**.
- **`makesOffer`** descrive cosa papernest offre: il servizio di comparazione (gratuito). Questo è diverso dalle `Offer` nell'`ItemList` più sotto, che sono le offerte DEI FORNITORI comparate da papernest.
- **`knowsAbout`** è il campo più importante per topical authority: elenca esplicitamente gli ambiti di expertise. Google lo usa per confermare il fit tematico della pagina col dominio.
- **`serviceType`** è un'alternativa a `knowsAbout` orientata ai servizi. Li teniamo entrambi per massimizzare il segnale.
- **`areaServed: Italia`** è importante: comunica geo-scope e aiuta ranking sui localized search.
- **`sameAs`** deve puntare ai profili social ufficiali + al dominio `.com` del gruppo. Se non disponibili tutti, popolare solo quelli reali (non inventare URL).

### Placeholder Organization

| Placeholder | Esempio | Fonte |
|---|---|---|
| `{URL_LOGO_PAPERNEST}` | `https://www.papernest.it/wp-content/themes/papernest/img/logo.png` | CDN papernest |
| `{URL_LINKEDIN_PAPERNEST}` | `https://www.linkedin.com/company/papernest/` | Da verificare se esiste profilo IT |
| `{URL_FACEBOOK_PAPERNEST}` | `https://www.facebook.com/papernestitalia/` | Da verificare |
| `{URL_INSTAGRAM_PAPERNEST}` | `https://www.instagram.com/papernest_italia/` | Da verificare |
| `{URL_YOUTUBE_PAPERNEST}` | `https://www.youtube.com/@papernestitalia` | Da verificare |

**Se un canale social non esiste, rimuovere l'entry da `sameAs` — non inventare URL**.

---

## 2. Blocco `WebSite`

Descrive il sito papernest.it come pubblicazione (distinto dall'organization che la possiede). Serve per search box sitelinks e per collegare tutti gli articoli del sito a un'unica pubblicazione.

```json
{
  "@type": "WebSite",
  "@id": "https://www.papernest.it/#website",
  "url": "https://www.papernest.it/",
  "name": "papernest",
  "description": "Comparatore indipendente di offerte luce, gas, internet e telefonia mobile in Italia.",
  "publisher": { "@id": "https://www.papernest.it/#organization" },
  "inLanguage": "it-IT",
  "potentialAction": {
    "@type": "SearchAction",
    "target": {
      "@type": "EntryPoint",
      "urlTemplate": "https://www.papernest.it/?s={search_term_string}"
    },
    "query-input": "required name=search_term_string"
  }
}
```

---

## 3. Blocco `WebPage` — la pagina corrente

```json
{
  "@type": "WebPage",
  "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage",
  "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/",
  "name": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
  "description": "Confronto aggiornato delle offerte luce a prezzo fisso del mercato libero italiano con dati ARERA e PUN del GME.",
  "inLanguage": "it-IT",
  "isPartOf": { "@id": "https://www.papernest.it/#website" },
  "about": {
    "@type": "Thing",
    "name": "Offerte luce a prezzo fisso",
    "description": "Tariffe di energia elettrica del mercato libero italiano in cui il prezzo del kWh resta invariato per tutta la durata contrattuale.",
    "sameAs": "https://it.wikipedia.org/wiki/Mercato_libero_dell%27energia_elettrica"
  },
  "mainEntity": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-list" },
  "primaryImageOfPage": {
    "@type": "ImageObject",
    "url": "{URL_IMMAGINE_HERO}",
    "width": 1200,
    "height": 630
  },
  "breadcrumb": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#breadcrumb" },
  "datePublished": "{DATA_PUBBLICAZIONE_ISO}",
  "dateModified": "{DATA_MODIFICA_ISO}"
}
```

**`mainEntity: #offer-list`** è il collegamento chiave: dice a Google che **l'oggetto principale della pagina è la lista di offerte**, non l'articolo editoriale. Questo è il segnale semantico corretto per una pagina comparativa.

---

## 4. Blocco `Article` — il contenuto editoriale

Descrive la parte editoriale (copy, spiegazioni, FAQ) come articolo firmato da papernest Organization. Serve per topical authority + E-E-A-T.

```json
{
  "@type": "Article",
  "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#article",
  "headline": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
  "description": "Analisi aggiornata mensilmente delle offerte luce a prezzo fisso sul mercato libero italiano: confronto prezzi €/kWh, quota fissa, durata, fornitori partner e non partner. Dati ARERA, PUN del GME e sentiment reale dagli utenti su Reddit e YouTube.",
  "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/",
  "mainEntityOfPage": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
  "isPartOf": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
  "author": { "@id": "https://www.papernest.it/#organization" },
  "publisher": { "@id": "https://www.papernest.it/#organization" },
  "datePublished": "{DATA_PUBBLICAZIONE_ISO}",
  "dateModified": "{DATA_MODIFICA_ISO}",
  "inLanguage": "it-IT",
  "image": {
    "@type": "ImageObject",
    "url": "{URL_IMMAGINE_HERO}",
    "width": 1200,
    "height": 630
  },
  "about": [
    { "@type": "Thing", "name": "Offerte luce prezzo fisso" },
    { "@type": "Thing", "name": "Mercato libero energia elettrica" },
    { "@type": "Thing", "name": "PUN", "sameAs": "https://it.wikipedia.org/wiki/Prezzo_Unico_Nazionale" },
    { "@type": "Thing", "name": "ARERA", "sameAs": "https://www.arera.it/" },
    { "@type": "Thing", "name": "GME (Gestore dei Mercati Energetici)", "sameAs": "https://www.mercatoelettrico.org/" }
  ],
  "keywords": [
    "offerte luce prezzo fisso",
    "migliori offerte luce prezzo fisso",
    "confronto offerte luce",
    "tariffe luce mercato libero",
    "prezzo fisso vs variabile luce"
  ]
}
```

---

## 5. Blocco `ItemList` — **la lista delle offerte dalla tabella**

**Questo è il secondo nodo strategico dello schema**. Dice a Google che la pagina contiene una **lista ordinata di offerte comparate**. Ogni `Offer` è un item autonomo con prezzo, fornitore, validità, link ancorato alla card o riga tabella corrispondente.

**Collegamento**: referenziato dal `WebPage.mainEntity` più sopra → Google capisce che questa lista è l'oggetto principale della pagina.

**Regola d'oro**: il numero di `Offer` dentro `itemListElement` deve corrispondere **esattamente** al numero di offerte realmente mostrate nella pagina (podio 3 + tabella N). Se la tabella mostra 15 offerte, lo schema ne ha 15. Né una di più né una di meno.

```json
{
  "@type": "ItemList",
  "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-list",
  "name": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
  "description": "Classifica aggiornata delle offerte luce a prezzo fisso del mercato libero italiano, ordinate per convenienza. Include offerte dei fornitori partner e non partner di papernest.",
  "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#tabella-offerte",
  "numberOfItems": "{N_TOTALE_OFFERTE}",
  "itemListOrder": "https://schema.org/ItemListOrderAscending",
  "itemListElement": [

    {
      "@type": "ListItem",
      "position": 1,
      "item": {
        "@type": "Offer",
        "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-1",
        "name": "{NOME_OFFERTA_1}",
        "description": "{DESCRIZIONE_BREVE_OFFERTA_1}",
        "category": "Offerta luce prezzo fisso",
        "offeredBy": {
          "@type": "Organization",
          "name": "{FORNITORE_1}",
          "url": "{URL_PAGINA_FORNITORE_1}"
        },
        "priceSpecification": {
          "@type": "UnitPriceSpecification",
          "price": "{PREZZO_KWH_1}",
          "priceCurrency": "EUR",
          "unitCode": "KWH",
          "unitText": "€/kWh",
          "referenceQuantity": {
            "@type": "QuantitativeValue",
            "value": 1,
            "unitCode": "KWH"
          }
        },
        "eligibleCustomerType": "https://schema.org/Enduser",
        "eligibleRegion": { "@type": "Country", "name": "Italia" },
        "availability": "https://schema.org/InStock",
        "validFrom": "{VALID_FROM_ISO_1}",
        "validThrough": "{VALID_THROUGH_ISO_1}",
        "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-1",
        "seller": { "@id": "https://www.papernest.it/#organization" }
      }
    },

    {
      "@type": "ListItem",
      "position": 2,
      "item": {
        "@type": "Offer",
        "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-2",
        "name": "{NOME_OFFERTA_2}",
        "description": "{DESCRIZIONE_BREVE_OFFERTA_2}",
        "category": "Offerta luce prezzo fisso",
        "offeredBy": {
          "@type": "Organization",
          "name": "{FORNITORE_2}",
          "url": "{URL_PAGINA_FORNITORE_2}"
        },
        "priceSpecification": {
          "@type": "UnitPriceSpecification",
          "price": "{PREZZO_KWH_2}",
          "priceCurrency": "EUR",
          "unitCode": "KWH",
          "unitText": "€/kWh"
        },
        "eligibleRegion": { "@type": "Country", "name": "Italia" },
        "availability": "https://schema.org/InStock",
        "validFrom": "{VALID_FROM_ISO_2}",
        "validThrough": "{VALID_THROUGH_ISO_2}",
        "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-2"
      }
    },

    {
      "@type": "ListItem",
      "position": 3,
      "item": {
        "@type": "Offer",
        "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-3",
        "name": "{NOME_OFFERTA_3}",
        "description": "{DESCRIZIONE_BREVE_OFFERTA_3}",
        "category": "Offerta luce prezzo fisso",
        "offeredBy": {
          "@type": "Organization",
          "name": "{FORNITORE_3}",
          "url": "{URL_PAGINA_FORNITORE_3}"
        },
        "priceSpecification": {
          "@type": "UnitPriceSpecification",
          "price": "{PREZZO_KWH_3}",
          "priceCurrency": "EUR",
          "unitCode": "KWH",
          "unitText": "€/kWh"
        },
        "eligibleRegion": { "@type": "Country", "name": "Italia" },
        "availability": "https://schema.org/InStock",
        "validFrom": "{VALID_FROM_ISO_3}",
        "validThrough": "{VALID_THROUGH_ISO_3}",
        "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-3"
      }
    }

    /*
    --- RIPETI il blocco ListItem per ogni offerta della tabella ---
    Esempio per offerta in posizione N:
    {
      "@type": "ListItem",
      "position": N,
      "item": {
        "@type": "Offer",
        "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-N",
        "name": "{NOME_OFFERTA_N}",
        ... come sopra ...
      }
    }
    --- Fine template ---
    */

  ]
}
```

### Regole per ItemList + Offer

**Cardinalità**:
- `numberOfItems` = numero totale di offerte nella ItemList (podio 3 + tabella N)
- Minimo: 3 (il solo podio se la tabella è vuota)
- Tipico: 10-20 (podio 3 + tabella 7-17)
- Massimo pratico: 30 (oltre, Google comunque mostra solo i primi e l'utilità marginale cala)

**Ordine `itemListOrder`**:
- Usare `ItemListOrderAscending` se `position: 1` è la migliore (come nel nostro podio: pos 1 = highlighted)
- Alternativa: `ItemListUnordered` se l'ordine non è ranking ma solo elencazione
- Sconsigliato: omettere il campo — Google assume `Unordered`

**Campi obbligatori per ogni `Offer`**:
- `name` (nome commerciale dell'offerta, es. "Mia Luce Fix Web")
- `offeredBy.name` (nome del fornitore)
- `priceSpecification.price` + `priceCurrency` + `unitCode` (**numero reale**, non "da X€")
- `availability` (InStock / OutOfStock)
- `validFrom` / `validThrough` (ISO 8601)
- `url` (ancora alla card/riga specifica)

**Campi opzionali ma raccomandati**:
- `description` (1 frase max 80 char — altrimenti trunca in SERP)
- `category` (sempre `Offerta luce prezzo fisso` per questa pagina)
- `eligibleRegion` (Italia)
- `seller` (linka a papernest Organization — indica che papernest è il canale di comparazione)
- `offeredBy.url` (link alla pagina fornitore su papernest, es. `/fornitori-energia-elettrica/enel/offerte/`)

**Campi da NON mettere**:
- `aggregateRating` sul singolo Offer (rating per offerta singola che non abbiamo)
- `priceValidUntil` (usare `validThrough` che è più preciso per Offer)
- Prezzi stringa tipo "a partire da 0,10€" (solo numeri reali)

### Placeholder per ogni Offer della lista

| Placeholder | Esempio | Fonte | Note |
|---|---|---|---|
| `{NOME_OFFERTA_N}` | `Mia Luce Fix Web` | `data/luce.json § podio[].nome` + `§ tabella[].nome` | Esattamente come appare nella card visibile |
| `{DESCRIZIONE_BREVE_OFFERTA_N}` | `Prezzo luce bloccato 12 mesi, gestione online, sconto prima bolletta` | `data/luce.json § ...desc` | Max 80 char |
| `{FORNITORE_N}` | `CVA Energie`, `Enel Energia`, `Eni Plenitude` | `data/luce.json § ...fornitore` | Brand esatto |
| `{URL_PAGINA_FORNITORE_N}` | `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/enel/offerte/` | URL papernest del fornitore | Link interno (topical authority) |
| `{PREZZO_KWH_N}` | `0.112` | `data/luce.json § ...prezzo_kwh` | Numero reale, 3 decimali, punto come separatore |
| `{VALID_FROM_ISO_N}` | `2026-04-01T00:00:00+02:00` | Primo del mese della pubblicazione | Auto-generabile da build |
| `{VALID_THROUGH_ISO_N}` | `2026-04-30T23:59:59+02:00` | Ultimo del mese della pubblicazione | Auto-generabile da build |
| `{N_TOTALE_OFFERTE}` | `10` | Count totale podio + tabella | Auto-generabile da build |

### Generazione automatica dalla data JSON

**Idealmente** (P2): il blocco ItemList viene generato dalla skill `assemble-page` leggendo `data/luce.json` così che podio + tabella e schema siano sempre sincronizzati. Logica:

```
for each offer in (data.podio ∪ data.tabella):
  emit ListItem(position=idx, Offer=offer)
  idx += 1

emit numberOfItems = len(podio) + len(tabella)
```

**Al momento** (P0): si copia-incolla manualmente da `data/luce.json`. Quando si automatizza, aggiornare `work/seo/pag-verticali-offerte/offerte-vert/skills/assemble-page/SKILL.md` con un nuovo step "build schema markup".

---

## 6. Blocco `FAQPage` — 12 FAQ del blocco 10

Abilita rich result FAQ (dropdown accordion in SERP). È lo schema con **migliore ROI** per CTR.

**Vincolo critico**: ogni `Question.name` deve essere **1:1** con un H3 realmente visibile nel blocco 10. Se Google non trova la stessa domanda nel body, penalizza.

```json
{
  "@type": "FAQPage",
  "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#faq",
  "isPartOf": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
  "mainEntity": [
    {
      "@type": "Question",
      "name": "Cosa significa \"offerta luce a prezzo fisso\"?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Un'offerta luce a prezzo fisso è una tariffa di energia elettrica in cui il prezzo del kWh resta invariato per un periodo definito (di solito 12 o 24 mesi), indipendentemente dalle variazioni del PUN (Prezzo Unico Nazionale) sul mercato all'ingrosso. Garantisce prevedibilità della bolletta ma può essere meno conveniente se il mercato scende."
      }
    },
    {
      "@type": "Question",
      "name": "Per quanto tempo è garantito il prezzo fisso?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "La durata tipica di un'offerta luce a prezzo fisso è 12 o 24 mesi, in alcuni casi 36 mesi. Alla scadenza il contratto si rinnova automaticamente alle condizioni commerciali del fornitore, che possono essere diverse dalle originali. È importante controllare il contratto per verificare durata esatta, condizioni di rinnovo e preavviso per disdetta."
      }
    },
    {
      "@type": "Question",
      "name": "Cosa succede alla scadenza del prezzo fisso?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Alla scadenza dell'offerta a prezzo fisso il fornitore propone un rinnovo con nuove condizioni economiche — generalmente con un prezzo aggiornato alle condizioni di mercato. Se non accetti, il contratto può passare al prezzo variabile indicizzato al PUN oppure terminare: in questo caso devi attivare una nuova offerta con un altro fornitore prima della scadenza per evitare interruzioni."
      }
    },
    {
      "@type": "Question",
      "name": "Posso passare da prezzo variabile a prezzo fisso senza penali?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Sì, cambiare fornitore o tipologia di offerta è sempre gratuito e senza penali secondo la normativa ARERA. L'unica eccezione sono alcune offerte con clausola di fedeltà (rare sul mercato libero): controlla sempre le condizioni contrattuali. Il passaggio avviene in 3-4 settimane senza interruzioni di fornitura."
      }
    },
    {
      "@type": "Question",
      "name": "Qual è la differenza tra prezzo fisso e PUN?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Il PUN (Prezzo Unico Nazionale) è il prezzo all'ingrosso dell'energia elettrica sul mercato italiano, calcolato ogni ora dal GME (Gestore dei Mercati Energetici) in base all'incontro di domanda e offerta. Le offerte a prezzo variabile indicizzano il costo del kWh al PUN (mensile o orario). Le offerte a prezzo fisso non seguono il PUN: il prezzo del kWh è stabilito nel contratto e non cambia per tutta la durata."
      }
    },
    {
      "@type": "Question",
      "name": "Il prezzo fisso conviene davvero nel {ANNO}?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Il prezzo fisso conviene quando ci si aspettano rincari sul mercato all'ingrosso nei mesi successivi. Nel {ANNO} il PUN si attesta intorno a {PUN_ATTUALE} €/kWh, con previsioni {TREND_PUN}. Il prezzo fisso offre protezione da eventuali shock (geopolitici, stagionali), mentre il variabile è più conveniente in fasi di discesa del mercato. Valuta il tuo profilo di consumo e l'orizzonte temporale."
      }
    },
    {
      "@type": "Question",
      "name": "Come si confrontano le offerte luce a prezzo fisso?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Per confrontare correttamente le offerte luce a prezzo fisso devi valutare: (1) prezzo del kWh in €, (2) quota fissa mensile (€/mese), (3) sconti o promozioni iniziali (e la loro durata), (4) durata del contratto e penali di uscita, (5) eventuali servizi aggiuntivi inclusi. Il solo prezzo kWh non basta: una tariffa con kWh basso ma quota fissa alta può risultare più costosa se hai consumi ridotti."
      }
    },
    {
      "@type": "Question",
      "name": "Quanto costa in media 1 kWh a prezzo fisso oggi?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Il costo medio di 1 kWh a prezzo fisso sul mercato libero italiano è attualmente compreso tra {RANGE_MIN_KWH} e {RANGE_MAX_KWH} €/kWh (valore dell'energia, al netto di oneri e imposte). Il dato varia in base al fornitore, alla durata del contratto e al periodo di sottoscrizione. Nella tabella più sopra trovi l'aggiornamento mensile con i prezzi reali dei principali fornitori."
      }
    },
    {
      "@type": "Question",
      "name": "C'è penale per uscire anticipatamente dal contratto a prezzo fisso?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "La normativa ARERA vieta le penali per cessazione anticipata delle offerte luce sul mercato libero. Puoi cambiare fornitore in qualsiasi momento senza costi. Alcune offerte promozionali prevedono la restituzione degli sconti iniziali se esci prima di una certa data (es. primi 12 mesi) — non è una penale ma una riclassificazione al prezzo standard. Verifica sempre le condizioni contrattuali."
      }
    },
    {
      "@type": "Question",
      "name": "Come cambiare fornitore per attivare un'offerta a prezzo fisso?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Per cambiare fornitore serve: (1) l'ultima bolletta (per il codice POD), (2) un documento di identità, (3) il codice IBAN per la domiciliazione, (4) la potenza impegnata del contatore. Il passaggio avviene in 3-4 settimane, non c'è interruzione di fornitura, non serve cambiare il contatore. Puoi completare la procedura online, per telefono o in un punto fisico del nuovo fornitore."
      }
    },
    {
      "@type": "Question",
      "name": "Cosa succede in bolletta con il prezzo fisso quando il PUN sale?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Con un'offerta a prezzo fisso il costo del kWh in bolletta non cambia anche se il PUN sale sul mercato all'ingrosso: questo è il vantaggio principale del fisso. Le uniche voci di bolletta che possono variare sono gli oneri di sistema e le componenti regolate da ARERA (trasporto, distribuzione, imposte), che sono indipendenti dalla tipologia di offerta. La componente energia — quella che hai bloccato — resta identica."
      }
    },
    {
      "@type": "Question",
      "name": "Quali sono le offerte luce a prezzo fisso più convenienti di {MESE}?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Le offerte luce a prezzo fisso più convenienti di {MESE} {ANNO} sono quelle che combinano un prezzo kWh basso, quota fissa contenuta e durata del blocco adeguata al tuo profilo. La classifica aggiornata con i dati di questo mese è nella tabella comparativa all'inizio della pagina. Le prime 3 offerte selezionate dal nostro podio hanno il miglior rapporto qualità-prezzo verificato con i dati ufficiali ARERA e i portali dei fornitori."
      }
    }
  ]
}
```

### Vincoli FAQPage

- **Minimo 2 Question, massimo 12** (oltre, Google ignora le successive)
- Ogni `acceptedAnswer.text` **deve essere visibile nel body** del blocco 10 (stesso testo, no parafrasi per lo schema)
- Nessun HTML dentro `text` tranne `<p>`, `<br>`, `<ol>`, `<ul>`, `<li>` (opzionale)
- Lunghezza risposta: 80-300 parole ideale

---

## 7. Blocco `BreadcrumbList`

Abilita la breadcrumb in SERP (migliora CTR mobile).

```json
{
  "@type": "BreadcrumbList",
  "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#breadcrumb",
  "itemListElement": [
    {
      "@type": "ListItem",
      "position": 1,
      "name": "Home",
      "item": "https://www.papernest.it/"
    },
    {
      "@type": "ListItem",
      "position": 2,
      "name": "Luce e Gas",
      "item": "https://www.papernest.it/luce-gas/"
    },
    {
      "@type": "ListItem",
      "position": 3,
      "name": "Compara offerte",
      "item": "https://www.papernest.it/luce-gas/compara/"
    },
    {
      "@type": "ListItem",
      "position": 4,
      "name": "Offerte luce"
    }
  ]
}
```

L'ultimo elemento non ha `item` perché è la pagina corrente.

---

## 8. AggregateRating — NON IMPLEMENTARE ORA

`AggregateRating` sul domain level o sul Product richiede un pool di review reali con `ratingValue` e `reviewCount` verificabili. Inventare valori = structured data spam → manual action Google.

**Opzione futura** (P2.1 post go-live): costruire un `AggregateRating` derivato dal sentiment Reddit/YouTube aggregato (blocchi 06-07). Es: *"85% menzioni positive su N commenti analizzati"*. Richiede:
- Metodologia pubblicata sulla stessa pagina o linkata
- Numero reale di commenti analizzati (`reviewCount` verificabile)
- Periodo temporale esplicito

**Da non fare ora**.

---

## 9. JSON finale completo (template copia-incolla)

**Questo è il blocco integrale da iniettare** alla fine del blocco 10 FAQ. Sostituire i placeholder `{...}` prima di deploy.

Il template mostra **3 ListItem nel podio** — replicare il pattern per ogni offerta aggiuntiva della tabella.

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [

    {
      "@type": "Organization",
      "@id": "https://www.papernest.it/#organization",
      "name": "papernest",
      "alternateName": "papernest Italia",
      "url": "https://www.papernest.it/",
      "logo": {
        "@type": "ImageObject",
        "@id": "https://www.papernest.it/#logo",
        "url": "{URL_LOGO_PAPERNEST}",
        "width": 600,
        "height": 60,
        "caption": "papernest"
      },
      "image": { "@id": "https://www.papernest.it/#logo" },
      "description": "papernest è un servizio italiano di comparazione di offerte luce, gas, internet e telefonia mobile del mercato libero. Aiutiamo i consumatori a confrontare, scegliere e attivare le tariffe più convenienti sulla base di dati ufficiali ARERA, PUN del GME e listini aggiornati dei fornitori.",
      "slogan": "Confronta, risparmia, attiva — tutto in un posto",
      "foundingDate": "2015",
      "areaServed": {
        "@type": "Country",
        "name": "Italia",
        "sameAs": "https://it.wikipedia.org/wiki/Italia"
      },
      "knowsAbout": [
        "Comparazione offerte luce mercato libero",
        "Comparazione offerte gas mercato libero",
        "Offerte luce a prezzo fisso",
        "Offerte luce a prezzo variabile indicizzato",
        "PUN (Prezzo Unico Nazionale)",
        "GME (Gestore dei Mercati Energetici)",
        "ARERA (Autorità di Regolazione per Energia Reti e Ambiente)",
        "Fine del mercato tutelato",
        "Cambio fornitore energia elettrica",
        "Tariffe monorarie, biorarie e multiorarie",
        "Voci di bolletta energia elettrica",
        "Offerte internet fibra FTTH e FTTC",
        "Offerte telefonia mobile"
      ],
      "knowsLanguage": [
        { "@type": "Language", "name": "Italian", "alternateName": "it" }
      ],
      "makesOffer": {
        "@type": "Offer",
        "name": "Servizio di comparazione gratuita offerte energia e telco",
        "description": "Comparazione gratuita e indipendente delle tariffe del mercato libero italiano, senza costi per l'utente finale.",
        "price": "0",
        "priceCurrency": "EUR",
        "availability": "https://schema.org/InStock",
        "areaServed": { "@type": "Country", "name": "Italia" }
      },
      "serviceType": [
        "Comparazione offerte energia elettrica",
        "Comparazione offerte gas naturale",
        "Comparazione offerte internet",
        "Comparazione offerte telefonia mobile",
        "Assistenza al cambio fornitore"
      ],
      "sameAs": [
        "{URL_LINKEDIN_PAPERNEST}",
        "{URL_FACEBOOK_PAPERNEST}",
        "{URL_INSTAGRAM_PAPERNEST}",
        "{URL_YOUTUBE_PAPERNEST}",
        "https://www.papernest.com/"
      ]
    },

    {
      "@type": "WebSite",
      "@id": "https://www.papernest.it/#website",
      "url": "https://www.papernest.it/",
      "name": "papernest",
      "description": "Comparatore indipendente di offerte luce, gas, internet e telefonia mobile in Italia.",
      "publisher": { "@id": "https://www.papernest.it/#organization" },
      "inLanguage": "it-IT",
      "potentialAction": {
        "@type": "SearchAction",
        "target": {
          "@type": "EntryPoint",
          "urlTemplate": "https://www.papernest.it/?s={search_term_string}"
        },
        "query-input": "required name=search_term_string"
      }
    },

    {
      "@type": "WebPage",
      "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage",
      "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/",
      "name": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
      "description": "Confronto aggiornato delle offerte luce a prezzo fisso del mercato libero italiano con dati ARERA e PUN del GME.",
      "inLanguage": "it-IT",
      "isPartOf": { "@id": "https://www.papernest.it/#website" },
      "about": {
        "@type": "Thing",
        "name": "Offerte luce a prezzo fisso",
        "description": "Tariffe di energia elettrica del mercato libero italiano in cui il prezzo del kWh resta invariato per tutta la durata contrattuale.",
        "sameAs": "https://it.wikipedia.org/wiki/Mercato_libero_dell%27energia_elettrica"
      },
      "mainEntity": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-list" },
      "primaryImageOfPage": {
        "@type": "ImageObject",
        "url": "{URL_IMMAGINE_HERO}",
        "width": 1200,
        "height": 630
      },
      "breadcrumb": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#breadcrumb" },
      "datePublished": "{DATA_PUBBLICAZIONE_ISO}",
      "dateModified": "{DATA_MODIFICA_ISO}"
    },

    {
      "@type": "Article",
      "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#article",
      "headline": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
      "description": "Analisi aggiornata mensilmente delle offerte luce a prezzo fisso sul mercato libero italiano: confronto prezzi €/kWh, quota fissa, durata, fornitori partner e non partner. Dati ARERA, PUN del GME e sentiment reale dagli utenti su Reddit e YouTube.",
      "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/",
      "mainEntityOfPage": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
      "isPartOf": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
      "author": { "@id": "https://www.papernest.it/#organization" },
      "publisher": { "@id": "https://www.papernest.it/#organization" },
      "datePublished": "{DATA_PUBBLICAZIONE_ISO}",
      "dateModified": "{DATA_MODIFICA_ISO}",
      "inLanguage": "it-IT",
      "image": {
        "@type": "ImageObject",
        "url": "{URL_IMMAGINE_HERO}",
        "width": 1200,
        "height": 630
      },
      "about": [
        { "@type": "Thing", "name": "Offerte luce prezzo fisso" },
        { "@type": "Thing", "name": "Mercato libero energia elettrica" },
        { "@type": "Thing", "name": "PUN", "sameAs": "https://it.wikipedia.org/wiki/Prezzo_Unico_Nazionale" },
        { "@type": "Thing", "name": "ARERA", "sameAs": "https://www.arera.it/" },
        { "@type": "Thing", "name": "GME (Gestore dei Mercati Energetici)", "sameAs": "https://www.mercatoelettrico.org/" }
      ],
      "keywords": [
        "offerte luce prezzo fisso",
        "migliori offerte luce prezzo fisso",
        "confronto offerte luce",
        "tariffe luce mercato libero",
        "prezzo fisso vs variabile luce"
      ]
    },

    {
      "@type": "ItemList",
      "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-list",
      "name": "Migliori offerte luce a prezzo fisso di {MESE_ANNO}",
      "description": "Classifica aggiornata delle offerte luce a prezzo fisso del mercato libero italiano, ordinate per convenienza. Include offerte dei fornitori partner e non partner di papernest.",
      "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#tabella-offerte",
      "numberOfItems": "{N_TOTALE_OFFERTE}",
      "itemListOrder": "https://schema.org/ItemListOrderAscending",
      "itemListElement": [

        {
          "@type": "ListItem",
          "position": 1,
          "item": {
            "@type": "Offer",
            "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-1",
            "name": "{NOME_OFFERTA_1}",
            "description": "{DESCRIZIONE_BREVE_OFFERTA_1}",
            "category": "Offerta luce prezzo fisso",
            "offeredBy": {
              "@type": "Organization",
              "name": "{FORNITORE_1}",
              "url": "{URL_PAGINA_FORNITORE_1}"
            },
            "priceSpecification": {
              "@type": "UnitPriceSpecification",
              "price": "{PREZZO_KWH_1}",
              "priceCurrency": "EUR",
              "unitCode": "KWH",
              "unitText": "€/kWh"
            },
            "eligibleRegion": { "@type": "Country", "name": "Italia" },
            "availability": "https://schema.org/InStock",
            "validFrom": "{VALID_FROM_ISO_1}",
            "validThrough": "{VALID_THROUGH_ISO_1}",
            "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-1",
            "seller": { "@id": "https://www.papernest.it/#organization" }
          }
        },

        {
          "@type": "ListItem",
          "position": 2,
          "item": {
            "@type": "Offer",
            "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-2",
            "name": "{NOME_OFFERTA_2}",
            "description": "{DESCRIZIONE_BREVE_OFFERTA_2}",
            "category": "Offerta luce prezzo fisso",
            "offeredBy": {
              "@type": "Organization",
              "name": "{FORNITORE_2}",
              "url": "{URL_PAGINA_FORNITORE_2}"
            },
            "priceSpecification": {
              "@type": "UnitPriceSpecification",
              "price": "{PREZZO_KWH_2}",
              "priceCurrency": "EUR",
              "unitCode": "KWH",
              "unitText": "€/kWh"
            },
            "eligibleRegion": { "@type": "Country", "name": "Italia" },
            "availability": "https://schema.org/InStock",
            "validFrom": "{VALID_FROM_ISO_2}",
            "validThrough": "{VALID_THROUGH_ISO_2}",
            "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-2",
            "seller": { "@id": "https://www.papernest.it/#organization" }
          }
        },

        {
          "@type": "ListItem",
          "position": 3,
          "item": {
            "@type": "Offer",
            "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-3",
            "name": "{NOME_OFFERTA_3}",
            "description": "{DESCRIZIONE_BREVE_OFFERTA_3}",
            "category": "Offerta luce prezzo fisso",
            "offeredBy": {
              "@type": "Organization",
              "name": "{FORNITORE_3}",
              "url": "{URL_PAGINA_FORNITORE_3}"
            },
            "priceSpecification": {
              "@type": "UnitPriceSpecification",
              "price": "{PREZZO_KWH_3}",
              "priceCurrency": "EUR",
              "unitCode": "KWH",
              "unitText": "€/kWh"
            },
            "eligibleRegion": { "@type": "Country", "name": "Italia" },
            "availability": "https://schema.org/InStock",
            "validFrom": "{VALID_FROM_ISO_3}",
            "validThrough": "{VALID_THROUGH_ISO_3}",
            "url": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#offer-3",
            "seller": { "@id": "https://www.papernest.it/#organization" }
          }
        }

      ]
    },

    {
      "@type": "FAQPage",
      "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#faq",
      "isPartOf": { "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#webpage" },
      "mainEntity": [ /* ...12 Question/Answer dalla sezione 6 di questo documento... */ ]
    },

    {
      "@type": "BreadcrumbList",
      "@id": "https://www.papernest.it/luce-gas/compara/offerte-luce-prezzo-fisso/#breadcrumb",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.papernest.it/" },
        { "@type": "ListItem", "position": 2, "name": "Luce e Gas", "item": "https://www.papernest.it/luce-gas/" },
        { "@type": "ListItem", "position": 3, "name": "Compara offerte", "item": "https://www.papernest.it/luce-gas/compara/" },
        { "@type": "ListItem", "position": 4, "name": "Offerte luce" }
      ]
    }

  ]
}
</script>
```

**Nota**: nel JSON finale il blocco `FAQPage.mainEntity` ha un commento placeholder — va sostituito con l'array completo delle 12 Question/Answer dalla sezione 6. È l'unica parte lunga lasciata fuori dal template per non duplicare.

---

## 10. Checklist pre-deploy schema markup

Binary (sì/no) — verifica prima di pubblicare:

- [ ] `Organization` ha `knowsAbout` con almeno 10 entity e `serviceType` con almeno 3 servizi
- [ ] `Organization.sameAs` contiene **solo URL verificati** di profili social reali papernest (no URL inventati)
- [ ] `ItemList.numberOfItems` è uguale al numero effettivo di offerte in podio + tabella
- [ ] Ogni `Offer.priceSpecification.price` è un **numero reale** (non "da X€", non stringa decorativa)
- [ ] Ogni `Offer.offeredBy.name` corrisponde al nome fornitore esattamente come appare nel visible
- [ ] Ogni `Offer.url` punta all'ancora della card/riga tabella corrispondente (es. `#offer-1`)
- [ ] Ogni `Question` del FAQPage ha un H3 visibile identico nel blocco 10 HTML (stesso testo del `name`)
- [ ] Ogni `acceptedAnswer.text` corrisponde al testo visibile della risposta (no parafrasi)
- [ ] Il `headline` dell'Article è identico all'H1 visibile in pagina
- [ ] `datePublished` e `dateModified` sono in ISO 8601 con timezone `+02:00`
- [ ] Tutti i placeholder `{...}` sono popolati con valori reali prima di andare live
- [ ] Nessun `aggregateRating` inventato
- [ ] URL nei `@id` sono assoluti (https://www.papernest.it/...) e canonici
- [ ] JSON valido (test con https://validator.schema.org/)
- [ ] Rich Results Test OK (https://search.google.com/test/rich-results) — niente warning sugli schema presenti
- [ ] PageSpeed Insights OK — lo script non aggiunge > 5KB alla pagina

---

## 11. Tool di validazione

Due passi obbligatori **prima di deploy in produzione**:

1. **Schema.org Validator** — https://validator.schema.org/
   - Copia-incolla tutto il JSON-LD
   - Verifica nessun error/warning
   - Verifica che il `@graph` sia parsato correttamente (dovresti vedere ~7 nodi)

2. **Google Rich Results Test** — https://search.google.com/test/rich-results
   - Inserisci l'URL della pagina in preview (post-deploy staging)
   - Verifica che FAQ, Article, BreadcrumbList, Organization siano rilevati come "eligible for rich results"
   - Verifica che ItemList + Offer non generino warning (dovrebbero essere validi)

**Post-deploy**:

3. **Google Search Console** — tab "Enhancements"
   - Dopo 3-7 giorni dal deploy, controllare:
     - FAQPage items (dovrebbero comparire con count)
     - Breadcrumbs
     - Merchant listings (se `Offer` è rilevato come commerciale)
   - Flaggare qualsiasi warning come P0

---

## 12. Note finali

- **Un solo `<script type="application/ld+json">`** per tutta la pagina, con array `@graph` contenente tutti i nodi.
- **Schema markup è SEO tecnico, non content**. Non influenza il ranking direttamente — aumenta il CTR tramite rich result e rafforza il topical signal di entity. Se il contenuto visibile non è buono, lo schema non salva nulla.
- **Identità prima di tutto**: il blocco `Organization` con `knowsAbout`, `serviceType` e `description` esplicita è l'asset più strategico di questa pagina. Dice a Google chi siamo e perché dovremmo rankare su query di comparazione.
- **Coerenza ItemList ↔ tabella visibile**: questo è il vincolo più fragile. Ogni volta che si aggiorna la data JSON del blocco 03 tabella, **va aggiornato anche il JSON-LD dell'ItemList**. Quando automatizzeremo `assemble-page`, questo sync va fatto nel build.
- Questo file è la **fonte di verità**: se la pagina va aggiornata, aggiornare **prima** questo file, **poi** l'implementazione in WP.
- Quando si costruisce la variante `/offerte-luce-gas/` (audit D2 opzione c), **clonare questo file** in `SCHEMA_MARKUP_LUCE_GAS.md` e adattare solo: `headline`, `about`, `knowsAbout`, placeholder commodity e liste Offer.

---

*Aggiornato 2026-04-15 con pattern `@graph` + Organization knowsAbout/serviceType + ItemList con Offer ×N. Output D3 audit `seo-audit` su `offerte luce prezzo fisso`. Reference file — non va iniettato automaticamente in nessun componente HTML, serve come sorgente canonica per implementazione post go-live.*
