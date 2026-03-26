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

var SHEET_FORNITORI = 'Fornitori';
var SHEET_OFFERTE   = 'Offerte';
var SHEET_CONFIG    = 'Config';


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
    config:    getConfig(ss),
    fornitori: getFornitori(ss),
    offerte:   getOfferte(ss)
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
      var_luce:    r[11] === true || String(r[11]).toUpperCase() === 'TRUE',
      var_gas:     r[12] === true || String(r[12]).toUpperCase() === 'TRUE'
    });
  }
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
  SpreadsheetApp.getUi().alert('✅ Sheet configurato! Aggiungi l\'HTML delle schede nel tab "Offerte".');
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
    ['last_updated',          '2026-03-26']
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
    ['Iren',               '01178580997',  'entrambi',  0.1557,   150,    0.6983,   151,    '',   'linear-gradient(90deg,#0072bc,#00a3e0)',      false,  true,  false, false],
    ['Acea Energia',       '07305361003',  'entrambi',  0.1590,   122,    0.5900,   122,    '',   'linear-gradient(90deg,#003da5,#0066cc)',      false,  true,  false, false],
    ['Eni Plenitude',      '12300020158',  'entrambi',  0.1588,   130,    0.4983,   144,    '',   'linear-gradient(90deg,#ff6b35,#ff8f65)',      false,  true,  false, false],
    ['A2A Energia',        '12883420155',  'entrambi',  0.1495,   141,    0.5200,   141,    '',   'linear-gradient(90deg,#e3001b,#ff4444)',      false,  true,  false, false],
    ['Edison',             '08526440154',  'entrambi',  0.1597,   147,    0.5983,   160,    '',   'linear-gradient(90deg,#e30613,#ff6b7a)',      true,   true,  false, false],
    ['Sorgenia',           '12874490159',  'entrambi',  0.1650,   105,    0.6500,   110,    '',   'linear-gradient(90deg,#00a651,#40d970)',      true,   true,  false, false],
    ['Illumia',            '02356770988',  'entrambi',  0.1321,   143,    0.1593,   142,    '',   'linear-gradient(90deg,#f7941d,#ffa940)',      true,   true,  false, true]
    //                                                                             ↑ gas variabile (spread PSV+0.159) → var_gas=TRUE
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
    'Sorgenia', 'Illumia'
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
