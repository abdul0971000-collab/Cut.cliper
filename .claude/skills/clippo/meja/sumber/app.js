'use strict';
{
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const kv=$('kanvas'),c=kv.getContext('2d',{alpha:false}),gulir=$('gulir'),isi=$('isi'),lembar=$('lembar');
const media={},mundur=[],maju=[];
let P=rapikan({},{});let mataBuruk=null,mataKunci='';
let cur=0,pps=48,pilihan=null,main=false,terakhir='',buka_=null,tukar=null;
const jam=t=>`${Math.floor(t/60)}:${(t%60).toFixed(1).padStart(4,'0')}`,total=()=>panjang(P);

/* ---------- kabar dan simpanan ---------- */
let tk;const kabar=(s,lama=3200)=>{$('kabar').textContent=s;$('kabar').hidden=!s;clearTimeout(tk);if(lama)tk=setTimeout(()=>$('kabar').hidden=true,lama)};
const gudang=new Promise(r=>{try{const q=indexedDB.open('mejaedit',1);q.onupgradeneeded=()=>q.result.createObjectStore('berkas');q.onsuccess=()=>r(q.result);q.onerror=()=>r(null)}catch{r(null)}});
const db=async(cara,f)=>{const d=await gudang;if(!d)return null;return new Promise(r=>{try{const t=d.transaction('berkas',cara),q=f(t.objectStore('berkas'));t.oncomplete=()=>r(q.result??null);t.onerror=t.onabort=()=>r(null)}catch{r(null)}})};
const ingat=(k,v)=>{try{v===undefined?0:localStorage.setItem('mejaedit.'+k,v);return localStorage.getItem('mejaedit.'+k)}catch{return null}};
const simpanProyek=()=>ingat('resep',JSON.stringify({P,berkas:Object.values(media).filter(m=>m.id!=='contoh').map(m=>({id:m.id,nama:m.nama,jenis:m.jenis}))}));

/* ---------- perubahan ---------- */
function ubah(f,{gabung}={}){ // satu langkah yang bisa dibatalkan
  const lama=JSON.stringify(P),q=JSON.parse(lama);f(q);const baru=rapikan(q,media);
  if(JSON.stringify(baru)===lama)return;
  if(!gabung||gabung!==terakhir){mundur.push(lama);if(mundur.length>80)mundur.shift()}
  terakhir=gabung||'';maju.length=0;P=baru;segar();
}
function langkah(a,b){if(!a.length)return;berhenti();b.push(JSON.stringify(P));P=rapikan(JSON.parse(a.pop()),media);terakhir='';pilihan=null;tutupLembar();segar()}
function segar(){cur=Math.min(cur,Math.max(0,total()));bingkai();garis();tampil();simpanProyek();
  $('mundur').disabled=!mundur.length;$('maju').disabled=!maju.length;$('contoh').hidden=!P.klip.some(k=>k.dari==='contoh')&&P.klip.length>0;$('simpan').disabled=!P.klip.length}
const geserSetelah=(p,di,d)=>{for(const x of[...p.broll,...p.teks,...p.stiker,...p.sfx,...p.efekj])if(x.di>=di-.001)x.di=Math.max(di+Math.min(0,d),x.di+d)};
function iris(k,mulai,sampai){ // potongan klip; gerak dari posisi 1 ke 2 tetap nyambung
  const r={...k,mulai,sampai};if(mulai>k.mulai+.001)r.masuk='potong';if(!k.akhir)return r;const L=k.sampai-k.mulai,di=t=>{const s=halus((t-k.mulai)/L);return Object.fromEntries(['besar','x','y'].map(n=>[n,k[n]+(k.akhir[n]-k[n])*s]))};
  return{...r,...di(mulai),akhir:di(sampai)}}
function buangWaktu(p,a,b){ // buang detik a sampai b dari semua jalur
  const d=b-a;p.sfx=p.sfx.filter(x=>x.di<a||x.di>=b).map(x=>x.di>=b?{...x,di:x.di-d}:x);for(const j of['broll','teks','stiker','efekj'])p[j]=p[j].filter(x=>{const z=x.di+x.lama;if(z<=a+.001)return true;if(x.di>=b-.001){x.di-=d;return true}
    const kiri=Math.max(0,a-x.di),kanan=Math.max(0,z-b);if(kiri+kanan<.25)return false;if(!kiri&&j==='broll')x.mulai+=b-x.di;x.di=Math.min(x.di,a);x.lama=kiri+kanan;delete x.waktu;return true});
  let t=0;p.klip=p.klip.flatMap(k=>{const l=lamaKlip(k),s=t,e=t+l;t=e;if(e<=a||s>=b)return[k];const h=[];
    if(s<a-.03)h.push(iris(k,k.mulai,k.mulai+(a-s)*k.cepat));if(e>b+.03)h.push(iris(k,k.mulai+(b-s)*k.cepat,k.sampai));return h});
}

/* ---------- berkas ---------- */
async function muat(file,id,nama,jenis){
  jenis??=file.type.startsWith('image/')?'gambar':file.type.startsWith('audio/')?'audio':'video';
  const m={id,nama,jenis,file,lama:60,el:[]};
  if(jenis==='gambar'){const b=await createImageBitmap(file,{imageOrientation:'from-image'}),s=Math.min(1,2160/Math.max(b.width,b.height)),k=document.createElement('canvas');k.width=b.width*s;k.height=b.height*s;k.getContext('2d').drawImage(b,0,0,k.width,k.height);m.w=k.width;m.h=k.height;m.gambar={src:k,w:m.w,h:m.h};m.kecil=[{t:0,u:mini(k,m.w,m.h)}];media[id]=m;return m}
  let ja,jv;try{m.input=buka(file);ja=await m.input.getPrimaryAudioTrack();jv=jenis==='video'?await m.input.getPrimaryVideoTrack():null}catch{throw Error('Berkas ini tidak bisa dibuka')}
  if(jenis==='video'){if(!jv)throw Error('Berkas ini tidak ada gambarnya');if(!await jv.canDecode())throw Error('Jenis video ini belum bisa dibuka di sini. Ubah dulu ke MP4 biasa.');
    m.w=await jv.getDisplayWidth();m.h=await jv.getDisplayHeight();m.jv=jv}
  else if(!ja)throw Error('Berkas ini tidak ada suaranya');
  m.suara=!!ja&&await ja.canDecode();m.ja=ja;m.lama=await m.input.computeDuration(jv?[jv]:[ja]);m.url=URL.createObjectURL(file);
  for(let i=0;i<(jenis==='video'?2:1);i++){const v=document.createElement(jenis==='video'?'video':'audio');v.src=m.url;v.preload='auto';v.playsInline=true;v.style.cssText='position:absolute;width:2px;height:2px;opacity:0;pointer-events:none;left:0;top:0';
    v.addEventListener('seeked',()=>{if(!main)tampil()});v.addEventListener('loadeddata',()=>{if(!main)tampil()});$('bingkai').append(v);m.el.push(v)}
  if(jenis==='video'){m.kecil=[];cuplik(m)}
  media[id]=m;return m;
}
const mini=(g,w,h)=>{const k=document.createElement('canvas');k.height=108;k.width=Math.round(108*w/h);k.getContext('2d').drawImage(g,0,0,k.width,k.height);return k.toDataURL('image/jpeg',.6)};
async function cuplik(m){const n=Math.min(40,Math.max(3,Math.ceil(m.lama))),w=Array.from({length:n},(_,i)=>(i+.3)*m.lama/n);let i=0;m.jarak=m.lama/n;
  try{for await(const v of new Mediabunny.CanvasSink(m.jv,{height:108,poolSize:2}).canvasesAtTimestamps(w)){if(v)m.kecil.push({t:i*m.jarak,u:mini(v.canvas,v.canvas.width,v.canvas.height)});i++;if(i%8===0||i===n)garis()}}catch{}}
const masukkan=async(f,h)=>{const m=await muat(f,nomor(h),f.name);db('readwrite',s=>s.put(f,m.id));return m};
let tutupMata=null;
const nomor=h=>{let i=1;while(media[h+i])i++;return h+i};
async function terima(files,untuk){
  for(const f of files){kabar('Membuka '+f.name,0);
    try{const j=untuk==='lagu'?'audio':undefined,m=await muat(f,nomor(untuk==='lagu'?'m':f.type.startsWith('image/')?'g':'v'),f.name.slice(0,60),j);
      if(f.size<4e8)db('readwrite',s=>s.put(f,m.id));
      if(untuk==='klip'){const awal=P.klip.some(k=>k.dari==='contoh');ubah(p=>{if(awal){p.klip=[];p.teks=[];p.broll=[];p.stiker=[];p.sfx=[];p.efekj=[];p.bingkai='tidak';p.efek={}}p.klip.push({dari:m.id,mulai:0,sampai:m.jenis==='gambar'?4:m.lama})});if(awal)pindah(0)}
      else if(untuk==='broll'){ubah(p=>p.broll.push({dari:m.id,di:tutupMata?.[0]??pas(cur),lama:tutupMata?.[1]??2.5}));tutupMata=null;buka1('broll',P.broll.findIndex(b=>b.dari===m.id))}
      else if(untuk==='ganti'){const i=pilihan?.j==='klip'?pilihan.i:0;ubah(p=>{const k=p.klip[i],a=p.klip.slice(0,i).reduce((s,x)=>s+lamaKlip(x),0),l=lamaKlip(k);k.dari=m.id;k.mulai=0;k.sampai=m.jenis==='gambar'?l*k.cepat:Math.min(m.lama,l*k.cepat);k.pangkas=null;geserSetelah(p,a+l,lamaKlip(k)-l)});buka1('klip',i)}
      else{ubah(p=>{p.lagu={dari:m.id,suara:12}});buka1('lagu',0)}
      kabar(untuk==='klip'?'Video masuk':'Sudah masuk')}
    catch(e){kabar(e.message||'Berkas gagal dibuka',6000)}}
}
for(const[i,u]of[['fVideo','klip'],['fBroll','broll'],['fLagu','lagu'],['fGanti','ganti']])$(i).onchange=e=>{const f=[...e.target.files];e.target.value='';terima(f,u)};

function buatContoh(){ // gambar contoh, bukan orang sungguhan
  const k=document.createElement('canvas');k.width=1080;k.height=1920;const x=k.getContext('2d');let g=x.createRadialGradient(760,560,60,700,700,1500);g.addColorStop(0,'#ff9d6b');g.addColorStop(.35,'#a5456a');g.addColorStop(1,'#2a1538');x.fillStyle=g;x.fillRect(0,0,1080,1920);
  x.fillStyle='#ffd9a0';x.beginPath();x.arc(760,560,150,0,7);x.fill();x.fillStyle='#1c0f27';x.fillRect(0,1500,1080,420);x.fillStyle='#351d45';x.fillRect(0,1500,1080,26);
  x.save();x.translate(470,980);x.rotate(-.28);x.fillStyle='#140b1c';x.beginPath();x.roundRect(-46,150,92,470,40);x.fill();x.fillStyle='#8f7d9c';x.beginPath();x.roundRect(-128,-250,256,400,128);x.fill();x.save();x.clip();x.strokeStyle='#554463';x.lineWidth=9;for(let i=-300;i<300;i+=42){x.beginPath();x.moveTo(-140,i);x.lineTo(140,i);x.stroke();x.beginPath();x.moveTo(i,-260);x.lineTo(i,160);x.stroke()}x.fillStyle='#0004';x.fillRect(-128,-260,96,420);x.restore();x.fillStyle='#ff8f70';x.fillRect(-134,118,268,40);x.restore();
  media.contoh={id:'contoh',nama:'Gambar contoh',jenis:'gambar',lama:60,w:1080,h:1920,gambar:{src:k,w:1080,h:1920},kecil:[{t:0,u:mini(k,1080,1920)}],el:[]};
}
const proyekContoh=()=>rapikan({klip:[{dari:'contoh',mulai:0,sampai:4,zoom:'masuk',kuat:3},{dari:'contoh',mulai:0,sampai:4,zoom:'keluar',kuat:3,besar:125,x:6}],
  teks:[{isi:'Ini *contoh*, belum videomu',di:0,lama:2,gaya:'judul',y:22},{isi:'Subtitle tampil di sini',di:2.2,lama:1.8,gaya:'subtitle',y:80},{isi:'Kata penting *distabilo*',di:4.3,lama:2.4,gaya:'stabilo',y:24}],stiker:[{nama:'sparkles',di:.4,lama:1.6,x:74,y:70,gerak:'goyang'}],bingkai:'garis',efek:{pinggir:25}},media);

/* ---------- tampilan dan putar ---------- */
function bingkai(){const[W,H]=UKURAN[P.layar],s=540/Math.min(W,H);if(kv.width!==W*s||kv.height!==H*s){kv.width=W*s;kv.height=H*s}
  const L=$('layar'),b=$('bingkai'),r=Math.min(L.clientWidth-20,L.clientHeight*W/H);b.style.width=r+'px';b.style.height=r*H/W+'px';b.style.aspectRatio='auto'}
function elemen(i){let run=0;for(let j=1;j<=i;j++){const a=P.klip[j-1],b=P.klip[j];if(!(a.dari===b.dari&&a.cepat===b.cepat&&Math.abs(a.sampai-b.mulai)<.002))run++}return media[P.klip[i].dari].el[run%2]}
const gbr=v=>v&&v.readyState>=2?{src:v,w:v.videoWidth,h:v.videoHeight}:null;
const cari=(v,t)=>{if(v&&Math.abs(v.currentTime-t)>.012&&!v.seeking)v.currentTime=t};
function sumber(t){ // gambar yang dibutuhkan pada detik t
  const k=klipDi(P,t);let g=null,b=null,v=null,bv=null;
  if(k){const q=P.klip[k.i],m=media[q.dari];if(m.gambar)g=m.gambar;else{v=elemen(k.i);g=gbr(v)}}
  const x=brollDi(P,t);if(x>=0){const m=media[P.broll[x].dari];if(m.gambar)b=m.gambar;else{bv=m.el[1]===v?m.el[0]:m.el[1];b=gbr(bv)}}
  let lalu=null,lv=null;if(k&&k.i&&t-k.a<LALU&&!['potong','hitam'].includes(P.klip[k.i].masuk)){const q=P.klip[k.i-1],m=media[q.dari];let lg=m.gambar;if(!lg){lv=elemen(k.i-1);if(lv===v)lv=null;else lg=gbr(lv)}if(lg)lalu={q,g:lg,l:lamaKlip(q)}}
  return{k,x,g,b,v,bv,lalu,lv};
}
function tampil(){
  const s=sumber(cur);if(s.k){s.g=olah(s.g,P.klip[s.k.i],0);if(s.lalu)s.lalu.g=olah(s.lalu.g,s.lalu.q,1)}
  if(!main){if(s.v){const q=P.klip[s.k.i];s.v.pause();cari(s.v,Math.min(q.sampai-.02,q.mulai+(cur-s.k.a)*q.cepat))}if(s.lv){const q=P.klip[s.k.i-1];s.lv.pause();cari(s.lv,q.sampai-.03)}if(s.bv){const q=P.broll[s.x];s.bv.pause();cari(s.bv,q.mulai+cur-q.di)}}
  if((!s.v||s.g)&&(!s.bv||s.b)){let orang=null;if(s.g&&butuhOrang(P,cur)){if(segmenJadi)orang=cungkil(s.g,cur,960);else siapkanOrang().then(()=>{if(!main)tampil()},e=>kabar(e.message,6000))}gambar(c,kv.width,kv.height,P,cur,s.g,s.b,{lalu:s.lalu,orang})}$('jam').textContent=`${jam(cur)} / ${jam(total())}`;
}
const gulirKe=()=>{const x=cur*pps;if(Math.abs(gulir.scrollLeft-x)>.8)gulir.scrollLeft=x};
function pindah(t){cur=Math.max(0,Math.min(total(),t));gulirKe();tampil()}
gulir.addEventListener('scroll',()=>{if(main)return;const t=Math.min(total(),gulir.scrollLeft/pps);if(Math.abs(t-cur)*pps>1.2){cur=t;tampil()}},{passive:true});
gulir.addEventListener('pointerdown',()=>{if(main)berhenti()});
let bunyiLalu=0,raf=0,jamLalu=0,aktif=-1;
function putar(){if(!P.klip.length)return;if(cur>=total()-.05)cur=0;main=true;aktif=-1;bunyiLalu=cur;jamLalu=performance.now();$('putar').textContent='Berhenti';
  if(P.lagu){const m=media[P.lagu.dari],v=m.el[0];v.loop=true;v.volume=P.lagu.suara/100;v.currentTime=(P.lagu.mulai+cur)%m.lama;v.play().catch(()=>{})}raf=requestAnimationFrame(detak)}
let ctxS=null,sfxN=[];
function bunyi(nama,keras){try{ctxS??=new AudioContext();ctxS.resume();const d=ambilSfx(nama),b=ctxS.createBuffer(1,d.length,48000),s=ctxS.createBufferSource(),v=ctxS.createGain();b.copyToChannel(d,0);s.buffer=b;v.gain.value=keras/100;s.connect(v).connect(ctxS.destination);s.start();sfxN.push(s);if(sfxN.length>12)sfxN.shift()}catch{}}
function berhenti(){main=false;for(const x of sfxN)try{x.stop()}catch{}sfxN=[];cancelAnimationFrame(raf);for(const m of Object.values(media))for(const v of m.el)v.pause();$('putar').textContent='Putar';tampil()}
function detak(now){
  if(!main)return;const d=Math.min(.1,(now-jamLalu)/1000);jamLalu=now;for(const f of P.sfx)if(f.di>=bunyiLalu&&f.di<cur)bunyi(f.nama,f.suara);bunyiLalu=cur;const k=klipDi(P,cur);
  if(!k)cur+=d;
  else{const q=P.klip[k.i],m=media[q.dari];
    if(m.gambar){cur+=d;if(aktif!==k.i){aktif=k.i;siap(k.i+1)}}
    else{const v=elemen(k.i),mau=q.mulai+(cur-k.a)*q.cepat;
      if(aktif!==k.i){const lain=aktif>=0&&media[P.klip[aktif].dari].gambar?null:aktif>=0?elemen(aktif):null;if(lain&&lain!==v)lain.pause();aktif=k.i;v.playbackRate=q.cepat;v.volume=q.suara/100;v.muted=!q.suara;if(Math.abs(v.currentTime-mau)>.06)v.currentTime=mau;v.play().catch(()=>{});siap(k.i+1)}
      else if(v.ended)cur=k.a+k.l+.001;
      else if(!v.seeking&&v.readyState>=2){const t=k.a+(v.currentTime-q.mulai)/q.cepat;if(t>=k.a-.1)cur=Math.max(k.a,t)}}}
  const x=brollDi(P,cur),dekat=P.broll.findIndex(b=>b.di>cur&&b.di-cur<1);
  P.broll.forEach((b,i)=>{const s=sumber(b.di).bv;if(!s)return;if(i===x){const t=b.mulai+cur-b.di;if(Math.abs(s.currentTime-t)>.25&&!s.seeking)s.currentTime=t;s.muted=true;if(s.paused)s.play().catch(()=>{})}else if(i===dekat&&s.paused)cari(s,b.mulai);else if(x<0&&!s.paused&&dekat<0&&s!==sumber(cur).v)s.pause()});
  if(cur>=total()){cur=total();berhenti();gulirKe();return}
  tampil();gulirKe();raf=requestAnimationFrame(detak);
}
function siap(i){const q=P.klip[i];if(!q||media[q.dari].gambar)return;const v=elemen(i);if(v!==elemen2(i-1)){v.pause();cari(v,q.mulai)}}
const elemen2=i=>media[P.klip[i].dari].gambar?null:elemen(i);
$('putar').onclick=()=>main?berhenti():putar();
document.addEventListener('visibilitychange',()=>{if(document.hidden&&main)berhenti()});
$('bts').onclick=e=>{const h=$('batas').hidden=!$('batas').hidden;e.currentTarget.setAttribute('aria-pressed',!h);if(!h)kabar('Bagian merah tertutup tombol dan tulisan TikTok')};
$('kecil').onclick=()=>{pps=Math.max(6,pps/1.5);garis()};$('besar').onclick=()=>{pps=Math.min(240,pps*1.5);garis()};

/* ---------- garis waktu ---------- */
function garis(){
  const w=gulir.clientWidth||360,pad=w/2,T=total(),h=[],X=t=>(pad+t*pps).toFixed(1),on=(j,i)=>pilihan?.j===j&&pilihan.i===i?' on':'';
  let y=73;const lajur=(ada)=>{const r=y;if(ada)y+=25;return r},yf=lajur(P.efekj.length),yb=lajur(P.broll.length),yt=lajur(P.teks.some(t=>t.gaya!=='subtitle')),yu=lajur(P.teks.some(t=>t.gaya==='subtitle')),ys=lajur(P.stiker.length+P.sfx.length),ym=lajur(!!P.lagu);const tinggi=Math.max(100,y+4)+'px';if($('garis').style.height!==tinggi)$('garis').style.height=tinggi;
  const jarak=[.5,1,2,5,10,30,60,120].find(s=>s*pps>=56)||300;for(let s=0;s<=T;s+=jarak)h.push(`<span class="s" style="left:${X(s)}px">${s%1?s.toFixed(1):s}</span>`);
  let a=0;P.klip.forEach((k,i)=>{const l=lamaKlip(k),m=media[k.dari];let g='';
    if(!m.gambar)for(const f of m.kecil){const x=(f.t-k.mulai)/k.cepat*pps,b=m.jarak/k.cepat*pps;if(x+b>0&&x<l*pps)g+=`<img alt="" src="${f.u}" style="left:${x.toFixed(1)}px;width:${(b+1).toFixed(1)}px">`}
    h.push(`<button class="k${on('klip',i)}" data-j="klip" data-i="${i}" aria-label="Klip ${i+1}, ${l.toFixed(1)} detik" style="left:${X(a)}px;width:${(l*pps).toFixed(1)}px${m.gambar?`;background:url(${m.kecil[0].u}) 0 0/auto 100%`:''}">${g}<span>${l.toFixed(1)}s</span></button>`);a+=l});
  P.broll.forEach((b,i)=>h.push(`<button class="b${on('broll',i)}" data-j="broll" data-i="${i}" style="top:${yb}px;left:${X(b.di)}px;width:${(b.lama*pps).toFixed(1)}px">B-roll</button>`));
  P.teks.forEach((t,i)=>h.push(`<button class="${t.gaya==='subtitle'?'u':'t'}${on('teks',i)}" data-j="teks" data-i="${i}" style="top:${t.gaya==='subtitle'?yu:yt}px;left:${X(t.di)}px;width:${Math.max(10,t.lama*pps-1).toFixed(1)}px">${esc(t.isi.replace(/\*/g,''))}</button>`));
  P.efekj.forEach((x,i)=>h.push(`<button class="f${on('efekj',i)}" data-j="efekj" data-i="${i}" style="top:${yf}px;left:${X(x.di)}px;width:${Math.max(24,x.lama*pps-1).toFixed(1)}px">${EFEKJ[x.nama].n}</button>`));
  P.stiker.forEach((x,i)=>h.push(`<button class="i${on('stiker',i)}" data-j="stiker" data-i="${i}" aria-label="Stiker" style="top:${ys}px;left:${X(x.di)}px;width:${Math.max(24,x.lama*pps-1).toFixed(1)}px"><img alt="" src="${stikerUrl[x.nama]}"></button>`));
  P.sfx.forEach((x,i)=>h.push(`<button class="e${on('sfx',i)}" data-j="sfx" data-i="${i}" style="top:${ys}px;left:${X(x.di)}px;width:46px">${NAMASFX[x.nama]}</button>`));
  if(mataBuruk&&mataKunci===kunciMata())for(const[a,b]of mataBuruk)h.push(`<i class="r" style="left:${X(a)}px;width:${Math.max(4,(b-a)*pps).toFixed(1)}px"></i>`);
  if(P.lagu)h.push(`<button class="m${on('lagu',0)}" data-j="lagu" data-i="0" style="top:${ym}px;left:${X(0)}px;width:${(T*pps).toFixed(1)}px">${esc(media[P.lagu.dari].nama)}</button>`);
  if(P.lagu?.irama){const{awal,jarak}=P.lagu.irama,n=Math.ceil((P.lagu.mulai-awal)/jarak);for(let i=Math.max(0,n),t;(t=awal+i*jarak-P.lagu.mulai)<T;i++)h.push(`<i class="ir" style="top:${ym-2}px;left:${X(t)}px"></i>`)}
  isi.style.width=(T*pps+w)+'px';isi.innerHTML=h.join('');gulirKe();
}
const pas=t=>{const r=P.lagu?.irama;if(!r)return t;const x=Math.round((t+P.lagu.mulai-r.awal)/r.jarak)*r.jarak+r.awal-P.lagu.mulai;return x>=0&&Math.abs(x-t)<=.13?x:t};
isi.onclick=e=>{const b=e.target.closest('button');if(b)buka1(b.dataset.j,+b.dataset.i)};

/* ---------- lembar pengaturan ---------- */
function buka1(j,i){berhenti();pilihan={j,i};const x=j==='lagu'?null:j==='sfx'?{di:P.sfx[i].di,lama:.3}:j==='klip'?{di:P.klip.slice(0,i).reduce((a,k)=>a+lamaKlip(k),0),lama:lamaKlip(P.klip[i])}:P[j][i];
  if(x&&(cur<x.di||cur>=x.di+x.lama))cur=x.di+Math.min(.2,x.lama/2);garis();gulirKe();tampil();lihat(j)}
function lihat(nama){buka_=nama;lembar.hidden=false;$('alat').hidden=true;$('garis').hidden=['kode','claude','jadi','baru','stiker1','perbaiki','efek1'].includes(nama);lembar.innerHTML=isiLembar[nama]();lembar.scrollTop=0;contohKecil();bingkai();garis()}
function tutupLembar(){if(lembar.hidden)return;lembar.hidden=true;lembar.innerHTML='';$('alat').hidden=false;$('garis').hidden=false;buka_=null;pilihan=null;bingkai();garis();tampil()}
const kepala=s=>`<header><h2>${s}</h2><button data-a="tutup">Selesai</button></header>`;
const geser=(n,k,v,a,b,s=1,u='')=>`<label><span>${n}</span><input type="range" id="g-${k}" data-g="${k}" min="${a}" max="${b}" step="${s}" value="${v}"><output>${+(+v).toFixed(2)}${u}</output></label>`;
const opsi=(k,v,d)=>`<div class="baris" role="group">${d.map(([x,n])=>`<button data-o="${k}" data-v="${x}" aria-pressed="${String(x)===String(v)}">${n}</button>`).join('')}</div>`;
const tombol=d=>`<div class="baris">${d.map(([a,n])=>`<button data-a="${a}">${n}</button>`).join('')}</div>`;
const terbuka=new Set(['Zoom dan posisi']),lipat=(n,x)=>`<details data-l="${n}"${terbuka.has(n)?' open':''}><summary>${n}</summary>${x}</details>`;
const warnai=(k,v)=>`<div class="baris" role="group">${WARNA.map(w=>`<button class="w" data-o="${k}" data-v="${w}" aria-pressed="${w===v}" aria-label="${w||'Warna asli'}" style="${w?`background:${w}!important`:''}">${w?'':'Asli'}</button>`).join('')}</div>`;
const kini=()=>pilihan&&(pilihan.j==='lagu'?P.lagu:P[pilihan.j][pilihan.i]);
const isiLembar={
  klip:()=>{const k=kini(),m=media[k.dari],q=k.pangkas||{};return kepala('Klip '+(pilihan.i+1))+tombol([['potong','Potong di sini'],['kiri','Buang kiri'],['kanan','Buang kanan'],['gandakan','Duplikat'],['hapus','Hapus'],['maju1','Geser ke depan'],['mundur1','Geser ke belakang']])+
    lipat('Zoom dan posisi',opsi('zoom',k.zoom,[['tidak','Tanpa zoom'],['masuk','Zoom masuk'],['keluar','Zoom keluar']])+(k.zoom!=='tidak'?geser('Zoom','kuat',k.kuat,.5,8,.5,'%'):'')+
      tombol([['wajah','Wajah ke tengah']])+opsi('muat',k.muat,[['penuh','Penuhi layar'],['utuh','Gambar utuh']])+geser('Ukuran','besar',k.besar,50,300)+geser('Kiri kanan','x',k.x,-60,60)+geser('Atas bawah','y',k.y,-60,60)+
      opsi('akhir',k.akhir?'ya':'tidak',[['tidak','Diam di posisi ini'],['ya','Bergerak ke posisi 2']])+(k.akhir?geser('Ukuran 2','a.besar',k.akhir.besar,50,300)+geser('Kiri kanan 2','a.x',k.akhir.x,-60,60)+geser('Atas bawah 2','a.y',k.akhir.y,-60,60):''))+
    lipat('Masuk ke klip ini',opsi('masuk',k.masuk,[['potong','Langsung'],['pudar','Memudar'],['geser','Geser'],['zoom','Zoom'],['hitam','Lewat hitam']]))+
    lipat('Latar belakang',opsi('latar1',k.latar,[['asli','Asli'],['buram','Buram'],['gelap','Gelap'],['putih','Putih']]))+
    lipat('Kecepatan dan suara',geser('Kecepatan','cepat',k.cepat,.5,2,.05,'x')+(m.suara?geser('Suara','suara',k.suara,0,100):''))+
    lipat('Cermin, putar, pangkas',opsi('balik',k.balik,[['false','Biasa'],['true','Cermin']])+opsi('putar',k.putar,[[0,'Tegak'],[90,'90°'],[180,'180°'],[270,'270°']])+geser('Pangkas kiri','c.kiri',q.kiri||0,0,45,1,'%')+geser('Pangkas kanan','c.kanan',q.kanan||0,0,45,1,'%')+geser('Pangkas atas','c.atas',q.atas||0,0,45,1,'%')+geser('Pangkas bawah','c.bawah',q.bawah||0,0,45,1,'%'))+
    lipat('Bekukan, mundur, ganti',tombol([['beku','Bekukan gambar ini'],['mundurkan','Putar mundur'],['ganti','Ganti video']]))},
  broll:()=>{const b=kini(),m=media[b.dari];return kepala('Video tambahan')+tombol([['sini','Mulai di sini'],['habis','Sampai sini'],['hapus','Hapus']])+opsi('gaya',b.gaya,[['penuh','Layar penuh'],['atasbawah','Atas bawah'],['kartu','Kartu di atas'],['bebas','Bebas']])+(b.gaya==='bebas'?geser('Kiri kanan','x',b.x,0,100)+geser('Atas bawah','y',b.y,0,100)+geser('Ukuran','besar',b.besar,20,220):'')+(b.gaya!=='atasbawah'?geser('Tembus','bening',b.bening,5,100,1,'%'):'')+
    geser('Lama','lama',b.lama,.4,Math.min(12,m.lama),.1,'s')+(m.jenis==='video'?geser('Mulai dari','mulai',b.mulai,0,Math.max(0,m.lama-.5),.1,'s'):'')},
  teks:()=>{const t=kini();return kepala('Teks')+`<textarea id="isiTeks" aria-label="Isi teks">${esc(t.isi)}</textarea><p class="dim">Apit kata dengan tanda *bintang* supaya berwarna.</p>`+
    tombol([['sini','Mulai di sini'],['habis','Sampai sini'],['hapus','Hapus']])+
    lipat('Template',`<div class="kisi lebar">${Object.keys(TEMPLATE).map(n=>`<button data-a="template" data-n="${n}"><canvas data-c="t:${n}" width="216" height="120"></canvas><span>${n}</span></button>`).join('')}</div>`)+
    lipat('Huruf',opsi('huruf',t.huruf,Object.entries(HURUF).map(([k,h])=>[k,`<span style="font:${h[1]} 18px '${h[2]}'">${h[0]}</span>`])))+
    lipat('Gaya dan warna',opsi('gaya',t.gaya,[['subtitle','Subtitle'],['judul','Judul putih'],['besar','Kuning besar'],['stabilo','Stabilo'],['polos','Polos'],['neon','Neon'],['gelembung','Gelembung'],['label','Label merah'],['kutip','Kutipan'],['timbul','Timbul']])+'<p class="dim">Warna tulisan</p>'+warnai('warna',t.warna)+'<p class="dim">Warna kata penting</p>'+warnai('sorot',t.sorot))+
    lipat('Gerak',opsi('gerak',t.gerak,[['biasa','Diam'],['menyala','Kata menyala'],['perkata','Muncul per kata'],['loncat','Loncat halus'],['ketik','Diketik'],['geser','Geser masuk'],['mendarat','Mendarat'],['goyang','Goyang']])+opsi('belakang',t.belakang,[['false','Di depan orang'],['true','Di belakang orang']]))+
    geser('Lama','lama',t.lama,.3,Math.max(8,t.lama),.1,'s')+geser('Atas bawah','y',t.y,5,95)+geser('Ukuran','besar',t.besar,50,200)},
  lagu:()=>{const l=kini();if(!l)return kepala('Lagu')+'<p>Pilih lagu dari HP. Boleh juga video, nanti diambil suaranya saja.</p>'+tombol([['pilihlagu','Pilih lagu']]);return kepala('Lagu')+`<p>${esc(media[l.dari].nama)}</p>`+geser('Suara','suara',l.suara,0,100)+geser('Mulai dari','mulai',l.mulai,0,Math.max(1,media[l.dari].lama-1),.5,'s')+(l.irama?'<p class="dim">Garis kuning itu ketukan lagunya. Potongan dan teks baru menempel ke ketukan terdekat.</p>':'')+tombol([['irama',l.irama?'Hapus tanda irama':'Cari irama'],['pilihlagu','Ganti lagu'],['hapus','Hapus']])},
  stiker1:()=>kepala('Stiker')+`<div class="kisi">${Object.keys(stikerUrl).map(n=>`<button data-a="tempel" data-n="${n}" aria-label="${n.replace(/-/g,' ')}"><img alt="" src="${stikerUrl[n]}"></button>`).join('')}</div>`,
  stiker:()=>{const x=kini();return kepala('Stiker')+tombol([['sini','Mulai di sini'],['habis','Sampai sini'],['hapus','Hapus']])+opsi('gerak',x.gerak,[['muncul','Muncul'],['goyang','Goyang'],['denyut','Berdenyut'],['diam','Diam']])+geser('Lama','lama',x.lama,.3,Math.max(8,x.lama),.1,'s')+geser('Kiri kanan','x',x.x,5,95)+geser('Atas bawah','y',x.y,5,95)+geser('Ukuran','besar',x.besar,30,350)},
  sfx1:()=>kepala('Suara efek')+`<p class="dim">Ketuk untuk memasang di garis putih.</p><div class="baris">${Object.entries(NAMASFX).map(([k,n])=>`<button data-a="efeksuara" data-n="${k}">${n}</button>`).join('')}</div>`,
  sfx:()=>{const x=kini();return kepala('Suara efek '+NAMASFX[x.nama])+tombol([['dengar1','Dengar'],['sini','Pasang di sini'],['hapus','Hapus']])+geser('Suara','suara',x.suara,0,100)},
  efek1:()=>kepala('Efek')+`<p class="dim">Ketuk untuk memasang di garis putih.</p><div class="kisi foto">${Object.entries(EFEKJ).map(([k,x])=>`<button data-a="pasangefek" data-n="${k}"><canvas data-c="e:${k}" width="108" height="144"></canvas><span>${x.n}</span></button>`).join('')}</div>`,
  efekj:()=>{const x=kini();return kepala('Efek '+EFEKJ[x.nama].n)+tombol([['coba','Putar di sini'],['sini','Mulai di sini'],['habis','Sampai sini'],['hapus','Hapus']])+geser('Lama','lama',x.lama,.2,Math.max(8,x.lama),.1,'s')+geser('Kuat','kuat',x.kuat,10,100)},
  filter:()=>kepala('Filter')+`<div class="kisi foto">${Object.keys(TEMA).map(n=>`<button data-a="tema" data-n="${n}"><canvas data-c="f:${n}" width="108" height="144"></canvas><span>${n}</span></button>`).join('')}</div>`+geser('Terang','w.terang',P.warna.terang,60,140)+geser('Kontras','w.kontras',P.warna.kontras,60,140)+geser('Warna','w.warna',P.warna.warna,0,180)+geser('Dingin hangat','e.hangat',P.efek.hangat,-100,100)+geser('Cahaya','e.cahaya',P.efek.cahaya,0,100)+geser('Pinggir gelap','e.pinggir',P.efek.pinggir,0,100)+geser('Bintik film','e.bintik',P.efek.bintik,0,100),
  suara:()=>kepala('Suara')+'<p class="dim">Dipakai waktu video disimpan. Nada suara orangnya tidak diubah.</p><h3>Volume bicara</h3>'+opsi('rata',P.suara.rata,[['true','Pas untuk TikTok'],['false','Biarkan asli']])+'<h3>Bising di belakang</h3>'+opsi('bising',P.suara.bising,[['false','Biarkan'],['true','Kurangi']]),
  sampul:()=>kepala('Sampul')+'<p>Geser ke gambar yang matanya terbuka, lalu simpan sebagai foto.</p><div class="baris"><button class="go" data-a="simpansampul">Simpan sampul</button></div>',
  perbaiki:()=>kepala('Perbaiki subtitle')+'<p class="dim">Baca satu-satu. Nama, kata gaul, dan kata Inggris sering salah dengar.</p>'+P.teks.map((t,i)=>t.gaya==='subtitle'?`<div class="sub"><button data-a="kesub" data-n="${i}">${jam(t.di)}</button><input type="text" id="sub-${i}" data-sub="${i}" aria-label="Subtitle detik ${jam(t.di)}" value="${esc(t.isi)}"></div>`:'').join(''),
  mata:()=>kepala('Cek mata')+(mataBuruk&&mataKunci===kunciMata()?mataBuruk.length?`<p>${mataBuruk.length} tempat matanya tertutup atau menunduk:</p>`+mataBuruk.map(([a,b],i)=>`<div class="baris"><button data-a="kemata" data-n="${i}">Lihat ${jam(a)} sampai ${jam(b)}</button><button data-a="tutupmata" data-n="${i}">Tutup b-roll</button></div>`).join(''):'<p>Tidak ada mata tertutup lebih dari 0,3 detik.</p>':'<p>Aku lihat video dari awal sampai habis, lalu tandai bagian yang matanya tertutup.</p>')+`<div class="baris"><button class="go" data-a="cekmata">${mataBuruk?'Cek lagi':'Mulai cek'}</button></div>`,
  layar:()=>kepala('Layar dan bingkai')+opsi('layar',P.layar,[['9:16','9:16 TikTok'],['1:1','Kotak'],['16:9','Melebar']])+opsi('latar',P.latar,[['buram','Pinggir buram'],['hitam','Pinggir hitam']])+'<h3>Bingkai</h3>'+opsi('bingkai',P.bingkai,[['tidak','Tanpa'],['garis','Garis'],['bulat','Sudut bulat'],['kartu','Kartu'],['film','Bioskop']])+geser('Tutup hitam','tutup',P.tutup,0,2,.1,'s'),
  subtitle:()=>kepala('Subtitle')+`<div class="baris"><button class="go" data-a="dengar" style="flex:1">Dengar otomatis</button></div><progress id="dp" max="1" value="0" hidden></progress><p class="dim" id="dk">HP mendengarkan sendiri. Pertama kali mengunduh sekitar 95 MB, jadi pakai Wi-Fi.</p>`+(P.teks.some(t=>t.gaya==='subtitle')?tombol([['l:perbaiki','Perbaiki kata']]):'')+`<h3>Atau tulis sendiri</h3><textarea id="ucapan" data-ingat="ucapan" aria-label="Ucapan di video" placeholder="Tulis atau tempel ucapan di video">${esc(ingat('ucapan')||'')}</textarea><div class="baris"><button data-a="sebar">Pasang tulisanku</button><button data-a="ketuk">Pasang sambil diketuk</button></div>`+(P.teks.some(t=>t.gaya==='subtitle')?tombol([['awal','Semua lebih awal'],['akhir','Semua lebih lambat'],['hapussub','Hapus semua subtitle']]):''),
  ketuk:()=>kepala('Ketuk tiap baris')+`<button class="go" data-a="tap" id="tap" style="width:100%;min-height:92px;font-size:19px;background:var(--c)"></button>`,
  jeda:()=>kepala('Buang jeda')+'<p>Bagian yang diam dibuang. Awal dan akhir kata tetap diberi ruang.</p>'+tombol([['jeda.8','Jeda panjang saja'],['jeda.45','Rapat'],['jeda.28','Rapat sekali']]),
  periksa:()=>{const d=periksa();return kepala('Periksa')+(d.length?`<ul>${d.map(x=>`<li>${esc(x)}</li>`).join('')}</ul><p class="dim">Isi ucapan dan ejaan subtitle tetap harus kamu baca sendiri.</p>`:'<p>Semua ukuran aman. Isi ucapan dan ejaan subtitle tetap harus kamu baca sendiri.</p>')},
  kode:()=>kepala('Kode')+`<p class="dim">Seluruh editan ini dalam bentuk kode. Ubah, atau tempel kode dari Claude, lalu jalankan.</p><textarea id="kode" spellcheck="false" autocapitalize="off" aria-label="Kode editan">${esc(kodeRapi())}</textarea><div class="baris"><button class="go" data-a="jalan">Jalankan kode</button><button data-a="salin">Salin</button></div><p class="dim">Berkas: ${Object.values(media).map(m=>esc(`${m.id} = ${m.nama}`)).join(', ')}</p>`,
  claude:()=>kepala('Suruh Claude')+`<textarea id="suruhan" data-ingat="suruhan" aria-label="Perintah" placeholder="Contoh: kasih zoom halus di semua klip, hook 2 detik tulisannya FOKUS SATU DULU">${esc(ingat('suruhan')||'')}</textarea><div class="baris"><button class="go" data-a="suruh" id="suruh">Kerjakan</button></div><p class="dim">Claude mengubah susunan editan, tapi tidak bisa melihat gambar atau mendengar suaranya. Memakai jatah Claude kamu.</p>`,
  baru:()=>kepala('Mulai baru')+'<p>Editan ini dihapus dari halaman. Video asli di HP tetap ada.</p><div class="baris"><button class="go" data-a="hapussemua">Hapus dan mulai baru</button></div>',
  jadi:()=>{const d=periksa();return kepala('Simpan video')+(d.length?`<ul>${d.slice(0,4).map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'')+`<div id="proses"><p>${UKURAN[P.layar].join(' x ')}, ${jam(total())}. Jangan pindah aplikasi selama dibuat.</p><div class="baris"><button class="go" data-a="buat30">Buat 30 fps</button><button data-a="buat60">Buat 60 fps, lebih halus</button></div></div><div id="hasil"></div>`}
};
lembar.addEventListener('input',e=>{const t=e.target,g=t.dataset.g;if(t.dataset.ingat)return void ingat(t.dataset.ingat,t.value);
  if(t.id==='isiTeks')return ubah(p=>{if(t.value.trim())p.teks[pilihan.i].isi=t.value},{gabung:'isi'+pilihan.i});
  if(t.dataset.sub)return ubah(p=>{const x=p.teks[+t.dataset.sub];if(t.value.trim())x.isi=t.value},{gabung:'sub'+t.dataset.sub});
  if(!g)return;const v=+t.value;t.nextElementSibling.textContent=t.nextElementSibling.textContent.replace(/^[-\d.]+/,v);if(main)berhenti();
  ubah(p=>{if(g==='tutup')p.tutup=v;else if(g.startsWith('w.'))p.warna[g.slice(2)]=v;else if(g.startsWith('e.'))p.efek[g.slice(2)]=v;else if(g.startsWith('c.')){const x=p.klip[pilihan.i];x.pangkas={...x.pangkas,[g.slice(2)]:v}}else if(g.startsWith('a.'))p.klip[pilihan.i].akhir[g.slice(2)]=v;else if(pilihan.j==='lagu')p.lagu[g]=v;else{const x=p[pilihan.j][pilihan.i];
    if(g==='cepat'){const a=p.klip.slice(0,pilihan.i).reduce((s,k)=>s+lamaKlip(k),0),l=lamaKlip(x);x.cepat=v;geserSetelah(p,a+l,lamaKlip(x)-l)}else x[g]=v}},{gabung:buka_+g+(pilihan?.i??'')})});
lembar.addEventListener('toggle',e=>{const d=e.target;if(!d.dataset?.l)return;d.open?terbuka.add(d.dataset.l):terbuka.delete(d.dataset.l);if(d.open&&/Template|Huruf/.test(d.dataset.l))Promise.all(Object.keys(HURUF).map(n=>document.fonts.load(hurufnya(n,40)).catch(()=>{}))).then(contohKecil)},true);
lembar.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.dataset.o){const k=b.dataset.o,v=b.dataset.v;ubah(p=>{if(k==='layar'||k==='latar'||k==='bingkai')p[k]=v;else if(k==='rata'||k==='bising')p.suara[k]=v==='true';else{const x=p[pilihan.j][pilihan.i];if(k==='latar1')x.latar=v;else if(k==='akhir')x.akhir=v==='ya'?{besar:Math.min(300,x.besar+12),x:x.x,y:x.y}:null;else x[k]=v==='true'?true:v==='false'?false:v}});if(k==='huruf'||k==='gaya')siapkanHuruf(P).then(tampil);if(k==='latar1'&&v!=='asli'||k==='belakang'&&v==='true')if(!segmenJadi){kabar('Menyiapkan pemotong latar',0);siapkanOrang().then(()=>{kabar('');tampil()},e=>kabar(e.message,6000))}const s=lembar.scrollTop;lihat(buka_);lembar.scrollTop=s;return}
  if(b.dataset.a)aksi(b.dataset.a,b)});

/* ---------- alat ---------- */
const NAMASFX={desir:'Desir',pop:'Pop',klik:'Klik',ding:'Ding',dentum:'Dentum',naik:'Naik',ketik:'Ketik',kamera:'Kamera'},stikerUrl={};
const kunciMata=()=>JSON.stringify([P.klip.map(k=>[k.dari,k.mulai,k.sampai,k.cepat]),P.broll.map(b=>[b.dari,b.di,b.lama,b.gaya])]);
async function muatStiker(){try{const d=self.STIKERDATA||await(await fetch('stiker.json')).json();await Promise.all(d.map(async([n,b])=>{const u='data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" width="384" height="384" viewBox="0 0 32 32">${b}</svg>`),i=new Image();i.src=u;await i.decode();const k=document.createElement('canvas');k.width=k.height=384;k.getContext('2d').drawImage(i,0,0,384,384);STIKER[n]=k;stikerUrl[n]=u}))}catch{}}
function contohKecil(lagi=0){const k=[...lembar.querySelectorAll('canvas[data-c]')];if(!k.length)return;const s=sumber(cur),g=s.k&&olah(s.g,P.klip[s.k.i],2);let kurang=false;
  for(const x of k){const[j,n]=x.dataset.c.split(':'),q=x.getContext('2d',{alpha:false});if(j==='t'){q.setTransform(.2,0,0,.2,0,0);q.fillStyle='#17101d';q.fillRect(0,0,1080,600);const[isi,o]=TEMPLATE[n];tulis(q,1080,600,{...rapikan({teks:[{isi,di:0,lama:99,...o,y:50}]},{}).teks[0],besar:(o.besar||100)*3.6*Math.min(1,62/GAYA[o.gaya]),di:0},50);continue}
    if(!g){kurang=true;continue}const w=x.width,h=x.height,E=EFEKJ[n],p={...P,bingkai:'tidak',teks:[],stiker:[],broll:[],klip:P.klip.map(z=>({...z,masuk:'potong',latar:'asli'})),efekj:j==='e'?[{nama:n,di:cur-E.c,lama:E.l,kuat:60}]:[],...(j==='f'?rapikan({efek:TEMA[n][0],warna:TEMA[n][1]},{}):{})};if(j==='f'){p.klip=P.klip;p.layar=P.layar;p.klip=P.klip.map(z=>({...z,masuk:'potong',latar:'asli'}))}gambar(q,w,h,p,Math.min(cur,panjangKlip(P)-.01),g,null)}
  if(kurang&&lagi<12)setTimeout(()=>contohKecil(lagi+1),250)}
