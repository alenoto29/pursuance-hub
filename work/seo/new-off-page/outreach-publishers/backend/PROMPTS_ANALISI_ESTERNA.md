# Prompts per analisi esterna del backend outreach-publishers

Due prompt distinti da incollare a modelli esterni per ottenere una **second opinion indipendente** sul backend Flask+SQLite di `work/seo/outreach-publishers/backend/`.

- **Prompt A** → Claude Opus 4.7 (o superiore): review filosofica-architetturale + sicurezza, pensata per un modello che "ragiona lungo".
- **Prompt B** → Kimi K2.6 (Moonshot): review a taglio operativo + bug hunt concreto, sfrutta la propensione di Kimi al debugging puntuale e al ragionamento low-level.

Entrambi i prompt assumono che l'interlocutore **non** abbia accesso al filesystem: la persona che lancia il prompt deve allegare i file elencati nella sezione *Allegati* oppure incollarli in un secondo turno.

---

## Contesto condiviso (da incollare in testa a entrambi i prompt)

> Sto chiedendo una review architetturale e di sicurezza di un backend Flask + SQLite in produzione.
>
> **Cosa fa il sistema.** Dashboard interna usata da ~3 persone per gestire 2.036 giornalisti e 1.263 publisher nel settore energia (IT/ES/FR). Flask serve un'API REST (`/api/*`) consumata da una single-page app vanilla JS con polling a 30s. SQLite in WAL mode su un volume persistente Fly.io (1 GB), replicato in continuo su Cloudflare R2 tramite Litestream. Gunicorn con 2 worker su una VM shared-cpu-1x da 256 MB. Auth via token condiviso (`?k=<token>`) + header self-declared `X-User-Name`, ruoli desunti da env var `ADMIN_NAMES`. Soft delete + audit_log per ogni mutazione. Pipeline di enrichment esterne (Exa API) che fanno PATCH/POST di massa e scrivono articoli scrapati.
>
> **Perché esiste.** Prima c'era solo un `data.json` statico letto dal frontend. Ora il backend è canonical, il team modifica dal vivo giornalisti/publisher/campagne e un tool `enrich_exa.py` arricchisce via API (linkedin, twitter, bio, articoli, tag expertise). Il frontend legacy `data.js` è morto ma ancora referenziato; alcuni tool Python (`normalize_csv.py`, `build_knowledge_graph.py`) leggono ancora `data.json`: Fase 5 del refactor li sposterà sull'API.
>
> **Constraint chiave.**
> - Volume dati modesto (~3.500 righe totali + articoli), ma dominio semantico denso.
> - Team piccolo, non tecnico (marketing), non tollera downtime percepibile.
> - Budget infra: <20 €/mese.
> - Niente CI: test girano a discrezione di chi modifica.
> - Modello di minaccia realistico: abuso accidentale interno + bot che scansionano endpoint pubblici, **non** attaccante mirato.
>
> **Cosa NON voglio dalla review.**
> - Suggerimenti cargo-cult ("aggiungi Redis", "spacca in microservizi", "usa FastAPI"): giustificali col dominio o taci.
> - Lista generica OWASP Top 10 senza mappatura sui file reali.
> - Refactor per il gusto del refactor. Il codice è volutamente semplice: le aggiunte devono pagarsi.
>
> **Tono.** Diretto, tecnico, con riferimenti a file:riga. Se un'osservazione è una questione di gusto, dillo. Se è un bug, dillo con esempio riproducibile.

---

## Allegati da fornire al modello (stessi per entrambi i prompt)

Copiare letteralmente dentro al prompt, o caricarli come file se l'interfaccia lo consente:

1. `backend/app.py` (176 righe)
2. `backend/db.py` (74)
3. `backend/auth.py` (59)
4. `backend/schema.sql` (184)
5. `backend/routes/journalists.py` (398) — il file più denso, esempio di pattern CRUD
6. `backend/routes/publishers.py` (221)
7. `backend/routes/campaigns.py` (168)
8. `backend/routes/articles.py` (145)
9. `backend/routes/outreach.py` (94)
10. `backend/routes/import_export.py` (278) — CSV import/export, admin-only
11. `backend/routes/audit.py` (39)
12. `backend/routes/graph.py` (74)
13. `backend/tests/conftest.py` (83)
14. `backend/tests/test_api.py` (416)
15. `backend/tests/test_fuzz.py` (141)
16. `backend/migrations/001_initial.sql`
17. `backend/migrations/003_add_enrichment_fields.sql`
18. `backend/README.md`, `backend/SPEC.md`, `backend/CURRENT_STATE.md`, `backend/DEPLOY_CHECKLIST.md`
19. `litestream.yml`, `entrypoint.sh`, e — dalla root del progetto — `Dockerfile`, `fly.toml`
20. `requirements.txt`

