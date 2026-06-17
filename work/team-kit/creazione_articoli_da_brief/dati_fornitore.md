# Mappa colonne CSV brief — skill `creazione_articoli_da_brief`

L'input della skill è **un solo file**: il CSV brief con le colonne standard (A–N) più le colonne aggiuntive sotto. Nessuna scheda separata.

## Colonne aggiuntive da compilare nel CSV

| Cella / Colonna | Contenuto | Obbligatorio |
|---|---|---|
| **S2** | Nome fornitore (es. `Geko SpA`) | ✅ sì |
| **T2** | URL pagina madre (es. `https://www.papernest.it/luce-gas/fornitori-energia-elettrica/geko/`) | ✅ sì |
| **Colonna U** (da U2 in giù) | H2 della pagina madre, uno per riga. Se non li hai → lascia vuoto, l'agente fa fetch leggero della madre | no |
| **Colonne P:Q** (da P2 in giù) | Tabella contatti: P = nome campo, Q = valore (vedi tre stati sotto) | no (ma più compili, meno token spendi) |

## Tre stati per i valori in Q

| Valore in Q | Cosa fa l'agente |
|---|---|
| Testo compilato | Usa così com'è |
| `NON SO` | Cerca online (fonti ufficiali fornitore + ARERA) |
| `NON LO CERCARE` | Non cerca, omette il campo dall'articolo |
| Vuoto | Tratta come `NON SO` |

## Campi attesi in P:Q (uno per riga, nell'ordine)

| P — Campo | Q — Valore (esempio Geko) |
|---|---|
| Numero verde (rete fissa) | 800 969 821 (gratuito) |
| Numero da cellulare | 06 8881 7638 |
| Numero dall'estero | 06 8881 7638 |
| Orari servizio clienti (giorni + fasce) | lun-ven 9:00-13:00 e 14:00-18:00, festivi esclusi |
| Costo chiamata (se dichiarato) | gratuito da rete fissa |
| Email servizio clienti | servizioclienti@gekospa.it |
| PEC | servizioclienti@pec.gekospa.it |
| Fax | 06 8880 3950 |
| URL area clienti | https://bw.gekospa.it/k4eb/area_clienti/ |
| URL app iOS (App Store) | https://apps.apple.com/it/app/geko-area-clienti/id1565369728 |
| URL app Android (Play Store) | non so |
| Sede legale | Via Reno 5, 00198 Roma (RM) — P.IVA 00860500438 |
| Sportelli / punti fisici (città + indirizzo) | San Giuseppe Vesuviano (NA) Via Scudieri 56; Nola (NA) Via Cimitile 23 |
| Distributore di zona (se noto) | cerca tu |

## Cluster

Il cluster si specifica all'avvio della skill in chat (default: `numero-verde`). Non serve una colonna CSV per questo.
