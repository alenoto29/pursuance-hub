# Template Map

Mappa dei due template HTML usati come base dalla skill.

## File Canonici

- `assets/templates/intro-recensioni.html`: blocco intro dashboard + comparatore provider.
- `assets/templates/body-recensioni.html`: corpo pagina a cluster + offerte disponibili.

I file in root sono reference Octopus grezze. Per generare nuove pagine, usare sempre gli asset in `assets/templates/`. Gli output generati devono essere file separati, non modifiche distruttive ai template canonici.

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

Campi tipicamente da adattare:
- nome fornitore, logo, alt logo
- score principale e ranking
- numero commenti analizzati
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

## Body Template

Wrapper e scoping:
- CSS scoped: `.pn-body`
- blocchi Gutenberg preservati: `<!-- wp:heading -->`, `<!-- wp:html -->`
- struttura multi-block: ogni cluster e' formato da H2 Gutenberg + card HTML.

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
- sezione `Analisi`
- confronto tra segnali positivi/critici
- insight o sintesi decisionale
- sezione `Commenti`
- card commenti con badge fonte

Campi tipicamente da adattare:
- H2 e anchor
- descrizione del cluster
- conteggio commenti e metadati
- analisi, vantaggi, criticita'
- commenti esatti e fonte
- offerte e link `<ppn-deal>`
- eventuali placeholder commerciali `$IT_...$`

## Relazione Intro / Body

Ogni cluster nell'intro deve avere:
- label uguale o semanticamente equivalente all'H2 nel body
- `href="#anchor"` funzionante
- score coerente con la valutazione nel body
- ordine coerente con la pagina

Prima di consegnare, confrontare anchor intro e body con:

```bash
rg -n "href=\"#cluster-|id=\"cluster-|anchor\":\"cluster-" intro.html body.html
```

## Naming Output Consigliato

- `output/intro.html`
- `output/body.html`
- `reports/input-validation.md` per note su dati mancanti o non verificati
- `reports/source-log.md` per fonti consultate, se la generazione usa dati reali
