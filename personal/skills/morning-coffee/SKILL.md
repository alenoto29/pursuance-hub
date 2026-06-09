---
name: morning-coffee
description: "Daily briefing in 2 parti via Claude Code. Parte 1: report lavoro + architettura + SEO. Parte 2: AI & filosofia + AI & neuroscienze + scoperte AI + recap giornata. ~14 min totali. Keywords: coffee, report, buongiorno, mattina, briefing."
---

# Morning Coffee

Briefing giornaliero completo in 2 parti. Si attiva quando Alessandro chiede il briefing (da Claude Code app su telefono o desktop).

## Intent
- Obiettivo: In ~14 minuti di lettura (7 sezioni × 2 min), Alessandro ha un quadro completo su: lavoro, architettura, SEO, AI+filosofia, AI+neuroscienze, scoperte AI, e piano della giornata
- Ottimizza per: Profondità calibrata — ogni sezione deve dare insight che non troverebbe scrollando da solo
- Sacrifica: Brevità estrema — qui si legge con calma, non si skimma
- Successo: Alessandro finisce il caffè sapendo cosa fare E avendo imparato qualcosa di sostanzioso in ogni area
- Fallimento: Sezioni superficiali con titoli riciclati da Google News, oppure muro di testo senza struttura

## Gotchas
Da popolare dopo 3-5 usi reali.

- **Rischio newsletter**: il report diventa formulaico e prevedibile dopo 1 settimana → variare struttura, tono, focus per ogni sezione
- **Fonti vecchie**: articolo di 3 settimane fa spacciato per "update del momento" → verificare SEMPRE la data di pubblicazione, includere solo contenuti degli ultimi 3-7 giorni
- **Superficialità da volume**: 7 sezioni tentano di riempire tutto → meglio 1 insight profondo per sezione che 5 bullet generici
- **Sezioni scollegate**: ogni sezione vive isolata → cercare connessioni cross-sezione (es. paper neuroscienza che impatta come strutturare le skill)
- **Report lavoro ovvio**: dirgli cose che sa già → focus su pattern emergenti, connessioni tra progetti, cose dimenticate
- **Fonti non autorevoli**: blog random su AI/filosofia → privilegiare paper, istituzioni, autori riconosciuti (vedi lista fonti per sezione)
- **Wall of text**: 2100+ parole in un output solo → spezzare in 2 parti separate

## Runtime Rules
1. **Context scan obbligatorio**: `git log --oneline -30` + file modificati di recente per il report lavoro
2. **2 minuti per sezione**: ~300-400 parole per sezione. Non sforare, non tagliare sotto le 250
3. **Fonti con data**: ogni news/paper/articolo citato deve avere la data di pubblicazione tra parentesi. Se non trovi la data, non includerlo
4. **Delivery in 2 parti**: output diretto in Claude Code. Parte 1 (sezioni 1-2-3), poi chiedere "continuo?" e Parte 2 (sezioni 4-5-6-7)
5. **Ricerca parallela**: lanciare le WebSearch per le sezioni 3-6 in parallelo per velocità
   - **Hacker News** (`news.ycombinator.com/newest`) come fonte trasversale: controllare sempre per segnali rilevanti su architettura, AI, e trend tech
6. **Tono**: collega informato che ti fa il punto, non newsletter. Diretto, con opinione quando serve
7. **Se un topic è secco**: meglio 1 insight profondo con analisi che riempire con filler. Se davvero non c'è niente, dirlo in 1 riga e espandere un'altra sezione
8. **Link alle fonti**: includere URL quando possibile, specialmente per paper e articoli

## Input
Richiesta diretta di Alessandro in Claude Code (app telefono o desktop). Trigger: "coffee", "briefing", "buongiorno", o invocazione diretta della skill.

## Workflow

