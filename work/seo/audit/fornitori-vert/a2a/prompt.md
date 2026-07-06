❯ ALLORA dobbiamo andare a creare una pipeline che ci possa permettere di fare un analisi a 360 gradi. l'obiettivo di questa analisi è riuscire a capire quali pagine ha   
  senso fare a livello di fornitori offerte, piu specifiche. quindi ti dico la mia idea e poi facciamo un po' di grill-me.                                                 
  intanto voglio che mi crei una cartella con un claude.md in cui metti tutte le istruzioni su queste analisi.                                                             
  poi dobbiamo capire bene se gli step a cui ho pensato, vanno bene. innanzi tutto, le pagine devono essere scelte a seconda di vari fattori come:                         
  -trade-off kw difficulty e volume                                                                                                                                        
  -riuscire a portare risultati siamo ottimi a livello di seo, che di llm mentions (anche grazie a llm-query) che a lievllo di business. e l'idea è creare due pipline,    
  la prima per fare analisi su quali pagine fare e poi la seconda per template e altre specifiche, quindi per ora concrntiamoci sull'analisi.                              
  io pensavo di darti come input:                                                                                                                                          
  -export aherefs: main kw, top 2 competitors per main kw, content gap with top 2 competitors                                                                              
  -export gsc: query export for all queries for mother page so /a2a/offerte/, export all queries that have the pattern supplier+offerte                                    
  so once u got all the data at ur disposition u are able to incrocioare tutti i dati e capire effettivamente quali pagine ha senso fare e per quelle pagine quali kw      
  attaccare, quinid se ha piu senso andare ad attaccare main kw. tendenzialmenre per fornitore vorrei fare 3/4 pagine. quindi come output quello che voglio è tu che mi    
  dici sai secondo me hai molto piu potenziale se per questo fornitore fai queste pagine.                                                                                  
  per quanto riguarda le pagine da fare, di base la scelta deve ricadere tra pagina all'interno di questa lista :                                                          
  -/fonritore/offerte/luce/                                                                                                                                                
  -/fonritore/offerte/luce/prezzo-fisso                                                                                                                                    
  --/fonritore/offerte/luce/prezzo-variabile                                                                                                                               
  -/fornitore/offerte/gas/prezzo-fisso                                                                                                                                     
  -fornitore/offerte/gas/                                                                                                                                                  
  -fornitore/offerte/gas/prezzo-variabile/                                                                                                                                 
  -fornitore/offerte/prezzo-fisso                                                                                                                                          
  -fornitore/offerte/prezzo-variabile/                                                                                                                                     
                                                                                                                                                                           
                                                                                                                                                                           
  la cartella di riferimento per queste analisi saara /Users/alessandro.noto/Desktop/pursuance-hub/work/seo/audit/fornitori-vert, quindi vai a creare file claude.md dopo che  
  finiamo sessione di grill-me, sicuramente mi sono dimenticato qualcosa ma risolviamo al 100 con grill-me ora 