# split-audit — page-checker a 2 stadi

Audit pagina papernest.it diviso per costo: i 4 pillar **text-only** girano su modelli **Ollama** (cheap, paralleli, ciechi sul web); il **fact-check** gira su **Opus/Sonnet** in sessione Claude Code (con WebFetch/WebSearch). Handoff via `claims.json`.

## Perché split

| Pillar | Serve web? | Chi |
|---|---|---|
| Italiano, AI/Spam heading, Internal linking, Mobile UX | no | **Stage A — Ollama** |
| Fact-check (telefoni, prezzi, norme, IVR, date) | **sì** | **Stage B — Opus/Sonnet** |

Opus non rilegge i 99K di pagina+references: riceve solo `claims.json` (~30 claim) e li verifica. Paga solo la parte cara.

## Pipeline

```
HTML (repo) ──> [extract_page.py] ──> estratto
                       │
        Stage A: run_stage_a.py --model <ollama>   (4 pillar + estrazione claim)
                       │
        ┌──────────────┴───────────────┐
   findings_A.md                   claims.json
        │                               │
        │              Stage B (Claude Code, in sessione):
        │              leggi claims.json → fact-check via WebSearch/WebFetch
        │                               │
        │                        findings_B.md   (lo scrivi a mano nella sessione)
        └──────────────┬───────────────┘
                 merge.py  ──>  report.md   (conteggi ricalcolati)
```

## Uso

**Stage A** (uno o più modelli, in parallelo):
```bash
cd page-checker/split-audit
python3 run_stage_a.py \
  --model glm-5.1:cloud \
  --html ../scratch/<pagina>.html \
  --url  "https://www.papernest.it/.../" \
  --outdir out --refs all
# → out/<model-slug>/findings_A.md + claims.json + raw.md + meta.json
```
`--refs all` = tutte le references in prompt (~99K token); `min` = solo le 3 essenziali (più veloce).
Usa l'**API HTTP di ollama** (`localhost:11434`) → testo pulito, niente artefatti TTY.

**Stage B** (in sessione Claude Code, model = Opus o Sonnet via `/model`):
1. Leggi `out/<model-slug>/claims.json`.
2. Per ogni claim: WebSearch/WebFetch su fonte primaria (sito fornitore, e-distribuzione, ARERA…).
3. Classifica `confirmed / approx / unconfirmed / wrong / obsolete`.
4. Scrivi i finding negativi in `out/<model-slug>/findings_B.md`, template:
   `**[CRITICO|MEDIO|BASSO]** Titolo — fact-check — sezione — evidenza+fonte — fix.`
   (le conferme NON sono finding: mettile come nota + lista Fonti in fondo)

**Merge**:
```bash
python3 merge.py --dir out/<model-slug> --url "https://..." --date 2026-06-09
# → out/<model-slug>/report.md
```

## Contratto claims.json

Array di oggetti emessi dallo Stage A:
```json
{"tipo":"telefono|email|pec|orario|prezzo|norma|ivr|indirizzo|data|comparativo|dato_aziendale",
 "valore":"il dato esatto come in pagina",
 "sezione":"H2 di appartenenza",
 "contesto":"frase breve attorno al claim"}
```
Se il modello non emette JSON valido → salvato `claims.raw.txt` + WARN (lo Stage B lo legge comunque).

## File

- `extract_page.py` — estrattore HTML→JSON (testo/heading/link/tabelle, esclude CTA/nav/footer)
- `run_stage_a.py` — Stage A: extract + prompt + ollama API + split findings/claims
- `merge.py` — unisce findings_A + findings_B, ricalcola conteggi e verdetto
- `out/<model-slug>/` — output per modello (gitignorato come scratch, non committare i run)
