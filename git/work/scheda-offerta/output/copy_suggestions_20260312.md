# Copy Suggestions: Plenitude Fixa Time Luce + Gas
**Generato:** 2026-03-12 | Tono: informativo, chiaro, orientato all'utente (Papernest style)

---
## 1. Varianti Title Tag (max 60 caratteri)

```
Variante A (keyword-first, raccomandato):
Plenitude Fixa Time: offerta luce e gas prezzo fisso | papernest

Variante B (beneficio-first, luce focused):
Fixa Time Plenitude: prezzo fisso bioraria o monoraria | papernest

Variante C (dati ARERA, informazionale):
Plenitude Fixa Time 2026: prezzi luce e gas, caratteristiche e confronto
```

> ⚠️ Verificare il conteggio caratteri prima del deploy. Google tronca dopo ~60 caratteri.

---
## 2. Varianti Meta Description (max 155 caratteri)

```
Variante A (transazionale, raccomandato):
Scopri Plenitude Fixa Time su papernest: prezzo fisso per luce (bioraria o monoraria)
e gas. Dati ARERA aggiornati. Attivazione online in pochi minuti.

Variante B (informazionale con dati — usa prezzi reali ARERA):
Plenitude Fixa Time Luce — bioraria: F1=0.1667 €/kWh, F91=0.1640 €/kWh,
costi fissi 144 €/anno. Gas: 0.54 €/Smc. Fonte ARERA. Attiva su papernest.

Variante C (confronto):
Valuti Plenitude Fixa Time? Prezzi ARERA, confronto bioraria vs monoraria,
offerta gas e guida all'attivazione. Tutto su papernest.it.
```

---
## 3. H1 + Paragrafo Introduttivo (draft)

```html
<h1>Plenitude Fixa Time: offerta luce e gas a prezzo fisso di ENI</h1>

<p>
La tariffa <strong>Plenitude Fixa Time</strong> è un'offerta a prezzo fisso
per il mercato libero dell'energia, offerta da Plenitude S.p.A. (gruppo ENI).
Copre sia la <strong>luce</strong> — nelle varianti bioraria (F1/F91) e monoraria —
sia il <strong>gas naturale</strong> a prezzo unico.
Il prezzo è bloccato per tutta la durata contrattuale, proteggendo dai picchi di mercato.
</p>

<p>
Secondo il <strong>Portale Offerte ARERA</strong> (aggiornamento 19/02/2026),
la luce bioraria prevede: F1 <strong>0.1667 €/kWh</strong>,
F91 <strong>0.1640 €/kWh</strong>,
quota fissa <strong>144 €/anno</strong>.
La variante monoraria ha un unico prezzo di <strong>0.1650 €/kWh</strong>.
Il gas è disponibile a <strong>0.54 €/Smc</strong> (prezzo fisso unico).
</p>
```

---
## 4. Draft Primo H2 (Prezzi Luce — con Selector)

```html
<h2>Prezzi Fixa Time: scegli tra bioraria e monoraria</h2>

<p>
La struttura <strong>bioraria</strong> prevede due prezzi energia a seconda della fascia oraria.
La struttura <strong>monoraria</strong> ha un unico prezzo tutto il giorno: più semplice,
ma meno conveniente per chi consuma la sera o nel weekend.
</p>

<!-- VARIANT SELECTOR COMPONENT qui -->

<!-- Tabella bioraria (mostrata di default) -->
<table class="prezzi-bioraria">
  <thead><tr><th>Fascia</th><th>Orario</th><th>Prezzo (€/kWh)</th></tr></thead>
  <tbody>
    <tr><td>F1 (picco)</td><td>Lun–Ven, 8:00–19:00</td><td><strong>0.1667</strong></td></tr>
    <tr><td>F91 (fuori picco)</td><td>Notte, weekend, festivi</td><td><strong>0.1640</strong></td></tr>
  </tbody>
</table>

<!-- Tabella monoraria (nascosta di default, mostrata se selector = monoraria) -->
<table class="prezzi-monoraria" hidden>
  <thead><tr><th>Fascia</th><th>Orario</th><th>Prezzo (€/kWh)</th></tr></thead>
  <tbody>
    <tr><td>F1 (unico)</td><td>Tutto il giorno</td><td><strong>0.1650</strong></td></tr>
  </tbody>
</table>

<p>A entrambe le varianti si aggiunge una <strong>quota fissa annua di 144 €</strong>,
indipendente dai consumi effettivi.</p>

<p><small>Fonte: ARERA Portale Offerte — aggiornamento 
19/02/2026. I prezzi sono soggetti a variazione. Verificare sempre le condizioni aggiornate.</small></p>
```

