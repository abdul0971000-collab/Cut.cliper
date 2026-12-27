'use strict';
// AI kecil yang jalan di HP: subtitle dari suara, potong latar orang, dan cek mata. Tidak ada yang dikirim keluar.
const alamat=n=>new URL('ai/'+n,document.baseURI).href;
async function suaraBicara(p,media){ // suara video jadi, tanpa lagu dan efek, 16 kHz satu jalur
  const b=await campur({...p,lagu:null,sfx:[],tutup:0,suara:null},media,()=>{});if(!b)return null;
  const x=new OfflineAudioContext(1,Math.ceil(b.duration*16000),16000),s=x.createBufferSource();s.buffer=b;s.connect(x.destination);s.start();return(await x.startRendering()).getChannelData(0);
}
let pekerja=null;
const HANYALENGKAP='Ini hanya ada di Meja edit versi lengkap.';
async function dengarkan(p,media,lapor){
  if(self.RINGAN)throw Error(HANYALENGKAP);
  const a=await suaraBicara(p,media);if(!a||!a.some(v=>Math.abs(v)>.01))throw Error('Videonya tidak ada suaranya');
  pekerja??=new Worker(alamat('pekerja.js'));
  return new Promise((ya,tidak)=>{pekerja.onmessage=({data:d})=>{if(d.kabar)lapor(d.kabar,d.n);else if(d.hasil)ya(d.hasil);else{pekerja.terminate();pekerja=null;tidak(Error(d.gagal==='unduh'?'Pendengarnya gagal diunduh. Cek internet lalu coba lagi.':'HP ini belum kuat mendengarkan otomatis. Pakai cara ketuk.'));console.warn(d.gagal)}};
    pekerja.onerror=e=>{pekerja=null;tidak(Error('Pendengarnya tidak bisa dibuka di sini. Pakai cara ketuk.'));console.warn(e.message)};pekerja.postMessage(a,[a.buffer])});
}
const jadiBaris=(kata,maks=4)=>{kata=kata.map(([w,t,z])=>[w,Math.max(0,t-.07),z]);const r=[];let b=null;kata.forEach(([w,t,z],i)=>{const lalu=kata[i-1];
  if(!b||b.k.length>=maks||(b.k.map(x=>x[0]).join(' ')+' '+w).length>22||/[.,!?;:]$/.test(lalu[0])||t-lalu[2]>.45){b={k:[]};r.push(b)}b.k.push([w,t,z])});
  for(let i=r.length-1;i>0;i--){const k=r[i].k,q=r[i-1].k;if(k.length===1&&k[0][1]-q.at(-1)[2]<.45&&q.length<6&&(q.map(x=>x[0]).join(' ')+' '+k[0][0]).length<=27&&!/[.!?]$/.test(q.at(-1)[0])){q.push(k[0]);r.splice(i,1)}}
  return r.map((b,i)=>{const di=Math.max(0,b.k[0][1]-.04),next=r[i+1]?.k[0][1]-.04,z=b.k.at(-1)[2]+.12;return{isi:b.k.map(x=>x[0].replace(/\*/g,'')).join(' '),di,lama:Math.max(.3,(next!==undefined&&next-z<.5?next:z)-di),gaya:'subtitle',gerak:'menyala',y:72,waktu:b.k.map(x=>Math.max(0,x[1]-di))}})};

