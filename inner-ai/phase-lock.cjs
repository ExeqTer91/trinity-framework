"use strict";
// Matrix.ai · Inner AI. Self-contained. Run with node phase-lock.cjs.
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
// Phase recovery from measurements in degrees. No key values are used to identify a phase.
function wrap(a,period=360) {
  return ((a+period/2)%period+period)%period-period/2;
}
function phaseFit(angles,prior,h=1) {
  if(!Array.isArray(angles)||angles.length!==3||!angles.every(Number.isFinite)||!Number.isFinite(prior)||![1,2].includes(h))
    throw RangeError("Invalid phase sample");
  const rad=Math.PI/180;
  let c=0,s=0;
  for(const a of angles){c+=Math.cos(3*a*rad);s+=Math.sin(3*a*rad);}
  const coherence=Math.hypot(c,s)/3;
  if(coherence<0.49) throw RangeError("Unreliable third harmonic");
  const center=Math.atan2(s,c)/(3*rad);
  const delta=wrap(center-prior,120);
  if(Math.abs(delta)>50)throw RangeError("Uncertain phase branch");
  const phase=prior+delta, labels=[], residual=[];
  for(const a of angles) {
    const d=[0,1,5].map(d=>({d,e:Math.abs(wrap(a-phase-120*h*d))})).sort((v,w)=>v.e-w.e)[0];
    if(d.e>40 || labels.includes(d.d))throw RangeError("Unresolved slots");
    labels.push(d.d);residual.push(d.e);
  }
  return {phase,coherence,labels,residual};
}
class PhaseLock {
  constructor(anchor=0,h=1) {
    if(!Number.isFinite(anchor)||![1,2].includes(h))throw RangeError("Invalid calibration");
    this.phase=anchor;this.h=h;this.r=0;this.frames=new Map();
  }
  receive(r,id,angle,x) {
    if(!Number.isSafeInteger(r)||r<0||r>3e12||!Number.isSafeInteger(id)||!Number.isFinite(angle)||![0,1].includes(x))
      throw RangeError("Invalid event");
    if(r<this.r) return {status:"stale",frames:[]};
    if(r>=this.r+4) return {status:"retry",frames:[]};
    if(!this.frames.has(r))this.frames.set(r,new Map());
    const frame=this.frames.get(r);
    if(frame.has(id)) {
      const z=frame.get(id);
      return {status:z.angle===angle&&z.x===x?"duplicate":"conflict",frames:[]};
    }
    if(frame.size>=3) throw RangeError("Excess samples");
    frame.set(id,{r,id,angle,x});
    const frames=[];
    while(this.frames.get(this.r)?.size===3){
      const samples=Array.from(this.frames.get(this.r).values());
      const fit=phaseFit(samples.map(z=>z.angle),this.phase,this.h);
      const readings=samples.map((z,i)=>({...z,d:fit.labels[i]}));
      frames.push({r:this.r,fit,readings});
      this.phase=fit.phase;this.frames.delete(this.r++);
    }
    return {status:"accepted",frames};
  }
}
// Synthetic source. Offset d travels only in the evaluator's separate truth map.
// The receiver sees a round, a packet ID assigned after shuffling, a phase and a bit.
function phaseSource(rows,h,seed,jitter=16,drift=7,initial=18) {
  const rand=randomSource(seed);
  const rowsWithAngle=rows.map(z=>({...z,angle:wrap(initial+drift*z.r+120*h*z.d+jitter*(2*rand()-1),360)}));
  const arrivals=shuffledBlocks(rowsWithAngle,randomSource(seed+131));
  const truth=new Map();
  const events=arrivals.map(({r,d,x,angle},id)=>{truth.set(id,d);return {r,id,angle,x};});
  return {events,truth};
}
function trialPhase(seed,h,anchor=0,n=666) {
  const src=phaseSource(packets(n,demo,h,0,seed),h,seed);
  const lock=new PhaseLock(anchor,h), router=new Harmony(h);
  let count=0, wrong=0, hits=0, maxError=0, minCoherence=1, comparisons=0;
  const reference=new Uint8Array(3);
  const expected=packets(n,demo,h);
  for(const ev of src.events){
    const batch=lock.receive(ev.r,ev.id,ev.angle,ev.x);
    if(batch.status!=="accepted") throw Error("Input outside window");
    for(const frame of batch.frames) {
      const e=Math.abs(wrap(frame.fit.phase-(18+7*frame.r)));
      maxError=Math.max(maxError,e);
      minCoherence=Math.min(minCoherence,frame.fit.coherence);
      for(const row of frame.readings) {
        count++; wrong+=Number(row.d!==src.truth.get(row.id));
        const result=router.accept(row.r,row.d,row.x);
        if(result.status!=="accepted")throw Error("Router admission");
        for(const z of result.out) {
          if(anchor===0 && (z.y!==guess(reference)||z.x!==expected[z.t].x||z.d!==expected[z.t].d)) throw Error("Wrong reconstruction");
          learn(reference,expected[z.t].x);
          if(z.t>=36){hits+=Number(z.x===z.y);comparisons++;}
        }
      }
    }
  }
  if(count!==n || router.head!==n || lock.frames.size!==0) throw Error("Incomplete");
  return {count,wrong,hits,comparisons,maxError,minCoherence};
}
function runPhaseTests(n=100) {
  const results={trials:0,measurements:0,wrong:0,hits:0,scored:0,maxError:0,minCoherence:1};
  for(let seed=1;seed<=n;seed++)for(const h of [1,2]){
    const r=trialPhase(seed,h);
    results.trials++;results.measurements+=r.count;results.wrong+=r.wrong;
    results.hits+=r.hits;results.scored+=r.comparisons;
    results.maxError=Math.max(results.maxError,r.maxError);
    results.minCoherence=Math.min(results.minCoherence,r.minCoherence);
  }
  if(results.wrong || results.scored!==results.hits || results.maxError>16.000001) throw Error("Phase recovery");
  const unanchored=trialPhase(1,1,120);
  if(unanchored.wrong!==666 || unanchored.hits!==630) throw Error("Cyclic ambiguity");
  const lock=new PhaseLock(0,1);
  if(lock.receive(1,6,0,1).status!=="accepted"||lock.receive(1,6,0,1).status!=="duplicate"||
     lock.receive(1,6,1,1).status!=="conflict"||lock.receive(4,8,90,1).status!=="retry")throw Error("Packet policy");
  for(let mask=0;mask<8;mask++) {
    for(let sign of [-1,1]) {
      const a=[0,1,5].map((d,i)=>120*d+sign*7+((mask>>i)&1?16:-16));
      const fit=phaseFit(a,-sign*16,1);
      if(fit.labels.join()!=="0,1,5")throw Error("Edge phase");
    }
  }
  let rejects=0;
  for(const v of [[0,0,0],[0,40,80],[59,179,299]]){
    try {phaseFit(v,0);}catch(e){if(e instanceof RangeError) rejects++;}
  }
  if(rejects!==3)throw Error("Collision guard");
  return {results,wrongAnchor:unanchored};
}
console.log(JSON.stringify(runPhaseTests(100),null,2));
