# Operating System — digital acquisition cluster

> Single source of truth per il sistema operativo dal **9 maggio 2026**, dopo discovery 40% utile + autonomia totale + collega affiancato. Privato (mie note + Claude). NON condividere col collega in questa forma.

Aggiornato: **2026-05-09**

---

## Scopo

Mantenere ownership operativa del cluster digital acquisition con:
- Decisioni tracciate (paper trail in vault)
- Metric chiare (target trimestrali, non vanity)
- Workflow notturno (Ollama+Deepseek per data gathering)
- Brief mattutino strutturato (input al caffè)
- Cluster status visibile in 1 sguardo

Niente burocrazia. Se un campo non aggiorno per 2 settimane, va eliminato.

---

## Ruoli (privato)

| Chi | Decide | Esegue | Non tocca |
|---|---|---|---|
| **Io (Alessandro)** | Cosa va fatto, su quali fornitori, in che ordine, perché. Spec analitica per pagina. Target metric. Paper trail decisioni | Analisi profonda 1 fornitore/settimana → spec eseguibile | Esecuzione massiva pagine (passo a collega) |
| **Collega (pari livello)** | Come implementa la pagina (HTML/CSS, struttura interna). Suggerimenti su grafica/UX | Build pagine da spec mia. Commit. Test. | Cosa va fatto. Priorità cluster. Decisioni strategiche |
| **Manager** | Direzione strategica alta. Budget. Approvazione cambi grossi | Review continua "attaccati al tavolo" | Microgestione esecutiva (fa "fai come cazzo ti pare") |

**Frizione attesa**: collega potrebbe voler decidere "cosa" oltre "come". Gestione: rimando spec scritta, niente decisioni verbali ambigue.

---

## Metric (Q2 2026 — fine giugno target)

Triple metric, mai una sola. C-to-PP da solo è miope.

| Metric | Cosa misura | Baseline | Target fine giugno |
|---|---|---|---|
| **Click qualificati** | Volume traffico SEO con intent (esclusi brand+navigational) | TODO | +30% vs aprile |
| **C-to-PP** | Click → prospect (form submit / chiamata) | TODO | 2x su almeno 2 cluster |
| **Prospect → Customer** | Quality lead (chiedere a sales) | TODO | Mantenere ≥ baseline |

**Pages shipped**: target 50+ pagine pubblicate entro fine giugno.

**Aggiornare baseline** entro lunedì 11 maggio (chiedere a sales/marketing operations i numeri attuali).

---

## Cluster status

Ogni cluster = 1 fornitore. Analisi 360° per fornitore prima di muovere su pagine.

| Cluster | Status | Owner analisi | Note |
|---|---|---|---|
| **A2A** | Pilot 16/16 PASS (sibling Phase D done) | Io | Roll-out next, decidere se replicare pattern A2A o re-analizzare |
| **Eni** | Next per fornitori-vert | Io | Da iniziare analisi profonda |
| **Sorgenia** | Pages READY 16/16 | Io | Misurare C-to-PP post-pubblicazione |
| **Edison** | Pages READY 16/16 | Io | Misurare C-to-PP post-pubblicazione |
| **Enel** | Pages READY 16/16 | Io | Misurare C-to-PP post-pubblicazione |
| **Altri fornitori** | TBD | — | Mappare lista completa, prioritizzare per traffico SEO esistente |

**Regola anti-mono-fornitore**: rotazione settimanale tra fornitori per analisi. Mai > 2 settimane su singolo fornitore.

---

## Ritual

| Cadenza | Cosa | Output |
|---|---|---|
| **Notte (3-4h)** | Ollama+Deepseek V4 Flash gira data gathering (SERP, news, ricerche, raccolta info per cluster del giorno) | File `work/seo/operating-system/night-runs/<date>/output.md` |
| **Mattina pre-caffè** | Apro Claude Code, punto a `night-runs/<date>/output.md`, Claude fa brief in italiano | Brief breve + 1 azione prioritaria del giorno |
| **Fine giornata** | 5 min: cosa shippato + cosa bloccato + decisioni da tracciare | Append a vault se decisione importante |
| **Venerdì 30 min** | Retrospective settimanale — cosa funziona / cosa no / cambi sistema | Aggiornamento di questo file se serve |
| **Mensile (ultimo venerdì)** | Review metric vs target Q2 | Decidere se cluster shift |

---

## Workflow notturno (Ollama + Deepseek V4 Flash)

**Setup**: Ollama locale, modello `deepseek-v4-flash` (verificare nome esatto dopo `ollama pull`). Niente API key, niente cost monitoring.

**Cartella convenzionale**:
```
work/seo/operating-system/night-runs/
  YYYY-MM-DD/
    config.md          ← cosa ho chiesto stanotte
    output.md          ← risultato deepseek
    raw/               ← dati grezzi (HTML, JSON scrape)
```

**Tipi di task notturni AMMESSI** (data gathering only):
- Raccolta SERP top 10 per keyword cluster
- Scrape news/aggiornamenti fornitore (ARERA, sito ufficiale, comunicati)
- Estrazione dati comparativi competitor
- Ricerca web su topic/entity per cluster
- Aggregazione metric pubbliche (Trustpilot, Google Business, etc.)

