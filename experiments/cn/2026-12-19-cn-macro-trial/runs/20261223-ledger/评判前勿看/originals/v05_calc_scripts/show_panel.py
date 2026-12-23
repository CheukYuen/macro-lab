import csv, sys
P='/Users/leon/Stock/macro-lab/experiments/cn/2026-12-19-cn-macro-trial/runs/20261223-ledger/datapack/summary_panel.csv'
cats=sys.argv[1].split(',')
start=sys.argv[2] if len(sys.argv)>2 else '2025-01'
rows=list(csv.reader(open(P,encoding='utf-8')))
h=rows[0]
mi=[i for i,c in enumerate(h) if len(c)==7 and c[4]=='-' and c>=start]
print('id|name|unit|src|latest|val|'+'|'.join(h[i][2:] for i in mi))
for r in rows[1:]:
    if r[2] in cats:
        print('|'.join([r[0],r[3],r[5],r[6],r[11],r[12]]+[r[i] for i in mi]))