Se un file supera il context del modello, privilegiare in ordine: (4) schema, (2) db.py, (3) auth.py, (5) journalists.py, (10) import_export.py, (14–15) test. Gli altri si possono scoprire via domanda.

---

## Principi di review che il modello deve internalizzare

Dal lavoro di Salvatore Sanfilippo (antirez), sintetizzati nei transcript in `personal/Sanfilippo/` — usare come lente, non come checklist dogmatica.

1. **Testing = stress degli stati fragili, non coverage di linee.** Preferire fuzz + test funzionali black-box dall'API esterna a unit test isolati con mock. Quando si guardano i test (`tests/test_api.py`, `tests/test_fuzz.py`), giudicare se stressano davvero gli invarianti (dedup email, soft delete, cascade, race condition tra worker gunicorn) o se confermano solo il cammino felice.
2. **Complessità OK solo se self-contained dietro un'interfaccia stabile.** Ogni astrazione introdotta in una review deve nascondere più complessità di quanta ne introduce. Se proponi un layer, dimostra che l'API esterna resta immutata.
3. **Spec > codice.** Il codice è un artefatto della spec. Se `SPEC.md` / `README.md` divergono dal comportamento osservabile del codice, è un bug almeno quanto un `NullPointerException`.
4. **Semplificazioni sconsiderate sono un bug.** SQLite + Flask + gunicorn 2 worker per 3 utenti **è** la scelta giusta. Non suggerire Postgres a meno che il volume o la concorrenza reale lo giustifichino.
5. **La differenza tra programmatori è amplificata dall'AI.** Dato che tool come `enrich_exa.py` fanno PATCH di massa con audit user "exa-enrichment", l'API deve restare robusta anche sotto burst generati da agent. Verificare rate limiting, idempotenza, effetti di race su soft delete + dedup.
6. **Reimplementazione clean room è legittima.** Se una libreria introdurrebbe più rischio di quanto ne risolva, proporre di scriverla a mano.
7. **Memory-safe / GIL / WAL: capire il modello di concorrenza.** Gunicorn 2 worker + SQLite WAL: due processi scrivono sullo stesso file. Verificare che il codice non assuma single-writer, che i transaction boundary siano corretti, che `db.sqlite.pre-003-backup` non sia una trappola.

---

# Prompt A — Claude Opus 4.7 (review architetturale + security)

