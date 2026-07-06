# Come usare la skill "creazione articoli da brief" (guida facile)

Questa skill scrive la pagina **numero verde / contatti** di un fornitore (es. Geko, Edison…),
pronta da incollare su WordPress. Tu dai i dati, lei scrive la pagina.

---

## 1. Cosa devi dare in input (2 cose, sempre tutte e due)

1. **La scheda dati compilata** → apri `dati_fornitore.md`, copia il modello, riempi i campi che conosci
   (numero verde, orari, email, PEC, app, sedi…). Quello che non sai, scrivi `non so`: lo cerca lei.
2. **Il file CSV del brief** → quello che usate di solito (con keyword, PAA, struttura).

Poi scrivi in chat una cosa tipo:

> Esegui `creazione_articoli_da_brief`. Allego scheda dati + CSV brief. Cluster: numero-verde.

E incolli la scheda + alleghi il CSV. **Fine.**

> 💡 Più campi compili nella scheda, **meno token consuma** (non deve cercarli online).
> Se hai pochi token, chiedi la **"modalità lite"**: salta le proposte e va dritta alla pagina.

---

## 2. Cosa fa lei (non devi fare niente)

1. Controlla che i dati siano del fornitore giusto (non di un altro per errore).
2. Cerca online **solo** i campi che hai lasciato vuoti.
3. (Modalità completa) ti propone qualche idea di sezione e ti fa 2-3 domande.
4. Genera la pagina con uno script, nel formato grafico ufficiale papernest.

---

## 3. Cosa ottieni (output)

Nella cartella `output/<fornitore>-numero-verde/`:

- **`codice_intro.html`** → il blocco introduttivo (titolo + primo paragrafo + bottoni)
- **`codice_testo.html`** → tutto il resto della pagina (tabelle, orari, FAQ, contatti…)

E in chat ti scrive **l'H1 / titolo** da incollare a parte nel campo titolo di WordPress
(il titolo NON va dentro l'HTML).

---

## 4. Cosa fai tu dopo (prima di pubblicare)

1. Incolli `codice_intro.html` e `codice_testo.html` nei due blocchi "HTML personalizzato" su WordPress.
2. Metti l'H1/titolo nel campo titolo della pagina.
3. **Controlli i numeri** (numero verde, PEC, orari) sul sito ufficiale del fornitore.
4. Se servono, aggiungi i loghi nelle card "altri fornitori" in fondo.

⚠️ La skill **non pubblica da sola**: l'ultimo controllo lo fai tu.

---

## In una riga
**Dai scheda + CSV → ottieni 2 file HTML + il titolo → incolli su WP e controlli i numeri.**
