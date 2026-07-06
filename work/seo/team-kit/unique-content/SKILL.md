---
name: unique-content
description: Use when a content writer needs to identify what unique editorial angles to write for a papernest.it page on a specific provider. Triggers: "unique content", "cosa scrivere", "angoli editoriali", "cosa mettere nella pagina", before writing any numero-verde/area-clienti/contatti/recensioni page for a provider.
---

# Unique Content

Trova cosa scrivere su una pagina papernest.it che né il sito del fornitore né i competitor dicono già — per rendere la pagina unica e più utile per l'utente.

## Input

**Obbligatori:**
- Nome fornitore (es. "A2A", "Enel", "Octopus Energy")
- Cluster pagina (es. `numero-verde`, `area-clienti`, `recensioni`)

**Opzionale:**
- URL esatto della pagina papernest da scrivere (se già esiste una bozza)

Se manca il cluster → chiedere prima di procedere.

## Workflow

### Step 0 — Leggi la pagina papernest esistente (se presente)

Se l'URL della pagina papernest è fornito o ricavabile dallo slug standard (`/luce-gas/fornitori-energia-elettrica/[fornitore]/[cluster]/`):
1. Fetch live della pagina
2. Estrai: tutti gli H2/H3, testo visibile completo, angoli già trattati, claim già presenti
3. Costruisci una lista "già coperto" — tutti gli angoli che emergono dagli Step 1-3 ma sono già in pagina vanno **esclusi dall'output** o segnalati come "già presente, verificare se aggiornare"

Se la pagina non esiste ancora → procedi senza filtro.
Se il fetch fallisce (redirect loop, timeout, blocco anti-bot) → segnalarlo esplicitamente nell'output e procedere con fallback:
  1. Cerca `site:papernest.it [fornitore] [cluster]` su Google per leggere lo snippet
  2. Se lo snippet non basta, chiedere a Diego di incollare il testo della pagina o l'HTML
  Non silenziare il fallimento — il content writer deve sapere che il filtro "già coperto" è parziale.

### Step 1 — Ricerca fornitore (sito ufficiale)

Cerca e leggi **tutte** le pagine del sito ufficiale del fornitore pertinenti al cluster:
- Query: `site:[fornitore].it [cluster-keywords]` + ricerca diretta
- Estrai: tutto il testo visibile, h2, FAQ, procedure dichiarate, numeri/orari/canali
- Annota esplicitamente: **cosa dicono** e **cosa non dicono**

Non fermarti alla prima pagina — se il fornitore ha sezioni FAQ, help center, area clienti pubblica, leggi anche quelle.

### Step 2 — Ricerca competitor

Cerca le pagine dei competitor SEO principali per lo stesso fornitore + cluster:
- Competitor fissi: facile.it, segugio.it, luce-gas.it, SOStariffe.it
- Query: `[fornitore] [cluster-keywords]` → leggi top 5 risultati non-fornitore
- Annota: cosa aggiungono rispetto al sito ufficiale? Cosa è già "occupato" da tutti?

### Step 3 — Gap analysis

Confronta:
- Cosa dice il fornitore → baseline
- Cosa dicono i competitor → già coperto dal mercato
- Cosa **nessuno dice** → opportunità unica per papernest

Carica il file specifico del cluster per i paletti di ricerca:
- `numero-verde` → leggi `numero-verde.md`
- Altri cluster → usa il buon senso finché non esiste il file dedicato

### Step 4 — Output

Produci la lista degli angoli editoriali in italiano. Per ogni angolo:

```
**[UNICO vs FORNITORE / UNICO vs TUTTI / DIFFERENTE vs COMPETITOR]**
Angolo: [titolo breve dell'angolo, max 10 parole]
Contenuto: [cosa scrivere concretamente — 2-3 frasi]
Perché funziona: [motivazione SEO/utente in 1 frase]
```

Ordine di priorità:
1. Angoli **unici vs fornitore** (il fornitore non lo dice da nessuna parte)
2. Angoli **unici vs tutti** (né fornitore né competitor lo dicono)
3. Angoli **differenti vs competitor** (lo dicono, ma papernest può farlo meglio)

Minimo 5 angoli. Se ne trovi meno di 5 unici, segnalarlo esplicitamente con il motivo.

## Output — Tabella unificata

Dopo aver eseguito gli Step 0-4 (unique-content) e la verifica su ogni claim (verifica.md), produci **una sola tabella** con tutte le colonne unite.

Una riga per claim. "Angolo" e "Contenuto" si ripetono per ogni claim dello stesso angolo.

```markdown
| Angolo | Tipo | Contenuto | Claim verificato | Stato | Fix |
|--------|------|-----------|-----------------|-------|-----|
| [nome angolo breve] | [UNICO vs FORNITORE / UNICO vs TUTTI / DIFFERENTE vs COMPETITOR / MIGLIORAMENTO] | [testo contenuto + perché funziona] | [claim atomico] | ✓/~/⚠/✗/⏰ | [fix o "-"] |
```

**Regole tabella:**
- Colonna "Contenuto": scrivila solo sulla prima riga dell'angolo, lascia vuota le righe successive dello stesso angolo
- Colonna "Fix": solo se stato è ~/⚠/✗/⏰ — altrimenti "-"
- Righe con ✗ in rosso visivo: aggiungere **[DA RIMUOVERE]** nel campo Fix
- Dopo la tabella: blocco riepilogo + verdetto

```markdown
---
**Riepilogo**
Angoli trovati: N | Claim verificati: X
✓ A  |  ~ B  |  ⚠ C  |  ✗ D  |  ⏰ E
Verifiche manuali obbligatorie: [elenco]

**Verdetto:** Pronto per content writer ✓ | Da correggere prima ⚠ | Non usare ✗
---
```

## Integrazione con page-checker

L'output di questa skill alimenta il brief del content writer.
Dopo la scrittura, Diego verifica la pagina con il **page-checker** (fact-check prioritario su numeri verdi e procedure dichiarate).
