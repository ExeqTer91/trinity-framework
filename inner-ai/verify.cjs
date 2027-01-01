"use strict";
// Matrix.ai · Inner AI. Run with node verify.cjs. No imports or network.
function makeTable(maxP=7) {
  const width = 2*maxP-2;
  const windows = new Map(), shorter = new Map();
  let shortConflict = null, words = 0;
  for(let p=1;p<=maxP;++p) {
    for(let i=0;i<2**p;i++) {
      const word = i.toString(2).padStart(p,"0");
      const cycle = word.repeat(width+1);
      const h=cycle.slice(0,width), next=+cycle[width];
      const short=h.slice(0,-1);
      if(shorter.has(short) && shorter.get(short).next!==+h[width-1]) {
        shortConflict = [shorter.get(short).word,word,short];
      }
      shorter.set(short,{word,next:+h[width-1]});
      if(windows.has(h) && windows.get(h).next!==next) throw Error("Double continuation");
      if(!windows.has(h)) windows.set(h,{p,word,h,next});
      words++;
    }
  }
  const bank=Array.from(windows.values()).sort((a,b)=>a.next-b.next || a.p-b.p || (a.h<b.h?-1:a.h>b.h?1:0));
  const table=[];
  for(const entry of bank) {
    for(let bit=0;bit<=1;bit++) {
      const tail=entry.h.slice(1)+bit;
      let best=-1, idx=-1;
      for(let j=0;j<bank.length;j++) {
        const candidate=bank[j];
        let k=0;
        while(k<width && candidate.h[width-k-1]===tail[width-k-1]) k++;
        if(k>best || (k===best && candidate.p < bank[idx].p)) {
          best=k; idx=j;
        }
      }
      table.push(idx);
    }
  }
  return {bank,table,shortConflict,words};
}
// Matrix.ai | Ancient AI. All three numbers in the queue are bytes.
// One-byte reference: three base-five counters, centered on 2.
function guess1(s) { return Number(s % 5 > 2); }
function learn1(s, x) {
  const vote = Math.max(0, Math.min(4, s % 5 + 2*x - 1));
  return Math.floor(s/5) + 25*vote;
}

