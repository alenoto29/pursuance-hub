# model-box-routing Specification

## Purpose
TBD - created by archiving change add-model-box-v0. Update Purpose after archive.
## Requirements
### Requirement: Comando unico
La scatola SHALL esporre un solo punto d'ingresso `box run [--class <tipo>] "<prompt>"` (prompt anche da stdin) che stampa su stdout il testo della risposta validata ed esce con codice 0, oppure esce con codice diverso da 0 e un messaggio leggibile su stderr.

#### Scenario: Job riuscito
- **WHEN** l'utente lancia `box run --class summarize "testo"` e un tier produce un output che passa il validatore
- **THEN** stdout contiene solo la risposta e il codice di uscita è 0

#### Scenario: Classe sconosciuta
- **WHEN** l'utente lancia `box run --class inesistente "x"`
- **THEN** nessun modello viene chiamato, il codice di uscita è diverso da 0 e stderr elenca le classi disponibili

### Requirement: Indipendenza dal modello
Il codice della scatola MUST NOT contenere nomi di modelli; il modello di ogni tier, il suo eventuale ripiego e il modello router SHALL essere letti dal config, così che cambiare modello richieda solo una modifica al config.

#### Scenario: Cambio modello locale
- **WHEN** l'owner sostituisce nel config il modello T1 con un altro modello Ollama installato
- **THEN** i job successivi usano il nuovo modello senza modifiche al codice e il ledger registra il nuovo nome

#### Scenario: Ripiego del tier
- **WHEN** il modello T1 principale non è installato in Ollama
- **THEN** il tentativo T1 usa il modello di ripiego del config

### Requirement: Router locale per la classe
Quando `--class` non è indicato, la scatola SHALL chiedere a un modello router locale di scegliere una classe tra quelle del config; una scelta con confidence sotto la soglia del config MUST essere ripetuta col modello T1; una risposta fuori lista o un router non disponibile MUST portare alla classe di default del config, e il router MUST NOT scegliere tier o provider, che restano determinati dalla classe.

#### Scenario: Classe scelta dal router
- **WHEN** l'utente lancia `box run "estrai il JSON da questo testo"` senza `--class`
- **THEN** il router restituisce `extract`, il job segue la scala di `extract` e il ledger registra un tentativo `router` seguito dai tentativi del job

#### Scenario: Confidence bassa
- **WHEN** il router sceglie una classe con confidence 0,36 e la soglia è 0,5
- **THEN** la classificazione viene ripetuta col modello T1 e il ledger registra entrambi i tentativi

#### Scenario: Risposta del router non valida
- **WHEN** il router risponde con un nome che non è tra le classi
- **THEN** il job usa la classe di default del config e lo registra nel ledger

#### Scenario: Classe esplicita
- **WHEN** l'utente indica `--class judge`
- **THEN** il router non viene chiamato

### Requirement: Parametri locali espliciti
Ogni modello Ollama nel config SHALL avere `num_ctx` esplicito e ogni chiamata T1 MUST passarlo; ogni classe SHALL dichiarare `think` on/off, applicato alle chiamate T1. Un config senza `num_ctx` per un modello Ollama, o con `max_input_tokens` di una classe T1 oltre il suo `num_ctx`, MUST essere rifiutato all'avvio.

#### Scenario: num_ctx mancante
- **WHEN** il config definisce il modello T1 senza `num_ctx`
- **THEN** `box run` esce con errore di config prima di caricare qualunque modello

#### Scenario: Thinking per classe
- **WHEN** arriva un job `extract` (think off) e poi un job `personal` (think on), entrambi su T1
- **THEN** la prima chiamata a Ollama ha thinking spento e la seconda acceso

### Requirement: Numeri calcolati dal codice
Per le classi con `compute` la scatola SHALL far estrarre al modello solo i valori in JSON validato e MUST calcolare il risultato numerico con l'handler T0 deterministico indicato; il risultato restituito MUST NOT contenere numeri calcolati dal modello.

#### Scenario: Confronto tra due offerte
- **WHEN** arriva un job con `compute` che chiede quale di due offerte costa meno all'anno
- **THEN** il modello restituisce in JSON prezzi e quote estratti dal testo, l'handler calcola i totali e il confronto, e l'output riporta i numeri dell'handler

#### Scenario: Estrazione non valida
- **WHEN** il JSON estratto manca di un campo richiesto dall'handler
- **THEN** l'output è rifiutato dal validatore e il job sale di tier per l'estrazione, senza che l'handler calcoli su dati incompleti

