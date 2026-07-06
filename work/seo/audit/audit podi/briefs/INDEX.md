# INDEX — Brief Revamp 8 Pagine Podi Papernest

**Data**: 23 marzo 2026
**Stato**: Brief completati, in attesa di dati offerte + expert picks da Alessandro

---

## Quick Reference

| # | File | Pagina | Priorità | Fix urgenti |
|---|------|--------|----------|-------------|
| 01 | [brief_01_offerte-luce-6kw.md](brief_01_offerte-luce-6kw.md) | offerte-luce-6kw | **URGENTE** | Typo "kWG" → "kW" in title + H1 + body |
| 02 | [brief_02_offerte-gas-placet.md](brief_02_offerte-gas-placet.md) | offerte-gas-placet-convenienti | **ALTA** | Ex non-indicizzata, title 67 char, nessuna FAQ |
| 03 | [brief_03_offerte-lavoratori.md](brief_03_offerte-lavoratori.md) | offerte-piu-convenienti-lavoratori | **ALTA** | Title 87 char (!), ex non-indicizzata |
| 04 | [brief_04_offerte-dual.md](brief_04_offerte-dual.md) | offerte-dual-convenienti | **ALTA** | Wekiwi "non disponibile" in expert picks |
| 05 | [brief_05_servizi-clienti.md](brief_05_servizi-clienti.md) | migliori-servizi-clienti-fornitori | **MEDIA-ALTA** | H1 senza anno "2026", title 78 char |
| 06 | [brief_06_offerte-luce-placet.md](brief_06_offerte-luce-placet.md) | offerte-luce-placet-economiche | **MEDIA** | Title 71 char, "3" limita percezione |
| 07 | [brief_07_offerte-luce-convenienti.md](brief_07_offerte-luce-convenienti.md) | offerte-luce-piu-convenienti-mercato-libero | **MEDIA** | Title 73 char, descrizioni podi DUPLICATE |
| 08 | [brief_08_offerte-gas-mercato-libero.md](brief_08_offerte-gas-mercato-libero.md) | offerte-gas-mercato-libero-convenienti | **BASSA** | Title 77 char, Engie duplicata podi/expert |

---

## Cosa manca per procedere

### Da Alessandro:
1. **Dati offerte aggiornati** per ogni pagina (nomi, prezzi, fornitori)
2. **Expert picks** (3 offerte per pagina)
3. **Conferma indicizzazione** delle 2 pagine ex-non-indicizzate (gas-placet, lavoratori) via GSC

### Placeholder nei brief:
- `[DATI OFFERTE - DA FORNIRE]` → sostituire con offerte reali
- `[EXPERT PICKS - DA FORNIRE]` → sostituire con 3 offerte per pagina

---

## Fix cross-pagina (da applicare a TUTTE le 8 pagine)

| Fix | Pagine coinvolte | Tipo |
|-----|-------------------|------|
| Aggiungere schema FAQPage JSON-LD | Tutte e 8 | Schema markup |
| Fix H3 hero orfani (prima dell'H2) | 6/8 pagine | Heading hierarchy |
| Aggiungere internal linking cross-cluster | Tutte e 8 | Internal linking |
| Aggiornare "Ultima modifica" alla data di revamp | Tutte e 8 | Freshness |
| Aggiungere/migliorare sezione "Articoli correlati" | Tutte e 8 | Internal linking |

---

## Riepilogo proposte Title (vecchio → nuovo)

| Pagina | Attuale | Proposta | Char |
|--------|---------|----------|------|
| 6kw | "Migliori tariffe luce 6 **kWG**..." (66) | "Offerte Luce 6 kW: Classifica Migliori Tariffe Marzo 2026" | 58 |
| gas-placet | "Le offerte più convenienti Gas PLACET..." (67) | "Offerte Gas PLACET: Classifica Più Convenienti Marzo 2026" | 58 |
| lavoratori | "Le offerte luce più convenienti per i lavoratori..." (87!) | "Offerte Luce Smartworking e Ufficio: Classifica Marzo 2026" | 58 |
| dual | "Le offerte Dual Luce e Gas Più Convenienti..." (57) | "Offerte Dual Luce e Gas: le Più Convenienti di Marzo 2026" | 58 |
| servizi-clienti | "I fornitori luce con il miglior servizio clienti..." (78) | "Miglior Servizio Clienti Fornitori Luce: Classifica 2026" | 56 |
| luce-placet | "Le 3 Offerte Più Economiche Luce Placet..." (71) | "Offerte Luce PLACET: le Più Economiche di Marzo 2026" | 52 |
| luce-convenienti | "Le offerte luce più convenienti del mercato libero..." (73) | "Offerte Luce Mercato Libero: le Più Convenienti Marzo 2026" | 59 |
| gas-ml | "Offerte Gas Mercato Libero: la classifica..." (77) | "Offerte Gas Mercato Libero: le Più Convenienti Marzo 2026" | 58 |

**Tutti i nuovi title sono sotto 60 char.**

---

## Workflow per l'agente revamp

Per ogni pagina, l'agente revamp dovrà:
1. Leggere il brief corrispondente
2. Ricevere i dati offerte + expert picks da Alessandro
3. Applicare i fix tecnici (title, meta, H1)
4. Aggiornare i podi con i dati nuovi
5. Inserire expert picks
6. Aggiungere FAQ + schema FAQPage
7. Aggiungere internal linking
8. Generare l'HTML finale per WordPress
