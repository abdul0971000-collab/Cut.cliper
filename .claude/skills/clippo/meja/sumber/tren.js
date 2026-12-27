'use strict';
// Efek per detik, huruf dan template teks, potong/putar klip, perapi suara, irama, bekukan, dan putar mundur.
const acak=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const lapis=[];
function salin(g,i,w,h,saring='none'){const k=lapis[i]??=document.createElement('canvas');w=Math.max(1,Math.round(w));h=Math.max(1,Math.round(h));if(k.width!==w||k.height!==h){k.width=w;k.height=h}const x=k.getContext('2d');x.globalCompositeOperation='copy';x.globalAlpha=1;x.imageSmoothingQuality='high';x.filter=saring;x.drawImage(g,0,0,w,h);x.filter='none';x.globalCompositeOperation='source-over';return k}
function pisahWarna(c,W,H,d){const a=salin(c.canvas,0,W,H);c.fillStyle='#000';c.fillRect(0,0,W,H);['#f00','#0f0','#00f'].forEach((w,i)=>{const k=salin(a,1,W,H),x=k.getContext('2d');x.globalCompositeOperation='multiply';x.fillStyle=w;x.fillRect(0,0,W,H);c.globalCompositeOperation='lighter';c.drawImage(k,(i-1)*d,0)});c.globalCompositeOperation='source-over'}
const perbesar=(c,W,H,z,dx=0,dy=0)=>{const a=salin(c.canvas,0,W,H);c.drawImage(a,W/2-W/2*z+dx,H*.42-H*.42*z+dy,W*z,H*z)};
const samar=(c,W,H,r)=>salin(salin(c.canvas,0,W/4,H/4),1,W/4,H/4,`blur(${Math.max(.3,r/4)}px)`);
// f(c, W, H, u detik berjalan, l lama, k kuat 0-1, a masuk-keluar halus)
const EFEKJ={
  dentum:{n:'Zoom dentum',l:.8,c:.12,f:(c,W,H,u,l,k)=>perbesar(c,W,H,1+.24*k*Math.min(1,u/.07)*Math.exp(-u*4.5))},
  fokus:{n:'Buram ke fokus',l:.8,c:.2,f(c,W,H,u,l,k){const s=1-halus(u/l),r=W*.045*k*s;if(r<.6)return;const b=samar(c,W,H,r);c.globalAlpha=Math.min(1,s*3);c.drawImage(b,0,0,W,H)}},
  kilat:{n:'Kilat',l:.6,c:.12,f(c,W,H,u,l,k){c.globalAlpha=k*Math.min(1,u/.05)*Math.exp(-u*6);c.fillStyle='#fff';c.fillRect(0,0,W,H)}},
  bocor:{n:'Sinar bocor',l:2.5,c:1,f(c,W,H,u,l,k,a){c.globalCompositeOperation='screen';c.globalAlpha=a*k;for(const[w,x,y,r]of[['#ff7a2a',-.05+.35*u/l,.2+.1*Math.sin(u),.75],['#ff3d7a',1.05-.3*u/l,.75,.6]]){const g=c.createRadialGradient(W*x,H*y,0,W*x,H*y,W*r*1.3);g.addColorStop(0,w);g.addColorStop(1,'#000');c.fillStyle=g;c.fillRect(0,0,W,H)}}},
  bokeh:{n:'Lampu bokeh',l:3,c:1.4,f(c,W,H,u,l,k,a){c.globalCompositeOperation='screen';for(let i=0;i<16;i++){const x=W*((acak(i)+u*.03*(acak(i+40)-.5)+1)%1),y=H*((acak(i+20)-u*(.02+.03*acak(i+60))+1)%1),r=W*(.03+.07*acak(i+80));c.globalAlpha=a*k*(.35+.35*Math.sin(u*1.6+i*2)**2);const g=c.createRadialGradient(x,y,r*.55,x,y,r);g.addColorStop(0,['#ffb45e','#ff8f70','#ffd98a'][i%3]);g.addColorStop(1,'#000');c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,7);c.fill()}}},
  tengah:{n:'Fokus tengah',l:3,c:1,f(c,W,H,u,l,k,a){const b=samar(c,W,H,W*.02*k),x=b.getContext('2d'),w=b.width,h=b.height,g=x.createRadialGradient(w/2,h*.42,w*.3,w/2,h*.45,h*.42);g.addColorStop(0,'#000');g.addColorStop(1,'#0000');x.globalCompositeOperation='destination-out';x.fillStyle=g;x.fillRect(0,0,w,h);x.globalCompositeOperation='source-over';c.globalAlpha=a;c.drawImage(b,0,0,W,H)}},
  film:{n:'Film lama',l:3,c:.9,f(c,W,H,u,l,k,a){const n=Math.floor(u*12),b=salin(c.canvas,0,W,H,'grayscale(.55) sepia(.4) contrast(1.08)');c.globalAlpha=a;c.drawImage(b,0,(acak(n)-.5)*H*.003);c.strokeStyle='#fff';c.fillStyle='#1a120c';c.lineWidth=Math.max(1,W*.0016);for(let i=0;i<3;i++)if(acak(n+i*31)>.35){c.globalAlpha=a*k*.35;const x=W*acak(Math.floor(n/3)+i*17);c.beginPath();c.moveTo(x,0);c.lineTo(x+W*.004,H);c.stroke()}for(let i=0;i<7;i++){c.globalAlpha=a*k*.7;c.beginPath();c.ellipse(W*acak(n*7+i),H*acak(n*11+i),W*.002+W*.004*acak(n+i),W*.0015+W*.005*acak(n*3+i),i,0,7);c.fill()}c.globalAlpha=a*k*.07*acak(n+5);c.fillStyle='#000';c.fillRect(0,0,W,H)}},
  kaset:{n:'Kaset lama',l:2.5,c:.9,f(c,W,H,u,l,k,a){pisahWarna(c,W,H,W*.005*k*a);const s=H/320;c.fillStyle='#000';c.globalAlpha=.16*k*a;for(let y=0;y<H;y+=s*2)c.fillRect(0,y,W,s);c.globalAlpha=.3*k*a;c.globalCompositeOperation='screen';const y=H*((u*.35)%1.2-.1),n=Math.floor(u*24);c.drawImage(bintikK,n*37%128,n*53%200,128,24,0,y,W,H*.05)}},
  hitamputih:{n:'Hitam putih',l:2,c:1,f(c,W,H,u,l,k,a){const b=salin(c.canvas,0,W,H,'grayscale(1) contrast(1.12)');c.globalAlpha=a;c.drawImage(b,0,0)}},
  warna:{n:'Warna geser',l:1.2,c:.6,f:(c,W,H,u,l,k,a)=>pisahWarna(c,W,H,W*.014*k*a)},
  glitch:{n:'Glitch',l:.6,c:.3,f(c,W,H,u,l,k){const n=Math.floor(u*12);pisahWarna(c,W,H,W*.02*k*(acak(n)-.3));const b=salin(c.canvas,0,W,H);for(let i=0;i<5;i++){const y=H*acak(n*5+i),h=H*(.01+.05*acak(n*9+i));c.drawImage(b,0,y,W,h,(acak(n*3+i)-.5)*W*.12*k,y,W,h)}}},
  getar:{n:'Getar',l:.5,c:.1,f(c,W,H,u,l,k){const e=k*(1-halus(u/l));perbesar(c,W,H,1+.07*e,W*.022*e*Math.sin(u*46),W*.02*e*Math.cos(u*37))}},
  buka:{n:'Buka layar',l:.8,c:.3,f(c,W,H,u,l){const h=H/2*(1-halus(u/l));c.fillStyle='#000';c.fillRect(0,0,W,h);c.fillRect(0,H-h,W,h)}},
  lingkar:{n:'Buka lingkaran',l:.9,c:.42,f(c,W,H,u,l){c.fillStyle='#000';c.beginPath();c.rect(0,0,W,H);c.closePath();c.moveTo(W/2+Math.hypot(W,H)*.62*halus(u/l),H*.42);c.arc(W/2,H*.42,Math.hypot(W,H)*.62*halus(u/l),0,7,true);c.fill('evenodd')}},
  terang:{n:'Muncul dari gelap',l:.8,c:.3,f(c,W,H,u,l){c.globalAlpha=1-halus(u/l);c.fillStyle='#000';c.fillRect(0,0,W,H)}},
  tiga:{n:'Layar tiga',l:1.6,c:1.2,f(c,W,H,u,l){const b=salin(c.canvas,0,W,H),h=H/3;[1,0,2].forEach((i,n)=>{const m=halus((u-n*.12)/.2);if(m<=0)return;c.globalAlpha=m;c.drawImage(b,0,H*.2,W,h,0,i*h,W,h)});c.globalAlpha=1;c.fillStyle='#fff';c.fillRect(0,h-W*.003,W,W*.006);c.fillRect(0,2*h-W*.003,W,W*.006)}},
  cermin:{n:'Cermin',l:1.5,c:.7,f(c,W,H,u,l,k,a){const b=salin(c.canvas,0,W,H);c.globalAlpha=a;c.translate(W,0);c.scale(-1,1);c.drawImage(b,0,0,W/2,H,0,0,W/2,H)}},
  cepat:{n:'Garis cepat',l:.9,c:.4,f(c,W,H,u,l,k,a){const n=Math.floor(u*12),R=Math.hypot(W,H)/2;c.translate(W/2,H*.42);c.fillStyle='#fff';c.globalAlpha=a*k*.85;for(let i=0;i<46;i++){const s=(i+acak(n+i))/46*2*Math.PI,r=R*(.62+.3*acak(n*3+i)),d=.006+.012*acak(n*7+i);c.beginPath();c.moveTo(Math.cos(s)*r,Math.sin(s)*r);c.lineTo(Math.cos(s-d)*R*1.3,Math.sin(s-d)*R*1.3);c.lineTo(Math.cos(s+d)*R*1.3,Math.sin(s+d)*R*1.3);c.fill()}}},
  neon:{n:'Garis neon',l:2.5,c:1,f(c,W,H,u,l,k,a){const S=Math.min(W,H),p=S*.035;c.lineWidth=S*.008;c.shadowBlur=S*.035*k;for(const[w,o]of[['#ff4fd8',0],['#35e0ff',.5]]){c.strokeStyle=c.shadowColor=w;c.globalAlpha=a;const L=2*(W+H-4*p);c.setLineDash([L*.38,L*.62]);c.lineDashOffset=-L*(u*.18+o);c.beginPath();c.roundRect(p,p,W-2*p,H-2*p,S*.05);c.stroke();c.stroke()}}},
  salju:{n:'Salju',l:3,c:1.5,f(c,W,H,u,l,k,a){c.fillStyle='#fff';for(let i=0;i<70;i++){const r=W*(.002+.006*acak(i+9)),y=((acak(i)+u*(.07+.12*acak(i+9)))%1.06-.03)*H,x=W*((acak(i+100)+.02*Math.sin(u*1.3+i))%1);c.globalAlpha=a*k*(.5+.5*acak(i+3));c.beginPath();c.arc(x,y,r,0,7);c.fill()}}},
  konfeti:{n:'Konfeti',l:2.5,c:1.1,f(c,W,H,u,l,k,a){for(let i=0;i<Math.round(110*k);i++){const y=H*(-.1-.5*acak(i)+u*(.4+.3*acak(i+7)));if(y<-W*.05||y>H)continue;c.save();c.translate(W*(acak(i+50)+.03*Math.sin(u*3+i)),y);c.rotate(u*4*(acak(i+2)-.5)+i);c.globalAlpha=Math.min(1,(l-u)/.4);c.fillStyle=['#ff4b5c','#ffd23f','#35d0ba','#4c8dff','#ff8fd8'][i%5];c.fillRect(-W*.009,-W*.014*Math.cos(u*6+i),W*.018,W*.028*Math.cos(u*6+i));c.restore()}}},
  kembangapi:{n:'Kembang api',l:3,c:.75,f(c,W,H,u,l,k,a){c.globalCompositeOperation='lighter';for(let b=0;b<Math.ceil(l/.55);b++){const v=u-b*.55;if(v<0||v>1.5)continue;const x=W*(b%2?.84+.1*acak(b+1):.06+.12*acak(b+1)),y=H*(.07+.17*acak(b+11)),w=['#ffd23f','#ff5fa2','#5ad1ff','#9dff7a'][b%4];c.fillStyle=w;for(let i=0;i<44;i++){const s=i/44*2*Math.PI+b,r=W*.3*k*(.55+.45*acak(i+b*50))*(1-Math.exp(-v*3.2));for(let j=0;j<4;j++){const f=1-j*.07;c.globalAlpha=Math.max(0,1-v/1.5)**1.5*(1-j*.24);c.beginPath();c.arc(x+Math.cos(s)*r*f,y+Math.sin(s)*r*f+H*.05*v*v,W*.0045*(1-j*.18),0,7);c.fill()}}}}}
};
function efekJalan(c,W,H,p,t){for(const x of p.efekj){const u=t-x.di;if(u<-1e-6||u>=x.lama-1e-6)continue;c.save();EFEKJ[x.nama].f(c,W,H,Math.max(0,u),x.lama,x.kuat/60,Math.max(0,Math.min(1,(u+.03)/.2,(x.lama-u)/.2)));c.restore()}}

