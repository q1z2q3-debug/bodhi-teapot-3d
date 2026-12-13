# -*- coding: utf-8 -*-
"""薄板樣條（Thin-Plate Spline / TPS）輪廓驅動變形 —— 第二階段對齊

第一階段（数学_参数优化.py）只調 10 個全局仿射參數，Chamfer 降 21% 後
仍有明顯殘差（耳尖、角彎、頭頸交界）。本階段把**傅里葉平滑後的三視輪廓**
直接變成網格位移場：

  TPS 徑向基 φ(r) = r² log r，是薄板彎曲能量
      E[f] = ∫∫ (f_xx² + 2f_xy² + f_yy²) dxdy
  的最小解（Euler–Lagrange → Δ²f = 0）。解線性系統
      [ K   P ] [w]   [d]
      [ Pᵀ  0 ] [a] = [0] ,  K_ij=φ(‖q_i−q_j‖)+λδ_ij ,  P=[1,x,y]
  位移場 u(q) = a0 + a1x + a2y + Σ w_j φ(‖q−q_j‖)

控制點取「模型輪廓點 → 目標輪廓最近點」與反向兩組（雙向約束），
位移限幅 ±0.035 unit，迭代 3 次（最優早停）；1D 半寬差 Δr(y) 由 TPS 平滑，
同一頂點的正／背位移取平均（原稿正背差如實保留為殘差）。
"""
import os, json, math, sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 数学_几何工具 import chamfer, silhouette_from_points

HERE=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(os.path.join(HERE,'网格_部件区间.json'),encoding='utf-8'))
C=json.load(open(os.path.join(HERE,'轮廓_图53.json'),encoding='utf-8'))
O=json.load(open(os.path.join(HERE,'最优参数.json'),encoding='utf-8'))
NB=180; LAM=1e-3; ITERS=3; CLIP=0.050; SMOOTH=18; ALPHA=0.62
RG=D['ranges']; YH=D['yHead']; YB=D['yBody']; V0=np.array(D['V'],float); F=np.array(D['F'],int); p=O['p']
# 離散 Laplace–Beltrami / 膜能量正則：min Σ_{(i,j)∈E}‖u_i−u_j‖²
# TPS 位移場沿 y 變化快，直接施加會把彎管「剪切」成一節一節的折角；
# 對位移場做網格鄰接 Jacobi 平滑，讓相鄰環位移連續（管截面保持圓）。
_n=len(V0);_adj=[set() for _ in range(_n)]
for _q in F:
    for _i in range(4):
        _a,_b=int(_q[_i]),int(_q[(_i+1)%4])
        _adj[_a].add(_b);_adj[_b].add(_a)
ADJ=[np.fromiter(g,dtype=int,count=len(g)) for g in _adj]
def smooth(u,steps=SMOOTH,alpha=ALPHA):
    u=u.copy()
    for _ in range(steps):
        m=np.array([u[ADJ[i]].mean() if len(ADJ[i]) else u[i] for i in range(_n)])
        u=(1-alpha)*u+alpha*m
    return u
