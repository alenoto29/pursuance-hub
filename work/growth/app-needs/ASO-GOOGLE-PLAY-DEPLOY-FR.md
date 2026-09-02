# ASO Google Play FR — pacchetto di deploy

Data: 28 agosto 2026  
App: `com.papernest.edlbypapernest`  
Mercato: Francia  
Target assunto: proprietari bailleurs, agenzie immobiliari e amministratori di beni. Il locataire è una parte del flusso, non il buyer.

## Decisione

Pubblicare una scheda francese più chiara e specifica, senza keyword stuffing e senza la promessa “20 EDL gratuits” negli asset Play. La modifica è una two-way door: testo e categoria sono reversibili, quindi conviene pubblicare, misurare e iterare.

La sequenza consigliata è:

1. salvare la baseline Play Console;
2. pubblicare titolo, descrizione lunga e categoria;
3. avviare un esperimento localizzato sulla sola descrizione breve;
4. applicare la variante vincente;
5. testare in seguito il primo gruppo di screenshot, senza cambiare altro;
6. controllare anche apertura, registrazione e primo état des lieux firmato, non solo gli install.

## Perché questa è la scelta più solida

- Google dichiara che titolo, descrizione, categoria, asset, qualità tecnica, rating, recensioni ed engagement contribuiscono a comprendere e ordinare un’app. Non pubblica però pesi dei campi né una formula di ranking: qualunque percentuale attribuita al titolo o alla short description va trattata come non verificata.
- I test nativi Play sono la prova causale più vicina al nostro caso: dividono il traffico reale e confrontano install/open tra controllo e variante. Google raccomanda un solo elemento per test e almeno una settimana.
- I case study Google mostrano che l’ottimizzazione può produrre lift reali, ma non sono una garanzia per EDL: Tapps riporta +20–30% di install rate dopo esperimenti iterativi; Splendid Apps +15% di acquisizioni in India, +19% in US English e +9% di ricavi complessivi. Sono evidenze aziendali, non benchmark trasferibili automaticamente.
- La nostra baseline del 10–30 luglio è debole sull’organico: 249 unique install clicks, di cui 229 da ads/referral, 20 da Explore e 0 da Play Search. Questo giustifica un intervento rapido, ma non dimostra che la descrizione lunga sia da sola la causa.

## Correzione importante rispetto al deck

Non caricare su Google Play immagini, feature graphic, titolo o short description con `20 EDL gratuits`, `20 états des lieux offerts`, `gratuit`, `free`, prezzi o sconti.

Le linee guida Play vietano riferimenti a prezzo e promozioni negli asset della scheda e indicano esplicitamente di non usare parole come “Free” nelle preview assets. Anche se i 20 crediti sono permanenti e il messaggio converte nei paid ads, la scheda standard non è il posto sicuro per comunicarlo.

Se gli asset già pronti contengono il badge `20 EDL gratuits`, vanno esportate versioni Play senza il badge prima del deploy. L’offerta può restare nei paid ads; un eventuale contenuto promozionale Play va valutato separatamente, solo se l’account è idoneo e l’offerta rispetta i requisiti dedicati.

## Metadata FR pronta da incollare

### Titolo — 27/30 caratteri

```text
États des lieux - papernest
```

Perché: conserva brand e intento principale nel campo più visibile, corregge l’accento e non aggiunge claim promozionali.

### Descrizione breve challenger — 68/80 caratteri

```text
Créez, signez et archivez vos états des lieux professionnels en PDF.
```

Perché: comunica il job completo e il target pro in una frase naturale. Non è una lista di keyword e non ripete “IA” senza spiegare il beneficio.

### Descrizione lunga — 1.700 caratteri circa

```text
Un état des lieux clair, signé et prêt à envoyer, directement depuis votre téléphone.

Pensée pour les propriétaires bailleurs, les agences et les professionnels de l’immobilier, l’app papernest vous aide à réaliser vos états des lieux d’entrée et de sortie plus simplement, sans documents papier ni ressaisie.

Gagnez du temps sur chaque bien
• Créez un état des lieux d’entrée ou de sortie.
• Avancez pièce par pièce avec une progression claire.
• Décrivez précisément le logement et son mobilier.
• Ajoutez autant de photos que nécessaire.
• Réutilisez l’état des lieux d’entrée pour préparer la sortie.
• Retrouvez automatiquement vos informations sauvegardées.

Laissez l’IA préparer le brouillon
Prenez une photo ou dictez vos observations : l’application détecte les éléments de la pièce et préremplit les descriptions. Vous gardez la main pour relire, préciser et valider chaque information.

Faites signer sur place
Recueillez la signature électronique du propriétaire, du locataire et des autres parties directement sur mobile. Une fois l’état des lieux finalisé, générez un rapport PDF clair, conforme aux exigences de la loi Alur, puis partagez-le par e-mail.

Des rapports structurés et accessibles
Retrouvez vos biens, photos, états des lieux et rapports dans votre historique. La synchronisation entre appareils et le stockage sécurisé dans le cloud facilitent le suivi de chaque dossier.

Pour qui ?
• Propriétaires bailleurs
• Agences immobilières
• Administrateurs de biens
• Professionnels de l’immobilier

Avec États des lieux par papernest, vous standardisez votre méthode, gagnez du temps sur le terrain et conservez un rapport complet pour chaque entrée et chaque sortie.
```