const ALAT=[['tambah','Tambah'],['potong','Potong'],['l:jeda','Buang jeda'],['l:subtitle','Subtitle'],['teks','Teks'],['broll','Video tambahan'],['l:efek1','Efek'],['l:filter','Filter'],['l:stiker1','Stiker'],['l:sfx1','Suara efek'],['l:lagu','Lagu'],['l:suara','Suara'],['l:mata','Cek mata'],['l:claude','Suruh Claude'],['l:kode','Kode'],['l:layar','Layar'],['l:sampul','Sampul'],['l:periksa','Periksa'],['l:baru','Mulai baru']];
$('alat').innerHTML=ALAT.map(([a,n])=>`<button data-a="${a}">${n}</button>`).join('');
$('alat').onclick=e=>{const b=e.target.closest('button');if(b)aksi(b.dataset.a,b)};$('contoh').onclick=()=>aksi('tambah');
$('mundur').onclick=()=>langkah(mundur,maju);$('maju').onclick=()=>langkah(maju,mundur);
$('simpan').onclick=()=>{berhenti();if(P.klip.some(k=>k.dari==='contoh'))return kabar('Pilih videomu dulu, ini masih contoh');lihat('jadi')};
let sedang=null;
async function aksi(a,b){
  const n=b?.dataset?.n;if(a!=='tap'&&a!=='tutup')berhenti();
  const k=klipDi(P,Math.min(cur,panjangKlip(P)-.001)),t=pilihan;
  if(a.startsWith('l:')){if(a==='l:lagu')pilihan={j:'lagu',i:0};else pilihan=null;return lihat(a.slice(2))}
  if(a.startsWith('jeda'))return buangJeda(+a.slice(4),b);
  if(a.startsWith('buat'))return buat(+a.slice(4));
  switch(a){
    case'tempel':{const di=Math.min(pas(cur),Math.max(0,panjangKlip(P)-.5));ubah(p=>p.stiker.push({nama:n,di}));return buka1('stiker',P.stiker.findIndex(x=>x.nama===n&&Math.abs(x.di-di)<.002))}
    case'efeksuara':{const di=pas(cur);ubah(p=>p.sfx.push({nama:n,di}));bunyi(n,30);return kabar(`${NAMASFX[n]} dipasang di ${jam(di)}`)}
    case'dengar1':return bunyi(kini().nama,kini().suara);
    case'tema':ubah(p=>{p.efek=TEMA[n][0];p.warna=TEMA[n][1]});return lihat('filter');
    case'kesub':return pindah(P.teks[+n].di+.05);
    case'kemata':return pindah(mataBuruk[+n][0]+.1);
    case'tutupmata':{const[x,y]=mataBuruk[+n];tutupMata=[Math.max(0,x-.35),Math.max(1.4,y-x+.7)];return $('fBroll').click()}
    case'cekmata':return jalanMata(b);
    case'dengar':return dengarOtomatis(b);
    case'pasangefek':{const di=Math.min(pas(cur),Math.max(0,panjangKlip(P)-.3));ubah(p=>p.efekj.push({nama:n,di}));buka1('efekj',P.efekj.findIndex(x=>x.nama===n&&Math.abs(x.di-di)<.002));pindah(di);putar();const d=di+EFEKJ[n].l+.3,tunggu=()=>main&&(cur>=d?(berhenti(),pindah(di)):requestAnimationFrame(tunggu));return tunggu()}
    case'coba':{const x=kini();pindah(x.di);putar();const tunggu=()=>main&&(cur>=x.di+x.lama+.2?(berhenti(),pindah(x.di)):requestAnimationFrame(tunggu));return tunggu()}
    case'template':{const o=TEMPLATE[n][1];ubah(p=>Object.assign(p.teks[t.i],{besar:100,warna:'',sorot:''},o,{waktu:undefined}));siapkanHuruf(P).then(tampil);const s=lembar.scrollTop;lihat('teks');lembar.scrollTop=s;return}
    case'gandakan':ubah(p=>{const x=p.klip[t.i],A=p.klip.slice(0,t.i+1).reduce((s,y)=>s+lamaKlip(y),0);geserSetelah(p,A,lamaKlip(x));p.klip.splice(t.i+1,0,{...x,masuk:'potong'})});return buka1('klip',t.i+1);
    case'ganti':return $('fGanti').click();
    case'irama':{if(P.lagu.irama){ubah(p=>delete p.lagu.irama);return lihat('lagu')}b.disabled=true;b.textContent='Mendengarkan';const r=await cariIrama(media[P.lagu.dari]).catch(()=>null);if(!r){kabar('Ketukan lagunya tidak jelas',5000);return lihat('lagu')}ubah(p=>p.lagu.irama={awal:r.awal,jarak:r.jarak});kabar(`Ketemu, ${Math.round(r.bpm)} ketukan per menit`);return lihat('lagu')}
    case'wajah':{b.disabled=true;b.textContent='Mencari wajah';try{const x=await pasWajah(P,media,t.i);if(x===null)kabar('Wajahnya tidak ketemu di klip ini');else ubah(p=>{p.klip[t.i].x=x;p.klip[t.i].muat='penuh'})}catch(e){kabar(e.message,6000)}return buka_==='klip'&&lihat('klip')}
    case'beku':{const A=P.klip.slice(0,t.i).reduce((s,x)=>s+lamaKlip(x),0),q=P.klip[t.i],m=media[q.dari],s=jepit(cur,A,A+lamaKlip(q)-.02,A);if(m.gambar)return kabar('Klip ini memang gambar diam');b.disabled=true;const ts=q.mulai+(s-A)*q.cepat;try{const f=await bekukan(m,ts),y=await masukkan(f,'g');ubah(p=>{geserSetelah(p,s,1.5);const h=[];if(ts-q.mulai>.1)h.push(iris(q,q.mulai,ts));const pos=iris(q,ts,q.sampai);h.push({...pos,dari:y.id,mulai:0,sampai:1.5,cepat:1,zoom:'tidak',masuk:'potong',akhir:null});if(q.sampai-ts>.1)h.push({...pos,masuk:'potong'});p.klip.splice(t.i,1,...h)});kabar('Gambarnya berhenti 1,5 detik di sini');pindah(s+.05);return tutupLembar()}catch(e){kabar(e.message||'Belum berhasil',6000);b.disabled=false}return}
    case'mundurkan':{const q=P.klip[t.i],m=media[q.dari],l=q.sampai-q.mulai;if(m.gambar)return kabar('Klip ini gambar diam');if(l>20)return kabar('Potong dulu klipnya, paling panjang 20 detik');const k=new AbortController;sedang=k;b.disabled=true;try{const f=await putarMundur(m,q.mulai,q.sampai,n=>b.textContent=`Memutar ${Math.round(n*100)}%`,k.signal);if(!f)return;const y=await masukkan(f,'v');ubah(p=>{const x=p.klip[t.i];Object.assign(x,{dari:y.id,mulai:0,sampai:Math.min(y.lama,l),suara:0})});kabar('Videonya diputar mundur, suaranya dimatikan',5000);return lihat('klip')}catch(e){kabar(e.message||'Belum berhasil',6000);b.disabled=false;b.textContent='Putar mundur'}finally{if(sedang===k)sedang=null}return}
    case'simpansampul':{const s=sumber(cur),[W,H]=UKURAN[P.layar],x=document.createElement('canvas');if(!s.g)return kabar('Tunggu gambarnya muncul dulu');x.width=W;x.height=H;const g=olah(s.g,P.klip[s.k.i],0);gambar(x.getContext('2d',{alpha:false}),W,H,P,cur,g,s.b,{orang:butuhOrang(P,cur)&&segmenJadi?cungkil(g,cur,1920):null});return simpanBerkas('sampul.jpg',await new Promise(r=>x.toBlob(r,'image/jpeg',.94)))}
    case'tutup':if(sedang)sedang.abort();tukar=null;if(main)berhenti();return tutupLembar();
    case'tambah':return $('fVideo').click();
    case'broll':return $('fBroll').click();
    case'pilihlagu':return $('fLagu').click();
    case'potong':{if(!k)return;const pt=pas(cur);if(pt!==cur&&pt>k.a+.1&&pt<k.a+k.l-.1)pindah(pt);const q=P.klip[k.i],m=q.mulai+(cur-k.a)*q.cepat;if(m-q.mulai<.1||q.sampai-m<.1)return kabar('Geser garis waktu ke tengah klip dulu');
      ubah(p=>p.klip.splice(k.i,1,iris(q,q.mulai,m),iris(q,m,q.sampai)));kabar('Klip terpotong di '+jam(cur));if(t){pilihan={j:'klip',i:k.i+1};lihat('klip')}return}
    case'kiri':case'kanan':{const A=P.klip.slice(0,t.i).reduce((s,x)=>s+lamaKlip(x),0),Z=A+lamaKlip(P.klip[t.i]);if(cur<=A+.05||cur>=Z-.05)return kabar('Geser garis waktu ke dalam klip ini dulu');
      const s=cur;ubah(p=>a==='kiri'?buangWaktu(p,A,s):buangWaktu(p,s,Z));pindah(a==='kiri'?A:Math.max(A,s-.05));return lihat('klip')}
    case'hapus':if(t.j==='klip'){const A=P.klip.slice(0,t.i).reduce((s,x)=>s+lamaKlip(x),0),Z=A+lamaKlip(P.klip[t.i]);if(P.klip.length<2)return kabar('Ini klip terakhir. Pakai Mulai baru kalau mau kosong.');ubah(p=>buangWaktu(p,A,Z));pindah(A)}
      else ubah(p=>{if(t.j==='lagu')p.lagu=null;else p[t.j].splice(t.i,1)});return tutupLembar();
    case'maju1':case'mundur1':{const j=t.i+(a==='maju1'?-1:1);if(j<0||j>=P.klip.length)return kabar('Sudah paling ujung');ubah(p=>{const[x]=p.klip.splice(t.i,1);p.klip.splice(j,0,x)});return buka1('klip',j)}
    case'sini':case'habis':{const j=t.j,x=P[j][t.i];if(a==='habis'&&cur-x.di<.2)return kabar('Geser garis waktu ke setelah awalnya dulu');
      const di=cur;ubah(p=>{const y=p[j][t.i];if(a==='sini')y.di=di;else y.lama=di-y.di});pilihan.i=Math.max(0,P[j].findIndex(y=>a==='sini'?Math.abs(y.di-di)<.002&&y.dari===x.dari&&y.isi===x.isi&&y.nama===x.nama:y.di===x.di&&y.isi===x.isi&&y.nama===x.nama));return lihat(j)}
    case'teks':{const di=Math.min(pas(cur),Math.max(0,panjangKlip(P)-.5)),awal=di<.1;ubah(p=>p.teks.push({isi:awal?'Tulis *hook* di sini':'Tulis di sini',di,lama:2,gaya:awal?'judul':'besar',y:57}));
      const i=P.teks.findIndex(x=>Math.abs(x.di-di)<.002&&x.isi.startsWith('Tulis'));buka1('teks',i);$('isiTeks').select();return}
    case'awal':case'akhir':return ubah(p=>p.teks.forEach(x=>{if(x.gaya==='subtitle')x.di=Math.max(0,x.di+(a==='awal'?-.1:.1))}),{gabung:a});
    case'hapussub':ubah(p=>p.teks=p.teks.filter(x=>x.gaya!=='subtitle'));return lihat('subtitle');
    case'sebar':return sebar(b);
    case'ketuk':{const s=barisan($('ucapan').value);if(!s.length)return kabar('Tulis ucapannya dulu');tukar={s,i:0,w:[]};lihat('ketuk');$('tap').textContent='Mulai';return}
    case'tap':return ketuk(b);
    case'salin':try{await navigator.clipboard.writeText($('kode').value);kabar('Kode tersalin')}catch{$('kode').select();kabar('Tekan lama lalu salin')}return;
    case'jalan':try{const r=JSON.parse($('kode').value.replace(/^```\w*|```$/g,'').trim()),n=rapikan(r,media);if(!n.klip.length)throw Error('Tidak ada klip yang cocok dengan berkas di halaman ini');ubah(p=>{for(const x in p)delete p[x];Object.assign(p,r)});kabar('Kode dijalankan');tutupLembar();pindah(0)}
      catch(e){kabar(e instanceof SyntaxError?'Kodenya belum benar: '+e.message:e.message,7000)}return;
    case'suruh':return suruh(b);
    case'batalbuat':return sedang?.abort();
    case'hapussemua':for(const m of Object.values(media)){m.el.forEach(v=>v.remove());if(m.url)URL.revokeObjectURL(m.url);delete media[m.id]}await db('readwrite',s=>s.clear());buatContoh();mundur.length=maju.length=0;P=proyekContoh();cur=0;tutupLembar();return segar();
  }
}