**Tipi di task NON AMMESSI** (escalation = disastro):
- Modifiche pagine in autonomia
- Commit su branch produzione
- Decisioni di scope/priorità
- Editing di skill o file di sistema

**Branch policy**: se task notturno produce file, vanno in `night-runs/<date>/`, mai altri path. Mai commit automatico fuori da quella cartella.

**Quality check mattutino**: io leggo output prima di trattarlo come input. Se output incompleto/errato, scarto. Niente pipeline automatica downstream.

---

## Paper trail (vault)

**Decisione importante** = decisione che se sbagli costa > 1 giornata di lavoro.

Naming: `vault/YYYY-MM-DD_decision-<slug>.md`

Template fisso:
```markdown
# <Titolo decisione>

Data: YYYY-MM-DD
Cluster: <fornitore | sistema | trasversale>
Owner: io

## Contesto
<1-3 righe: situazione, vincolo, trigger>

## Alternative considerate
- A: ...
- B: ...
- C: ...

## Scelta + perché
<scelta> perché <motivo>

## Ipotesi (testabili)
- Se X allora Y entro Z

## Check-back date
<YYYY-MM-DD: quando rivalutare>

## Esito (compilare alla check-back)
<da popolare>
```

**Grep-abile**: `grep -l "Cluster: A2A" vault/*decision*.md`.

---

## Dashboard

Vive in **`jarvis/`** (root hub, non più qui dentro — spostata 2026-06-07). View locale, non source of truth (source = questo file + vault). Legge cluster/metric da QUESTO file + night-runs da `night-runs/`.

```
jarvis/
  jarvis                       ← script avvio giornata (dashboard + tab + radio + terminale + rassegna bg)
  radio                        ← script: apre solo la radio
  coffee                       ← rassegna mattutina HTML via skill morning-coffee (headless, 1×/g cached)
  startup.json                 ← config: browser, tabs, radio, terminal, apps
  rassegna/                    ← <data>.html generati (gitignored, freschi ogni giorno)
  dashboard/
    build_dashboard_data.py    ← aggregatore → dashboard-data.{json,js} (gitignored, rigenerati)
    dashboard.html             ← UI navigabile (carica .js via <script>, no server/CORS)
    todo.md                    ← todo locale editabile (checkbox - [ ] / - [x])
```

**Rassegna mattutina** (`jarvis/coffee`): `jarvis` la lancia in background → si apre da sola quando pronta. Invoca la skill `morning-coffee` headless (`claude -p`, modello sonnet) con **tool whitelist (no Bash, no bypass)** per sicurezza unattended; il context git è pre-iniettato dallo script. Cached 1×/giorno (se `rassegna/<oggi>.html` esiste → apre quella). Forza rigenerazione: `./jarvis/coffee --force`. Contenuto = 7 sezioni morning-coffee + sezione `energy-press` (rassegna stampa energia IT).

Navigabile, 4 view: **Overview** (SEO 28g + cluster + metric + todo + git) · **SEO** (trend media giornaliera 7d/28d/3mo/16mo + drill-down per periodo×dimensione queries/pages/devices con filtro, top 50) · **Progetti** (WIP scan `work/seo/*/CLAUDE.md` − inattivi, ordinati per git touch) · **Sistema** (git, night-run, decisioni check-back < oggi+7, warnings). Fonte SEO = `work/seo/seo-dashboard/data/gsc/`. Trend = clic/giorno normalizzato (finestre GSC di durata diversa, non time-series — no date dim nell'export).

**Avvio**: `jarvis/jarvis` rigenera i dati e apre dashboard + tab Chrome + radio + terminale (+ app). `jarvis/radio` apre solo la radio. `jarvis/coffee` la rassegna. Config in `jarvis/startup.json`.

**Slash command** `/jarvis` `/radio` `/coffee` in chat Claude Code: registrati via symlink da `personal/skills/{jarvis,radio,coffee}` a `~/.claude/skills/` (machine-specific, `.claude/` è gitignored). Su un nuovo laptop eseguire 1 volta `jarvis/install-commands.sh` e riavviare la sessione. Gli script in `jarvis/` sincronizzano via git; solo i symlink vanno rifatti per macchina.

---

## TODO setup (entro lunedì 11 maggio)

- [ ] Install Ollama + pull modello deepseek (verificare nome esatto)
- [ ] Test 1 night-run su 1 cluster (es: SERP gathering Eni)
- [ ] Compilare baseline metric (chiedere a sales/marketing ops)
- [ ] Mappare lista completa fornitori cluster
- [ ] Estendere skill `morning-coffee` con sezione "night-run brief" + "cluster digest"
- [ ] Scrivere prima decisione vault: scelta cluster sequence (A2A → Eni → ?)
- [ ] Definire 1 task notturno concreto per martedì notte

---

## Anti-pattern noti (non ricadere)

- **Documentazione preventiva**: scrivere doc per processi non ancora girati. Se non gira, doc inutile.
- **Mono-fornitore prolungato**: > 2 settimane su singolo cluster = altri scoperti
- **Vanity metric**: ottimizzare C-to-PP senza guardare quality di prospect → sales arrabbiati
- **Autonomia agent su pagine**: mai. Solo data gathering
- **Decisioni verbali col collega**: passa sempre via spec scritta
- **Skill bloat**: aggiungere skill nuove invece di estendere esistenti (morning-coffee, secretary, problem-solver)
