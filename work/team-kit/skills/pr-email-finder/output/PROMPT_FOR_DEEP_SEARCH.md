# Prompt per Deep Email Recovery — pr-email-finder

Esegui in nuova chat Claude Code stesso repo.

---

## Context

Skill: **pr-email-finder** (`work/team-kit/skills/pr-email-finder/SKILL.md`)
Compito: Trovare email redazionali per giornali Small regionali italiani.

Stato attuale:
- **87/135 email trovate** con scraping contatti/homepage
- **47/135 rimaste** = not_found (email nascosta, 404, DOM vuoto)
- Output parziale: `work/team-kit/skills/pr-email-finder/output/email_finder_with_regions.csv`

Metodo precedente: BeautifulSoup + requests → contatti/homepage → regex email.
**Fallimento**: molti siti hanno email in iframe, script, form nascosti, redirect, blocked.

---

## Task: Recupera 47 email not_found

Input CSV (only not_found rows):
```
work/team-kit/skills/pr-email-finder/output/email_finder_with_regions.csv
(filtra: tipo == "not_found")
```

Colonne:
- dominio
- giornale
- regione
- tipo (= "not_found")

**Tieni priorità per regione** (coverage attuale):
1. Liguria 3/11 (27%) — bassa
2. Friuli 2/5 (40%) — bassa
3. Marche 19/41 (46%) — media
4. Trentino 6/10 (60%) — media
5. Toscana 57/68 (83%) — alta (skip se tempo scarseggia)

---

## Metodi da usare (ordine tentativo)

1. **Web search SerpAPI** (free tier ~100 query/mese)
   - Query: `site:[dominio] redazione OR contatti email`
   - Parse SERP HTML per email pattern

2. **Whois/DNS lookup** (gratis, fast)
   - Estrai contact email da WHOIS record
   - Fallback: admin@, tecnico@

3. **LinkedIn company search** (gratis, richiede parsing)
   - Cerca "[giornale] redazione" → company page → contact info

4. **Wayback Machine API** (gratis, storico)
   - Estrai snapshot pagina contatti da 2-3 anni fa
   - Regex email da snapshot

5. **Scraping avanzato** (Selenium/Playwright se js-heavy)
   - Per siti con JS-rendered DOM

6. **Email pattern inference** (fallback greedy)
   - Format comune: redazione@, info@, news@, contact@ + [dominio]
   - Valida con DNS MX lookup

---

## Output

Aggiorna CSV aggiungendo colonne:
```
dominio,giornale,regione,mail_trovata,tipo,metodo_recovery,note
https://...,Il Giornale,Liguria,redazione@giornale.it,redazionale,whois,Estratto WHOIS
https://...,Giornale2,Friuli,,not_found_after_deep,,,Provato 5 metodi: tutti falliti
```

Colonne nuove:
- `metodo_recovery` = quale metodo ha trovato (whois / web_search / linkedin / wayback / inference / none)
- `note` = breve motivo fallimento se not_found

Salva in: `work/team-kit/skills/pr-email-finder/output/email_finder_recovered_deep.csv`

---

## QA Gates

- [ ] Ogni riga ha status finale (mail_trovata OR not_found con motivo)
- [ ] Nessuna mail da pubblicità/tecnico/admin (validare manualmente sample)
- [ ] Metodo_recovery tracciato per audit
- [ ] Totale recovered > 10 email (target minimo)

---

## Nota

Caveman mode attivo in main repo. Risposte concise OK.
Tempo stimato: 20-30 min (dipende dalla hit rate su APIs).

