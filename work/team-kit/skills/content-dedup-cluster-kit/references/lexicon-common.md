# Lexicon Common — Sinonimi base settore energia

DB lessicale condiviso da tutte le sub-skill (`xy`, `pvo`, `site`). Contiene sinonimi tematici energia retail italiano usati come pool di alternative quando `lexicon_suggester.py` rileva N-grammi ripetuti cross-pagina.

**Formato**: ogni voce è una riga `termine_principale -> alt1, alt2, alt3`. Lo script legge questo file come dizionario di mapping. Aggiunte/rimozioni manuali OK, mantenere `->` come separatore.

**Bootstrap**: stub iniziale curato, da espandere con `bootstrap_lexicon.py` su corpus Paisa + scan output reali.

## Prezzo / costo

prezzo bloccato -> prezzo fisso, prezzo garantito, tariffa fissa, costo immutato, costo invariato
prezzo variabile -> prezzo indicizzato, tariffa dinamica, prezzo legato al mercato, costo flessibile
risparmiare -> tagliare i costi, contenere la spesa, ridurre la bolletta, abbassare i consumi, alleggerire la spesa
conveniente -> vantaggioso, economico, competitivo, accessibile, economicamente sostenibile
costoso -> caro, oneroso, dispendioso, fuori budget
bolletta -> fattura, conto energetico, addebito mensile
costo -> spesa, esborso, importo, prezzo finale

## Fornitore / mercato

fornitore -> gestore, operatore energetico, compagnia, azienda energetica
offerta -> piano tariffario, soluzione, proposta commerciale, contratto
contratto -> accordo, sottoscrizione, attivazione
attivare -> sottoscrivere, aderire, firmare, iniziare
cambiare fornitore -> passare a, switch, fare lo switch, cambiare gestore, migrare
mercato libero -> mercato deregolamentato, libera concorrenza
mercato tutelato -> regime tutelato, tutela ARERA

## Consumi / casa

consumo -> utilizzo, fabbisogno, impiego energetico
casa -> abitazione, immobile, residenza, utenza domestica
famiglia -> nucleo familiare, household, gruppo familiare
luce -> energia elettrica, corrente, elettricità
gas -> metano, gas naturale

## Azione utente

scegliere -> selezionare, optare per, individuare, valutare, prediligere
confrontare -> mettere a paragone, comparare, valutare le differenze, analizzare
verificare -> controllare, accertare, esaminare
valutare -> ponderare, soppesare, considerare
trovare -> individuare, scovare, scoprire

## Connettori (Tier 1 — uso naturale, max 1-2 per paragrafo)

perché, quindi, infatti, inoltre, soprattutto, comunque, tuttavia

## Connettori (Tier 2 — uso medio)

secondo, rispetto a, dunque, anche se, cioè, ossia, piuttosto, nonostante

## Connettori (Tier 3 — uso sporadico per varietà)

pertanto, eppure, per esempio, infine, ovvero, non solo, in particolare, peraltro

## Bootstrap suggestions 2026-05-19

Termini frequenti estratti automaticamente. Aggiungi le alternative manualmente sotto (formato `termine -> alt1, alt2, alt3`) e sposta le righe nelle sezioni tematiche.

- quindi (75 occorrenze) -> 
- secondo (68 occorrenze) -> 
- senza (50 occorrenze) -> 
- dalla (50 occorrenze) -> 
- stato (49 occorrenze) -> 
- prima (44 occorrenze) -> 
- infatti (41 occorrenze) -> 
- sempre (41 occorrenze) -> 
- rispetto (38 occorrenze) -> 
- quanto (38 occorrenze) -> 
- parte (38 occorrenze) -> 
- tempo (38 occorrenze) -> 
- fatto (36 occorrenze) -> 
- esempio (36 occorrenze) -> 
- soprattutto (35 occorrenze) -> 
- altri (35 occorrenze) -> 
- comunque (35 occorrenze) -> 
- altro (33 occorrenze) -> 
- erano (33 occorrenze) -> 
- dunque (31 occorrenze) -> 
- legge (30 occorrenze) -> 
- proprio (30 occorrenze) -> 
- libertà (29 occorrenze) -> 
- tuttavia (27 occorrenze) -> 
- invece (27 occorrenze) -> 
- tanto (25 occorrenze) -> 
- inoltre (25 occorrenze) -> 
- aveva (25 occorrenze) -> 
- stesso (24 occorrenze) -> 
- qualche (24 occorrenze) -> 
- primo (24 occorrenze) -> 
- quasi (23 occorrenze) -> 
- molti (22 occorrenze) -> 
- italia (22 occorrenze) -> 
- verso (21 occorrenze) -> 
- realtà (21 occorrenze) -> 
- grande (21 occorrenze) -> 
- piuttosto (21 occorrenze) -> 
- sarebbe (21 occorrenze) -> 
- altre (21 occorrenze) -> 
