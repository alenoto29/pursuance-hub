# Bill Comparable Fields

Obiettivo: definire campi comuni tra bollette luce/gas di fornitori diversi, in modo che l'analisi non cambi logica in base al layout del fornitore.

Fixture controllate in `.tmp/raw-bills/`:

- E.ON luce (`11089752.pdf`)
- E.ON gas (`30841311.pdf`)
- Plenitude gas (`20939925_calle-comelli.pdf`)
- Iren luce fac-simile (`iren-bolletta-fac-simile.pdf`)
- Edison guida/fac-simile gas (`edison_bolletta.PDF`)
- `bolletta-luce-fac-simile.pdf` non e text-extractable: candidato OCR

## Tier 1 - Campi Core Per Comparazione

Questi campi devono diventare il minimo comune del funnel. Se mancano o hanno confidence bassa, scatta fallback.

| Campo normalizzato | Perche serve | Esempi label viste |
|---|---|---|
| `service_type` | Filtra offerte luce/gas/dual | `Energia elettrica`, `Gas`, `GAS NATURALE` |
| `market_type` | Personalizza analisi e compliance | `Mercato libero` |
| `current_supplier` | Pain point e confronto fornitore attuale | footer/logo/testi: `E.ON Energia`, `Iren Mercato`, `Plenitude`, `Edison` |
| `current_offer_name` | Capire prezzo fisso/variabile e contesto commerciale | `La tua offerta`, `Offerta contrattuale attiva`, `Offerta` |
| `billing_period_start` | Normalizza consumi del periodo | `Periodo di fatturazione`, `periodo di riferimento` |
| `billing_period_end` | Normalizza consumi del periodo | `Periodo di fatturazione`, `periodo di riferimento` |
| `bill_total_eur` | Spesa reale pagata nel periodo | `Importo totale da pagare`, `Totale da pagare`, `Totale bolletta` |
| `period_consumption_kwh` | Base per stima luce se manca consumo annuo | `Consumo totale fatturato`, `Consumo energia elettrica`, `kWh` |
| `period_consumption_smc` | Base per stima gas se manca consumo annuo | `Consumo totale fatturato`, `Smc`, `Consumi fatturati` |
| `annual_consumption_kwh` | Campo migliore per offerte luce | `Il tuo consumo annuo aggiornato`, `Consumo Annuo`, `Panoramica del consumo annuale` |
| `annual_consumption_smc` | Campo migliore per offerte gas | `In un anno hai consumato`, `Consumo annuo`, `Il tuo consumo annuo aggiornato` |
| `supply_code_pod` | Identifica punto luce, utile per ops ma non ranking | `Codice POD`, `POD` |
| `supply_code_pdr` | Identifica punto gas, utile per ops ma non ranking | `PDR`, `Codice PDR` |
| `pricing_type_detected` | Spiegazione: fisso/variabile | `Offerta a prezzo variabile`, `prezzo variabile`, `prezzo fisso` |
| `economic_conditions_expiry` | Trigger commerciale forte | `Scadenza condizioni economiche`, `Le condizioni economiche ... valide fino`, `Scadenza contratto` |

## Tier 2 - Campi Molto Utili Per Analisi Targettizzata

Non devono bloccare il funnel, ma migliorano dashboard/email.

