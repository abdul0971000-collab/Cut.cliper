'use strict';
// Pendengar: suara 16 kHz masuk, kata beserta detiknya keluar. Jalan di HP, suara tidak dikirim ke mana-mana.
importScripts('ort.js');
ort.env.wasm.numThreads=1;ort.env.wasm.wasmPaths=new URL('./',self.location.href).href;ort.env.logLevel='error';
let otak=null;
const kabar=(s,n)=>postMessage({kabar:s,n});
async function unduh(){
  const nama=['dengar-a.bin','dengar-b0.bin','dengar-b1.bin'],besar=[29120534,26000000,25423069],semua=besar.reduce((a,b)=>a+b);let sudah=0;const isi=[];
  for(let i=0;i<nama.length;i++){const r=await fetch(nama[i]);if(!r.ok)throw Error('unduh');const u=new Uint8Array(besar[i]),b=r.body.getReader();let o=0;for(;;){const{done,value}=await b.read();if(done)break;u.set(value,o);o+=value.length;sudah+=value.length;kabar('Menyiapkan pendengar',sudah/semua)}if(o!==besar[i])throw Error('unduh');isi.push(u)}
  const d=new Uint8Array(isi[1].length+isi[2].length);d.set(isi[1]);d.set(isi[2],isi[1].length);
  const tok=(await(await fetch('token.txt')).text()).split('\n').filter(Boolean).map(l=>{let s='';try{s=atob(l.split(' ')[0].replace(/=+$/,''))}catch{}return Uint8Array.from(s,c=>c.charCodeAt(0))});
  const op={executionProviders:['wasm'],graphOptimizationLevel:'all'};
  return{a:await ort.InferenceSession.create(isi[0],op),b:await ort.InferenceSession.create(d,op),tok};
}
const SARING=(()=>{const f=x=>x<1000?x*3/200:15+Math.log(x/1000)*27/Math.log(6.4),b=m=>m<15?m*200/3:1000*Math.exp(Math.log(6.4)/27*(m-15)),p=Array.from({length:82},(_,i)=>b(f(8000)*i/81)),w=[];
  for(let j=0;j<80;j++){const r=[];for(let k=0;k<201;k++){const v=Math.max(0,Math.min((k*40-p[j])/(p[j+1]-p[j]),(p[j+2]-k*40)/(p[j+2]-p[j+1])))*2/(p[j+2]-p[j]);if(v>0)r.push([k,v])}w.push(r)}return w})();
