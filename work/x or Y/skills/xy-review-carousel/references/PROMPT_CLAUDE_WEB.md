# Prompt per Claude Web — Raccolta recensioni fornitori energia

Usa questo prompt su claude.ai con ricerca web attiva.
Fai un messaggio per fornitore, cambiando solo il nome in grassetto.

---

## PROMPT (copia da qui in giu)

Devo raccogliere commenti e opinioni reali in italiano su **Enel Energia** come fornitore di luce e gas nel mercato libero.

### Cosa cercare

Cerca su queste 3 piattaforme:
- **X (Twitter)**: tweet o risposte in italiano che parlano di questo fornitore
- **YouTube**: commenti sotto video italiani su bollette, confronti fornitori, mercato libero
- **Reddit**: post o commenti su r/italy, r/commercialisti, r/ItaliaPersonalFinance o thread italiani su energia

### Quanti

Esattamente **5 commenti**, con un mix di piattaforme (non tutti dalla stessa). Cerca di avere almeno 1 per piattaforma.

### Cosa devono contenere

I commenti devono parlare di **esperienze dirette** con il fornitore:
- Bollette (chiarezza, costi, sorprese)
- Servizio clienti (tempi, qualita, risoluzione problemi)
- Attivazione, cambio fornitore, voltura
- App e area clienti
- Prezzi e condizioni contrattuali
- Rinnovo offerta

### Vincoli

1. **Solo commenti REALI trovati online** — non inventarne, non riscriverli, non parafrasarli. Copia il testo originale
2. **In italiano** — scarta commenti in altre lingue
3. **Mix di opinioni** — non tutti positivi, non tutti negativi. Almeno 1 critico e almeno 1 positivo
4. **Nessun commento generico** tipo "ottimo" o "pessimo" senza contesto — servono esperienze specifiche
5. **Se il commento e lungo (>120 caratteri)**: metti una versione troncata in `text` e il testo completo in `text_full`. Se e corto, `text` e `text_full` sono uguali
6. **URL**: metti il link diretto al commento/tweet/post. Se non riesci a trovare il link esatto, metti l'URL della pagina o del thread

### Formato output

Rispondi SOLO con un array JSON, nient'altro. Questo formato esatto:

```json
[
  {
    "author": "handle o nome utente visibile",
    "text": "testo troncato a ~120 char se lungo",
    "text_full": "testo completo del commento",
    "source": "x",
    "source_url": "https://x.com/user/status/123456"
  },
  {
    "author": "u/nome_reddit",
    "text": "testo troncato a ~120 char se lungo",
    "text_full": "testo completo del commento",
    "source": "reddit",
    "source_url": "https://www.reddit.com/r/italy/comments/..."
  },
  {
    "author": "NomeCanale YouTube",
    "text": "testo troncato a ~120 char se lungo",
    "text_full": "testo completo del commento",
    "source": "youtube",
    "source_url": "https://www.youtube.com/watch?v=..."
  }
]
```

Valori validi per `source`: `"x"`, `"youtube"`, `"reddit"` (minuscolo, esattamente cosi).

Non aggiungere spiegazioni, intro o outro. Solo il JSON.

---

## Fornitori (un messaggio per ciascuno)

Cambia solo il nome in grassetto nel prompt:

1. **Enel Energia**
2. **Edison Energia**
3. **Hera Comm**
4. **Estra Energie**
5. **Acea Energia**
6. **Iren Luce Gas**
7. **Dolomiti Energia**
8. **A2A Energia**
9. **Sorgenia**
10. **Eni Plenitude**

## Dopo la raccolta

1. Prendi i 10 array JSON (uno per fornitore)
2. Incollali in `data/reviews.json` sotto la chiave corrispondente:

```json
{
  "enel": [ ... i 5 oggetti ... ],
  "edison": [ ... ],
  "hera": [ ... ],
  "estra": [ ... ],
  "acea": [ ... ],
  "iren": [ ... ],
  "dolomiti": [ ... ],
  "a2a": [ ... ],
  "sorgenia": [ ... ],
  "eni": [ ... ]
}
```
