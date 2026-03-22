# Guida all'Implementazione del JSON-LD su papernest.it

**Generato da:** SEO Analysis Agent — scheda offerta Plenitude Fixa Time
**Data:** 2026-03-12
**Destinatario:** Developer / CMS Admin papernest
**File JSON-LD da implementare:** `output/jsonld_schema_YYYYMMDD.json`

---

## 1. Cos'è il JSON-LD e perché è importante per Google

Il **JSON-LD** (JavaScript Object Notation for Linked Data) è il formato raccomandato da Google per comunicare il significato strutturato di una pagina. Quando inserito correttamente, Google lo legge al momento dell'indicizzazione e può attivare **rich results** (risultati arricchiti) nella SERP: stelle di rating, FAQ espanse, schede prodotto con prezzo.

Il file `jsonld_schema_YYYYMMDD.json` contiene un `@graph` con 7 nodi:

| @type | Cosa comunica a Google |
|-------|------------------------|
| `WebPage` | URL, titolo, publisher della pagina |
| `Product` (Luce) | Offerta luce con 2 varianti (bioraria + monoraria) e prezzi |
| `Product` (Gas) | Offerta gas con prezzo unico 0,54 €/Smc |
| `FAQPage` | 6 Q&A — potenzialmente visibili come FAQ espanse in SERP |
| `BreadcrumbList` | Struttura breadcrumb Home > Offerte Luce > Plenitude > Fixa Time |
| `Organization` (Plenitude) | Entità Plenitude + ENI come parent |
| `Organization` (papernest) | Publisher della pagina |

---

## 2. Come e Dove Inserire il JSON-LD nella Pagina

### ✅ Regola generale: va nel `<head>`, prima di `</head>`

```html
<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <title>Plenitude Fixa Time Luce e Gas | papernest</title>
  <!-- ... altri meta tag ... -->

  <!-- ✅ JSON-LD QUI — dentro <head> -->
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@graph": [
      { ... }
    ]
  }
  </script>

</head>
<body>
  <!-- contenuto pagina -->
</body>
</html>
```

> **Perché `<head>` e non `<body>`?**
> Google accetta il JSON-LD anche nel `<body>`, ma le best practice e gli strumenti di validazione preferiscono `<head>`. Inserirlo in `<head>` garantisce che sia disponibile prima che il rendering JavaScript inizi.

---

## 3. Implementazione per CMS Specifici

### 3a. WordPress (senza plugin SEO)

Aggiungere in `functions.php` del tema:

```php
function papernest_add_jsonld_fixa_time() {
    // Esegui solo sulla pagina di Fixa Time
    if ( is_page( 'plenitude-fixa-time' ) ) {
        $json_ld = file_get_contents( get_template_directory() . '/json-ld/fixa-time.json' );
        if ( $json_ld ) {
            echo '<script type="application/ld+json">' . $json_ld . '</script>' . "\n";
        }
    }
}
add_action( 'wp_head', 'papernest_add_jsonld_fixa_time' );
```

**Steps:**
1. Salvare il contenuto di `jsonld_schema_YYYYMMDD.json` come `/wp-content/themes/[tuo-tema]/json-ld/fixa-time.json`
2. Aggiungere la funzione in `functions.php`
3. Verificare che `is_page('plenitude-fixa-time')` corrisponda allo slug reale della pagina

### 3b. WordPress con Rank Math SEO

1. Aprire la pagina nell'editor WordPress
2. Nel pannello Rank Math (lato destro), aprire **Schema**
3. Cliccare **Add New Schema** → selezionare **Custom** (o **Code**)
4. Incollare il contenuto del file `jsonld_schema_YYYYMMDD.json`
5. Salvare e pubblicare

> **Nota:** Rank Math può aggiungere il proprio schema automatico. Disabilitare la generazione automatica per questa pagina per evitare duplicati: Schema → Default Schema Type → None.

### 3c. WordPress con Yoast SEO