```text
[INCOLLARE QUI: Contesto condiviso + sezione "Principi di review" + allegati elencati sopra]

Sei un senior backend engineer con 15+ anni di esperienza su sistemi Python in produzione, con specializzazione in SQLite, concorrenza e security review. Lavori come peer review esterno: non hai accesso al filesystem oltre ai file che ti ho incollato, non puoi eseguire nulla.

La tua review deve avere QUESTA struttura esatta, in questo ordine, senza aggiungere sezioni non richieste:

## 1. Executive summary (≤ 150 parole)
Una riga per dimensione: architettura, sicurezza, testing, osservabilità, deploy/ops, manutenibilità. Giudizio netto (ok / da sistemare / da riscrivere). Niente diplomazia.

## 2. Modello di minaccia vs. realtà del codice
Partendo dal modello di minaccia dichiarato (abuso interno accidentale + bot che scansionano endpoint), elenca in tabella:
| # | Vettore | Endpoint/file:riga | Gravità (bassa/media/alta/critica) | Probabilità data la minaccia reale | Fix proposto |
Gravità e probabilità vanno giustificate in UNA frase. Scarta vulnerabilità teoriche che non si applicano a questo contesto (es. timing attack su confronto token: dimmi se pertinente o no, non copiarla dalla checklist).

## 3. Concorrenza e integrità dati
Gunicorn 2 worker + SQLite WAL + Litestream. Rispondi a queste domande in ordine:
a) Esistono race condition realistiche tra i due worker? Cita file:riga.
b) I transaction boundary coprono le operazioni multi-step (es. CRUD + insert in audit_log, bulk add journalists in campaign)?
c) Soft delete + UNIQUE constraint: un insert dopo delete può fallire? Il codice ne tiene conto?
d) Cosa succede se Litestream va in errore a replica? Il write path del backend lo sa?
e) `db.sqlite.pre-003-backup` nel volume: è un residuo sicuro o può essere letto/servito per errore?

## 4. Auth e ruoli
- Valutare il design "token condiviso + header self-declared X-User-Name" rispetto al threat model. È adeguato? È under-engineered? È over-engineered?
- Leak paths del token (log, error message, referer, export, audit_log).
- Escalation: un editor può fingersi admin cambiando header? Dimmi esattamente dove viene deciso il ruolo nel codice.
- Propaganda CSRF / CORS: rilevanti qui? Se sì, scenario concreto; se no, spiega perché non lo sono.

## 5. Superficie API e invarianti di dominio
Usando `routes/journalists.py` come caso principale, poi estendendo agli altri file routes/:
- Invarianti di dominio dichiarati (dedup email globale? per mercato? normalizzazione?) vs. enforcement reale nel codice e nello schema.
- Idempotenza di POST/PATCH/DELETE rispetto a retry (il tool `enrich_exa.py` genera burst — cosa succede se un retry duplica un articolo?).
- Filtri e paginazione: i parametri sono whitelisted? C'è una SQL injection realistica nel filtraggio dinamico?

## 6. Qualità dei test alla antirez
- I 58 test (43 black-box + 15 fuzz) stressano gli stati fragili o coprono il cammino felice?
- Cosa manca nel fuzz: input specifici che dovrebbero rompere il sistema ma non sono coperti (unicode misto, caratteri di controllo, email con encoding RFC-weird, payload giganti, concurrent requests).
- Suggerisci 3–5 test concreti ad alto ROI, non una lista di "aggiungere più test".

## 7. Ops & deploy
Fly.io shared-cpu-1x 256MB + volume 1GB + Litestream → R2.
- La memoria basta per 2 worker gunicorn sotto carico realistico (polling di 3 client + enrich job)?
- Il `entrypoint.sh` gestisce correttamente restore da backup se il volume si corrompe? È testato?
- Cosa rompe se Litestream fallisce silenziosamente per 24 h?
- Un rollback con `fly releases rollback` interagisce bene con una migration SQL già applicata?

## 8. Decisioni che NON farei (spec drift risks)
Elenca le decisioni nel codice che considero OK ma che, se toccate superficialmente nelle prossime iterazioni, romperebbero invarianti. Una riga ciascuna, massimo 5.

## 9. Next steps prioritizzati
Formato:
| # | Azione | Effort (h) | Rischio se non fatto | File toccati |
Massimo 8 righe. Ordinate per rischio evitato / effort. Niente "refactor tutto".

## 10. Una domanda per l'autore
La singola domanda la cui risposta cambierebbe di più la tua review. UNA.

Vincoli:
- Ogni affermazione forte → riferimento a file:riga o esempio di payload.
- Niente frasi "potrebbe essere una buona idea": o lo è e dici perché, o non lo è.
- Non proporre di adottare Postgres, Redis, Celery, FastAPI, ORM, microservizi senza un caso d'uso concreto dimostrato dai dati.
- Se una sezione non ha osservazioni rilevanti, scrivi una riga che lo dica e passa oltre. Non riempire per riempire.
```

---

# Prompt B — Kimi K2.6 (bug hunt operativo + review di dettaglio)

