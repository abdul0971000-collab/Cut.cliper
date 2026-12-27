'use strict';
// Mesin: aturan resep, gambar tiap layar, campur suara, dan simpan jadi MP4.
const UKURAN={'9:16':[1080,1920],'1:1':[1080,1080],'16:9':[1920,1080]};
const jepit=(x,a,b,d)=>{x=+x;return Number.isFinite(x)?Math.min(b,Math.max(a,x)):d};
const pilih=(x,daftar)=>daftar.includes(x)?x:daftar[0];
const bulat=x=>Math.round(x*1000)/1000;
const lamaKlip=k=>(k.sampai-k.mulai)/k.cepat;
const panjangKlip=p=>p.klip.reduce((a,k)=>a+lamaKlip(k),0);
const panjang=p=>p.klip.length?panjangKlip(p)+p.tutup:0;

const STIKER={}; // nama: kanvas gambar, diisi dari stiker.json
const hitungKata=s=>String(s).split(/\s+/).filter(w=>w.replace(/\*/g,'')).length;
const warnaAman=x=>/^#[0-9a-f]{6}$/i.test(x)?x:'';
const rapiPangkas=x=>{if(!x||typeof x!=='object')return null;const r={};for(const n of['kiri','kanan','atas','bawah'])r[n]=jepit(x[n],0,45,0);return Object.values(r).some(Boolean)?r:null};
function rapikan(r,media){
  if(!r||typeof r!=='object')throw Error('Kodenya bukan resep edit');
  const ada=(id,j)=>media[id]&&j.includes(media[id].jenis),daftar=x=>Array.isArray(x)?x:[];
  const p={layar:pilih(r.layar,['9:16','1:1','16:9']),latar:pilih(r.latar,['buram','hitam']),tutup:jepit(r.tutup,0,3,.6),
    warna:{terang:jepit(r.warna?.terang,50,150,100),kontras:jepit(r.warna?.kontras,50,150,100),warna:jepit(r.warna?.warna,0,200,100)}};
  p.bingkai=pilih(r.bingkai,['tidak','garis','bulat','kartu','film']);
  p.efek={cahaya:jepit(r.efek?.cahaya,0,100,0),pinggir:jepit(r.efek?.pinggir,0,100,0),bintik:jepit(r.efek?.bintik,0,100,0),hangat:jepit(r.efek?.hangat,-100,100,0)};
  p.suara={rata:r.suara?.rata!==false,bising:r.suara?.bising===true};
  p.klip=daftar(r.klip).filter(k=>ada(k?.dari,['video','gambar'])).map(k=>{
    const maks=media[k.dari].jenis==='gambar'?60:media[k.dari].lama,mulai=jepit(k.mulai,0,maks-.1,0);
    return{dari:k.dari,mulai:bulat(mulai),sampai:bulat(jepit(k.sampai,mulai+.1,maks,maks)),cepat:jepit(k.cepat,.5,2,1),zoom:pilih(k.zoom,['tidak','masuk','keluar']),kuat:jepit(k.kuat,.5,10,2),
      muat:pilih(k.muat,['penuh','utuh']),besar:jepit(k.besar,50,300,100),x:jepit(k.x,-100,100,0),y:jepit(k.y,-100,100,0),suara:jepit(k.suara,0,100,100),
      masuk:pilih(k.masuk,['potong','pudar','geser','zoom','hitam']),latar:pilih(k.latar,['asli','buram','gelap','putih']),balik:k.balik===true,putar:pilih(+k.putar,[0,90,180,270]),pangkas:rapiPangkas(k.pangkas),
      akhir:k.akhir&&typeof k.akhir==='object'?{besar:jepit(k.akhir.besar,50,300,100),x:jepit(k.akhir.x,-100,100,0),y:jepit(k.akhir.y,-100,100,0)}:null}});
  p.broll=daftar(r.broll).filter(b=>ada(b?.dari,['video','gambar'])).map(b=>{
    const m=media[b.dari],maks=m.jenis==='gambar'?60:m.lama,mulai=jepit(b.mulai,0,Math.max(0,maks-.2),0);
    return{dari:b.dari,di:bulat(jepit(b.di,0,36e3,0)),lama:bulat(jepit(b.lama,.2,maks-mulai,Math.min(2.5,maks-mulai))),mulai:bulat(mulai),gaya:pilih(b.gaya,['penuh','kartu','atasbawah','bebas']),x:jepit(b.x,0,100,72),y:jepit(b.y,0,100,28),besar:jepit(b.besar,20,220,80),bening:jepit(b.bening,5,100,100)}}).sort((a,b)=>a.di-b.di);
  p.teks=daftar(r.teks).filter(t=>t&&String(t.isi??'').trim()).map(t=>({isi:String(t.isi).slice(0,300),di:bulat(jepit(t.di,0,36e3,0)),lama:bulat(jepit(t.lama,.1,36e3,2)),gaya:pilih(t.gaya,Object.keys(GAYA)),huruf:pilih(t.huruf,Object.keys(HURUF)),warna:warnaAman(t.warna),sorot:warnaAman(t.sorot),y:jepit(t.y,3,97,t.gaya==='subtitle'?72:57),besar:jepit(t.besar,40,220,100),
    gerak:pilih(t.gerak,['biasa','menyala','perkata','loncat','ketik','geser','mendarat','goyang']),belakang:!!t.belakang,...(Array.isArray(t.waktu)&&t.waktu.length===hitungKata(t.isi)?{waktu:t.waktu.map(x=>bulat(jepit(x,0,600,0)))}:{})})).sort((a,b)=>a.di-b.di);
  p.stiker=daftar(r.stiker).filter(x=>x&&STIKER[x.nama]).map(x=>({nama:x.nama,di:bulat(jepit(x.di,0,36e3,0)),lama:bulat(jepit(x.lama,.2,36e3,1.5)),x:jepit(x.x,0,100,82),y:jepit(x.y,0,100,43),besar:jepit(x.besar,20,400,100),gerak:pilih(x.gerak,['muncul','goyang','denyut','diam'])})).sort((a,b)=>a.di-b.di);
  p.efekj=daftar(r.efekj).filter(x=>x&&EFEKJ[x.nama]).map(x=>({nama:x.nama,di:bulat(jepit(x.di,0,36e3,0)),lama:bulat(jepit(x.lama,.2,36e3,EFEKJ[x.nama].l)),kuat:jepit(x.kuat,10,100,60)})).sort((a,b)=>a.di-b.di);
  p.sfx=daftar(r.sfx).filter(x=>x&&SFX[x.nama]).map(x=>({nama:x.nama,di:bulat(jepit(x.di,0,36e3,0)),suara:jepit(x.suara,0,100,30)})).sort((a,b)=>a.di-b.di);
  p.lagu=r.lagu&&ada(r.lagu.dari,['audio'])?{dari:r.lagu.dari,suara:jepit(r.lagu.suara,0,100,12),mulai:jepit(r.lagu.mulai,0,Math.max(0,media[r.lagu.dari].lama-1),0),...(+r.lagu.irama?.jarak>.2?{irama:{awal:jepit(r.lagu.irama.awal,0,60,0),jarak:jepit(r.lagu.irama.jarak,.2,2,.5)}}:{})}:null;
  return p;
}
function klipDi(p,t){ // klip yang tampil di detik t, dan detik mulainya
  let a=0;for(let i=0;i<p.klip.length;i++){const l=lamaKlip(p.klip[i]);if(t<a+l-1e-6)return{i,a,l};a+=l}
  return null;
}
const brollDi=(p,t)=>{for(let i=p.broll.length-1;i>=0;i--){const b=p.broll[i];if(t>=b.di-1e-6&&t<b.di+b.lama-1e-6)return i}return -1};