1. Aprire la pagina nell'editor
2. Scorrere fino al pannello Yoast SEO → **Schema**
3. Yoast non supporta JSON-LD custom nativo — usare il plugin **Schema Pro** oppure l'approccio `wp_head` (punto 3a)
4. Alternativa: usare il plugin **WPCode** per inserire snippet `<head>` per singola pagina

### 3d. Next.js / React (SSR)

```jsx
import Head from 'next/head';

export default function FixaTimePage() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@graph": [
      // ... copia il contenuto del file JSON-LD qui
    ]
  };

  return (
    <>
      <Head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </Head>
      {/* contenuto pagina */}
    </>
  );
}
```

### 3e. CMS Headless / Template HTML puro

Copiare il blocco `<script type="application/ld+json">` direttamente nel template della pagina, nella sezione `<head>`:

```html
<head>
  <!-- ... -->
  <script type="application/ld+json">
INCOLLA QUI IL CONTENUTO COMPLETO DI jsonld_schema_YYYYMMDD.json
  </script>
</head>
```

---

## 4. Come Verificare che il JSON-LD sia Correttamente Implementato

### Step 1: Verifica nel sorgente pagina

Dopo aver pubblicato la pagina:

1. Aprire la pagina nel browser
2. Cliccare con tasto destro → **Visualizza sorgente pagina** (o `Ctrl+U` / `Cmd+U`)
3. Cercare con `Ctrl+F`: `application/ld+json`
4. ✅ Deve comparire il blocco con `@context` e `@graph`

**Cosa cercare:**
```
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[...]}
</script>
```

Se non compare: controllare che il codice sia stato salvato e la cache sia stata svuotata.

### Step 2: Validazione schema.org

