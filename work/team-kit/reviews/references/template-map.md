# Template Map

Mappa dei due template HTML usati come base dalla skill.

## File Canonici

- `assets/templates/intro-recensioni.html`: blocco intro dashboard + comparatore provider.
- `assets/templates/body-recensioni.html`: corpo pagina a cluster + offerte disponibili.

Eventuali vecchie copie in `archive/legacy-templates/` sono solo reference storiche. Per generare nuove pagine, usare sempre gli asset in `assets/templates/`. Gli output generati devono essere file separati, non modifiche distruttive ai template canonici.

## Intro Template

Wrapper e scoping:
- root: `.ppn-octopus-reviews[data-por-root]`
- CSS inline scoped nel blocco
- JSON dati: `<script type="application/json" id="por-data">`
- JS controller inline subito dopo il JSON

Sezioni principali:
- header/testo introduttivo
- hero score desktop
- hero score mobile
- lista cluster con anchor verso il body
- metodologia in `<details>`
- provider selector
- comparatore categorie e barre
- CTA classifica fornitori subito dopo il comparatore: `.pn-ranking-jump`

Campi tipicamente da adattare:
- nome fornitore, logo, alt logo
- score principale e ranking
- numero commenti dichiarato in pagina, separato dal numero commenti validi usato per scoring
- cluster label, score, impatto e anchor
- provider competitor nel markup selector
- oggetto `providers` nel JSON `#por-data`
- categorie confronto e valori per provider
- copy metodologia se cambia il metodo dati

Attenzioni:
- I provider presenti come button devono esistere in `providers`.
- Le categorie usate dal JS devono esistere per ogni provider.
- I duplicati del carousel hanno `data-duplicate`, `aria-hidden="true"` e `tabindex="-1"`: mantenerli se si conserva l'auto-scroll.
- Gli anchor dei cluster devono combaciare con gli H2 del body.
- La CTA `.pn-ranking-jump` resta subito dopo il comparatore, punta a `https://www.papernest.it/luce-gas/compara/classifica-recensioni-fornitori/` e su mobile mostra solo il bottone.

## Body Template

Wrapper e scoping:
- CSS scoped: `.pn-body`
- blocchi Gutenberg preservati: `<!-- wp:heading -->`, `<!-- wp:html -->`
- struttura multi-block: ogni cluster è formato da H2 Gutenberg + card HTML.

Cluster attuali:

| Anchor | H2 | Tema |
|---|---|---|
| `cluster-tariffe-risparmio` | Tariffe e risparmio | prezzo, risparmio, offerte |
| `cluster-assistenza-cambio-tariffa` | Assistenza e cambio tariffa | supporto, cambio piano |
| `cluster-app-bolletta-digitale` | App, bolletta e digitale | area clienti, app, bolletta |
| `cluster-attivazione-cambio-fornitore` | Attivazione e cambio fornitore | switch, onboarding |
| `cluster-trasparenza-brand-reputazione` | Reputazione e trasparenza | fiducia, comunicazione, brand |
| `offerte-octopus-energy` | Le offerte Octopus Energy disponibili | blocco offerte |

Struttura cluster ricorrente:
- intro/descrizione del tema
- meta con conteggio o base commenti
- box voto categoria nel blocco H2: card compatta a destra del testo su desktop, primo elemento su mobile, cliccabile verso `#recensioni-intro`; indicatore circolare bucato su desktop e barra lunga su mobile
- analisi e tabella punti di forza / da valutare integrate nel blocco H2
- confronto tra segnali positivi/critici
- sezione `Commenti`
- card commenti con badge fonte

Campi tipicamente da adattare:
- H2 e anchor
- descrizione del cluster
- conteggio commenti e metadati
- analisi, vantaggi, criticità
- commenti esatti e fonte
- classe fonte corretta: `reddit`, `youtube`, `x`, `facebook`, `other`
- offerte in card HTML desktop/mobile: `.desktop-card` e `.mobile-card`, con eventuale variante partner
- eventuali placeholder commerciali `$IT_...$`

## Relazione Intro / Body

Ogni cluster nell'intro deve avere:
- label uguale o semanticamente equivalente all'H2 nel body
- `href="#anchor"` funzionante
- score coerente con la valutazione nel body
- ordine coerente con la pagina

Prima di consegnare, confrontare anchor intro e body con:

```bash
rg -n "href=\"#cluster-|id=\"cluster-|anchor\":\"cluster-" output/{fornitore}/intro-{fornitore}.html output/{fornitore}/body-{fornitore}.html
```

## Naming Output Consigliato

- `output/{fornitore}/intro-{fornitore}.html`
- `output/{fornitore}/body-{fornitore}.html`
- `runs/{fornitore}/page/intro-{fornitore}.html`
- `runs/{fornitore}/page/body-{fornitore}.html`
- `runs/{fornitore}/page/screenshots/`
- `reports/input-validation.md` per note su dati mancanti o non verificati
- `reports/source-log.md` per fonti consultate, se la generazione usa dati reali

Regola: ogni output HTML deve stare nella cartella del fornitore e avere il nome del fornitore nel filename. `runs/{fornitore}/page/` è lo storico stabile del provider.
