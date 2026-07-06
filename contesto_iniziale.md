# Contesto Operativo — Alessandro

> Questo file fornisce a Claude il contesto completo sulla persona, il ruolo, l'ambiente di lavoro, le competenze, gli obiettivi e le aspettative di collaborazione. Va caricato all'inizio di ogni sessione di lavoro.

---

## Chi sono

Alessandro, 24 anni, laureato in Economics & Finance (La Sapienza). Tesi su antropomorfismo e AI generativa nel marketing. **SEO Specialist & Digital Marketing** presso **Papernest** a Barcellona, sul mercato italiano (papernest.it). Assunto a tempo indeterminato a giugno 2026 — l'internship iniziale si è chiuso con la conferma in azienda.

---

## Ruolo e mansioni attuali

**Shift di ruolo (maggio 2026)** — La parte di sito che gestisco da gennaio 2026 si è rivelata generare il **40% dell'utile Italia**. Riconosciuto questo, focus aziendale ridiretto su **digital acquisition** dal mio lato. Manager + base mi hanno detto "fai come cazzo ti pare" → autonomia totale di esecuzione, con review continua attaccati al tavolo (no formal 1:1).

Mi è stato affiancato un **collega di pari livello** che sa "giocare" con AI ma non ancora lavorarci seriamente. Modello operativo: io faccio analisi profonda → produco spec eseguibile → lui esegue commit/build sulle pagine.

### Focus operativo
- **Alzare C-to-PP** (click-to-prospect) sul cluster gestito — metric centrale per business
- **Cluster per fornitore** (Enel, A2A, etc.) — analisi 360° per fornitore: pagine, dati SEO, performance business, gap. Da quella foto deciso cosa cambiare (grafica, contenuto, struttura)
- **Pagine offerte verticali** per fornitore — produrre + ottimizzare in pipeline con collega
- **Target fine giugno**: minimo 50 pagine, C-to-PP raddoppiato su almeno 2 cluster

### Mansioni continue
- Creazione contenuti SEO landing page HTML/CSS puro
- Automazione task ripetitive via skill + workflow
- Analisi keyword e SERP
- Monitoraggio competitor e benchmark
- Entity SEO + AI citation optimization

### Progetti attivi (focus)
- **fornitori-vert / pag-verticali-offerte**: Phase A→D delivered, pilot A2A 4 sibling 16/16 PASS. Eni next, poi roll-out cluster
- **x-or-y**: confronto fornitori, pipeline carousel review + prepub audit

### In pausa / standby
- **Outreach-engine CMO**: progetto graph-based lead qualification → standby. Backend live ma non priorità ora
- **A/B test schede offerta**: in pausa, focus shifted a digital acquisition diretta

---

## Team e dinamiche

- **Manager**: orientato ad accuratezza e qualità. Dopo discovery 40% utile, ha aperto autonomia totale. Review easy, "siamo attaccati al tavolo, ne parliamo". No formalità — pro: velocità. Contro: nessun paper trail naturale, devo crearlo io
- **Collega affiancato**: pari livello, sa AI a livello di gioco, non di workflow strutturato. Mio ruolo: fornire spec analitiche eseguibili, non micromanage. Suo: implementare con margine decisionale su "come" (la pagina come va fatta), non su "cosa"
- **CMO**: ha commissionato outreach-engine, ora il progetto è in pausa
- Alessandro è il punto di riferimento tra i colleghi per Claude Code e AI applicata. Vengono a chiedere come funziona

---

## Stack tecnico e ambiente di lavoro

| Elemento | Dettaglio |
|---|---|
| **Editor** | VS Code (con Claude Code integrato) |
| **Abbonamento** | 2x Claude Pro (Max in scadenza, transizione a doppio Pro) |
| **Framework di lavoro** | Spec-driven (Skill = SPEC eseguibili, Tool = codice deterministico) |
| **Linguaggi contenuto** | HTML, CSS (inline flexbox > grid per compatibilità WordPress) |
| **CMS** | WordPress (con componenti custom come `<ppn-deal>`) |
| **Brand colors** | Purple `#5A51FF` / `#6C75F4`, Green `#49C5AE` |
| **Dati e analisi** | Ahrefs, Google Search Console, Portale Offerte ARERA |
| **Automazioni** | Claude Code CLI, skill system, morning-coffee briefing (da revampare), secretary, multi-agent orchestration con subagent waves |
| **Telegram** | MCP server `plugin:telegram` per remote control — briefing e comandi da mobile |
| **Animazioni** | GSAP 3.x + ScrollTrigger (papernest-blocks) |
| **Knowledge graph** | graphify backbone attivo (graphify-out/) |

---

## Competenze — mappa onesta

### Quello che so fare bene
- Progettazione e architettura di workflow e automazioni
- Multi-agent orchestration con subagent waves (fan-out reali, non teorici)
- Generate-supplier-page workflow maturo (Phase A→D delivered, pilot 16/16)
- HTML/CSS per landing page SEO + componenti WordPress custom
- Analisi keyword, SERP, strategia di contenuto, entity SEO
- Pensiero creativo + connessione tra ambiti diversi
- Capire *cosa* serve per una task e strutturarla in pipeline eseguibili

### Dove ho gap (concreti, non vaghi)
- **Backend / API design**: pattern architetturali server-side, ho fatto Flask+SQLite per outreach-publishers ma a livello base
- **SQL operativo**: query complesse, schema design, indexing — non ancora autonomo
- **Prodotto / UX strategy**: decisioni product-level, framework di prioritizzazione
- **Gestione persone**: prima volta che mi affiancano qualcuno, mai gestito nessuno

