import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const base = '/Users/emanuele.sorgona/Desktop/reviews';
const rows = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v4_rows.json`, 'utf8'));
const summary = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v4_summary.json`, 'utf8'));
const outputPath = `${base}/runs/octopus/sentiment/octopus_sentiment_scores_revised_v4_readable.xlsx`;

const wb = Workbook.create();
const ws = wb.worksheets.add('review_v4_readable');
const flagsWs = wb.worksheets.add('changed_vs_v3');
const calibWs = wb.worksheets.add('calibration_rules');
const summaryWs = wb.worksheets.add('summary');

const headers = [
  'id', 'cluster', 'autore', 'commento', 'v4_score', 'v4_label', 'v4_band', 'motivazione_v4',
  'v3_score', 'delta_v4_vs_v3', 'v2_score', 'delta_v4_vs_v2', 'review_priority', 'v2_label'
];
const data = rows.map(r => [
  r.id, r.cluster, r.autore, r.commento, r.v4_score, r.v4_label, r.v4_band, r.motivazione_v4,
  r.v3_score, r.delta_v4_vs_v3, r.new_score, r.delta_v4_vs_v2, r.review_priority, r.new_label
]);
ws.getRange(`A1:N${data.length + 1}`).values = [headers, ...data];
ws.getRange('A1:N1').format = { fill: '#143D45', font: { bold: true, color: '#FFFFFF' }, wrapText: true, verticalAlignment: 'middle' };
ws.getRange(`A1:N${data.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
ws.getRange(`E2:E${data.length + 1}`).format.numberFormat = '0.00';
ws.getRange(`I2:L${data.length + 1}`).format.numberFormat = '0.0000';

for (let i = 0; i < rows.length; i++) {
  const rowNum = i + 2;
  const r = rows[i];
  let scoreFill = '#F2F2F2';
  let scoreFont = '#333333';
  if (r.v4_score >= 0.85) { scoreFill = '#0B5D3B'; scoreFont = '#FFFFFF'; }
  else if (r.v4_score >= 0.70) { scoreFill = '#2E8B57'; scoreFont = '#FFFFFF'; }
  else if (r.v4_score >= 0.50) { scoreFill = '#9AD6B1'; scoreFont = '#0B3D25'; }
  else if (r.v4_score > 0.15) { scoreFill = '#DDF2DF'; scoreFont = '#1F5F36'; }
  else if (r.v4_score >= -0.15) { scoreFill = '#EFEFEF'; scoreFont = '#333333'; }
  else if (r.v4_score >= -0.40) { scoreFill = '#F8D7A8'; scoreFont = '#6F3F00'; }
  else { scoreFill = '#B94343'; scoreFont = '#FFFFFF'; }
  ws.getRange(`E${rowNum}:G${rowNum}`).format = { fill: scoreFill, font: { bold: true, color: scoreFont }, horizontalAlignment: 'center', verticalAlignment: 'middle', wrapText: true };
  ws.getRange(`H${rowNum}:H${rowNum}`).format = { fill: '#F7FAFC', font: { color: '#1F2933' }, wrapText: true };
  if (Math.abs(r.delta_v4_vs_v3) >= 0.1) {
    ws.getRange(`I${rowNum}:J${rowNum}`).format = { fill: '#E9D8FD', font: { color: '#44337A', bold: true }, wrapText: true };
  } else if (Math.abs(r.delta_v4_vs_v3) >= 0.05) {
    ws.getRange(`I${rowNum}:J${rowNum}`).format = { fill: '#F3E8FF', font: { color: '#553C9A' }, wrapText: true };
  }
  if (r.review_priority === 'alta') {
    ws.getRange(`K${rowNum}:M${rowNum}`).format = { fill: '#FCE8E6', font: { color: '#7A1B14', bold: true }, wrapText: true };
  } else if (r.review_priority === 'media') {
    ws.getRange(`K${rowNum}:M${rowNum}`).format = { fill: '#FFF4CC', font: { color: '#6B4E00' }, wrapText: true };
  }
}

const changedHeaders = ['id', 'autore', 'cluster', 'commento', 'v3_score', 'v4_score', 'delta_v4_vs_v3', 'motivazione_v4'];
const changedRows = rows
  .filter(r => Math.abs(r.delta_v4_vs_v3) >= 0.05)
  .sort((a, b) => Math.abs(b.delta_v4_vs_v3) - Math.abs(a.delta_v4_vs_v3))
  .map(r => [r.id, r.autore, r.cluster, r.commento, r.v3_score, r.v4_score, r.delta_v4_vs_v3, r.motivazione_v4]);
flagsWs.getRange(`A1:H${changedRows.length + 1}`).values = [changedHeaders, ...changedRows];
flagsWs.getRange('A1:H1').format = { fill: '#5B2C6F', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
flagsWs.getRange(`A1:H${changedRows.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
flagsWs.getRange('A1:H1').format = { fill: '#5B2C6F', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
flagsWs.getRange(`E2:G${changedRows.length + 1}`).format.numberFormat = '0.0000';

const rules = [
  ['Fascia', 'Quando usarla', 'Esempi/pattern'],
  ['+0.20 / +0.45', 'positivo breve o poco dettagliato', 'ottimo; consiglio; passato da poco con risparmio stimato'],
  ['+0.50 / +0.65', 'positivo moderato con 1-2 prove concrete', 'tutto ok + vantaggio; molto bene + un beneficio'],
  ['+0.70 / +0.80', 'positivo forte con esperienza diretta e piu prove', 'risparmio + assistenza; prezzi + cambio tariffa; no problemi'],
  ['+0.85 / +0.95', 'molto forte: esperienza lunga, multi-evidenza, raccomandazione/no problemi', 'due anni senza problemi + tariffa aggiornata; benissimo + servizio perfetto'],
  ['caveat minore', 'abbassa di circa 0.05/0.10, non ribalta il voto', 'non i piu bassi; non hanno app; offerte migliori altrove'],
  ['cambio per competitor migliore', 'resta vicino al neutro/positivo lieve se il giudizio su Octopus e buono', 'sono passato a ENI ma non posso che parlarne bene'],
  ['problema risolto bene', 'non e negativo automatico', 'errore rilevato da loro; sconto; niente da dire'],
];
calibWs.getRange(`A1:C${rules.length}`).values = rules;
calibWs.getRange('A1:C1').format = { fill: '#143D45', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
calibWs.getRange(`A1:C${rules.length}`).format = { wrapText: true, verticalAlignment: 'top' };

const summaryRows = [
  ['metric', 'value'],
  ['commenti_totali', summary.n],
  ['v2_avg_sentiment', summary.v2_avg],
  ['v3_avg_sentiment', summary.v3_avg],
  ['v4_avg_sentiment', summary.v4_avg],
  ['delta_avg_v4_vs_v3', +(summary.v4_avg - summary.v3_avg).toFixed(4)],
  ['delta_avg_v4_vs_v2', +(summary.v4_avg - summary.v2_avg).toFixed(4)],
  ['v4_median', summary.v4_median],
  ['righe_modificate_v4_vs_v3_abs_delta>=0.05', summary.changed_v4_vs_v3_abs_005],
  ['righe_modificate_v4_vs_v3_abs_delta>=0.10', summary.changed_v4_vs_v3_abs_010],
  ['label_changes_v3_to_v4', summary.label_changes_v3_to_v4],
  ['v4_positivi', summary.labels_v4.positivo],
  ['v4_neutri', summary.labels_v4.neutro],
  ['v4_negativi', summary.labels_v4.negativo],
  [],
  ['cluster', 'n', 'v2_avg', 'v3_avg', 'v4_avg', 'delta_v4_vs_v3', 'delta_v4_vs_v2', 'v4_positive', 'v4_neutral', 'v4_negative'],
  ...summary.clusters.map(c => [c.cluster, c.n, c.v2_avg, c.v3_avg, c.v4_avg, c.delta_v4_vs_v3, c.delta_v4_vs_v2, c.v4_positive, c.v4_neutral, c.v4_negative])
];
summaryWs.getRange(`A1:J${summaryRows.length}`).values = summaryRows;
summaryWs.getRange('A1:B1').format = { fill: '#143D45', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange('A16:J16').format = { fill: '#143D45', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange(`B2:J${summaryRows.length}`).format.numberFormat = '0.0000';

const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(outputPath);
