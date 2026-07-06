# URL Injection Rules — generate-vertical-page

v1 · 2026-04-23

Regole per iniettare internal link nei blocchi di pagine verticali offerte. Fonte URL = `work/seo/skills/internal-linking/query.py` (API: `suggest_links`, `url_exists`). NON leggere `work/seo/internal-linking-database.md` direttamente. **Nessuna URL fuori dal DB**.

## Principio: body ≠ FAQ

Ogni pagina ha due superfici che ricevono link: il **body** (`codice_testo.html`) e la **FAQ in metadata** (`metadata.json § faq`). Regola cardine: **le due superfici coprono topic diversi e non duplicano URL**.

- **Body**: link inline su concetti centrali dell'articolo (materia gas, PSV/PUN, ARERA, distributori, altre offerte, bolletta, mercato libero/tutelato, PLACET). Densità: ≥10 link totali, ≥1 per ogni H2 section, max 3 per paragrafo.
- **FAQ**: link a topic **complementari** che l'articolo non affronta (tutele graduali, bonus sociale, conguaglio, autolettura, deposito cauzionale, FUI, voltura/subentro, chiusura contatore, domiciliazione). Densità: **max 1 link per risposta**, ≥5 FAQ con link su 7.

## Quando un topic va in body vs FAQ

| Topic | Body | FAQ |
|---|---|---|
| PSV / PUN (spiegazione base) | ✓ | ✗ |
| ARERA (ruolo regolatore) | ✓ | ✗ |
| Materia gas / spesa energia kWh | ✓ | ✗ |
| Distributori (Italgas, 2iReteGas, Snam, e-distribuzione) | ✓ | ✗ |
| PLACET / mercato libero/tutelato | ✓ | ✗ |
| Confronto fisso vs variabile (H2 §05) | ✓ | ✗ |
| Consumo medio cliente tipo (Smc/kWh) | ✗ | ✓ |
| Tutele graduali (fine tutela 2024) | ✗ | ✓ |
| Bonus sociale gas/luce + DSU | ✗ | ✓ |
| Conguaglio + autolettura contatore | ✗ | ✓ |
| Deposito cauzionale | ✗ | ✓ |
| FUI (fornitura ultima istanza) | ✗ | ✓ |
| Voltura / subentro / chiusura contatore trasloco | ✗ | ✓ |
| Domiciliazione bancaria RID/SEPA | ✗ | ✓ |
| Morosità / recesso contratto | ✗ | ✓ |

Regola pratica: un topic è in **body** se serve per capire il prezzo o le offerte confrontate; è in **FAQ** se è una domanda post-contratto o un edge case amministrativo.

## URL pool per commodity + tariffa

Il pool URL varia per combinazione. Ogni pagina pesca da `work/seo/skills/internal-linking/query.py` via `suggest_links(source_url, topic_keywords)` filtrando per rilevanza.

### Gas (tutte le tariffe)

**Body — core (sempre presenti):**
- `https://www.papernest.it/luce-gas/bolletta/gas/` (anchor "bolletta gas")
- `https://www.papernest.it/luce-gas/bolletta/gas/costo-medio/` (anchor "materia gas")
- `https://www.papernest.it/luce-gas/bolletta/gas/imposte/` (anchor "imposte")
- `https://www.papernest.it/luce-gas/mercato-energetico/psv/` (anchor "PSV")
- `https://www.papernest.it/luce-gas/mercato-energetico/arera/` (anchor "ARERA")
- `https://www.papernest.it/luce-gas/mercato-energetico/gas-naturale/` (anchor "gas naturale")
- `https://www.papernest.it/luce-gas/mercato-energetico/prezzo-gas-smc/` (anchor "prezzo gas €/Smc")
- `https://www.papernest.it/luce-gas/compara/offerte-gas/` (anchor "offerte gas")
- `https://www.papernest.it/luce-gas/compara/offerte-gas-placet-convenienti/` (anchor "PLACET")
- `https://www.papernest.it/luce-gas/guida/differenza-mercato-libero-tutelato/` (anchor "mercato libero")
- `https://www.papernest.it/luce-gas/distributori/italgas/` (anchor "Italgas")
- `https://www.papernest.it/luce-gas/distributori/2i-rete-gas/` (anchor "2i Rete Gas")
- `https://www.papernest.it/luce-gas/distributori/` (anchor "Snam" o "distributore locale")

**FAQ — pool (ruotare, max 1 per risposta):**
- `https://www.papernest.it/luce-gas/mercato-energetico/servizio-tutele-graduali/` (FAQ fine tutela)
- `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/dsu/` (FAQ bonus sociale + DSU)
- `https://www.papernest.it/luce-gas/guida/consumo-medio-gas/` (FAQ consumo Smc)
- `https://www.papernest.it/luce-gas/bolletta/conguaglio/` (FAQ conguaglio/autolettura)
- `https://www.papernest.it/luce-gas/bolletta/deposito-cauzionale/` (FAQ deposito)
- `https://www.papernest.it/luce-gas/mercato-energetico/fornitura-ultima-istanza/` (FAQ fallimento fornitore)
- `https://www.papernest.it/luce-gas/bolletta/chiusura/` (FAQ trasloco/chiusura)
- `https://www.papernest.it/luce-gas/bolletta/domiciliazione-bollette/` (FAQ domiciliazione)
- `https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/` (FAQ recesso)
- `https://www.papernest.it/luce-gas/bolletta/morosita/` (FAQ switch bloccato)

### Luce (tutte le tariffe)

