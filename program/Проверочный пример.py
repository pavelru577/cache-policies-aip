"""Контрольный пример с вызовом функций проекта."""
import json
from cache import LRU
cache = LRU(2)
hits = []
for key in ['A', 'B', 'A', 'C', 'A', 'B']:
    found, value = cache.get_or_compute(key, lambda: 'ответ ' + key)
    hits.append(int(found))
result = {'метод': 'LRU', 'попадания': hits, 'всего': sum(hits)}
print(json.dumps(result, ensure_ascii=False, indent=2))
