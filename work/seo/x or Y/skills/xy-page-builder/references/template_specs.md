# Template Specs (canonical)

Riferimento canonico per la struttura delle pagine X-or-Y. Basato su [enel-o-edison/TESTO.html](../../../enel-o-edison/TESTO.html) e [enel-o-edison/INTRO.html](../../../enel-o-edison/INTRO.html).

## INTRO (~13-14 KB)

```
<ppn-intro>{frase intro 4-5 righe con strong sui termini chiave}</ppn-intro>

<style>{CSS radar + methodology, 1 blocco style}</style>

<div class="ppn-radar-compare">
  <div class="ppn-radar-compare__grid">
    <div class="ppn-radar-compare__card ppn-radar-compare__card--enel">
      <h3 class="ppn-radar-compare__name ppn-radar-compare__name--enel">{Supplier A}</h3>
      <div class="ppn-radar-compare__svg">{SVG radar A con 5 numerini interni colore #5A52FF}</div>
    </div>
    <div class="ppn-radar-compare__card ppn-radar-compare__card--eni">
      <h3 class="ppn-radar-compare__name ppn-radar-compare__name--eni">{Supplier B}</h3>
      <div class="ppn-radar-compare__svg">{SVG radar B con 5 numerini interni colore #00c5af}</div>
    </div>
  </div>
</div>

<div class="ppn-methodology">
  <details class="ppn-methodology__accordion">
    <summary>📊 Metodologia dei valori</summary>
    <div class="ppn-methodology__content">
      <p class="ppn-methodology__legal">{disclaimer 1}</p>
      <p class="ppn-methodology__legal">{disclaimer 2 stime prezzi}</p>
      <div class="ppn-methodology__grid">
        <article>{Offerte luce e gas}</article>
        <article>{Notorietà brand}</article>
        <article>{Servizio clienti}</article>
        <article>{Ranking fornitore}</article>
      </div>
    </div>
  </details>
</div>

<ppn-cta-block-double class="show-call-opened" ...>$IT_CTA_Testo$</ppn-cta-block-double>
<ppn-cta-block-double class="show-call-closed" ...>$IT_CTA_Testo$</ppn-cta-block-double>
```

## TESTO (~30-32 KB)