/* ---------- alat pintar ---------- */
async function dengarOtomatis(b){if(P.klip.every(k=>!media[k.dari].suara))return kabar('Videonya tidak ada suaranya');b.disabled=true;const p=$('dp');p.hidden=false;const kunci=kunciMata();
  try{const k=await dengarkan(P,media,(s,n)=>{if($('dk')){$('dk').textContent=`${s} ${Math.round(n*100)}%. Jangan pindah aplikasi.`;$('dp').value=n}});if(kunci!==kunciMata())throw Error('Klipnya berubah selagi didengarkan. Coba lagi.');if(!k.length)throw Error('Tidak ada kata yang terdengar');
    const akhir=panjangKlip(P);ubah(p=>{p.teks=p.teks.filter(x=>x.gaya!=='subtitle').concat(jadiBaris(k).filter(x=>x.di<akhir-.1).map(x=>({...x,lama:Math.min(x.lama,akhir-x.di)})))});ingat('ucapan',k.map(x=>x[0]).join(' '));kabar('Subtitle jadi. Baca dulu satu-satu.',5000);lihat('perbaiki')}
  catch(e){kabar(e.message||'Belum berhasil',8000);if(buka_==='subtitle')lihat('subtitle')}}
async function jalanMata(b){const k=new AbortController;sedang=k;b.disabled=true;const kunci=kunciMata();try{const r=await cekMata(P,media,n=>{b.textContent=`Melihat video ${Math.round(n*100)}%`},k.signal);if(!r)return;if(!r.ada)kabar('Tidak ada wajah yang terlihat',5000);mataBuruk=r.daftar;mataKunci=kunci;garis();if(buka_==='mata')lihat('mata')}
  catch(e){kabar(e.message||'Belum berhasil',7000);b.disabled=false;b.textContent='Mulai cek'}finally{if(sedang===k)sedang=null}}