### Vérification Product obbligatoria prima di incollare

Confermare una sola frase: `conforme aux exigences de la loi Alur`. Il deck la usa già come promessa paid, ma per la scheda Play deve essere tecnicamente e legalmente difendibile. Se Product/Legal non la conferma, sostituire la frase con:

```text
Une fois l’état des lieux finalisé, générez un rapport PDF clair et partagez-le par e-mail.
```

## Keyword map

Google non offre un keyword field. Queste entità sono già integrate in frasi leggibili:

| Priorità | Intento | Termini coperti | Dove |
|---|---|---|---|
| P1 | Categoria | état des lieux, états des lieux | titolo, apertura, corpo |
| P1 | Momento | entrée, sortie | apertura, feature, chiusura |
| P1 | Buyer | propriétaire bailleur, agence immobilière, administrateur de biens | apertura, sezione target |
| P1 | Output | signature électronique, rapport PDF, loi Alur | short/long description |
| P2 | Metodo | pièce par pièce, photos, mobilier | feature |
| P2 | Automazione | IA, dictée, préremplissage | sezione IA |
| P2 | Parti | propriétaire, locataire | firma |
| P2 | Fiducia | historique, synchronisation, cloud sécurisé | sezione archivio |

Termini esclusi intenzionalmente:

- `gratuit/offerts`: forte intento nei dati Apple Ads, ma rischio policy su Play e potenziale traffico poco qualificato B2B;
- `modèle état des lieux`: volume web, non prova di intento store; rischia di attirare chi cerca un PDF/template e non un’app;
- `caution/dépôt de garantie`: nel deck ha generato click ma zero install in un asset e CPI molto alto in un altro;
- ripetizioni artificiali di `état des lieux`: Google vieta metadata ripetitivi e non pubblica alcuna densità ottimale.

## Categoria e tag

Categoria raccomandata: **Maison et intérieur** (`House & Home`). Google include esplicitamente il real estate in questa categoria; è più aderente di `Productivité` e mantiene coerenza con app competitor rivolte a bailleurs.

Se la strategia prodotto diventa esclusivamente software per agenzie/amministratori, riesaminare `Professionnel` (`Business`) dopo 28 giorni. Non cambiare categoria durante l’esperimento sulla short description.

Per i tag, scegliere soltanto quelli disponibili in Console e chiaramente coerenti con listing e onboarding. Non inventare tag o selezionare termini adiacenti per ottenere reach. Massimo cinque.

## Piano esperimento

### Baseline — prima di pubblicare

In Play Console:

1. `Grow users > Store performance > Conversion analysis`.
2. Filtri: France, French, default store listing, new users, ultimi 28 giorni.
3. Esportare e salvare:
   - Store listing visitors;
   - Store listing acquisitions;
   - Store listing conversion rate;
   - breakdown Search, Explore, Ads and referrals;
   - search terms visibili;
   - conversion benchmark dei peer;
   - unique user open clicks o D1 retention, se disponibile.
4. Annotare data, versione app, spend Google Ads e qualsiasi rilascio prodotto nello stesso periodo.

### Deploy iniziale

Pubblicare insieme:

- nuovo titolo;
- nuova descrizione lunga;
- categoria `Maison et intérieur`;
- support email e website verificati.

Non modificare la short description di controllo né gli asset visivi prima di creare l’esperimento. Gli asset nuovi, già pronti, restano per il Test 2 e devono prima passare il controllo `gratuit/offerts/prezzo`.

### Test 1 — short description

Tipo: esperimento localizzato FR, una sola variante.

Controllo:

```text
Réalisez vos états des lieux en quelques minutes !
```

Challenger:

```text
Créez, signez et archivez vos états des lieux professionnels en PDF.
```

Impostazioni:

- metrica primaria: `Unique user install clicks`;
- audience dell’esperimento: 50%, così il restante 50% vede il controllo corrente;
- una variante soltanto;
- confidence: 95%;
- MDE: usare il calculator Play, senza abbassarlo per forzare un risultato;
- durata: almeno 7 giorni e finché Play dichiara winner/draw; non fermare su un uplift provvisorio;
- durante il test: niente cambi a screenshot, icona, feature graphic, prezzo, paid mix o onboarding se evitabile.

Guardrail:

- unique user open clicks / D1 retention non devono peggiorare materialmente;
- monitorare registrazione e primo `credit_used`/état des lieux firmato su Android;
- se il challenger aumenta gli install ma peggiora l’attivazione, non è un vincitore di business.

### Test 2 — screenshot

Solo dopo il Test 1. Testare il primo gruppo di screenshot compliant contro l’attuale, lasciando invariato il testo. L’ipotesi B2B da verificare è: output e workflow prima dell’IA.

