# Componenti & token PPN (tema WordPress papernest.it)

Censiti dalla pagina Enercom numero-verde pubblicata (giu 2026), confermati da Diego.
Valgono per QUALSIASI HTML prodotto da questa skill. I `<ppn-*>` sono web component del tema:
emetterli **letterali** dentro blocchi `<!-- wp:html -->`. I token `$IT_*$` sono variabili del tema:
emetterli letterali su riga propria. **MAI inventare token o componenti non censiti qui.**

> **Palette (pagine numero-verde, da gold reali)**: accenti/CTA `#5A52FF` (main) + `#00C5AF` (teal). **Tabelle**: header `<th>` `background-color: #6C75F4; color: white`, celle `border: 1px solid #ddd` — il `#6C75F4` è il colore REALE delle tabelle (non è vietato). **Heatmap traffic-light**: `#CCFFCC` Ottimale / `#FFCCCC` Moderata / `#FFFFCC` Dubbia / `#C5C2C5` Chiuso, header `#5A52FF`. Niente lilla `#f1f0ff`/`#ceccff`, niente scala monocromatica, niente palette inventata.

## Token

| Token | Cosa fa | Posizione |
|---|---|---|
| `$IT_NRJ0_no_foto_menu_mobile$` | No foto nel menu mobile | **SEMPRE** a inizio corpo (`codice_testo.html`, prima riga) |
| `$IT_AI_disclaimer$` | Disclaimer contenuto AI | **SEMPRE** ultima riga dell'articolo (dopo il token CTA 1vs1) |
| `$IT_NRJ0_simulatore_bolletta_fullwidth$` | Embed simulatore bolletta fullwidth | Metà articolo (nelle gold: subito dopo la sezione guasti/distributore) |
| `$IT_NRJ_BOX_Orari_Apertura$` | Orari call center papernest | Solo dentro attr `compliance-text` della CTA |
| `$IT_<fornitore>_legal_Text$` | Testo legale **per fornitore** (es. `$IT_enercom_legal_Text$`) | Solo dentro attr `info-text` della CTA — sostituire `<fornitore>` |
| `$IT_CTA_Info_Hover_Text$` | Testo hover info CTA | attr `info-hover-text` |
| `$IT_CTA_Testo$` | Testo interno CTA | Contenuto di `ppn-cta-block-double` |
| `$IT_Anno_Attuale$` | Anno corrente dinamico | Nei title/testi quando serve l'anno |

## `<ppn-intro>` — wrapper intro

Sostituisce il `wp:paragraph` dell'intro. Niente `<p>` interno, `<strong>`/`<a>` ammessi.
L'H1 sulla pagina live sta nel campo titolo WP (nel file lo teniamo per riferimento).

```html
<!-- wp:html -->
<ppn-intro> Testo intro con <strong>numero verde</strong> e orari... </ppn-intro>
<!-- /wp:html -->

$IT_NRJ0_no_foto_menu_mobile$
```

## `<ppn-cta-block-double>` — CTA papernest (SEMPRE in coppia)

Due varianti che il tema mostra in base allo stato del call center: `.show-call-opened` + `.show-call-closed`.
Numero: **02 94 75 68 03**. Posizioni viste: dopo la sezione contatti + a fine articolo (dopo i correlati, prima di `$IT_AI_disclaimer$`).
Unico campo da adattare: `$IT_<fornitore>_legal_Text$`.

```html
<ppn-cta-block-double class="show-call-opened" style="--primary-color: #5a52ff; --cta-txt-color: white; --cta-hover-color: #5a52ff; --cta-bg-color: #00c5af;" type="default" picture-url="" first-cta-active-mode="call" text-title="Chiama Papernest e inizia subito a risparmiare!" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_<fornitore>_legal_Text$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-text="02 94 75 68 03" first-cta-href="tel:0294756803" first-cta-icon="phone" first-cta-color="custom" first-cta-custom-color="#00c5af" first-cta-custom-color-hover="#5a52ff" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="call">$IT_CTA_Testo$</ppn-cta-block-double>

<ppn-cta-block-double class="show-call-closed" style="--primary-color: #5a52ff; --cta-txt-color: white; --cta-hover-color: #5a52ff; --cta-bg-color: #00c5af;" type="default" picture-url="" text-title="Chiama Papernest e inizia subito a risparmiare !" compliance-text="$IT_NRJ_BOX_Orari_Apertura$" info-text="$IT_<fornitore>_legal_Text$" info-hover-text="$IT_CTA_Info_Hover_Text$" first-cta-icon="computer" first-cta-color="custom" first-cta-custom-color="#00c5af" first-cta-custom-color-hover="#5a52ff" second-cta-text="Fatti Richiamare" second-cta-color="primary" second-cta-app-text="Fatti Richiamare" second-cta-icon="wcb" second-cta-app-icon="computer" second-cta-is-wcb="true" second-cta-app-is-wcb="true" info-direction="reverse" active-mode="app">$IT_CTA_Testo$</ppn-cta-block-double>
```

## H2 con `id` (anchor)

Ogni H2 porta un id kebab-case stabile: `<h2 id="contatti-principali">…</h2>`.
Convenzione vista: `contatti-principali`, `quando-chiamare`, `area-clienti`, `app-enercom`→`app-<fornitore>`, `guasti-tecnici`, `pec-sede`, `moduli-pdf`, `store-mappa`, `articoli-correlati`.

## Carousel "Ti potrebbe interessare anche" (`ppn-deal`)

