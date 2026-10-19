# Team · competenze v0

Data: 2026-10-19 · Stato: **bozza, prima passata**. Non modifica Studio (`agent-workspace/workers/`) né `product-room/`. Diventa reale con una change OpenSpec dedicata.

Fonte competenze: [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents) (MIT, letto il 2026-10-19, 329 profili). Ruoli e caratteri: [VISION.md § Il team](VISION.md).

## Principio

- **Pochi ruoli, tanta competenza.** Ogni figura assorbe più profili agency-agents. Il consiglio a 8 voci costa già 21–36 chiamate (problema U3): meno voci = meno token.
- **Persona ≠ competenza.** Il carattere viene dalla visione (CMO mezzo pazzo, CTO ferreo…). Da agency-agents prendiamo solo i *metodi*: checklist, workflow, metriche. Non incolliamo i profili interi (1–2k parole l'uno).
- **Competence pack corto**, come già fa `product-room/knowledge/*.md`: 200–400 parole per ruolo, il resto come fonte da consultare.

## Il team: IO + 6 figure

Gli 8 colleghi attuali di Studio confluiscono qui (colonna «Assorbe da Studio»).

| Figura | Carattere | Missione | Assorbe da Studio | Competenze da agency-agents |
|---|---|---|---|---|
| **IO** · Alessandro | — | Direzione, decisioni importanti, veto | — | — |
| **Segretaria** · Chief of Staff | ordinata, discreta, ti conosce | Filtra il rumore, tiene agenda e memoria, sa chi sei e cosa vuoi. Smista le idee del mattino alla figura giusta | `secretary` | `specialized-chief-of-staff`, `project-management-meeting-notes-specialist`, `zk-steward` (memoria a note atomiche), `personal-growth-mentor` (obiettivi, accountability) |
| **CPO** | composto, organizzato, ligio, duttile, simpatico | Trasforma un'idea in esperimento con scope, criterio di successo e criterio di stop. Tiene il portafoglio progetti | `product`, `ux`, `delivery` | `project-management-experiment-tracker`, `project-management-studio-producer`, `project-management-project-shepherd`, `product-sprint-prioritizer`, `specialized-workflow-architect`, `product-feedback-synthesizer` |
| **CTO** | controllore, manutentore, ferreo | Costruisce e mantiene la macchina. Possiede «la scatola» (routing modelli, quote, costi) e la qualità | `tech`, `backend`, `frontend`, `qa` | `engineering-multi-agent-systems-architect`, `engineering-minimal-change-engineer`, `engineering-sre`, `engineering-finops-engineer` (budget token), `engineering-autonomous-optimization-architect` (guardrail di costo), `testing-reality-checker`, `engineering-code-reviewer`, `automation-governance-architect` |
| **CMO** | creativo, ondivago, mezzo pazzo, veloce, people person | Porta le cose fuori: canali, contenuti, crescita, vendita | — | `marketing-growth-hacker`, `marketing-content-creator`, `marketing-social-media-strategist`, `marketing-short-video-editing-coach`, `marketing-tiktok-strategist`, `marketing-instagram-curator`, `paid-media-creative-strategist`, `sales-offer-lead-gen-strategist`, `specialized-pricing-analyst` |
| **CCO** · Chief Creative Officer | pura follia, un pazzo magnifico, intuizione | Genera le opzioni che nessuno propone. Fa l'avvocato del diavolo contro il consenso del gruppo | — | `design-whimsy-injector`, `design-visual-storyteller`, `academic-narratologist`, `design-image-prompt-engineer`, `specialized-strategy-duel-agent` (contro-mossa strategica) |
| **CRO** · Chief Research Officer | — (da definire) | Ricerca vera delle tendenze: cosa attrae le persone, che emozioni muovono, perché. Dice cosa provare e quale esito cambierebbe la decisione | — | `product-trend-researcher`, `research-synthesist`, `academic-psychologist` (emozioni, motivazione), `marketing-x-twitter-intelligence-analyst`, `product-behavioral-nudge-engine`, `specialized-business-strategist` |

## Modo di operare (bozza)

1. **Mattino:** IO scrive l'idea in modo grezzo («rega oggi ho pensato a…»).
2. **Segretaria:** la mette in contesto (memoria, progetti aperti) e la passa al CPO.
3. **CPO:** la trasforma in brief di esperimento, con un tetto di ore e di € e un criterio di stop.
4. **Consiglio corto:** CRO (evidenze), CCO (alternativa folle), CTO (fattibilità e costo), CMO (come arriva alle persone). Una voce ciascuno, un round.
5. **IO decide.**
6. **Esecuzione:** CTO o CMO; la Segretaria aggiorna la memoria con quello che si è imparato.

## Strumenti per ruolo

- **CRO → [Agent-Reach](https://github.com/Panniantong/Agent-Reach)** (MIT): lettura e ricerca su YouTube (sottotitoli via yt-dlp), Reddit, X, Instagram, LinkedIn, RSS e web. Instagram e X usano la sessione/cookie di un account loggato: usare **account dedicati alla ricerca**, non quelli personali. TikTok non è supportato direttamente.

## Primo lavoro del sistema [A 2026-10-19]

Non un progetto per fare soldi. Il sistema impara chi è Alessandro solo se lavora davvero, quindi parte da:
1. **sé stesso:** CTO e CPO costruiscono runtime, scatola del routing e memoria;
2. **le giornate vere di Alessandro:** idee del mattino, Papernest growth, decisioni personali.

Il clipping e gli altri progetti partono quando il sistema c'è. Il lavoro fatto finora sul clipping resta lì.

## Runtime: la «città» è nostra [A 2026-10-19]

StarNet è MIT con sorgente pubblico (in parte derivato da Hermes, Nous Research, MIT). Nessuna adozione intera: **porting selettivo** dei pezzi utili nella nostra città, con attribuzione in un NOTICE. Prima uno spike per vederlo girare e scegliere i pezzi.

## Decisioni aperte

- Carattere del CRO (la visione non lo dà).
- Cosa resta delle 4 figure tecniche di Studio: confluiscono nel CTO (proposta), oppure restano «squadra» chiamabile dal CTO.
- Quali moduli StarNet portare (dopo lo spike).
- Dove vive la memoria condivisa «chi è Alessandro»: deve restare nel repo, in formato portabile.
