"""Exact-response caches. ARC follows Megiddo & Modha, FAST 2003, Figure 4.

Capacity is measured in entries, not bytes. LFU counts accesses during residence
and breaks ties by recency. Ghost lists store keys only. No LLM API is called.
"""
from collections import OrderedDict
import hashlib
import json


def request_key(model, messages, temperature=0, version="v1", tenant="demo"):
    """Keep all response-affecting context; do not lowercase user text."""
    body = dict(model=model, messages=messages, temperature=temperature,
                version=version, tenant=tenant)
    raw = json.dumps(body, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class Base:
    def __init__(self, capacity):
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
            raise ValueError("Ёмкость должна быть целым неотрицательным числом")
        self.capacity = capacity

    def get_or_compute(self, key, compute):
        found, value = self.get(key)
        if found:
            return True, value
        value = compute()
        self.put(key, value)
        return False, value


class LRU(Base):
    def __init__(self, capacity):
        super().__init__(capacity)
        self.items = OrderedDict()

    def get(self, key):
        if key not in self.items:
            return False, None
        self.items.move_to_end(key)
        return True, self.items[key]

    def put(self, key, value):
        if not self.capacity:
            return
        if key in self.items:
            self.items[key] = value
            self.items.move_to_end(key)
            return
        if len(self.items) == self.capacity:
            self.items.popitem(last=False)
        self.items[key] = value

    def snapshot(self):
        return {"resident": list(self.items)}


class LFU(Base):
    def __init__(self, capacity):
        super().__init__(capacity)
        self.items = {}
        self.buckets = {}
        self.minimum = 0

    def _touch(self, key):
        value, freq = self.items[key]
        del self.buckets[freq][key]
        if not self.buckets[freq]:
            del self.buckets[freq]
            if self.minimum == freq:
                self.minimum += 1
        self.buckets.setdefault(freq + 1, OrderedDict())[key] = None
        self.items[key] = (value, freq + 1)

    def get(self, key):
        if key not in self.items:
            return False, None
        self._touch(key)
        return True, self.items[key][0]

    def put(self, key, value):
        if not self.capacity:
            return
        if key in self.items:
            self.items[key] = (value, self.items[key][1])
            self._touch(key)
            return
        if len(self.items) == self.capacity:
            victim, _ = self.buckets[self.minimum].popitem(last=False)
            del self.items[victim]
            if not self.buckets[self.minimum]:
                del self.buckets[self.minimum]
        self.items[key] = (value, 1)
        self.buckets.setdefault(1, OrderedDict())[key] = None
        self.minimum = 1

    def snapshot(self):
        return {"resident": list(self.items),
                "buckets": {str(f): list(b) for f, b in sorted(self.buckets.items())}}


class ARC(Base):
    def __init__(self, capacity):
        super().__init__(capacity)
        self.p = 0.0
        self.t1, self.t2 = OrderedDict(), OrderedDict()
        self.b1, self.b2 = OrderedDict(), OrderedDict()

    def get(self, key):
        if key in self.t1:
            value = self.t1.pop(key)
            self.t2[key] = value
            return True, value
        if key in self.t2:
            self.t2.move_to_end(key)
            return True, self.t2[key]
        return False, None

    def _replace(self, key):
        if self.t1 and (len(self.t1) > self.p or
                        (key in self.b2 and len(self.t1) == self.p)):
            victim, _ = self.t1.popitem(last=False)
            self.b1[victim] = None
        elif self.t2:
            victim, _ = self.t2.popitem(last=False)
            self.b2[victim] = None

    def put(self, key, value):
        c = self.capacity
        if not c:
            return
        if key in self.t1 or key in self.t2:
            self.get(key)
            self.t2[key] = value
            return
        if key in self.b1:
            self.p = min(c, self.p + max(1, len(self.b2) / len(self.b1)))
            self._replace(key)
            del self.b1[key]
            self.t2[key] = value
        elif key in self.b2:
            self.p = max(0, self.p - max(1, len(self.b1) / len(self.b2)))
            self._replace(key)
            del self.b2[key]
            self.t2[key] = value
        else:
            if len(self.t1) + len(self.b1) == c:
                if len(self.t1) < c:
                    self.b1.popitem(last=False)
                    self._replace(key)
                else:
                    self.t1.popitem(last=False)
            elif len(self.t1) + len(self.b1) < c:
                total = len(self.t1) + len(self.t2) + len(self.b1) + len(self.b2)
                if total >= c:
                    if total == 2 * c:
                        self.b2.popitem(last=False)
                    self._replace(key)
            self.t1[key] = value

    def snapshot(self):
        return {"T1": list(self.t1), "T2": list(self.t2),
                "B1": list(self.b1), "B2": list(self.b2), "p": self.p}

    def validate(self):
        groups = [set(d) for d in (self.t1, self.t2, self.b1, self.b2)]
        assert sum(map(len, groups)) == len(set().union(*groups))
        assert len(self.t1) + len(self.t2) <= self.capacity
        assert len(self.t1) + len(self.b1) <= self.capacity
        assert sum(map(len, groups)) <= 2 * self.capacity
        assert 0 <= self.p <= self.capacity


POLICIES = {"LRU": LRU, "LFU": LFU, "ARC": ARC}


def simulate(trace, capacity, hit_ms=5, miss_ms=800, snapshots=False):
    if hit_ms < 0 or miss_ms < 0:
        raise ValueError("Задержка не может быть отрицательной")
    outputs = []
    for name, cls in POLICIES.items():
        cache = cls(capacity); hits = 0; steps = []
        for key in trace:
            found, value = cache.get_or_compute(key, lambda k=key: "Ответ:" + str(k))
            assert value == "Ответ:" + str(key)
            hits += int(found)
            if snapshots:
                steps.append(dict(key=key, hit=found, **cache.snapshot()))
        n = len(trace)
        outputs.append(dict(policy=name, requests=n, hits=hits, misses=n-hits,
                            hit_ratio=hits/n if n else 0,
                            modeled_ms=hits*hit_ms+(n-hits)*miss_ms,
                            avoided_calls=hits, steps=steps))
    return outputs
