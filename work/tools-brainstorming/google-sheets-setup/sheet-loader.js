/**
 * Sheet Loader — Connettore universale Google Sheets → Tool HTML
 *
 * Cosa fa:
 * 1. Fetch dei dati dal Google Sheet (via Apps Script URL)
 * 2. Cerca tutti i testi nel DOM che contengono $costante$
 * 3. Sostituisce con il valore dal foglio
 *
 * Come usarlo:
 * Aggiungi questo script prima di </body> in qualsiasi tool HTML:
 *
 *   <script>
 *     const SHEET_URL = 'https://script.google.com/macros/s/TUO_ID/exec';
 *   </script>
 *   <script src="sheet-loader.js"></script>
 *
 * Oppure inline (copia tutto il contenuto di questo file).
 *
 * Funziona anche con i tool CSS-only — aggiunge solo il data loading,
 * non modifica nessuna logica.
 */

(function () {
  'use strict';

  // URL del Google Apps Script — sovrascrivibile con variabile globale
  var url = (typeof SHEET_URL !== 'undefined') ? SHEET_URL : null;

  if (!url) {
    console.warn('[SheetLoader] SHEET_URL non definito. Uso dati demo già nell\'HTML.');
    return;
  }

  // Fetch dati
  fetch(url)
    .then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res.json();
    })
    .then(function (data) {
      replaceConstants(data);
      console.log('[SheetLoader] Costanti caricate:', Object.keys(data).length);
    })
    .catch(function (err) {
      console.warn('[SheetLoader] Errore caricamento dati, uso valori demo.', err);
    });

  /**
   * Cerca tutti i nodi di testo nel DOM e sostituisce $costante$ con il valore.
   * Cerca anche negli attributi value, placeholder, data-*, title, alt.
   */
  function replaceConstants(data) {
    // Pattern: $ita_nrj_...$ (senza i dollari nella chiave del foglio)
    var pattern = /\$([a-zA-Z0-9_]+)\$/g;

    // 1. Sostituisci nei nodi di testo
    var walker = document.createTreeWalker(
      document.body,
      NodeFilter.SHOW_TEXT,
      null,
      false
    );

    var node;
    while ((node = walker.nextNode())) {
      if (pattern.test(node.nodeValue)) {
        node.nodeValue = node.nodeValue.replace(pattern, function (match, key) {
          return data.hasOwnProperty(key) ? data[key] : match;
        });
      }
      pattern.lastIndex = 0; // Reset regex
    }

    // 2. Sostituisci negli attributi rilevanti
    var attrs = ['value', 'placeholder', 'data-value', 'data-price', 'data-cost',
                 'title', 'alt', 'content', 'data-annual', 'data-savings'];

    var allElements = document.body.querySelectorAll('*');
    for (var i = 0; i < allElements.length; i++) {
      var el = allElements[i];
      for (var j = 0; j < attrs.length; j++) {
        var attrVal = el.getAttribute(attrs[j]);
        if (attrVal && pattern.test(attrVal)) {
          el.setAttribute(attrs[j], attrVal.replace(pattern, function (match, key) {
            return data.hasOwnProperty(key) ? data[key] : match;
          }));
        }
        pattern.lastIndex = 0;
      }
    }
  }
})();
