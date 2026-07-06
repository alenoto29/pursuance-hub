# Dashboard Lead Generation — Report Architetturale

**Data**: 2026-03-26
**Stato**: Preview approvata, pronta per implementazione

---

## Decisione architetturale

**Stack scelto**: Google Sheets (backend) + Google Apps Script Web App (frontend)

| Requisito | Soluzione |
|-----------|-----------|
| Link unico condivisibile | Apps Script web app con URL fisso |
| 3 pagine navigabili | HTML unico con radio gate (CSS-only) + bottom nav mobile |
| Dati persistenti | Google Sheets = database, backup automatico Google |
| Sales aggiorna status | Dropdown → salva su Sheet via Apps Script |
| Pipeline auto-update | Python (`gspread`) appende lead al Sheet a fine run |
| Stile Papernest | HTML/CSS puro, stesso design system dei tool esistenti |
| Privacy | Deploy "Anyone within Workspace" (auth Google) |
| Stabilità nel tempo | Infrastruttura Google, zero server da mantenere |

---

## Struttura dashboard: 3 pagine

### 1. Welcome (Home)
- Hero gradient navy con branding Papernest
- 4 KPI live: Lead Attivi, Qualificati, Tasso Conversione, Da Contattare
- Funnel di conversione: Trovati → Contattati → In attesa → Convertiti
- 2 card cliccabili per navigare a Lead Attivi e Storico

### 2. Lead Attivi
- **Filtri**: Prodotto, Qualificato (si/no), Score BANT, Settore ATECO, Regione, Azienda (ricerca testo)
- **Colonne**: Nome (+ ruolo), Azienda (+ settore + regione), BANT Score, ICP Score, Qualificato (+ motivo), Email, Telefono, Messaggio per Sales (espandibile a 5 blocchi)

### 3. Storico
- **Filtri**: Prodotto, Data inizio/fine (calendario fino al 2028), Azienda, Nome, Status
- **Colonne**: Data, Nome (+ ruolo), Azienda (+ settore + regione), Score, Status (dropdown editabile), Email, Telefono, Prodotto, Note
- **Status possibili**: Non contattato, In attesa, Convertito, Non interessato, Altro

---

## Condizioni non negoziabili (pre-lancio)

| # | Cosa | Perche |
|---|------|--------|
| 1 | Auth Google Workspace (non "anyone with link") | GDPR Art. 32 — dati personali esposti senza auth non e misura adeguata |
| 2 | Sanitizzazione XSS (`textContent`, mai `innerHTML`) | Input sales (note, status) potrebbe contenere markup malevolo |
| 3 | Feedback salvataggio (toast "Salvato") | Senza conferma visiva il sales clicca piu volte |
| 4 | Integrazione pipeline → Sheet (Python `gspread`) | Gap architetturale: come arrivano i dati dall'Excel al Google Sheet |

---

## Migliorie pianificate (post-lancio)

| Priorita | Cosa | Effort | Impact |
|----------|------|--------|--------|
| 1 | Loading spinner su cold start | Basso | Alto |
| 2 | Audit log (chi cambia cosa/quando) | Basso | Alto |
| 3 | Retention automatica 90gg (trigger GDPR) | Basso | Alto |
| 4 | LockService per scritture concorrenti | Basso | Medio |
| 5 | Funnel conversione nella welcome (CSS puro) | Medio | Alto |
| 6 | Paginazione server-side (50 righe/pagina) | Medio | Alto |
| 7 | Layout card su mobile (@media 768px) | Medio | Medio |
| 8 | Ricerca testuale libera | Medio | Medio |
| 9 | Export CSV con un click | Basso | Medio |
| 10 | Sync codice su Git con `clasp` | Basso | Medio |
| 11 | Deploy da account Google condiviso | Basso | Medio |

---

## Limiti di scala

| Lead totali | Performance | Azione |
|-------------|-------------|--------|
| < 1.000 | Fluida | Nessuna |
| 1.000 - 5.000 | Serve paginazione | Implementare paginazione server-side |
| 5.000+ | Timeout Apps Script | Migrare a Supabase (PostgreSQL + auth + REST) |

Con 30-80 lead/run e run mensili: ~300-1.000 lead dopo 12 mesi. Sistema tranquillo per 2+ anni.

---

## Rischi identificati

| Rischio | Severita | Mitigazione |
|---------|----------|-------------|
| Bus factor = 1 | Alta | `clasp` sync + documentazione |
| Nessun backup oltre version history Sheets | Media | Trigger settimanale export XLSX su Drive |
| Nessun monitoring | Media | Trigger orario che verifica doGet + email alert |
| Status "Opt-out richiesto" mancante | Media | Aggiungere come opzione status per compliance GDPR |
| Race condition su status (2 sales simultanei) | Media | LockService in Apps Script |
| Cold start 2-5s percepito come bug | Bassa | Loading spinner inline |

---

## Review strutturale (check finale)

| Check | Risultato |
|-------|-----------|
| HTML valido | PASS |
| CSS consistente (palette Papernest) | PASS |
| Navigazione radio gate (3 pagine) | PASS |
| Responsive (768px + 480px + bottom nav mobile) | PASS |
| Sicurezza (XSS statico) | PASS |
| Cross-browser | PASS |
| Performance (~52KB, no deps) | PASS |
| Isolamento dalla pipeline | PASS |

---

## File della dashboard

```
work/seo/lead-gen/dashboard/
├── REPORT.md       ← questo file
└── preview.html    ← preview statica con dati fittizi (6 lead attivi + 7 storico)
```

## Prossimi passi

1. Creare Google Sheet con schema colonne definito (2 fogli: lead_attivi, storico)
2. Scrivere Apps Script backend (~100 righe): doGet, doPost, read/write
3. Portare il frontend preview.html in Apps Script (adattare per dati dinamici)
4. Scrivere connettore Python `gspread` come step post-pipeline
5. Testing con dati reali dal primo run della pipeline