### Requirement: Classi di job da config
Ogni classe SHALL essere definita nel config con tier di partenza, tier massimo, validatore, system prompt di al massimo 120 parole, limite di token in input; la scatola MUST rifiutare all'avvio un config con classi incomplete o con system prompt oltre il limite.

#### Scenario: System prompt troppo lungo
- **WHEN** una classe nel config ha un system prompt di 300 parole
- **THEN** `box run` esce con errore di config prima di chiamare qualunque modello

### Requirement: Scala dei tier
La scatola SHALL provare i tier in ordine T0 → T1 → T3 → T4 (in v0 non esiste T2) partendo dal tier di partenza della classe e MUST NOT superare il tier massimo della classe.

#### Scenario: Partenza dal tier più economico
- **WHEN** arriva un job di classe `classify` (start T1, max T3)
- **THEN** il primo tentativo è su Ollama locale e nessun tentativo avviene su T4

#### Scenario: Handler deterministico
- **WHEN** arriva un job di classe `extract` e l'handler T0 trova già il JSON richiesto nel testo
- **THEN** la risposta arriva senza chiamare nessun LLM e il ledger registra tier T0 con 0 token

### Requirement: Escalation solo su rifiuto o indisponibilità
La scatola SHALL passare al tier successivo solo quando il validatore rifiuta l'output o quando nessun provider del tier corrente è utilizzabile; errori di autenticazione, di formato, di policy o locali MUST fermare il job senza escalation.

#### Scenario: Validatore rifiuta
- **WHEN** T1 restituisce testo non JSON per una classe con validatore JSON
- **THEN** il tentativo è registrato come `rejected` e il job riprova sul tier successivo

#### Scenario: Errore di autenticazione
- **WHEN** l'adapter T3 riceve un errore classificato `auth`
- **THEN** il job si ferma con errore leggibile e T4 non viene chiamato

#### Scenario: Tier massimo raggiunto
- **WHEN** anche il tier massimo della classe produce output rifiutato
- **THEN** il job esce con stato `rejected`, codice diverso da 0, e stderr mostra l'ultimo output marcato come non valido

### Requirement: Tetto di token per run
La scatola SHALL sommare i token dei tentativi di un run sui tier T3–T4 (T0, T1 e router locali sono esclusi dal tetto) e MUST fermare il run con stato `budget` prima di un tentativo che, stimato, supererebbe il tetto; un prompt oltre il limite di input della classe MUST essere rifiutato prima di qualunque chiamata, senza troncamento.

#### Scenario: Escalation oltre il tetto
- **WHEN** i tentativi precedenti hanno consumato 18k token su un tetto di 20k e il prossimo tentativo stima 5k token
- **THEN** il run si ferma con stato `budget` senza fare la chiamata

#### Scenario: Modello locale illimitato
- **WHEN** un run ha già consumato 50k token su T1 con un tetto di 20k
- **THEN** il tetto non scatta per i tentativi T1 e conta solo i token dei tier cloud

#### Scenario: Prompt troppo lungo
- **WHEN** il prompt stimato supera il limite di input della classe
- **THEN** nessun modello viene chiamato e l'errore indica la dimensione e il limite

### Requirement: Claude Pro scarso
La scatola SHALL fare al massimo una chiamata T4 per run e al massimo il tetto giornaliero T4 configurato, contato dal ledger; un tentativo T4 fallito MUST NOT essere ripetuto nello stesso run.

#### Scenario: Tetto giornaliero T4 raggiunto
- **WHEN** il ledger conta già il numero massimo di chiamate T4 per oggi e un job `judge` viene rifiutato su T3
- **THEN** T4 non viene chiamato e il job esce con stato `budget` indicando il tetto T4

### Requirement: Cache su input identici
La scatola SHALL restituire dalla cache la risposta già validata per la stessa classe, la stessa versione del system prompt e lo stesso prompt normalizzato, entro il TTL, senza chiamare modelli; `--no-cache` MUST forzare una nuova esecuzione.

#### Scenario: Seconda richiesta identica
- **WHEN** lo stesso `box run --class summarize "testo"` viene lanciato due volte entro il TTL
- **THEN** la seconda risposta arriva dalla cache e il ledger registra `cached` con 0 token

#### Scenario: Output rifiutato non va in cache
- **WHEN** un job termina con stato `rejected`
- **THEN** nessuna voce di cache viene scritta