/* ---------- potong pinggir, cermin, dan putar gambar klip ---------- */
const olahK=[];
function olah(g,q,i=0){const s=q.pangkas;if(!g||!(q.balik||q.putar||s))return g;const{kiri=0,kanan=0,atas=0,bawah=0}=s||{},sw=g.w*(1-(kiri+kanan)/100),sh=g.h*(1-(atas+bawah)/100),miring=q.putar%180!==0,w=Math.round(miring?sh:sw),h=Math.round(miring?sw:sh),k=olahK[i]??=document.createElement('canvas');if(k.width!==w||k.height!==h){k.width=w;k.height=h}
  const x=k.getContext('2d');x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,w,h);x.translate(w/2,h/2);if(q.balik)x.scale(-1,1);x.rotate(q.putar*Math.PI/180);x.drawImage(g.src,g.w*kiri/100,g.h*atas/100,sw,sh,-sw/2,-sh/2,sw,sh);return{src:k,w,h}}

/* ---------- huruf, gaya, dan template teks ---------- */
const HURUF={tebal:['Tebal','800','Montserrat',1],poster:['Poster','400','Anton',1.08],tegak:['Tegak','400','Bebas Neue',1.24],spidol:['Spidol','400','Permanent Marker',1.02],sambung:['Sambung','400','Pacifico',1],mewah:['Mewah','900','Playfair Display',1.06],komik:['Komik','400','Bangers',1.2],mesintik:['Mesin tik','400','Special Elite',1]};
const hurufnya=(n,uk)=>{const h=HURUF[n]||HURUF.tebal;return`${h[1]} ${uk*h[3]}px "${h[2]}", Montserrat, Figtree, sans-serif`};
const siapkanHuruf=p=>Promise.all([...new Set(['tebal',...p.teks.map(t=>t.huruf)])].map(n=>document.fonts.load(hurufnya(n,60)).catch(()=>{})));
const GAYA={subtitle:58,judul:62,besar:92,stabilo:60,polos:72,neon:84,gelembung:58,label:62,kutip:56,timbul:96};
const WARNA=['','#ffffff','#17101d','#ffe23a','#ff8f70','#ff4b5c','#ff4fd8','#35e0ff','#4cd97b'];
const TEMPLATE={
  'Judul berita':['JUDUL *BERITA*',{gaya:'judul',huruf:'tebal',gerak:'biasa'}],'Label merah':['BARU TAHU',{gaya:'label',huruf:'poster',gerak:'geser'}],'Poster':['POSTER',{gaya:'timbul',huruf:'poster',gerak:'mendarat'}],'Komik':['BOOM!',{gaya:'timbul',huruf:'komik',gerak:'loncat',besar:120}],
  'Kutipan':['Kata *penting*',{gaya:'kutip',huruf:'tebal',gerak:'perkata'}],'Mewah':['Mewah',{gaya:'polos',huruf:'mewah',gerak:'biasa',besar:120}],'Neon':['Neon',{gaya:'neon',huruf:'sambung',gerak:'biasa'}],'Spidol':['Tulis tangan',{gaya:'besar',huruf:'spidol',gerak:'ketik',besar:80}],
  'Mesin tik':['Ceritanya...',{gaya:'stabilo',huruf:'mesintik',gerak:'ketik'}],'Gelembung':['Kok bisa?',{gaya:'gelembung',huruf:'tebal',gerak:'loncat'}],'Tegak':['FOKUS SATU',{gaya:'polos',huruf:'tegak',gerak:'mendarat',besar:130}],'Kuning':['Kata besar',{gaya:'besar',huruf:'tebal',gerak:'loncat'}]};

