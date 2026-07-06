# email_tiers — modello di confidence email (A/B/C)

Verifica email gratis al 100% = impossibile sui domini big (catch-all `gmail.com`/`rcs.it`,
SMTP probing bloccato). Quindi NON un booleano verificato/no, ma 3 tier di confidence con
flag `confirmed`. Decisione: `vault/decisions/2026-05-29_pr-outreach-engine-standalone-free.md`.

## Tier

| Tier | Come si ottiene | confirmed | Esempio | Col R |
|---|---|---|---|---|
| **A** | Email **pubblicata dal giornalista**: author page, sito personale, bio LinkedIn/X, contatti redazione col suo nome. La fonte E la prova. | `true` | `ffubini@rcs.it` letta dalla sua pagina | `A-confirmed \| confirmed=true` |
| **B** | **Pattern dedotto** da `02_email_patterns.py` (`nome.cognome@dominio` + hint formato). Predetta, NON verificata. | `false` | `luca.veronese@ilsole24ore.com` | `B-pattern \| confirmed=false` |
| **C** | **Redazione generica** quando non c'e personale. | `false` | `redazione@money.it` | `C-redazione \| confirmed=false` |

## Regole ferree

1. **Mai inventare**: tier A solo se l'email e davvero pubblicata; tier B solo via il tool
   pattern (mai a mano). Nessuna delle tre -> giornalista escluso.
2. **Priorita scrittura**: A > B > C. Si scrive in colonna K l'email del tier piu alto trovato.
3. **confirmed**: SOLO tier A = `true`. B e C sempre `false`. Il QA gate blocca violazioni.
4. **Anti-hallucination**: l'email scritta DEVE essere tra le `email_candidates` raccolte nelle
   evidenze del candidato. Il QA gate (`04_qa_gate.py`) fallisce altrimenti.
5. **Colonna R**, mai inline in K: la cella email contiene solo l'indirizzo (AppScript la legge).

## Mappa output -> colonna R

`03_write_csv.py` scrive in R: `"{tier-label} | confirmed={true|false}"` dal best email del
candidato. Label: `A-confirmed`, `B-pattern`, `C-redazione`.
