# Task per Cline + Qwen 3.7 Max — Cleaning Transcript Centralino

**Working dir**: `/Users/alessandro.noto/pursuance-hub/work/new-transcript/`

## Obiettivo

Riscrivere 1936 transcript italiani sporchi (output ASR centralino) in italiano corretto, **mantenendo identico il contenuto**.

## Loop da eseguire

Per ogni file in `data/00_raw_transcripts/` che NON esiste come stesso basename in `data/01_cleaned/`:

1. Leggi transcript da `data/00_raw_transcripts/{row_id}.txt`
2. Applica cleaning (vedi sotto)
3. Scrivi output in `data/01_cleaned/{row_id}.txt`
4. Vai al prossimo file
5. Stop quando tutti processati

**Resumable**: skip file che esistono già in `data/01_cleaned/`. Se ti fermi/crashi/spegni, ricomincia dallo stesso script — riprenderà esattamente da dove era.

## Cleaning rules

Devi:
- Fix typo ASR (errori sistematici riconoscimento vocale: es. "all'oda" → "all'ora", "buong giorno" → "buongiorno")
- Fix ortografia e accenti (è/é, à, ò, ù, perché, sé, già, ...)
- Fix punteggiatura: split frasi attaccate, capitalize inizio frase, virgole sensate
- Normalizza turni speaker: usa `Operatore:` e `Cliente:` se distinguibili dal contesto. Se non chiaro → `—` come separatore turno

NON devi:
- Aggiungere informazioni che non ci sono
- Parafrasare o riassumere
- Rimuovere contenuto (anche se ridondante o off-topic)
- Cambiare significato delle frasi
- Tradurre (input e output sono italiano)

## Esempio

**Input (sporco)**:
```
pronto buon giorno sono alessandra come posso essere ut le si pronto buonasera
sono il signor rossi vorrei disdire il contratto perche non lo uso piu
```

**Output (pulito)**:
```
Operatore: Pronto, buongiorno, sono Alessandra, come posso essere utile?
Cliente: Pronto, buonasera, sono il signor Rossi, vorrei disdire il contratto perché non lo uso più.
```

NB: il nome del fornitore va riportato SOLO se chiaramente presente nel transcript. Se ambiguo (es. token "a a" o "e n l") lascia testuale, NON inferire.

## Esito atteso

- `data/01_cleaned/` contiene >= 1839 file (target: 1936, soglia accettabile: 95% = 1839)
- Naming: stesso basename di `data/00_raw_transcripts/` (es. `abc123def456.txt` → `abc123def456.txt`)

## Verifica fine job (lancia tu mattina)

```bash
cd /Users/alessandro.noto/pursuance-hub/work/new-transcript
python3 scripts/99_check_errors.py
```

Se coverage < 95%, ri-incolla questo prompt in Cline → riprende sui mancanti.