```
<div class="ppn-body-content" style="...">
  <style>{CSS table + cards + carousel + faq + responsive, 1 blocco style}</style>

  <h2>{H2 verdetto principale: "{A} o {B}: il verdetto" — corto, max 6 parole, NO "Confronto offerte luce e gas, recensioni e convenienza" (spam)}</h2>

  <p>{verdetto qualitativo: chi vince, perché, tradeoff. NIENTE numeri €/X, max 1 numero chiave (gap totale)}</p>

  <p>{link interni mercato libero, costo kWh, prezzo gas Smc}</p>

  <div class="ppn-table-wrap">
    <table class="ppn-pros-cons-table">
      <thead><tr><th>Fornitore</th><th>✓ Pro</th><th>✗ Contro</th></tr></thead>
      <tbody>
        <tr>
          <td><span class="ppn-supplier">{Supplier A}</span></td>
          <td><ul class="ppn-list-clean">{3 bullet pro A — qualitativi, no citazioni utente}</ul></td>
          <td><ul class="ppn-list-clean">{3 bullet contro A}</ul></td>
        </tr>
        <tr>
          <td><span class="ppn-supplier">{Supplier B}</span></td>
          <td><ul class="ppn-list-clean">{3 bullet pro B}</ul></td>
          <td><ul class="ppn-list-clean">{3 bullet contro B}</ul></td>
        </tr>
      </tbody>
    </table>
  </div>

  $IT_NRJ_CTA_fullwidth_general_nrj0$

  <h2>{H2 confronto offerte — pattern canonico: "Le offerte luce e gas a confronto" (max 7 parole, no "Conviene di pi&ugrave; X o Y?")}</h2>

  <p>{intro qualitativo alle offerte sotto}</p>

  <p>{link interni cambio fornitore, voltura, subentro}</p>

  <h3>{H3 luce — corto: "Luce: {nome offerta A} vs {nome offerta B}" — max 8 parole, no "Offerte luce:..." prefix}</h3>
  <div class="ppn-deals-row">
    <ppn-deals-list>
      <ppn-deal price="{stima €}€" title-main="{nome offerta A luce}"
        subtitle="Stima mensile · {prezzo €/kWh} fisso 12 mesi · Canone {N} €/anno · Profilo 1.200 kWh/anno"
        cta-left-href="https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug_a}/offerte/"
        cta-left-color="secondary-reverse"
        cta-left-text="Scopri l'offerta"></ppn-deal>
    </ppn-deals-list>
    <ppn-deals-list>
      <ppn-deal price="{stima €}€" title-main="{nome offerta B luce}" subtitle="..." cta-left-href="..." cta-left-text="Scopri l'offerta"></ppn-deal>
    </ppn-deals-list>
  </div>

  <div class="ppn-offer-notes-grid">
    <div class="ppn-offer-note ppn-offer-note--enel">
      <h4><strong>Quando scegliere {A} per la luce</strong></h4>
      <ul class="ppn-list-clean">{2-3 bullet qualitativi}</ul>
    </div>
    <div class="ppn-offer-note ppn-offer-note--eni">
      <h4><strong>Quando conviene {B} per la luce</strong></h4>
      <ul class="ppn-list-clean">{2-3 bullet qualitativi}</ul>
    </div>
  </div>

  <h3>{H3 gas: "Gas: {nome offerta A} vs {nome offerta B}"}</h3>
  {stesso pattern di luce con card + offer notes}

  <h3>{H3 reviews: "Recensioni e opinioni reali dei clienti" — niente nomi fornitori (gia' nei carousel sotto)}</h3>
  <div class="ppn-reviews-carousel-grid">
    <div class="ppn-review-carousel">
      <button class="ppn-review-arrow" data-dir="prev">◀</button>
      <div class="ppn-review-box" data-carousel="supplier-a">
        <h3 class="ppn-review-box__title">Recensioni {A}</h3>
        <div class="ppn-review-box__track">
          {N slides da reviews.json — prima con --active}
        </div>
        <div class="ppn-review-counter"><span class="ppn-review-current">1</span> / <span class="ppn-review-total">N</span></div>
      </div>
      <button class="ppn-review-arrow" data-dir="next">▶</button>
    </div>
    <div class="ppn-review-carousel">
      {stesso per supplier B}
    </div>
  </div>

  <script>setTimeout(function(){try{...carousel JS...}catch(e){}},300);</script>

  <div class="review-card">
    <div class="expert-header">
      <img class="icon" src="papernest-favicon" alt="Logo">
      <div class="expert-title-container">
        <div class="expert-title">{A} o {B}: il verdetto del nostro esperto</div>
        <div class="expert-subtitle">L'opinione di Daniele Pjetri, esperto in energia</div>
      </div>
    </div>
    <div class="review-content">
      <p>{verdetto esperto qualitativo, max 1 numero chiave}</p>
      <div class="expert-grid">
        <div class="expert-item expert-item--enel"><strong>{box1 title}</strong> <span>{box1 text qualitativo}</span></div>
        <div class="expert-item expert-item--eni"><strong>{box2 title}</strong> <span>{box2 text}</span></div>
        <div class="expert-item expert-item--enel"><strong>{box3 title}</strong> <span>{box3 text}</span></div>
        <div class="expert-item expert-item--eni"><strong>{box4 title}</strong> <span>{box4 text}</span></div>
      </div>
    </div>
    <div class="author-box">
      <img src="daniele-pjetri.jpeg" alt="Daniele Pjetri">
      <div class="author-info">
        <div class="name"><a href="/redazione/daniele-pjetri/">Daniele Pjetri</a></div>
        <div class="title">Esperto in energia</div>
        <div class="date-update">Ultimo aggiornamento: <strong>$IT_today_date$</strong></div>
      </div>
    </div>
  </div>

  <p style="font-size: 12px; color: #666;">Per informazioni sulla spesa personalizzata e altre offerte... www.ilportaleofferte.it</p>

  <ppn-cta-block-double class="show-call-opened" ... info-text="Annuncio: {nota partner/non partner corretta}. 4,8/5 su Trustpilot ⭐⭐⭐⭐⭐">$IT_CTA_Testo$</ppn-cta-block-double>
  <ppn-cta-block-double class="show-call-closed" ...>$IT_CTA_Testo$</ppn-cta-block-double>
</div>
```

Regola `<ppn-deal>`:
- Partner Papernest (`Iren`, `Engie`, `Magis`, `Illumia`): una sola CTA telefono con `cta-left-href="tel:0282953724"`, testo "Chiama..." e nessuna CTA secondaria.
- Non partner: una sola CTA pagina fornitore; usare `/offerte/` se verificata, altrimenti pagina madre. Mai `tel:` o numero telefono.

