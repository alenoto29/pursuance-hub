# Sorgenia builds — fix list + QA finale

Sessione precedente ha buildato 4 assi (luce, gas, prezzo-fisso, prezzo-variabile) e fatto audit page-checker. Questa sessione completa i fix rimasti, verifica contenuto duplicato, ri-passa italian-proofreader e page-checker.

---

## Stato di partenza

| Asse | Gate | Dashboard | WP-ready? |
|---|---|---|---|
| luce | 16/16 ✅ | 2 card ✅ | Quasi — fix numeri verdi |
| gas | 16/16 ✅ | 2 card ✅ | Quasi — fix numeri + FAQ |
| prezzo-fisso | 16/16 ✅ | 2+2 card ✅ | No — artefatti template |
| prezzo-variabile | 16/16 ✅ | 2+2 card ✅ | No — artefatti template |

Build dir: `work/seo/pag-verticali-offerte/fornitori-vert/sorgenia/builds/`

---

## Step 1 — Fix critici (manuale, file HTML)

### A. Numeri verdi errati (tutti e 4 gli assi)

In **ogni** `codice_testo.html` (luce, gas, prezzo-fisso, prezzo-variabile):

- Tabella `pvf-nv-table` + schema JSON-LD `contactPoint`:
  - `800 290 290` → **800 294 333** (servizio clienti fisso)
  - Orari clienti: **Lun-Ven 8:00–20:00 · Sab 8:00–15:00** (attuale su sorgenia.it)
  - Numero nuovi clienti `02 4445 5050`: verifica su sorgenia.it/contattaci e aggiorna
  - Numero business `800 698 020`: verifica su sorgenia.it/contattaci e aggiorna
  - Orari nuovi clienti / business: allinea a quanto trovi su sorgenia.it

> Verifica via WebSearch sorgenia.it/contattaci PRIMA di scrivere i numeri.

---

### B. Stima gas FAQ incoerente (solo gas/codice_testo.html)

- FAQ risposta #1: dice "90–130 €/mese per 1.400 Smc/anno"
- Intro pagina: calcola 153–173 €/mese per stesso consumo
- Fix: allinea la FAQ alla formula pipeline (stima full-bill incluso trasporto + oneri + IVA) oppure aggiungi nota "solo quota materia energia" se la FAQ intende quella

---

### C. Artefatti template visibili (solo prezzo-fisso e prezzo-variabile)

In `prezzo-fisso/codice_testo.html` e `prezzo-variabile/codice_testo.html` ci sono blocchi di testo non finalizzati visibili all'utente. Identificali e rimuovili o sostituiscili:

**1. Card disclaimer** — cerca `<p class="disclaimer">` o simile. Contengono testo malformato tipo:
- `"la scheda numero 1viene inseritacome riferimento per pesare il piano in posizione 1 contro i piani disponibili"`
- `"il modulo 2 del raffrontoviene inseritaper dare contesto a il piano in posizione 2"`
→ Sostituisci con: `"Stima mensile su consumo standard (225 kWh/mese luce / 117 Smc/mese gas). Dettaglio metodologia nel box sopra."`

**2. Chart captions** — cerca `pvf-chart-intro`, `pvf-chart-method`. Contengono pseudo-frasi tipo:
- `"Sintesi rapida Sorgenia prezzo fisso: il dato che orienta tutto e la scadenza; come secondo strato entra contratto..."`
- `"Strada Sorgenia (prezzo variabile): ogni passaggio prende a riferimento i consumi reali..."`
→ Rimuovi completamente questi blocchi se non hanno contenuto reale specifico da inserire.

**3. Timeline `.meta` steps** — cerca `<p class="meta">` nella sezione timeline. Versione Sorgenia ha testo generico inutile tipo:
- `"il resto serve solo per il marketing"`
- `"il giudizio si chiude su il dato volumetrico..."`
→ Sostituisci con meta utili come il gold template A2A (`a2a/builds/luce/codice_testo.html`):
  - Step "Firma contratto": `Tempo richiesto: 10–15 minuti online.`
  - Step "Recesso vecchio fornitore": `Costo: gratuito. Gestito automaticamente da Sorgenia.`
  - Step "Switch tecnico": `Casi speciali: morosità non sanate sul vecchio contratto possono bloccare lo switch.`
  → Adatta a Sorgenia, verifica eventuali specifiche su sorgenia.it.

---

### D. PEC errata (solo prezzo-fisso/codice_testo.html)

- Trova `sorgenia@pec.sorgenia.it` → sostituisci con `sorgenia@legalmail.it`

---

### E. Next Energy Hybrid — classificazione fuorviante (solo prezzo-fisso)

