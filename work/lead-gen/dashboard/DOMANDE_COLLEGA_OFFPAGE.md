# Domande per [collega off-page] — Struttura Publisher Dashboard

**Data**: 2026-03-29
**Obiettivo**: Capire il workflow attuale di outreach publisher per costruire un dashboard e un sistema di automazione che aiuti a scalare la distribuzione dei report off-page.

---

## Contesto

Il CMO vuole aumentare frequenza e volume: notizia fresca → report pronto in 2h → distribuito al massimo numero di publisher. Per farlo serve un sistema strutturato (dashboard + automazione). Queste domande servono a capire come lavori oggi, cosa funziona, cosa no, e cosa ti servirebbe — così costruisco qualcosa di utile, non un tool che poi non usi.

---

## 1. Publisher attuali

**Obiettivo sezione**: Mappare il database publisher esistente — quanti sono, come sono organizzati, quali sono "buoni".

1. **Quanti publisher hai attivi oggi? E quanti nel database totale (anche dormienti)?**
   _Perché lo chiedo_: Mi serve per dimensionare il sistema. 50 publisher è diverso da 500.

2. **Dove tieni la lista? Excel, Google Sheet, CRM, email?**
   _Perché lo chiedo_: Devo capire il formato dati attuale e come importarli nella dashboard.

3. **Che informazioni salvi per ogni publisher? (nome, sito, email, settore, DR Ahrefs, frequenza pubblicazione...)**
   _Perché lo chiedo_: Definisce le colonne della dashboard. Voglio partire da quello che già usi, non inventare campi nuovi.

4. **Come classifichi i publisher? Hai tier (A/B/C), categorie tematiche, o altro?**
   _Perché lo chiedo_: Se hai già un sistema di scoring, lo replico nella dashboard. Se non ce l'hai, ne costruiamo uno insieme.

5. **Ogni quanto aggiorni la lista? Aggiungi publisher nuovi regolarmente o è abbastanza stabile?**
   _Perché lo chiedo_: Capire se serve un flusso di "onboarding nuovi publisher" nel sistema o se è statico.

6. **Ci sono publisher che hanno smesso di rispondere o pubblicare? Come li gestisci?**
   _Perché lo chiedo_: Serve un sistema di "stato" (attivo/dormiente/perso) per non perdere tempo a contattare chi non risponde più.

---

## 2. Workflow attuale

**Obiettivo sezione**: Capire step-by-step come funziona oggi, dalla notizia al link pubblicato.

1. **Raccontami il flusso completo: da quando trovi/ricevi una notizia a quando il publisher pubblica. Quali sono gli step?**
   _Perché lo chiedo_: Devo mappare il processo per capire dove automatizzare e dove no.

2. **Chi decide quale notizia lavorare? Tu, il CMO, o c'è un criterio?**
   _Perché lo chiedo_: Capire il trigger del workflow. Se è "il CMO manda un link su Slack", è diverso da "monitoro Google News ogni mattina".

3. **Quanto tempo impieghi dall'inizio alla fine per un singolo report? E la distribuzione?**
   _Perché lo chiedo_: Baseline per misurare se il sistema migliora qualcosa. Il target CMO è 2h totali.

4. **Mandi lo stesso report a tutti i publisher o lo personalizzi per settore/testata?**
   _Perché lo chiedo_: Se personalizzi, serve una logica di matching publisher-topic nel sistema.

5. **Quanti report riesci a fare e distribuire in una settimana oggi?**
   _Perché lo chiedo_: Baseline volume attuale vs. target CMO.

6. **Ci sono step che ripeti sempre uguali e che ti fanno perdere tempo?**
   _Perché lo chiedo_: Questi sono i primi candidati per l'automazione.

---

## 3. Dati e metriche

**Obiettivo sezione**: Capire cosa tracki, come, e cosa vorresti tracciare.

1. **Tracki il tasso di risposta dei publisher? (email inviate vs. risposte vs. pubblicazioni)**
   _Perché lo chiedo_: È la metrica core. Se non la tracki oggi, è la prima cosa che costruiamo.

2. **Come verifichi se un publisher ha effettivamente pubblicato il report? Manualmente o con tool?**
   _Perché lo chiedo_: Capire se serve un sistema di monitoraggio pubblicazioni (es. alert Ahrefs su backlink nuovi).

3. **Hai dati su quali topic/settori funzionano meglio con quali publisher?**
   _Perché lo chiedo_: Se c'è un pattern, lo codifichiamo nella logica di matching automatico.