Ordine narrativo raccomandato:

1. `Un rapport prêt à signer`;
2. `L’IA préremplit, vous validez`;
3. `Pièce par pièce, sans rien oublier`;
4. `Signé par toutes les parties`;
5. `Entrée et sortie dans le même dossier`.

Non usare il badge `20 EDL gratuits` negli asset Play.

## KPI e criterio di successo

| Livello | KPI primario | Perché |
|---|---|---|
| Discovery | acquisizioni da Google Play Search e search terms non-brand | misura se la scheda entra davvero nella ricerca |
| Listing | unique install clicks / listing visitors | misura conversione della pagina |
| Prima qualità | unique open clicks o D1 retention | evita install vuoti |
| Attivazione | registrazioni / install Android | misura il primo passo utile |
| Valore | primi états des lieux firmati o primo `credit_used` / install | misura il job completato |
| Salute | rating FR, crash rate, ANR rate | segnali di fiducia e visibilità |

Decision rule:

- applicare il challenger solo se Play lo dichiara vincente e i guardrail non peggiorano;
- accettare `draw` come risultato valido;
- se dopo 6–8 settimane manca potenza statistica, usare la variante più chiara come default e dichiarare che il risultato è decisionale, non causale;
- riesaminare a 28 e 56 giorni le acquisizioni Search non-brand, separandole da Ads/Explore.

## Oltre il listing: ciò che realmente sostiene il ranking

1. Controllare Android Vitals. Google dichiara che crash e ANR core incidono sulla visibilità. Non scalare paid se l’app supera le bad-behavior thresholds.
2. Integrare la In-App Review API dopo il primo état des lieux firmato, non alla registrazione. Non chiedere prima “ti piace l’app?” e non sollecitare solo recensioni positive.
3. Rispondere alle recensioni FR e classificare i temi ricorrenti. Le recensioni più recenti pesano nel rating mostrato agli utenti.
4. Allineare promessa store e onboarding: l’utente deve vedere subito come iniziare un état des lieux, non una home generica.
5. Considerare una Custom Store Listing B2B solo quando il volume lo giustifica. Può essere collegata ad ad group Google Ads, ma non sostituisce la default listing e parte del traffico UAC/Play Search può non riceverla.

## Checklist di pubblicazione

- [ ] Product/Legal conferma la frase sulla legge Alur.
- [ ] Titolo 27/30 e short description 68/80 verificati in Console.
- [ ] Descrizione FR riletta da un madrelingua o Brand.
- [ ] Tutte le immagini Play sono senza `gratuit`, `offerts`, prezzi o sconti.
- [ ] Screenshot rappresentano funzioni realmente disponibili nell’app Android.
- [ ] Feature graphic mantiene il contenuto importante nella safe area centrale.
- [ ] Categoria aggiornata a `Maison et intérieur`; tag scelti solo tra quelli disponibili e pertinenti.
- [ ] Support email monitorata e website funzionante.
- [ ] Baseline 28 giorni esportata prima della modifica.
- [ ] Esperimento short description creato con un solo challenger.
- [ ] Change log con timestamp, versione, paid spend e release prodotto.
- [ ] Monitoraggio a 7, 14, 28 e 56 giorni.
- [ ] Rollback pronto: titolo, short e long description correnti salvati.

## Fonti

Fonti interne:

- `EDL - Paid creative & store keywords.pptx`, soprattutto slide 3, 17 e 19.
- `/Users/alessandro.noto/Downloads/store-performance-metrics.zip` (export Play 10–30 luglio 2026).
- `work/growth/paid-daily/DASHBOARD.md` per semantica e limiti di attribuzione.

Fonti primarie Google:

- Discovery e ranking: <https://support.google.com/googleplay/android-developer/answer/9958766>
- Best practice e policy listing: <https://support.google.com/googleplay/android-developer/answer/13393723>
- Preview asset e short description: <https://support.google.com/googleplay/android-developer/answer/9866151>
- Metadata policy: <https://support.google.com/googleplay/android-developer/answer/9898842>
- Store listing experiments: <https://support.google.com/googleplay/android-developer/answer/12053285>
- Acquisition e conversion analysis: <https://support.google.com/googleplay/android-developer/answer/9859173>
- Export search terms/performance: <https://support.google.com/googleplay/android-developer/answer/6135870>
- Categoria e tag: <https://support.google.com/googleplay/android-developer/answer/9859673>
- Custom Store Listings: <https://support.google.com/googleplay/android-developer/answer/9867158>
- Android Vitals: <https://developer.android.com/games/optimize/vitals>
- In-App Review API: <https://developer.android.com/guide/playcore/in-app-review>

Evidenza applicata:

- Tapps, store listing experiments: <https://play.google.com/console/about/tapps-casestudy/>
- Splendid Apps, store listing experiments: <https://play.google.com/console/about/splendid-casestudy/>
- Babbel, In-App Review API: <https://play.google.com/console/about/babbel-casestudy/>
