# serp-landscape

Analisi competitiva **keyword-first** di un verticale. Dato un keyword-set con i
volumi Ahrefs, mappa **chi presidia il mercato** — non dove stiamo noi — e produce
la lista di URL da portare in Ahrefs per leggere traffico e traffic value per pagina.

Non è `serp-ranking`. Quello insegue papernest.it nel tempo su google.it; questo è
un'istantanea di mercato, geo configurabile, **senza dominio privilegiato**
(`selectra.es` è papernest ma qui è un competitor come gli altri, per scelta di design).

## Come si lancia

```bash
cd work/seo/serp-landscape
python3 run.py --dry-run          # valida keyword + volumi, zero crediti
python3 run.py                    # raccolta SERP → data/runs/<oggi>__<set>.json
python3 analyze.py                # report + export, offline, zero crediti
python3 tests/test_analyze.py     # 28 check sulle regole di aggregazione
open report-<data>__<set>.html
```

`--set <nome>` quando i keyword-set sono più d'uno. `--snapshot <file>` per
analizzare uno snapshot che non sia il più recente.

## Il workflow, nell'ordine giusto

1. Keyword-set in `keywords/<set>.txt`, una per riga.
2. **Prima** del run: le stesse keyword in Ahrefs **Keywords Explorer**, export
   *overview* → `data/volumes/<set>__ahrefs-<YYYY-MM-DD>.csv`. Senza volumi il
   tool non parte: una classifica non pesata dà lo stesso peso a una keyword da
   7.900 ricerche e a un typo da 30.
3. `run.py` → snapshot. `analyze.py` → report + `exports/<data>__<set>/`.
4. **Dopo** il run: `exports/.../urls.txt` in Ahrefs **Site Explorer / Batch
   Analysis** per traffico e traffic value per pagina.

## Come si legge il report

- **Clic stimati/mese** = Σ CTR(posizione) × volume, in valore assoluto. È il traffico
  organico che quell'attore si porta via dal set. Stima modellata, **non un dato misurato**
  (vedi § Curva CTR): ordine di grandezza, non numero da citare.
- **Valore €/mese** = gli stessi clic × CPC. Quanto costerebbe comprare quel traffico in
  Ads. Non è il traffic value di Ahrefs, che conta anche le keyword fuori dal set.
- **traffic_share** = gli stessi clic normalizzati a 100 sul leader.
- **presence** = la stessa somma senza volume. Presidio grezzo.
- **Il delta fra le due è il punto.** presence alta + traffic_share basso = strategia
  di coda lunga (Leroy Merlin: presence 58,8 / ts 18,5). L'opposto = presidio delle teste.
- **value_share** pesa anche il CPC: nel set ES il CPC varia 4×, chi porta più
  traffico non è chi presidia il traffico che vale.
- Le metriche normalizzate lo sono a 100 **ognuna sul proprio leader**, anche nei
  segmenti: confrontare "tutte" vs "solo generiche" guarda le posizioni relative,
  non i valori assoluti. Per i confronti assoluti usa la colonna clic.
- **Clicca una riga della classifica** per aprire tutte le pagine di quel dominio: è lì che
  si vede *come* è messo. `adt.com.es` ha 8 pagine ma `/alarma-casa` da sola fa 860 dei suoi
  922 clic stimati — un attore mono-pagina, non un presidio diffuso.
- Il pannello **Filtro domini** in cima alla sezione restringe classifica e tabella URL ai
  domini spuntati, e ne copia tutti gli URL in blocco per Ahrefs.
- Nella tabella URL, **Volume** è il bacino toccato e **Clic** quanto ne raccoglie alla
  posizione attuale: la differenza è ciò che la pagina lascia sul tavolo. **Best 1 +
  mediana alta** = vittoria isolata; **Best 1 + mediana bassa** = presidio stabile.
  Ogni tabella ha la legenda completa delle colonne sotto di sé, nel report.

## Curva CTR — l'assunzione più forte del tool

Due costanti separate in `analyze.py`, tenute distinte apposta:

- **`CTR_SHAPE`** — come decadono i clic per posizione. Forma delle curve CTR organiche
  pubblicate. Non misurata su queste SERP.
- **`ORGANIC_CLICK_SHARE = 0.55`** — quale quota di ricerche finisce in un clic organico
  in top 20. La forma grezza sommerebbe 0,85, cioè assumerebbe che quasi ogni ricerca
  arrivi a un link blu. Troppo generoso qui: sul set es-alarmas People Also Ask sta sul
  96% del volume, Shopping sul 70%, i video sul 79%. Quelle feature si mangiano i clic
  prima della lista organica. 0,55 è una **scelta documentata, non una misura**.

