import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';
const base = '/Users/emanuele.sorgona/Desktop/reviews';
const rows = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v5_rows.json`, 'utf8'));
const summary = JSON.parse(await fs.readFile(`${base}/tmp/octopus_sentiment_v5_summary.json`, 'utf8'));
const outputPath = `${base}/runs/octopus/sentiment/octopus_sentiment_scores_revised_v5_readable.xlsx`;
const wb = Workbook.create();
const ws = wb.worksheets.add('review_v5_readable');
const changedWs = wb.worksheets.add('changed_vs_v4');
const summaryWs = wb.worksheets.add('summary');
const headers = ['id','cluster','autore','commento','v5_score','v5_label','v5_band','motivazione_v5','v4_score','delta_v5_vs_v4','v2_score','delta_v5_vs_v2','review_priority','v2_label'];
const data = rows.map(r=>[r.id,r.cluster,r.autore,r.commento,r.v5_score,r.v5_label,r.v5_band,r.motivazione_v5,r.v4_score,r.delta_v5_vs_v4,r.new_score,r.delta_v5_vs_v2,r.review_priority,r.new_label]);
ws.getRange(`A1:N${data.length+1}`).values=[headers,...data];
ws.getRange('A1:N1').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'middle'};
ws.getRange(`A1:N${data.length+1}`).format={wrapText:true,verticalAlignment:'top'};
ws.getRange(`E2:E${data.length+1}`).format.numberFormat='0.00';
ws.getRange(`I2:L${data.length+1}`).format.numberFormat='0.0000';
for (let i=0;i<rows.length;i++) {
 const rowNum=i+2; const r=rows[i];
 let fill='#EFEFEF', font='#333333';
 if (r.v5_score>=0.85) {fill='#0B5D3B';font='#FFFFFF'}
 else if (r.v5_score>=0.70) {fill='#2E8B57';font='#FFFFFF'}
 else if (r.v5_score>=0.50) {fill='#9AD6B1';font='#0B3D25'}
 else if (r.v5_score>0.15) {fill='#DDF2DF';font='#1F5F36'}
 else if (r.v5_score>=-0.15) {fill='#EFEFEF';font='#333333'}
 else if (r.v5_score>=-0.40) {fill='#F8D7A8';font='#6F3F00'}
 else {fill='#B94343';font='#FFFFFF'}
 ws.getRange(`E${rowNum}:G${rowNum}`).format={fill,font:{bold:true,color:font},horizontalAlignment:'center',verticalAlignment:'middle',wrapText:true};
 ws.getRange(`H${rowNum}:H${rowNum}`).format={fill:'#F7FAFC',font:{color:'#1F2933'},wrapText:true};
 if (Math.abs(r.delta_v5_vs_v4)>=0.01) ws.getRange(`I${rowNum}:J${rowNum}`).format={fill:'#E9D8FD',font:{color:'#44337A',bold:true},wrapText:true};
}
const changed = rows.filter(r=>Math.abs(r.delta_v5_vs_v4)>=0.01).sort((a,b)=>Math.abs(b.delta_v5_vs_v4)-Math.abs(a.delta_v5_vs_v4));
const chHeaders=['id','autore','commento','v4_score','v5_score','delta_v5_vs_v4','motivazione_v5'];
const chRows=changed.map(r=>[r.id,r.autore,r.commento,r.v4_score,r.v5_score,r.delta_v5_vs_v4,r.motivazione_v5]);
changedWs.getRange(`A1:G${chRows.length+1}`).values=[chHeaders,...chRows];
changedWs.getRange('A1:G1').format={fill:'#5B2C6F',font:{bold:true,color:'#FFFFFF'},wrapText:true};
changedWs.getRange(`A1:G${chRows.length+1}`).format={wrapText:true,verticalAlignment:'top'};
changedWs.getRange('A1:G1').format={fill:'#5B2C6F',font:{bold:true,color:'#FFFFFF'},wrapText:true};
changedWs.getRange(`D2:F${chRows.length+1}`).format.numberFormat='0.0000';
const summaryRows=[['metric','value'],['commenti_totali',summary.n],['v2_avg_sentiment',summary.v2_avg],['v4_avg_sentiment',summary.v4_avg],['v5_avg_sentiment',summary.v5_avg],['delta_avg_v5_vs_v4',+(summary.v5_avg-summary.v4_avg).toFixed(4)],['v5_median',summary.v5_median],['righe_modificate_v5_vs_v4',summary.changed_v5_vs_v4_abs_001],['label_changes_v4_to_v5',summary.label_changes_v4_to_v5],['v5_positivi',summary.labels_v5.positivo],['v5_neutri',summary.labels_v5.neutro],['v5_negativi',summary.labels_v5.negativo],[],['cluster','n','v4_avg','v5_avg','delta_v5_vs_v4','v5_positive','v5_neutral','v5_negative'],...summary.clusters.map(c=>[c.cluster,c.n,c.v4_avg,c.v5_avg,c.delta_v5_vs_v4,c.v5_positive,c.v5_neutral,c.v5_negative])];
summaryWs.getRange(`A1:H${summaryRows.length}`).values=summaryRows;
summaryWs.getRange('A1:B1').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'}};
summaryWs.getRange('A14:H14').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'}};
summaryWs.getRange(`B2:H${summaryRows.length}`).format.numberFormat='0.0000';
const output=await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(outputPath);
