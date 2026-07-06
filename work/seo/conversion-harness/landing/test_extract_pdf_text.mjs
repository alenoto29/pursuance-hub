/* Harness locale estrattore PDF (task 2.4).
   Gira sulle fixture .tmp/raw-bills/ e confronta con ground truth pdftotext
   (.tmp/extracted-text/<slug>.txt, generata con: pdftotext -layout <pdf> <txt>).
   Le fixture NON sono committate: senza di esse l'harness esce con errore chiaro,
   nessun falso verde. Uso: node landing/test_extract_pdf_text.mjs */
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import extractor from './extract_pdf_text.js';

const here = dirname(fileURLToPath(import.meta.url));
const rawDir = join(here, '..', '.tmp', 'raw-bills');
const gtDir = join(here, '..', '.tmp', 'extracted-text');

/* soglia coverage token per fixture testuale; il fac-simile immagine DEVE fallire.
   expectedFields: valori attesi da analyzeBill (inventory + decisione 3.2) */
/* monthly_spend attesi (estensione 3.2 del 2026-07-06):
   - Iren: spesa annua 1.049,53 / 12 = 87,46
   - E.ON luce: storico 1.052,39 € su 01/02/2025-28/02/2026 (393gg → 13 mesi) = 80,95
   - E.ON gas: storico 721,09 € su 01/10/2024-28/02/2026 (516gg → 17 mesi) = 42,42
   - Plenitude gas: totale 300,60 € su dic+gen (peso stagionale 34%) → 884,12/anno → 73,68 */
const FIXTURES = [
  { file: 'iren-bolletta-fac-simile.pdf', slug: 'iren-bolletta-fac-simile', minCoverage: 0.70,
    expectedFields: { service_type: 'luce', supplier: 'Iren', annual_consumption: 4314, consumption_unit: 'kWh', monthly_spend: 87.46,
      fasce: { f1: 1082, f2: 1550, f3: 1682 }, current_unit_price: null, current_fixed_fee: null } },
  { file: '11089752.pdf', slug: '11089752', minCoverage: 0.70,
    expectedFields: { service_type: 'luce', supplier: 'E.ON', annual_consumption: 2267.67, consumption_unit: 'kWh', monthly_spend: 80.95,
      fasce: { f1: 741.203, f2: 702.66, f3: 823.804 }, current_unit_price: 0.239409, current_fixed_fee: 20.42 } },
  { file: '30841311.pdf', slug: '30841311', minCoverage: 0.70,
    expectedFields: { service_type: 'gas', supplier: 'E.ON', annual_consumption: 246.2, consumption_unit: 'Smc', monthly_spend: 42.42, fasce: null,
      current_unit_price: 0.887226, current_fixed_fee: 14.2 } },
  { file: '20939925_calle-comelli.pdf', slug: '20939925_calle-comelli', minCoverage: 0.70,
    expectedFields: { service_type: 'gas', supplier: 'Plenitude', annual_consumption: 585, consumption_unit: 'Smc', monthly_spend: 73.68, fasce: null,
      current_unit_price: 0.727838, current_fixed_fee: 15.875 } },
  /* Edison: fac-simile guida, Type0 senza ToUnicode → coverage parziale; nessun pattern consumo attivo (inventory) */
  { file: 'edison_bolletta.PDF', slug: 'edison_bolletta', minCoverage: 0.50,
    expectedFields: { supplier: 'Edison', annual_consumption: null, monthly_spend: null, fasce: null,
      current_unit_price: null, current_fixed_fee: null } },
  { file: 'bolletta-luce-fac-simile.pdf', slug: 'bolletta-luce-fac-simile', expectFail: true },
];

function normalize(s) {
  return s.toLowerCase()
    .replace(/ﬁ/g, 'fi').replace(/ﬂ/g, 'fl')
    .replace(/[‘’ʼ]/g, "'")
    .normalize('NFC');
}

function tokens(s) {
  const out = new Set();
  for (const t of normalize(s).split(/[^0-9a-zà-ú]+/i)) {
    if (t.length >= 4) out.add(t);
  }
  return out;
}

const missing = FIXTURES.filter(f => !existsSync(join(rawDir, f.file)));
if (missing.length > 0) {
  console.error('FIXTURE MANCANTI in ' + rawDir + ':');
  for (const m of missing) console.error('  - ' + m.file);
  console.error('Recuperarle prima di lanciare l\'harness (non sono committate, vedi NEXT_STEPS.md).');
  process.exit(2);
}

let failures = 0;
for (const fx of FIXTURES) {
  const pdf = readFileSync(join(rawDir, fx.file));
  const t0 = Date.now();
  const res = await extractor.extractText(pdf.buffer.slice(pdf.byteOffset, pdf.byteOffset + pdf.byteLength));
  const ms = Date.now() - t0;

  if (fx.expectFail) {
    /* caso negativo: il gate di analyzeBill DEVE respingere */
    const analysis = await extractor.analyzeBill(pdf.buffer.slice(pdf.byteOffset, pdf.byteOffset + pdf.byteLength));
    const verdict = analysis.ok ? 'FAIL (il gate doveva respingere la fixture immagine)' : 'PASS (gate respinge, degrada a manuale)';
    if (analysis.ok) failures++;
    console.log(`${fx.file}: ${verdict} [reason=${analysis.reason} chars=${res.text.length} ${ms}ms]`);
    continue;
  }

  const gtPath = join(gtDir, fx.slug + '.txt');
  if (!existsSync(gtPath)) {
    console.error(`${fx.file}: ground truth mancante (${gtPath}) — rigenerare con pdftotext -layout`);
    failures++;
    continue;
  }
  const gt = tokens(readFileSync(gtPath, 'utf8'));
  const got = tokens(res.text);
  let hit = 0;
  const misses = [];
  for (const t of gt) {
    if (got.has(t)) hit++;
    else if (misses.length < 12) misses.push(t);
  }
  const coverage = gt.size > 0 ? hit / gt.size : 0;
  let pass = res.ok && coverage >= fx.minCoverage;
  console.log(`${fx.file}: ${pass ? 'PASS' : 'FAIL'} coverage=${(coverage * 100).toFixed(1)}% (${hit}/${gt.size} token, soglia ${fx.minCoverage * 100}%) chars=${res.text.length} ${ms}ms${res.ok ? '' : ' reason=' + res.reason}`);
  if (!pass && misses.length) console.log('   token mancanti (sample): ' + misses.join(', '));

  /* mapping campi (task 4.3) */
  if (fx.expectedFields) {
    const analysis = await extractor.analyzeBill(pdf.buffer.slice(pdf.byteOffset, pdf.byteOffset + pdf.byteLength));
    if (!analysis.ok) {
      console.log(`   campi: FAIL (gate respinto: ${analysis.reason})`);
      pass = false;
    } else {
      const diffs = [];
      for (const [k, want] of Object.entries(fx.expectedFields)) {
        const got = analysis.fields[k];
        /* confronto deep per oggetti (fasce), stretto per il resto */
        if (JSON.stringify(got) !== JSON.stringify(want)) diffs.push(`${k}: atteso ${JSON.stringify(want)}, avuto ${JSON.stringify(got)}`);
      }
      if (diffs.length) { console.log('   campi: FAIL ' + diffs.join(' | ')); pass = false; }
      else console.log('   campi: PASS ' + JSON.stringify(analysis.fields));
    }
  }
  if (!pass) failures++;
}

process.exit(failures > 0 ? 1 : 0);
