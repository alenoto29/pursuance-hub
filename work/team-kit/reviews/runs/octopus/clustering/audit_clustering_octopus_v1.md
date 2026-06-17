# Audit clustering Octopus - v1

## Obiettivo
Verifica dei cluster attuali in `data/clustered/octopus_commenti_master_backup_per_cluster.md` usando `instructions/linee_guida_clustering_commenti_fornitori.md` aggiornata.

## Sintesi
Su 46 commenti nel file:

| Esito | Numero |
|---|---:|
| Cluster confermato | 34 |
| Cluster da cambiare | 11 |
| Commenti da escludere | 1 |
| Casi con confidence media/bassa pur confermati | 8 |

Nota: il commento `Tariffe e risparmio 12` contiene riferimento a `Wattene.it`, quindi secondo policy va escluso prima di sentiment e formula.

Distribuzione attuale:

| Cluster | n attuale |
|---|---:|
| Tariffe e risparmio | 12 |
| Assistenza e cambio tariffa | 14 |
| App, bolletta e digitale | 4 |
| Attivazione e cambio fornitore | 8 |
| Reputazione e trasparenza | 8 |

Distribuzione consigliata dopo audit, escluso `Wattene.it`:

| Cluster | n consigliato |
|---|---:|
| Tariffe e risparmio | 10 |
| Assistenza e cambio tariffa | 17 |
| App, bolletta e digitale | 1 |
| Attivazione e cambio fornitore | 4 |
| Reputazione e trasparenza | 13 |

## Commenti da cambiare o escludere

| ID locale | Autore | Cluster attuale | Cluster consigliato | Esito | Confidence | Secondario | Motivo |
|---|---|---|---|---|---|---|---|
| T2 | robertogl | Tariffe e risparmio | Assistenza e cambio tariffa | cambierei | alta | Tariffe e risparmio | Dice che i prezzi sono bassi ma il `grosso vantaggio` è cambiare offerta via WhatsApp. |
| T4 | Bebebebeh | Tariffe e risparmio | Reputazione e trasparenza | cambierei | media | Tariffe e risparmio | Il tema economico serve a criticare trasparenza/IVA verso clienti privati. |
| T6 | beerIsNotAcrime | Tariffe e risparmio | Assistenza e cambio tariffa | cambierei | alta | Tariffe e risparmio | Episodio principale: richiesta di passaggio a nuova tariffa attivata dal mese successivo. |
| T12 | caribba | Tariffe e risparmio | escluso | escluderei | alta | n/d | Riferimento a `Wattene.it`, da rimuovere secondo policy dataset. |
| A14 | maxblack72 | Assistenza e cambio tariffa | Tariffe e risparmio | cambierei | media | Assistenza e cambio tariffa | Commento breve: beneficio concreto è l'offerta Intelligent Octopus che fa risparmiare; servizio clienti è supporto. |
| D2 | Tapiocapioca | App, bolletta e digitale | Reputazione e trasparenza | cambierei | alta | Tariffe e risparmio | Non parla di app/digitale; parla di affidabilità, niente sorprese e assenza di fregature. |
| D3 | Last_Dot3125 | App, bolletta e digitale | Assistenza e cambio tariffa | cambierei | alta | App, bolletta e digitale | Il beneficio distintivo è il cambio tariffa senza storie; bollette chiare è secondario. |
| D4 | LogicalCricket8730 | App, bolletta e digitale | Assistenza e cambio tariffa | cambierei | media | App, bolletta e digitale; Tariffe e risparmio | Prima evidenza concreta: servizio clienti con persone vere su WhatsApp; account/consumi e costi sono secondari. |
| C1 | Madfred100 | Attivazione e cambio fornitore | Tariffe e risparmio | cambierei | alta | Attivazione e cambio fornitore | Il passaggio è contesto; il motivo principale è risparmio stimato di 9 euro/mese. |
| C2 | Yuppiduuu | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | bassa | Assistenza e cambio tariffa; Tariffe e risparmio | Non descrive processo di switch; valuta Octopus in generale pur avendo cambiato per prezzo ENI. |
| C4 | BRNRDCVL | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | media | Attivazione e cambio fornitore | `Passato a loro` è solo contesto; il focus è giudizio generale positivo dopo due anni. |
| C5 | Interesting_Plant173 | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | alta | n/d | Focus su chiamate spam post-switch, quindi pratica/reputazione, non attivazione. |

