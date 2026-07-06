# Setup Apps Script

Lo script legge due documenti distinti:

- Luce: `1VQ_VyphjLWd1_wsDE9WB-hF1xEZW7ZAVDX_3TbXdxuQ`, 7.984 righe dati.
- Gas: `1xVjMtn8g8FO7eMcGmTx9vma8522R1r1xUNygOwKCOEc`, 8.119 righe dati.

Il dataset pubblico compatto viene usato soltanto per la mappa CAP-Comune.

## Installazione

1. Aprire il Google Sheet.
2. Selezionare **Estensioni → Apps Script**.
3. Sostituire `Code.gs` con il contenuto di `apps-script/Code.gs`.
4. Creare un file HTML chiamato esattamente `Index` e incollare
   `apps-script/Index.html`.
5. Premere **Distribuisci → Nuova distribuzione → Applicazione web**.
6. Impostare **Esegui come: Me** e **Chi ha accesso: Chiunque**.
7. Autorizzare lo script e copiare l'URL che termina con `/exec`.
8. In `gutenberg-appscript-block.html` sostituire `INCOLLA_URL_WEB_APP` con
   quell'URL.
9. Incollare il contenuto del file in un blocco Gutenberg **HTML personalizzato**.

Per aggiornamenti futuri: modificare lo script, quindi **Gestisci distribuzioni →
Modifica → Nuova versione**. L'URL `/exec` resta invariato.
