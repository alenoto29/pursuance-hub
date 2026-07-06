# GDPR Basis — B2B Lead Generation

## Base legale

**Articolo 6(1)(f) GDPR — Legittimo interesse**

Il trattamento dei dati è necessario per il perseguimento del legittimo interesse del titolare (Papernest) a contattare potenziali clienti B2B per proporre prodotti/servizi rilevanti per la loro attività.

## Balancing test (Art. 6(1)(f))

### Interesse del titolare
- Identificare aziende e decision maker che potrebbero beneficiare del prodotto/servizio
- Contattarli con proposte commerciali pertinenti e personalizzate

### Diritti dell'interessato
- Diritto a non essere contattato senza consenso esplicito (bilanciato da: contatto professionale B2B, non personale)
- Diritto all'oblio e alla cancellazione

### Bilanciamento
- I dati trattati sono esclusivamente professionali (nome, ruolo, email aziendale, telefono aziendale)
- I dati sono pubblicamente accessibili (LinkedIn pubblico, siti aziendali)
- Il contatto è pertinente al ruolo professionale dell'interessato
- Viene sempre fornito un meccanismo di opt-out immediato
- I dati vengono eliminati entro 90 giorni se non c'è risposta positiva

**Risultato**: L'interesse del titolare prevale, a condizione che le misure di salvaguardia siano implementate.

## Misure di salvaguardia obbligatorie

### 1. Opt-out in ogni messaggio
Ogni messaggio generato dal sistema DEVE includere:
> "Se non desideri essere contattato, rispondi 'cancellami' e provvederemo alla rimozione immediata dei tuoi dati."

### 2. Tipologia dati raccolti (whitelist)
SOLO questi dati sono raccolti:
- Nome e cognome
- Ruolo professionale / job title
- Nome dell'azienda
- Email aziendale (dominio dell'azienda, MAI @gmail, @hotmail, @yahoo, etc.)
- Telefono aziendale (centralino o diretto aziendale)
- URL profilo LinkedIn pubblico
- Settore dell'azienda
- Dimensione dell'azienda (range dipendenti, range fatturato)

### 3. Dati MAI raccolti (blacklist)
- Email personali
- Telefono personale
- Indirizzo di residenza
- Data di nascita
- Codice fiscale
- Dati bancari
- Qualsiasi dato da profili privati o accessibili solo con login

### 4. Fonti dati consentite
- Profili LinkedIn pubblici (accessibili senza login)
- Siti web aziendali (pagine "Chi siamo", "Team", "Contatti")
- Registri pubblici (Camera di Commercio, Registro Imprese)
- Google Maps / Google Business
- Directory di settore pubbliche

### 5. Fonti dati vietate
- LinkedIn con login / cookie di sessione
- Database a pagamento che non dichiarano la fonte (es. liste acquistate)
- Scraping di social media privati
- Qualsiasi fonte che richiede autenticazione

### 6. Data retention
- File in `.tmp/` con dati personali: **eliminare dopo 90 giorni** dalla creazione
- File in `output/` con dati personali: **eliminare dopo 90 giorni** se nessun follow-up positivo
- Se il lead risponde positivamente → i dati migrano nel CRM aziendale e seguono la privacy policy di Papernest
- Se il lead chiede cancellazione → eliminazione immediata da tutti i file

### 7. Registro del trattamento
Per ogni run del sistema, il log (`.tmp/orch*_log.json`) deve includere:
- Data e ora dell'elaborazione
- Numero di soggetti interessati (lead trovati)
- Fonti dati utilizzate
- Base legale applicata (sempre Art. 6(1)(f))

## Riferimenti normativi

- GDPR Regolamento (UE) 2016/679
- D.Lgs. 196/2003 (Codice Privacy italiano, come modificato dal D.Lgs. 101/2018)
- Linee guida del Garante per la protezione dei dati personali su marketing diretto
- Art. 130 D.Lgs. 196/2003 — Comunicazioni indesiderate (soft opt-in per B2B)

## Nota importante

Questo documento NON è un parere legale. Prima di avviare campagne di outreach su scala, consultare il team legal di Papernest per validare l'approccio e verificare la compliance con le policy interne.