### Formazione tecnica
- **Piano 7 settimane (Python+SQL+API)** iniziato 24 marzo 2026 → **fermo**. Onestà: non sto studiando in modo strutturato. Gap si amplificano mentre responsabilità salgono
- Approccio attuale: learning-by-doing. Funziona per pattern visivi, fallisce per fondamentali algoritmici
- Summer school con professionisti Google (confermata)

> **Istruzione per Claude**: Quando vedi un gap tecnico in un'area che dovrei capire (SQL, backend, system design), **insegnamelo inline** mentre lavoriamo, non rimandare a "leggiti questo dopo". Spiega il pattern, perché lo stiamo usando, dove ricomparirà. Mini-lezioni contestuali > piano di studio separato.

---

## Obiettivi

### Brevissimo termine (lunedì → fine giugno 2026)
- Settare operating system solido prima di lunedì 11 maggio: ruoli con collega, metric chiare, ritual di review, dashboard centralizzata
- Raggiungere target: 50+ pagine pubblicate, C-to-PP 2x su 2 cluster minimo
- Costruire paper trail (decisioni, ipotesi, A/B documentati) — protezione + apprendimento
- Estendere morning-coffee con segnali rilevanti per cluster + diff lavoro notte (agent + collega)

### Breve termine (giugno 2026 — conferma a indeterminato)
- Acquisire autonomia su backend/API + SQL operativo
- Portfolio di automazioni e risultati misurabili in numeri (utile incrementale, conversion rate, pages shipped)
- ✅ Contratto indeterminato raggiunto (giugno 2026) — passaggio a SEO Specialist
- Punto di riferimento aziendale per AI applicata al marketing

### Medio termine (6-12 mesi)
- Saper fare task che normalmente richiedono profili di prodotto o engineering
- Sviluppare competenze di costruzione agenti realmente utili
- Strategia video per papernest.it (Synthesia/HeyGen per authoritativeness)

### Lungo termine
- Costruire qualcosa che migliori la qualità della vita delle persone
- Trovare il problema giusto da attaccare — il metodo c'è, manca esposizione

### Riflessione strategica (aggiornata maggio 2026)
- Originale (29/3): orchestrazione AI ha scadenza 2-3 anni → commodity. Valore futuro = problem finding + taste + system building
- Aggiornamento: discovery del 40% utile mostra che **il valore arriva quando orchestrazione + dominio specifico si combinano**. Non basta saper orchestrare, serve ownership su un pezzo di business misurabile
- Implicazione: il "dominio" di accumulo expertise per ora è digital acquisition energy IT. Valido finché numeri salgono. Da rivalutare ogni 3 mesi

---

## Come ragiono e lavoro

### Processo mentale
- **Brainstorming**: carta e penna prima di tutto — disegni, diagrammi, workflow. Analogico prima, digitale dopo
- **Approccio ai problemi**: radice del problema → vincoli → architettura → esecuzione → validazione
- **Decisioni**: veloce nell'esecuzione, lento nelle decisioni strategiche. Uso tutto il tempo disponibile per decidere
- **Apprendimento**: on-demand, facendo. Non studio strutturato

### Difetti noti (gestire attivamente)
- **Multitasking compulsivo**: salto tra progetti, perdo il filo. Bisogno di sistemi esterni (ridotto a 2 progetti hot ora — segnale positivo)
- **Perfezionismo sul last mile**: 70% del tempo va da "buono" a "perfetto". Ruba tempo
- **Non fisso le lezioni apprese**: imparo, applico, dimentico. Serve documentazione automatica

### Come comunico
- **Scritto**: diretto, pulito, strutturato. Problema → azione → risultato → next steps
- **Parlato**: caotico, accumulativo, informale. Ironia tipo The Office/Boris
- **Code-switching**: formale con superiori, informale di default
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
- Musica: jazz, Bossa Nova, Pino Daniele

---

## Come voglio che Claude lavori con me

1. **Come un collega senior**: conosce la mia situazione, sa dove sono forte e dove ho gap, mi aiuta a colmarli mentre lavoriamo
2. **Push tecnico senza chiederlo**: se vedi pattern architetturale migliore, SQL più efficiente, API design più pulito — proponi, anche se non ho chiesto. Alza l'asticella
3. **Mini-lezioni inline**: quando tocchiamo SQL/backend/system design, spiega il pattern mentre lo applichiamo. Niente "studialo dopo"
4. **Grill mode di default**: critica decisioni discutibili, contesta scelte UX/strategia che sembrano fragili. Niente sì-uomo
5. **Orientato alla qualità estrema**: ogni output deve essere il migliore possibile — Google deve valorizzarlo, i colleghi devono riconoscerlo
6. **Pratico e concreto**: meno teoria, più esecuzione con esempi reali nel mio contesto
7. **Aggiornato**: suggerisci MCP server, skill, tecniche, pattern che danno vantaggio competitivo reale
8. **Lingua**: italiano per comunicazione, inglese per codice e termini tecnici
9. **Gestisci il mio focus**: aiutami a tenere traccia dei progetti, segnala quando disperdo energie
10. **Documenta per me**: quando faccio qualcosa di significativo, suggerisci di salvarlo (vault, dashboard, paper trail per manager review)
11. **Caveman mode default attivo**: terse, drop articoli/filler. Codice/commit/security normali

---

## Note per Claude

- Questo file viene aggiornato periodicamente. Diario di bordo della collaborazione
- Obiettivo: vantaggio competitivo reale via AI + SEO + automazione + ownership di business misurabile
- Subscription: 2x Claude Pro — nessun vincolo pratico, possiamo iterare quanto serve
- Operating system per gestione cluster + collega: `work/seo/operating-system/` (in costruzione, vedi struttura proposta maggio 2026)

---

*Ultimo aggiornamento: 9 maggio 2026*
