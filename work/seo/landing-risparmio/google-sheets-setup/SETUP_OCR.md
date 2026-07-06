# Setup OCR bolletta — Mindee + Apps Script

Estensione del simulatore con upload bolletta. Estrae fornitore/consumo automaticamente, precompila il quiz, ranking offerte partner.

Architettura:
```
Browser (cta-simulatore-ocr.html)
   │  POST { action: ocr_bolletta, file_b64, mime }
   ▼
Apps Script doPost  ──────►  Mindee Energy Bill API
   ◄────────────  JSON normalizzato  ────────────
   │
   ▼
Browser → ranking offerte (catalog da doGet)
```

---

## 1. Account Mindee (5 minuti)

1. Vai su https://platform.mindee.com → registra account (free)
2. Free tier: **250 pagine/mese** (≈ 8/giorno) — basta per spike + early traffic
3. Dopo registrazione: dashboard → **API Keys** → copia la chiave
4. Verifica che il prodotto **Energy Bill** sia abilitato nel tuo account (Models → Off-the-shelf APIs)

Endpoint usato (già hardcoded in `apps_script.gs`):
```
https://api.mindee.net/v1/products/mindee/energy_bill/v1/predict
```

Costo a regime (sopra 250 pagine): **~0.10€/pagina** plan Starter, scende su volumi.

---

## 2. Configura Apps Script con la chiave

1. Apri il Google Sheet del progetto → **Estensioni → Apps Script**
2. Apri **Project Settings** (icona ingranaggio sinistra)
3. Scorri fino a **Script Properties** → **Add script property**:
   - Property: `MINDEE_API_KEY`
   - Value: `<la-chiave-copiata-da-mindee>`
4. Salva

La chiave non viene committata, sta server-side, non passa dal browser. ✅

---

## 3. Deploy nuovo Web App (POST richiede ridistribuzione)

Apps Script tratta GET e POST separatamente — il deploy esistente per `doGet` **non** abilita automaticamente `doPost`. Serve nuovo deploy.

1. Apps Script editor → **Deploy → Manage deployments**
2. Sull'esistente Web App → matita ✏️ (Edit)
3. Version: **New version** → descrizione: "v2 — OCR doPost added"
4. Conferma → ottieni nuovo URL `/exec` (potrebbe essere lo stesso ID se hai aggiornato la versione anziché creato un nuovo deployment — verificare)
5. Test rapido in console browser:
   ```js
   fetch('https://script.google.com/macros/s/DEPLOY_ID/exec', {
     method: 'POST',
     body: JSON.stringify({ action: 'ocr_bolletta' })  // senza file_b64 → errore atteso
   }).then(r => r.json()).then(console.log)
   // Output atteso: { ok: false, error: "file_b64 missing" }
   ```
   Se ricevi quel JSON → doPost vivo. ✅
   Se ricevi HTML/redirect → deploy mancato, ripetere step 1-3.

---

## 4. Aggiorna URL nel frontend

In `cta-simulatore-ocr.html` riga 109 ca:
```js
var ENDPOINT = 'https://script.google.com/macros/s/REPLACE_WITH_DEPLOY_ID/exec';
```
Sostituisci `REPLACE_WITH_DEPLOY_ID` con l'ID del deploy.

(Stesso URL del catalog `LANDING_DATA_URL` usato da `codice_testo.html`/`cta-simulatore.html` — il file Apps Script è uno solo, sia GET che POST dallo stesso endpoint.)

---

## 5. Test end-to-end

1. Apri `cta-simulatore-ocr.html` direttamente nel browser (file://)
   - oppure servilo localmente: `cd work/seo/landing-risparmio && python3 -m http.server 8000`
2. Carica una bolletta reale di test (PDF o foto)
3. Verifica:
   - Spinner appare per 3-8 secondi
   - Pannello "Dati estratti" si popola (almeno fornitore + consumo)
   - Top 3 offerte ordinate per costo annuo crescente
   - Pannello debug `<details>` mostra raw JSON
4. Se errore → leggi raw JSON nel debug, confronta con [Mindee schema](https://developers.mindee.com/docs/energy-bill-ocr) per capire quali campi mancano

---

## 6. Pitfall noti

| Problema | Causa | Fix |
|---|---|---|
| `MINDEE_API_KEY not configured` | Script Property mancante | Step 2 |
| `mindee http 401` | API key sbagliata | Rigenerare key su platform.mindee.com |
| `mindee http 429` | Quota superata | Upgrade plan o cache risultati |
| Risposta vuota / `supplier: null` | Bolletta illeggibile (foto storta/blur) | Frontend gestisce: messaggio "compila manualmente" |
| `mindee http 422` | File corrotto / formato non supportato | Validazione client-side già in place (max 5MB, .pdf/.jpg/.png) |
| CORS error nel browser | doPost non deployato come Anyone | Re-deploy con "Who has access: Anyone" |
| Catalog `null` su prima OCR | doGet preload non terminato | Già gestito: ranking degrada a "catalog non disponibile" |
| Spesa annua sbagliata | Heuristic `× 6` per bolletta bimestrale | Da raffinare: leggere `period_start/end` da Mindee se disponibile |

---

## 7. Limiti dell'MVP spike

Cose **non** fatte (per la prossima iterazione):

- Compressione client-side immagini > 1MB (riduce upload + tempo OCR)
- Caching localStorage del catalogo (riduce fetch ripetute)
- Fuzzy matching fornitore estratto vs catalog (es. "Enel Energia SpA" → "Enel Energia")
- Disclaimer GDPR esplicito sul caricamento bolletta (richiesto Legal prima di prod)
- Integrazione design system papernest (`design-system/design_tokens.css`)
- Merge in `cta-simulatore.html` come step 0 opzionale (post-validazione)
- A/B test percorso OCR vs percorso quiz manuale
- Fallback OCR self-hosted (Tesseract) se Mindee quota esaurita

---

## 8. Quando merge in cta-simulatore.html

Solo dopo:
- [ ] Test su 5+ bollette reali di partner diversi (Enel, Eni, Edison, ecc.)
- [ ] Tasso estrazione corretta > 80%
- [ ] Approval Legal su privacy (file caricato, mai persistito, disclaimer in UI)
- [ ] Approval Design System su stile (rifare con token Papernest)
- [ ] Skill `cta-simulatore` aggiornata per gestire step 0 OCR opzionale

Workflow merge: `cta-simulatore` skill → modificare `cta-simulatore.html` esistente, NON ricreare. La spike file `cta-simulatore-ocr.html` può essere cancellata dopo merge (o tenuta come reference).
