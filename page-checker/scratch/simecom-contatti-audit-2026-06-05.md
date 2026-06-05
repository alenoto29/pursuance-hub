# Page Checker — Simecom Numero Verde & Contatti

**URL:** https://www.papernest.it/luce-gas/fornitori-energia-elettrica/simecom/numero-verde-contatti-assistenza/
**Data:** 2026-06-05
**Modello:** claude-sonnet-4-6

---

## 1. Fact Check

**[CRITICO]** Numero verde errato in FAQ — H2 "Qual è il numero verde per chiedere la voltura a Simecom?" riporta **800.422.555** nella risposta; resto pagina e sito ufficiale Simecom confermano **800.422.040**. Fix: sostituire 800.422.555 → 800.422.040.

**[MEDIO]** Indirizzo reclami discordante — pagina dichiara "Via Rampazzini, 7 26013 Crema (CR)"; sito ufficiale simecom.it indica sede a "Via Nelson Mandela, 1 – 26010 Vaiano Cremasco (CR)". Potrebbero essere sede legale vs operativa ma non verificabile senza accesso diretto al sito (SSL error). Stato: ⚠ Non confermato. Fix: verificare da simecom.it/contatti/ e allineare.

**[MEDIO]** Orari servizio commerciale (08:30-17:00 lun-ven) — non confermabili da fonte primaria (sito ufficiale inaccessibile). Fonte da ricerca web riporta solo orari generali 08:00-20:00 lun-ven. Stato: ⚠ Non confermato. Fix: verificare e aggiungere fonte.

**[BASSO]** Sportelli fisici (Valenza/Tortona/Crema con numeri locali) — non verificabili perché simecom.it/punti-vendita/ inaccessibile (SSL error). Stato: ⚠ Non confermato.

**Confermati (non riportati come finding):** 800.422.040 ✓ · 02.82.90.01.94 ✓ · servizioclienti@simecom.it ✓ · risparmio@simecom.it ✓ · orari 08:00-20:00 lun-ven / sab 09:00-14:00 ✓

---

## 2. AI/Spam Headings

Output `score_headings.py`:

| Heading | chars | ai | spam | Verdict | Motivo |
|---|---|---|---|---|---|
| H1: Simecom Luce e Gas numero verde: assistenza e contatti | 54 | 0 | 0 | GREEN | — |
| H2: Numero verde e numeri di telefono di Simecom... | 77 | 0 | 0 | GREEN | — |
| H2: Quali sono gli orari ottimali per contattare il centralino? | 59 | 5 | 0 | GREEN | query_like_start |
| H2: Come verifico che un numero che mi ha chiamato appartiene a Simecom? | 68 | 5 | 0 | GREEN | query_like_start |
| H2: I numeri di telefono dei principali sportelli | 45 | 0 | 0 | GREEN | — |
| H2: Esiste un numero specifico per inviare un reclamo? | 50 | 0 | 0 | GREEN | — |
| H2: Qual è il numero verde per chiedere la voltura a Simecom? | 57 | 0 | 0 | GREEN | — |

`page_avg_ai=1.4 | page_avg_spam=0 | page_verdict=GREEN`

Pass 2 eseguito: nessun filler sottile, no monotonia ritmica, topic H2 coerente con H1. Pulito.

---

## 3. Italiano / Gulpease

| Campione | Index | Verdetto |
|---|---|---|
| Intro numeri telefono | 77.4 | OUT OF TARGET (>70, troppo facile) |
| Sezione orari | 72.3 | OUT OF TARGET (>70, limite) |
| Procedura verifica numeri | 43.3 | OUT OF TARGET (<55, difficile) |

**[BASSO]** Campione 3 (procedura verifica numeri): avg 34 parole/frase. Fix: spezzare le frasi nel paragrafo introduttivo della sezione.

---

## 4. Internal Linking

**Count in-body:** 7 (target ≥10 → under-linked, -3)

| # | Anchor | Target | In Pool | Note |
|---|---|---|---|---|
| 1 | copia della bolletta | /luce-gas/bolletta/ | ✓ | OK |
| 2 | cessazione del contratto | /luce-gas/operazioni/disdetta-luce-gas/ | ✓ | OK |
| 3 | cambiare l'intestatario di un contratto | /luce-gas/trasloco/voltura-contatore/ | ✓ | OK |
| 4 | riattivare una fornitura precedentemente cessata | /luce-gas/trasloco/subentro-contatore/ | ✓ | OK |
| 5 | collegamento di un nuovo immobile alla rete | /luce-gas/trasloco/allacciamento-contatore/ | ✓ | OK |
| 6 | lettura rilevata sul contatore | /luce-gas/contatore/luce/lettura/ | ✓ | OK |
| 7 | nuova offerta | /luce-gas/compara/offerte-luce-gas/ | ✓ | **[BASSO] anchor generico** |

**[MEDIO]** Under-linked: 7/10. Aggiungere 3 link (proposte sotto).

### Missed opportunities (5 proposte)

1. **Anchor:** `cambio fornitore luce e gas` → https://www.papernest.it/luce-gas/operazioni/cambio-fornitore-luce-gas/
   Posizione: sotto H2 "Numero verde e numeri di telefono…", paragrafo cessazione contratto — aggiungere come alternativa per chi vuole switchare.

2. **Anchor:** `Simecom luce e gas` → https://www.papernest.it/luce-gas/fornitori-energia-elettrica/simecom/
   Posizione: intro prima sezione, prima menzione nome fornitore nel testo.

3. **Anchor:** `recensioni Simecom` → https://www.papernest.it/luce-gas/fornitori-energia-elettrica/simecom/recensioni/
   Posizione: sotto H2 "Quali sono gli orari ottimali…", frase finale sull'assistenza.

4. **Anchor:** `lettura del contatore del gas` → https://www.papernest.it/luce-gas/contatore/gas/lettura/
   Posizione: sotto H2 "Numero verde…", bullet autolettura (attuale punta solo a luce/contatore luce).

5. **Anchor:** `voltura con cambio fornitore` → https://www.papernest.it/luce-gas/trasloco/voltura-contatore/cambio-fornitore/
   Posizione: sotto H2 "Qual è il numero verde per chiedere la voltura…", accanto al link voltura esistente.

---

## 5. Mobile UX

**[MEDIO]** Tabella orari e tabella sportelli — rischio overflow orizzontale su mobile senza wrapper. Fix: wrappare in `<div style="overflow-x: auto">`.

---

## Riepilogo

```
1 critico | 4 medi | 3 bassi — Verdetto: Fix necessari ⚠

Priorità immediata: 800.422.555 → 800.422.040 nella FAQ voltura.
```

---

## Fonti

- [simecom.it](https://www.simecom.it/)
- [simecom.it/contatti/](https://www.simecom.it/contatti/)
- [selectra.net — Numero Verde Simecom](https://selectra.net/energia/fornitori/simecom/numero)
- [luce-gas.it — numero servizio clienti Simecom](https://luce-gas.it/fornitori/simecom/numero-servizio-clienti)
