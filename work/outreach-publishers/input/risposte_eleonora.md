**\# Domande per \[collega off-page\] — Struttura Publisher Dashboard**

**\*\*Data\*\***: 2026-03-29  
**\*\*Obiettivo\*\***: Capire il workflow attuale di outreach publisher per costruire un dashboard e un sistema di automazione che aiuti a scalare la distribuzione dei report off-page.

\---

**\#\# Contesto**

Il CMO vuole aumentare frequenza e volume: notizia fresca → report pronto in 2h → distribuito al massimo numero di publisher. Per farlo serve un sistema strutturato (dashboard \+ automazione). Queste domande servono a capire come lavori oggi, cosa funziona, cosa no, e cosa ti servirebbe — così costruisco qualcosa di utile, non un tool che poi non usi.

\---

**\#\# 1\. Publisher attuali**

**\*\*Obiettivo sezione\*\***: Mappare il database publisher esistente — quanti sono, come sono organizzati, quali sono "buoni".

1\. **\*\*Quanti publisher hai attivi oggi? E quanti nel database totale (anche dormienti)?\*\***  
  *\_Perché lo chiedo\_*: Mi serve per dimensionare il sistema. 50 publisher è diverso da 500\.  
—--  
CI SONO TRE MERCATI:  
SPAGNA ha circa 384 email di giornalisti per un totale di 151 nomi di publisher (es. El pais ha 30 email)  
ITALIA ha 275 email per un totale di 102 publishers  
FRANCIA ha 323 email per un totale di 86 publisher 

2\. **\*\*Dove tieni la lista? Excel, Google Sheet, CRM, email?\*\***  
  *\_Perché lo chiedo\_*: Devo capire il formato dati attuale e come importarli nella dashboard.  
