"""Reproducible synthetic workloads. No provider requests or credentials."""
from pathlib import Path
import argparse, csv, hashlib, json, platform, random, statistics, time
from cache import POLICIES, simulate

ROOT = Path(__file__).resolve().parent

def workload(name, seed=25, n=12000):
    rng = random.Random(seed)
    if name == 'hot':
        return [f'Q{rng.randrange(16) if rng.random()<.85 else rng.randrange(16,256)}' for _ in range(n)]
    if name == 'shift':
        return [f'Q{(0 if i<n//2 else 64)+rng.randrange(16)}' for i in range(n)]
    if name == 'scan':
        return [f'Q{rng.randrange(16)}' if i%400<300 else f'S{i}' for i in range(n)]
    if name == 'uniform':
        return [f'Q{rng.randrange(256)}' for _ in range(n)]
    raise ValueError('Неизвестная нагрузка')

def run(out):
    out.mkdir(parents=True, exist_ok=True)
    data=ROOT/'data'; data.mkdir(exist_ok=True)
    raw=[]; benchmarks=[]
    for name in ['hot','shift','scan','uniform']:
        for seed in [25,26,27,28,29]:
            trace=workload(name,seed)
            if seed==25:
                with (data/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f);w.writerow(['request']);w.writerows([[k] for k in trace])
            for capacity in [8,16,32,64]:
                for row in simulate(trace,capacity):
                    row.pop('steps');raw.append(dict(workload=name,seed=seed,capacity=capacity,**row))
    for name in ['hot','shift','scan','uniform']:
        trace=workload(name)
        for repeat in range(6):
            order=list(POLICIES);random.Random(repeat).shuffle(order)
            for name_policy in order:
                cache=POLICIES[name_policy](32)
                # Trace and fixed payload exist before timing. Cold cache each run.
                t=time.perf_counter_ns()
                for k in trace:
                    hit,_=cache.get(k)
                    if not hit:cache.put(k,'response')
                elapsed=time.perf_counter_ns()-t
                if repeat:benchmarks.append(dict(workload=name,policy=name_policy,repeat=repeat,ns_per_request=elapsed/len(trace)))
    summary=[]
    for name in ['hot','shift','scan','uniform']:
        for cap in [8,16,32,64]:
            for policy in POLICIES:
                rows=[r for r in raw if r['workload']==name and r['capacity']==cap and r['policy']==policy]
                v=[r['hit_ratio'] for r in rows]
                summary.append(dict(workload=name,capacity=cap,policy=policy,
                                    mean_hit_ratio=statistics.mean(v),min_hit_ratio=min(v),max_hit_ratio=max(v)))
    control=['A','B','A','C','A','B','D','A','B','C','D','A']
    result=dict(summary=summary,raw=raw,benchmarks=benchmarks,
                control=simulate(control,3,snapshots=True),control_trace=control,
                timing_summary=[dict(workload=w,policy=p,median_us=statistics.median(r['ns_per_request'] for r in benchmarks if r['workload']==w and r['policy']==p)/1000) for w in ['hot','shift','scan','uniform'] for p in POLICIES],
                environment=dict(python=platform.python_version(),platform=platform.platform(),
                    requests_per_trace=12000,seeds=[25,26,27,28,29],capacity_unit='entries',
                    code_sha256=hashlib.sha256((ROOT/'cache.py').read_bytes()).hexdigest()))
    (out/'experiment.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    for filename,rows in [('results.csv',raw),('timings.csv',benchmarks)]:
        with (out/filename).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print('Готово:',len(raw),'серий качества,',len(benchmarks),'измерений времени')
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=ROOT/'results')
    run(parser.parse_args().out)
