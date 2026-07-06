from pathlib import Path
import re, csv, json
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BASE=Path('/Users/emanuele.sorgona/Desktop/reviews')
SRC=BASE/'data/clustered/octopus_commenti_master_backup_per_cluster.md'
OUT=BASE/'runs/octopus/clustering'

cluster_prefix={
    'Tariffe e risparmio':'T',
    'Assistenza e cambio tariffa':'A',
    'App, bolletta e digitale':'D',
    'Attivazione e cambio fornitore':'C',
    'Altro / brand / trasparenza':'R',
    'Reputazione e trasparenza':'R',
}
canonical={
    'Altro / brand / trasparenza':'Reputazione e trasparenza'
}

# Suggested assignments from audit_clustering_octopus_v1.md.
assign={
'T1':('Tariffe e risparmio','confermo','alta','n/d','Focus su risparmio rispetto a prima.'),
'T2':('Assistenza e cambio tariffa','cambierei','alta','Tariffe e risparmio','Grosso vantaggio = cambio offerta via WhatsApp.'),
'T3':('Tariffe e risparmio','confermo','media','Assistenza e cambio tariffa','Prezzo bloccato competitivo, assistenza veloce secondaria.'),
'T4':('Reputazione e trasparenza','cambierei','media','Tariffe e risparmio','Critica di trasparenza su tariffe ex IVA.'),
'T5':('Tariffe e risparmio','confermo','media','Reputazione e trasparenza','Focus su prezzi buoni/non stracciati; TrustPilot è supporto al confronto.'),
'T6':('Assistenza e cambio tariffa','cambierei','alta','Tariffe e risparmio','Cambio tariffa richiesto e attivato è l\'episodio centrale.'),
'T7':('Tariffe e risparmio','confermo','media','Assistenza e cambio tariffa','Cita ottimi prezzi e ottimo servizio; tengo il primo tema concreto.'),
'T8':('Tariffe e risparmio','confermo','media','Assistenza e cambio tariffa','Commento multi-tema, ma nasce da risparmio per più utenze/familiari.'),
'T9':('Tariffe e risparmio','confermo','media','Assistenza e cambio tariffa','Prezzi e servizio clienti sono entrambi forti; tengo prezzo come primo tema.'),
'T10':('Tariffe e risparmio','confermo','alta','n/d','Focus su prezzi più bassi e confronto 30% con vecchio gestore.'),
'T11':('Tariffe e risparmio','confermo','alta','n/d','Focus su gas meno della metà.'),
'T12':('escluso','escluderei','alta','n/d','Riferimento a Wattene.it.'),
'A1':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Servizio clienti impeccabile + cambio offerta via WhatsApp.'),
'A2':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Assistenza rapida/chiara e possibilità aggiornamento tariffa.'),
'A3':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Nuove tariffe applicate via messaggio WhatsApp.'),
'A4':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Offerta migliorativa attivata tramite assistenza.'),
'A5':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Grande vantaggio = cambiare tariffa in 2 minuti.'),
'A6':('Assistenza e cambio tariffa','confermo','alta','n/d','Assistenza telefonica ottima.'),
'A7':('Assistenza e cambio tariffa','confermo','alta','n/d','Errore intercettato/proattivamente comunicato via email.'),
'A8':('Assistenza e cambio tariffa','confermo','alta','App, bolletta e digitale','Cambio tariffa, assistenza, problema bollette riconosciuto e sconto.'),
'A9':('Assistenza e cambio tariffa','confermo','alta','n/d','Focus dichiarato su servizio clienti e cambi tariffa multipli.'),
'A10':('Assistenza e cambio tariffa','confermo','alta','Tariffe e risparmio','Assistenza via WhatsApp + aggiornamento tariffa gratis.'),
'A11':('Assistenza e cambio tariffa','confermo','alta','n/d','Mancata risposta WhatsApp è tema assistenza.'),
'A12':('Assistenza e cambio tariffa','confermo','alta','Reputazione e trasparenza','Chiarezza/trasparenza ma focus operativo su adeguamento tariffa tramite servizio clienti.'),
'A13':('Assistenza e cambio tariffa','confermo','alta','App, bolletta e digitale','Fatturazione errata, conciliazione e risposte assistenza non utili.'),
'A14':('Tariffe e risparmio','cambierei','media','Assistenza e cambio tariffa','Offerta auto elettrica che fa risparmiare è il beneficio concreto.'),
'D1':('App, bolletta e digitale','confermo','alta','Assistenza e cambio tariffa; Tariffe e risparmio','App, tracking fatture/consumi e gestione online sono il focus.'),
'D2':('Reputazione e trasparenza','cambierei','alta','Tariffe e risparmio','Nessun tema app; focus su affidabilità, niente sorprese/fregature.'),
'D3':('Assistenza e cambio tariffa','cambierei','alta','App, bolletta e digitale','Cambio tariffa senza storie è il beneficio distintivo.'),
'D4':('Assistenza e cambio tariffa','cambierei','media','App, bolletta e digitale; Tariffe e risparmio','Persone vere su WhatsApp e servizio clienti sono il primo tema concreto.'),
'C1':('Tariffe e risparmio','cambierei','alta','Attivazione e cambio fornitore','Passaggio motivato dal risparmio stimato.'),
'C2':('Reputazione e trasparenza','cambierei','bassa','Assistenza e cambio tariffa; Tariffe e risparmio','Valutazione generale positiva, non processo di cambio.'),
'C3':('Attivazione e cambio fornitore','confermo','alta','Assistenza e cambio tariffa','Voltura in due minuti e rimborso costi gas.'),
'C4':('Reputazione e trasparenza','cambierei','media','Attivazione e cambio fornitore','Passato a loro è contesto; giudizio generale dopo due anni.'),
'C5':('Reputazione e trasparenza','cambierei','alta','n/d','Tema principale: chiamate spam.'),
'C6':('Attivazione e cambio fornitore','confermo','media','Reputazione e trasparenza','Call-to-action di switch: Cambia subito.'),
'C7':('Attivazione e cambio fornitore','confermo','media','n/d','Call-to-action di switch: Cambia oggi.'),
'C8':('Attivazione e cambio fornitore','confermo','alta','Tariffe e risparmio','Attivazione con meno frizioni è esplicita.'),
'R1':('Reputazione e trasparenza','confermo','bassa','n/d','Giudizio generale brevissimo.'),
'R2':('Reputazione e trasparenza','confermo','bassa','n/d','Esperienza generale e nessun problema.'),
'R3':('Reputazione e trasparenza','confermo','alta','n/d','Dubbio su claim rinnovabile/green.'),
'R4':('Reputazione e trasparenza','confermo','bassa','n/d','Giudizio generale e consiglio.'),
'R5':('Reputazione e trasparenza','confermo','bassa','n/d','Giudizio generale brevissimo.'),
'R6':('Reputazione e trasparenza','confermo','alta','n/d','Migliore/onesto dopo confronto generale.'),
'R7':('Reputazione e trasparenza','confermo','alta','n/d','Rumore ESG/greenwashing ma valutazione generale del provider.'),
'R8':('Reputazione e trasparenza','confermo','alta','n/d','Miglior fornitore, cliente storico.'),
}

