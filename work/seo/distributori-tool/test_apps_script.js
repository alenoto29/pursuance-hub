const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const cache = new Map();
global.CacheService = {
  getScriptCache() {
    return {
      get(key) { return cache.get(key) || null; },
      put(key, value) { cache.set(key, value); }
    };
  }
};
global.Utilities = {
  base64EncodeWebSafe(value) { return Buffer.from(value).toString('base64url'); }
};
global.UrlFetchApp = {
  fetch() {
    const body = fs.readFileSync('data/distributors.compact.json', 'utf8');
    return { getResponseCode: () => 200, getContentText: () => body };
  }
};

const electricityRows = [
  ['REGIONE', 'PROVINCIA', 'COMUNE', 'RAGIONE SOCIALE', 'PARTITA IVA', 'ID_SOGGETTO', 'INDIRIZZO', 'SITO WEB', 'NUMERO DI PRONTO INTERVENTO'],
  ['Sicilia', 'TP', 'Trapani', 'E-DISTRIBUZIONE S.P.A.', '05779711000', '435', 'Via Domenico Cimarosa 4', 'http://www.e-distribuzione.it', '803500']
];
const emptyRows = [];
const gasRows = [
  ['REGIONE', 'PROVINCIA', 'COMUNE', 'RAGIONE SOCIALE', 'PARTITA IVA', 'ID_SOGGETTO', 'INDIRIZZO', 'SITO WEB', 'NUMERO DI PRONTO INTERVENTO', 'STATO', 'TIPO GAS', 'CODICE PDR'],
  ['Sicilia', 'TP', 'Trapani', 'ITALGAS RETI S.P.A.', '00489490011', '807', 'Largo Regio Parco 11', 'http://www.italgas.it', '8.00900999E8', 'Attivo', 'Gas naturale', '0088']
];
const makeSheet = (rows) => ({
  getLastRow: () => rows.length,
  getLastColumn: () => rows.length ? rows[0].length : 0,
  getDataRange: () => ({ getDisplayValues: () => rows })
});
global.SpreadsheetApp = {
  openById(id) {
    if (id === '1VQ_VyphjLWd1_wsDE9WB-hF1xEZW7ZAVDX_3TbXdxuQ') {
      return { getSheets: () => [makeSheet(electricityRows), makeSheet(emptyRows)] };
    }
    if (id === '1xVjMtn8g8FO7eMcGmTx9vma8522R1r1xUNygOwKCOEc') {
      return { getSheets: () => [makeSheet(gasRows)] };
    }
    throw new Error(`Unexpected spreadsheet ${id}`);
  }
};
global.HtmlService = {
  XFrameOptionsMode: { ALLOWALL: 'ALLOWALL' },
  createTemplateFromFile() { throw new Error('doGet is not exercised in this unit test'); }
};

vm.runInThisContext(fs.readFileSync('apps-script/Code.gs', 'utf8'), { filename: 'Code.gs' });

const results = searchLocations('91100');
assert.equal(results.length, 1);
assert.equal(results[0].municipality, 'Trapani');
assert.equal(results[0].electricity[0].name, 'E-DISTRIBUZIONE S.P.A.');
assert.equal(results[0].electricity[0].phones[0], '803500');
assert.equal(results[0].gas[0].name, 'ITALGAS RETI S.P.A.');
assert.equal(results[0].gas[0].phones[0], '800900999');
console.log('Apps Script backend checks passed');
