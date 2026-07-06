# Day 2 — Setup interfaccia + walkthrough simulatore + best practices

Sessione hands-on: 45 minuti. Obiettivo: alla fine della sessione, l'interfaccia e pronta e si capisce come e strutturato un progetto reale.

---

## Parte 1 — Setup interfaccia (15 min)

### Claude Pro (Cowork — interfaccia web)

1. Accedere a [claude.ai](https://claude.ai)
2. Aprire un nuovo progetto (icona cartella nella sidebar)
3. Dare un nome al progetto (es. "Simulatore Bollette")
4. Nella sezione "Project knowledge":
   - Caricare il file `CLAUDE.md` del progetto — questo e il "manuale" che Claude legge automaticamente
   - Caricare eventuali file di contesto (dati, specifiche, reference)
5. Scrivere nella chat: qualsiasi richiesta nel contesto del progetto

**Concetto chiave**: il progetto in Cowork e una "stanza" dove Claude ha gia tutto il contesto. Non serve rispiegare nulla ogni volta che apri una nuova conversazione nello stesso progetto.

### Claude Code (VS Code — per chi vuole andare oltre)

1. Aprire VS Code
2. Aprire il terminale integrato (Ctrl+`)
3. Navigare nella cartella del progetto: `cd work/seo/nome-progetto/`
4. Claude Code legge automaticamente il CLAUDE.md della cartella
5. Tutto quello che succede e locale: file, script, output

**Quando usare quale**:
| Situazione | Strumento |
|---|---|
| Analisi, brainstorming, report, business case | Cowork (web) |
| Creare/modificare file, pipeline Python, automazione | Code (VS Code) |
| Task rapidi, domande | Cowork (web) |
| Lavoro strutturato su progetto con molti file | Code (VS Code) |

---

## Parte 2 — Walkthrough simulatore (20 min)

### Cosa fa il simulatore

Una landing page interattiva dove l'utente:
1. Risponde a 5 domande sulla propria situazione energetica
2. Vede un grafico con il confronto tra la sua spesa e le offerte sul mercato
3. Vede le offerte dei fornitori ordinate per convenienza
4. Puo cliccare per essere richiamato dal team commerciale

### Come e strutturato il progetto

```
work/seo/landing-risparmio/
├── CLAUDE.md                    ← Il "manuale" del progetto
├── SPEC.md                      ← La specifica dettagliata (architettura, vincoli, regole)
├── codice_testo.html            ← L'output principale (~1850 righe HTML + JS + CSS)
├── cta-simulatore.html          ← CTA interattiva (quiz 4 step per redirect)
├── design-system/               ← Colori, font, spacing — le regole visive
├── google-sheets-setup/         ← Collegamento al Google Sheet con i prezzi live
├── skills/                      ← 5 "ricette" per modificare parti specifiche
│   ├── wp-page-builder/         ← Modifiche al codice principale
│   ├── card-offerta/            ← Genera le card dei fornitori
│   ├── cta-simulatore/          ← Modifiche alla CTA
│   ├── italian-proofreader/     ← Revisione linguistica
│   └── landing-validator/       ← Audit pre-pubblicazione (9 check)
└── tools/                       ← Script Python per operazioni automatiche
    ├── xml_extractor.py         ← Estrae dati ARERA dai file XML
    └── ...
```

### I concetti chiave mostrati dal simulatore

**1. CLAUDE.md = il manuale del progetto**

Aprire `work/seo/landing-risparmio/CLAUDE.md` e mostrare:
- La panoramica del progetto (cosa fa, per chi)
- Le regole non negoziabili (es. "non usare plugin WordPress")
- Lo stato tecnico attuale (versione, partner, breakpoint)
- Gli ID critici che non si possono rinominare

> "Quando Claude apre questo progetto, legge questo file e sa gia tutto. Non devi rispiegare nulla."

**2. Le skill = ricette specializzate**

Aprire `work/seo/landing-risparmio/skills/landing-validator/SKILL.md` e mostrare:
- L'Intent (cosa deve fare)
- Le Runtime Rules (le regole non negoziabili)
- Il Workflow (step per step)
- I QA Gates (come verificare il risultato)

> "Non chiedi 'controlla la pagina'. Chiedi 'esegui il landing-validator' e lui sa esattamente cosa controllare: tag chiusi, responsive, link funzionanti, 9 check specifici."

**3. Pipeline = catena di montaggio**

Mostrare la cartella `tools/` e spiegare:
- Ogni script ha un numero progressivo (00, 01, 02...)
- L'output di uno diventa l'input del successivo
- Se lo step 3 fallisce, si riparte dallo step 3, non da zero
- I file intermedi vanno in `.tmp/`

**4. Design System = coerenza visiva**

Mostrare brevemente `design-system/` e spiegare:
- Colori, font, spaziature sono definiti in un file unico
- Qualsiasi modifica visiva parte da li
- Non si inventano colori o stili: si usano quelli definiti

---

## Parte 3 — Best practices (10 min)

### 1. Contesto > prompt

La qualita dell'output dipende dal contesto che dai a Claude, non dalla formulazione del prompt.
Un prompt perfetto con contesto insufficiente produce output mediocre.
Un prompt semplice con contesto completo produce output eccellente.

### 2. Parti dal CLAUDE.md

Prima di lavorare su qualsiasi progetto, la prima cosa e creare o leggere il CLAUDE.md.
Questo file dice a Claude:
- Cos'e il progetto
- Quali sono i vincoli
- Cosa non fare
- Dove sono i file importanti

### 3. Un task ricorrente = una skill

Se fai qualcosa piu di 2 volte, scrivilo come skill.
Una skill non e un prompt salvato — e una specifica con:
- Regole precise
- Errori documentati (Gotchas)
- Controllo qualita integrato

### 4. Errore = miglioramento

Quando Claude sbaglia, non buttare via l'output. Documenta l'errore come Gotcha nella skill.
La prossima esecuzione non ripetera quell'errore.

### 5. Gate prima di pubblicare

Mai pubblicare senza un controllo:
- Se hai una skill di validazione → eseguila
- Se non ce l'hai → chiedi a Claude "rivedi questo output e dimmi cosa non va"
- Se il punteggio e sotto la soglia → non pubblicare

### 6. Aggiungere altri progetti

Per aggiungere un nuovo progetto alla propria istanza Claude:

**In Cowork (web)**:
1. Crea un nuovo progetto
2. Aggiungi un CLAUDE.md con: cosa fa il progetto, vincoli, file importanti
3. Carica i file di contesto nel project knowledge

**In Code (VS Code)**:
1. Crea una cartella: `work/seo/nome-progetto/`
2. Crea un `CLAUDE.md` al suo interno
3. Claude lo legge automaticamente quando lavori in quella cartella

Template minimo per CLAUDE.md di un nuovo progetto:

```markdown
# CLAUDE.md

## Cos'e questo progetto
[1-2 frasi: cosa fa e per chi]

## Obiettivo
[Cosa deve produrre]

## Vincoli
[Cosa non fare, limiti, regole]

## File importanti
[Lista dei file principali e cosa contengono]

## Stato attuale
[A che punto siamo]
```
