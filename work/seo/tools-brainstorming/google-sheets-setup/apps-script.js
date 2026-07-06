/**
 * Google Apps Script — Da incollare in Estensioni → Apps Script del tuo Google Sheet.
 * Espone i dati del foglio "costanti" come JSON accessibile via URL.
 *
 * Struttura foglio richiesta:
 *   Colonna A: costante (es. ita_nrj_enel_01_prezzo)
 *   Colonna B: valore (es. 0.082)
 *
 * Dopo il deploy come Web App, l'URL restituisce:
 *   { "ita_nrj_enel_01_prezzo": "0.082", "ita_nrj_enel_01_nome": "E-Light Luce", ... }
 */

function doGet(e) {
  var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('costanti');

  if (!sheet) {
    return ContentService
      .createTextOutput(JSON.stringify({ error: 'Foglio "costanti" non trovato' }))
      .setMimeType(ContentService.MimeType.JSON);
  }

  var data = sheet.getDataRange().getValues();
  var result = {};

  // Salta la prima riga (header)
  for (var i = 1; i < data.length; i++) {
    var key = String(data[i][0]).trim();
    var value = String(data[i][1]).trim();
    if (key) {
      result[key] = value;
    }
  }

  return ContentService
    .createTextOutput(JSON.stringify(result))
    .setMimeType(ContentService.MimeType.JSON);
}
