import fs from 'node:fs/promises';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';
const base='/Users/emanuele.sorgona/Desktop/reviews';
const rows=JSON.parse(await fs.readFile(`${base}/tmp/enel_sentiment_v1_rows.json`,'utf8'));
const summary=JSON.parse(await fs.readFile(`${base}/tmp/enel_sentiment_v1_summary.json`,'utf8'));
const outputPath=`${base}/runs/enel/sentiment/enel_sentiment_scores_v1_readable.xlsx`;
const wb=Workbook.create();
const ws=wb.worksheets.add('review_enel_v1');
const flagsWs=wb.worksheets.add('review_flags');
const summaryWs=wb.worksheets.add('summary');
const rulesWs=wb.worksheets.add('negative_rules');
const headers=['id','cluster','autore','commento','score','label','band','motivazione','pattern','target_scope','label_md','label_changed_vs_md','review_priority','social','riga_excel','fonte'];
const data=rows.map(r=>[r.id,r.cluster,r.autore,r.commento,r.score,r.label_score,r.band,r.motivazione,r.pattern,r.target_scope,r.label_md,r.label_changed_vs_md,r.review_priority,r.social,r.riga_excel,r.fonte]);
ws.getRange(`A1:P${data.length+1}`).values=[headers,...data];
ws.getRange('A1:P1').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'middle'};
ws.getRange(`A1:P${data.length+1}`).format={wrapText:true,verticalAlignment:'top'};
ws.getRange(`E2:E${data.length+1}`).format.numberFormat='0.00';
for (let i=0;i<rows.length;i++) {
 const n=i+2, r=rows[i];
 let fill='#EFEFEF', font='#333333';
 if (r.score>=0.70){fill='#2E8B57';font='#FFFFFF'}
 else if(r.score>=0.50){fill='#9AD6B1';font='#0B3D25'}
 else if(r.score>0.15){fill='#DDF2DF';font='#1F5F36'}
 else if(r.score>=-0.15){fill='#EFEFEF';font='#333333'}
 else if(r.score>=-0.40){fill='#F8D7A8';font='#6F3F00'}
 else if(r.score>=-0.70){fill='#E57373';font='#FFFFFF'}
 else {fill='#8B1E1E';font='#FFFFFF'}
 ws.getRange(`E${n}:G${n}`).format={fill,font:{bold:true,color:font},horizontalAlignment:'center',verticalAlignment:'middle',wrapText:true};
 ws.getRange(`H${n}:J${n}`).format={fill:'#F7FAFC',font:{color:'#1F2933'},wrapText:true};
 if (r.target_scope !== 'diretto') ws.getRange(`J${n}:J${n}`).format={fill:'#E8F0FE',font:{bold:true,color:'#174EA6'},wrapText:true};
 if (r.label_changed_vs_md) ws.getRange(`K${n}:M${n}`).format={fill:'#FFF4CC',font:{bold:true,color:'#6B4E00'},wrapText:true};
}
const flagHeaders=['id','cluster','autore','commento','score','label','label_md','target_scope','pattern','motivazione','review_priority'];
const flagRows=rows.filter(r=>r.label_changed_vs_md || Math.abs(r.score)>=0.70 || r.target_scope!=='diretto')
 .sort((a,b)=> (b.label_changed_vs_md-a.label_changed_vs_md) || Math.abs(b.score)-Math.abs(a.score))
 .map(r=>[r.id,r.cluster,r.autore,r.commento,r.score,r.label_score,r.label_md,r.target_scope,r.pattern,r.motivazione,r.review_priority]);
flagsWs.getRange(`A1:K${flagRows.length+1}`).values=[flagHeaders,...flagRows];
flagsWs.getRange('A1:K1').format={fill:'#8A3B12',font:{bold:true,color:'#FFFFFF'},wrapText:true};
flagsWs.getRange(`A1:K${flagRows.length+1}`).format={wrapText:true,verticalAlignment:'top'};
flagsWs.getRange('A1:K1').format={fill:'#8A3B12',font:{bold:true,color:'#FFFFFF'},wrapText:true};
flagsWs.getRange(`E2:E${flagRows.length+1}`).format.numberFormat='0.00';
const summaryRows=[
 ['metric','value'],['commenti_totali',summary.n],['avg_score',summary.avg_score],['median_score',summary.median_score],['positivi_score',summary.labels_score.positivo||0],['neutri_score',summary.labels_score.neutro||0],['negativi_score',summary.labels_score.negativo||0],['label_changes_vs_md',summary.label_changes_vs_md],['target_diretto',summary.target_scope.diretto||0],['target_misto',summary.target_scope.misto||0],['target_indiretto',summary.target_scope.indiretto||0],[],['cluster','n','avg_score','median_score','positive','neutral','negative','direct','mixed','indirect'],...summary.clusters.map(c=>[c.cluster,c.n,c.avg_score,c.median_score,c.positive,c.neutral,c.negative,c.direct,c.mixed,c.indirect])
];
summaryWs.getRange(`A1:J${summaryRows.length}`).values=summaryRows;
summaryWs.getRange('A1:B1').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'}};
summaryWs.getRange('A13:J13').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'}};
summaryWs.getRange(`B2:J${summaryRows.length}`).format.numberFormat='0.0000';
const rules=[
 ['Pattern negativo','Fascia score','Regola'],
 ['Costo alto semplice','-0.25 / -0.45','Bolletta alta, dubbio prezzo, confronto sfavorevole ma senza accuse forti'],
 ['Caro + switch/scappa','-0.55 / -0.75','Prezzo piu alto concorrenza, consiglio di cambiare, scappa'],
 ['Costo fisso/salasso','-0.65 / -0.85','Costi fissi o commercializzazione percepiti come abuso grave'],
 ['Assistenza inefficace','-0.45 / -0.65','Chiamate ripetute, nessuna risposta, informazioni non date'],
 ['Pratica aggressiva/illecita/truffa','-0.75 / -1.00','Antitrust, denuncia, truffatrice, metodi estortivi, switch illecito'],
 ['FUI/operatore coinvolto ma non causa primaria','-0.10 / -0.35','Situazione negativa ma responsabilita principale altrove o incerta'],
 ['FUI informativo/tecnico','-0.05 / +0.05','Enel citata come fornitore ultima istanza senza giudizio diretto'],
 ['Reputazione positiva stabilita','+0.50 / +0.75','Garanzia, presenza negozi, produttore reale, evita truffe'],
 ['Esperienza digitale/fibra molto positiva','+0.75 / +0.90','Attivazione veloce, velocita buona, costi inferiori, soddisfazione diretta']
];
rulesWs.getRange(`A1:C${rules.length}`).values=rules;
rulesWs.getRange('A1:C1').format={fill:'#143D45',font:{bold:true,color:'#FFFFFF'},wrapText:true};
rulesWs.getRange(`A1:C${rules.length}`).format={wrapText:true,verticalAlignment:'top'};
const output=await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
console.log(outputPath);