const COS=Float32Array.from({length:400},(_,i)=>Math.cos(2*Math.PI*i/400)),SIN=Float32Array.from({length:400},(_,i)=>Math.sin(2*Math.PI*i/400));
function mel(a){
  const x=new Float32Array(480400);x.set(a.subarray(0,480000),200);for(let i=0;i<200;i++)x[199-i]=x[201+i];
  const out=new Float32Array(80*3000),P=new Float32Array(201),nyata=Math.min(3000,Math.ceil(a.length/160)+2),g=new Float32Array(400),jm=new Float32Array(200),sl=new Float32Array(200);let maks=-10;out.fill(-10);
  for(let i=0;i<nyata;i++){for(let k=0;k<400;k++)g[k]=x[i*160+k]*(.5-.5*COS[k]);
    for(let k=1;k<200;k++){jm[k]=g[k]+g[400-k];sl[k]=g[k]-g[400-k]}
    for(let f=0;f<=200;f++){let re=g[0]+(f&1?-g[200]:g[200]),im=0;for(let k=1,q=f;k<200;k++){re+=jm[k]*COS[q];im+=sl[k]*SIN[q];q+=f;if(q>=400)q-=400}P[f]=re*re+im*im}
    for(let j=0;j<80;j++){let s=0;for(const[k,v]of SARING[j])s+=P[k]*v;const l=Math.log10(Math.max(s,1e-10));out[j*3000+i]=l;if(l>maks)maks=l}}
  for(let i=0;i<out.length;i++)out[i]=(Math.max(out[i],maks-8)+4)/4;
  return out;
}
const T=(t,d,s)=>new ort.Tensor(t,d,s);
async function dengar(a){
  const r=await otak.a.run({[otak.a.inputNames[0]]:T('float32',mel(a),[1,80,3000])}),ck=r[otak.a.outputNames[0]],cv=r[otak.a.outputNames[1]];
  let sk=T('float32',new Float32Array(6*448*512),[6,1,448,512]),sv=T('float32',new Float32Array(6*448*512),[6,1,448,512]),t=[50258,50275,50359,50363],off=0;const ids=[],A=[];
  const maks=Math.min(220,Math.ceil(a.length/16000*9)+12);
  while(ids.length<maks){
    const o=await otak.b.run({tokens:T('int64',BigInt64Array.from(t,BigInt),[1,t.length]),in_n_layer_self_k_cache:sk,in_n_layer_self_v_cache:sv,n_layer_cross_k:ck,n_layer_cross_v:cv,offset:T('int64',BigInt64Array.of(BigInt(off)),[1])});
    sk=o.out_n_layer_self_k_cache;sv=o.out_n_layer_self_v_cache;off+=t.length;
    const L=o.logits.data,V=50258,b=L.length-51865;let n=0,m=-Infinity;for(let i=0;i<V;i++)if(L[b+i]>m&&!(ids.length===0&&i===50257)){m=L[b+i];n=i}
    A.push(Float32Array.from(o.perhatian.data.subarray(o.perhatian.data.length-1500)));
    if(n===50257)break;ids.push(n);t=[n];
    const k=ids.length;if(k>12)for(let p=1;p<=4;p++)if([...Array(p*3).keys()].every(i=>ids[k-1-i]===ids[k-1-i-p]))return susun(ids.slice(0,k-p*3),A,a.length);
  }
  return susun(ids,A,a.length);
}
function susun(ids,A,pjg){ // cocokkan tiap kata dengan waktunya (jalur terbaik)
  const n=ids.length,F=Math.min(1500,Math.ceil(pjg/320));if(!n)return[];
  const M=ids.map((_,i)=>{const x=A[i].subarray(0,F);let r=0,s=0;for(const v of x)r+=v;r/=F;for(const v of x)s+=(v-r)**2;s=Math.sqrt(s/F)+1e-9;return x.map(v=>(v-r)/s)});
  const D=Array.from({length:n+1},()=>new Float32Array(F+1).fill(1e9)),J=Array.from({length:n+1},()=>new Uint8Array(F+1));D[0][0]=0;
  for(let i=1;i<=n;i++)for(let j=1;j<=F;j++){const d=D[i-1][j-1],u=D[i-1][j],l=D[i][j-1],m=Math.min(d,u,l);J[i][j]=m===d?0:m===u?1:2;D[i][j]=m-M[i-1][j-1]}
  const mulai=new Array(n).fill(0),akhir=new Array(n).fill(0);let i=n,j=F;while(i>0&&j>0){if(!akhir[i-1])akhir[i-1]=j*.02;mulai[i-1]=(j-1)*.02;const g=J[i][j];if(g!==2)i--;if(g!==1)j--}
  const kata=[],dek=new TextDecoder();let kini=null;
  ids.forEach((id,q)=>{const b=otak.tok[id]||new Uint8Array;if(!kini||b[0]===32){kini={b:[],t:mulai[q],z:akhir[q]};kata.push(kini)}kini.b.push(...b);kini.z=akhir[q]});
  return kata.map(k=>[dek.decode(Uint8Array.from(k.b)).trim(),k.t,k.z]).filter(k=>/[\p{L}\p{N}]/u.test(k[0]));
}
onmessage=async({data:a})=>{try{
  otak??=await unduh();const L=800,n=Math.ceil(a.length/L),k=new Float32Array(n);for(let i=0;i<n;i++){let s=0;const x=a.subarray(i*L,(i+1)*L);for(const v of x)s+=v*v;k[i]=Math.sqrt(s/x.length)}
  const p=[0];while(n-p.at(-1)>25*20){const q=p.at(-1);let b=q+13*20,m=9;for(let i=q+13*20;i<q+25*20;i++){const v=(k[i-1]||0)+k[i]+(k[i+1]||0);if(v<m){m=v;b=i}}p.push(b)}p.push(n);
  const hasil=[];for(let i=0;i+1<p.length;i++){kabar('Mendengarkan',i/(p.length-1));const x=a.slice(p[i]*L,p[i+1]*L);if(!x.some(v=>Math.abs(v)>.01))continue;for(const[w,t,z]of await dengar(x))hasil.push([w,t+p[i]*L/16000,z+p[i]*L/16000])}
  postMessage({hasil})}catch(e){otak=null;postMessage({gagal:String(e?.message||e)})}};
