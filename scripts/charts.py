"""Перестроить иллюстрации по CSV без подключения к стенду."""
import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
(root / 'charts').mkdir(exist_ok=True)
ink = '#172d47'
for file, title, size, query in [
    ('q18_bench', 'Q18  /  три таблицы Bronze', 'bronze_bytes', 'q18_s'),
    ('bench', 'Агрегация  /  lineitem', 'bytes', 'read_s')
]:
    with (root / 'results' / (file+'.csv')).open() as source:
        rows = list(csv.DictReader(source))
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.1))
    fig.subplots_adjust(left=.116, right=.985, bottom=.16, top=.71, wspace=.12)
    fig.text(.02, .87, title, fontsize=19, weight='bold', color=ink)
    fig.text(.02, .035, 'TPC-H  ·  SF1     /     Среднее по трём измерениям без прогрева     /     Время и размер — меньше лучше', color='#425873', fontsize=11)
    pairs = [(f,c) for f in ('Parquet','ORC') for c in ('GZIP','ZSTD')]
    for index, (ax, field, label) in enumerate(zip(axes, [size,'write_s',query],
            ['Размер, МБ','Запись, с','Запрос, с'])):
        values = []
        for fmt, codec in pairs:
            group = [r for r in rows if r['format']==fmt.upper() and r['codec']==codec]
            assert sorted(r['round'] for r in group)==list('0123')
            values.append(mean(float(r[field]) for r in group if r['round']!='0') /
                          (1e6 if field==size else 1))
        bars = ax.barh(range(4), values, height=.54, color=['#365da6','#008578']*2)
        ax.bar_label(bars, labels=[f'{v:.{3 if index==0 else 4}f}'.replace('.',',')
                                  for v in values], padding=5, fontsize=11, color=ink)
        ax.set_xlim(0,max(values)*1.4)
        ax.set_yticks(range(4), [f+' · '+c for f,c in pairs] if index==0 else ['']*4,
                      fontsize=11, color=ink)
        ax.invert_yaxis()
        ax.set_title(label, loc='left', fontsize=14, weight='bold', color=ink)
        ax.axhline(1.5,color='#e4e9ef')
        ax.set_xticks([])
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    fig.savefig(root / 'charts' / (file+'.png'), dpi=150)
    plt.close(fig)
