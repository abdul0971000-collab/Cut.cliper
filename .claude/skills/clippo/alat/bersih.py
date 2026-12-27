"""Bersihkan papan tulis: tulisan tempelan hilang, papan diisi dari gambar yang bersih, bayangan hitam digeser ke pinggir. Kamera harus diam.

  from bersih import *
  v, t = muat(FILE, dari, sampai); out, M, papan, B = bersih(v, sudut_papan, x_tulisan); gambar = susun(v, out, M, papan, B)

Satu bidikan kamera sekali jalan, sekitar satu menit untuk 12 detik. Mentah 1280x720, 30 gambar unik per detik. sudut_papan = 4 titik papan di mentah.
"""
import subprocess,numpy as np,cv2
W,H=1280,720; XA,XZ=640,1000; LB=XZ-XA      # bagian yang dikerjakan
E9=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
bl=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def muat(f,a,z):      # gambar unik 30 per detik
    p=subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.4f}','-i',f,'-t',f'{z-a:.4f}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    v=np.frombuffer(p,np.uint8).reshape(-1,H,W,3); s=v[:41,::4,::4,1].astype(int); d=np.abs(np.diff(s,axis=0)).mean((1,2)); g=1 if d[0::2].sum()>d[1::2].sum() else 0
    return v[g::2], a+g/60
def polos_papan(v,papan,x0):      # papan tanpa tangan dan tanpa tulisan: tengah dari contoh yang netral
    s=v[::4].astype(np.float32); mn,mx=s.min(3),s.max(3); x=np.arange(XA,XZ)[None,None]; ok=(mx-mn<4+.12*mx)&(mn>14)&~((mn>205)&(x>=x0)); ok=np.stack([cv2.erode(k.astype(np.uint8),E9(7)) for k in ok])>0
    s[~ok]=np.nan; o=np.empty((H,LB,3),np.float32)
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore')
        for y in range(0,H,90): o[y:y+90]=np.nanpercentile(s[:,y:y+90],62,axis=0)
    k=np.isnan(o[...,0]); o[k]=0; w=(~k&papan).astype(np.float32); isi=np.dstack([bl(o[...,i]*w,18) for i in range(3)])/np.maximum(bl(w,18),1e-3)[...,None]; o[k]=isi[k]; return o
def dasar(acu,papan):      # terang papan tanpa coretan: bidang halus, sisa tangan dan bayangannya tidak ikut
    c=cv2.morphologyEx(bl(acu,1),cv2.MORPH_CLOSE,E9(41)); m=cv2.erode(papan.astype(np.uint8),E9(9))>0; yy,xx=np.nonzero(m); g=slice(None,None,23); yy,xx=yy[g],xx[g]
    def suku(x,y): u,v=x/LB*2-1,y/H*2-1; return np.stack([np.cos(i*np.arccos(np.clip(u,-1,1)))*np.cos(j*np.arccos(np.clip(v,-1,1))) for i in range(8) for j in range(4)],-1)
    X=suku(xx.astype(np.float64),yy.astype(np.float64)); o=np.empty((H,LB,3),np.float32); Y,Z=np.mgrid[0:H,0:LB]; XX=suku(Z.ravel().astype(np.float64),Y.ravel().astype(np.float64))
    for i in range(3):
        t=np.log(c[yy,xx,i]+2.); w=np.ones_like(t)
        for _ in range(9): k=np.linalg.lstsq(X*w[:,None],t*w,rcond=None)[0]; e=t-X@k; q=max(.02,1.48*np.median(np.abs(e))); w=np.sqrt(np.where(e<0,1/(1+(e/q)**4),1/(1+(e/(2*q))**4)))
        o[...,i]=np.exp((XX@k).reshape(H,LB))-2
    return np.maximum(o,1)