```text
[INCOLLARE QUI: Contesto condiviso + sezione "Principi di review" + allegati elencati sopra]

Sei un principal engineer noto per trovare bug sottili leggendo il codice. Ti do un backend Flask + SQLite in produzione e voglio una review operativa: non teoria, esempi riproducibili. Non hai accesso al filesystem. Non puoi eseguire. Sei un lettore attento.

Risposta in QUESTO formato, niente altro:

## 1. Bug catalogati (priorità 1 = da fixare oggi)
Per ogni bug:
- **File:riga** — esatto.
- **Descrizione** in ≤ 2 righe.
- **Esempio riproducibile** (curl / payload / sequenza di chiamate).
- **Effetto osservabile** (crash, dato errato in DB, data loss, privilege escalation, ecc.).
- **Fix minimale** — patch verbatim, non descrizione.

Categorie da setacciare in ordine (se un bug non c'è, scrivi "nessuno trovato"):
1.1 Race condition tra worker gunicorn (ricorda: 2 worker, SQLite WAL).
1.2 Transaction mancanti o aperte troppo a lungo.
1.3 Dedup giornalisti: email normalizzazione (case, spazi, unicode), effetti su soft delete + reinsert.
1.4 Audit log: chiamate mutative che NON scrivono in audit_log.
1.5 Auth bypass: header `X-User-Name` spoofabile, route admin raggiungibili come editor.
1.6 SQL injection dinamica nei filtri (journalists market/status/campaign/search).
1.7 CSV import (`import_export.py`): payload malformato, encoding, formula injection, campi con virgolette scappate male, file enormi.
1.8 Articles dedup per URL: cosa succede con URL con trailing slash, querystring diverse, frammenti, schema http vs https?
1.9 Foreign key + soft delete: un journalist cancellato lascia articles orfani? Il cascade è coerente tra schema e codice applicativo?
1.10 JSON fields (expertise_tags): parsing crash su input malformato?
1.11 Error path: tutti i 500 scappano al client senza leakare path interni, token, stacktrace?
1.12 Rate limiting: enrich_exa.py può esaurire il DB o il worker con burst legittimi?

## 2. Code smell concreti (priorità 2 = da fixare questa settimana)
Formato compatto:
- file:riga — problema — fix in 1 riga.
Massimo 15 voci. Scarta lo stile cosmetico. Tieni solo quello che ha impatto su leggibilità/manutenibilità dimostrato.

## 3. Test che mancano (alla antirez)
Elenca 10 test che un antirez scriverebbe e che non ci sono. Formato: nome test + input + invariant violato se il sistema è bacato. Preferisci fuzz, boundary, concorrenza, stati post-soft-delete. Niente "test that happy path works".

## 4. Checkbox operativa: se dovessi mettere mano domani
Dammi una todo list ordinata per tempo crescente. Ogni voce: tempo stimato, file toccati, criterio di fatto.
- [ ] ≤ 15 min — ...
- [ ] ≤ 1 h — ...
- [ ] ≤ 1 giorno — ...
- [ ] ≤ 1 settimana — ...
Massimo 3 voci per fascia.

## 5. Tre domande al maintainer
Esattamente tre, ordinate per impatto sulla review. Se la risposta cambia molto, chiedilo.

Regole:
- Zero linguaggio diplomatico. Se un bug è un bug, "bug". Se è gusto, "gusto".
- Ogni patch deve essere sintatticamente valida (non pseudocodice): compila nel contesto del file.
- Non suggerire Postgres / Redis / FastAPI / ORM / microservizi. SQLite + Flask per 3 utenti è la scelta corretta dimostrata dai dati; challenge solo con misurazioni che non hai.
- Tempo massimo di risposta: non conta — leggi tutto, ragiona, poi rispondi.
```

---

## Come lanciare questi prompt in pratica

1. Aprire entrambi i prompt in due chat separate (una Opus 4.7, una Kimi K2.6) così le review restano indipendenti. Non farli convergere.
2. Quando tornano le risposte, salvare entrambe in `work/seo/outreach-publishers/backend/reviews/` con timestamp (`YYYY-MM-DD_opus-review.md`, `YYYY-MM-DD_kimi-review.md`).
3. Diff manuale: bug segnalati da entrambi → priorità alta. Segnalati da uno solo → verificare in codice prima di accettare.
4. Evitare di far fare la **sintesi** all'AI: la sintesi è dove si perdono le sfumature più preziose. Farla a mano, con Alessandro che legge entrambe.

## Skill del repo da considerare (opzionali, solo se servono)

- **`caveman:compress`** se una review torna troppo verbosa e va riletta più volte.
- **`simplify`** da invocare DOPO aver applicato i fix: passa sulle modifiche per controllare che non abbiano introdotto astrazioni inutili.
- **`security-review`** (già presente come slash command) per uno spot-check finale sul diff dei fix, prima del merge.
- **`graphify`** se si vuole vedere il backend come grafo di dipendenze interne. Non serve per questa review, ma è un buono strumento per rileggere l'output del modello esterno in chiave architetturale.

Nessuna di queste skill va eseguita ora: servono solo dopo aver ricevuto e letto le due review.