/* ---------- jeda dan subtitle ---------- */
async function perKlip(jeda){const r=[];let a=0;for(const k of P.klip){const l=lamaKlip(k),m=media[k.dari],b=m.suara&&k.suara?await bagianBicara(m,k.mulai,k.sampai,jeda):null;
  r.push({a,l,bicara:(b||[]).map(([x,y])=>[a+(x-k.mulai)/k.cepat,a+(y-k.mulai)/k.cepat]),ada:!!b});a+=l}return r}
async function buangJeda(jeda,b){b.disabled=true;kabar('Mendengarkan videonya',0);
  try{const r=await perKlip(jeda),buang=[];for(const k of r){if(!k.ada||!k.bicara.length)continue;let s=k.a;for(const[x,y]of k.bicara){if(x-s>.12)buang.push([s,x]);s=y}if(k.a+k.l-s>.12)buang.push([s,k.a+k.l])}
    if(!buang.length)kabar('Tidak ada jeda yang perlu dibuang');else{ubah(p=>{for(const[x,y]of buang.reverse())buangWaktu(p,x,y)});kabar(`${buang.length} jeda dibuang, ${buang.reduce((s,[x,y])=>s+y-x,0).toFixed(1)} detik`,5000);tutupLembar();pindah(0)}}
  catch(e){kabar('Suaranya gagal dibaca')}b.disabled=false}