def pinjam_tangan(vv,D,ada,papan):      # tulisan yang menimpa tangan: jari yang tertutup diambil dari gambar sebelum dan sesudahnya, digeser mengikuti tangannya
    N=len(vv); besar=[cv2.dilate(a.astype(np.uint8),E9(15))>0 for a in ada]; luas=np.array([a.sum() for a in ada]); utuh=[luas[i]>800 and not (D[i]&besar[i]).any() for i in range(N)]; hasil={}
    for i in range(N):
        if utuh[i] or luas[i]<300 or not (D[i]&papan).any(): continue
        ref=[r for r in (next((j for j in range(i-1,max(-1,i-60),-1) if utuh[j]),None),next((j for j in range(i+1,min(N,i+60)) if utuh[j]),None)) if r is not None]; L=[]
        for r in ref:
            boleh=((cv2.dilate(ada[i].astype(np.uint8),E9(9))>0)&~D[i]).astype(np.uint8)*255; w=np.eye(2,3,dtype=np.float32)
            if (boleh>0).sum()>600:
                try: _,w=cv2.findTransformECC(vv[r][...,2],vv[i][...,2],w,cv2.MOTION_EUCLIDEAN,(3,60,1e-4),boleh,5)
                except cv2.error: w=np.eye(2,3,dtype=np.float32)
                if np.abs(w-np.eye(2,3))[:,2].max()>60: w=np.eye(2,3,dtype=np.float32)
            t=lambda q:cv2.warpAffine(q,w,(LB,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=(t(ada[r].astype(np.float32))>.5)&~D[i]; n=ada[i]&~D[i]
            if (q&n).sum()<.72*(q|n).sum(): continue      # posenya beda, jangan ditempel
            L.append((abs(i-r),t(vv[r].astype(np.float32)),t(bl(cv2.dilate(ada[r].astype(np.uint8),E9(9)).astype(np.float32),2.2))))
        if not L: continue
        if len(L)==2: k=L[1][0]/(L[0][0]+L[1][0]); h=L[0][1]*k+L[1][1]*(1-k); g=L[0][2]*k+L[1][2]*(1-k)
        else: _,h,g=L[0]
        if not (D[i]&(g>.3)).any(): continue
        hasil[i]=(h,g,bl(cv2.dilate((D[i]&papan).astype(np.uint8),E9(5)).astype(np.float32),1.5))
    return hasil
def bersih(v,poli,x0,jeda=10,hiruk=4):
    q=np.zeros((H,W),np.uint8); cv2.fillPoly(q,[np.array(poli,np.int32)],255); papan=q[:,XA:XZ]>0; vv=v[:,:,XA:XZ]; N=len(v); acu=polos_papan(vv,papan,x0); B=dasar(acu,papan); L=B.mean(2); A=bl(acu,1.2); T=[]
    for x in vv:
        f=x.astype(np.float32); mn=f.min(2); r=(f[...,2]>95)&(f[...,2]>1.8*np.maximum(f[...,0],f[...,1])); m=((mn>L*1.2+10)&(f.max(2)-mn<40))|r; m[:,:x0-XA]=False; m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); T.append(m)
    T=np.stack(T); mx=lambda i,h:T[max(0,i-h):i+h+1].max(0); D=np.stack([cv2.dilate(mx(i,2),E9(9)) for i in range(N)])>0; DL=np.stack([cv2.dilate(mx(i,hiruk+2),E9(25)) for i in range(N)])>0; ada=np.zeros((N,H,LB),bool); U=np.zeros_like(ada); G=np.zeros_like(ada)
    for i,x in enumerate(vv):
        f=bl(x,1.2).astype(np.float32); d=(((np.abs(f-A).max(2)>np.maximum(9,.14*L))&(np.abs(f-B).max(2)>np.maximum(8,.12*L)))|(f[...,2]-f[...,0]>np.maximum(14,.12*L)))&papan&~D[i]; m=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,E9(9)); n,l,s,_=cv2.connectedComponentsWithStats(m)
        for j in range(1,n):
            if s[j,4]<=250: continue
            k=l==j; h=f[k]; polosan=np.median(h.mean(1)-L[k])>0 and np.median(h[:,2]-h[:,0])<.1*np.median(L[k])      # papan kosong yang cuma lebih terang, bukan tangan
            if not polosan and not (s[j,4]<1500 and DL[i][k].mean()>.45): ada[i]|=k
        t=D[i]&papan
        if t.any() and ada[i].any(): w=(~t&papan).astype(np.float32); aw=ada[i]*w; U[i]=t&((bl(aw,6)+.02*bl(aw,20))/np.maximum(bl(w,6)+.02*bl(w,20),1e-5)>.5)
        G[i]=cv2.dilate((ada[i]|U[i]).astype(np.uint8),E9(9))>0
    K=-(-N//jeda); S=np.zeros((K,H,LB,3),np.float32); C=np.zeros((K,H,LB),np.float32)
    for i in range(N): b=(papan&~DL[i]&~(cv2.dilate(G[i].astype(np.uint8),E9(9))>0)); S[i//jeda]+=vv[i]*b[...,None]; C[i//jeda]+=b
    plat=[]; dalam=np.clip((cv2.distanceTransform(papan.astype(np.uint8),cv2.DIST_L2,5)-12)/10,0,1)[...,None]
    for k in range(K):
        s=S[k].copy(); c=C[k].copy()
        for r in range(1,K):
            k2=(c<8).astype(np.float32)
            if not k2.any(): break
            for j in (k-r,k+r):
                if 0<=j<K: s+=S[j]*k2[...,None]; c+=C[j]*k2
        p=s/np.maximum(c,1)[...,None]; kos=(c==0)&papan; p=np.where(kos[...,None],acu,p); e=(p-B)/np.maximum(L,6)[...,None]; q=cv2.dilate(np.clip((np.abs(bl(e,.7)).max(2)-.05)/.09,0,1),E9(3)); w=B+(p-B)*bl(q,.8)[...,None]
        r=np.where(papan[...,None],np.minimum(p,B)/B,1).astype(np.float32); r=r/np.maximum(cv2.morphologyEx(bl(r,.8),cv2.MORPH_CLOSE,E9(19)),.05); q=cv2.dilate(np.clip((1-bl(r,.7).min(2)-.05)/.07,0,1),E9(3)); t=B*(1-(1-np.minimum(r,1))*bl(q,.8)[...,None]); plat.append(w*(1-dalam)+t*dalam)      # coretan spidol tipis dan lebih gelap; noda terang dan bayangan lebar dibuang
    tepi=bl(cv2.erode(papan.astype(np.uint8),E9(5)).astype(np.float32),1.5); out=[]; M=[]
    tangan=pinjam_tangan(vv,D,ada,papan)
    for i,x in enumerate(vv):
        u=(i+.5)/jeda-.5; a=int(np.floor(u)); w=u-a; p=plat[np.clip(a,0,K-1)]*(1-w)+plat[np.clip(a+1,0,K-1)]*w; f=x.astype(np.float32); t=U[i]
        if t.any(): g=np.where((D[i]&~t&papan)[...,None],p,f); f=cv2.inpaint(np.clip(g,0,255).astype(np.uint8),cv2.dilate(t.astype(np.uint8),E9(3)),4,cv2.INPAINT_TELEA).astype(np.float32)
        g=bl(G[i].astype(np.float32),2.2); g=np.where(D[i]&~(cv2.dilate(U[i].astype(np.uint8),E9(5))>0)&~ada[i],0,g)
        if i in tangan: h,gh,di=tangan[i]; f=f*(1-di[...,None])+h*di[...,None]; g=g*(1-di)+gh*di
        m=tepi*(1-g); M.append(m); out.append(f*(1-m[...,None])+p*m[...,None])
    return out,M,papan,B
def terang(papan,B,kiri=186.,kanan=150.,batas=5.):      # kebalikan bayangan hitam: (untuk papan, untuk tangan)
    L=B.mean(2); x=np.arange(XA,XZ,dtype=np.float32)[None]; g=np.clip((kiri+(kanan-kiri)*np.clip((x-690)/270,0,1))/np.maximum(L,4),1,batas).astype(np.float32); w=papan.astype(np.float32); s=np.maximum(bl(w,22),1e-3); d=1+(bl(g*w,22)/s-1)*np.clip(bl(w,22)*2,0,1); return g,np.where(papan,np.minimum(d,2.6),np.minimum(d,1.7))
def tutup_tepi(kanan=(860,945),bawah=(500,660),atas=(0,26),gelap=(.25,.22,.55)):      # hitamnya cuma di pinggir
    h=lambda u:np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)); x=np.arange(W,dtype=np.float32)[None]; y=np.arange(H,dtype=np.float32)[:,None]
    return (1-(1-gelap[0])*h((x-kanan[0])/(kanan[1]-kanan[0])))*(1-(1-gelap[1])*h((y-bawah[0])/(bawah[1]-bawah[0])))*(1-(1-gelap[2])*h((atas[1]-y)/(atas[1]-atas[0])))
def susun(v,out,M,papan,B):
    g,d=terang(papan,B); t=tutup_tepi()[...,None]
    for x,o,m in zip(v,out,M): f=x.astype(np.float32); f[:,XA:XZ]=o*(g*m+d*(1-m))[...,None]; yield np.clip(f*t,0,255).astype(np.uint8)