/* ---------- filter siap pakai ---------- */
const TEMA={Asli:[{},{}],Lembut:[{cahaya:45,hangat:12},{kontras:96}],Cerah:[{cahaya:15},{terang:108,kontras:104,warna:112}],Film:[{bintik:35,pinggir:40,hangat:15},{kontras:106,warna:88}],Hangat:[{hangat:45,pinggir:15},{}],Senja:[{hangat:75,cahaya:25,pinggir:25},{kontras:104,warna:110}],Dingin:[{hangat:-40,pinggir:20},{}],Malam:[{hangat:-60,pinggir:55},{terang:88,kontras:110,warna:85}],Pudar:[{cahaya:20,hangat:10},{terang:108,kontras:82,warna:78}],Tegas:[{pinggir:25},{kontras:122,warna:108}],Retro:[{bintik:45,hangat:35,pinggir:30},{kontras:92,warna:72}],'Hitam putih':[{pinggir:30,bintik:20},{warna:0,kontras:108}]};

/* ---------- perapi suara ---------- */
function saringK(d){ // bobot telinga manusia (ITU-R BS.1770) untuk 48 kHz
  const o=new Float32Array(d.length);let a=0,b=0,e=0,f=0;for(let i=0;i<d.length;i++){const x=d[i],w=x+1.69065929318241*a-.73248077421585*b,y=1.53512485958697*w-2.69169618940638*a+1.19839281085285*b;b=a;a=w;const v=y+1.99004745483398*e-.99007225036621*f;o[i]=v-2*e+f;f=e;e=v}return o}
