from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
W=Path(__file__).parent;out=W/'results/Графики';out.mkdir(exist_ok=True,parents=True)
A=json.loads((W/'results/experiment.json').read_text(encoding='utf-8'))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
names={'hot':'Постоянное ядро','shift':'Смена интереса','scan':'Одноразовый проход','uniform':'Равномерный поток'}
colors={'LRU':'#455a76','LFU':'#b47a20','ARC':'#218067'}
fig,axs=plt.subplots(2,2,figsize=(10.5,7.5),constrained_layout=True)
for ax,(work,name) in zip(axs.flat,names.items()):
    for p in colors:
        rr=[r for r in A['summary'] if r['workload']==work and r['policy']==p]
        ax.plot([r['capacity'] for r in rr],[100*r['mean_hit_ratio'] for r in rr],'o-',label=p,color=colors[p])
    ax.set(title=name,xlabel='Ёмкость, записей',ylabel='Попадания, %',ylim=(0,105),xticks=[8,16,32,64]);ax.grid(alpha=.2);ax.legend()
fig.savefig(out/'capacity.png',dpi=160);plt.close(fig)
fig,ax=plt.subplots(figsize=(10.5,4.8),constrained_layout=True)
for i,p in enumerate(colors):
    rr=[r for r in A['timing_summary'] if r['policy']==p]
    ax.bar([j+(i-1)*.25 for j in range(4)],[r['median_us'] for r in rr],width=.25,label=p,color=colors[p])
ax.set(xticks=range(4),xticklabels=list(names.values()),ylabel='Медиана, мкс/запрос',title='Python: накладные расходы при ёмкости 32 записи');ax.legend();ax.grid(axis='y',alpha=.2)
fig.savefig(out/'timing.png',dpi=160);plt.close(fig)
P=json.loads((W/'results/phases.json').read_text(encoding='utf-8'))
fig,ax=plt.subplots(figsize=(10.5,4.8),constrained_layout=True)
for r in P:ax.plot([a['end'] for a in r['windows']],[100*a['hit_ratio'] for a in r['windows']],label=r['policy'],color=colors[r['policy']],linewidth=2)
ax.axvline(6000,color='#777777',linestyle='--')
ax.set(xlabel='Номер запроса в конце окна',ylabel='Попадания в окне, %',ylim=(0,105),title='Смена интереса: ёмкость 16, seed 25, окно 500 запросов');ax.grid(alpha=.2);ax.legend()
fig.savefig(out/'phases.png',dpi=160);plt.close(fig)
print('3 figures ready')
