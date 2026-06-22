=== FINDINGS ===
**[MEDIO]** Italiano — posizione: Sezione "Con quale tariffa di Engie puoi effettuare la voltura?" — evidenza: "ed il Sabato" (congiunzione "ed" usata davanti a consonante "S") — fix: "e il Sabato"

**[RED]** AI/SPAM Heading — H2 #3 — posizione: H2 "I dati e i documenti richiesti da Engie per avviare una procedura di voltura" — evidenza: 85 caratteri, supera soglia 80ch (too_long) — fix: "Documenti per la voltura Engie: elenco completo" (56ch)

**[RED]** AI/SPAM Heading — H2 #8 — posizione: H2 "FAQ" — evidenza: 3 caratteri, sotto soglia 15ch (too_short) — fix: "Domande Frequenti sulla voltura Engie" (42ch)

**[YELLOW]** AI/SPAM Heading — H2 multiple — posizione: 7 H2 su 8 (Quando è opportuno, Come fare la voltura, Quanto costa, Qual è il tempo, Voltura mortis causa, Con quale tariffa, FAQ H3) — evidenza: tutti iniziano con pattern query-like (Come/Quanto/Qual/Quando) + punto interrogativo — fix: riformulare in affermazioni (es. "Come effettuare la voltura Engie: guida pratica" invece di "Come fare la voltura con Engie? Procedura e contatti")

**[MEDIO]** Internal Linking — anchor generico — posizione: sezione "Come fare la voltura con Engie? Procedura e contatti", link #6 — evidenza: anchor testuale "Engie" verso /engie/ (poco descrittivo) — fix: "scopri il profilo Engie" o "maggiori informazioni su Engie"

**[MEDIO]** Internal Linking — anchor generico x3 — posizione: sezione "Con quale tariffa di Engie puoi effettuare la voltura?", link #14-16 — evidenza: tre link identici con anchor filler "Leggi l'articolo" verso pagine diverse (disdetta, recensioni, offerte) — fix: sostituire con anchor contestuali ("disdici il contratto Engie", "leggi recensioni Engie", "confronta offerte Engie")

---
6 medi | 2 rossi | 0 bassi — Verdetto: interventi correttivi richiesti su heading (2 RED da riscrivere, 7 YELLOW da rivedere), internal linking (4 anchor generici da migliorare), 1 errore grammaticale.

=== CLAIMS ===
```json
[
  {"tipo": "telefono", "valore": "800.900.700", "sezione": "Introduzione", "contesto": "numero verde Engie per richiesta voltura"},
  {"tipo": "telefono", "valore": "800.422.422", "sezione": "Come fare la voltura con Engie? Procedura e contatti", "contesto": "numero verde Engie da telefono fisso"},
  {"tipo": "telefono", "valore": "+39 02.395688", "sezione": "Come fare la voltura con Engie? Procedura e contatti", "contesto": "numero Engie da cellulare"},
  {"tipo": "orario", "valore": "dal Lunedì al Venerdì dalle 9:00 alle 20:00 ed il Sabato dalle 9:00 alle 17:00", "sezione": "Con quale tariffa di Engie puoi effettuare la voltura?", "contesto": "Servizio senza costo aggiuntivo"},
  {"tipo": "prezzo", "valore": "48,88€ (IVA esclusa)", "sezione": "Introduzione", "contesto": "costi per la voltura di energia elettrica e gas"},
  {"tipo": "prezzo", "valore": "€ 23,00", "sezione": "Quanto costa la voltura con Engie?", "contesto": "Quota fissa per prestazioni commerciali (IVA esclusa)"},
  {"tipo": "prezzo", "valore": "€ 25,88", "sezione": "Quanto costa la voltura con Engie?", "contesto": "Contributo per oneri amministrativi - Elettricità (IVA esclusa)"},
  {"tipo": "prezzo", "valore": "Circa € 25,00 - € 30,00", "sezione": "Quanto costa la voltura con Engie?", "contesto": "Contributo per oneri amministrativi - Gas (IVA esclusa)"},
  {"tipo": "prezzo", "valore": "€ 73,88 - € 78,88", "sezione": "Quanto costa la voltura con Engie?", "contesto": "Costo complessivo"},
  {"tipo": "prezzo", "valore": "PUN + 0,0075 €/kWh | 8 €/mese", "sezione": "Con quale tariffa di Engie puoi effettuare la voltura?", "contesto": "tariffa VedoChiaro"},
  {"tipo": "norma", "valore": "ARERA (Autorità di Regolazione per Energia, Reti e Ambiente)", "sezione": "Quanto costa la voltura con Engie?", "contesto": "costi stabiliti dall'Autorità"},
  {"tipo": "norma", "valore": "ARERA (Autorità di Regolazione per Energia, Reti e Ambiente)", "sezione": "Qual è il tempo necessario per eseguire la voltura con Engie?", "contesto": "tempistiche stabilite dall'ARERA"},
  {"tipo": "dato_aziendale", "valore": "4,8/5 su Trustpilot", "sezione": "Introduzione / Con quale tariffa", "contesto": "Papernest è partner diretto di Engie"}
]
```