function kerasLUFS(jalur){const L=jalur.map(saringK),n=L[0].length,B=19200,S=4800,p=[];for(let i=0;i+B<=n;i+=S){let s=0;for(const d of L)for(let j=i;j<i+B;j++)s+=d[j]*d[j];p.push(s/B)}
  const db=x=>-.691+10*Math.log10(x+1e-12),r=a=>a.reduce((x,y)=>x+y,0)/a.length;let k=p.filter(x=>db(x)>-70);if(!k.length)return null;const b=db(r(k))-10;k=k.filter(x=>db(x)>b);return db(r(k))}
function ratakan(jalur,target=-14){const k=kerasLUFS(jalur);if(k===null)return;const g=Math.min(10,10**((target-k)/20)),n=jalur[0].length,B=96,m=Math.ceil(n/B),t=new Float32Array(m+1).fill(1);
  for(let i=0;i<m;i++){let p=0;for(const d of jalur)for(let j=i*B,z=Math.min(n,j+B);j<z;j++)p=Math.max(p,Math.abs(d[j]));t[i]=Math.min(1,.87/(p*g+1e-9))}
  for(let i=m-1;i>=0;i--)t[i]=Math.min(t[i],t[i+1]+.05);for(let i=1;i<=m;i++)t[i]=Math.min(t[i],t[i-1]+.012);for(let i=m-1;i>0;i--)t[i]=Math.min(t[i],t[i-1],1);
  for(const d of jalur)for(let i=0;i<n;i++){const b=i/B|0,f=i/B-b;d[i]*=g*(t[b]*(1-f)+t[b+1]*f)}}
