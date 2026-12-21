"""Отдельный разбор смены интереса при c=16, seed=25."""
import csv,json
from pathlib import Path
from cache import POLICIES
W=Path(__file__).parent
def run():
    with (W/'data/shift.csv').open(encoding='utf-8-sig') as f:trace=[r['request'] for r in csv.DictReader(f)]
    result=[]
    for name,cls in POLICIES.items():
        cache=cls(16);hits=[]
        for key in trace:
            found,_=cache.get_or_compute(key,lambda k=key:'Ответ:'+k);hits.append(int(found))
        result.append(dict(policy=name,first_half_hits=sum(hits[:6000]),second_half_hits=sum(hits[6000:]),windows=[dict(end=i+500,hit_ratio=sum(hits[i:i+500])/500) for i in range(0,12000,500)]))
    (W/'results/phases.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print([(r['policy'],r['first_half_hits'],r['second_half_hits']) for r in result])
if __name__=='__main__':run()