function barisan(s){const r=[];for(const k of s.replace(/\s+/g,' ').trim().split(' ').filter(Boolean)){const b=r.at(-1);if(!b||b.split(' ').length>=4||(b+' '+k).length>24||/[.,!?;:]$/.test(b))r.push(k);else r[r.length-1]=b+' '+k}return r}
const pasangSub=d=>ubah(p=>{p.teks=p.teks.filter(x=>x.gaya!=='subtitle').concat(d.map(([isi,di,z])=>({isi,di,lama:Math.max(.3,z-di),gaya:'subtitle',y:72})))});
async function sebar(b){const s=barisan($('ucapan').value);if(!s.length)return kabar('Tulis ucapannya dulu');b.disabled=true;kabar('Mendengarkan videonya',0);
  try{const r=await perKlip(.3);let g=r.flatMap(k=>k.ada?k.bicara:[]);if(!g.length)g=[[0,panjangKlip(P)]];
    const T=g.reduce((a,[x,y])=>a+y-x,0),H=s.reduce((a,x)=>a+x.length+2,0),ke=(u,akhir)=>{for(const[x,y]of g){if(u<y-x+(akhir?.0001:-.0001))return x+u;u-=y-x}return g.at(-1)[1]};let u=0;
    pasangSub(s.map(x=>{const di=ke(u);u+=(x.length+2)/H*T;return[x,di,ke(u,true)]}));kabar('Subtitle terpasang. Putar, lalu geser kalau belum pas.',5000);lihat('subtitle')}
  catch(e){kabar('Suaranya gagal dibaca')}b.disabled=false}