4. **Che metriche guardi su Ahrefs per valutare un publisher? (DR, traffico, pertinenza settoriale...)**
   _Perché lo chiedo_: Servono come criteri di scoring nella dashboard.

5. **Il CMO ti chiede report periodici? Se sì, cosa vuole vedere?**
   _Perché lo chiedo_: La dashboard deve produrre i numeri che servono al CMO senza lavoro manuale extra.

---

## 4. Tool e canali

**Obiettivo sezione**: Mappare lo stack tecnico e i canali di comunicazione.

1. **Con che tool mandi le email di outreach? (Gmail diretto, Mailchimp, Lemlist, altro?)**
   _Perché lo chiedo_: Se usi un tool di outreach, posso integrare la dashboard con i suoi dati. Se è Gmail diretto, devo costruire il tracking da zero.

2. **Usi template email o scrivi ogni volta? Se hai template, me li passi?**
   _Perché lo chiedo_: I template diventano asset del sistema. Li versioniamo e li miglioriamo con i dati.

3. **Ahrefs: quali funzionalità usi per l'off-page? (Content Explorer, Backlink Checker, Alert...)**
   _Perché lo chiedo_: Capire cosa posso automatizzare o replicare con le API.

4. **GSC: lo usi per monitorare i backlink acquisiti?**
   _Perché lo chiedo_: GSC ha dati sui referring domains — potrei usarli per il tracking automatico.

5. **Usi Slack/Teams/email per comunicare con il CMO sui progressi? Come?**
   _Perché lo chiedo_: Il dashboard potrebbe mandare update automatici nello stesso canale.

---

## 5. Contenuti e distribuzione

**Obiettivo sezione**: Capire il report come prodotto — formato, frequenza, distribuzione.

1. **Il report DOCX che mandi ai publisher: lo scrivi tu o lo produce qualcun altro? (Io produco i DOCX con la skill off-page, ma non so come funziona il tuo flusso.)**
   _Perché lo chiedo_: Capire se il mio workflow di generazione report si integra con il tuo o è parallelo.

2. **Mandi il report come allegato DOCX, nel corpo email, o come link?**
   _Perché lo chiedo_: Definisce il formato output del sistema automatizzato.

3. **Fai follow-up se un publisher non risponde? Dopo quanto? Quante volte?**
   _Perché lo chiedo_: Il sistema può automatizzare i follow-up con cadenza programmata.

4. **C'è un calendario editoriale o mandi quando c'è una notizia buona?**
   _Perché lo chiedo_: Se c'è un calendario, la dashboard lo mostra. Se è opportunistico, serve un sistema di alert notizie.

5. **I publisher hanno preferenze su topic, formato, lunghezza? Le tracki?**
   _Perché lo chiedo_: Matching automatico publisher-topic nella dashboard.

---

## 6. Pain point e desideri

**Obiettivo sezione**: Capire cosa non funziona oggi e cosa renderebbe il lavoro più facile.

1. **Qual è la cosa più frustrante del workflow attuale?**
   _Perché lo chiedo_: La prima cosa che risolvo.

2. **Cosa ti fa perdere più tempo in assoluto?**
   _Perché lo chiedo_: Se è copiare email a mano, automatizzo. Se è trovare notizie, costruisco un feed. Dipende.

3. **Hai mai perso traccia di un publisher o di uno stato di outreach?**
   _Perché lo chiedo_: Se sì, il CRM publisher nella dashboard è priorità 1.

4. **Se potessi avere UNA cosa automatizzata, quale sarebbe?**
   _Perché lo chiedo_: Focus il primo sprint su quello che ha più impatto per te.

5. **C'è qualcosa che il CMO ti chiede che oggi fai a mano e richiede troppo tempo?**
   _Perché lo chiedo_: Se il CMO vuole un numero e tu lo calcoli a mano ogni volta, lo automatizzo nella dashboard.

---

## 7. Dashboard — cosa ti servirebbe?

**Obiettivo sezione**: Co-design della dashboard. Non voglio costruire qualcosa che poi non usi.

1. **Se apri un dashboard la mattina, quali 3-4 numeri vuoi vedere subito?**
   _Perché lo chiedo_: Definisce la homepage (KPI in alto).

2. **Ti serve una vista "cosa devo fare oggi"? (follow-up da mandare, risposte da gestire, nuovi publisher da contattare)**
   _Perché lo chiedo_: Task list operativa vs. solo analytics. Cambia molto il design.

3. **Preferisci Google Sheet (lo apri già ogni giorno) o una web app separata?**
   _Perché lo chiedo_: Se vivi già su Google Sheet, lo costruisco lì. Meno friction = più uso.