## Dettaglio completo

| ID locale | Autore | Cluster attuale | Cluster consigliato | Esito | Confidence | Secondario | Motivo |
|---|---|---|---|---|---|---|---|
| T1 | Zackio9 | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | n/d | Focus su risparmio rispetto a prima. |
| T2 | robertogl | Tariffe e risparmio | Assistenza e cambio tariffa | cambierei | alta | Tariffe e risparmio | `Grosso vantaggio` = cambio offerta via WhatsApp. |
| T3 | Francescollo | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Assistenza e cambio tariffa | Prezzo bloccato competitivo, assistenza veloce secondaria. |
| T4 | Bebebebeh | Tariffe e risparmio | Reputazione e trasparenza | cambierei | media | Tariffe e risparmio | Critica di trasparenza su tariffe ex IVA. |
| T5 | Unbundle3606 | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Reputazione e trasparenza | Focus su prezzi buoni/non stracciati; TrustPilot è supporto al confronto. |
| T6 | beerIsNotAcrime | Tariffe e risparmio | Assistenza e cambio tariffa | cambierei | alta | Tariffe e risparmio | Cambio tariffa richiesto e attivato è l'episodio centrale. |
| T7 | janeshep | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Assistenza e cambio tariffa | Cita ottimi prezzi e ottimo servizio; tengo il primo tema concreto. |
| T8 | obyboby | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Assistenza e cambio tariffa | Commento multi-tema, ma nasce da risparmio per più utenze/familiari. |
| T9 | NoNerve7182 | Tariffe e risparmio | Tariffe e risparmio | confermo | media | Assistenza e cambio tariffa | Prezzi e servizio clienti sono entrambi forti; tengo prezzo come primo tema. |
| T10 | PulsarAndBlackMatter | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | n/d | Focus su prezzi più bassi e confronto 30% con vecchio gestore. |
| T11 | ZimmerFrey | Tariffe e risparmio | Tariffe e risparmio | confermo | alta | n/d | Focus su gas meno della metà. |
| T12 | caribba | Tariffe e risparmio | escluso | escluderei | alta | n/d | Riferimento a `Wattene.it`. |
| A1 | Durton24 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Servizio clienti impeccabile + cambio offerta via WhatsApp. |
| A2 | ElGatoCitrico | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Assistenza rapida/chiara e possibilità aggiornamento tariffa. |
| A3 | Unbundle3606 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Nuove tariffe applicate via messaggio WhatsApp. |
| A4 | Trixpr | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Offerta migliorativa attivata tramite assistenza. |
| A5 | Gattamelat4 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Grande vantaggio = cambiare tariffa in 2 minuti. |
| A6 | Outrageous-Stop4366 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | n/d | Assistenza telefonica ottima. |
| A7 | _crisz | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | n/d | Errore intercettato/proattivamente comunicato via email. |
| A8 | AcceptableAd789 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | App, bolletta e digitale | Cambio tariffa, assistenza, problema bollette riconosciuto e sconto. |
| A9 | Hungry-Long-4578 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | n/d | Focus dichiarato su servizio clienti e cambi tariffa multipli. |
| A10 | Alkeiros | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Tariffe e risparmio | Assistenza via WhatsApp + aggiornamento tariffa gratis. |
| A11 | urania1894 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | n/d | Mancata risposta WhatsApp è tema assistenza. |
| A12 | Druido_LifeStyle | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | Reputazione e trasparenza | Chiarezza/trasparenza ma focus operativo su adeguamento tariffa tramite servizio clienti. |
| A13 | Lalli928 | Assistenza e cambio tariffa | Assistenza e cambio tariffa | confermo | alta | App, bolletta e digitale | Fatturazione errata, conciliazione e risposte assistenza non utili. |
| A14 | maxblack72 | Assistenza e cambio tariffa | Tariffe e risparmio | cambierei | media | Assistenza e cambio tariffa | Offerta auto elettrica che fa risparmiare è il beneficio concreto. |
| D1 | cicababba | App, bolletta e digitale | App, bolletta e digitale | confermo | alta | Assistenza e cambio tariffa; Tariffe e risparmio | App, tracking fatture/consumi e gestione online sono il focus. |
| D2 | Tapiocapioca | App, bolletta e digitale | Reputazione e trasparenza | cambierei | alta | Tariffe e risparmio | Nessun tema app; focus su affidabilità, niente sorprese/fregature. |
| D3 | Last_Dot3125 | App, bolletta e digitale | Assistenza e cambio tariffa | cambierei | alta | App, bolletta e digitale | Cambio tariffa senza storie è il beneficio distintivo. |
| D4 | LogicalCricket8730 | App, bolletta e digitale | Assistenza e cambio tariffa | cambierei | media | App, bolletta e digitale; Tariffe e risparmio | Persone vere su WhatsApp e servizio clienti sono il primo tema concreto. |
| C1 | Madfred100 | Attivazione e cambio fornitore | Tariffe e risparmio | cambierei | alta | Attivazione e cambio fornitore | Passaggio motivato dal risparmio stimato. |
| C2 | Yuppiduuu | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | bassa | Assistenza e cambio tariffa; Tariffe e risparmio | Valutazione generale positiva, non processo di cambio. |
| C3 | CapitalistFemboy | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | alta | Assistenza e cambio tariffa | Voltura in due minuti e rimborso costi gas. |
| C4 | BRNRDCVL | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | media | Attivazione e cambio fornitore | `Passato a loro` è contesto; giudizio generale dopo due anni. |
| C5 | Interesting_Plant173 | Attivazione e cambio fornitore | Reputazione e trasparenza | cambierei | alta | n/d | Tema principale: chiamate spam. |
| C6 | Historical-Brick-839 | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | media | Reputazione e trasparenza | Call-to-action di switch: `Cambia subito`. |
| C7 | Riccetto86 | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | media | n/d | Call-to-action di switch: `Cambia oggi`. |
| C8 | deRTIST | Attivazione e cambio fornitore | Attivazione e cambio fornitore | confermo | alta | Tariffe e risparmio | Attivazione con meno frizioni è esplicita. |
| R1 | esattoredelletasse | Reputazione e trasparenza | Reputazione e trasparenza | confermo | bassa | n/d | Giudizio generale brevissimo. |
| R2 | Andrexplorer | Reputazione e trasparenza | Reputazione e trasparenza | confermo | bassa | n/d | Esperienza generale e nessun problema. |
| R3 | 27_Jack_27 | Reputazione e trasparenza | Reputazione e trasparenza | confermo | alta | n/d | Dubbio su claim rinnovabile/green. |
| R4 | theitalianpastaboi | Reputazione e trasparenza | Reputazione e trasparenza | confermo | bassa | n/d | Giudizio generale e consiglio. |
| R5 | Internal_Somewhere22 | Reputazione e trasparenza | Reputazione e trasparenza | confermo | bassa | n/d | Giudizio generale brevissimo. |
| R6 | TantoSugo | Reputazione e trasparenza | Reputazione e trasparenza | confermo | alta | n/d | Migliore/onesto dopo confronto generale. |
| R7 | MICSme | Reputazione e trasparenza | Reputazione e trasparenza | confermo | alta | n/d | Rumore ESG/greenwashing ma valutazione generale del provider. |
| R8 | Big_Piano_3920 | Reputazione e trasparenza | Reputazione e trasparenza | confermo | alta | n/d | Miglior fornitore, cliente storico. |

## Pattern emersi
1. Molti commenti Octopus usano il prezzo come contesto ma il vantaggio distintivo è il cambio tariffa via WhatsApp: questi vanno in `Assistenza e cambio tariffa`.
2. `Bollette chiare` non basta per `App, bolletta e digitale` quando il cuore è cambio tariffa o assistenza.
3. `Sono passato a Octopus` non basta per `Attivazione e cambio fornitore`: serve descrizione del processo o call-to-action di switch.
4. Commenti su `Wattene.it` vanno esclusi prima di clustering/sentiment/formula.
5. I commenti generali molto brevi restano in `Reputazione e trasparenza` con confidence bassa, perché il tema è percezione complessiva.
