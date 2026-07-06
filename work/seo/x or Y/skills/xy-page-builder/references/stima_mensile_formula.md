# Stima mensile editoriale — formula

Le card offerte X-or-Y mostrano una "Stima mensile" calcolata con una formula approssimata che incorpora oneri di sistema, distribuzione, accise e IVA medi, **NON una simulazione ARERA ufficiale**.

## Profilo standard

- **Luce**: 1.200 kWh/anno (singolo o coppia, no PdC)
- **Gas**: 800 Smc/anno (uso cottura + acqua calda, no riscaldamento)

## Formula

```python
def stima_luce(prezzo_kwh, canone_anno, kwh_anno=1200):
    """
    prezzo_kwh: prezzo materia prima energia (€/kWh) — monoraria o media fasce
    canone_anno: quota fissa commercializzazione annua (€)
    kwh_anno: profilo consumo (default 1.200)
    
    Moltiplicatore 1.5: copre oneri di sistema (~30%), trasporto+gestione (~15%),
    accise (0,0227 €/kWh), IVA 10% (sotto 1.520 kWh/anno)
    """
    return round((prezzo_kwh * kwh_anno + canone_anno) * 1.5 / 12)


def stima_gas(prezzo_smc, canone_anno, smc_anno=800):
    """
    prezzo_smc: prezzo materia prima gas (€/Smc)
    canone_anno: quota fissa commercializzazione annua (€)
    smc_anno: profilo consumo (default 800)
    
    Moltiplicatore 1.4: copre trasporto e distribuzione (~10%), accise gas
    (~0,15 €/Smc media), IVA 10% (uso domestico cottura/acqua calda).
    """
    return round((prezzo_smc * smc_anno + canone_anno) * 1.4 / 12)
```

## Esempi

### Eni Plenitude Fixa Time Smart (aprile 2026)
- Luce: prezzo 0,1958 €/kWh, canone 60 €/anno (con sconto 84€ primo anno)
  - `(0,1958 × 1200 + 60) × 1,5 / 12 = (234,96 + 60) × 1,5 / 12 = 442,44 / 12 ≈ 37 €/mese`
- Gas: prezzo 0,7300 €/Smc, canone 60 €/anno
  - `(0,73 × 800 + 60) × 1,4 / 12 = (584 + 60) × 1,4 / 12 = 901,6 / 12 ≈ 75 €/mese`

### Acea Energia Fix (aprile 2026)
- Luce: prezzo 0,181 €/kWh monoraria, canone 96 €/anno
  - `(0,181 × 1200 + 96) × 1,5 / 12 = (217,2 + 96) × 1,5 / 12 = 469,8 / 12 ≈ 39 €/mese`
- Gas: prezzo 0,66 €/Smc, canone 96 €/anno
  - `(0,66 × 800 + 96) × 1,4 / 12 = (528 + 96) × 1,4 / 12 = 873,6 / 12 ≈ 73 €/mese`

### Enel Fix Web Luce e Gas (aprile 2026)
- Luce: prezzo 0,138 €/kWh, canone 144 €/anno
  - `(0,138 × 1200 + 144) × 1,5 / 12 ≈ 39 €/mese`
- Gas: prezzo 0,60 €/Smc, canone 144 €/anno
  - `(0,60 × 800 + 144) × 1,4 / 12 ≈ 73 €/mese`

### A2A Click Luce + Click Gas (aprile 2026)
- Luce: prezzo 0,139 €/kWh monoraria, canone 114 €/anno
  - `(0,139 × 1200 + 114) × 1,5 / 12 ≈ 35 €/mese`
- Gas: prezzo 0,49 €/Smc, canone 114 €/anno
  - `(0,49 × 800 + 114) × 1,4 / 12 ≈ 59 €/mese`

## Limiti della formula

1. **È approssimata**: i moltiplicatori 1.5 e 1.4 sono medie del mercato libero italiano 2026, possono variare ±10% in base al fornitore (sconti, bonus inclusi)
2. **Non considera** sconti specifici primo mese, bonus benvenuto, riduzioni una tantum
3. **Profilo standard fisso**: per profili diversi (es. famiglia 2.700 kWh + 1.400 Smc) servono valori diversi, non interpolare linearmente perché IVA cambia
4. **Da dichiarare sempre** come "stima editoriale" nel testo, mai come "preventivo personalizzato"

## Quando usare ARERA Portale Offerte

Per stime canoniche servirebbe la simulazione su [ilportaleofferte.it](https://www.ilportaleofferte.it) con dati di fornitura specifici (POD, profilo reale, area geografica). Non è automatizzabile via API pubblica al momento di scrittura.

In alternativa, è possibile usare le stime editoriali pubblicate da comparatori secondari (sostariffe.it, selectra.net, facile.it, luce-gas.it) per validare i nostri valori.

## Snapshot ARERA per conteggio offerte

I file XML in `work/arera/{data}/PO_Offerte_E_MLIBERO_{data}.xml` e `PO_Offerte_G_MLIBERO_{data}.xml` contengono tutte le offerte attive del mercato libero. Possono essere usati per:

- Contare quante offerte un fornitore ha attive (per il bullet "X offerte luce e Y offerte gas attive sul Portale Offerte ARERA")
- Verificare l'esistenza di un'offerta specifica (per match nome → codice ARERA)
- Confrontare cataloghi cross-fornitore

Esempio di parsing:
```python
import xml.etree.ElementTree as ET
from collections import Counter

tree = ET.parse('work/arera/2026-04-13/PO_Offerte_E_MLIBERO_20260413.xml')
root = tree.getroot()
# Strip namespace if needed
for elem in root.iter():
    if '}' in elem.tag:
        elem.tag = elem.tag.split('}', 1)[1]

# Count offers per supplier (filtering domestic only)
counter = Counter()
for offer in root.iter('Offerta'):
    cliente = offer.findtext('TIPO_CLIENTE') or ''
    sup = offer.findtext('RAGIONE_SOCIALE_UTENTE') or ''
    if 'domestic' in cliente.lower():
        counter[sup] += 1

print(counter.most_common(20))
```