/* ---------- gambar ---------- */
const kecil=document.createElement('canvas');kecil.width=27;kecil.height=48;
const kctx=kecil.getContext('2d');
const sedang=document.createElement('canvas');sedang.width=90;sedang.height=160;const sctx=sedang.getContext('2d');
function taruh(c,g,x,y,w,h,mode,z,dx,dy){ // cover/contain, zoom berpusat sedikit di atas tengah (wajah)
  const s=(mode==='penuh'?Math.max(w/g.w,h/g.h):Math.min(w/g.w,h/g.h))*z,gw=g.w*s,gh=g.h*s;
  c.drawImage(g.src,x+(w-gw)*.5+dx*w,y+(h-gh)*(gh>h?.42:.5)+dy*h,gw,gh);
}
const halus=x=>x<=0?0:x>=1?1:x*x*(3-2*x);
function letak(q,maju,l){ // ukuran dan posisi klip pada saat itu
  const a=Math.min(.35,q.kuat/100*l),z=q.zoom==='masuk'?1+a*maju:q.zoom==='keluar'?1+a*(1-maju):1,e=q.akhir||q,s=halus(maju),c=k=>q[k]+(e[k]-q[k])*s;
  return[z*c('besar')/100,c('x')/100,c('y')/100];
}
function wadah(p,W,H){const S=Math.min(W,H);return p.bingkai==='bulat'?[W*.045,H*.035,W*.91,H*.93,S*.06]:p.bingkai==='kartu'?[W*.06,H*.14,W*.88,H*.6,S*.05]:p.bingkai==='film'?[0,H*.09,W,H*.82,0]:[0,0,W,H,0]}
function latarBuram(c,g,x,y,w,h){kctx.imageSmoothingQuality='high';taruh(kctx,g,0,0,27,48,'penuh',1.1,0,0);c.drawImage(kecil,x,y,w,h)}
function gambarKlip(c,q,g,maju,l,p,x,y,w,h,e,teksBelakang){
  const[z,dx,dy]=letak(q,maju,l),orang=e.orang;
  if(q.muat==='utuh'||z<.999){const f=c.filter;if(p.latar==='buram')latarBuram(c,g,x,y,w,h);c.filter='none';c.fillStyle=p.latar==='buram'?'#0007':'#000';c.fillRect(x,y,w,h);c.filter=f}
  if(orang&&q.latar!=='asli'){if(q.latar==='buram'){sctx.filter='blur(2px)';taruh(sctx,g,0,0,90,160,q.muat,z,dx,dy);sctx.filter='none';c.drawImage(sedang,2,2,86,156,x,y,w,h)}else{c.fillStyle=q.latar==='putih'?'#f4efe9':'#120b18';c.fillRect(x,y,w,h);if(q.latar==='gelap'){const a=c.globalAlpha;c.globalAlpha=a*.28;taruh(c,g,x,y,w,h,q.muat,z,dx,dy);c.globalAlpha=a}}}
  else taruh(c,g,x,y,w,h,q.muat,z,dx,dy);
  if(orang){if(teksBelakang){const f=c.filter;c.filter='none';teksBelakang();c.filter=f}if(q.latar!=='asli'||teksBelakang)taruh(c,orang,x,y,w,h,q.muat,z,dx,dy)}
}
const butuhOrang=(p,t)=>{const k=klipDi(p,t);return!!k&&(p.klip[k.i].latar!=='asli'||p.teks.some(x=>x.belakang&&t>=x.di-1e-6&&t<x.di+x.lama-1e-6))};
const LALU=.4; // lama transisi, detik
const cahayaK=document.createElement('canvas'),bintikK=document.createElement('canvas');
{bintikK.width=bintikK.height=256;const x=bintikK.getContext('2d'),d=x.createImageData(256,256);for(let i=0;i<d.data.length;i+=4){d.data[i]=d.data[i+1]=d.data[i+2]=128+(Math.random()+Math.random()-1)*127;d.data[i+3]=255}x.putImageData(d,0,0)}
// e: {orang, lalu:{q,g,l} gambar terakhir klip sebelumnya, tanpaTeks}
function gambar(c,W,H,p,t,klip,broll,e={}){
  c.save();c.globalAlpha=1;c.filter='none';c.fillStyle='#000';c.fillRect(0,0,W,H);
  c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
  const k=klipDi(p,t),w=p.warna,saring=w.terang===100&&w.kontras===100&&w.warna===100?'none':`brightness(${w.terang}%) contrast(${w.kontras}%) saturate(${w.warna}%)`;
  const aktifT=x=>t>=x.di-1e-6&&t<x.di+x.lama-1e-6,teks=k&&!e.tanpaTeks?p.teks.filter(aktifT):[],bel=teks.filter(x=>x.belakang&&e.orang);
  if(k){
    const[x,y,B,T,R]=wadah(p,W,H),q=p.klip[k.i],u=t-k.a,bi=brollDi(p,t),b=bi>=0&&broll?p.broll[bi]:null,bu=b?t-b.di:0,bh=b?Math.min(.3,b.lama/4):1,ba=b?Math.max(0,Math.min(1,(bu+.02)/bh,(b.lama-bu)/bh)):0;
    if((p.bingkai==='bulat'||p.bingkai==='kartu')&&klip){if(p.latar==='buram'){c.filter=saring;latarBuram(c,klip,0,0,W,H);c.filter='none'}c.fillStyle='#0008';c.fillRect(0,0,W,H)}
    c.save();c.beginPath();c.roundRect(x,y,B,T,R);c.clip();
    const belah=b?.gaya==='atasbawah'?halus(ba)*.5:0,h=T*(1-belah);
    c.save();if(belah){c.beginPath();c.rect(x,y,B,h);c.clip()}c.filter=saring;
    if(klip){
      const s=e.lalu&&q.masuk!=='potong'&&q.masuk!=='hitam'?halus(u/LALU):1,depan=(X,Z=1)=>{c.save();if(X||Z!==1){c.translate(x+B/2+X,y+h/2);c.scale(Z,Z);c.translate(-x-B/2,-y-h/2)}gambarKlip(c,q,klip,u/k.l,k.l,p,x,y,B,h,e,bel.length?()=>bel.forEach(z=>tulis(c,W,H,z,t)):null);c.restore()};
      if(s<1){const L=e.lalu,blk=(X,Z)=>{c.save();c.translate(x+B/2+X,y+h/2);c.scale(Z,Z);c.translate(-x-B/2,-y-h/2);gambarKlip(c,L.q,L.g,1,L.l,p,x,y,B,h,{});c.restore()};
        if(q.masuk==='geser'){blk(-B*s,1);depan(B*(1-s))}
        else{depan(0,q.masuk==='zoom'?1.08-.08*s:1);c.globalAlpha=1-s;blk(0,q.masuk==='zoom'?1+.12*s:1);c.globalAlpha=1}}
      else depan(0);
      const lj=p.klip[k.i+1],gelap=Math.max(q.masuk==='hitam'&&k.i?1-halus(u/.25):0,lj?.masuk==='hitam'?1-halus((k.l-u)/.25):0);if(gelap>0){c.filter='none';c.globalAlpha=gelap;c.fillStyle='#000';c.fillRect(x,y,B,h);c.globalAlpha=1}
    }
    c.restore();
    if(b){const z=b.gaya==='bebas'?1:1+.02*bu;c.globalAlpha=1;c.filter=saring;
      if(b.gaya==='atasbawah'){c.save();c.beginPath();c.rect(x,y+h,B,T-h);c.clip();taruh(c,broll,x,y+h,B,T*.5,'penuh',z,0,0);c.restore();c.filter='none';c.fillStyle='#fff';c.fillRect(x,y+h-W*.003,B,W*.006)}
      else{c.globalAlpha=ba*b.bening/100;
        if(b.gaya==='kartu'){const kx=x+B*.07,bw=B*.86,kh=Math.min(T*.34,bw*.62),ky=y+T*.12;c.beginPath();c.roundRect(kx,ky,bw,kh,W*.03);c.save();c.clip();taruh(c,broll,kx,ky,bw,kh,'penuh',z,0,0);c.restore();c.filter='none';c.lineWidth=W*.006;c.strokeStyle='#fff';c.stroke()}
        else if(b.gaya==='bebas'){const bw=B*.5*b.besar/100,kh=bw*broll.h/broll.w,kx=x+B*b.x/100-bw/2,ky=y+T*b.y/100-kh/2;c.save();c.beginPath();c.roundRect(kx,ky,bw,kh,Math.min(bw,kh)*.06);c.clip();c.drawImage(broll.src,kx,ky,bw,kh);c.restore()}
        else taruh(c,broll,x,y,B,T,'penuh',z,0,0)}
      c.globalAlpha=1}
    c.filter='none';c.restore();
    efek(c,W,H,p.efek,t);efekJalan(c,W,H,p,t);
    const S=Math.min(W,H);if(p.bingkai==='garis'){c.lineWidth=S*.006;c.strokeStyle='#fffd';c.beginPath();c.roundRect(S*.035,S*.035,W-S*.07,H-S*.07,S*.03);c.stroke()}
    else if(p.bingkai==='bulat'||p.bingkai==='kartu'){c.lineWidth=S*.008;c.strokeStyle='#fff';c.beginPath();c.roundRect(x,y,B,T,R);c.stroke()}
    if(!e.tanpaTeks){for(const z of p.stiker)if(aktifT(z))tempel(c,W,H,z,t);for(const z of teks)if(!bel.includes(z))tulis(c,W,H,z,t)}
  }
  c.restore();
}
function efek(c,W,H,e,t){
  if(e.cahaya){cahayaK.width=Math.round(W/12);cahayaK.height=Math.round(H/12);const x=cahayaK.getContext('2d');x.imageSmoothingQuality='high';x.filter='brightness(.95) contrast(1.35)';x.drawImage(c.canvas,0,0,cahayaK.width,cahayaK.height);x.filter='none';
    c.globalCompositeOperation='screen';c.globalAlpha=e.cahaya/100*.3;c.drawImage(cahayaK,0,0,W,H);c.drawImage(cahayaK,-W*.02,-H*.02,W*1.04,H*1.04)}
  if(e.hangat){c.globalCompositeOperation='soft-light';c.globalAlpha=Math.abs(e.hangat)/100*.55;c.fillStyle=e.hangat>0?'#ff9a3c':'#3c8cff';c.fillRect(0,0,W,H)}
  if(e.pinggir){c.globalCompositeOperation='source-over';c.globalAlpha=e.pinggir/100*.75;const g=c.createRadialGradient(W/2,H*.46,Math.min(W,H)*.42,W/2,H*.5,Math.hypot(W,H)*.56);g.addColorStop(0,'#0000');g.addColorStop(1,'#000');c.fillStyle=g;c.fillRect(0,0,W,H)}
  if(e.bintik){const n=Math.floor(t*24),s=Math.min(W,H)/1080*2,P=256*s;c.globalCompositeOperation='overlay';c.globalAlpha=e.bintik/100*.4;const ox=-(n*97%256)*s,oy=-(n*151%256)*s;for(let y=oy;y<H;y+=P)for(let x=ox;x<W;x+=P)c.drawImage(bintikK,x,y,P+1,P+1)}
  c.globalCompositeOperation='source-over';c.globalAlpha=1;
}
function tempel(c,W,H,z,t){const g=STIKER[z.nama];if(!g)return;const u=t-z.di,s=Math.min(W,H)*.2*z.besar/100,m=z.gerak==='diam'?1:Math.min(1,u/.22),k=1.70158,pop=z.gerak==='diam'||z.di<.05?1:Math.max(0,1+(k+1)*(m-1)**3+k*(m-1)**2),out=Math.min(1,(z.lama-u)/.12),d=z.gerak==='denyut'?1+.05*Math.sin(u*6):1;
  c.save();c.translate(W*z.x/100,H*z.y/100);if(z.gerak==='goyang')c.rotate(.12*Math.sin(u*7));c.globalAlpha=Math.max(0,out);c.scale(pop*d,pop*d);c.drawImage(g,-s/2,-s/2,s,s);c.restore()}