---
## 5. Draft H2 Sezione Gas

```html
<h2>Fixa Time Gas: prezzo fisso per il gas naturale</h2>

<p>
Oltre alla luce, <strong>Plenitude Fixa Time</strong> è disponibile anche per il
<strong>gas naturale</strong>. La tariffa gas ha una struttura <strong>monoraria</strong>
(unico prezzo tutto l'anno, senza distinzioni di fascia oraria),
il che la rende semplice e prevedibile.
</p>

<table class="prezzi-gas">
  <thead><tr><th>Voce</th><th>Valore</th><th>Note</th></tr></thead>
  <tbody>
    <tr><td>Prezzo gas (fisso)</td><td><strong>0.54 €/Smc</strong></td><td>Prezzo unico monorario</td></tr>
    <tr><td>Quota fissa annua</td><td><strong>144 €/anno</strong></td><td>Stesso CVV dell'offerta luce</td></tr>
  </tbody>
</table>

<p><small>⚠️ Verificare il prezzo gas su ARERA Portale Offerte prima del deploy.</small></p>
```

---
## 6. FAQ Block (draft Q&A)

**Q: Cos'è la Fixa Time Luce di Plenitude?**
A: Descrivere l'offerta in 2-3 frasi: prezzo fisso per 12 mesi, struttura bioraria (F1/F91), 100% energia verde certificata. Menzionare ENI Group.

**Q: Quanto costa la Fixa Time Luce di Plenitude?**
A: Citare prezzi ARERA (fonte: Portale Offerte marzo 2026): F1=0.1667 €/kWh, F91=0.1640 €/kWh. Costi fissi: 144 €/anno. Validità: offerta soggetta a variazioni.

**Q: Come funziona la tariffa bioraria Fixa Time?**
A: Spiegare fasce orarie: F1 = picco (8-19 lun-ven), F91 = fuori picco (notte + weekend). Prezzo F91 scontato rispetto a F1. Consigliata per chi consuma di sera/weekend.

**Q: Come si attiva la Plenitude Fixa Time su papernest?**
A: Step 1: inserisci il codice POD/PDR. Step 2: carica bolletta attuale. Step 3: scegli piano bioraria o monoraria. Step 4: firma digitale. Tempi: 30-60 giorni per attivazione.

**Q: Fixa Time Luce conviene rispetto al mercato variabile?**
A: Confrontare prezzo fisso vs PUN mensile. Il fisso conviene se si prevede aumento del PUN. Non includere previsioni specifiche — riferirsi a trend ARERA.

---
## 7. Note al Copywriter

- Tono Papernest: informativo, chiaro, mai promozionale aggressivo
- Non confrontare prezzi specifici di altri fornitori (rischio dati non aggiornati)
- Citare sempre ARERA come fonte per i prezzi con data di riferimento
- Includere disclaimer di aggiornamento prezzi in fondo alla sezione tariffe
- Lunghezza totale pagina: min 1.500 parole (incl. FAQ)
- Non usare 'il migliore' senza dati comparativi verificabili
- Per il gas: indicare chiaramente che è un'offerta separata ma dello stesso operatore
- Per la bioraria: includere sempre un esempio pratico (es: bolletta media IT)
