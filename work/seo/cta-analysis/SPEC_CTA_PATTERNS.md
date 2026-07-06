# SPEC — CTA Patterns per papernest.it

## Contesto

Analisi CTA su 777 pagine papernest.it (mercato italiano luce/gas).
Obiettivo: assegnare 2 CTA per pagina per massimizzare PPs qualificati e TR.

## Le 4 CTA disponibili

| CTA | Tipo | Descrizione |
|---|---|---|
| **Call** | Diretta | CTA telefonica — porta l'utente a chiamare il centralino papernest |
| **Tool** | Interattiva | Tool landing risparmio — simulatore/calcolatore interattivo |
| **Landing statica** | Soft | CTA statica che porta alla landing page risparmio |
| **X-or-Y** | Comparativa | CTA che porta alla pagina confronto fornitori |

## Vincoli di posizionamento

- **X-or-Y** → sempre verso fine pagina
- **Tool** → circa 3/4 di pagina
- **Call** e **Landing statica** → posizione flessibile (mid o 3/4)
- Ogni pagina riceve **esattamente 2 CTA**

## Classificazione intent

4 livelli, classificazione automatica da URL pattern:

| Intent | N. pagine | Keyword URL | Comportamento utente |
|---|---|---|---|
| **Informazionale** | 423 (54%) | catch-all | Cerca info generali, fase awareness |
| **Navigazionale** | 146 (19%) | numero-verde, contatti, area-clienti, autolettura | Cerca info specifica fornitore |
| **Comparativa** | 107 (14%) | offerte, recensioni, confronto, migliori, conviene | Confronta opzioni, fase consideration |
| **Transazionale** | 101 (13%) | voltura, subentro, allaccio, disdetta, trasloco | Vuole agire, fase decision |

## Scoring

### Formula

```
score = 0.35 × PPs_norm + 0.25 × TR_norm + 0.25 × GA_norm + 0.15 × CM3_norm
```

### Pesi

| Metrica | Peso | Perché |
|---|---|---|
| **PPs** (prospect qualificati) | 0.35 | Metrica primaria — i clients vengono dai PPs |
| **TR** (tasso conversione PPs→clients) | 0.25 | Metrica secondaria — qualità del funnel |
| **clicks_ga** (traffico GA) | 0.25 | Dimensione dell'opportunità |
| **CM3_e** (contribution margin 3) | 0.15 | Valore economico — peso leggero, non penalizza se negativo |

### Normalizzazione

Ogni metrica è normalizzata **0-1 entro il proprio intent group** (non globale).
Il max di PPs tra tutte le navigazionali diventa 1.0, le altre sono proporzionali.

Questo evita che le navigazionali (con PPs altissimi) dominino le informazionali nel ranking.

### Esempio: A2A numero-verde (navigazionale, score 0.756)

**Valori raw:**

| Metrica | Valore |
|---|---|
| PPs | 108 |
| TR | 9.5% |
| GA | 4,863 |
| CM3 | 709.2€ |

**Normalizzazione** (÷ max del gruppo navigazionale):

| Metrica | Raw | Max nav | Normalizzato |
|---|---|---|---|
| PPs | 108 | 108 | 1.000 (è il max) |
| TR | 0.095 | 1.000 | 0.095 (basso → leaky funnel) |
| GA | 4,863 | 4,863 | 1.000 (è il max) |
| CM3 | 709.2 | 804.9 | 0.881 |

**Calcolo:**

```
score = 0.35 × 1.000  →  0.350  (PPs — massimo, pesa tanto)
      + 0.25 × 0.095  →  0.024  (TR — bassissimo, quasi zero)
      + 0.25 × 1.000  →  0.250  (GA — massimo)
      + 0.15 × 0.881  →  0.132  (CM3 — alto)
      = 0.756
```

Score alto perché domina PPs e GA. Ma TR 9.5% → finisce in P2 (leaky funnel), non P1.

## Gli 8 pattern

### P1 — Call (mid) + X-or-Y (fine)
**Target**: Navigazionale standard
**Logica**: L'utente vuole contattare il fornitore → Call soddisfa l'intent primario. X-or-Y cattura chi scrolla oltre perché non vuole chiamare, offrendogli un confronto.
**Condizione**: intent = nav AND (PPs < 10 OR TR >= 10%)
**Pagine tipo**: numero-verde/contatti di fornitori medio-piccoli (Dolomiti, Energit, Global Power) o grandi con TR buono (e-distribuzione 11.8%).

### P2 — Call (mid) + Tool (3/4)
**Target**: Navigazionale con funnel che perde (high PPs, low TR)
**Logica**: La Call genera già tanti prospect ma pochi diventano client (TR < 10%). Il Tool qualifica meglio i prospect attraverso interazione → meno PPs ma più clients.
**Condizione**: intent = nav AND PPs >= 10 AND TR < 10%
**Pagine tipo**: A2A numero-verde (108 PPs, TR 9.5%), Italgas (107 PPs, TR 1.1%), Eni (78 PPs, TR 4.9%), Enel X (65 PPs, TR 1.9%).

