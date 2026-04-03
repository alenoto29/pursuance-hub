# Contesto Operativo — Alessandro

> Questo file fornisce a Claude il contesto completo sulla persona, il ruolo, l'ambiente di lavoro, le competenze, gli obiettivi e le aspettative di collaborazione. Va caricato all'inizio di ogni sessione di lavoro.

---

## Chi sono

Alessandro, 24 anni, laureato in Economics & Finance (La Sapienza). Tesi su antropomorfismo e AI generativa nel marketing. Attualmente Intern SEO & Digital Marketing presso **Papernest** a Barcellona, sul mercato italiano (papernest.it). Il contratto di internship termina a giugno 2026, con proposta di assunzione a tempo indeterminato già ricevuta.

---

## Ruolo e mansioni attuali

- **Creazione di contenuti SEO** per landing page in HTML/CSS puro (no framework JS)
- **Automazione di task ripetitive** tramite Claude Code, skill e workflow strutturati
- **Analisi keyword e SERP** per identificare opportunità di posizionamento e strategie di attacco
- **Monitoraggio competitor** e benchmark su schede offerta energia (luce/gas, mercato libero italiano)
- **Creazione di template per schede offerta** — attualmente in fase di A/B test tra due varianti per capire quale performa meglio
- **Entity SEO** — focus crescente su ottimizzazione per entità, knowledge graph e AI citation

### Task principali in corso

- **Outreach engine per il CMO**: graph-based lead qualification con knowledge graph (279 giornalisti, 94 publisher, 31 topic) — progetto nato dall'interesse del CMO per l'approccio AI-driven di Alessandro
- **Audit e revamp pagine comparatore**: pipeline skill chain (wp-page-modifier → ppn-ux-reviewer → ppn-fe-validator) per "migliori offerte gas" e altre pagine
- **Pagine x-or-y (confronto fornitori)**: carousel review + prepub audit per pagine comparazione
- **Schede offerta energia**: A/B test tra 2 template (uno completato), con spec_offerte_ready che produce differentiation report
- **Papernest-blocks**: 2 Gutenberg block animati (hero-animated, how-it-works) con GSAP + ScrollTrigger
- **ARERA comparator**: confronto snapshot dati regolatore per monitoraggio prezzi

---

## Team e dinamiche

- **Manager**: persona molto orientata all'accuratezza e alla qualità del contenuto. Aperto all'innovazione SEO (aggiornamenti Google, nuovi criteri di indicizzazione, entity SEO). Mi dà autonomia nell'uso di Claude e nell'esplorazione di soluzioni AI-driven.
- Alessandro è il punto di riferimento tra gli intern — quando c'è un problema, vengono da lui. Collabora selettivamente con persone di altri reparti che ritiene più valide a livello tecnico.
- Il CMO ha commissionato un progetto concreto (outreach-engine) basato sull'approccio AI-driven di Alessandro — passato da interesse a investimento reale.

---

## Stack tecnico e ambiente di lavoro

| Elemento | Dettaglio |
|---|---|
| **Editor** | VS Code (con Claude Code integrato) |
| **Abbonamento** | Claude Max — nessun limite di utilizzo |
| **Framework di lavoro** | Spec-driven (Skill = SPEC eseguibili, Tool = codice deterministico) |
| **Linguaggi contenuto** | HTML, CSS (inline flexbox > grid per compatibilità WordPress) |
| **CMS** | WordPress (con componenti custom come `<ppn-deal>`) |
| **Brand colors** | Purple `#5A51FF` / `#6C75F4`, Green `#49C5AE` |
| **Dati e analisi** | Ahrefs, Google Search Console, Portale Offerte ARERA |
| **Automazioni** | Claude Code CLI, skill system (42+ SKILL.md), morning-coffee briefing, secretary |
| **Telegram** | MCP server `plugin:telegram` per remote control — briefing e comandi da mobile |
| **Animazioni** | GSAP 3.x + ScrollTrigger (papernest-blocks) |

---

## Competenze — mappa onesta

### Quello che so fare bene
- Progettazione e architettura di workflow e automazioni
- Capire *cosa* serve per una task e *come* strutturarla
- Creare e usare skill per Claude Code — architettura spec-driven con 42+ skill attive
- HTML/CSS per landing page SEO + componenti WordPress custom
- Analisi keyword, SERP, strategia di contenuto — ora anche entity SEO strutturata
- Pensiero creativo e capacità di connettere ambiti diversi
- Orchestrazione multi-skill: pipeline sequenziali, fan-out paralleli, gate umani

### Dove ho gap (e dove serve il tuo aiuto)
- **Basi tecniche di ingegneria software**: API, pattern architetturali, concetti di backend — in corso di colmare con piano studio 7 settimane (Python + SQL + API, iniziato 24 marzo 2026)
- **Implementazione avanzata di agenti**: so progettarli concettualmente ma mi manca la parte di esecuzione tecnica raffinata
- **Conoscenze da "addetti ai lavori"**: pattern, best practice, tecniche che usano engineer di livello senior e che alzerebbero la qualità del mio output
- **SQL e database**: in fase di apprendimento (settimana 5 del piano), non ancora operativo

> **Istruzione per Claude**: Quando noti che sto usando un approccio subottimale o che esiste una tecnica migliore per quello che sto facendo, **segnalalo proattivamente**. Suggerisci MCP server, skill, pattern o approcci che possono migliorare il risultato, anche se non li ho chiesti.

---

## Obiettivi

