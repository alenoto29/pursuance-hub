from pathlib import Path
import re, json
p=Path('/Users/emanuele.sorgona/Desktop/reviews/data/clustered/commenti_enel_cluster.md')
text=p.read_text(encoding='utf-8')
cluster_titles={}
for m in re.finditer(r'### Cluster (\d+)\n<h2>(.*?)</h2>', text, re.S):
    cluster_titles[int(m.group(1))]=re.sub('<.*?>','',m.group(2)).strip()
pattern=re.compile(r'#### Commento (\d+)\.(\d+)\n(.*?)(?=\n#### Commento |\n### Cluster |\Z)', re.S)
rows=[]
for m in pattern.finditer(text):
    cl=int(m.group(1)); idx=int(m.group(2)); block=m.group(3)
    def field(name):
        mm=re.search(rf'- {re.escape(name)}: (.*)', block)
        return mm.group(1).strip() if mm else ''
    cm=re.search(r'\*\*Commento\*\*\n\n((?:>.*(?:\n|$))+)', block)
    comment=''
    if cm:
        lines=[]
        for line in cm.group(1).splitlines():
            if line.startswith('>'):
                lines.append(line[1:].lstrip())
        comment='\n'.join(lines).strip()
    rows.append({
        'id': f'{cl}.{idx}',
        'cluster_num': cl,
        'cluster': cluster_titles.get(cl,''),
        'comment_num': idx,
        'social': field('Social'),
        'autore': field('Autore'),
        'data_indicata': field('Data indicata nel testo'),
        'label_md': field('Sentiment'),
        'riga_excel': field('Riga sorgente Excel'),
        'fonte': field('Fonte'),
        'commento': comment,
    })
out=Path('/Users/emanuele.sorgona/Desktop/reviews/tmp/enel_comments_parsed.json')
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
print(len(rows))
for r in rows[:3]+rows[-3:]:
    print(r['id'], r['cluster'], r['label_md'], r['commento'][:120].replace('\n',' '))