4. **Ti serve filtrare per settore, DR, regione, stato? Quali filtri useresti davvero?**
   _Perché lo chiedo_: Costruisco solo i filtri che usi, non 20 dropdown che nessuno tocca.

5. **Vuoi poter aggiornare lo stato dei publisher dalla dashboard? (es. "contattato", "ha pubblicato", "non risponde")**
   _Perché lo chiedo_: Se sì, serve un flusso di scrittura bidirezionale (non solo lettura).

6. **Il CMO deve avere accesso? Se sì, deve vedere tutto o una vista semplificata?**
   _Perché lo chiedo_: Potrebbe servire una vista "executive" con solo KPI e trend, senza il dettaglio operativo.

---

---

## 8. Domande per il CMO (da fare nel meeting)

**Obiettivo sezione**: Chiarire i punti strategici che solo il CMO può decidere.

1. **Chi scrive il report? La collega off-page, AI-assistita, o arriva già dal team home page?**
   _Perché è cruciale_: Cambia tutto il dimensionamento. Se lo scrive la collega → 3-4/mese realistici. Se AI-assistita (bozza umana + espansione AI) → 6-8/mese. Se arriva dal team HP → la collega adatta e distribuisce, potenzialmente illimitato ma dipende da altri.

2. **Qual è il target numerico reale? Quanti report/mese e quante pubblicazioni/mese?**
   _Perché è cruciale_: "Di più" non è un KPI. Serve un numero per dimensionare il sistema e misurare il successo.

3. **Publisher italiani, stranieri, o entrambi? In che proporzione?**
   _Perché è cruciale_: Publisher stranieri = lingua diversa, outreach diverso, metriche diverse. È un'estensione, non un dettaglio.

4. **Che KPI vuole vedere nella dashboard? Cosa lo farebbe dire "sta funzionando"?**
   _Perché è cruciale_: Se il CMO vuole "numero di link acquisiti", la metrica è diversa da "publisher attivi" o "tasso di pubblicazione".

5. **Budget per tool? (Ahrefs già c'è. Ma Lemlist, Hunter.io, Apify a pagamento?)**
   _Perché è cruciale_: Free tier = limiti concreti sulla scala. Se c'è budget, la pipeline cambia.

6. **Timeline: quando vuole vedere i primi risultati?**
   _Perché è cruciale_: "Dopo Pasqua" vs "entro fine aprile" vs "ieri" cambia la priorità degli sprint.

7. **Quale scenario preferisce? (presentare i due forecast sotto)**
   _Perché è cruciale_: Allinearsi subito su aspettative vs. investimento evita sorprese dopo.

| | €0-10/mese | €25/mese | €50/mese | €100/mese |
|---|---|---|---|---|
| **Tool** | Ahrefs (già attivo), free tier tutto il resto | + Hunter.io starter (200 verifiche) | + Apify pay-as-you-go | + Lemlist/Instantly (outreach dedicato) |
| **Ricerca publisher** | Manuale + web search Claude | Semi-automatica (scraping base) | Automatica (scraping + verifiche email) | Automatica + sequenze outreach |
| **Publisher trovabili/mese** | 10-15 | 20-35 | 40-60 | 80-120 |ß
| **Publisher raggiunti/report** | 8-12 | 15-25 | 30-45 | 50-80 |
| **Pubblicazioni stimate/mese** | 2-4 | 5-9 | 9-16 | 15-25 |
| **Follow-up** | Gmail manuale | Gmail manuale | Gmail + template | Sequenze automatiche |
| **Collo di bottiglia** | Distribuzione manuale, pochi publisher raggiunti | Verifiche email limitate | Outreach ancora manuale | Setup iniziale (~2 settimane) |

> **Nota**: forecast calcolati SENZA produzione report con AI. I report li scrive la collega (o il team HP). L'AI interviene solo su distribuzione, matching e outreach — non sul contenuto. Stime conservative (answer rate 15-25%, publication rate 30-40% sui rispondenti). Ahrefs non conteggiato perché già attivo.

---

## Note per me

- Portare un laptop al meeting per far vedere la `publisher_preview.html` come demo concreta
- Mostrare il framing: "automatizziamo la distribuzione, non la produzione — la qualità resta umana"
- Registrare (o prendere appunti dettagliati) — le risposte diventano i requisiti del sistema
- Dopo il meeting: aggiornare `REPORT.md` con i requisiti emersi e ri-prioritizzare la roadmap
- Le domande collega off-page (sezioni 1-7) vanno fatte SEPARATAMENTE, non nel meeting CMO
