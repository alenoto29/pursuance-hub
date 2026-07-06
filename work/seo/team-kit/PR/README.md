# PR — Skill per l'outreach

Tre skill per espandere i database giornalisti e trovare contatti email.

---

## PR Email Finder
**Cosa fa:** trova le email redazionali dei giornali Small nel DB Comuni che non hanno ancora un contatto.

**Ti serve:**
- CSV del DB Comuni (scarica da Google Sheet → File → Scarica → CSV)
- Una regione o una città

**Di' a Claude:** *"Cercami le mail dei giornali di [regione/città], allego il CSV."*

**Riceverai:** un CSV con dominio + email (o `not_found` + motivo) pronto da incollare nel DB.

---

## PR DB Expander
**Cosa fa:** trova nuovi giornali locali non ancora nel DB Comuni per una regione intera. Si ferma e ti chiede conferma prima di cercare le email — così non sprechi token su giornali che non ti interessano.

**Ti serve:**
- CSV del DB Comuni
- Nome della regione

**Di' a Claude:** *"Espandi il DB per [regione], allego il CSV."*

**Riceverai:** una lista di candidati da approvare, poi un CSV con i nuovi giornali + email pronti da aggiungere al DB.

---

## PR DB Sport Expander
**Cosa fa:** trova nuovi giornali e giornalisti sportivi italiani (sport puro + economia dello sport) non ancora nel DB calcio, per un evento specifico. Filtra automaticamente i generalisti top (Corriere, Repubblica, ecc.) e i siti con DR < 25. Si ferma e ti chiede conferma prima di cercare le email.

**Ti serve:**
- CSV del DB calcio attuale
- Nome dell'evento (es. "finale Champions League 2026")

**Di' a Claude:** *"Espandi il DB calcio per [evento], allego il CSV."*

**Riceverai:** una lista di candidati da approvare, poi un CSV con nuovi contatti pronti da aggiungere al DB.
