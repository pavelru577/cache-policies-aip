const fs=require('fs'),path=require('path'),assert=require('node:assert/strict'),W=__dirname;
const cache=require(path.join(W,'browser/core.js'));
let steps=0;
for(const f of JSON.parse(fs.readFileSync(path.join(__dirname,'tests/cache-fixtures.json'),'utf8'))){
 const actual=cache.simulate(f.trace,f.capacity);
 for(let i=0;i<3;i++){
  const a=actual[i],e=f.result[i];assert.equal(a.hits,e.hits);assert.equal(a.modeled_ms,e.modeled_ms);
  for(let j=0;j<a.steps.length;j++){
   const x=a.steps[j],y=e.steps[j];assert.equal(x.hit,y.hit);
   if(a.policy==='ARC')for(const k of ['T1','T2','B1','B2','p'])assert.deepEqual(x[k],y[k]);
   else if(a.policy==='LRU')assert.deepEqual(x.resident,y.resident);
   else {assert.deepEqual([...x.resident].sort(),[...y.resident].sort());const freqs={};for(const [n,keys]of Object.entries(y.buckets))for(const key of keys)freqs[key]=Number(n);assert.deepEqual(x.frequencies,freqs);}
   steps++;
  }
 }
}
console.log('Проверено состояний Python/JavaScript:',steps);
