/**
 * Apps Script Web App — Landing Risparmio Data API
 *
 * SETUP INIZIALE:
 *   1. Incolla questo file in Extensions → Apps Script → Code.gs
 *   2. Esegui setupSheet() UNA VOLTA (seleziona la funzione e clicca ▶ Run)
 *      → Crea i 3 tab con tutta la struttura e i dati precompilati
 *   3. Deploy → New Deployment → Web App
 *      - Execute as: Me
 *      - Who has access: Anyone
 *   4. Copia l'URL nel file codice_testo.html come LANDING_DATA_URL
 *
 * AGGIORNAMENTI RICORRENTI:
 *   - Ogni mese: aggiorna PUN_corrente e PSV_corrente nel tab "Config"
 *   - Quando hai le card HTML: inserisci accordion_html nel tab "Offerte"
 *   - Nuovo XML Arera: ri-esegui xml_extractor.py e aggiorna tab "Fornitori"
 */

var SHEET_FORNITORI  = 'Fornitori';
var SHEET_OFFERTE    = 'Offerte';
var SHEET_OFFERTE_DB = 'Offerte_DB';
var SHEET_CONFIG     = 'Config';


// ─── WEB APP ENDPOINT ────────────────────────────────────────────────────────

function doGet(e) {
  try {
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var data = buildPayload(ss);
    var json = JSON.stringify(data);
    return ContentService
      .createTextOutput(json)
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ error: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

function buildPayload(ss) {
  return {
    config:     getConfig(ss),
    fornitori:  getFornitori(ss),
    offerte:    getOfferte(ss),        // v0.9 legacy — HTML accordion content
    offerte_db: getOfferteDB(ss)       // v1.0 — structured offer database
  };
}


// ─── READERS ────────────────────────────────────────────────────────────────

function getConfig(ss) {
  var sheet = ss.getSheetByName(SHEET_CONFIG);
  if (!sheet) return {};
  var rows = sheet.getDataRange().getValues();
  var config = {};
  for (var i = 1; i < rows.length; i++) {
    var key = String(rows[i][0]).trim();
    var val = rows[i][1];
    if (key) config[key] = val;
  }
  return {
    PUN:          parseFloat(config['PUN_corrente'])           || null,
    PSV:          parseFloat(config['PSV_corrente'])           || null,
    consumo_luce: parseFloat(config['consumo_medio_luce_kwh']) || 2600,
    consumo_gas:  parseFloat(config['consumo_medio_gas_smc'])  || 1400,
    last_updated: String(config['last_updated'] || '')
  };
}

/**
 * Tab "Fornitori" — colonne:
 *   A: nome          B: piva          C: tipo
 *   D: avg_f0_luce   E: avg_CCV_luce  F: avg_f0_gas   G: avg_CCV_gas
 *   H: logo_url      I: gradient_css  J: rec          K: visible
 *   L: var_luce      M: var_gas
 *
 * var_luce/var_gas = TRUE se l'avg_f0 è uno spread (offerta variabile PUN/PSV + spread).
 * In quel caso il JS somme PUN o PSV corrente automaticamente.
 */
function getFornitori(ss) {
  var sheet = ss.getSheetByName(SHEET_FORNITORI);
  if (!sheet) return [];
  var rows = sheet.getDataRange().getValues();
  var result = [];
  for (var i = 1; i < rows.length; i++) {
    var r = rows[i];
    var nome = String(r[0] || '').trim();
    var piva = String(r[1] || '').trim();
    if (!nome || !piva) continue; // salta righe senza PIVA (note, header extra)
    var visible = r[10];
    if (visible === false || String(visible).toUpperCase() === 'FALSE') continue;
    result.push({
      nome:        nome,
      piva:        String(r[1] || ''),
      tipo:        String(r[2] || 'entrambi'),
      avg_f0_luce: r[3] !== '' ? parseFloat(r[3]) : null,
      avg_CCV_luce:r[4] !== '' ? parseFloat(r[4]) : null,
      avg_f0_gas:  r[5] !== '' ? parseFloat(r[5]) : null,
      avg_CCV_gas: r[6] !== '' ? parseFloat(r[6]) : null,
      logo_url:    String(r[7] || ''),
      gradient:    String(r[8] || 'linear-gradient(90deg,#5a51ff,#7b73ff)'),
      rec:         r[9]  === true || String(r[9]).toUpperCase()  === 'TRUE',
      partner:     r[9]  === true || String(r[9]).toUpperCase()  === 'TRUE',  // alias: partner = rec (v1.0)
      var_luce:    r[11] === true || String(r[11]).toUpperCase() === 'TRUE',
      var_gas:     r[12] === true || String(r[12]).toUpperCase() === 'TRUE'
    });
  }
  return result;
}

/**
 * Tab "Offerte_DB" — structured offer database (v1.0)
 *   A: fornitore      B: offer_name     C: tipo (luce/gas)
 *   D: pricing_type   E: prezzo_unitario F: CCV_mensile
 *   G: cta_url        H: ordine
 *
 * Returns array sorted by fornitore + ordine.
 * If tab doesn't exist, returns empty array (backward compat).
 */
function getOfferteDB(ss) {
  var sheet = ss.getSheetByName(SHEET_OFFERTE_DB);
  if (!sheet) {
    console.warn('⚠️ Tab "Offerte_DB" not found — create it with setupOfferteDB() or add manually.');
    return [];
  }
  var rows = sheet.getDataRange().getValues();
  var result = [];
  for (var i = 1; i < rows.length; i++) {
    var r = rows[i];
    var nome = String(r[0] || '').trim();
    var offerName = String(r[1] || '').trim();
    if (!nome || !offerName) continue; // skip empty rows and notes
    result.push({
      fornitore:       nome,
      offer_name:      offerName,
      tipo:            String(r[2] || 'luce').trim().toLowerCase(),
      pricing_type:    String(r[3] || 'fisso').trim().toLowerCase(),
      prezzo_unitario: r[4] !== '' ? parseFloat(r[4]) : 0,
      CCV_mensile:     r[5] !== '' ? parseFloat(r[5]) : 0,
      cta_url:         String(r[6] || '').trim(),
      ordine:          parseInt(r[7]) || 0
    });
  }
  // Sort deterministic: fornitore alphabetical, then ordine ascending
  result.sort(function(a, b) {
    if (a.fornitore !== b.fornitore) return a.fornitore.localeCompare(b.fornitore);
    return (a.ordine || 0) - (b.ordine || 0);
  });
  return result;
}


function getOfferte(ss) {
  var sheet = ss.getSheetByName(SHEET_OFFERTE);
  if (!sheet) return {};
  var rows = sheet.getDataRange().getValues();
  var result = {};
  for (var i = 1; i < rows.length; i++) {
    var nome = String(rows[i][0] || '').trim();
    var html = String(rows[i][1] || '').trim();
    if (nome && html) result[nome] = html;
  }
  return result;
}


// ─── SETUP INIZIALE ──────────────────────────────────────────────────────────

/**
 * Esegui questa funzione UNA VOLTA per creare tutta la struttura dello Sheet.
 * Dati prezzi da Portale Offerte Arera XML (marzo 2026).
 * PUN/PSV: valori provvisori marzo 2026 — aggiorna ogni mese.
 */
function setupSheet() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  setupConfig(ss);
  setupFornitori(ss);
  setupOfferte(ss);
  setupOfferteDB(ss);
  Logger.log('✅ Sheet configurato! Popola il tab "Offerte_DB" con le offerte partner.');
}


function setupConfig(ss) {
  var sheet = getOrCreateSheet(ss, SHEET_CONFIG);
  sheet.clearContents();

  var headers = [['chiave', 'valore']];
  var data = [
    ['PUN_corrente',          0.1144],   // €/kWh — aggiorna ogni mese (fonte: GME)
    ['PSV_corrente',          0.3768],   // €/Smc — aggiorna ogni mese (fonte: Snam/ARERA)
    ['consumo_medio_luce_kwh', 2600],    // ISTAT media domestica nazionale
    ['consumo_medio_gas_smc',  1400],    // ISTAT media domestica nazionale
    ['last_updated',          '2026-04-01']
  ];

  sheet.getRange(1, 1, 1, 2).setValues(headers);
  sheet.getRange(2, 1, data.length, 2).setValues(data);
  formatHeader(sheet, 1, 2);
  sheet.setColumnWidth(1, 220);
  sheet.setColumnWidth(2, 160);
}


function setupFornitori(ss) {
  var sheet = getOrCreateSheet(ss, SHEET_FORNITORI);
  sheet.clearContents();

  var headers = [[
    'nome', 'piva', 'tipo',
    'avg_f0_luce', 'avg_CCV_luce', 'avg_f0_gas', 'avg_CCV_gas',
    'logo_url', 'gradient_css', 'rec', 'visible',
    'var_luce', 'var_gas'
  ]];

  // Dati reali da XML Arera (PO_Offerte_E/G_MLIBERO_20260323.xml)
  // avg_f0: prezzo fisso in €/kWh (luce) o €/Smc (gas)
  // Se var_luce/var_gas = TRUE → avg_f0 è uno spread, il JS somme PUN/PSV corrente
  var data = [
    // nome               | piva          | tipo      | f0_l    | CCV_l | f0_g    | CCV_g | logo | gradient                                     | rec   | vis  | vl    | vg
    ['Enel Energia',       '06655971007',  'entrambi',  0.1493,   151,    0.5920,   164,    '',   'linear-gradient(90deg,#5a51ff,#7b73ff)',      false,  true,  false, false],
    ['Iren',               '01178580997',  'entrambi',  0.1503,   144,    0.6260,   144,    'https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2025/08/logo_iren_2020.jpg',   'linear-gradient(90deg,#0072bc,#00a3e0)',      true,   true,  false, false],
    ['Acea Energia',       '07305361003',  'entrambi',  0.1590,   122,    0.5900,   122,    '',   'linear-gradient(90deg,#003da5,#0066cc)',      false,  true,  false, false],
    ['Eni Plenitude',      '12300020158',  'entrambi',  0.1588,   130,    0.4983,   144,    '',   'linear-gradient(90deg,#ff6b35,#ff8f65)',      false,  true,  false, false],
    ['A2A Energia',        '12883420155',  'entrambi',  0.1495,   141,    0.5200,   141,    '',   'linear-gradient(90deg,#e3001b,#ff4444)',      false,  true,  false, false],
    ['Edison',             '08526440154',  'entrambi',  0.1597,   147,    0.5983,   160,    '',   'linear-gradient(90deg,#e30613,#ff6b7a)',      false,  true,  false, false],
    ['Sorgenia',           '12874490159',  'entrambi',  0.1650,   105,    0.6500,   110,    '',   'linear-gradient(90deg,#00a651,#40d970)',      false,  true,  false, false],
    ['Engie',              '97236260152',  'entrambi',  0.1480,   138,    0.5600,   140,    'https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2024/02/engie-logo-1.png',   'linear-gradient(90deg,#009de0,#00b4f0)',      true,   true,  false, false],
    ['Magis',              '03516890238',  'entrambi',  0.0385,   159,    0.1600,   159,    'https://d11o8pt3cttu38.cloudfront.net/wp-content/uploads/sites/55/2026/03/images.png',   'linear-gradient(90deg,#e4002b,#ff3b5c)',      true,   true,  true,  true]
    //                                                  ↑ Magis: entrambe variabili (PUN+0.0385 / PSV+0.16) → var_luce=TRUE, var_gas=TRUE
  ];

  sheet.getRange(1, 1, 1, headers[0].length).setValues(headers);
  sheet.getRange(2, 1, data.length, data[0].length).setValues(data);
  formatHeader(sheet, 1, headers[0].length);

  // Larghezze colonne
  var widths = [160, 120, 80, 100, 90, 100, 90, 60, 280, 60, 60, 70, 70];
  for (var i = 0; i < widths.length; i++) {
    sheet.setColumnWidth(i + 1, widths[i]);
  }

  // Nota esplicativa nella riga sotto i dati
  sheet.getRange(data.length + 3, 1).setValue('⚠️ var_luce/var_gas = TRUE: avg_f0 è uno spread (€/kWh o €/Smc). Il JS somma PUN o PSV corrente da tab Config.');
}


function setupOfferte(ss) {
  var sheet = getOrCreateSheet(ss, SHEET_OFFERTE);
  sheet.clearContents();

  var headers = [['fornitore_nome', 'accordion_html']];
  var fornitori = [
    'Enel Energia', 'Iren', 'Acea Energia',
    'Eni Plenitude', 'A2A Energia', 'Edison',
    'Sorgenia', 'Engie', 'Magis'
  ];

  var data = fornitori.map(function(n) {
    return [n, ''];  // HTML da inserire manualmente
  });

  sheet.getRange(1, 1, 1, 2).setValues(headers);
  sheet.getRange(2, 1, data.length, 2).setValues(data);
  formatHeader(sheet, 1, 2);
  sheet.setColumnWidth(1, 160);
  sheet.setColumnWidth(2, 600);

  // Nota
  sheet.getRange(data.length + 3, 1).setValue(
    '📝 Inserisci in accordion_html il contenuto completo del <div class="acc-body"> per ogni fornitore.'
  );
}


function setupOfferteDB(ss) {
  var sheet = getOrCreateSheet(ss, SHEET_OFFERTE_DB);
  sheet.clearContents();

  var headers = [['fornitore', 'offer_name', 'tipo', 'pricing_type', 'prezzo_unitario', 'CCV_mensile', 'cta_url', 'ordine']];

  // Real partner offers — source: O&R Ops offers overview (2026-04-01)
  // Partners (confermati da Legal): Iren, Engie, Magis
  // prezzo_unitario: €/kWh (luce) o €/Smc (gas). Per variabile = spread (JS aggiunge PUN/PSV)
  // CCV_mensile: quota fissa mensile in €/mese
  var data = [
    // Iren — partner
    ['Iren', 'Iren Quick Luce Web Top',            'luce', 'fisso',     0.1503, 12, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/', 1],
    ['Iren', 'Iren 10x2 Luce Servizi Variabile',  'luce', 'variabile', 0.0199,  6, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/', 2],
    ['Iren', 'Iren Quick Web Gas Top',             'gas',  'fisso',     0.6260, 12, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/iren/offerte/', 1],
    // Engie — partner
    ['Engie', 'Resti&Risparmi Luce',               'luce', 'fisso',     0.14598, 12.40, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/', 1],
    ['Engie', 'Gas Fisso 12 Mesi',                 'gas',  'fisso',     0.5900, 13, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/engie/offerte/', 1],
    // Magis (ex AGSM) — partner
    ['Magis', 'Scudo Casa Smeraldo Luce',          'luce', 'variabile', 0.0385, 13.25, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/magis/offerte/', 1],
    ['Magis', 'Mia Smeraldo Gas',                  'gas',  'variabile', 0.1600, 13.25, 'https://www.papernest.it/luce-gas/fornitori-energia-elettrica/magis/offerte/', 1]
  ];

  sheet.getRange(1, 1, 1, headers[0].length).setValues(headers);
  sheet.getRange(2, 1, data.length, data[0].length).setValues(data);
  formatHeader(sheet, 1, headers[0].length);

  var widths = [130, 200, 60, 80, 110, 90, 400, 60];
  for (var i = 0; i < widths.length; i++) {
    sheet.setColumnWidth(i + 1, widths[i]);
  }

  sheet.getRange(data.length + 3, 1).setValue(
    '📝 Partner: Iren (4 offerte), Engie (4 offerte), Magis (2 offerte — solo variabili).\n' +
    '⚠️ Per offerte variabili, prezzo_unitario = spread. Il JS somma PUN/PSV corrente da tab Config.'
  );
}


// ─── OCR PROXY (Mindee Energy Bill) ──────────────────────────────────────────
//
// Frontend → doPost({ action: 'ocr_bolletta', file_b64, mime })
//         → Apps Script forwards to Mindee API
//         → returns normalized extraction
//
// SETUP:
//   1. Register at https://platform.mindee.com (free tier = 250 pages/month)
//   2. Grab API key from Settings → API Keys
//   3. In Apps Script: Project Settings → Script Properties → add
//        MINDEE_API_KEY = <your_key>
//   4. Redeploy Web App (POST needs new deployment)

var MINDEE_URL = 'https://api.mindee.net/v1/products/mindee/energy_bill/v1/predict';

function doPost(e) {
  try {
    var body = e && e.postData && e.postData.contents ? JSON.parse(e.postData.contents) : {};
    if (body.action !== 'ocr_bolletta') {
      return jsonOut({ ok: false, error: 'unknown action' });
    }
    var apiKey = PropertiesService.getScriptProperties().getProperty('MINDEE_API_KEY');
    if (!apiKey) {
      return jsonOut({ ok: false, error: 'MINDEE_API_KEY not configured in Script Properties' });
    }
    if (!body.file_b64) {
      return jsonOut({ ok: false, error: 'file_b64 missing' });
    }

    var bytes = Utilities.base64Decode(body.file_b64);
    var blob  = Utilities.newBlob(bytes, body.mime || 'application/pdf', 'bolletta');

    var res = UrlFetchApp.fetch(MINDEE_URL, {
      method: 'post',
      headers: { 'Authorization': 'Token ' + apiKey },
      payload: { document: blob },
      muteHttpExceptions: true
    });
    var code = res.getResponseCode();
    if (code < 200 || code >= 300) {
      return jsonOut({
        ok: false,
        error: 'mindee http ' + code,
        body: res.getContentText().slice(0, 500)
      });
    }

    var parsed = JSON.parse(res.getContentText());
    var pred = (parsed.document &&
                parsed.document.inference &&
                parsed.document.inference.prediction) || {};

    return jsonOut({
      ok:            true,
      supplier:      pickValue(pred.supplier_name),
      invoice_date:  pickValue(pred.invoice_date),
      total_amount:  pickValue(pred.total_amount || pred.total_net),
      energy_type:   guessEnergyType(pred),
      kwh_total:     sumConsumption(pred, ['kWh']),
      smc_total:     sumConsumption(pred, ['Smc', 'm3', 'Nm3']),
      raw:           pred
    });
  } catch (err) {
    return jsonOut({ ok: false, error: String(err) });
  }
}

function jsonOut(obj) {
  return ContentService
    .createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function pickValue(f) {
  if (!f) return null;
  return f.value != null ? f.value : null;
}

function guessEnergyType(pred) {
  var hits = { luce: 0, gas: 0 };
  var candidates = [].concat(
    pred.line_items     || [],
    pred.subscription   || [],
    pred.consumption    || [],
    pred.energy_consumer|| []
  );
  candidates.forEach(function(c) {
    var txt = String(c.description || c.label || c.service || '').toLowerCase();
    if (txt.indexOf('gas') >= 0 || txt.indexOf('metano') >= 0) hits.gas++;
    if (txt.indexOf('elettric') >= 0 || txt.indexOf('luce') >= 0 || txt.indexOf('energia elettr') >= 0) hits.luce++;
  });
  if (hits.gas && hits.luce) return 'dual';
  if (hits.gas)  return 'gas';
  if (hits.luce) return 'luce';
  return null;
}

function sumConsumption(pred, units) {
  var arr = pred.energy_consumer || pred.consumption || [];
  if (!arr.length) return null;
  var total = null;
  arr.forEach(function(c) {
    var u = String(c.unit || '').trim();
    if (units.indexOf(u) < 0) return;
    var v = parseFloat(c.total_consumption || c.quantity || c.value);
    if (isFinite(v)) total = (total || 0) + v;
  });
  return total;
}


// ─── HELPERS ────────────────────────────────────────────────────────────────

function getOrCreateSheet(ss, name) {
  var sheet = ss.getSheetByName(name);
  if (!sheet) sheet = ss.insertSheet(name);
  return sheet;
}

function formatHeader(sheet, row, numCols) {
  var range = sheet.getRange(row, 1, 1, numCols);
  range.setBackground('#1f2340');
  range.setFontColor('#ffffff');
  range.setFontWeight('bold');
}
