import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const base = '/Users/emanuele.sorgona/Desktop/reviews';
const rows = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v3_rows.json`, 'utf8'));
const summary = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v3_summary.json`, 'utf8'));
const outputPath = `${base}/runs/octopus/sentiment/octopus_sentiment_scores_revised_v3.xlsx`;

const wb = Workbook.create();
const ws = wb.worksheets.add('sentiment_v3');
const summaryWs = wb.worksheets.add('summary');
const flagsWs = wb.worksheets.add('review_flags');

const headers = [
  'id', 'cluster', 'autore', 'old_score', 'v2_score', 'v3_score', 'delta_v3_vs_v2',
  'old_label', 'v2_label', 'v3_label', 'v3_band', 'review_priority', 'commento', 'motivazione_v3'
];
const data = rows.map(r => [
  r.id, r.cluster, r.autore, r.old_score, r.new_score, r.v3_score, r.delta_v3_vs_v2,
  r.old_label, r.new_label, r.v3_label, r.v3_band, r.review_priority, r.commento, r.motivazione_v3
]);
ws.getRange(`A1:N${data.length + 1}`).values = [headers, ...data];
ws.getRange('A1:N1').format = { fill: '#1F4E5F', font: { bold: true, color: '#FFFFFF' } };
ws.getRange(`D2:G${data.length + 1}`).format.numberFormat = '0.0000';
ws.getRange(`A1:N${data.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
ws.getRange('A1:N1').format = { fill: '#1F4E5F', font: { bold: true, color: '#FFFFFF' }, wrapText: true };

const summaryRows = [
  ['metric', 'value'],
  ['commenti_totali', summary.n],
  ['v2_avg_sentiment', summary.v2_avg],
  ['v3_avg_sentiment', summary.v3_avg],
  ['delta_avg_v3_vs_v2', +(summary.v3_avg - summary.v2_avg).toFixed(4)],
  ['v3_median', summary.v3_median],
  ['righe_modificate_abs_delta>=0.15', summary.changed_abs_015],
  ['righe_modificate_abs_delta>=0.30', summary.changed_abs_030],
  ['label_changes_v2_to_v3', summary.label_changes],
  ['v3_positivi', summary.labels_v3.positivo],
  ['v3_neutri', summary.labels_v3.neutro],
  ['v3_negativi', summary.labels_v3.negativo],
  [],
  ['cluster', 'n', 'v2_avg', 'v3_avg', 'delta_avg', 'v3_positive', 'v3_neutral', 'v3_negative'],
  ...summary.clusters.map(c => [c.cluster, c.n, c.v2_avg, c.v3_avg, c.delta_avg, c.v3_positive, c.v3_neutral, c.v3_negative])
];
summaryWs.getRange(`A1:H${summaryRows.length}`).values = summaryRows;
summaryWs.getRange('A1:B1').format = { fill: '#1F4E5F', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange('A14:H14').format = { fill: '#1F4E5F', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange(`B2:H${summaryRows.length}`).format.numberFormat = '0.0000';

const flagHeaders = ['id', 'cluster', 'autore', 'v2_score', 'v3_score', 'delta_v3_vs_v2', 'v2_label', 'v3_label', 'priority', 'motivazione_v3', 'commento'];
const flagRows = rows
  .filter(r => Math.abs(r.delta_v3_vs_v2) >= 0.15 || r.new_label !== r.v3_label)
  .sort((a, b) => Math.abs(b.delta_v3_vs_v2) - Math.abs(a.delta_v3_vs_v2))
  .map(r => [r.id, r.cluster, r.autore, r.new_score, r.v3_score, r.delta_v3_vs_v2, r.new_label, r.v3_label, r.review_priority, r.motivazione_v3, r.commento]);
flagsWs.getRange(`A1:K${flagRows.length + 1}`).values = [flagHeaders, ...flagRows];
flagsWs.getRange('A1:K1').format = { fill: '#8A3B12', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
flagsWs.getRange(`D2:F${flagRows.length + 1}`).format.numberFormat = '0.0000';
flagsWs.getRange(`A1:K${flagRows.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
flagsWs.getRange('A1:K1').format = { fill: '#8A3B12', font: { bold: true, color: '#FFFFFF' }, wrapText: true };

const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(outputPath);
