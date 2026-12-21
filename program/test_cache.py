import random, unittest
from cache import LRU, LFU, ARC, POLICIES, request_key, simulate

class CacheTests(unittest.TestCase):
    def test_invalid_capacity(self):
        for cls in POLICIES.values():
            for x in [-1,1.5,True]:
                with self.subTest(cls=cls,x=x),self.assertRaises(ValueError):cls(x)
    def test_zero(self):
        for c in [x(0) for x in POLICIES.values()]:
            self.assertFalse(c.get_or_compute('A',lambda:42)[0]);self.assertFalse(c.get('A')[0])
    def test_value_none_is_hit(self):
        for cls in POLICIES.values():
            c=cls(1);c.put('A',None);self.assertEqual(c.get('A'),(True,None))
    def test_callback_only_on_miss(self):
        for cls in POLICIES.values():
            calls=[];c=cls(3)
            for _ in range(10):c.get_or_compute('A',lambda:calls.append(1) or 'response')
            self.assertEqual(len(calls),1)
    def test_callback_error_not_stored(self):
        for cls in POLICIES.values():
            c=cls(1)
            with self.assertRaises(ZeroDivisionError):c.get_or_compute('A',lambda:1/0)
            self.assertFalse(c.get('A')[0])
    def test_update(self):
        for cls in POLICIES.values():
            c=cls(2);c.put('A',1);c.put('A',2);self.assertEqual(c.get('A'),(True,2))
    def test_lru(self):
        c=LRU(2);c.put('A',1);c.put('B',2);c.get('A');c.put('C',3)
        self.assertFalse(c.get('B')[0]);self.assertTrue(c.get('A')[0])
    def test_lfu_frequency(self):
        c=LFU(2);c.put('A',1);c.get('A');c.put('B',2);c.put('C',3)
        self.assertFalse(c.get('B')[0]);self.assertTrue(c.get('A')[0])
    def test_lfu_tie_recency(self):
        c=LFU(2);c.put('A',1);c.put('B',2);c.get('A');c.get('B');c.put('C',3)
        self.assertFalse(c.get('A')[0])
    def test_lfu_reference(self):
        for capacity in [1,2,7,32]:
            c=LFU(capacity);ref={}
            for tick in range(4000):
                key=random.Random(tick).randrange(50);expected=key in ref
                hit,_=c.get(key);self.assertEqual(hit,expected)
                if expected:ref[key]=[ref[key][0]+1,tick]
                else:
                    if len(ref)==capacity:del ref[min(ref,key=lambda k:tuple(ref[k]))]
                    ref[key]=[1,tick];c.put(key,key)
                self.assertEqual(set(c.items),set(ref))
    def test_lru_reference(self):
        c=LRU(7);ref=[]
        for tick in range(4000):
            key=random.Random(tick).randrange(30);hit,_=c.get(key)
            self.assertEqual(hit,key in ref)
            if key in ref:ref.remove(key)
            else:c.put(key,key)
            ref.append(key);ref=ref[-7:];self.assertEqual(list(c.items),ref)
    def test_arc_invariants(self):
        for capacity in [0,1,2,3,8,32]:
            c=ARC(capacity)
            rng=random.Random(100)
            for _ in range(10000):
                key=rng.randrange(80);c.get_or_compute(key,lambda k=key:k);c.validate()
    def test_arc_ghost_is_miss_and_adapts(self):
        c=ARC(2)
        for k in 'ABAC':c.get_or_compute(k,lambda k=k:k)
        self.assertIn('B',c.b1);self.assertFalse(c.get('B')[0])
        c.put('B','B');self.assertEqual(c.p,1);self.assertIn('B',c.t2)
    def test_arc_b2_reduces_target(self):
        c=ARC(2)
        for k in 'ABACB':c.get_or_compute(k,lambda k=k:k)
        self.assertIn('A',c.b2);c.get_or_compute('A',lambda:'A');self.assertEqual(c.p,0)
    def test_arc_scan_preserves_repeated(self):
        c=ARC(3)
        for k in ['A','B','A','B']+list(range(30)):c.get_or_compute(k,lambda k=k:k)
        self.assertTrue(c.get('A')[0]);self.assertTrue(c.get('B')[0])
    def test_key_context(self):
        k=request_key('m',[{'role':'user','content':'a'}])
        self.assertNotEqual(k,request_key('m',[{'role':'user','content':'A'}]))
        self.assertNotEqual(k,request_key('m',[{'role':'user','content':'a'}],version='v2'))
        self.assertNotEqual(k,request_key('m',[{'role':'user','content':'a'}],tenant='other'))
    def test_key_order(self):
        self.assertEqual(request_key('m',[{'role':'user','content':'a'}]),request_key('m',[{'content':'a','role':'user'}]))
    def test_empty_trace(self):
        self.assertTrue(all(r['requests']==0 and r['modeled_ms']==0 for r in simulate([],2)))
    def test_single_key(self):
        self.assertTrue(all(r['hits']==99 for r in simulate(['A']*100,1)))
    def test_all_unique(self):
        self.assertTrue(all(r['hits']==0 for r in simulate(list(range(100)),10)))
    def test_modeled_cost(self):
        self.assertTrue(all(r['modeled_ms']==810 for r in simulate(['A']*3,2)))

if __name__=='__main__':unittest.main(verbosity=2)