function redamBising(jalur){const n=jalur[0].length,B=960,m=Math.ceil(n/B),e=[];for(let i=0;i<m;i++){let s=0;for(let j=i*B,z=Math.min(n,j+B);j<z;j++)s+=jalur[0][j]**2;e.push(10*Math.log10(s/B+1e-10))}const u=[...e].filter(x=>x>-90).sort((a,b)=>a-b);if(!u.length)return;const dasar=u[u.length*.08|0],atas=u[u.length*.9|0];if(atas-dasar<14)return;
  const g=e.map(x=>-12*(1-halus((x-dasar-3)/9))),r=new Float32Array(m+1);for(let i=0;i<=m;i++){let v=-12;for(let j=Math.max(0,i-2);j<=Math.min(m-1,i+4);j++)v=Math.max(v,g[j]);r[i]=v}for(let i=1;i<=m;i++)r[i]=Math.max(r[i],r[i-1]-1.5);
  for(const d of jalur)for(let i=0;i<n;i++){const b=i/B|0,f=i/B-b;d[i]*=10**((r[b]*(1-f)+r[b+1]*f)/20)}}

/* ---------- irama lagu ---------- */
async function cariIrama(m){const s=await ambilSuara(m,0,Math.min(m.lama,90));if(!s)return null;const d=s.data[0],H=Math.round(s.sr*.01),n=Math.floor(d.length/H),e=new Float32Array(n);let lp=0;const a=1-Math.exp(-2*Math.PI*180/s.sr);
  for(let i=0;i<n;i++){let v=0,w=0;for(let j=i*H;j<i*H+H;j++){lp+=a*(d[j]-lp);v+=lp*lp;w+=d[j]*d[j]}e[i]=Math.log(1+3000*v/H)+.4*Math.log(1+3000*w/H)}
  const f=new Float32Array(n);for(let i=2;i<n;i++)f[i]=Math.max(0,e[i]-e[i-2]);let jum=0;for(const x of f)jum+=x;const rt=jum/n;for(let i=0;i<n;i++)f[i]=Math.max(0,f[i]-rt);
  const skor=(q)=>{const R=Math.max(1,Math.round(q));let baik=0,awal=0;for(let o=0;o<R;o++){let v=0,j=0;for(let x=o;x<n-1;x+=q,j++){const i=Math.round(x);v+=Math.max(f[i],f[i+1]||0,f[i-1]||0)}v/=j;if(v>baik){baik=v;awal=o}}return[baik,awal]};
  let hasil=null;for(let bpm=70;bpm<=165;bpm+=.5){const q=6000/bpm,[v,o]=skor(q),z=v*Math.exp(-.5*(Math.log2(bpm/112)/.75)**2);if(!hasil||z>hasil.z)hasil={z,v,bpm,awal:o/100,jarak:q/100}}
  if(!hasil||hasil.v<rt*1.6)return null;return hasil}

