# Come Collegare i Tool a Google Sheets

## Panoramica
I tool usano costanti nel formato `$ita_nrj_enel_01_prezzo$`.
Google Sheets contiene i valori reali. Uno script li collega automaticamente.

## Step 1: Crea il Google Sheet

1. Apri Google Sheets e crea un nuovo foglio
2. Struttura con 2 colonne:
   - Colonna A: `costante` (es. `ita_nrj_enel_01_prezzo`)
   - Colonna B: `valore` (es. `0.082`)
3. Compila tutte le costanti (vedi `costanti-template.md` per la lista completa)
4. Il nome del foglio (tab) DEVE essere `costanti`

## Step 2: Pubblica con Google Apps Script

1. Dal Google Sheet, vai su **Estensioni → Apps Script**
2. Cancella tutto il codice esistente
3. Incolla il codice da `apps-script.js`
4. Clicca **Esegui** (deploy) → **Nuova distribuzione**
5. Tipo: **App web**
6. Esegui come: **Me**
7. Chi ha accesso: **Chiunque**
8. Clicca **Distribuisci** e copia l'URL che ti dà

## Step 3: Inserisci l'URL nei tool

1. Apri il file HTML del tool
2. Trova la riga `const SHEET_URL = '...'`
3. Sostituisci con l'URL copiato al punto 2.7

## Step 4: Testa

1. Apri il file HTML nel browser
2. I dati dovrebbero caricarsi dal foglio
3. Se cambi un valore nel foglio, ricarica la pagina e vedrai il nuovo valore

## Per WordPress

Nel tuo WordPress, puoi:
- Inserire il `<script>` del loader direttamente nel template
- Oppure aggiungerlo via shortcode custom
- L'URL del Google Sheet resta lo stesso

## Troubleshooting

- **CORS error**: Assicurati che l'accesso sia "Chiunque" nelle impostazioni Apps Script
- **Dati non si caricano**: Controlla che il nome del foglio sia esattamente `costanti`
- **Valore non sostituito**: Controlla che la costante nel foglio corrisponda esattamente (senza i `$`)