function tulis(c,W,H,x,t){
  const S=Math.min(W,H)/1080,uk=GAYA[x.gaya]*S*x.besar/100,u=t-x.di,sisa=x.lama-u;
  c.font=hurufnya(x.huruf,uk);c.textBaseline='middle';c.textAlign='left';
  const spasi=c.measureText(' ').width,susunB=maks=>{let terang=false;const baris=[];
  for(const br of x.isi.split('\n')){let b={k:[],w:0};baris.push(b);
    for(let kata of br.split(/\s+/).filter(Boolean)){
      let h=terang;if(kata.startsWith('*')){h=terang=true;kata=kata.slice(1)}
      if(/\*[^\w*]*$/.test(kata)){kata=kata.replace(/\*([^\w*]*)$/,'$1');terang=false}
      if(!kata)continue;const w=c.measureText(kata).width;
      if(b.k.length&&b.w+spasi+w>maks){b={k:[],w:0};baris.push(b)}
      const px=b.k.length?b.w+spasi:0;b.k.push({kata,w,h,x:px});b.w=px+w}}
  return baris};
  const lebarM=W*(x.gaya==='subtitle'?.76:.82);let baris=susunB(lebarM);if(baris.length>1)for(let f=.95;f>.45;f-=.05){const b=susunB(lebarM*f);if(b.length>baris.length||b.some(z=>z.w>lebarM*f))break;baris=b}
  const lh=uk*1.24,tinggi=lh*baris.length,lebar=Math.max(...baris.map(b=>b.w)),pad=uk*.42;
  let y=Math.min(H-tinggi/2-H*.02,Math.max(tinggi/2+H*.02,H*x.y/100))-tinggi/2;
  const kataK=baris.flatMap(b=>b.k),jumlah=kataK.length;let w=x.waktu;if(!w){const T=kataK.reduce((a,k)=>a+k.kata.length+2,0);let a=0;w=kataK.map(k=>{const r=a;a+=(k.kata.length+2)/T*x.lama*.95;return r})}
  let ke=-1;for(let i=0;i<jumlah;i++)if((w[i]??0)<=u+.03)ke=i;let no=0;
  c.save();const mulus=1-(1-Math.min(1,u/.32))**3;if(x.gerak==='geser'&&x.di>=.05)c.translate(-W*.5*(1-mulus),0);if(x.gerak==='mendarat'&&x.di>=.05){const z=1.7-.7*mulus;c.translate(W/2,y+tinggi/2);c.scale(z,z);c.translate(-W/2,-y-tinggi/2)}if(x.gerak==='goyang'){c.translate(W/2,y+tinggi/2);c.rotate(.035*Math.sin(u*5));c.translate(-W/2,-y-tinggi/2)}
  if(x.gerak==='loncat'&&x.di>=.05){const m=Math.min(1,u/.24),z=.75+.25*(1+2.7*(m-1)**3+1.7*(m-1)**2);c.translate(W/2,y+tinggi/2);c.scale(z,z);c.translate(-W/2,-y-tinggi/2)}
  const masuk=x.di<.05?1:Math.min(1,(u+.03)/.14);c.globalAlpha=x.gaya==='subtitle'?(x.di<.05?1:Math.min(1,(u+.05)/.08)):Math.max(0,Math.min(masuk,sisa/.1));
  if(x.gaya!=='subtitle')y+=(1-masuk)*uk*.3;
  const kotak={judul:'#ffffff',stabilo:'#140d18cc',label:'#d0261a',gelembung:'#ffffff',kutip:'#140d18d9'}[x.gaya],total=kataK.reduce((a,k)=>a+k.kata.length+1,0),huruf=x.gerak==='ketik'?Math.max(kataK[0]?.kata.length||1,Math.floor(u/Math.min(x.lama*.6,total*.055)*total)):1e9;let lewat=0;
  if(kotak){const kx=(W-lebar)/2-pad,ky=y-pad*.7,kw=lebar+pad*2,kh=tinggi+pad*1.4;c.fillStyle=kotak;c.beginPath();c.roundRect(kx,ky,kw,kh,x.gaya==='label'?uk*.08:x.gaya==='gelembung'?uk*.62:uk*.3);
    if(x.gaya==='gelembung'){c.moveTo(kx+kw*.22,ky+kh-2);c.lineTo(kx+kw*.17,ky+kh+uk*.5);c.lineTo(kx+kw*.36,ky+kh-2)}c.fill();
    if(x.gaya==='kutip'){c.fillStyle=x.sorot||'#ffe23a';c.beginPath();c.roundRect(kx,ky,uk*.16,kh,uk*.08);c.fill();const f=c.font;c.font=`900 ${uk*1.7}px "Playfair Display", serif`;c.fillText('\u201c',kx+uk*.1,ky+uk*.35);c.font=f}}
  const semua=baris.flatMap(b=>b.k).filter(k=>k.h).length;let n=0;
  for(const b of baris){const bx=(W-b.w)/2,by=y+lh/2;
    for(const k of b.k){const kx=bx+k.x,sini=x.gerak==='menyala'&&no===ke,belum=x.gerak==='perkata'&&no>ke,kata=k.kata.slice(0,Math.max(0,huruf-lewat));lewat+=k.kata.length+1;no++;if(belum||!kata)continue;const dasar=x.warna,sorot=x.sorot,nyala=k.h||sini;let isi='#fff';
      if(x.gaya==='judul'||x.gaya==='gelembung')isi=nyala?sorot||'#d0261a':dasar||'#17101d';
      else if(x.gaya==='label'||x.gaya==='kutip')isi=nyala?sorot||'#ffe23a':dasar||'#fff';
      else if(x.gaya==='polos'){isi=nyala?sorot||'#ffe23a':dasar||'#fff';c.shadowColor='#000c';c.shadowBlur=uk*.16;c.shadowOffsetY=uk*.05}
      else if(x.gaya==='neon'){const w=nyala?sorot||'#35e0ff':dasar||'#ff4fd8';c.lineJoin='round';c.shadowColor=w;c.strokeStyle=w;c.lineWidth=uk*.07;for(const r of[.55,.25]){c.shadowBlur=uk*r;c.strokeText(kata,kx,by)}c.shadowBlur=0;isi='#fff'}
      else if(x.gaya==='timbul'){isi=nyala?sorot||'#ff8f70':dasar||'#ffe23a';c.lineJoin='round';c.lineWidth=uk*.17;c.strokeStyle=c.fillStyle='#17101d';for(let i=9;i>=0;i--){const d=uk*.014*i;c.strokeText(kata,kx+d,by+d)}}
      else if(x.gaya==='stabilo'){if(k.h){const s=Math.max(0,Math.min(1,(u-.35)/.7*semua-n));n++;c.fillStyle=sorot||'#ffe23a';c.fillRect(kx-spasi*.55,by-lh*.44,(k.w+spasi*1.1)*s,lh*.88);isi=s>.5?'#17101d':dasar||'#fff'}else isi=dasar||'#fff'}
      else{isi=nyala?sorot||'#ffe23a':dasar||(x.gaya==='besar'&&x.gerak!=='menyala'?'#ffe23a':'#fff');c.lineJoin='round';c.lineWidth=uk*.2;c.strokeStyle='#120b16e6';c.strokeText(kata,kx,by)}
      c.fillStyle=isi;c.fillText(kata,kx,by);c.shadowColor='#0000';c.shadowBlur=c.shadowOffsetY=0}
    y+=lh}
  c.restore();
}