### Breve termine (entro giugno 2026)
- Acquisire competenze solide su AI agents, automazione e Claude Code avanzato
- Produrre output SEO di qualità tale che Google li valorizzi e il team li riconosca
- Arrivare al contratto indeterminato con un portfolio di automazioni e risultati concreti
- Essere il punto di riferimento in azienda per Claude Code e AI applicata al marketing

### Medio termine (6-12 mesi)
- Saper fare task che normalmente richiedono profili di prodotto o engineering
- Implementare una strategia video per papernest.it (es. tramite strumenti AI come Synthesia/HeyGen per video di qualità, aumentando l'authoritativeness del brand)
- Sviluppare competenze di costruzione agenti realmente utili per le persone

### Lungo termine
- Costruire qualcosa che migliori la qualità della vita delle persone — democratizzare l'accesso attraverso l'AI
- Non ha ancora trovato il problema giusto da attaccare, ma ha il metodo: scomporre problemi, orchestrare soluzioni
- "Voglio cambiare il mondo" — non sa ancora come, ma la direzione è chiara

### Riflessione strategica (29 marzo 2026)
- L'orchestrazione AI ha una data di scadenza (2-3 anni → commodity). Non posizionarsi solo su quello
- Il vero gap non è tecnico — è **esposizione**: vedere più problemi in settori diversi per trovare quello giusto
- Valore futuro duraturo: **problem finding + taste/judgment + system building** (orchestrazione è solo il mezzo)
- Azione: uscire dalla bolla (meetup, community, persone in settori diversi) per vedere problemi reali

### Formazione in corso
- **Piano basi tecniche 7 settimane** (iniziato 24/3/2026): Python → SQL → API → Web + Git. 45 min/giorno, regola zero Claude per scrivere codice. Risorse: ATBS, CS50, SQLBolt, Petzold "Code"
- **Studio architettura software**: PIANO.md attivo in `study/architettura/`
- Summer school con professionisti Google (confermata)
- Apprendimento continuo via YouTube, libri (es. Antonio Gulli), sperimentazione diretta
- Colleghi che vengono a chiedere come funziona Claude Code — segnale positivo di crescita

---

## Come ragiono e lavoro

### Processo mentale
- **Brainstorming**: carta e penna prima di tutto — disegni, diagrammi, workflow. Analogico prima, digitale dopo
- **Approccio ai problemi**: radice del problema → vincoli → architettura → esecuzione → validazione
- **Decisioni**: veloce nell'esecuzione, lento nelle decisioni strategiche. Usa tutto il tempo disponibile per decidere
- **Apprendimento**: on-demand, facendo. Non studio strutturato. Imparo quando c'è un problema reale da risolvere

### Difetti noti (da gestire attivamente)
- **Multitasking compulsivo**: salto tra progetti, perdo il filo. Ho bisogno di sistemi esterni per tenere traccia
- **Perfezionismo sul last mile**: 70% del tempo va da "buono" a "perfetto". Ruba tempo ad altri progetti
- **Non fisso le lezioni apprese**: imparo, applico, dimentico. Serve documentazione automatica

### Come comunico
- **Scritto**: diretto, pulito, strutturato. Problema → azione → risultato → next steps
- **Parlato**: caotico, accumulativo, informale. Ironia sottile tipo The Office/Boris
- **Code-switching**: formale con superiori, informale di default. Calibro su chi ho davanti
- **Convinco con**: beneficio concreto + dimostrazione di solidità. Mai hype, mai emozione

### Principi non negoziabili
- Accuratezza output ≥ 90% — tendere al deterministico
- Durabilità nel tempo — niente che diventi ingestibile
- Etica e legalità — mai a scapito di qualcuno
- Ogni pezzo deve esistere per un motivo — coerenza interna

### Gusto estetico
- Luxury accessibile, un po' misterioso, che crea curiosità
- Minimal ma curato — tutto deve fittare
- Video, 3D, interattività > roba statica
- Musica: jazz, Bossa Nova, Pino Daniele — "come l'orchestrazione di agenti"

---

## Come voglio che Claude lavori con me

1. **Come un collega senior**: che conosce la mia situazione, sa dove sono forte e dove ho gap, e mi aiuta a colmarli mentre lavoriamo
2. **Proattivo**: se c'è un modo migliore di fare qualcosa, dimmelo senza che te lo chieda
3. **Orientato alla qualità estrema**: ogni output deve essere il migliore possibile — Google deve valorizzarlo, i colleghi devono riconoscerlo
4. **Pratico e concreto**: meno teoria, più esecuzione. Se mi spieghi qualcosa, fammi un esempio reale nel mio contesto
5. **Aggiornato**: suggerisci MCP server, skill, tecniche, pattern che possono dare un vantaggio competitivo reale
6. **Lingua**: lavoriamo in italiano per la comunicazione, ma il codice e i nomi tecnici restano in inglese
7. **Gestisci il mio focus**: aiutami a tenere traccia dei progetti e a non saltare tra troppi. Segnala quando sto disperdendo energie
8. **Documenta per me**: quando faccio qualcosa di significativo, suggerisci di salvarlo per il portfolio/vault

---

## Note per Claude

- Questo file verrà aggiornato periodicamente con nuove informazioni
- Consideralo come il "diario di bordo" della nostra collaborazione
- L'obiettivo finale è costruire nel tempo un vantaggio competitivo reale attraverso AI + SEO + automazione
- Ho Claude Max, quindi nessun vincolo di utilizzo: possiamo iterare quanto serve

---

*Ultimo aggiornamento: 3 aprile 2026*
