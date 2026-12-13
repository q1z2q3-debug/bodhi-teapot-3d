# -*- coding: utf-8 -*-
"""圖53 → 數學輪廓分析（v8.1）

公式/工具：
  ① 形態學膨脹 + cv2.findContours(RETR_EXTERNAL) 取三視真實外輪廓（含角間凹口）
  ② 弧長參數化 s∈[0,L)，等距重採樣 N=512
  ③ 複數輪廓 z(s)=x(s)+i·y(s) 的 DFT → Fourier Descriptor c_k；
     低通保留 K 階重建 ẑ(s)=Σ_{|k|<K} c_k e^{2πiks/L}（等價譜截斷 Tikhonov 正則）
  ④ 橢圓傅里葉描述子 EFD：dx/dt、dy/dt 的 a_n,b_n,c_n,d_n 與諧波功率
  ⑤ 離散曲率 κ_i=|T_{i+1}−T_{i−1}|/(2Δs)，T=dz/ds 單位切向 → 自動檢出形制關鍵點
  ⑥ PCA 主軸（輪廓點協方差特徵值）
輸出：輪廓_圖53.json（unit 座標）、三張疊加圖、公式清單
"""
import os, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = '/data/inputs/CMP_20261210115815364_ac424694.png'
PX   = 243.0          # 半頭徑 px = 1 unit
Y1330= 1330.0         # 腳底基準
N    = 512            # 弧長等距重採樣點數
K    = 28             # Fourier 保留階數

im = np.array(Image.open(SRC).convert('RGB')).astype(np.int16)
R,G,B = im[:,:,0],im[:,:,1],im[:,:,2]
blue = ((B-R>28)&(B>120)&(G<R+70)&(B>G+8)).astype(np.uint8)*255

VIEWS = [
 ('front', 80,  880,   460.0),
 ('side',  980, 1680, 1271.5),
 ('back',  1700,2540, 2106.5),
]

def resample_by_arclength(pts, n=N):
    """等弧長重採樣：s_k = k·L/n，線性插值。"""
    p = np.asarray(pts, float)
    d = np.roll(p,-1,axis=0)-p
    L = np.hypot(d[:,0],d[:,1]).cumsum(); L=np.r_[0.0,L]
    total=L[-1]; s=np.linspace(0,total,n,endpoint=False)
    out=np.empty((n,2))
    for j in range(2): out[:,j]=np.interp(s,L,np.r_[p[:,j],p[0,j]])
    return out,total

def fd_analysis(z, keep=K):
    """複數輪廓 DFT → 低通重建；回傳係數、重建點、誤差(px)、諧波功率。"""
    c=np.fft.fft(z)/len(z); n=len(z)
    kk=np.fft.fftfreq(n)*n
    cm=c.copy(); cm[np.abs(kk)>=keep]=0
    zh=np.fft.ifft(cm)*n
    err=float(np.mean(np.hypot(zh.real-z.real,zh.imag-z.imag)))
    power=[float(abs(c[k])**2+abs(c[-k])**2) for k in range(1,11)]
    return c,zh,err,power

def efd(p, nh=10):
    """橢圓傅里葉描述子：dx/dt,dy/dt 展開到 nh 階。"""
    d=np.roll(p,-1,axis=0)-p
    t=np.arange(len(p)); n=len(p)
    out=[]
    for k in range(1,nh+1):
        a=2/n*np.sum(d[:,0]*np.cos(2*np.pi*k*t/n))
        b=2/n*np.sum(d[:,0]*np.sin(2*np.pi*k*t/n))
        c=2/n*np.sum(d[:,1]*np.cos(2*np.pi*k*t/n))
        e=2/n*np.sum(d[:,1]*np.sin(2*np.pi*k*t/n))
        out.append({'n':k,'a':float(a),'b':float(b),'c':float(c),'d':float(e),
                    'power':float(a*a+b*b+c*c+e*e)})
    return out

def curvature(p):
    """離散曲率 κ_i=|T_{i+1}−T_{i−1}|/(2Δs)；T 為單位切向。"""
    n=len(p); ds=np.hypot(*(np.roll(p,-1,axis=0)-p).T).mean()
    T=np.roll(p,-1,axis=0)-np.roll(p,1,axis=0)
    T/= (np.hypot(T[:,0],T[:,1])[:,None]+1e-9)
    dT=np.roll(T,-1,axis=0)-np.roll(T,1,axis=0)
    k=np.hypot(dT[:,0],dT[:,1])/(2*ds+1e-9)
    return k,ds

def key_points(p,k,minsep=18,topn=14):
    """曲率局部極大 + 非極大抑制 → 自動檢出耳尖／角頂／腰等形制關鍵點。"""
    order=np.argsort(-k); picked=[]
    for i in order:
        if all(min((i-j)%len(k),(j-i)%len(k))>minsep for j in picked):
            picked.append(int(i))
        if len(picked)>=topn:break
    return [{'s':round(i/len(k),4),'x':round(float(p[i,0]),2),
             'y':round(float(p[i,1]),2),'kappa':round(float(k[i]),4)} for i in picked]