/* ---------- bekukan dan putar mundur ---------- */
async function bekukan(m,t){if(m.gambar)return null;const s=new(MB().CanvasSink)(await jalurGambar(m)),v=await s.getCanvas(t);return new File([await new Promise(r=>v.canvas.toBlob(r,'image/jpeg',.95))],'beku.jpg',{type:'image/jpeg'})}
async function putarMundur(m,a,b,lapor,batal){
  const x=MB(),jalur=await jalurGambar(m),s=Math.min(1,1920/Math.max(m.w,m.h)),w=Math.round(m.w*s/2)*2,h=Math.round(m.h*s/2)*2,vc=await x.getFirstEncodableVideoCodec(['avc','hevc','vp9'],{width:w,height:h,bitrate:14e6});if(!vc)throw Error('HP ini belum bisa memutar mundur video');
  const sink=new x.CanvasSink(jalur,{width:w,height:h,fit:'fill'}),k=document.createElement('canvas');k.width=w;k.height=h;const c=k.getContext('2d',{alpha:false}),out=new x.Output({format:new x.Mp4OutputFormat({fastStart:'in-memory'}),target:new x.BufferTarget()}),vs=new x.CanvasSource(k,{codec:vc,bitrate:14e6,keyFrameInterval:.5,latencyMode:'quality'});out.addVideoTrack(vs,{frameRate:30});
  const N=Math.floor((b-a)*30);try{await out.start();let n=0;for(let z=N;z>0;z-=10){if(batal.aborted){await out.cancel();return null}const i0=Math.max(0,z-10),g=[];for await(const v of sink.canvasesAtTimestamps(Array.from({length:z-i0},(_,i)=>a+(i0+i+.5)/30)))g.push(v?.canvas);
    for(const f of g.reverse()){if(f)c.drawImage(f,0,0);await vs.add(n/30,1/30);n++}lapor(n/N);await new Promise(r=>setTimeout(r))}
    vs.close();await out.finalize();return new File([out.target.buffer],'mundur.mp4',{type:'video/mp4'})}catch(e){await out.cancel().catch(()=>{});throw e}}