—-  
I dati sono tutti in un Google sheet. Ci sono diverse tab, c’e\`una tab chiamta General DB per ogni mercato.

3\. **\*\*Che informazioni salvi per ogni publisher? (nome, sito, email, settore, DR Ahrefs, frequenza pubblicazione...)\*\***  
  *\_Perché lo chiedo\_*: Definisce le colonne della dashboard. Voglio partire da quello che già usi, non inventare campi nuovi.  
—-  
Fr: Média	Domaine	Authority	DR	Régions	Prénom	Nom	Titre d'emploi	Email	Email Type	Email Status	LinkedIn	"Jade LinkedIn Status  
(to update)"	 LinkedIn Status	Who contacted?	Topics related to us they talk about	Page of related articles	Main Topic	Page of recent articles	Report Sent	"Téléphone  
(only if it's public)"	Dernier contact	Il y a combien de semaines ?

IT: Periódico	Dominio	Autoridad	DR	Periodista		Email Status	Email Type	Email	Email Status	Última vez contactado	Hace cuántas semanas	Informes enviados	"Veces contactado  
(Email)"	Áreas	LinkedIn	"Status  
Oscar's LinkedIn"	LinkedIn Conversation	"Otras RRSS  
(Twitter)"	Cargo	Página artículos recientes	Tipo de medio	RD PRIO	Teléfono	Notas		Ideology 1	Ideology 2

SP: Periódico	Dominio	Autoridad	DR	Periodista		Email Status	Email Type	Email	Email Status	Última vez contactado	Hace cuántas semanas	Informes enviados	"Veces contactado  
(Email)"	Áreas	LinkedIn	"Status  
Oscar's LinkedIn"	LinkedIn Conversation	"Otras RRSS  
(Twitter)"	Cargo	Página artículos recientes	Tipo de medio	RD PRIO	Teléfono	Notas		Ideology 1	Ideology 2

4\. **\*\*Come classifichi i publisher? Hai tier (A/B/C), categorie tematiche, o altro?\*\***  
  *\_Perché lo chiedo\_*: Se hai già un sistema di scoring, lo replico nella dashboard. Se non ce l'hai, ne costruiamo uno insieme.  
—-  
I publisher li classifichiamo in base al DR del giornale. Li classidichiamo: top-tier, medium-tier e low-tier. I primi hanno DR compreso tra 70 e 100, i secondi tra 40 e 70 e low-tier hanno DR tra 0 a 40\.

5\. **\*\*Ogni quanto aggiorni la lista? Aggiungi publisher nuovi regolarmente o è abbastanza stabile?\*\***  
  *\_Perché lo chiedo\_*: Capire se serve un flusso di "onboarding nuovi publisher" nel sistema o se è statico.  
—-

É abbastanza statico. Se peró troviamo il contatto di un nuovo publisher lo carichiamo subito su general DB.

6\. **\*\*Ci sono publisher che hanno smesso di rispondere o pubblicare? Come li gestisci?\*\***  
  *\_Perché lo chiedo\_*: Serve un sistema di "stato" (attivo/dormiente/perso) per non perdere tempo a contattare chi non risponde più.  
—-

Ogni publisher ha una casella in cui viene riportato lo status della sua email. Se li contattiamo e non rispondono, vengono classificati come “not answered”, se rispondono solamente senza volere il report: “answered”, se rispondono che sono interessati e vogliono i report allora “report sent”, se dopo report sent il report viene effetticamente pubblicato allora il contatto é “converted”. Il contatto é classificato come “non existent” se ricevo un bounce rate da gmail. 

**\#\# 2\. Workflow attuale**

**\*\*Obiettivo sezione\*\***: Capire step-by-step come funziona oggi, dalla notizia al link pubblicato.

1\. **\*\*Raccontami il flusso completo: da quando trovi/ricevi una notizia a quando il publisher pubblica. Quali sono gli step?\*\***  
  *\_Perché lo chiedo\_*: Devo mappare il processo per capire dove automatizzare e dove no. 

2\. **\*\*Chi decide quale notizia lavorare? Tu, il CMO, o c'è un criterio?\*\***  
  *\_Perché lo chiedo\_*: Capire il trigger del workflow. Se è "il CMO manda un link su Slack", è diverso da "monitoro Google News ogni mattina".  
—-

Il team di offpage monitora google news ogni giorno, in particolare guarda la notizie di energia, rinnovabili, prezzo del PUN e PSV, bollette e bonus. Qualsiasi notizia riguardo l’energia puo essere usata come base per un report.

3\. **\*\*Quanto tempo impieghi dall'inizio alla fine per un singolo report? E la distribuzione?\*\***  
  *\_Perché lo chiedo\_*: Baseline per misurare se il sistema migliora qualcosa. Il target CMO è 2h totali.  
—-  
La scrittura del report puo durare da mezza giornata a tre giorni, o anche una settimana. Dipende dalla complessita dei calcoli, dalla ricerca delle fonti corrette, dalla validazione dei dati da tutto il team. Se un report è prettamente descrittivo allora ci vuole molto poco, anche poche ore.

4\. **\*\*Mandi lo stesso report a tutti i publisher o lo personalizzi per settore/testata?\*\***  
  *\_Perché lo chiedo\_*: Se personalizzi, serve una logica di matching publisher-topic nel sistema.  
–-  
Mando lo stesso report a tutti i publisher che decido di contattare.

5\. **\*\*Quanti report riesci a fare e distribuire in una settimana oggi?\*\***  
  *\_Perché lo chiedo\_*: Baseline volume attuale vs. target CMO.  
—-  
Circa un report ogni due settimane 

6\. **\*\*Ci sono step che ripeti sempre uguali e che ti fanno perdere tempo?\*\***  
  *\_Perché lo chiedo\_*: Questi sono i primi candidati per l'automazione.

—  
Cercare il contatto (l’email) del publisher è lo step che richiede piu tempo. Un altro step che richiede molto tempo è cercare l’ultima notizia che ha scritto il publisher per poter personalizzare l’email. 

**\#\# 3\. Dati e metriche**

**\*\*Obiettivo sezione\*\***: Capire cosa tracki, come, e cosa vorresti tracciare.

1\. **\*\*Tracki il tasso di risposta dei publisher? (email inviate vs. risposte vs. pubblicazioni)\*\***  
  *\_Perché lo chiedo\_*: È la metrica core. Se non la tracki oggi, è la prima cosa che costruiamo.  
—-  
Si, tengo nota di tutti i publisher che: rispondono, non rispondono, pubblicano, gosthano, non esiste l’email.

2\. **\*\*Come verifichi se un publisher ha effettivamente pubblicato il report? Manualmente o con tool?\*\***  
  *\_Perché lo chiedo\_*: Capire se serve un sistema di monitoraggio pubblicazioni (es. alert Ahrefs su backlink nuovi).  
—-  
Solitamente il giornalista ci comunica che pubblicherà il giorno x e noi controlliamo manualmente se effettivamente il report è stato pubblicato su quel sito. Solitamente usiamo questa formula→ site: sitoweb.x “papernest”. 

3\. **\*\*Hai dati su quali topic/settori funzionano meglio con quali publisher?\*\***  
  *\_Perché lo chiedo\_*: Se c'è un pattern, lo codifichiamo nella logica di matching automatico.  
—-  
No

4\. **\*\*Che metriche guardi su Ahrefs per valutare un publisher? (DR, traffico, pertinenza settoriale...)\*\***  
  *\_Perché lo chiedo\_*: Servono come criteri di scoring nella dashboard.  
—-  
DR del giornale, e pertinenza al settore energetico/economico. 

5\. **\*\*Il CMO ti chiede report periodici? Se sì, cosa vuole vedere?\*\***  
  *\_Perché lo chiedo\_*: La dashboard deve produrre i numeri che servono al CMO senza lavoro manuale extra.

—-  
Le metriche da guardare sono:  
\-answer rate/totale “email sent”  
\-report sent/totale “answered”  
\-converted/”report sent”

**\#\# 4\. Tool e canali**

**\*\*Obiettivo sezione\*\***: Mappare lo stack tecnico e i canali di comunicazione.

1\. **\*\*Con che tool mandi le email di outreach? (Gmail diretto, Mailchimp, Lemlist, altro?)\*\***  
  *\_Perché lo chiedo\_*: Se usi un tool di outreach, posso integrare la dashboard con i suoi dati. Se è Gmail diretto, devo costruire il tracking da zero.

L’unico tool è gmail 

2\. **\*\*Usi template email o scrivi ogni volta? Se hai template, me li passi?\*\***  
  *\_Perché lo chiedo\_*: I template diventano asset del sistema. Li versioniamo e li miglioriamo con i dati.  
—-  
Spesso usiamo dei template preimpostati ma dipende dal tipo di articolo che inviamo. 

Un esempio é:  
“Gentile Erminia,

Sono Teresa Monaco, redattrice di Papernest Italia. 

La contatto per condividere un’analisi appena realizzata da Papernest che penso possa interessarle, visti i suoi recenti articoli inerenti all'argomento nel giornale Rinnovabili.

Abbiamo analizzato 7 crisi geopolitiche tra il 2021 e il 2026, evidenziando un pattern molto chiaro: quando scoppia un conflitto, i prezzi dell’energia (PUN e PSV) in Italia iniziano a salire fino a raggiungere il picco circa 10 giorni dopo. L’impatto si traduce in un aumento medio di circa il 20%, con punte che superano il \+60%.

**Il materiale può essere usato come base per la scrittura di un articolo: risulta di suo interesse?**   
**Se sí, mi puó rispondere direttamente a questa email e le condivideró il materiale.**

Le propongo questa analisi in anteprima fino alla fine della settimana prossima, quando la pubblicheremo sul nostro sito.  
   
Grazie e rimango a disposizione,   
Teresa”

3\. **\*\*Ahrefs: quali funzionalità usi per l'off-page? (Content Explorer, Backlink Checker, Alert...)\*\***  
  *\_Perché lo chiedo\_*: Capire cosa posso automatizzare o replicare con le API.

4\. **\*\*GSC: lo usi per monitorare i backlink acquisiti?\*\***  
  *\_Perché lo chiedo\_*: GSC ha dati sui referring domains — potrei usarli per il tracking automatico.

5\. **\*\*Usi Slack/Teams/email per comunicare con il CMO sui progressi? Come?\*\***  
  *\_Perché lo chiedo\_*: Il dashboard potrebbe mandare update automatici nello stesso canale.

—  
Per ora no

**\#\# 5\. Contenuti e distribuzione**

**\*\*Obiettivo sezione\*\***: Capire il report come prodotto — formato, frequenza, distribuzione.

1\. **\*\*Il report DOCX che mandi ai publisher: lo scrivi tu o lo produce qualcun altro? (Io produco i DOCX con la skill off-page, ma non so come funziona il tuo flusso.)\*\***  
  *\_Perché lo chiedo\_*: Capire se il mio workflow di generazione report si integra con il tuo o è parallelo.  
—--  
Il report lo scrive il team di off page partendo da dati ufficiali elaborandoli e creando il materiale per un report che apporti valore aggiungo al giornalsita e che sia autorevole per rappresentanza di un’azienda di energia.

2\. **\*\*Mandi il report come allegato DOCX, nel corpo email, o come link?\*\***  
  *\_Perché lo chiedo\_*: Definisce il formato output del sistema automatizzato.  
—-  
Il report lo invio solo quando, alla prima email di outreach in cui chiedo alla giornalista se sia interessata all’argomento, e lei mi risponde di si, allora io mando una seconda email in cui le invio il materiale in allegato in PDF.

3\. **\*\*Fai follow-up se un publisher non risponde? Dopo quanto? Quante volte?\*\***  
  *\_Perché lo chiedo\_*: Il sistema può automatizzare i follow-up con cadenza programmata.  
—-  
Si, il follow up lo facciamo dopo due massimo tre giorni da quando inviamo la prima email di outreach.

4\. **\*\*C'è un calendario editoriale o mandi quando c'è una notizia buona?\*\***  
  *\_Perché lo chiedo\_*: Se c'è un calendario, la dashboard lo mostra. Se è opportunistico, serve un sistema di alert notizie.  
—-  
Dipende 

5\. **\*\*I publisher hanno preferenze su topic, formato, lunghezza? Le tracki?\*\***  
  *\_Perché lo chiedo\_*: Matching automatico publisher-topic nella dashboard.

—--  
No, il formato del report dipende dalla qualitá dei dati: se molto analitico allora il report avrá molti grafici e tabelle, e sará di un max di 5 pagine. Se al contrario il report é piu discorsivo allora ha un max di due/tre pagine.

**\#\# 6\. Pain point e desideri**

**\*\*Obiettivo sezione\*\***: Capire cosa non funziona oggi e cosa renderebbe il lavoro più facile.

1\. **\*\*Qual è la cosa più frustrante del workflow attuale?\*\***  
  *\_Perché lo chiedo\_*: La prima cosa che risolvo.  
—---  
Non avere risposta dai giornalisti. Sarebbe importante anche ricevere un “no non sono interessato” come risposta cosi che io posso capire capisca se a quel publisher, quel tema interessa o meno. 

2\. **\*\*Cosa ti fa perdere più tempo in assoluto?\*\***  
  *\_Perché lo chiedo\_*: Se è copiare email a mano, automatizzo. Se è trovare notizie, costruisco un feed. Dipende.

—--  
Creare il batch di giornalisti che sia giusto (cioe che i giornalsiti scelti siano effettivamente interessati al tema del report) e aggiornato.

3\. **\*\*Hai mai perso traccia di un publisher o di uno stato di outreach?\*\***  
  *\_Perché lo chiedo\_*: Se sì, il CRM publisher nella dashboard è priorità 1\.

—  
No, ma avere un CRM tracking é interessante da avere

4\. **\*\*Se potessi avere UNA cosa automatizzata, quale sarebbe?\*\***  
  *\_Perché lo chiedo\_*: Focus il primo sprint su quello che ha più impatto per te.  
—--  
Avere uno storico degli articoli che scrivono i vari giornalisti

5\. **\*\*C'è qualcosa che il CMO ti chiede che oggi fai a mano e richiede troppo tempo?\*\***  
  *\_Perché lo chiedo\_*: Se il CMO vuole un numero e tu lo calcoli a mano ogni volta, lo automatizzo nella dashboard.

—  
Si, i seguenti dati sarebbero interessanti da avere per ogni batch inviato:  
\- numero di giornalisti contattati  
\- Quanti “report sent”   
\- Quanti “converted”  
\- quanti “not answered”

**\#\# 7\. Dashboard — cosa ti servirebbe?**

**\*\*Obiettivo sezione\*\***: Co-design della dashboard. Non voglio costruire qualcosa che poi non usi.

1\. **\*\*Se apri un dashboard la mattina, quali 3-4 numeri vuoi vedere subito?\*\***  
  *\_Perché lo chiedo\_*: Definisce la homepage (KPI in alto).

2\. **\*\*Ti serve una vista "cosa devo fare oggi"? (follow-up da mandare, risposte da gestire, nuovi publisher da contattare)\*\***  
  *\_Perché lo chiedo\_*: Task list operativa vs. solo analytics. Cambia molto il design.  
—--  
Avere un tracking delle email sarebbe molto utile. Es. sapere se é il giorno in cui devo fare il follow up.

3\. **\*\*Preferisci Google Sheet (lo apri già ogni giorno) o una web app separata?\*\***  
  *\_Perché lo chiedo\_*: Se vivi già su Google Sheet, lo costruisco lì. Meno friction \= più uso.

4\. **\*\*Ti serve filtrare per settore, DR, regione, stato? Quali filtri useresti davvero?\*\***  
  *\_Perché lo chiedo\_*: Costruisco solo i filtri che usi, non 20 dropdown che nessuno tocca.  
—--  
Filtrerei per DR del giornale, topic di cui parla il giornalista

5\. **\*\*Vuoi poter aggiornare lo stato dei publisher dalla dashboard? (es. "contattato", "ha pubblicato", "non risponde")\*\***  
  *\_Perché lo chiedo\_*: Se sì, serve un flusso di scrittura bidirezionale (non solo lettura).  
—--  
si

6\. **\*\*Il CMO deve avere accesso? Se sì, deve vedere tutto o una vista semplificata?\*\***  
  *\_Perché lo chiedo\_*: Potrebbe servire una vista "executive" con solo KPI e trend, senza il dettaglio operativo.

\---

