"""Командная строка сравнения кэшей. Пример: python main.py data/hot.csv --capacity 16."""
import argparse,csv,json,math
from pathlib import Path
from cache import simulate
def main():
    parser=argparse.ArgumentParser(description="Сравнение LRU, LFU и ARC")
    parser.add_argument('file',type=Path);parser.add_argument('-c','--capacity',type=int,default=16)
    parser.add_argument('--miss-ms',type=float,default=800)
    parser.add_argument('--output',type=Path,default=Path('Результат сравнения.json'))
    args=parser.parse_args()
    try:
        if args.capacity<0 or not math.isfinite(args.miss_ms) or args.miss_ms<0:raise ValueError('Некорректные параметры')
        with args.file.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=['request']:raise ValueError('Ожидается один столбец request')
            trace=[]
            for row in reader:
                if None in row or not row['request']:raise ValueError('Пустой ключ или лишний столбец')
                trace.append(row['request'])
        result=simulate(trace,args.capacity,miss_ms=args.miss_ms)
        output=dict(capacity=args.capacity,hit_ms=5,miss_ms=args.miss_ms,source=args.file.name,result=result)
        args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
        for r in result:print(f"{r['policy']}: {r['hits']}/{r['requests']} ({r['hit_ratio']:.2%})")
        print('Сохранено:',args.output)
    except (OSError,ValueError) as e:parser.error(str(e))
if __name__=='__main__':main()