const move = new Uint8Array([0,54,117,75,3,90,118,15,120,99,6,59,8,30,9,23,121,70,124,195,126,25,12,70,127,5,129,122,18,28,20,35,135,42,137,4,11,62,13,78,128,94,130,110,19,32,21,39,136,45,138,52,27,58,29,62,31,66,33,70,34,74,36,78,38,82,40,5,43,94,44,98,46,122,48,106,49,110,51,114,142,14,144,59,147,67,149,16,152,17,153,83,155,131,157,91,159,132,162,133,164,123,166,134,168,115,169,26,56,58,173,28,60,62,177,30,64,66,181,32,68,70,185,2,72,74,189,35,76,78,193,37,80,82,197,39,84,5,201,41,88,90,205,42,92,94,209,1,96,98,213,45,100,122,217,47,104,106,221,4,108,110,225,50,112,114,229,52,53,14,170,143,57,59,174,22,61,15,178,146,65,67,182,23,69,16,186,150,73,75,190,24,77,17,194,119,81,83,198,25,85,131,202,156,89,7,206,139,93,132,210,160,97,99,214,10,101,133,218,163,105,123,222,141,109,134,226,167,113,115,230,116,230,116,209,1,185,2,137,4,194,119,127,5,89,7,214,10,129,122,164,123,225,125,142,14,149,16,155,131,162,133,174,22,190,24,206,139,222,141,118,15,152,17,159,132,166,134,9,23,126,25,214,140,169,26,18,28,8,30,19,32,20,35,193,37,21,39,201,41,135,42,136,45,217,47,225,50,138,52,170,143,174,145,178,146,9,148,186,150,190,151,126,154,202,156,206,158,210,160,214,161,218,163,222,165,226,167,0,54,169,171,27,58,18,175,11,62,8,179,31,66,19,183,121,70,185,187,34,74,20,191,13,78,124,195,38,82,21,199,127,86,201,203,3,90,135,207,128,94,209,211,44,98,136,215,129,102,217,219,48,106,137,223,130,110,225,227,51,114,138,231,142,55,170,172,144,59,174,176,118,63,178,180,147,67,9,184,149,71,186,188,117,75,190,192,152,79,194,196,153,83,126,200,155,87,202,204,157,91,206,208,159,95,210,212,120,99,214,216,162,103,218,220,164,107,222,224,166,111,226,228,168,115]);
// Three mutable bytes. No external clock. Entries are in next-use order.
function guess(q) { return Number(q[0] >= 116); }
function learn(q,x) {
  if (x!==0 && x!==1) return false;
  const next=move[q[0]*2+x];
  q[0]=q[1]; q[1]=q[2]; q[2]=next;
  return true;
}
// In lab mode h=2 reverses the relative rotation. Multiples of 3 collapse the slots.
function slotOf(d,h=1) {
  if(![0,1,5].includes(d) || !Number.isSafeInteger(h) || h<1 || h%3===0) throw RangeError("Phase collision or bad label");
  return (3-(h%3)*d%3)%3;
}
function sequence(h=1) {
  return [0,1,5].sort((a,b)=>slotOf(a,h)-slotOf(b,h));
}
class Harmony {
  constructor(h=1) {
    this.order=sequence(h);
    this.h=h;
    this.q=new Uint8Array(3);
    this.at=[0,0,0];
    this.head=0;
    this.wait=new Map();
  }
  accept(r,d,x) {
    if(!Number.isSafeInteger(r) || r<0 || r>3e12 || !this.order.includes(d) || (x!==0 && x!==1))
       return {status:"invalid",out:[]};
    const i=slotOf(d,this.h), t=3*r+i;
    if(t<this.head) return {status:"stale",out:[]};
    if(t-this.head>=12) return {status:"retry",out:[]};
    if(this.wait.has(t)) return {status:this.wait.get(t).x===x?"duplicate":"conflict",out:[]};
    this.wait.set(t,{r,d,x,t});
    // A faster phase can process new inputs while another is missing.
    // Only that same phase's prior state can influence the prediction.
    while(this.wait.has(3*this.at[i]+i)) {
      const row=this.wait.get(3*this.at[i]+i);
      row.y=Number(this.q[i]>=116);
      this.q[i]=move[2*this.q[i]+row.x];
      row.after=this.q[i];
      this.at[i]++;
    }
    const out=[];
    while(this.wait.has(this.head) && this.wait.get(this.head).y!==undefined) {
      out.push(this.wait.get(this.head));
      this.wait.delete(this.head++);
    }
    return {status:"accepted",out};
  }
}
function randomSource(seed) {
  let s=seed>>>0;
  return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;};
}
function shuffledBlocks(rows,rand,width=12) {
  const arr=rows.slice();
  for(let i=0;i<arr.length;i+=width) {
    for(let j=Math.min(arr.length,i+width)-1;j>i;j--) {
      const k=i+Math.floor(rand()*(j-i+1)); [arr[j],arr[k]]=[arr[k],arr[j]];
    }
  }
  return arr;
}
const demo={0:"10010",5:"110100",1:"1001101"};
function packets(n,words=demo,h=1,noise=0,seed=163) {
  const rand=randomSource(seed), order=sequence(h);
  return Array.from({length:n},(_,t)=>{
    const r=Math.floor(t/3), d=order[t%3], w=words[d];
    return {r,d,x:Number(w[r%w.length]) ^ Number(rand()<noise)};
  });
}
function scoreStream(rows,warm=36) {
  let q=new Uint8Array(3), s=62, n=0, right=0, simple=0, lag=0, lag21=0;
  for(let t=0;t<rows.length;t++) {
    const x=rows[t].x, y=guess(q);
    if(t>=warm) {
      right+=Number(y===x); simple+=Number(guess1(s)===x);
      lag+=Number(rows[t-3].x===x); lag21+=Number(rows[t-21].x===x);
      n++;
    }
    learn(q,x); s=learn1(s,x);
  }
  return {n,right,simple,lag,lag21};
}
function testCore() {
  const check=(v,s)=>{if(!v) throw Error(s);};
  const {bank,table,shortConflict,words}=makeTable();
  check(bank.length===232 && words===254 && shortConflict!==null, "Phase count");
  check(move.length===464 && new Set(table).size===232, "Table coverage");
  for(let i=0;i<232;i++){
    const row=bank[i];
    check(guess([i,0,0])===row.next, "Readout");
    for(let x=0;x<=1;x++){
      const target=row.h.slice(1)+x, q=new Uint8Array([i,6,9]);
      learn(q,x);
      check(q[0]===6 && q[1]===9 && q[2]===table[2*i+x], "Rotation");
      const best=bank[q[2]];
      let matched=12;
      while(matched>0 && !best.h.endsWith(target.slice(-matched))) matched--;
      check(matched>0 && !bank.some(z=>matched<12 && z.h.endsWith(target.slice(-matched-1))),"Suffix");
      if(x===row.next) check(matched===12, "Legal continuation");
    }
  }
  for(let s=0; s<125; ++s) for(let x=0;x<2;++x) {
    const a=s%5, b=Math.floor(s/5)%5, c=Math.floor(s/25);
    const v=(x===1 ? Math.min(a+1,4) : Math.max(a-1,0));
    check(guess1(s)===Number(a>2) && learn1(s,x)===b+5*c+25*v, "Counter transition");
  }
  const q = new Uint8Array([1,2,3]);
  check(!learn(q,9) && q.join()==="1,2,3","Cancel");
  let pairs=0, syncErrors=0;
  for(let i=0;i<232;i++) for(let j=0;j<232;j++) {
    let v=i;
    for(const c of bank[j].h) v=move[2*v+Number(c)];
    if(v!==j) syncErrors++;
    pairs++;
  }
  check(syncErrors===0,"Synchronisation");
  return {words, phases:bank.length, pairs, syncErrors, streams:bank.length**3, shortConflict};
}
function testAsync(seeds=100) {
  function check(v,msg) {if(!v) throw Error(msg);}
  let accepted=0, peak=0, runs=0, naiveRight=0, cleanTotal=0;
  let collision=false;
  try {new Harmony(3);}catch(e){collision=e instanceof RangeError;}
  check(collision && sequence(1).join()==="0,5,1" && sequence(2).join()==="0,1,5","Orders");
  const guard = new Harmony();
  const status=(r,d,x)=>guard.accept(r,d,x).status;
  check(status(1,0,1)==="accepted" && guard.at[0]===0, "In-lane gap");
  check(status(1,0,1)==="duplicate" && status(1,0,0)==="conflict", "Repeated");
  check(status(4,0,0)==="retry" && status(-1,5,1)==="invalid" && status(0,3,1)==="invalid" && status(0,5,9)==="invalid","Rejected");
  check(status(0,5,1)==="accepted" && guard.at[1]===1 && guard.head===0,"Independent advance");
  let batch=guard.accept(0,0,0);
  check(batch.out.length===2 && guard.at[0]===2 && guard.head===2,"Local catch-up");
  check(status(0,0,0)==="stale" && status(0,1,0)==="accepted" && guard.head===4,"Recovery");
  for(let h of [1,2]) for(let seed=1;seed<=seeds;seed++) {
    const rows=packets(666,demo,h,[0,.1,.5][(seed-1)%3],seed);
    const delivered=shuffledBlocks(rows,randomSource(12000+seed));
    const a=new Harmony(h), q=new Uint8Array(3);
    let pos=0;
    for(const input of delivered) {
      const result=a.accept(input.r,input.d,input.x);
      check(result.status==="accepted", "Unexpected rejection");
      peak=Math.max(peak,a.wait.size);
      for(const row of result.out) {
        const ref=rows[pos];
        check(row.t===pos && row.x===ref.x && row.d===ref.d && row.r===ref.r,"Ordering");
        check(row.y===guess(q),"Prediction mismatch");
        if((seed-1)%3===0 && pos>=36) check(row.y===row.x,"Clean miss");
        learn(q,ref.x);
        check(row.after===q[2], "Phase state mismatch");
        pos++;
      }
    }
    check(pos===rows.length && a.wait.size===0 && a.q.join()===q.join(),"Flush");
    if((seed-1)%3===0) {
      const outOfOrder=scoreStream(delivered);
      naiveRight+=outOfOrder.right; cleanTotal+=outOfOrder.n;
    }
    accepted+=pos; runs++;
  }
  return {runs,accepted,peak,naiveRight,cleanTotal};
}
function exampleResults() {
  const clean=packets(666), long={0:"00000001",5:"00000001",1:"00000001"};
  const s=clean.map(z=>z.x).join("").slice(0,630);
  return {period:(s+s).indexOf(s,1),clean:scoreStream(clean),
          noisy:scoreStream(packets(666,demo,1,.1)),random:scoreStream(packets(666,demo,1,.5)),
          outside:scoreStream(packets(666,long))};
}
// Byte-level reference for the two C operations. q[0..2], 12 slots, 16-bit head.
function put17(a,r,d,x,h=1) {
  if(!Number.isInteger(r)||r<0||r>=21845||![0,1,5].includes(d)||![1,2].includes(h)||![0,1].includes(x))return -1;
  const i=slotOf(d,h), t=3*r+i, head=a[15]+256*a[16];
  if(t<head)return -2;
  const gap=t-head;
  if(gap>=12)return -3;
  const old=a[3+gap];
  if(old)return ((old-1)&1)===x?0:-4;
  a[3+gap]=1+x;
  for(let j=gap%3;j<12;j+=3) {
    const s=a[3+j];
    if(!s)break;
    if(s>2)continue;
    const v=s-1;
    a[3+j]=3+2*Number(a[i]>=116)+v;
    a[i]=move[2*a[i]+v];
  }
  return 1;
}
function take17(a) {
  if(a[3]<3)return null;
  const v=a[3]-3, t=a[15]+256*a[16];
  for(let j=3;j<14;j++)a[j]=a[j+1];
  a[14]=0;a[15]=(t+1)&255;a[16]=(t+1)>>>8;
  return {t,x:v&1,y:v>>>1};
}
function testPacked(n=100) {
  let total=0;
  for(let h of [1,2]) for(let seed=0;seed<n;seed++) {
    const rand=randomSource(531+seed), a=new Uint8Array(17), ref=new Harmony(h);
    const stream=shuffledBlocks(packets(666,demo,h,.35,seed),rand);
    for(const z of stream) {
      if(put17(a,z.r,z.d,z.x,h)!==1)throw Error('Packed admission');
      const r=ref.accept(z.r,z.d,z.x);
      for(const row of r.out) {
        const u=take17(a);
        if(!u||u.t!==row.t||u.x!==row.x||u.y!==row.y)throw Error("Packed readout");
        total++;
      }
      if(take17(a)!==null || a[15]+256*a[16]!==ref.head || a.slice(0,3).join()!==ref.q.join())throw Error('Packed state');
    }
  }
  const b=new Uint8Array(17);
  for(let t=0;t<65535;t++) {
    if(put17(b,Math.floor(t/3),[0,5,1][t%3],t%2)!==1||take17(b).t!==t)throw Error("Counter");
  }
  if(b[15]!==255||b[16]!==255||put17(b,21845,0,1)!==-1)throw Error("End of session");
  return {matches:total, end:65535};
}
function review() {
  const sync=testCore(), runs=testAsync(1000), packed=testPacked(100), examples=exampleResults();
  if(examples.period!==630 || examples.clean.right!==630 || examples.noisy.right!==465 ||
    examples.random.right!==287 || examples.outside.right!==474 || runs.accepted!==1332000) throw Error("Unexpected results");
  return {sync,runs,packed,examples};
}

console.log(JSON.stringify(review(), null, 2));
