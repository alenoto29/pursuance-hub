## Piano di discovery — Topic: "nucleare e bollette elettriche in Italia"

> Obiettivo: trovare **nuovi** giornalisti italiani a cui pitchare un report data-driven Papernest. Piano, non contatti.

### 1. Workflow distinction (cosa attivare)

- Questo è **journalist discovery** (PR engine / `skills/journalist-finder/`), NON `outreach-planner`. `outreach-planner` lavora sui contatti **già noti** nel DB dashboard; qui partiamo senza contatti e li **scopriamo** per il topic.
- Output atteso: CSV locked di candidati (~25) scoperti + scoring deterministico, che poi alimenta `skills/report-outreach/` per l'invio.
- Non mescolare le due fasi: discovery prima, outreach dopo.

### 2. Logica target-over-DR

- Definire prima il **target** (chi è rilevante per "nucleare e bollette elettriche in Italia"), non la DR del sito.
- Target = giornalisti con beat energia / politica industriale / consumi-utente che hanno trattato recentemente: nucleare in Italia, impatto del nucleare sulle bollette/tariffe elettriche, transizione energetica e costi in bolletta, PUN/PSV e dinamiche mercato.
- DR è solo **tie-breaker** a parità di rilevanza, mai criterio primario di selezione. Un giornalista rilevante su testata media con articoli sul tema batte un giornalista a caso su testata ad alta DR.

### 3. Evidence richiesta per ogni candidato (niente invent)

Per validare un giornalista servono, tutti:
- **Articolo recente** (ultimi ~12 mesi) attinente al topic, con URL verificabile.
- **Author page** / profilo redazionale con bio e beat.
- **Beat** dichiarato o desumibile (energia, clima, economia, consumi).
- **Topic relevance** esplicita: l'articolo deve collegare nucleare ↔ bollette elettriche / mercato elettrico italiano (non solo "energia" generica).
- **Recency**: preferire copertura continua, non un singolo pezzo isolato.

Candidati senza uno di questi elementi → non inclusi (o inclusi come bassa priorità con nota).

### 4. Email tier rules (A/B/C)

Tiering basato su rilevanza + autorevolezza del target sul topic, non su DR nuda:
- **Tier A** — giornalisti con beat energia/economia che hanno scritto specificamente su nucleare e bollette/mercato elettrico italiano su testata top-tier (es. testate nazionali mainstream o specializzate energia). Pitch personalizzato, report completo.
- **Tier B** — giornalisti con beat adiacente (clima/transizione/consumi) con copertura topic parziale, o testata regionale/specializzata rilevante. Pitch adattato all'angolo.
- **Tier C** — giornalisti con un solo pezzo attinente, beat non centrato ma potenziale. Follow-up leggero, non pitch immediato.

Nessun tier = nessun invio. Tier determinato **dopo** discovery + scoring, mai a priori.

### 5. Email — disciplina

- Nessun nome, email o testata inventati. Gli indirizzi vengono da Hunter.io (domain-search-first, mai inventare email non verificate) + DB dashboard per i già noti.
- Email tier A/B/C col `R`, mai template generico uguale per tutti.

### 6. Step operativi (feed journalist-finder workflow)

1. **Scope topic** — definire query/keyword set IT: "nucleare bollette elettriche Italia", "nucleare costo energia", "rientro nucleare bolletta", "mercato elettrico italiano nucleare". Congelare angolo del report (costi estate famiglie / impatto nucleare su tariffe) prima della discovery.
2. **Discovery** — `skills/journalist-finder/`: per ogni angolo, harvest articoli recenti IT sul topic → estrarre autori → deduplica.
3. **Enrichment** — per ogni autore: recupera author page, beat, testata, DR testata (Ahrefs free, tie-breaker), email via Hunter.io domain-search-first.
4. **Scoring deterministico 0–100** — usa lo scoring unificato di `report-outreach`/`journalist-finder`: rilevanza topic + recency + beat + autorevolezza (DR solo tie-breaker). Niente LLM nel punteggio.
5. **Tiering A/B/C** dal punteggio + regole sopra.
6. **Output** — CSV locked ~25 candidati con: nome, testata, email (verificata), DR, tier, why_picked (riferimento all'articolo attinente), score.
7. **Writeback** — caricare candidati nel DB dashboard e marcarli `not sent` (l'invio avviene nello stage `report-outreach` successivo, separato).
8. **QA gate** — coverage: ogni candidato ha articolo + email verificata + why_picked; nessun campo inventato. Se coverage < soglia, re-run discovery.

### Confine esplicito
Nessun contatto, email, nome o testata viene generato in questo piano. La discovery produce candidati verificabili; l'invio è uno stage successivo.