let alatLihat=null;
const lihatAI=()=>self.RINGAN?Promise.reject(Error(HANYALENGKAP)):alatLihat??=(async()=>{const m=await import(alamat('lihat.js')),w={wasmLoaderPath:alamat('vision_wasm_internal.js'),wasmBinaryPath:alamat('vision_wasm_internal.wasm')},isi=async n=>{const r=await fetch(alamat(n));if(!r.ok)throw Error('unduh');return new Uint8Array(await r.arrayBuffer())};return{m,w,isi}})().catch(e=>{alatLihat=null;throw Error('Alat pintarnya gagal dibuka. Cek internet lalu coba lagi.')});
let segmen=null,jamS=0;const masukS=document.createElement('canvas');masukS.width=masukS.height=256;const mctx=masukS.getContext('2d',{willReadFrequently:true});
const topeng=document.createElement('canvas');topeng.width=topeng.height=256;const tctx=topeng.getContext('2d');let topengD=null,sumberLalu=null;
async function siapkanOrang(){segmen??=(async()=>{const{m,w,isi}=await lihatAI();return m.ImageSegmenter.createFromOptions(w,{baseOptions:{modelAssetBuffer:await isi('orang.bin'),delegate:'CPU'},runningMode:'VIDEO',outputConfidenceMasks:true,outputCategoryMask:false})})().catch(e=>{segmen=null;throw e});segmenJadi=await segmen;return segmenJadi}
let segmenJadi=null;const orangK=document.createElement('canvas');
function cungkil(g,t,maks=1280){ // kembalikan gambar orangnya saja, latarnya bening
  if(!segmenJadi)return null;mctx.drawImage(g.src,0,0,256,256);jamS+=34;const r=segmenJadi.segmentForVideo(masukS,jamS),q=r.confidenceMasks.at(-1),d=q.getAsFloat32Array();
  topengD??=tctx.createImageData(256,256);const lanjut=sumberLalu&&t>=sumberLalu&&t-sumberLalu<.12;sumberLalu=t;
  for(let i=0,j=3;i<65536;i++,j+=4){const v=Math.max(0,Math.min(1,(d[i]-.35)/.4))*255;topengD.data[j]=lanjut?topengD.data[j]*.35+v*.65:v}r.close();tctx.putImageData(topengD,0,0);
  const s=Math.min(1,maks/Math.max(g.w,g.h));orangK.width=Math.round(g.w*s);orangK.height=Math.round(g.h*s);const x=orangK.getContext('2d');x.imageSmoothingQuality='high';x.filter=`blur(${Math.max(1,orangK.height/500)}px)`;x.drawImage(topeng,0,0,orangK.width,orangK.height);x.filter='none';x.globalCompositeOperation='source-in';x.drawImage(g.src,0,0,orangK.width,orangK.height);x.globalCompositeOperation='source-over';
  return{src:orangK,w:orangK.width,h:orangK.height};
}
let muka=null;
async function siapkanMuka(){const{m,w,isi}=await lihatAI();return muka??=await m.FaceLandmarker.createFromOptions(w,{baseOptions:{modelAssetBuffer:await isi('muka.bin'),delegate:'CPU'},runningMode:'IMAGE',numFaces:3,outputFaceBlendshapes:true,minFaceDetectionConfidence:.4})}
async function pasWajah(p,media,i){ // geser gambar klip supaya wajahnya di tengah
  await siapkanMuka();const q=p.klip[i],m=media[q.dari],[W,H]=UKURAN[p.layar],k=document.createElement('canvas'),pos=[],N=m.gambar?1:8;let G=null;const sink=m.gambar?null:new(MB().CanvasSink)(await jalurGambar(m),m.w>1280?{width:1280}:{});
  for(let n=0;n<N;n++){let g=m.gambar;if(!g){const v=await sink.getCanvas(q.mulai+(q.sampai-q.mulai)*(n+.5)/N);if(!v)continue;g={src:v.canvas,w:v.canvas.width,h:v.canvas.height}}g=olah(g,q,3);G=g;const s=Math.min(1,960/Math.max(g.w,g.h));k.width=g.w*s;k.height=g.h*s;k.getContext('2d').drawImage(g.src,0,0,k.width,k.height);
    let b=null;for(const L of muka.detect(k).faceLandmarks){const X=L.map(o=>o.x),a=Math.min(...X),z=Math.max(...X);if(!b||z-a>b.l)b={l:z-a,x:(a+z)/2}}if(b)pos.push(b.x)}
  if(!pos.length)return null;pos.sort((a,b)=>a-b);const w=G.w*Math.max(W/G.w,H/G.h)*q.besar/100,ruang=Math.max(0,(w-W)/2/W);return Math.round(Math.max(-ruang,Math.min(ruang,w/W*(.5-pos[pos.length>>1])))*1000)/10}