### P3 — Landing statica (mid) + X-or-Y (fine)
**Target**: Informazionale basso traffico
**Logica**: Utente in fase awareness, doppio path soft senza forzare la mano. Landing statica come entry point nel funnel, X-or-Y come alternativa esplorativa.
**Condizione**: intent = info AND GA <= 500 AND PPs > 0
**Pagine tipo**: guide numeri verdi, lettura contatore gas, fornitori piccoli (Amgas, Pulsee).

### P4 — Landing statica (mid) + Tool (3/4)
**Target**: Informazionale alto traffico / traffico interno
**Logica**: Pagine con volumi significativi (>500 GA) o forte traffico interno (GA >> GSC, homepage fornitori). Landing statica a metà lettura, Tool a 3/4 per engagement interattivo.
**Condizione**: intent = info AND (GA > 500 OR (GA/GSC > 3x AND GA > 200))
**Pagine tipo**: homepage (11.6k GA), prezzo gas SMC (2.3k GA), guasti Enel (1.5k GA), homepage fornitori (Edison, Enel, 2i Rete Gas — alto traffico interno).

### P5 — Call (mid) + Landing statica (3/4)
**Target**: Transazionale standard
**Logica**: Utente pronto ad agire ma senza segnali forti di alto intent. Call come primo punto di contatto, Landing statica come alternativa self-service.
**Condizione**: intent = trans AND TR < 15% AND (GA <= 500 OR PPs < 2)
**Pagine tipo**: voltura Hera, allaccio Iren, disdetta vari — intent giusto ma volumi/conversioni non abbastanza per P8.

### P6 — Tool (3/4) + X-or-Y (fine)
**Target**: Comparativa
**Logica**: Utente in modalità confronto: cerca offerte, legge recensioni, compara fornitori. Tool per simulazione, X-or-Y per confronto diretto.
**Condizione**: intent = comparativa (sempre)
**Pagine tipo**: /compara/offerte-luce-gas/, /recensioni/, /offerte/ di fornitori. Non nelle top 150 (selezionate solo info+trans+nav), in all_classified.csv.

### P7 — Landing statica (mid) + Landing statica (3/4)
**Target**: Informazionale zero conversioni, alto traffico
**Logica**: Pagine con GA > 200 ma 0 PPs — la Call non funziona, il Tool potrebbe essere irrilevante. Doppia Landing statica come gentle nudge ripetuto.
**Condizione**: intent = info AND PPs = 0 AND GA > 200
**Pagine tipo**: GPL riscaldamento (5.5k GA, 0 PPs), verifica PDR (1.6k GA, 0 PPs). Non nelle top 150 (score basso per 0 PPs), in all_classified.csv.

### P8 — Tool (mid) + Call (3/4)
**Target**: Transazionale high-intent
**Logica**: Utente che sa cosa vuole fare. Tool a metà lo cattura subito con interazione. Call a 3/4 come fallback per chi preferisce parlare. Ordine invertito rispetto a P5 perché l'intent è confermato dai dati.
**Condizione**: intent = trans AND (TR >= 15% OR (GA > 500 AND PPs >= 2))
**Pagine tipo**: subentro contatore (TR 100%), A2A voltura (TR 50%), Enel allaccio (1.9k GA, 17 PPs).

## Distribuzione pattern (top 150 pagine selezionate)

| Pattern | N. pagine | Intent prevalente |
|---|---|---|
| P1 | 36 | Navigazionale standard |
| P2 | 14 | Navigazionale leaky funnel |
| P3 | 10 | Informazionale low traffic |
| P4 | 40 | Informazionale high traffic + traffico interno |
| P5 | 30 | Transazionale standard |
| P6 | 0* | Comparativa |
| P7 | 0* | Info zero-PPs |
| P8 | 20 | Transazionale high-intent |

*P6 e P7 non nelle top 150: P6 perché le comparative non sono nel set di selezione (solo info+trans+nav), P7 perché le pagine 0-PPs hanno score basso. Entrambi in all_classified.csv come batch separati.

## File output

| File | Contenuto |
|---|---|
| `.tmp/top150_patterns.csv` | 150 pagine selezionate con pattern assegnato |
| `.tmp/top150_patterns.xlsx` | Stesso dato, un tab per pattern + tab ragionamento |
| `.tmp/all_classified.csv` | Tutte le 777 pagine classificate |
| `00_classify_and_score.py` | Script di classificazione + scoring + pattern |

## Metriche di successo (post-deploy)

Confronto before/after (4+ settimane):
- **Primaria**: PPs per pagina (prospect qualificati)
- **Secondaria**: TR (tasso conversione PPs → clients)
- **Terziaria**: CM3 per pagina

## Prossimi step

1. ~~Classificazione intent~~ ✅
2. ~~Scoring pagine~~ ✅
3. ~~Assegnazione pattern CTA~~ ✅
4. Deploy CTA sulle 150 pagine (costanti WP → blocco Gutenberg)
5. Misurazione post-deploy (4 settimane before/after)