**Body — core:**
- `https://www.papernest.it/luce-gas/bolletta/` (anchor "bolletta")
- `https://www.papernest.it/luce-gas/bolletta/luce/` (anchor "bolletta luce")
- `https://www.papernest.it/luce-gas/bolletta/luce/costo-medio/` (anchor "costo medio luce")
- `https://www.papernest.it/luce-gas/mercato-energetico/pun/` (anchor "PUN")
- `https://www.papernest.it/luce-gas/mercato-energetico/arera/` (anchor "ARERA")
- `https://www.papernest.it/luce-gas/mercato-energetico/costo-kwh/` (anchor "costo €/kWh")
- `https://www.papernest.it/luce-gas/mercato-energetico/gestore-mercati-energetici/` (anchor "GME" o "borsa elettrica")
- `https://www.papernest.it/luce-gas/compara/offerte-luce/` (anchor "offerte luce")
- `https://www.papernest.it/luce-gas/compara/offerte-luce/biorarie/` (anchor "biorarie")
- `https://www.papernest.it/luce-gas/guida/differenza-mercato-libero-tutelato/` (anchor "mercato libero")
- `https://www.papernest.it/luce-gas/distributori/e-distribuzione/` (anchor "e-distribuzione")
- `https://www.papernest.it/luce-gas/distributori/` (anchor "distributore locale")

**FAQ — pool:**
- `https://www.papernest.it/luce-gas/mercato-energetico/servizio-tutele-graduali/`
- `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/acea/dsu/` (bonus sociale luce)
- `https://www.papernest.it/luce-gas/guida/consumo-medio-luce/`
- `https://www.papernest.it/luce-gas/bolletta/conguaglio/`
- `https://www.papernest.it/luce-gas/bolletta/deposito-cauzionale/`
- `https://www.papernest.it/luce-gas/mercato-energetico/fornitura-ultima-istanza/`
- `https://www.papernest.it/luce-gas/bolletta/chiusura/`
- `https://www.papernest.it/luce-gas/bolletta/domiciliazione-bollette/`
- `https://www.papernest.it/luce-gas/bolletta/morosita/cambio-fornitore/`
- `https://www.papernest.it/luce-gas/bolletta/luce/come-leggere/`
- `https://www.papernest.it/luce-gas/bolletta/luce/come-pagare/`
- `https://www.papernest.it/luce-gas/bolletta/luce/energia-reattiva/`

### Dual (luce-gas)

Unione dei pool luce + gas, con preferenza per URL che trattano entrambe le commodity (`/luce-gas/...` invece di `/luce/...` o `/gas/...` specifico). Aggiungere `https://www.papernest.it/luce-gas/compara/offerte-dual-convenienti/` come anchor "offerte dual".

## Workflow di iniezione URL

1. **Step 3 `assemble.py`**: dopo data swap, applicare regex substitution `{{ITA_LINK:slug}}` → `<a class="pvo-link" href="...">anchor</a>` per ogni anchor di `pool body`.
2. **Validazione**: ogni href generato va validato via `url_exists(url)` da `work/seo/skills/internal-linking/query.py`. Miss → log warning + rimuovere `<a>` mantenendo il testo plain o wrapping in `<strong>`.
3. **Step 4 `generate_faq.py`** (o manuale in gate umano): per ogni FAQ pescare 1 URL da `pool FAQ` non presente nel body. Tracking in `.tmp/{c}_{t}/04_faq_links.json`.
4. **Gate finale `run_gates.py`**: (a) conta link body ≥10, (b) conta link FAQ: ≥5 FAQ con 1 link, 0 FAQ con 2+ link, (c) nessuna URL appare sia in body sia in FAQ della stessa pagina.

## Anchor text — regole

- **Preferito**: concetto + keyword esatta (`"PSV"`, `"materia gas"`, `"consumo medio gas"`).
- **Accettabile**: parafrasi breve (`"prezzo gas €/Smc"`, `"mercato libero"`, `"recesso gratuito"`).
- **Vietato**: URL nudo, `"clicca qui"`, `"scopri di più"`, `"leggi l'articolo"`, anchor maggiori di 4-5 parole.
- **Case**: minuscolo salvo sigle (PSV, PUN, ARERA, GME, PDR, POD, FUI, DSU, ISEE, CAF, RID, SEPA) e nomi propri (Italgas, Snam, 2i Rete Gas, Enel, Iren, Engie).

## Cross-page no-overlap

`state/links_used.json` (formato esistente): mantiene per ogni pagina l'elenco delle URL già usate. Quando si genera una nuova pagina simile (es. luce-variabile dopo luce-fisso):
- Calcolare intersezione URL body vecchia pagina ∩ URL body nuova.
- Se overlap > 30% → forzare swap delle URL overlap con varianti dal pool (es. `distributori/e-distribuzione/` per una pagina, `distributori/areti/` per l'altra).
- FAQ sempre diverse tra pagine stessa commodity (topic si ripetono ma anchor URL specifico cambia).

## Example — gas-fisso (build 2026-04-23)

**Body (10 link):**
bolletta-gas, differenza-mercato-libero-tutelato, offerte-gas (×2 contexts), offerte-gas-placet-convenienti, bolletta-gas-imposte, mercato-energetico, costo-medio-gas, distributori, bolletta-seconda-casa.

**FAQ (7 link, 1 per risposta):**
1. tutele-graduali, 2. acea/dsu (bonus), 3. consumo-medio-gas, 4. conguaglio, 5. deposito-cauzionale, 6. fornitura-ultima-istanza, 7. bolletta/chiusura.

**Overlap body ∩ faq**: 0 (✓ regola rispettata).