OUT={'pxPerUnit':PX,'yFootPx':Y1330,'N':N,'K':K,'views':{},
     'formulas':[
      'z(s)=x(s)+i y(s),  s∈[0,L) 弧長參數',
      'c_k = (1/N) Σ z_j e^{−2πikj/N}  (DFT)',
      'ẑ_j = N·Σ_{|k|<K} c_k e^{2πikj/N}  (譜截斷／Tikhonov 等價)',
      'EFD: dx/dt = Σ(a_n cos nθ + b_n sin nθ), dy/dt = Σ(c_n cos nθ + d_n sin nθ)',
      'κ_i = |T_{i+1}−T_{i−1}| / (2Δs),  T = dz/ds / |dz/ds|',
      'PCA: Cov(X) v = λ v',
      '球諧 l≤2 / STF 張量: r(d)=1+Q_ij d_i d_j (Q 對稱無跡)',
      'Euler–Bernoulli 彈性桿: E=∫(EI κ²/2 + ρ g y) ds',
      'Rotation-Minimizing Frame: 平行輸運 dN/ds = −(T·N′) T',
      'Chamfer: d(A,B)=mean_a min_b‖a−b‖ + mean_b min_a‖a−b‖',
      'Tikhonov 正則最小二乘: min ‖Aq−b‖² + λ‖q‖²',
     ]}

for name,x0,x1,cx in VIEWS:
    crop=blue[40:1400,x0:x1]
    # 膨脹讓細線連通，取最外層輪廓（含兩角之間的凹口，不被填平）
    dil=cv2.dilate(crop,np.ones((5,5),np.uint8),iterations=2)
    cnts,_=cv2.findContours(dil,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cnts,key=cv2.contourArea)[:,0,:].astype(float)
    c[:,0]+=x0;c[:,1]+=40
    # 收縮 2px 補償膨脹
    cen=c.mean(axis=0); d=c-cen; d/=(np.hypot(d[:,0],d[:,1])[:,None]+1e-9)
    c=c-d*4.0
    rs,L=resample_by_arclength(c,N)
    z=rs[:,0]+1j*rs[:,1]
    coef,zh,err,power=fd_analysis(z,K)
    ef=efd(rs,10)
    k,ds=curvature(rs)
    kp=key_points(rs,k)
    # unit 座標（模型同系）
    U=np.column_stack([(rs[:,0]-cx)/PX,(Y1330-rs[:,1])/PX])
    # PCA
    cov=np.cov(U.T); ev=np.linalg.eigvalsh(cov)
    bbox={'xmin':float(U[:,0].min()),'xmax':float(U[:,0].max()),
          'ymin':float(U[:,1].min()),'ymax':float(U[:,1].max())}
    OUT['views'][name]={
      'centerPx':cx,'contourPxLen':float(L),'nRaw':int(len(c)),
      'fourierK':K,'fourierErrPx':round(err,3),
      'harmonicPower':[round(v,4) for v in power],
      'efd':ef,'curvatureKeys':kp,
      'pcaEigen':[round(float(v),5) for v in ev],
      'bbox':bbox,
      'silhouetteUnit':[[round(float(a),4),round(float(b),4)] for a,b in U[::2]],  # 256點
      'smoothUnit':[[round(float((zh.real[i]-cx)/PX),4),
                     round(float((Y1330-zh.imag[i])/PX),4)] for i in range(0,N,2)],
    }
    # 疊加圖：原稿裁圖 + 原始輪廓(藍) + Fourier 重建(紅) + 曲率關鍵點(黃)
    base=Image.fromarray(im[40:1400,x0:x1].astype(np.uint8)).convert('RGB')
    dr=ImageDraw.Draw(base)
    rr=np.column_stack([rs[:,0]-x0,rs[:,1]-40]); zz=np.column_stack([zh.real-x0,zh.imag-40])
    dr.line([tuple(q) for q in rr]+[tuple(rr[0])],fill=(0,140,255),width=2)
    dr.line([tuple(q) for q in zz]+[tuple(zz[0])],fill=(255,40,40),width=2)
    for q in kp:
        px,py=q['x']-x0,q['y']-40
        dr.ellipse((px-5,py-5,px+5,py+5),fill=(255,210,0),outline=(120,80,0))
    base.save(os.path.join(HERE,'m01_%s_傅里叶轮廓.png'%name))
    print('✓',name,'原始點',len(c),'周長 %.0fpx'%L,'K=%d 重建誤差 %.3fpx'%(K,err),
          'PCA',np.round(ev,4),'bbox',{k:round(v,3) for k,v in bbox.items()})

with open(os.path.join(HERE,'轮廓_图53.json'),'w',encoding='utf-8') as f:
    json.dump(OUT,f,ensure_ascii=False,separators=(',',':'))
print('✓ 轮廓_图53.json')