### 1. Context Scan (per Sezione 1 e 7)
- `git log --oneline -30` — attività recente
- Glob file modificati nelle ultime 48-72h nei progetti attivi
- Check `.tmp/` dei progetti attivi per lavori in corso
- Leggere memory files per contesto persistente
- Leggere SPEC.md/CLAUDE.md dei progetti con attività recente
- Identificare: pattern emergenti, idee implementate di recente, next step logici

### 2. Sub-Skill Parallele (per Sezioni 2-6)
Ogni sezione informativa ha una sub-skill dedicata con query, fonti, e filtri propri.
Eseguire le 5 sub-skill in parallelo:

| Sezione | Sub-skill | Path |
|---|---|---|
| 2. Architettura | `arch-digest` | `morning-coffee/arch-digest/SKILL.md` |
| 3. SEO | `seo-digest` | `morning-coffee/seo-digest/SKILL.md` |
| 4. AI & Filosofia | `ai-philosophy` | `morning-coffee/ai-philosophy/SKILL.md` |
| 5. AI & Neuroscienze | `ai-neuroscience` | `morning-coffee/ai-neuroscience/SKILL.md` |
| 6. Scoperte AI | `ai-breakthroughs` | `morning-coffee/ai-breakthroughs/SKILL.md` |
| 8. Rassegna stampa energia IT | `energy-press` | `morning-coffee/energy-press/SKILL.md` |
| 9. Whale Press (energia IT 48h) | `whale-press` | `morning-coffee/whale-press/SKILL.md` |

Ogni sub-skill produce ~350 parole con fonti verificate. L'orchestratore (questa skill) assembla gli output. Lanciare tutte le sub-skill come subagent paralleli (Task tool) per velocità.

### 3. Composizione Sezioni Locali

**Sezione 1 — 📊 Report Lavoro** (~350 parole) — composta direttamente dall'orchestratore
- Cosa è stato fatto negli ultimi 2-3 giorni (basato su git log reale)
- Idee implementate di recente: cosa funziona, cosa va raffinato
- Pattern emergenti nel lavoro (connessioni cross-progetto)
- Prossimi step concreti per oggi/questa settimana

**Sezioni 2-6** — output dalle rispettive sub-skill (vedi tabella sopra)

**Sezione 7 — ✅ Recap Giornata** (~200 parole) — composta dall'orchestratore dopo aver ricevuto tutti gli output
- Lista prioritizzata di cosa fare oggi (basata su report lavoro + context)
- Esercizio piano studi del giorno (se attivo)
- 1 azione collegata a qualcosa letto nelle sezioni precedenti
- Chiusura motivazionale breve (1 riga, non cringe)

### 4. Delivery in 2 Parti
Output diretto in Claude Code (no Telegram). Spezzare in 2 parti per leggibilità su telefono:

**Parte 1**: Sezione 1 (Report) + Sezione 2 (Architettura) + Sezione 3 (SEO)
→ Dopo Parte 1, chiedere: "Continuo con la Parte 2?"

**Parte 2**: Sezione 4 (AI & Filosofia) + Sezione 5 (AI & Neuroscienze) + Sezione 6 (Scoperte AI) + Sezione 7 (Recap)

## Modalità HTML headless (automazione `jarvis`)

Attivata quando la skill è invocata da `jarvis/coffee` (headless `claude -p`). Override del comportamento interattivo:

- **Single-shot**: NIENTE pausa "continuo?", NIENTE delivery in 2 parti. Genera tutto in un colpo.
- **Tutte le sezioni in un HTML**: ordine = Report lavoro → Architettura → SEO → **Rassegna stampa energia IT** (`energy-press`) → **Whale Press** (`whale-press`) → AI & Filosofia → AI & Neuroscienze → Scoperte AI → Recap giornata.
- **Sub-skill come subagent paralleli**: lanciare arch-digest, seo-digest, energy-press, whale-press, ai-philosophy, ai-neuroscience, ai-breakthroughs in parallelo (Task tool) e assemblare.
- **Context fresco**: il git log + file recenti + path ultimo night-run sono **già iniettati nel prompt** da `jarvis/coffee` (l'agente NON usa Bash). Leggere l'`output.md` del night-run con Read se serve. Memory files via Read.
- **NO Bash**: in questa modalità l'agente gira con tool whitelist (WebSearch, WebFetch, Read, Glob, Grep, Write, Task). Niente Bash per sicurezza unattended.
- **Output = 1 file HTML self-contained** scritto nel path passato nel prompt (es. `jarvis/rassegna/<data>.html`). CSS inline, nessuna risorsa esterna, apribile via `file://`.
- **Tema**: dark, coerente con `jarvis/dashboard/dashboard.html` (vedi palette sotto). Ogni sezione = card con titolo emoji, fonti come link con data.

### Struttura HTML richiesta
```html
<!DOCTYPE html><html lang="it"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rassegna · <data></title>
<style>
 :root{--bg:#0b0e14;--panel:#141925;--line:#26304a;--txt:#e6ecf5;--dim:#8a96ad;--accent:#4da3ff}
 *{box-sizing:border-box}
 body{margin:0;background:var(--bg);color:var(--txt);font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;max-width:820px;margin:0 auto;padding:32px 24px}
 h1{font-size:24px}h1 b{color:var(--accent)} .meta{color:var(--dim);font-size:13px;margin-bottom:24px}
 .sec{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:20px 24px;margin-bottom:18px}
 .sec h2{font-size:16px;margin:0 0 12px;border-bottom:1px solid var(--line);padding-bottom:8px}
 .sec a{color:var(--accent);text-decoration:none} .sec li{margin-bottom:8px}
 .src{color:var(--dim);font-size:13px}
</style></head><body>
<h1>☕ <b>Rassegna</b> mattutina</h1>
<div class="meta"><data estesa> · generata da morning-coffee</div>
<!-- una .sec per sezione, nell'ordine indicato sopra -->
</body></html>
```

### Regole HTML mode
- Stesse QA Gates sotto (fonti datate, no numeri inventati, ultimi 7-14 giorni).
- Se una sub-skill non trova nulla di rilevante: 1 riga onesta nella sua card, non filler.
- Scrivere il file con Write tool nel path esatto richiesto. Confermare in 1 riga il path scritto.

## Output

### Formato Parte 1

```
Buongiorno! ☀️

📊 Report Lavoro
[contenuto strutturato, 300-400 parole]

---

🏗️ Architettura & Workflow
[contenuto strutturato, 300-400 parole]

---

🔍 SEO Updates
[contenuto strutturato, 300-400 parole]
```

### Formato Parte 2

```
🧠 AI & Filosofia
[contenuto strutturato, 300-400 parole]

---

🧬 AI & Neuroscienze
[contenuto strutturato, 300-400 parole]

---

🚀 Scoperte AI
[contenuto strutturato, 300-400 parole]

---

✅ Recap Giornata
[lista prioritizzata, 150-200 parole]
```

### Regole formato
- Sotto-struttura con bullet e bold per scannabilità
- Separare sezioni con `---` per chiarezza visuale
- Ogni fonte citata: **[Titolo]** (data) — [insight in 1 riga] + URL se disponibile
- Emoji solo come separator di sezione, non nel testo
- Markdown standard (funziona bene su Claude Code app)

## QA Gates
- [ ] Ogni sezione rispetta il range 250-400 parole (sezione 7: 150-200)
- [ ] Ogni fonte ha data di pubblicazione verificata (ultimi 7-14 giorni)
- [ ] Report lavoro basato su git log reale, non ipotesi
- [ ] Sezioni 2-6 hanno almeno 1 fonte autorevole ciascuna con URL
- [ ] Nessuna notizia riciclata dal giorno precedente (se memoria disponibile)
- [ ] Sezione Architettura collegata al workflow spec-driven di Alessandro
- [ ] Sezione SEO filtrata per rilevanza mercato italiano/energia
- [ ] Recap giornata con azioni concrete e prioritizzate
- [ ] Delivery in 2 parti con pausa tra le due
- [ ] Tono: collega informato, non newsletter aziendale