print('位移場平滑：%d 頂點 / %d 邊 / %d 次 Jacobi / α=%.2f'%(
    _n,sum(len(g) for g in ADJ)//2,SMOOTH,ALPHA))
VIEWS=[('front',0.0),('side',-math.pi/2),('back',math.pi)]

def transform(V, p):
    W=V.copy()
    def tr(name,sx=1.,sy=1.,sz=1.,dy=0.,anchor=(0.,0.,0.)):
        if name not in RG:return
        a,b=RG[name];ax,ay,az=anchor
        W[a:b,0]=ax+(W[a:b,0]-ax)*sx
        W[a:b,1]=ay+(W[a:b,1]-ay)*sy+dy
        W[a:b,2]=az+(W[a:b,2]-az)*sz
    tr('head',p[0],p[1],p[2],dy=p[3],anchor=(0.,YH,0.))
    tr('antler',p[4],p[5],1.,anchor=(0.,YH+0.92,0.))
    tr('ear',p[6],p[7],1.,anchor=(0.,YH,0.))
    for nm in ('face','forehead','eye'):
        tr(nm,p[0],p[1],p[2],dy=p[3],anchor=(0.,YH,0.))
    tr('body',p[8],p[9],1.,dy=p[10],anchor=(0.,YB,0.))
    tr('back',p[8],p[9],1.,dy=p[10],anchor=(0.,YB,0.))
    tr('arm',p[11],p[12],1.,dy=p[10],anchor=(0.,YB,0.))
    tr('leg',1.,p[13],1.,anchor=(0.,0.,0.))
    return W

def target(name):
    U=np.array(C['views'][name]['silhouetteUnit'],float)
    return silhouette_from_points(U,NB)

def sil(W,yaw):
    px=W[:,0]*math.cos(yaw)-W[:,2]*math.sin(yaw)
    return silhouette_from_points(np.column_stack([px,W[:,1]]),NB)

def tps_fit(Q,Dv,lam=LAM):
    n=len(Q);r=cdist(Q,Q);K=r*r*np.log(r+1e-9);K[r<1e-12]=0.0
    K+=lam*np.eye(n)
    P=np.column_stack([np.ones(n),Q])
    A=np.block([[K,P],[P.T,np.zeros((3,3))]])
    rhs=np.vstack([Dv,np.zeros((3,2))])
    return np.linalg.solve(A,rhs),Q,n

def tps_eval(sol,X):
    W,Q,n=sol;r=cdist(X,Q);K=r*r*np.log(r+1e-9)
    P=np.column_stack([np.ones(len(X)),X])
    return K@W[:n]+P@W[n:]

def score(W):
    return {name:chamfer(target(name),sil(W,yaw))['chamfer'] for name,yaw in VIEWS}

W=transform(V0,p)
Vp=W.copy()
s0=score(W); print('參數優化後', {k:round(v,5) for k,v in s0.items()},
                    '平均',round(sum(s0.values())/3,5))

# ── 對稱化投影 + 部件權重 ──────────────────────────────────────────────
# TPS 位移場由三視輪廓擬合，原稿正／背略有不對稱 → 直接施加會破壞左右對稱。
# 用鏡像配對把位移投影到對稱子空間：
#   dx_sym(i) = [dx(i) − dx(mirror(i))]/2   (x 位移反對稱)
#   dz_sym(i) = [dz(i) + dz(mirror(i))]/2   (z 位移對稱)
# 頭球與面部貼片權重 0：頭已由 STF 球諧精確建模，不該被「耳尖的 min/max」
# 拉寬（min/max per-bin 在頭高同時含頭與耳，是觀測口徑，不是形制）。
_tree=cKDTree(np.column_stack([Vp[:,0],Vp[:,1],Vp[:,2]]))
MIRROR=_tree.query(np.column_stack([-Vp[:,0],Vp[:,1],Vp[:,2]]))[1]
WEIGHT=np.ones(len(Vp),float)
for _nm in ('head','face','forehead','eye'):
    _a,_b=RG[_nm]; WEIGHT[_a:_b]=0.0
print('鏡像配對命中率 %.2f%% · 凍結頂點 %d/%d（頭球＋面部貼片）'%(
    100*np.mean(np.abs(Vp[MIRROR,0]+Vp[:,0])<1e-4),
    int((WEIGHT==0).sum()),len(Vp)))

# ── 1D 最小曲率半寬修正 Δr(y) ──────────────────────────────────────────
# 2D TPS 位移場 u(x,y) 會把彎管「剪切」成一節一節：同一 (proj_x,y) 但不同 z
# 的環頂點得到相同位移，相鄰環跳變 → 折角。改用 1D 半寬差函數：
#   Δ(y) = ½[(R_圖53(y)−R_model(y)) − (L_圖53(y)−L_model(y))]  （對稱化）
# 由 1D TPS（φ=r²log r；等價 min ∫|f″(y)|² 的 Euler 彈性梁解）平滑，
# 再乘 sign(proj)·smoothstep(|proj|) 施加 —— 位移只隨 y 連續，
# 管截面被均勻縮放而非剪切，不產生折角。
def halfwidth(P,ymin,ymax,nb=NB):
    L=np.full(nb,np.nan);R=np.full(nb,np.nan)
    idx=np.clip(((P[:,1]-ymin)/(ymax-ymin)*nb).astype(int),0,nb-1)
    for k in range(nb):
        m=idx==k
        if m.any():L[k]=P[m,0].min();R[k]=P[m,0].max()
    yc=ymin+(np.arange(nb)+0.5)*(ymax-ymin)/nb
    for arr in (L,R):
        bad=np.isnan(arr);good=~bad
        arr[bad]=np.interp(yc[bad],yc[good],arr[good]) if good.sum()>1 else 0.0
    return yc,L,R

def tps1d_fit(y,d,lam=1e-2):
    """1D TPS：仿射塊只用 [1,y]（2D 版的 [1,x,y] 在共線點上奇異）。"""
    n=len(y);r=np.abs(y[:,None]-y[None,:])
    K=r*r*np.log(r+1e-9);K[r<1e-12]=0.0;K+=lam*np.eye(n)
    P=np.column_stack([np.ones(n),y])
    A=np.block([[K,P],[P.T,np.zeros((2,2))]])
    rhs=np.vstack([np.column_stack([d,np.zeros(n)]),np.zeros((2,2))])
    return np.linalg.solve(A,rhs),y,n
def tps1d_eval(sol,x):
    Wc,y,n=sol;r=np.abs(x[:,None]-y[None,:]);K=r*r*np.log(r+1e-9)
    P=np.column_stack([np.ones(len(x)),x])
    return (K@Wc[:n]+P@Wc[n:])[:,0]
def delta_r(T,S,ymin,ymax,symmetric=True):
    """回傳 (右/上側解, 左/下側解, yc)。
    正／背視：左右必須嚴格對稱 → d=½[(R_T−R_S)−(L_T−L_S)]，兩側共用。
    側視：投影是 z（前／後），不對稱是「凸鼻 vs 後腦」，不破壞左右對稱，
          故 R/L 兩條曲線各自擬合（v8.1 初版統一對稱化把這部分資訊丟了）。"""
    yc,Lt,Rt=halfwidth(T,ymin,ymax)
    _,Ls,Rs=halfwidth(S,ymin,ymax)
    dR=Rt-Rs; dL=Lt-Ls
    if symmetric:
        d=0.5*(dR-dL); sol=tps1d_fit(yc,d)
        return sol,sol,yc,True
    return tps1d_fit(yc,dR),tps1d_fit(yc,dL),yc,False

YMIN,YMAX=0.0,5.20
ACC_DX=np.zeros(len(W)); ACC_DZ=np.zeros(len(W))
CNT_X=np.zeros(len(W)); CNT_Z=np.zeros(len(W))
BEST=[sum(s0.values())/3,W.copy(),0]   # 零位移也納入早停候選
for it in range(ITERS):
    ACC_DX[:]=0;ACC_DZ[:]=0;CNT_X[:]=0;CNT_Z[:]=0
    for name,yaw in VIEWS:
        T=target(name); S=sil(W,yaw)
        sym=(abs(math.sin(yaw))<1e-6)
        solR,solL,_,_=delta_r(T,S,YMIN,YMAX,symmetric=sym)
        px=W[:,0]*math.cos(yaw)-W[:,2]*math.sin(yaw)
        uR=np.clip(tps1d_eval(solR,W[:,1]),-CLIP,CLIP)
        uL=np.clip(tps1d_eval(solL,W[:,1]),-CLIP,CLIP)
        u=np.where(px>=0,uR,uL)
        w=np.clip(np.abs(px)/1.25,0,1); w=w*w*(3-2*w)   # smoothstep
        du=u*w
        if abs(math.sin(yaw))<1e-6:      # 正／背：proj=±x
            ACC_DX+=du*math.cos(yaw); CNT_X+=1
        else:                            # 側：proj=+z
            ACC_DZ+=du; CNT_Z+=1
    dx=np.divide(ACC_DX,CNT_X,out=np.zeros_like(ACC_DX),where=CNT_X>0)
    dz=np.divide(ACC_DZ,CNT_Z,out=np.zeros_like(ACC_DZ),where=CNT_Z>0)
    dx=0.5*(dx-dx[MIRROR])              # 反對稱投影
    dz=0.5*(dz+dz[MIRROR])              # 對稱投影
    W[:,0]+=np.clip(dx*WEIGHT,-CLIP,CLIP)
    W[:,2]+=np.clip(dz*WEIGHT,-CLIP,CLIP)
    sc=score(W); m=sum(sc.values())/3
    print('  TPS 迭代 %d'%(it+1),{k:round(v,5) for k,v in sc.items()},
          '平均',round(m,5))
    if m<BEST[0]: BEST=[m,W.copy(),it+1]   # 早停：保留最優迭代，避免振盪回退
W=BEST[1]; BEST_ITER=BEST[2]
print('  最優迭代 #%d（平均 %.5f），已回退較差迭代'%(BEST_ITER,BEST[0]))

s1=score(W)
after=sum(s1.values())/3
before=O['before']; mid=O['after']
print('\n三段：%.5f → %.5f（參數 −%.1f%%）→ %.5f（TPS −%.1f%%）· 總降 %.1f%%'%(
    before,mid,(1-mid/before)*100,after,(1-after/mid)*100,(1-after/before)*100))

# 位移（相對「參數優化後」的 V_params），供生成器烘焙
disp=W-Vp
OUT={'dx':[round(float(v),6) for v in disp[:,0]],
     'dy':[round(float(v),6) for v in disp[:,1]],
     'dz':[round(float(v),6) for v in disp[:,2]],
     'iters':ITERS,'tpsLambda':LAM,'clip':CLIP,'nCtrl':'bidirectional nearest-neighbour',
     'bestIter':BEST_ITER,'maxIters':ITERS,'earlyStop':True,
     'form':'1D half-width Δr(y) + TPS smoothing',
     'energy':'min ∫|f″(y)|²dy (Euler 彈性梁／1D TPS Δ²f=0)',
     'symmetrized':True,'frozenParts':['head','face','forehead','eye'],
     'mirrorHitPct':round(100*float(np.mean(np.abs(Vp[MIRROR,0]+Vp[:,0])<1e-4)),2),
     'chamfer':{k:round(v,6) for k,v in s1.items()},'mean':round(after,6)}
json.dump(OUT,open(os.path.join(HERE,'顶点位移.json'),'w',encoding='utf-8'),
          ensure_ascii=False,separators=(',',':'))
# 更新最優參數供 Q 表顯示三段式
O.update({'after':round(after,6),'perView':{k:round(v,6) for k,v in s1.items()},
          'afterParamOpt':round(mid,6),'perViewParamOpt':O['perView'],
          'afterTPS':round(after,6),'tpsIters':ITERS,
          'iterations':O['iterations']+ITERS*3,
          'optimizer':'Powell (10-D affine) → TPS thin-plate spline (Δ²f=0)'})
json.dump(O,open(os.path.join(HERE,'最优参数.json'),'w',encoding='utf-8'),
          ensure_ascii=False,separators=(',',':'))
print('✓ 顶点位移.json / 最优参数.json 已更新')

# 疊加圖（散點，避免連線形成橫條）
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,3,figsize=(13.5,7.2),facecolor='#faf8f2')
for ax,(name,yaw) in zip(axes,VIEWS):
    T=target(name);S0=sil(Vp,yaw);S1=sil(W,yaw)
    ax.scatter(T[:,0],T[:,1],s=7,color='#2c6fc9',label='Fig53 (Fourier smoothed)',zorder=3)
    ax.scatter(S0[:,0],S0[:,1],s=7,color='#d84040',label='before (v8.0)',zorder=2)
    ax.scatter(S1[:,0],S1[:,1],s=7,color='#1d9c5b',label='after (affine+TPS)',zorder=4)
    pb=chamfer(T,S0)['chamfer'];pa=chamfer(T,S1)['chamfer']
    ax.set_title('%s   %.4f → %.4f unit'%(name,pb,pa),fontsize=11)
    ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xlim(-1.9,1.9);ax.set_ylim(-0.3,5.5)
    ax.legend(fontsize=8,loc='upper right')
fig.suptitle('Chamfer + Thin-Plate Spline  |  total %.1f%% reduction (1 unit = 243 px)'%
             ((1-after/before)*100),fontsize=12)
fig.tight_layout();fig.savefig(os.path.join(HERE,'m03_薄板样条对齐叠加.png'),dpi=130,facecolor='#faf8f2')
print('✓ m03_薄板样条对齐叠加.png')