/* ---------- buka berkas ---------- */
const MB=()=>{if(!self.Mediabunny)throw Error('Mesin video belum termuat. Muat ulang halaman.');return Mediabunny};
const buka=file=>{const m=MB();return new m.Input({source:new m.BlobSource(file),formats:m.ALL_FORMATS})};
async function jalurSuara(m){if(!m.suara)return null;m.ja??=await (m.input??=buka(m.file)).getPrimaryAudioTrack();return m.ja}
async function jalurGambar(m){m.jv??=await (m.input??=buka(m.file)).getPrimaryVideoTrack();return m.jv}

/* ---------- suara efek, dibuat sendiri dengan kode ---------- */
const SFX=(()=>{const R=48000,buat=(d,f)=>()=>{const n=Math.round(d*R),o=new Float32Array(n);f(o,n);let m=0;for(const v of o)m=Math.max(m,Math.abs(v));for(let i=0;i<n;i++)o[i]*=.8/m*Math.min(1,(n-i)/240);return o},desis=()=>Math.random()*2-1;
  const sapu=(o,n,f0,f1,amp,Q=.25)=>{let lo=0,ba=0;for(let i=0;i<n;i++){const p=i/n,f=2*Math.sin(Math.PI*Math.min(9000,f0*(f1/f0)**p)/R);lo+=f*ba;const hi=desis()-lo-Q*ba;ba+=f*hi;o[i]+=ba*amp(p)}};
  const nada=(o,f,a,mulai=0,bentuk=Math.sin)=>{let s=0;for(let i=Math.round(mulai*R);i<o.length;i++){const t=i/R-mulai;s+=2*Math.PI*f(t)/R;o[i]+=bentuk(s)*a(t)}};
  return{desir:buat(.5,(o,n)=>sapu(o,n,350,2600,p=>Math.sin(Math.PI*p)**2)),pop:buat(.14,o=>nada(o,t=>900*Math.exp(-t*16)+180,t=>Math.exp(-t*34))),klik:buat(.06,(o,n)=>{nada(o,()=>2100,t=>Math.exp(-t*190));sapu(o,n,3000,3000,p=>.5*Math.exp(-p*22))}),
    ding:buat(1.1,o=>{for(const[f,a]of[[1318,1],[2637,.4],[3954,.16]])nada(o,()=>f,t=>a*Math.exp(-t*(3+f/900)))}),dentum:buat(.9,(o,n)=>{nada(o,t=>38+70*Math.exp(-t*14),t=>Math.exp(-t*4.5));sapu(o,n,220,60,p=>.25*Math.exp(-p*9))}),
    naik:buat(1.2,(o,n)=>{sapu(o,n,300,5200,p=>p*p);nada(o,t=>220+520*t*t,t=>.12*(t/1.2)**2)}),ketik:buat(.62,(o,n)=>{for(const m of[0,.09,.17,.29,.36,.47]){const s=Math.round(m*R),l=Math.round(.03*R),v=.6+Math.random()*.4;for(let i=0;i<l&&s+i<n;i++)o[s+i]+=desis()*Math.exp(-i/l*7)*v+Math.sin(i*.16)*Math.exp(-i/l*9)*v}}),
    kamera:buat(.26,(o,n)=>{for(const m of[0,.1]){const s=Math.round(m*R),l=Math.round(.07*R);for(let i=0;i<l&&s+i<n;i++)o[s+i]+=desis()*Math.exp(-i/l*8)}})}})();
