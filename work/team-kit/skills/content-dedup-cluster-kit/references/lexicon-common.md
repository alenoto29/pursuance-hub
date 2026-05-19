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