text=SRC.read_text(encoding='utf-8')
rows=[]
current=None
counter=0
for line in text.splitlines():
    m=re.match(r'^## (.+?) \((\d+)\)', line)
    if m:
        current=m.group(1)
        counter=0
        continue
    m=re.match(r'^(\d+)\. \*\*(.*?)\*\* \((.*?)\) — (.*)$', line)
    if m and current:
        counter += 1
        local_id=cluster_prefix[current]+str(counter)
        author=m.group(2).strip()
        social=m.group(3).strip()
        source=m.group(4).strip()
        rows.append({
            'local_id':local_id,
            'fornitore':'Octopus',
            'autore':author,
            'social':social,
            'fonte':source,
            'cluster_originale':canonical.get(current,current),
            'commento':'',
        })
        continue
    if rows and current and line.startswith('   '):
        rows[-1]['commento']=(rows[-1]['commento']+' '+line.strip()).strip()

for r in rows:
    suggested, esito, confidence, secondary, motivo = assign[r['local_id']]
    r.update({
        'cluster_consigliato': suggested,
        'cluster_secondario': secondary,
        'cluster_confidence': confidence,
        'review_cluster': 'true' if esito in ('cambierei','escluderei') or confidence in ('bassa','media') else 'false',
        'esito_audit': esito,
        'excluded': 'true' if suggested == 'escluso' else 'false',
        'cluster_motivo': motivo,
    })

