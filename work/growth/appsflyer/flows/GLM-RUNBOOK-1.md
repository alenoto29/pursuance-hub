# RUNBOOK FASE 1 — scrittura flow doc (esecutore: GLM in loop)

> Tu sei l'ESECUTORE DI SCRITTURA. Le decisioni tecniche sono già prese e bloccate negli spec sheet.
> Non aggiungere fatti, non risolvere ambiguità di testa tua, non "migliorare" gli spec.

## Contesto minimo

- Branch di lavoro: `feature/attribution-flows` (verificare con `git branch --show-current`; se diverso: STOP, segnala).
- Doc madre (glossario, NON toccare): `work/growth/appsflyer/attribution-a-to-z.md`
- Spec sheet (fatti vincolati, NON toccare): `work/growth/appsflyer/flows/specs/0*.md`
- Template struttura output (vincolante): `work/growth/appsflyer/flows/specs/TEMPLATE.md`
- Output attesi: `work/growth/appsflyer/flows/<NN>-<scenario>.md` (stesso nome dello spec, senza prefisso `specs/`)

## Modalità di esecuzione raccomandata: sessione fresca per iterazione

Ogni iterazione va eseguita in una sessione NUOVA (`claude -p` da shell, prompt in `GLM-PROMPT-ITER.txt`), non in un'unica sessione lunga: il runbook è idempotente apposta (trova il primo file mancante e riparte da lì). Una singola invocazione fa UNA iterazione e si ferma.

## Loop — UNA iterazione = UN file

Ad ogni invocazione:

1. Ordine fisso: `01-gads-android → 02-meta-android → 03-asa-ios → 04-gads-ios → 05-meta-ios → 06-organic`.
2. Trova il PRIMO scenario dell'ordine che non ha ancora il suo file in `flows/` → quello è il target. Se tutti e 6 esistono: STOP, dichiara fase 1 completa.
3. Leggi: TEMPLATE.md + lo spec del target + attribution-a-to-z.md (solo le sezioni citate nei "Rimandi" dello spec).
4. Scrivi `flows/<NN>-<scenario>.md` seguendo il TEMPLATE alla lettera. Il contenuto tecnico viene SOLO dallo spec.
5. Self-check (sotto). Se fallisce → correggi PRIMA di committare.
6. Commit: `git add work/growth/appsflyer/flows/<file> && git commit -m "add: attribution flow doc <NN>-<scenario>"` — un file, un commit, nient'altro nel commit.
7. Fine iterazione. (Se giri in loop automatico: riparti dal punto 2.)

## Regole vincolanti (violarne una = file da rifare)

1. **Zero fatti fuori spec.** Ogni affermazione tecnica del doc deve essere rintracciabile nello spec o nella sezione a-to-z citata. Buco informativo → scrivi `[DA VERIFICARE: <cosa>]`, NON riempire con conoscenza tua. I marker `[DA VERIFICARE]` già presenti nello spec vanno RIPORTATI nel doc, mai risolti.
2. **Copertura totale.** Ogni bullet/step/failure mode dello spec deve comparire nel doc.
3. **Struttura fissa.** Sezioni e colonne esattamente come TEMPLATE.md. Sezioni `[SOLO ...]` incluse/omesse secondo quanto lo spec indica.
4. **No rispiegazioni.** Concetto già nel doc madre → link `[testo](../attribution-a-to-z.md)`, non duplicare la spiegazione.
5. **1 file = 1 commit**, prefisso `add:`, messaggio in inglese.

## Self-check obbligatorio (prima del commit)

Compila mentalmente questa checklist e dichiara l'esito nel messaggio finale dell'iterazione:

- [ ] Ogni step dello spec ha la sua riga nella tabella "Viaggio dati"
- [ ] Ogni failure mode dello spec ha il suo callout
- [ ] Ogni `[DA VERIFICARE]` dello spec è presente nel doc (conta: N spec = N doc)
- [ ] Nessuna affermazione tecnica assente dallo spec (rileggi il doc frase per frase con questa domanda)
- [ ] Sezioni conformi al TEMPLATE (ordine, nomi, colonne tabella)
- [ ] Riga BigQuery finale presente e coerente con lo spec
- [ ] Link al doc madre funzionanti (path relativi corretti da `flows/`)
- [ ] Italiano, termini tecnici inglesi, stile denso senza fronzoli

## Cosa NON fare

- Non modificare: spec, TEMPLATE, doc madre, HTML esistenti, nulla fuori da `flows/*.md`.
- Non fare push (lo fa Alessandro dopo review).
- Non generare l'HTML (fase 2, runbook separato, parte solo dopo review umana dei MD).
- Non aggiungere sezioni extra "utili" non previste dal template.
