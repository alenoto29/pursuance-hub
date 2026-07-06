import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const base = '/Users/emanuele.sorgona/Desktop/reviews';
const rows = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v3_rows.json`, 'utf8'));
const summary = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v3_summary.json`, 'utf8'));
const outputPath = `${base}/runs/octopus/sentiment/octopus_sentiment_scores_revised_v3_readable.xlsx`;

const wb = Workbook.create();
const ws = wb.worksheets.add('review_v3_readable');
const flagsWs = wb.worksheets.add('review_flags');
const summaryWs = wb.worksheets.add('summary');

const headers = [
  'id', 'cluster', 'autore', 'commento', 'v3_score', 'v3_label', 'v3_band', 'motivazione_v3',
  'v2_score', 'delta_v3_vs_v2', 'v2_label', 'review_priority', 'old_score', 'old_label'
];
const data = rows.map(r => [
  r.id, r.cluster, r.autore, r.commento, r.v3_score, r.v3_label, r.v3_band, r.motivazione_v3,
  r.new_score, r.delta_v3_vs_v2, r.new_label, r.review_priority, r.old_score, r.old_label
]);
ws.getRange(`A1:N${data.length + 1}`).values = [headers, ...data];

ws.getRange('A1:N1').format = {
  fill: '#173B3F',
  font: { bold: true, color: '#FFFFFF' },
  wrapText: true,
  verticalAlignment: 'middle'
};
ws.getRange(`A1:N${data.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
ws.getRange(`E2:E${data.length + 1}`).format.numberFormat = '0.00';
ws.getRange(`I2:J${data.length + 1}`).format.numberFormat = '0.0000';
ws.getRange(`M2:M${data.length + 1}`).format.numberFormat = '0.0000';

for (let i = 0; i < rows.length; i++) {
  const rowNum = i + 2;
  const r = rows[i];
  let scoreFill = '#FFF4CC';
  let scoreFont = '#6B4E00';
  if (r.v3_score >= 0.75) { scoreFill = '#1F7A4D'; scoreFont = '#FFFFFF'; }
  else if (r.v3_score >= 0.40) { scoreFill = '#9AD6B1'; scoreFont = '#0B3D25'; }
  else if (r.v3_score > 0.15) { scoreFill = '#DDF2DF'; scoreFont = '#1F5F36'; }
  else if (r.v3_score >= -0.15) { scoreFill = '#F2F2F2'; scoreFont = '#3D3D3D'; }
  else if (r.v3_score >= -0.40) { scoreFill = '#F8D7A8'; scoreFont = '#6F3F00'; }
  else { scoreFill = '#B94343'; scoreFont = '#FFFFFF'; }
  ws.getRange(`E${rowNum}:G${rowNum}`).format = { fill: scoreFill, font: { bold: true, color: scoreFont }, horizontalAlignment: 'center', verticalAlignment: 'middle', wrapText: true };
  ws.getRange(`H${rowNum}:H${rowNum}`).format = { fill: '#F7FAFC', font: { color: '#1F2933' }, wrapText: true };
  if (r.review_priority === 'alta') {
    ws.getRange(`J${rowNum}:L${rowNum}`).format = { fill: '#FCE8E6', font: { color: '#7A1B14', bold: true }, wrapText: true };
  } else if (r.review_priority === 'media') {
    ws.getRange(`J${rowNum}:L${rowNum}`).format = { fill: '#FFF4CC', font: { color: '#6B4E00' }, wrapText: true };
  }
}

const flagHeaders = ['id', 'cluster', 'autore', 'commento', 'v3_score', 'v3_label', 'motivazione_v3', 'v2_score', 'delta_v3_vs_v2', 'v2_label', 'priority'];
const flagRows = rows
  .filter(r => Math.abs(r.delta_v3_vs_v2) >= 0.15 || r.new_label !== r.v3_label)
  .sort((a, b) => Math.abs(b.delta_v3_vs_v2) - Math.abs(a.delta_v3_vs_v2))
  .map(r => [r.id, r.cluster, r.autore, r.commento, r.v3_score, r.v3_label, r.motivazione_v3, r.new_score, r.delta_v3_vs_v2, r.new_label, r.review_priority]);
flagsWs.getRange(`A1:K${flagRows.length + 1}`).values = [flagHeaders, ...flagRows];
flagsWs.getRange('A1:K1').format = { fill: '#8A3B12', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
flagsWs.getRange(`A1:K${flagRows.length + 1}`).format = { wrapText: true, verticalAlignment: 'top' };
flagsWs.getRange('A1:K1').format = { fill: '#8A3B12', font: { bold: true, color: '#FFFFFF' }, wrapText: true };
flagsWs.getRange(`E2:E${flagRows.length + 1}`).format.numberFormat = '0.00';
flagsWs.getRange(`H2:I${flagRows.length + 1}`).format.numberFormat = '0.0000';

for (let i = 0; i < flagRows.length; i++) {
  const rowNum = i + 2;
  const r = rows.find(x => x.id === flagRows[i][0]);
  let fill = r.v3_score >= 0.40 ? '#DDF2DF' : r.v3_score <= -0.16 ? '#FCE8E6' : '#F2F2F2';
  flagsWs.getRange(`E${rowNum}:G${rowNum}`).format = { fill, font: { bold: true }, wrapText: true };
}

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
summaryWs.getRange('A1:B1').format = { fill: '#173B3F', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange('A14:H14').format = { fill: '#173B3F', font: { bold: true, color: '#FFFFFF' } };
summaryWs.getRange(`B2:H${summaryRows.length}`).format.numberFormat = '0.0000';

const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(outputPath);
