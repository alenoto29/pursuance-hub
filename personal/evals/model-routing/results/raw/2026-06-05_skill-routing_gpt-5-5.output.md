Ecco come imposterei il lavoro prima di scrivere qualsiasi contenuto del report.

Obiettivo e angolo
- Obiettivo: quantificare quanto costa rinfrescare casa d’estate alle famiglie italiane e quali leve contano di più.
- Angoli richiesti:
  - Gradi: impatto del setpoint del termostato (es. 24°C vs 26°C vs 28°C) sui kWh e sui costi.
  - Classe energetica: differenze di consumi tra condizionatori di classi/SEER diverse e, in alternativa, tra edifici di classi energetiche diverse.
  - Paradosso “casa grande”: quando una casa più grande ma efficiente/ben climatizzata può costare meno (assoluto/per persona/per m²) rispetto a una casa piccola e inefficiente.

Domande chiave da verificare
- Per città/clima tipici italiani, di quanti kWh aumenta il consumo per ogni grado in meno di setpoint?
- Quanto pesa la classe/SEER dell’unità (split inverter vs portatili) a parità di fabbisogno?
- Come mappare la “classe energetica” dell’edificio in un parametro termico utilizzabile (UA per m², carichi interni, infiltrazioni)?
- In quali combinazioni di area, isolamento e comportamento si manifesta il “paradosso casa grande” (metrica: €/famiglia, €/m², €/persona)?
- Con quali tariffe elettriche medie estive (F1 vs F23) cambiano i risultati?

Dati e fonti da raccogliere/validare
- Clima estivo per città campione (Nord/Centro/Sud): serie orarie T esterna degli ultimi 5 anni per calcolare degree-hours/degree-days di raffrescamento. Possibili fonti: Meteostat, Copernicus ERA5-Land; per benchmark italiani: ENEA/ISPRA.
- Parametri tecnici condizionatori:
  - Range realistici di SEER/EER per split inverter per classi diffuse sul mercato; valori tipici per portatili monoblocco.
  - Fonte: banca dati EPREL (UE) e schede tecniche di marche leader.
- Parametri edificio:
  - Valori di trasmittanza equivalenti/UA per classi energetiche residenziali tipiche (G–B) e carichi interni/infiltrazioni plausibili.
  - Fonti: ENEA, CTI, letteratura tecnica italiana su edifici residenziali esistenti.
- Tariffe elettriche:
  - Prezzi kWh domestici tipici estate (monoraria e bioraria F1/F23), oneri inclusi, e range di sensibilità.
  - Fonti: ARERA, offerte mercato libero rappresentative.
- Dati di mercato opzionali (se utile all’angolo): penetrazione split vs portatili e taglie più comuni (9k/12k/18k BTU). Fonti: associazioni di settore, GfK/ANIE (se disponibili).

Metodologia di calcolo
- Modello semplificato bottom-up:
  - Cooling degree-hours per città e setpoint scelti (24/26/28°C) → fabbisogno termico Q ∝ (UA × DH) + carichi interni.
  - Ripartizione per zone raffrescate (es. solo zona giorno vs tutta casa).
  - Conversione in kWh elettrici via SEER/EER dell’unità.
  - Applicazione delle tariffe per stimare i costi.
- Scenari base:
  - Abitazioni: 60 m² (appartamento vecchio), 90 m² (medio), 140 m² (grande, recente).
  - Classi edificio: G/D/B come proxy di UA differente.
  - Condizionatori: portatile “scarso” (EER basso), split medio (A+/A++), split top di gamma.
  - Setpoint: 24/26/28°C; uso 6–10 ore/giorno, con sensibilità su ore/giorno.
  - Città: Milano, Roma, Palermo.
  - Tariffe: 0,25 / 0,35 / 0,45 €/kWh e scenario biorario (più ore in F23).
- Output numerici:
  - kWh e € per estate per scenario; costo marginale per grado di setpoint; differenze tra classi di AC; confronto tra case piccole/inefficienti e grandi/efficienti per €, €/m², €/persona.

Verifiche e sensibilità
- Validazione ordini di grandezza con esempi reali/letteratura (consumi estivi tipici per split).
- Sensibilità a:
  - ore di utilizzo giornaliere e durata ondata di calore,
  - umidità/latente (nota qualitativa o correzione semplice),
  - infiltrazioni elevate nelle case vecchie,
  - uso di portatili vs split,
  - differenze tariffarie reali del lettore.

Artefatti da produrre
- Dataset clima lavorato (degree-hours per città e setpoint).
- Tabella SEER/EER rappresentativa per categorie di AC.
- Foglio di calcolo o script per generare gli scenari e i grafici.
- Grafici:
  - Costo per estate vs setpoint (curve 24–28°C) per città.
  - Barre comparate per classe AC a parità di casa.
  - Matrici €/m² e €/persona che evidenziano il “paradosso casa grande”.
  - Waterfall del contributo di ciascuna leva (clima, setpoint, SEER, classe edificio, tariffa).

Struttura del report (bozza, senza contenuti)
- Executive summary con 3 numeri chiave e consigli pratici.
- Metodo e assunzioni in breve, con link all’appendice tecnica.
- Sezione 1: Effetto dei gradi di setpoint.
- Sezione 2: Classe energetica dell’apparecchio (split vs portatile).
- Sezione 3: Classe energetica dell’edificio.
- Sezione 4: Il “paradosso casa grande” spiegato con scenari.
- Sezione 5: Cosa può fare la famiglia media questa estate.
- Appendice tecnica: dati, formule, fonti, sensibilità.

Punti di attenzione/limitazioni da dichiarare
- Etichette energetiche UE per climatizzatori e differenze SEER/EER: usare dati EPREL aggiornati ed evitare semplificazioni eccessive.
- La classe energetica “APE” dell’edificio non mappa 1:1 sui carichi estivi: serve una proxy prudente.
- Portatili: performance molto variabile (duct singolo vs doppio).
- Umidità e comfort percepito non riducibili solo al setpoint.

Piano operativo e tempistiche
- Giorno 1: raccogliere dati clima per 3 città; predisporre calcolo degree-hours per setpoint 24/26/28.
- Giorno 2: estrarre valori SEER/EER rappresentativi da EPREL; definire UA per classi edificio da fonti ENEA/CTI.
- Giorno 3: implementare modello scenari e produrre prime tabelle/grafici; sanity check.
- Giorno 4: rifinitura, sensibilità tariffe e umidità; redazione visual definitiva; outline del testo.
- Giorno 5: scrittura, revisione e fact-check finale.

Domande per te prima di partire
- Target geografico: Italia intera? Città specifiche da privilegiare?
- Lingua finale del pezzo: italiano?
- Includiamo anche i condizionatori portatili (molto diffusi) oltre agli split?
- Interessa coprire anche consumi notturni e differenze F1/F23 in dettaglio?
- Preferisci un modello trasparente in Google Sheet o uno script (posso allegare codice e CSV)?
- C’è una deadline editoriale o vincoli di lunghezza/visual?