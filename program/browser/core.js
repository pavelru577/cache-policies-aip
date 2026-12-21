/* ARC: Megiddo & Modha, FAST 2003, fig. 4. Ordered maps: LRU at left. */
(function(root){
const oldest=m=>m.keys().next().value;
class Cache{
 constructor(policy,c){if(!Number.isInteger(c)||c<0)throw Error('Некорректная ёмкость');this.policy=policy;this.c=c;this.items=new Map();this.freq=new Map();this.clock=0;this.p=0;this.t1=new Map();this.t2=new Map();this.b1=new Map();this.b2=new Map();}
 replace(k){if(this.t1.size&&(this.t1.size>this.p||(this.b2.has(k)&&this.t1.size===this.p))){const v=oldest(this.t1);this.t1.delete(v);this.b1.set(v,null);}else if(this.t2.size){const v=oldest(this.t2);this.t2.delete(v);this.b2.set(v,null);}}
 access(k){this.clock++;if(!this.c)return false;
  if(this.policy==='ARC'){
   if(this.t1.has(k)||this.t2.has(k)){this.t1.delete(k);this.t2.delete(k);this.t2.set(k,k);return true;}
   if(this.b1.has(k)){this.p=Math.min(this.c,this.p+Math.max(1,this.b2.size/this.b1.size));this.replace(k);this.b1.delete(k);this.t2.set(k,k);}
   else if(this.b2.has(k)){this.p=Math.max(0,this.p-Math.max(1,this.b1.size/this.b2.size));this.replace(k);this.b2.delete(k);this.t2.set(k,k);}
   else{if(this.t1.size+this.b1.size===this.c){if(this.t1.size<this.c){this.b1.delete(oldest(this.b1));this.replace(k);}else this.t1.delete(oldest(this.t1));}else if(this.t1.size+this.b1.size<this.c){const total=this.t1.size+this.t2.size+this.b1.size+this.b2.size;if(total>=this.c){if(total===2*this.c)this.b2.delete(oldest(this.b2));this.replace(k);}}this.t1.set(k,k);}return false;
  }
  if(this.items.has(k)){this.items.delete(k);this.items.set(k,k);const f=this.freq.get(k);this.freq.set(k,{n:f.n+1,t:this.clock});return true;}
  if(this.items.size===this.c){let v=oldest(this.items);if(this.policy==='LFU')for(const key of this.items.keys()){const a=this.freq.get(key),b=this.freq.get(v);if(a.n<b.n||(a.n===b.n&&a.t<b.t))v=key;}this.items.delete(v);this.freq.delete(v);}
  this.items.set(k,k);this.freq.set(k,{n:1,t:this.clock});return false;
 }
 state(){if(this.policy==='ARC')return {T1:[...this.t1.keys()],T2:[...this.t2.keys()],B1:[...this.b1.keys()],B2:[...this.b2.keys()],p:this.p};return {resident:[...this.items.keys()],frequencies:Object.fromEntries([...this.freq].map(([k,v])=>[k,v.n]))};}
}
function simulate(trace,c,hit=5,miss=800){return ['LRU','LFU','ARC'].map(policy=>{const cache=new Cache(policy,c);let hits=0;const steps=trace.map(key=>{const found=cache.access(key);hits+=+found;return {key,hit:found,...cache.state()};});return {policy,hits,misses:trace.length-hits,hit_ratio:trace.length?hits/trace.length:0,modeled_ms:hits*hit+(trace.length-hits)*miss,steps};});}
root.CacheCore={Cache,simulate};if(typeof module!=='undefined')module.exports=root.CacheCore;
})(typeof globalThis!=='undefined'?globalThis:this);