function ketuk(b){const k=tukar;if(!k)return;if(!main&&!k.w.length&&b.textContent==='Mulai'){cur=0;putar();b.textContent='Ketuk saat terdengar: '+k.s[0];return}
  k.w.push(cur);k.i++;if(k.i<k.s.length){b.textContent='Ketuk saat terdengar: '+k.s[k.i];return}
  const w=k.w.map(t=>Math.max(0,t-.15)),akhir=panjangKlip(P);tukar=null;berhenti();pasangSub(k.s.map((x,i)=>[x,w[i],Math.min(akhir,w[i+1]??w[i]+2,w[i]+3.5)]));kabar('Subtitle terpasang');tutupLembar();pindah(0)}

/* ---------- periksa ---------- */
function periksa(){const d=[],T=panjangKlip(P),hook=P.teks.find(t=>t.di<.3&&t.gaya!=='subtitle');
  if(!hook)d.push('Belum ada tulisan hook di detik 0.');else if(hook.di+hook.lama>2.05)d.push(`Hook masih tampil sampai detik ${(hook.di+hook.lama).toFixed(1)}, harusnya hilang di detik 2.`);
  if(!P.broll.length)d.push('Belum ada b-roll.');for(const b of P.broll){if(b.lama<1.2)d.push(`B-roll di ${jam(b.di)} cuma ${b.lama.toFixed(1)} detik, terlalu cepat.`);if(media[b.dari].jenis==='gambar')d.push(`B-roll di ${jam(b.di)} berupa foto, bukan video.`)}
  if(!P.teks.some(t=>t.gaya==='subtitle'))d.push('Belum ada subtitle.');
  for(const t of P.teks){if(P.layar==='9:16'&&(t.y>77||t.y<11))d.push(`Teks "${t.isi.slice(0,18)}" bisa tertutup tombol TikTok.`);if(t.di>=T)d.push(`Teks "${t.isi.slice(0,18)}" lewat dari akhir video.`)}
  for(const k of P.klip)if(k.zoom!=='tidak'&&k.kuat>4){d.push('Ada zoom di atas 4% per detik, bisa terasa kasar.');break}
  for(const k of P.klip){const m=media[k.dari];if(m.jenis==='video'&&Math.min(m.w,m.h)<1080){d.push(`Video asli cuma ${m.w} x ${m.h}, jadi 1080p tidak akan lebih tajam dari aslinya.`);break}}
  if(T>60)d.push(`Panjangnya ${jam(T)}. Videomu yang paling ramai pendek-pendek.`);if(mataBuruk&&mataKunci===kunciMata()){if(mataBuruk.length)d.push(`Mata tertutup di ${mataBuruk.slice(0,4).map(x=>jam(x[0])).join(', ')}.`)}else d.push('Mata belum dicek. Tekan Cek mata.');if(P.efekj.length>5)d.push('Efeknya lebih dari 5, bisa terasa ramai.');for(const x of P.efekj)if(['buka','lingkar','terang'].includes(x.nama)&&x.di<.3)d.push('Efek pembuka menutup hook di detik 0. Lebih aman ditaruh setelah detik 2.');if(P.stiker.length>4)d.push('Stikernya lebih dari 4, bisa terasa ramai.');if(P.tutup<.3)d.push('Tutup hitam di akhir terlalu pendek.');return d}