const sfxJadi={},ambilSfx=n=>sfxJadi[n]??=SFX[n]();

/* ---------- suara ---------- */
async function ambilSuara(m,a,b){ // potongan suara utuh, supaya sambungannya tidak pecah
  const jalur=await jalurSuara(m);if(!jalur)return null;let sr=0,data=null;
  for await(const{buffer,timestamp}of new(MB().AudioBufferSink)(jalur).buffers(a,b)){
    if(!data){sr=buffer.sampleRate;const n=Math.ceil((b-a)*sr);data=Array.from({length:Math.min(2,buffer.numberOfChannels)},()=>new Float32Array(n))}
    let di=Math.round((timestamp-a)*sr),dari=0;if(di<0){dari=-di;di=0}
    for(let c=0;c<data.length;c++){const s=buffer.getChannelData(Math.min(c,buffer.numberOfChannels-1)).subarray(dari);if(di<data[c].length&&s.length)data[c].set(s.subarray(0,data[c].length-di),di)}}
  return data&&{sr,data};
}
function ubahTempo({sr,data},cepat){ // lebih cepat atau lambat tanpa mengubah nada (WSOLA)
  const N=Math.round(sr*.04)&~1,Hs=N/2,cari=Math.round(sr*.01),n=data[0].length,m=Math.floor(n/cepat),out=data.map(()=>new Float32Array(m+N)),win=Float32Array.from({length:N},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/N)),d=data[0];
  let pos=0;
  for(let k=0;k*Hs<m;k++){
    const ideal=Math.round(k*Hs*cepat);let baik=ideal;
    if(k){const lanjut=pos+Hs;let nilai=-Infinity;for(let s=-cari;s<=cari;s+=4){const q=ideal+s;if(q<0||q+N>=n||lanjut+N>=n)continue;let r=0;for(let i=0;i<N;i+=8)r+=d[q+i]*d[lanjut+i];if(r>nilai){nilai=r;baik=q}}}
    pos=baik;for(let c=0;c<data.length;c++)for(let i=0;i<N;i++)out[c][k*Hs+i]+=(data[c][pos+i]||0)*(k||i>=Hs?win[i]:1)}
  return{sr,data:out.map(o=>o.subarray(0,m))};
}
async function campur(p,media,cek){
  const rapi=p.suara?.rata||p.suara?.bising,total=panjang(p);let siapBicara=null;if(rapi&&!p.hanyaBicara){const b=await campur({...p,sfx:[],lagu:null,hanyaBicara:true},media,cek);if(b){let j=Array.from({length:b.numberOfChannels},(_,i)=>b.getChannelData(i));
    if(p.suara.bising){const y=new OfflineAudioContext(j.length,b.length,48000),s=y.createBufferSource(),f=y.createBiquadFilter();f.type='highpass';f.frequency.value=85;s.buffer=b;s.connect(f).connect(y.destination);s.start();const h=await y.startRendering();j=j.map((_,i)=>h.getChannelData(i));redamBising(j)}
    if(p.suara.rata)ratakan(j);siapBicara={sr:48000,data:j}}cek()}
  const x=new OfflineAudioContext(2,Math.ceil(total*48000),48000);let ada=false,a=0;
  const pasang=({sr,data},t,keras,l,ulang,tepi)=>{const b=x.createBuffer(data.length,data[0].length,sr);data.forEach((d,i)=>b.copyToChannel(d,i));
    const s=x.createBufferSource(),g=x.createGain();s.buffer=b;s.loop=ulang;s.connect(g).connect(x.destination);
    const[m,k]=tepi;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(keras,t+m);g.gain.setValueAtTime(keras,Math.max(t+m,t+l-k));g.gain.linearRampToValueAtTime(0,t+l);s.start(t);s.stop(t+l);ada=true};
  if(siapBicara)pasang(siapBicara,0,1,total,false,[.0001,.0001]);else for(const k of p.klip){cek();const l=lamaKlip(k),m=media[k.dari];
    if(k.suara&&m.suara){let s=await ambilSuara(m,k.mulai,k.sampai);if(s){if(k.cepat!==1)s=ubahTempo(s,k.cepat);pasang(s,a,k.suara/100,l,false,[.004,.004])}}a+=l}
  for(const f of p.sfx)if(f.di<total-.05){const d=ambilSfx(f.nama);pasang({sr:48000,data:[d]},f.di,f.suara/100,Math.min(d.length/48000,total-f.di),false,[.002,.01])}
  if(p.lagu){const m=media[p.lagu.dari],s=await ambilSuara(m,p.lagu.mulai,Math.min(m.lama,p.lagu.mulai+total));if(s)pasang(s,0,p.lagu.suara/100,total,true,[.3,Math.min(1.2,total/3)])}
  return ada?x.startRendering():null;
}
async function kerasnya(m,a,b){ // volume tiap 20 milidetik (dB)
  const jalur=await jalurSuara(m),n=Math.ceil((b-a)/.02),e=new Float64Array(n),j=new Float64Array(n);if(!jalur)return null;
  for await(const{buffer,timestamp}of new(MB().AudioBufferSink)(jalur).buffers(a,b)){const d=buffer.getChannelData(0),sr=buffer.sampleRate;
    for(let i=0;i<d.length;i+=2){const q=Math.floor((timestamp+i/sr-a)/.02);if(q>=0&&q<n){e[q]+=d[i]*d[i];j[q]++}}}
  return Array.from(e,(v,i)=>10*Math.log10(v/(j[i]||1)+1e-9));
}
async function bagianBicara(m,a,b,jeda){ // potongan yang ada suaranya; awal dan akhir kata diberi ruang
  const e=await kerasnya(m,a,b);if(!e)return null;const u=[...e].sort((x,y)=>x-y),bawah=u[Math.floor(u.length*.05)],atas=u[Math.floor(u.length*.9)];
  if(atas-bawah<12)return[[a,b]];
  const batas=Math.max(bawah+5,atas-(atas-bawah)*.62),r=[];
  e.forEach((v,i)=>{if(v<batas)return;const t=a+i*.02,s=r.at(-1);if(s&&t-s[1]<jeda)s[1]=t+.02;else r.push([t,t+.02])});
  return r.filter(s=>s[1]-s[0]>.08).map(([x,y])=>[Math.max(a,x-.1),Math.min(b,y+.2)]);
}