## YOAST.md

```markdown
# Yoast Metadata — {A} o {B}

## H1
Meglio {A} o {B}? Confronto offerte, prezzi e recensioni 2026

## Title tag
Meglio {A} o {B}? Confronto prezzi e offerte | papernest

## Meta description
Meglio {A} o {B} ad aprile 2026? Confronto offerte luce e gas, prezzi reali, pro e contro con dati ARERA e recensioni verificate. Scopri chi conviene.

## Focus keyword
{focus_keyword}

## Slug
{slug}

## Canonical URL
https://www.papernest.it/luce-gas/fornitori-energia-elettrica/{slug}/

## Note compliance partner/non partner
Papernest è partner/non partner secondo la coppia fornitori della pagina.
```

## Strutture vietate (NON aggiungere mai)

- ❌ FAQ block (`<details class="ppn-faq">`)
- ❌ Box calcolo bolletta annua (`Bolletta annua a confronto`)
- ❌ Identity block (`sono dello stesso gruppo?` / `stessa cosa?`)
- ❌ Score "X/100 nel nostro indice di notorietà" nel testo (i numerini stanno solo nel radar)
- ❌ Riferimenti SEO interni (Ahrefs, ricerche/mese, AI Overview, People Also Ask)
- ❌ Citazioni utenti specifiche nei pros/cons (@gaspy75, Ok_Gold_2107) — solo nel carousel
- ❌ "Fonte: dominio.it aprile 2026" nei subtitle
- ❌ "(con sconto X € primo anno = Y € effettivi)" verbose nei subtitle
- ❌ H2 spammy con suffisso "Confronto offerte luce e gas, recensioni e convenienza" (page-checker → spam_score alto)
- ❌ "Conviene di più X o Y? Offerte luce e gas a confronto" (stessa famiglia spammy)
- ❌ Vague intensifier ("davvero", "veramente", "tantissimo") nei H2 (ai_score alto su page-checker)
- ❌ Frasi > 25 parole consecutive (Gulpease band hard) — splittare con punto fermo
- ❌ Registro misto "Lei/tu" — usare SEMPRE tu (es. "puoi consultare", non "puo' consultare")
- ❌ Escape RTF visibili nel testo (`\'80`, `\'93`, `\'94`, `\'92`, `\'95`, `\'e0`, `\'f2`, `\'f9`)
- ❌ Doppia CTA nelle card `<ppn-deal>` o CTA telefonica per fornitori non partner

## Pattern H2/H3 canonico (post 2026-04-28)

```
H2 #1 verdetto:    "{A} o {B}: il verdetto"           (max 6 parole, GREEN su score_headings)
H2 #2 offerte:     "Le offerte luce e gas a confronto" (max 7 parole)
H3 luce:           "Luce: {offerta A} vs {offerta B}"
H3 gas:            "Gas: {offerta A} vs {offerta B}"
H3 reviews:        "Recensioni e opinioni reali dei clienti"
```

## Radar SVG specs (post 2026-04-28, rev2)

- font-size numerini: **20px** (era 12px — illeggibili)
- font-weight: **800**
- stroke="#fff" + stroke-width="0.6" + paint-order="stroke fill" → halo bianco per leggibilità
- **Posizionamento numerini FUORI dal polygon, sul vertice radial-outward**: per ogni asse, distanza dal centro = `R*v/100 + 22` (vertex + 22px outward lungo l'angolo dell'asse). MAI dentro al polygon colorato — illeggibili sul fill. Vedi `radar_svg()` in `build_page.py`.
- 5 numerini per radar, 10 per pagina

## Pre-pub mandatory checks (post 2026-04-28)

Eseguire SEMPRE prima di consegnare la pagina:

1. `score_headings.py` su H1+H2: page_avg_ai < 20, page_verdict GREEN
2. `compute_gulpease.py` su 3+ paragrafi corposi (>30 parole): media in target 55-70
3. italian-proofreader: registro tu, accenti, no doppi spazi, frasi < 25 parole
4. xy-prepub-audit per score >= 80/100

Se uno qualunque fallisce → fix prima di consegnare. Vedi SKILL.md § Runtime Rules.

## Numeri chiave per dimensione file

| File | Size | div | H2 | H3 | $IT_* |
|---|---|---|---|---|---|
| INTRO | ~13-14 KB | 9 | 0 | 2 | 6 |
| TESTO | ~30-32 KB | 53-60 | 2 | 5 | 8 |
