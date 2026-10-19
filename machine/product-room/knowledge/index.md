# Competenze del reparto

Fonti consultate il 15 ottobre 2026. Questa libreria collega metodi specialistici
al lavoro dei sette ruoli: decisioni, artefatti, failure mode e criteri di verifica.
I playbook distinguono gli insegnamenti delle fonti dalle applicazioni locali.

| Ruolo | Competenze applicate | Playbook |
|---|---|---|
| Product Lead | Esito utile, quattro rischi di prodotto, assunzioni, primo incremento | [Product](product.md) |
| UX Researcher | Bisogni reali, scelta del metodo, task non guidati, interruzione e recupero | [UX](ux.md) |
| Tech Lead | Percorso completo, contratti, alternative, reversibilità, dimensionamento | [Tech](tech.md) |
| Frontend Engineer | Componenti esistenti, stati, semantica, focus, status e prove su device | [Frontend](frontend.md) |
| Backend Engineer | Invarianti, transazioni, idempotenza, timeout, riconciliazione e autorizzazione | [Backend](backend.md) |
| QA Engineer | Risultati osservabili, prove indipendenti, regressioni e limiti delle simulazioni | [QA](qa.md) |
| Delivery/Ops | Incrementi piccoli, dipendenze, rollout/recupero, manutenzione e costi | [Delivery](delivery.md) |

[Metodo comune](shared.md): integrazione locale e parafrasata di Ponytail, con
lettura del percorso coinvolto, riuso, modifica minima completa e review concreta.
La revisione upstream è fissata a `84740e3d344b69b4a133201fa519eb37a62a2b2a`.
Licenza originale conservata in [ponytail-MIT.txt](licenses/ponytail-MIT.txt).

Ogni ruolo legge il metodo comune e il proprio playbook; le fonti ulteriori sono
consultate quando utili. I registri in `sources/` riportano URL, data di lettura,
autorità, applicazione e limiti. Non sono manuali copiati o istruzioni globali:
non sono stati installati Ponytail, hook o nuovi servizi.

Una fonte sostiene un metodo, mentre un'affermazione sul progetto richiede prove
del progetto. API, supporto browser e prezzi vanno riverificati prima di decisioni
che dipendono dal loro stato corrente. Le procedure non costituiscono addestramento
dei pesi del modello né una certificazione di competenza professionale.

[Verifica delle competenze](validation.md): sette consulti su casi sintetici,
criteri, riscontri e limiti della valutazione.