| Campo normalizzato | Perche serve | Esempi label viste |
|---|---|---|
| `commodity_spend_eur` | Pain point principale: materia energia/gas | `Spesa per la materia energia`, `Spesa per la vendita di energia elettrica`, `Spesa per la vendita di gas naturale` |
| `network_and_meter_spend_eur` | Spiegare cosa non dipende dal fornitore | `Spesa per il trasporto e la gestione del contatore`, `rete e oneri` |
| `system_charges_eur` | Spiegazione bolletta, non leva commerciale diretta | `Oneri di sistema`, `Oneri Generali di Sistema` |
| `taxes_vat_eur` | Spiegazione, non leva commerciale diretta | `Accise e IVA`, `Imposte`, `IVA` |
| `fixed_fee_eur` | Capire peso quota fissa | `Quota fissa`, `quota potenza`, `CCV`, `€/cliente/mese` |
| `unit_price_eur_kwh` | Confronto puntuale luce | `€/kWh`, `Corrispettivi unitari €/kWh` |
| `unit_price_eur_smc` | Confronto puntuale gas | `€/Smc`, `Corrispettivi €/Smc` |
| `time_band_consumption` | Utile per offerte mono/biorarie | `F1`, `F2`, `F3`, `Fascia 1/2/3` |
| `estimated_consumption_flag` | Pain point: consumo stimato/conguaglio | `consumo stimato`, `ricalcolo`, `conguaglio` |
| `payment_status` | Personalizzazione messaggio, attenzione compliance | `pagamenti regolari`, `irregolarita nei pagamenti`, `morosita` |
| `payment_method` | Utile per lead/sales script | `Bollettino`, `Addebito diretto` |
| `invoice_frequency` | Utile per annualizzare e spiegare | `Frequenza fatturazione`, periodo mensile/bimestrale |
| `electric_power_kw` | Luce: confrontare profilo domestico 3kW/6kW | `potenza impegnata`, `Livello Massimo di potenza prelevata` |
| `customer_type` | Domestico/residente/business | `Tipologia cliente`, `DOMESTICO RESIDENTE`, `Cliente: Domestico` |
| `gas_conversion_coefficient` | Gas: utile se si entra nel dettaglio Smc/mc | `coefficiente C`, `Potere calorifico`, `P` |

## Tier 3 - Campi Operativi, Non Di Ranking

Servono per CRM/Ops o audit, ma non devono influenzare il consiglio offerta.

| Campo normalizzato | Uso |
|---|---|
| `invoice_number` | audit/debug |
| `invoice_issue_date` | audit e recency |
| `invoice_due_date` | messaggio operativo |
| `customer_code` | eventuale supporto Ops, da evitare se non necessario |
| `tax_code_or_vat` | PII: non salvare salvo requisito esplicito |
| `billing_address` | PII: non salvare salvo requisito esplicito |
| `supply_address` | PII: utile solo se serve area/geografia |
| `payment_details` | PII/finanziario: evitare |

## Campi Da Evitare Nel Core

Questi campi non devono entrare nella logica di ranking:

- codice fiscale
- nome e cognome intestatario
- indirizzo completo
- IBAN o dettagli conto
- messaggi legali lunghi
- testi di assistenza clienti
- QR code / PagoPA
- dettaglio IVA riga-per-riga
- codici fiscali e partita IVA del fornitore

## Contratto Minimo Consigliato

Per mostrare una raccomandazione piena:

```json
{
  "service_type": "luce|gas|dual",
  "current_supplier": "string",
  "current_offer_name": "string|null",
  "market_type": "mercato_libero|tutelato|null",
  "annual_spend_eur": 0,
  "annual_kwh": 0,
  "annual_smc": 0,
  "billing_period_days": 0,
  "period_consumption_kwh": 0,
  "period_consumption_smc": 0,
  "pricing_type_detected": "fisso|variabile|unknown",
  "economic_conditions_expiry": "YYYY-MM-DD|null"
}
```

Regola:

- luce: richiede `annual_kwh` oppure `period_consumption_kwh + billing_period_days`
- gas: richiede `annual_smc` oppure `period_consumption_smc + billing_period_days`
- dual: richiede almeno una base annua/stimata per entrambe le commodity
- se manca `annual_spend_eur`, si puo stimare da `bill_total_eur` annualizzato, ma va marcato come stima

## Pain Point Comparabili

Questi pain point sono confrontabili tra fornitori:

| Pain point | Trigger deterministico |
|---|---|
| `high_annual_spend` | spesa annua sopra benchmark/offerte partner |
| `high_unit_price` | prezzo unitario effettivo sopra catalogo partner |
| `variable_price_exposure` | offerta variabile + mercato volatile |
| `fixed_fee_weight_high` | quota fissa alta rispetto alla spesa annua |
| `estimated_consumption_risk` | presenza di consumi stimati/conguagli |
| `economic_conditions_expiring` | scadenza condizioni entro finestra definita |
| `payment_friction` | bollettino/manual payment |
| `not_dual_optimized` | luce e gas separati o dual non competitivo |

## Implicazione Per OCR/Parser

Prima scelta tecnica: pipeline text-first.

1. Prova estrazione testo PDF.
2. Se testo utile sotto soglia, passa a OCR.
3. Applica parser/LLM estrattivo solo per compilare il contratto normalizzato.
4. Calcoli e ranking restano deterministici.