/* ---------- kode dan Claude ---------- */
const kodeRapi=()=>{const s=x=>JSON.stringify(x);const d=(n,a)=>` "${n}": [${a.length?'\n  '+a.map(s).join(',\n  ')+'\n ':''}]`;return`{\n "layar": ${s(P.layar)}, "latar": ${s(P.latar)}, "tutup": ${P.tutup},\n "warna": ${s(P.warna)},\n${d('klip',P.klip)},\n${d('broll',P.broll)},\n${d('teks',P.teks)},\n${d('stiker',P.stiker)},\n${d('efekj',P.efekj)},\n${d('sfx',P.sfx)},\n "suara": ${s(P.suara)},\n "bingkai": ${s(P.bingkai)}, "efek": ${s(P.efek)},\n "lagu": ${s(P.lagu)}\n}`};
let claude=null;self.claude?.use?.('sample').then(x=>claude=x).catch(()=>{});let unduh=null;self.claude?.use?.('downloads').then(x=>unduh=x).catch(()=>{});
async function suruh(b){const s=$('suruhan').value.trim();if(!s)return kabar('Tulis dulu perintahnya');if(!claude)return kabar('Claude tidak tersedia di tampilan ini. Buka lewat aplikasi atau situs Claude.',6000);
  b.disabled=true;b.textContent='Sedang dikerjakan';
  try{const r=await claude.json(`Kamu mengubah resep editan video vertikal. Balas HANYA satu objek JSON: {"resep": <resep lengkap yang baru>, "pesan": "<satu kalimat pendek bahasa Indonesia, apa yang diubah atau kenapa tidak bisa>"}.
Resep sekarang:\n${kodeRapi()}\nPanjang ${panjangKlip(P).toFixed(2)} detik. Posisi garis waktu ${cur.toFixed(2)}.
Berkas (id, jenis, lama detik): ${Object.values(media).map(m=>`${m.id}, ${m.jenis}, ${m.lama.toFixed(1)}`).join('; ')}
Arti: klip = potongan berurutan; mulai/sampai = detik di berkas asli; cepat 0.5-2; zoom tidak|masuk|keluar; kuat = persen per detik (halus 1.5-3); muat penuh|utuh; besar 50-300; x,y -100..100; suara 0-100. broll: di = detik di video jadi, lama, mulai = detik di berkas b-roll, gaya penuh|kartu|atasbawah|bebas (bebas: x, y 0-100, besar 20-220), bening 5-100. Klip juga punya: masuk (transisi) potong|pudar|geser|zoom|hitam, latar asli|buram|gelap|putih, akhir null atau {besar,x,y} (gerak pelan ke posisi itu). stiker: nama dari daftar ini saja (${Object.keys(STIKER).join(', ')}), di, lama, x, y, besar, gerak muncul|goyang|denyut|diam. efekj (efek per detik, jangan ramai): nama ${Object.keys(EFEKJ).join('|')}, di, lama, kuat 10-100. Klip juga: balik true|false (cermin), putar 0|90|180|270, pangkas null atau {kiri,kanan,atas,bawah} persen. Teks juga: gaya ${Object.keys(GAYA).join('|')}, huruf ${Object.keys(HURUF).join('|')}, warna dan sorot "" atau #rrggbb. suara: rata, bising true|false. sfx: nama ${Object.keys(SFX).join('|')}, di, suara (biasanya 20-35). bingkai tidak|garis|bulat|kartu|film. efek: cahaya, pinggir, bintik 0-100, hangat -100..100. teks juga punya gerak biasa|menyala|perkata|loncat|ketik|geser|mendarat|goyang, belakang true|false, dan waktu (jangan diubah, hapus kalau isi berubah). teks: isi (kata diapit *bintang* jadi berwarna), di, lama, gaya subtitle|judul|besar|stabilo, y 0 atas sampai 100 bawah (aman 12-76; wajah biasanya di 10-45, jangan ditutup; judul 57, subtitle 72), besar 40-220. lagu: dari, suara (biasanya 10-15), mulai. tutup = layar hitam di akhir.
Aturan: hook dimulai detik 0 dan hilang di detik 2; zoom halus; jangan mengarang berkas; jangan mengarang isi ucapan karena kamu tidak mendengar videonya; ubah hanya yang diminta; kalau klip dipotong, geser juga teks dan broll sesudahnya. Kalau permintaan tidak bisa dilakukan dengan resep ini, kembalikan resep yang sama dan jelaskan di pesan.
Permintaan pemilik video:\n${s}`,{cache:false});
    const n=rapikan(r?.resep,media);if(!n.klip.length)throw Error('Jawabannya tidak cocok');const sama=JSON.stringify(n)===JSON.stringify(P);ubah(p=>{for(const x in p)delete p[x];Object.assign(p,n)});tutupLembar();pindah(0);kabar(String(r.pesan||(sama?'Tidak ada yang diubah':'Sudah diubah')).slice(0,220),8000);if(!sama)ingat('suruhan','')}
  catch(e){kabar(e?.code==='rate_limited'?'Jatah Claude sedang habis, coba lagi nanti':e?.code==='not_granted'?'Izin untuk Claude belum diberikan':'Claude belum berhasil. Coba tulis lebih jelas.',6000)}
  b.disabled=false;b.textContent='Kerjakan'}

