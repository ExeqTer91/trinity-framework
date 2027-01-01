"use strict";
// Run with node check-model.cjs. Only reads the neighboring release files.
const fs=require("node:fs"), path=require("node:path");
const read=name=>fs.readFileSync(path.join(__dirname,name),"utf8");
const check=(condition,name)=>{if(!condition)throw Error(name);};
const txt=read("InnerAI.txt"), app=read("Matrix-Inner-AI.html");
const embedded=app.split('<script id="inner-model" type="text/plain">')[1].split('</script>')[0];
check(txt===embedded,"HTML text mismatch");

// The text model is data only. No dynamic evaluation.
function readModel(src) {
  function requireField(ok){if(!ok) throw Error("Invalid InnerAI.txt model");}
  requireField(typeof src==="string" && src.length===1000 && !/[^\x0a\x20-\x7e]/.test(src));
  const lines=src.split("\n");
  requireField(lines.length===11 && lines[0]==="INNER1" && lines[10]==="");
  const names=["D","N","CUT","WIN","LOCK","ZERO","P","H","HEX"];
  const f={};
  for(let i=0;i<names.length;i++){
    const name=names[i],line=lines[i+1];
    requireField(line.startsWith(name+"="));
    const data=line.slice(name.length+1);
    requireField(name==="HEX"?/^[0-9a-f]{928}$/.test(data):/^\d+(,\d+)*$/.test(data));
    f[name]=data;
  }
  const offsets=f.D.split(",").map(Number), harmonics=f.H.split(",").map(Number);
  const n=+f.N, cut=+f.CUT, windowSize=+f.WIN, start=+f.ZERO, period=+f.P;
  const [percent,step,residual]=f.LOCK.split(",").map(Number);
  requireField(f.D==="0,1,5" && f.H==="1,2" && n===232 && cut*2===n && start===0 &&
    period===7 && windowSize===12 && f.LOCK==="49,50,40");
  const transitions=Uint8Array.from(f.HEX.match(/../g),s=>parseInt(s,16));
  requireField(transitions.length===2*n && transitions.every(i=>i<n));
  return {offsets,harmonics,n,cut,windowSize,start,period,coherence:percent/100,step,residual,transitions};
}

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
const model=readModel(txt), expected=makeTable(model.period).table;
const csv=s=>s.split(",").map(x=>Number(x.trim()));
const c=csv(read("inner_ai.h").split("ia_move[464] = {")[1].split("};")[0]);
const java=csv(read("InnerAI.java").split("MOVE = {")[1].split("};")[0]).map(x=>x+116);
for(const [name,arr] of Object.entries({c,java,txt:model.transitions})) {
  check(arr.length===464 && arr.every((x,i)=>x===expected[i]),name+" table mismatch");
}
for(const filename of ["verify.cjs","phase-lock.cjs"]){
  const decoded=csv(read(filename).split("const move = new Uint8Array([")[1].split("]);")[0]);
  check(decoded.length===464 && decoded.every((x,i)=>x===expected[i]),filename+" mismatch");
}
console.log("1,000 ASCII bytes. Embedded copy matches. All 464 transitions agree in every edition.");