async function cekMata(p,media,lapor,batal){ // putar video jadi dari awal sampai habis, cari mata tertutup di atas 0,3 detik
  await siapkanMuka();
  const[W,H]=UKURAN[p.layar].map(v=>v*2/3),k=document.createElement('canvas');k.width=W;k.height=H;const c=k.getContext('2d',{alpha:false,willReadFrequently:true}),T=panjangKlip(p),fps=10,N=Math.floor(T*fps),hasil=[];
  const polos={...p,klip:p.klip.map(q=>({...q,masuk:'potong',latar:'asli'})),efek:{cahaya:0,pinggir:0,bintik:0,hangat:0},bingkai:'tidak',teks:[],stiker:[],efekj:[]};
  const pakai=new Map(),ambil=async(id,kunci,waktu)=>{const q=media[id];if(q.jenis==='gambar')return q.gambar;if(!pakai.has(kunci))pakai.set(kunci,new(MB().CanvasSink)(await jalurGambar(q),{poolSize:2,...(q.w>1280?{width:1280}:{})}).canvasesAtTimestamps(waktu()));const{value:v}=await pakai.get(kunci).next();return v?{src:v.canvas,w:v.canvas.width,h:v.canvas.height}:null};
  try{for(let n=0;n<N;n++){if(batal.aborted)return null;const t=n/fps,a=klipDi(p,t),q=p.klip[a.i],bi=brollDi(p,t),b=p.broll[bi];
    const urut=(cocok,f)=>()=>{const r=[];for(let x=n;x<N&&cocok(x/fps);x++)r.push(f(x/fps));return r};
    const g=olah(await ambil(q.dari,'k'+a.i,urut(x=>klipDi(p,x)?.i===a.i,x=>Math.min(q.sampai-.001,q.mulai+(x-a.a)*q.cepat))),q,3),h=b?await ambil(b.dari,'b'+bi,urut(x=>brollDi(p,x)===bi,x=>Math.min(b.mulai+x-b.di,media[b.dari].lama-.05))):null;
    gambar(c,W,H,polos,t,g,h);const r=muka.detect(k);let v=null;
    r.faceBlendshapes.forEach((s,i)=>{const L=r.faceLandmarks[i],xs=L.map(o=>o.x),lebar=Math.max(...xs)-Math.min(...xs);if(lebar<.07)return;const nilai=o=>s.categories.find(x=>x.categoryName===o)?.score??0,j=Math.min(nilai('eyeBlinkLeft'),nilai('eyeBlinkRight'));if(!v||lebar>v.lebar)v={j,lebar}});
    hasil.push(v?v.j:null);if(n%4===0){lapor(n/N);await new Promise(r=>setTimeout(r))}}}
  finally{for(const i of pakai.values())i.return?.()}
  const ada=hasil.filter(x=>x!==null).sort((a,b)=>a-b);if(!ada.length)return{ada:0,N,daftar:[]};
  const batas=Math.min(.45,ada[ada.length>>1]+.16),daftar=[];let s=null;for(let n=0;n<=N;n++){const m=n<N&&hasil[n]!==null&&hasil[n]>batas;if(m&&s===null)s=n;if(!m&&s!==null){if((n-s)/fps>=.3)daftar.push([s/fps,n/fps]);s=null}}
  const awal=hasil[0]!==null&&hasil[0]>Math.min(batas,.3)&&!(daftar[0]?.[0]===0);if(awal)daftar.unshift([0,.1]);
  return{ada:ada.length,N,daftar};
}
