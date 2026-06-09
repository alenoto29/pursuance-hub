const DT_ELECTRICITY_SPREADSHEET_ID = '1VQ_VyphjLWd1_wsDE9WB-hF1xEZW7ZAVDX_3TbXdxuQ';
const DT_GAS_SPREADSHEET_ID = '1xVjMtn8g8FO7eMcGmTx9vma8522R1r1xUNygOwKCOEc';
const DT_REFERENCE_URL = 'https://raw.githubusercontent.com/alenoto29/SKILLS/main/data/distributori-data.json';
const DT_CACHE_SECONDS = 21600;

function doGet(e) {
  if (e && e.parameter && e.parameter.action === 'places') {
    var cb = e.parameter.callback || '__dtData__';
    var data = getReferenceData_();
    return ContentService
      .createTextOutput(cb + '(' + JSON.stringify(data) + ')')
      .setMimeType(ContentService.MimeType.JAVASCRIPT);
  }
  return HtmlService.createTemplateFromFile('Index')
    .evaluate()
    .setTitle('Trova il tuo distributore')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

function searchLocations(rawQuery) {
  const query = normalize_(rawQuery);
  if (query.length < 2) return [];

  const cache = CacheService.getScriptCache();
  const cacheKey = 'dt:q:' + Utilities.base64EncodeWebSafe(query).slice(0, 80);
  const cached = cache.get(cacheKey);
  if (cached) return JSON.parse(cached);

  const reference = getReferenceData_();
  const numeric = /^\d+$/.test(query);
  const matches = reference.places
    .map(function (place) {
      const municipality = place[0];
      const province = place[1];
      const region = place[2];
      const caps = place[3];
      const name = normalize_(municipality + ' ' + province + ' ' + region);
      let score = 99;
      if (numeric) {
        if (caps.indexOf(query) !== -1) score = 0;
        else if (caps.some(function (cap) { return cap.indexOf(query) === 0; })) score = 1;
      } else if (name === query) score = 0;
      else if (name.indexOf(query) === 0) score = 1;
      else if (name.split(' ').some(function (word) { return word.indexOf(query) === 0; })) score = 2;
      else if (name.indexOf(query) !== -1) score = 3;
      return { place: place, score: score };
    })
    .filter(function (item) { return item.score < 99; })
    .sort(function (a, b) {
      return a.score - b.score || a.place[0].localeCompare(b.place[0], 'it');
    })
    .slice(0, 8);

  const keys = {};
  matches.forEach(function (item) {
    keys[placeKey_(item.place[0], item.place[1])] = true;
  });
  const live = readLiveDistributors_(keys);

  const result = matches.map(function (item) {
    const place = item.place;
    const key = placeKey_(place[0], place[1]);
    return {
      municipality: place[0],
      province: place[1],
      region: place[2],
      caps: place[3],
      electricity: uniqueOperators_(live[key] ? live[key].electricity : []),
      gas: uniqueOperators_(live[key] ? live[key].gas : [])
    };
  });

  const serialized = JSON.stringify(result);
  if (serialized.length < 95000) cache.put(cacheKey, serialized, DT_CACHE_SECONDS);
  return result;
}

function getReferenceData_() {
  const cache = CacheService.getScriptCache();
  const count = Number(cache.get('dt:reference:count') || 0);
  if (count) {
    let cached = '';
    for (let index = 0; index < count; index += 1) {
      const chunk = cache.get('dt:reference:' + index);
      if (!chunk) {
        cached = '';
        break;
      }
      cached += chunk;
    }
    if (cached) return JSON.parse(cached);
  }

  const response = UrlFetchApp.fetch(DT_REFERENCE_URL, {
    muteHttpExceptions: true,
    followRedirects: true
  });
  if (response.getResponseCode() !== 200) {
    throw new Error('Impossibile caricare il riferimento CAP: HTTP ' + response.getResponseCode());
  }
  const raw = response.getContentText('UTF-8');
  const chunkSize = 85000;
  const chunks = [];
  for (let start = 0; start < raw.length; start += chunkSize) {
    chunks.push(raw.slice(start, start + chunkSize));
  }
  chunks.forEach(function (chunk, index) {
    cache.put('dt:reference:' + index, chunk, DT_CACHE_SECONDS);
  });
  cache.put('dt:reference:count', String(chunks.length), DT_CACHE_SECONDS);
  return JSON.parse(raw);
}

function readLiveDistributors_(wantedKeys) {
  const result = {};
  Object.keys(wantedKeys).forEach(function (key) {
    result[key] = { electricity: [], gas: [] };
  });

  [
    { id: DT_ELECTRICITY_SPREADSHEET_ID, service: 'electricity' },
    { id: DT_GAS_SPREADSHEET_ID, service: 'gas' }
  ].forEach(function (source) {
    const spreadsheet = SpreadsheetApp.openById(source.id);
    spreadsheet.getSheets().forEach(function (sheet) {
    if (sheet.getLastRow() < 2 || sheet.getLastColumn() < 9) return;
    const values = sheet.getDataRange().getDisplayValues();
    const headers = values[0].map(function (value) { return value.trim().toUpperCase(); });
    const indexes = headerIndexes_(headers);
    if (indexes.municipality < 0 || indexes.province < 0 || indexes.name < 0) return;
    const service = source.service;

    values.slice(1).forEach(function (row) {
      if (service === 'gas' && indexes.status >= 0 && row[indexes.status].trim() !== 'Attivo') return;
      const key = placeKey_(row[indexes.municipality], row[indexes.province]);
      if (!wantedKeys[key]) return;
      const phones = splitPhones_(row[indexes.phone] || '');
      const operator = {
        name: row[indexes.name].trim(),
        phones: phones,
        website: normalizeUrl_(row[indexes.website] || '')
      };
      if (service === 'gas' && indexes.gasType >= 0) {
        operator.gasType = row[indexes.gasType].trim();
      }
      result[key][service].push(operator);
    });
    });
  });
  return result;
}

function headerIndexes_(headers) {
  return {
    municipality: headers.indexOf('COMUNE'),
    province: headers.indexOf('PROVINCIA'),
    name: headers.indexOf('RAGIONE SOCIALE'),
    website: headers.indexOf('SITO WEB'),
    phone: headers.indexOf('NUMERO DI PRONTO INTERVENTO'),
    status: headers.indexOf('STATO'),
    gasType: headers.indexOf('TIPO GAS')
  };
}

function uniqueOperators_(operators) {
  const seen = {};
  return operators.filter(function (operator) {
    const key = JSON.stringify(operator);
    if (seen[key]) return false;
    seen[key] = true;
    return true;
  }).sort(function (a, b) { return a.name.localeCompare(b.name, 'it'); });
}

function splitPhones_(value) {
  const phones = [];
  String(value).split(/\s*-\s*|\s*[;,]\s*/).forEach(function (part) {
    const trimmed = part.trim();
    let digits = '';
    if (/^\d+(?:[.,]\d+)?e\+?\d+$/i.test(trimmed)) {
      digits = String(Math.round(Number(trimmed.replace(',', '.'))));
    } else if (/^\d+\.0+$/.test(trimmed)) {
      digits = trimmed.slice(0, trimmed.indexOf('.'));
    } else {
      digits = trimmed.replace(/\D/g, '');
    }
    if (digits && phones.indexOf(digits) === -1) phones.push(digits);
  });
  return phones;
}

function normalizeUrl_(value) {
  const url = String(value || '').trim();
  if (!url) return '';
  return /^https?:\/\//i.test(url) ? url : 'https://' + url;
}

function placeKey_(municipality, province) {
  return normalize_(municipality) + '|' + String(province || '').trim().toUpperCase();
}

function normalize_(value) {
  return String(value || '')
    .toLocaleLowerCase('it')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}
