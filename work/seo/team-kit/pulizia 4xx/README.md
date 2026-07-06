# Pulizia link 4xx

**Cosa fa:** trova e corregge automaticamente i link interni rotti (404) negli articoli del sito.

**Hai bisogno di due file CSV:**
- Export WordPress: scaricato dal plugin WP con colonne `ID, Permalink, wysiwyg-intro, Content, papernest-faq-answers`
- Report Screaming Frog: esporta *Internal > All* filtrato su 4xx, colonne `Address, Status Code`

**Metti entrambi in `input/` e di' a Claude:** *"Ho i file per la pulizia 4xx, procedi."*

**Claude farà tutto il lavoro.** Ti mostrerà solo i link che non è riuscito a correggere automaticamente (i casi dubbi) e ti chiederà conferma prima di procedere.

**Riceverai in `output/` due file:**
- `output_fix_4xx_import.csv` → importalo direttamente nel plugin WP per aggiornare le pagine
- `output_fix_4xx_review.csv` → i casi dubbi che hai già verificato con Claude