1. Andare su **https://validator.schema.org**
2. Incollare il contenuto del file JSON-LD nel campo di testo (oppure inserire l'URL della pagina pubblicata)
3. Cliccare **Run Test**
4. ✅ Atteso: nessun errore critico (gli avvisi/warning sono accettabili)

### Step 3: Google Rich Results Test

1. Andare su **https://search.google.com/test/rich-results**
2. Inserire l'URL della pagina pubblicata (o il codice)
3. ✅ Atteso: FAQPage rilevata, Product rilevato

> **Nota:** I rich results per Product e FAQPage non sono garantiti — Google decide in autonomia se mostrarli. Tuttavia, la corretta implementazione del JSON-LD è un prerequisito necessario.

### Step 4: Google Search Console (dopo indicizzazione)

1. In GSC → **Miglioramenti** → controllare se compaiono voci **FAQ** e **Risultati acquisti**
2. Eventuali errori schema vengono segnalati qui dopo l'indicizzazione
3. Richiedere indicizzazione manuale dopo il deploy: GSC → Controllo URL → Richiedi indicizzazione

---

## 5. Aggiornamento Periodico dei Prezzi

> ⚠️ **CRITICO:** I prezzi ARERA cambiano periodicamente. Il JSON-LD con prezzi obsoleti può essere peggio di nessuno schema.

**Checklist di manutenzione:**

| Quando | Cosa fare |
|--------|-----------|
| Ogni volta che ARERA aggiorna le offerte | Re-eseguire `python3 tools/01_arera_extractor.py` → `python3 tools/05_jsonld_generator.py` |
| Prima di ogni deploy | Verificare `priceValidUntil` nel JSON-LD — deve essere nel futuro |
| Quando scade `data_fine` ARERA | Ottenere nuovo XML da https://www.ilportaleofferte.it/portaleOfferte/ |
| Per il gas (0,54 €/Smc) | Verificare manualmente su portale ARERA gas — non ancora in XML automatico |

**Come aggiornare:**
```bash
cd "/Users/alenoto29/Desktop/scheda offerta"

# Scarica nuovo XML ARERA da ilportaleofferte.it → salva in Downloads/
# poi:
python3 tools/01_arera_extractor.py    # Estrae nuovi prezzi
python3 tools/05_jsonld_generator.py   # Rigenera JSON-LD
# → output/jsonld_schema_YYYYMMDD.json aggiornato
# Sostituire nel CMS con il nuovo file
```

---

## 6. Note sui Prezzi Gas

Il prezzo gas **0,54 €/Smc** è stato fornito direttamente da papernest e **non è ancora presente nel file XML ARERA** (`PO_Offerte_G_MLIBERO`) disponibile a marzo 2026.

**Prima del deploy della sezione gas:**
1. Verificare il prezzo su: https://www.ilportaleofferte.it/portaleOfferte/ → Gas → Plenitude → Fixa Time Gas
2. Se il prezzo ARERA differisce da 0,54 €/Smc → aggiornare `GAS_PRICE_SMC` in `tools/05_jsonld_generator.py` e `tools/07_content_brief_generator.py`
3. Re-eseguire `python3 tools/05_jsonld_generator.py`

---

## 7. Struttura del JSON-LD Implementato

Di seguito la struttura sintetica (senza i valori completi) per riferimento rapido:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "WebPage",
      "name": "Plenitude Fixa Time Luce e Gas: offerta a prezzo fisso | papernest",
      "url": "https://www.papernest.it/offerte/luce/plenitude-fixa-time/"
    },
    {
      "@type": "Product",
      "name": "Plenitude Fixa Time Luce",
      "offers": [
        {
          "@type": "Offer",
          "name": "Fixa Time Luce — Bioraria (F1/F91)",
          "price": "0.1667",
          "priceSpecification": [
            { "name": "F1 (picco)", "price": "0.1667", "unitText": "kWh" },
            { "name": "F91 (fuori picco)", "price": "0.1640", "unitText": "kWh" },
            { "name": "Quota fissa annua", "price": "144", "unitText": "anno" }
          ]
        },
        {
          "@type": "Offer",
          "name": "Fixa Time Luce — Monoraria",
          "price": "0.1650",
          "priceSpecification": [
            { "name": "F1 (monorario)", "price": "0.1650", "unitText": "kWh" },
            { "name": "Quota fissa annua", "price": "144", "unitText": "anno" }
          ]
        }
      ]
    },
    {
      "@type": "Product",
      "name": "Plenitude Fixa Time Gas",
      "offers": {
        "@type": "Offer",
        "name": "Fixa Time Gas — Prezzo Fisso Unico",
        "price": "0.54",
        "priceSpecification": [
          { "name": "Prezzo gas (monorario)", "price": "0.54", "unitText": "Smc" },
          { "name": "Quota fissa annua", "price": "144", "unitText": "anno" }
        ]
      }
    },
    { "@type": "FAQPage", "mainEntity": ["... 6 Q&A ..."] },
    { "@type": "BreadcrumbList", "itemListElement": ["Home", "Offerte Luce", "Plenitude", "Fixa Time"] },
    { "@type": "Organization", "name": "Plenitude S.p.A.", "parentOrganization": "ENI S.p.A." },
    { "@type": "Organization", "name": "papernest Italia" }
  ]
}
```

---

## 8. FAQ Implementazione

**D: Posso inserire il JSON-LD in `<body>` invece di `<head>`?**
R: Google accetta entrambi. Ma per evitare problemi con alcuni CMS e tool di validazione, preferire sempre `<head>`.

**D: Il JSON-LD influenza il ranking diretto?**
R: Non è un fattore di ranking diretto, ma migliora la comprensione della pagina da parte di Google, può attivare rich results (che aumentano CTR) e contribuisce alla visibilità nelle AI Overviews.

**D: Devo aggiornare il JSON-LD ogni volta che aggiorno la pagina?**
R: Solo quando cambiano i prezzi o le informazioni dell'offerta. Non è necessario aggiornarlo per modifiche editoriali minori.

**D: Cosa succede se `priceValidUntil` è nel passato?**
R: Google può ignorare lo schema Product e non mostrare rich results. Aggiornare sempre questo campo quando si rinnova l'offerta ARERA.

**D: Come verifico che Google abbia letto il JSON-LD dopo il deploy?**
R: Usare il Controllo URL in Google Search Console (GSC → Controllo URL → inserire URL pagina). I dati schema compaiono nella sezione "Struttura dei dati".