/* ---------- simpan jadi video ---------- */
async function ekspor(p,media,{fps,lapor,batal,pisahOrang}){
  const m=MB(),[W,H]=UKURAN[p.layar],total=panjang(p),cek=()=>{if(batal.aborted)throw Object.assign(Error('Dibatalkan'),{batal:true})};
  if(!self.VideoEncoder)throw Error('Aplikasi ini belum bisa membuat video. Buka halaman ini di Chrome.');
  await siapkanHuruf(p);
  const set={width:W,height:H,bitrate:fps>30?14e6:10e6},vc=await m.getFirstEncodableVideoCodec(['avc','hevc','vp9','av1'],set);
  if(!vc)throw Error('HP ini tidak bisa membuat video 1080p di sini. Coba lewat Chrome.');
  let ac=await m.getFirstEncodableAudioCodec(['aac'],{numberOfChannels:2,sampleRate:48000,bitrate:192e3});
  if(!ac){await new Promise((ya,tidak)=>{const s=document.createElement('script');s.src=self.RINGAN?URL.createObjectURL(new Blob([document.getElementById('aac').textContent.replaceAll('<\\/','</')],{type:'text/javascript'})):'aac.js';s.onload=ya;s.onerror=()=>tidak(Error('Mesin suara gagal dimuat'));document.head.append(s)});MediabunnyAacEncoder.registerAacEncoder();ac='aac'}
  lapor(0,'Menyiapkan suara');const suara=await campur(p,media,cek);cek();
  const kanvas=document.createElement('canvas');kanvas.width=W;kanvas.height=H;const c=kanvas.getContext('2d',{alpha:false});
  const keluar=new m.Output({format:new m.Mp4OutputFormat({fastStart:'in-memory'}),target:new m.BufferTarget()});
  const vs=new m.CanvasSource(kanvas,{codec:vc,bitrate:set.bitrate,keyFrameInterval:2,latencyMode:'quality'});keluar.addVideoTrack(vs,{frameRate:fps});
  let as;if(suara){as=new m.AudioBufferSource({codec:ac,bitrate:192e3});keluar.addAudioTrack(as)}
  const alir=[];
  const pembaca=async(id,waktu)=>{const q=media[id];if(q.jenis==='gambar')return{ambil:async()=>q.gambar,tutup(){}};
    const jalur=await jalurGambar(q),sink=new m.CanvasSink(jalur,{poolSize:4,...(q.w>1920?{width:1920}:{})}),it=sink.canvasesAtTimestamps(waktu);let akhir=null;
    const r={ambil:async()=>{const{value}=await it.next();if(value)akhir={src:value.canvas,w:value.canvas.width,h:value.canvas.height};else if(!akhir){const v=await sink.getCanvas(await jalur.getFirstTimestamp());if(v)akhir={src:v.canvas,w:v.canvas.width,h:v.canvas.height}}return akhir},tutup:()=>it.return?.()};
    alir.push(r);return r};
  try{
    await keluar.start();
    const kirimSuara=as?as.add(suara).then(()=>as.close()):Promise.resolve();kirimSuara.catch(()=>{});
    const N=Math.round(total*fps);let ki=-1,kr=null,bi=-1,br=null,akhirG=null,lalu=null;
    for(let n=0;n<N;n++){cek();const t=n/fps,k=klipDi(p,t);let g=null,b=null;
      if(k){const q=p.klip[k.i];
        if(k.i!==ki){lalu=null;if(akhirG&&q.masuk!=='potong'&&q.masuk!=='hitam'){const s=document.createElement('canvas');s.width=akhirG.w;s.height=akhirG.h;s.getContext('2d').drawImage(akhirG.src,0,0);lalu={q:p.klip[ki],l:lamaKlip(p.klip[ki]),g:{src:s,w:s.width,h:s.height}}}kr?.tutup();ki=k.i;const w=[];for(let f=n;f<N;f++){const e=klipDi(p,f/fps);if(!e||e.i!==ki)break;w.push(Math.min(q.sampai-.001,q.mulai+(f/fps-k.a)*q.cepat))}kr=await pembaca(q.dari,w)}
        g=olah(await kr.ambil(),q);akhirG=g;if(t-k.a>LALU)lalu=null;
        const x=brollDi(p,t);if(x!==bi){br?.tutup();br=null;bi=x;if(x>=0){const s=p.broll[x],w=[];for(let f=n;f<N&&brollDi(p,f/fps)===x;f++)w.push(Math.min(s.mulai+f/fps-s.di,media[s.dari].lama-.05));br=await pembaca(s.dari,w)}}
        if(br)b=await br.ambil()}
      gambar(c,W,H,p,t,g,b,{lalu,orang:g&&pisahOrang&&butuhOrang(p,t)?await pisahOrang(g,t):null});await vs.add(t,1/fps);
      if(n%6===0){lapor(n/N,'Membuat video');await new Promise(r=>setTimeout(r))}}
    vs.close();await kirimSuara;lapor(.99,'Merapikan');await keluar.finalize();
    return{blob:new Blob([keluar.target.buffer],{type:'video/mp4'}),codec:vc,W,H,total};
  }catch(e){await keluar.cancel().catch(()=>{});throw e}
  finally{for(const r of alir)try{r.tutup()}catch{}}
}