- L'offerta è ibrida (50% prezzo fisso + 50% indicizzato PUN), NON fisso puro
- Trova il badge/label "Fisso" o "Tariffa fissa" per questa offerta
- Aggiungi nota sotto il nome: `"Prezzo parzialmente fisso (componente ibrida fisso+PUN)"`
- Non toccare il codice ARERA o i prezzi — solo la label descrittiva

---

### F. Concordanza numero (luce/gas/codice_testo.html)

- Cerca `"1 offerte fisse"` → sostituisci con `"1 offerta fissa"`
- Cerca `"1 offerte variabili"` → sostituisci con `"1 offerta variabile"`
- Cerca `"Le 1 tariffe"` → sostituisci con `"La tariffa"` (in prezzo-fisso/variabile)
- Cerca `"1 offerte attive"` → `"1 offerta attiva"`

---

## Step 2 — Re-run gates dopo i fix

```bash
cd work/seo/pag-verticali-offerte/fornitori-vert
for axis in luce gas prezzo-fisso prezzo-variabile; do
  python3 skills/generate-supplier-page/scripts/run_gates.py \
    --build-dir sorgenia/builds/$axis \
    --master _data/fornitori-master.json \
    --fornitore sorgenia 2>&1 | grep "Result\|Verdict\|FAIL"
done
```

Tutti devono essere 16/16 PASS. Se qualcosa regredisce, investigare prima di procedere.

---

## Step 3 — Check contenuto duplicato cross-asse

Verifica che i 4 assi non abbiano sezioni testuali identiche che potrebbero essere penalizzate come thin content:

1. Leggi i 4 `codice_testo.html`
2. Confronta: intro paragrafo, H2 testi, sezione fisso/variabile, timeline intro, VSA intro, carousel intro
3. Flag sezioni che sono copia esatta tra assi — in particolare:
   - luce vs gas (stesso h2_fv è atteso, ma il testo sotto dovrebbe differire)
   - prezzo-fisso vs prezzo-variabile (stessa h2_carousel è stata rilevata)
4. Se trovi duplicati esatti non accettabili: riscrivere a mano la variante più debole con wording alternativo (consulta `skills/generate-supplier-page/references/wording_variants.json` per varianti disponibili)

---

## Step 4 — Italian Proofreader

Skill: `work/seo/team-kit/skills/italian-proofreader/SKILL.md`

Esegui su tutti e 4 i testi. Per ognuno leggi `codice_intro.html` + `codice_testo.html` e applica la skill. Focus su:
- Errori grammaticali rimasti dopo i fix manuali
- Accenti mancanti (`modalita` → `modalità`, `qualita` → `qualità`)
- Registro "tu" coerente
- Frasi zoppicanti o ambigue
- NON riscrivere sezioni intere — solo fix puntuali

---

## Step 5 — Page-checker finale (luce + gas only)

Skill: `work/seo/team-kit/skills/page-checker/SKILL.md`

Ri-esegui solo su luce e gas (i due assi da caricare su WP). Gli assi prezzo-fisso/prezzo-variabile sono dormant e possono aspettare.

Per ogni asse usa i file locali:
- `builds/luce/codice_intro.html` + `codice_testo.html` + `metadata.json`
- `builds/gas/codice_intro.html` + `codice_testo.html` + `metadata.json`

Verdetto atteso post-fix: **Pubblicabile ✓** (0 critici, max 2 medi).

Se escono ancora "Fix necessari": valuta se i medi rimasti sono accettabili o bloccanti.

---

## Step 6 — Commit finale

Solo quando luce + gas sono "Pubblicabile ✓":

```bash
git add work/seo/pag-verticali-offerte/fornitori-vert/sorgenia/
git add work/seo/pag-verticali-offerte/fornitori-vert/skills/generate-supplier-page/scripts/assemble.py
git commit -m "fix: sorgenia builds — phone numbers, dashboard empty, template artifacts, concordance"
```

---

## Riferimenti rapidi

| Cosa | Dove |
|---|---|
| Gold template (A2A luce) | `a2a/builds/luce/codice_testo.html` |
| Numeri verdi corretti | sorgenia.it/contattaci (verifica live) |
| Wording variants library | `skills/generate-supplier-page/references/wording_variants.json` |
| Italian-proofreader skill | `work/seo/team-kit/skills/italian-proofreader/SKILL.md` |
| Page-checker skill | `work/seo/team-kit/skills/page-checker/SKILL.md` |
| Audit report sessione precedente | `sorgenia/.audit/REPORT.md` |
| Run gates script | `skills/generate-supplier-page/scripts/run_gates.py` |
| Design system | `work/seo/design-system/CLAUDE.md` |