/* ---------- simpan ---------- */
async function simpanBerkas(nama,blob){
  if(!self.claude){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=nama;a.click();return kabar('Tersimpan. Cek folder Download.',6000)}
  if(!unduh)return kabar('Simpan tidak tersedia di tampilan ini. Buka halaman ini di Chrome.',7000);
  try{await unduh.save({filename:nama,data:blob});kabar('Tersimpan. Cek galeri atau folder Download.',6000)}catch(e){kabar({declined:'Belum jadi disimpan',too_large:'Berkasnya terlalu besar untuk aplikasi ini. Coba 30 fps.',host_unavailable:'Aplikasi ini belum bisa menyimpan. Buka halaman ini di Chrome.'}[e?.code]||'Gagal menyimpan. Coba lagi, atau buka di Chrome.',7000)}}
async function buat(fps){const o=$('proses');sedang=new AbortController;const sinyal=sedang.signal,mulai=performance.now();let kunci=null;try{kunci=await navigator.wakeLock?.request('screen')}catch{}
  o.innerHTML='<p id="ket" role="status">Menyiapkan</p><progress id="maju2" max="1" value="0"></progress><div class="baris"><button data-a="batalbuat">Batalkan</button></div>';
  try{const h=await (P.klip.some(k=>k.latar!=='asli')||P.teks.some(t=>t.belakang)?await siapkanOrang():0,ekspor)(P,media,{fps,batal:sinyal,pisahOrang:async(g,t)=>cungkil(g,t,1920),lapor:(n,s)=>{if(!$('ket'))return;$('maju2').value=n;const l=(performance.now()-mulai)/1000;$('ket').textContent=`${s} ${Math.round(n*100)}%${n>.05?`, sisa sekitar ${jam(l/n*(1-n)).replace(/\.\d$/,'')}`:''}`}});
    if(!$('hasil'))return;const url=URL.createObjectURL(h.blob),nama=`meja-edit-${new Date().toTimeString().slice(0,8).replace(/:/g,'')}.mp4`;
    o.innerHTML=`<p>Selesai. ${h.W} x ${h.H}, ${fps} fps, ${(h.blob.size/1048576).toFixed(1)} MB.${h.codec==='avc'||h.codec==='hevc'?'':' HP ini memakai format '+esc(h.codec)+', TikTok mungkin menolaknya.'}</p><div class="baris"><button class="go" id="keHP">Simpan ke HP</button></div>`;
    $('hasil').innerHTML=`<video controls playsinline src="${url}"></video>`;
    $('keHP').onclick=()=>simpanBerkas(nama,h.blob)}
  catch(e){if($('proses'))lihat('jadi');kabar(e.batal?'Dibatalkan':e.message||'Gagal membuat video',8000)}
  finally{sedang=null;try{kunci?.release()}catch{}}}

/* ---------- mulai ---------- */
new ResizeObserver(()=>{bingkai();garis();tampil()}).observe($('layar'));
addEventListener('keydown',e=>{if(/TEXTAREA|INPUT/.test(e.target.tagName))return;if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();main?berhenti():putar()}else if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();berhenti();pindah(cur+(e.key==='ArrowRight'?.1:-.1))}else if((e.ctrlKey||e.metaKey)&&e.key==='z')langkah(mundur,maju)});
(async()=>{const lama=ingat('resep');buatContoh();await Promise.race([muatStiker(),new Promise(r=>setTimeout(r,6000))]);P=proyekContoh();segar();siapkanHuruf(P).then(tampil);
  let s=null;try{s=JSON.parse(lama)}catch{}
  if(s?.berkas?.length){kabar('Membuka editan terakhir',0);let hilang=0;for(const b of s.berkas){const f=await db('readonly',q=>q.get(b.id));if(!f){hilang++;continue}try{await muat(f,b.id,b.nama,b.jenis)}catch{hilang++}}
    try{const n=rapikan(s.P,media);if(n.klip.length&&!P.klip.some(k=>k.dari!=='contoh')){P=n;segar();pindah(0);siapkanHuruf(P).then(tampil)}}catch{}kabar(hilang?'Sebagian berkas harus dipilih lagi':'Editan terakhir dibuka')}
})();
self.meja={get P(){return P},media,pindah,get cur(){return cur},terima};
}
