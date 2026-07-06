# CLAUDE.md — off-page

Produzione articoli off-page SEO per la strategia di link building Papernest (progetto "Whale").
Ogni articolo è un pezzo giornalistico da 500 parole max, confezionato in un DOCX pronto per l'outreach via email.

---

## Workflow

```
URL notizia → scraping contenuto → stesura articolo → integrazione link interni → confezionamento DOCX
```

L'agente riceve un link a una pagina web (notizia, report, comunicato) e produce un DOCX completo con articolo + wrapper outreach Teresa Monaco.

---

## Skill

### `skills/off-page-skill/SKILL.md` — Off-Page Article Generator
- **Trigger**: Alessandro passa un URL di una pagina web
- **Input**: URL della notizia fonte
- **Output**: file DOCX formattato pronto per invio outreach
- **Link interni**: pescati da `skills/off-page-skill/references/whitelist_links.md` (29 URL papernest.it autorizzati) — 7 link per articolo, anchor text descrittivo, pertinenti al topic

---

## Struttura DOCX output

Il documento finale segue questo ordine esatto:

1. `Per cancellarsi, clicca qui.` (link: https://www.papernest.it/confidenzialita/)
2. Intro outreach Teresa Monaco (semi-fissa, varia solo la frase sul topic)
3. `<< INIZIO DEL TESTO`
4. **Titolo H1** dell'articolo
5. **3 sezioni con H2** — corpo articolo (500 parole max totali)
6. `<< FINE DEL TESTO`
7. `Fonte: papernest.it`
8. Footer unsubscribe

---

## Guardrails

- **MAI superare 500 parole** nel corpo articolo (da INIZIO a FINE)
- **MAI inserire immagini**
- **MAI inventare dati, cifre o date** — tutto deve provenire dalla fonte
- **Nome fisso**: Teresa Monaco, redattrice di Papernest
- **Link interni**: solo da `whitelist_links.md`, mai link esterni tranne la fonte
- **Anchor text**: descrittivo, mai "clicca qui"
- Se la fonte non ha abbastanza contenuto per 500 parole: STOP e chiedere ad Alessandro

---

## File di riferimento

- `skills/off-page-skill/references/whitelist_links.md` → whitelist 29 URL papernest.it autorizzati per off-page. Formato: una riga per URL
- Articolo esempio: "Prezzi gasolio" DOCX (struttura e tono di riferimento)
- TIPS scrittura: regole formattazione e checklist

## Error handling

- Fonte non raggiungibile / 403 → STOP, chiedere ad Alessandro
- Fonte troppo corta (< 200 parole utili) → STOP, chiedere un'altra fonte
- Topic non pertinente energia/telco → segnalare prima di procedere