3 card verso pagine **sorelle** (stesso cluster, altri fornitori). L'anchor del link sta in `cta-left-text`
(es. "Edison numero verde") — è il modo corretto di linkare pagine figlie senza anchor testuale.
Logo fornitore via cloudfront (`d11o8pt3cttu38.cloudfront.net`). Verificare i permalink nel link pool (L1).

```html
<!-- wp:heading {"level":2} -->
<h2 id="articoli-correlati">Ti potrebbe interessare anche:</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div style="width: 100%; overflow: hidden; position: relative; padding: 10px 0;">
<div class="custom-container" style="display: flex; flex-direction: row; flex-wrap: wrap; gap: 20px; padding: 12px 20px 20px 20px; box-sizing: border-box; justify-content: center;">
<div class="custom-card-wrapper" style="flex: 1 0 240px; max-width: 300px; display: flex; flex-direction: column;"><ppn-deal rate="0" price="" img-src="{{logo_cloudfront_url}}" title-main="" subtitle="" cta-left-color="secondary-reverse" cta-left-text="{{Fornitore}} numero verde" cta-left-href="{{permalink_sorella}}" cta-right-color="secondary-reverse" cta-right-text="Scopri di più" style="width: 100%; height: 100%; flex-grow: 1;"> </ppn-deal></div>
<!-- ripeti ×3 -->
</div>
</div>
<!-- /wp:html -->
```

## `<ppn-deal>` — card correlati (pagine sorelle)

Nelle pagine numero-verde si usa SOLO per i **correlati** in chiusura (3 card verso pagine sorelle), dentro un `.custom-container`. Anchor in `cta-left-text` (es. "Edison numero verde"), link in `cta-left-href`. `img-src` = logo cloudfront reale del fornitore; se non lo hai, lascia `img-src=""` (mai loghi placeholder tipo playstore). **NON** usare `ppn-deals-list` per l'app: l'app va come riga nella tabella "altri contatti".

## `<ppn-help>` — box avviso / tip (gold)

Callout informativo (anti-truffa, note importanti). `info-text` contiene HTML **escapato** (`&lt;strong&gt;`, `&lt;a href=...&gt;`).

```html
<ppn-help
    info-text='Per tutelarti, &lt;strong&gt;non comunicare dati bancari&lt;/strong&gt; a numeri sospetti...'
    color-background="main"
    color-text="font-c-global"
    disable-padding="">
</ppn-help>
```

## Tabelle — pattern `table-container` (gold)

```html
<div class="table-container" style="overflow-x: auto; margin: 20px 0;">
  <div class="table-container_wrapper">
    <table style="width: 100%; border-collapse: collapse;">
      <tbody>
        <tr>
          <th style="text-align: center; background-color: #6C75F4; color: white; padding: 10px; border: 1px solid #ddd;">Canale</th>
          <th style="text-align: center; background-color: #6C75F4; color: white; padding: 10px; border: 1px solid #ddd;">Dettaglio</th>
        </tr>
        <tr>
          <td style="padding: 10px; border: 1px solid #ddd;">...</td>
          <td style="padding: 10px; border: 1px solid #ddd;">...<br><small><i>(nota)</i></small></td>
        </tr>
      </tbody>
    </table>
  </div>
</div>
```

## Heatmap "quando conviene chiamare" (gold, traffic-light)

Snippet completo (desktop table + mobile radio-tabs + `<style>`) nel template `../clusters/numero-verde.template.html`. Prefisso classi = nome fornitore (`geko-`, `eni-`, `a2a-`). Settimana Lun-Dom. Colori: `#CCFFCC` Ottimale / `#FFCCCC` Moderata / `#FFFFCC` Dubbia / `#C5C2C5` Chiuso; header `#5A52FF`. Stima qualitativa, mai dato misurato.

## Token CTA 1vs1 fornitori (chiusura pagina)

Va **dopo** i `ppn-deal` correlati. Usa quello del fornitore se censito, altrimenti la generica.
- **Generica**: `$IT_NRJO_CTA_Fullwidth_1vs1_fornitori$`
- **Per fornitore** (lista censita): `$IT_NRJ0_CTA_1vs1_fornitori_<X>$` con X ∈ { Enel, A2A, Acea, Dolomiti, Edison, Eni Plenitude, Estra, Hera, Iren, Sorgenia, Octopus }.
- Fornitore NON in lista (es. Geko) → usa la **generica**. Non inventare il token per-fornitore.

Altri token CTA visti nelle gold: `$IT_NRJ_CTA_comparatore_nrj0$`, `$IT_NRJ_CTA_fullwidth_general_nrj0_<Fornitore>$`, `$IT_NRJ0_CTA_1vs1_fornitori_<Fornitore>$`.

## Ordine dei blocchi (pagina numero-verde, formato gold)

1. **Intro** (`codice_intro.html`): `ppn-intro` → coppia CTA. Niente `<h1>`.
2. **Body** (`codice_testo.html`): `$IT_NRJ0_no_foto_menu_mobile$` → tabella numeri + 💡 nota bene → H3 sotto-domande PAA → "come parlare con operatore" → heatmap → guasti/distributore → `$IT_NRJ0_simulatore_bolletta_fullwidth$` → truffe + `<ppn-help>` → tabella altri contatti (PEC/email/app/sedi) → coppia CTA → correlati `ppn-deal` → token 1vs1 → `$IT_AI_disclaimer$`
