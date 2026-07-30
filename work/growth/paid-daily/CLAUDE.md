# CLAUDE.md — paid-daily

Istruzioni locali per `work/growth/paid-daily/`. Restano valide anche le regole di
`../CLAUDE.md` e del `CLAUDE.md` root.

## Cos'è il progetto

Dashboard giornaliera standalone per Paid EDL Francia. La pipeline genera un unico
HTML interattivo, senza backend e senza asset esterni. La versione condivisibile è
pubblicata su Cloudflare Pages e protetta con Cloudflare Access + One-time PIN.

Leggere anche `README.md` e `references/input-contracts.md` prima di modificare
codice o dati.

## Dove si modifica cosa

- `paid_daily.py`, funzione `build_dashboard()` → HTML statico, struttura e CSS.
- `dashboard.js` → grafici, filtri, aggregazioni e interazioni; viene inlinato
  nell'HTML durante il render.
- Sorgenti dichiarate in `.tmp/manifest.local.json` → dati mostrati.
- `outputs/dashboard.html` → output generato: non è una sorgente e non va
  modificato direttamente.
- `.tmp/cloudflare-upload/index.html` → copia throwaway preparata per il deploy:
  non committare e non trattare come sorgente.

## Trigger operativo: `manda live`

Quando Alessandro dice `manda live` dopo modifiche alla dashboard o ai dati, la
frase autorizza il deploy in produzione sul progetto Cloudflare Pages esistente
`paid-daily-edl-fr`. Non creare un nuovo progetto, non cambiare dominio e non
ricreare o modificare le policy Access se non viene richiesto esplicitamente.

Successo significa:

1. test locali verdi;
2. pipeline rigenerata dal manifest locale;
3. badge data aggiornato senza cambiare i dati;
4. deploy completato sul progetto esistente;
5. dominio principale e URL tecnico entrambi protetti da Cloudflare Access;
6. nessun file `.tmp/`, output o artefatto locale aggiunto a Git.

### 1. Pre-flight

Dalla directory `work/growth/paid-daily/`:

```bash
git status --short
test -f .tmp/manifest.local.json
```

Preservare qualunque modifica o file untracked non legato al task. Se il manifest
locale manca, fermarsi: contiene path locali agli export e non va ricostruito
inventando sorgenti.

### 2. Test e rigenerazione

```bash
python3 -m pytest tests/
python3 run_all.py --config .tmp/manifest.local.json
```

La pipeline deve completare tutti gli stage e produrre
`outputs/dashboard.html`. Non aggirare `privacy_scan()`: gli output devono restare
aggregate-only.

### 3. Preparazione upload e badge

Ricreare la cartella di staging e copiare l'output appena generato:

```bash
mkdir -p .tmp/cloudflare-upload
cp outputs/dashboard.html .tmp/cloudflare-upload/index.html
```

Il badge è, per ora, una personalizzazione solo della copia di upload. Leggere
`run_date` e `date_end` da `.tmp/manifest.local.json` e applicare con
`apply_patch` a `.tmp/cloudflare-upload/index.html` esclusivamente queste tre
variazioni:

1. aggiungere la classe CSS `.updated`, se assente:

   ```css
   .updated{display:inline-block;margin:2px 0 10px;padding:5px 10px;border:1px solid var(--line);
     border-radius:999px;background:var(--surface);color:var(--ink);font-size:12px;font-weight:600}
   ```

2. subito dopo l'`<h1>`, aggiungere:

   ```html
   <p class='updated'>Last updated: D Month YYYY · Data through: D Month YYYY</p>
   ```

   `Last updated` deriva da `run_date`; `Data through` deriva da `date_end`.
   Usare mese inglese per coerenza con la dashboard.

3. nella lede rimuovere solo il frammento ridondante `Run YYYY-MM-DD · `.

Non modificare payload JSON, runtime JavaScript, metriche o testi ulteriori nella
copia di staging. Controllare il diff rispetto all'output generato:

```bash
diff -u outputs/dashboard.html .tmp/cloudflare-upload/index.html
```

Il diff deve contenere soltanto le tre variazioni sopra. Se il badge verrà
integrato in futuro in `build_dashboard()`, eliminare questo patching throwaway e
aggiornare contestualmente questo runbook.

### 4. Deploy

```bash
npx --yes wrangler@latest pages deploy .tmp/cloudflare-upload \
  --project-name paid-daily-edl-fr \
  --branch main
```

URL stabile da condividere:

`https://paid-daily-edl-fr.pages.dev/`

Wrangler restituisce anche un URL tecnico del deployment. Conservarlo per il gate
di sicurezza dello step successivo, ma condividere normalmente solo l'URL stabile.

### 5. Gate Cloudflare Access obbligatorio

Verificare senza seguire redirect:

```bash
curl -sSI --max-time 15 https://paid-daily-edl-fr.pages.dev/
curl -sSI --max-time 15 https://<deployment-id>.paid-daily-edl-fr.pages.dev/
```

Entrambi devono rispondere `HTTP 302` con `Location` verso
`cloudflareaccess.com`. Un `HTTP 200` su uno dei due URL è un blocco: non
dichiarare il link condivisibile e non invitare utenti ad aprirlo.

Verificare anche che la login page esponga OTP:

```bash
curl -sSL --max-time 20 https://paid-daily-edl-fr.pages.dev/ |
  rg -i "Send login code"
```

Se sono cambiate policy, identity provider o allowlist, richiedere inoltre uno
smoke test nel browser con un'email autorizzata: ricezione OTP e dashboard
visibile.

## Configurazione Cloudflare da preservare

- Pages project: `paid-daily-edl-fr`
- Production branch: `main`
- Applicazioni Access:
  - `paid-daily-edl-fr.pages.dev`
  - `*.paid-daily-edl-fr.pages.dev`
- Policy riutilizzabile: `Paid Daily viewers`
- Identity provider: One-time PIN
- Le policy legacy `Allow Members - Cloudflare Pages` sono state rimosse.
- L'allowlist vive in Cloudflare ed è la fonte autorevole: non duplicare email
  personali in questo file.

Le impostazioni Access persistono tra i deploy. Un normale `manda live` non
richiede click nella dashboard Cloudflare.

## Gotchas

- Non caricare direttamente il file sul Desktop: la fonte è la pipeline locale.
- Non editare `outputs/dashboard.html`: verrà sovrascritto al run successivo.
- Un nuovo `cp` cancella il badge throwaway precedente: riapplicarlo sempre prima
  del deploy finché non viene portato nel generatore.
- `.tmp/`, `outputs/`, `.wrangler/` ed export sorgente sono locali/gitignored:
  non committarli.
- Non modificare o aggiungere a Git screenshot e altri file untracked preesistenti.
- Il dominio principale protetto non basta: anche ogni URL hash deve restituire
  `302` verso Access.