headers=['local_id','fornitore','autore','social','fonte','cluster_originale','cluster_consigliato','cluster_secondario','cluster_confidence','review_cluster','esito_audit','excluded','cluster_motivo','commento']

csv_path=OUT/'octopus_clustering_export_v1.csv'
with csv_path.open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=headers)
    w.writeheader(); w.writerows(rows)

json_path=OUT/'octopus_clustering_export_v1.json'
json_path.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')

# Markdown table, compact but complete.
md_path=OUT/'octopus_clustering_export_v1.md'
lines=['# Export clustering Octopus - v1','', '| ID | Autore | Originale | Consigliato | Secondario | Confidence | Review | Esito | Motivo | Commento |','|---|---|---|---|---|---|---|---|---|---|']
for r in rows:
    comment=r['commento'].replace('|','\\|')
    if len(comment)>180:
        comment=comment[:177]+'...'
    motive=r['cluster_motivo'].replace('|','\\|')
    lines.append(f"| {r['local_id']} | {r['autore']} | {r['cluster_originale']} | {r['cluster_consigliato']} | {r['cluster_secondario']} | {r['cluster_confidence']} | {r['review_cluster']} | {r['esito_audit']} | {motive} | {comment} |")
md_path.write_text('\n'.join(lines)+'\n',encoding='utf-8')

# Excel readable.
wb=Workbook()
ws=wb.active
ws.title='octopus_cluster_v1'
ws.append(headers)
header_fill=PatternFill('solid', fgColor='1F4E78')
header_font=Font(bold=True,color='FFFFFF')
for c in ws[1]:
    c.fill=header_fill; c.font=header_font; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
colors={
    'confermo':'E2F0D9',
    'cambierei':'FFF2CC',
    'escluderei':'F8CBAD',
}
confidence_colors={'alta':'D9EAD3','media':'FFF2CC','bassa':'FCE4D6'}
thin=Side(style='thin',color='D9E2F3')
for r in rows:
    ws.append([r[h] for h in headers])
    idx=ws.max_row
    fill=PatternFill('solid',fgColor=colors.get(r['esito_audit'],'FFFFFF'))
    for col in range(1,len(headers)+1):
        cell=ws.cell(idx,col)
        cell.border=Border(left=thin,right=thin,top=thin,bottom=thin)
        cell.alignment=Alignment(vertical='top',wrap_text=True)
        if col in [7,9,10,11,12,13]:
            cell.fill=fill
    ws.cell(idx,9).fill=PatternFill('solid',fgColor=confidence_colors[r['cluster_confidence']])
    if r['excluded']=='true':
        for col in range(1,len(headers)+1):
            ws.cell(idx,col).font=Font(italic=True,color='666666')

widths={1:8,2:12,3:22,4:12,5:36,6:26,7:26,8:30,9:14,10:12,11:12,12:10,13:48,14:78}
for col,width in widths.items():
    ws.column_dimensions[get_column_letter(col)].width=width
ws.freeze_panes='A2'
ws.auto_filter.ref=ws.dimensions

sumws=wb.create_sheet('summary')
summary=[
    ('totale_commenti',len(rows)),
    ('confermati',sum(1 for r in rows if r['esito_audit']=='confermo')),
    ('da_cambiare',sum(1 for r in rows if r['esito_audit']=='cambierei')),
    ('da_escludere',sum(1 for r in rows if r['esito_audit']=='escluderei')),
]
for item in summary:
    sumws.append(item)
sumws.append([])
sumws.append(['cluster_consigliato','n'])
from collections import Counter
for k,v in Counter(r['cluster_consigliato'] for r in rows if r['cluster_consigliato']!='escluso').most_common():
    sumws.append([k,v])
for col in range(1,4):
    sumws.column_dimensions[get_column_letter(col)].width=30

xlsx_path=OUT/'octopus_clustering_export_v1_readable.xlsx'
wb.save(xlsx_path)
print('rows',len(rows))
print(csv_path)
print(json_path)
print(md_path)
print(xlsx_path)