Conseguenza pratica: la curva è identica per tutti i domini, quindi è un fattore di scala
uniforme. **Ordinamenti, quote per tipo, Δ traffic_share−presence, confronti fra URL non
dipendono dalla costante.** Cambiarla muove solo clic ed euro assoluti. Se qualcuno
contesta i numeri assoluti ha ragione a metà: contesti il livello, non le conclusioni.

Per calibrarla sul serio servirebbe un export GSC (query/posizione/clic/impressioni) di un
verticale ES commerciale comparabile. Finché non c'è, resta un'assunzione dichiarata in
testa al report.

## Modello dati

- `data/volumes/<set>__ahrefs-<data>.csv` — export Ahrefs, **UTF-16 LE tab-separated**.
- `data/runs/<data>__<set>.json` — snapshot immutabile. Per keyword: metriche Ahrefs,
  `brand_bearing`, `results` (top-20 `{pos, domain, url, title}`), `credits`, `error`
  opzionale. Posizione assoluta = `(page-1)*10 + position`. Non si edita: la storia è git.
- `exports/<data>__<set>/{urls.txt,keywords.txt}` — rigenerabili.
- `references/actor-types.json` — curato a mano: `{"dominio": {"type": ..., "group": ...}}`.
  `type` ∈ `vendor | comparator | marketplace | media | installer | other`; `group`
  opzionale, accorpa domini dello stesso proprietario (es. Verisure = securitasdirect.es
  + verisure.es). Non mappato → `unclassified`, elencato nel report per visibility.
- `report-<data>__<set>.html` — un file, nessuna risorsa esterna, apribile da `file://`.

## Costo

2 pagine × N keyword = 2N crediti Serper (~$0.0003/credito). 76 kw ≈ 152 crediti ≈ $0.05.
Niente paginazione profonda: senza un dominio da inseguire, chi sta a pagina 4 non è
un main actor. `analyze.py` non consuma nulla: itera su score e tipizzazione gratis.

## Gotchas

- **Export Ahrefs UTF-16.** Letto come UTF-8 non solleva eccezione: produce mojibake
  silenzioso. Il loader forza `encoding="utf-16"` e fallisce chiaro se il file è
  stato riconvertito. Non "sistemare" l'encoding del CSV.
- **`Traffic potential` è del Parent Keyword**, ripetuto su ogni figlia. Sommarlo per
  riga gonfia di un fattore pari alla dimensione del cluster. Va contato una volta
  per parent — c'è un test dedicato.
- **Join volumi = errore bloccante, mai warning.** Una keyword senza volume peserebbe
  0 e sparirebbe dall'aggregato sembrando pesata. Basta un accento o uno spazio doppio.
- **Traffic value di Ahrefs ≠ opportunità.** Somma il CPC di *tutte* le keyword della
  pagina, incluse quelle fuori dal nostro set. Incrociarlo sempre col numero di keyword
  *del set* che quell'URL serve — è la colonna KW della tabella URL.
- **Volumi datati.** Media 12 mesi; il verticale allarmi ha stagionalità. Scarto > 90
  giorni fra volumi e snapshot → avviso in testa al report.
- **Clipboard su `file://`.** Non è secure context: `navigator.clipboard` può mancare.
  Il report ha fallback `execCommand` e, in ultima istanza, textarea preselezionata.
  Se si tocca la copia, va riprovata da `file://`, non da localhost.
- **`fetch_page` è duplicato** da `serp-ranking/run.py`, non importato: i due progetti
  divergono su geo e profondità. Se cambia l'API Serper, vanno toccati due file.
- **Normalizzazione URL** rimuove query string. Se un sito usa `?page=` come routing
  reale, le sue pagine collassano in una: va gestito come eccezione esplicita.

## Deferred — non costruire senza chiedere

- Traffico / traffic value per URL dentro il tool (resta lettura manuale in Ahrefs).
- Confronto fra più snapshot nel tempo (il formato lo permette, il tool no).
- Clustering semantico delle keyword (si usa il Parent Keyword di Ahrefs).
- Più keyword-set nello stesso run.
- Volumi da fonti diverse da Ahrefs.

Razionale completo (decisioni + alternative scartate) → `openspec/changes/add-serp-landscape-analysis/`.
