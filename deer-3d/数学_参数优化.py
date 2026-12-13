# -*- coding: utf-8 -*-
"""Chamfer 距離數值優化：把「差距還很大」變成可算、可下降的指標

目標函數（三視平均，單位 unit，1 unit = 243px）：
    J(p) = (1/3) Σ_{v∈{正,側,背}} d_Chamfer( S_圖53^v , S_model^v(p) ) + λ‖p−p0‖²
    d_Chamfer(A,B) = mean_{a∈A} min_{b∈B}‖a−b‖ + mean_{b∈B} min_{a∈A}‖a−b‖

S(·) 為輪廓算子：點雲按 y 分 180 個 bin，每 bin 取 min/max x（雙端口徑一致）。
模型點雲由正交投影 px = x·cos(yaw) − z·sin(yaw) 得到：
    正 yaw=0 / 側 yaw=−π/2（+z 臉朝右）/ 背 yaw=π
p 為 10 維部件仿射參數，變換見 生成_小鹿三视_数学对齐版.py 的 apply_opt()。
優化器 scipy.optimize.minimize(method='Powell', bounded)。
"""
import os, json, math, sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from 数学_几何工具 import chamfer, silhouette_from_points

D = json.load(open(os.path.join(HERE,'网格_部件区间.json'), encoding='utf-8'))
C = json.load(open(os.path.join(HERE,'轮廓_图53.json'), encoding='utf-8'))
V0 = np.array(D['V'], float)
RG = D['ranges']; YH = D['yHead']; YB = D['yBody']
NB = 180

VIEWS = [('front', 0.0), ('side', -math.pi/2), ('back', math.pi)]
TARGET = {}
for name, yaw in VIEWS:
    U = np.array(C['views'][name]['silhouetteUnit'], float)
    TARGET[name] = silhouette_from_points(U, NB)
    print('原稿輪廓', name, len(TARGET[name]), '點  bbox',
          np.round(TARGET[name].min(axis=0),3), np.round(TARGET[name].max(axis=0),3))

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

EVAL = [0]

def model_silhouette(W, yaw):
    px = W[:,0]*math.cos(yaw) - W[:,2]*math.sin(yaw)
    return silhouette_from_points(np.column_stack([px, W[:,1]]), NB)

def per_view(p, detail=False):
    W = transform(V0, p)
    out = {}
    for name, yaw in VIEWS:
        S = model_silhouette(W, yaw)
        out[name] = chamfer(TARGET[name], S)['chamfer']
    return (out, W) if detail else out

def objective(p):
    EVAL[0] += 1
    pv = per_view(p)
    J = sum(pv.values())/3.0
    reg = 0.012*float(np.sum((np.array(p)-P0)**2))
    return J + reg

P0 = np.ones(14, float); P0[3] = 0.0; P0[10] = 0.0
BOUNDS = [(0.85,1.20),(0.85,1.20),(0.85,1.20),(-0.15,0.15),
          (0.75,1.35),(0.80,1.30),
          (0.70,1.45),(0.80,1.30),
          (0.75,1.35),(0.82,1.25),(-0.15,0.15),
          (0.70,1.45),(0.80,1.30),
          (0.80,1.30)]

before_pv = per_view(P0)
before = sum(before_pv.values())/3.0
print('\n優化前 Chamfer', {k:round(v,5) for k,v in before_pv.items()},
      '平均', round(before,5))

# 頭球已由 STF 球諧精確建模（rx/ry/rz 來自三視讀數），不參與仿射優化：
# v8.1 初版讓 p[0] 自由，優化器把頭拉寬 1.20× 去「湊」耳尖的 min/max 輪廓，
# 那是觀測口徑作弊（頭高處的 per-bin min/max 同時含頭與耳），不是形制。
# 固定 p[0..3]=(1,1,1,0)，只優化角／耳／身／臂／腿 6 維。
FREE = [4,5,6,7,8,9,10,11,12,13]
BND6 = [BOUNDS[i] for i in FREE]
def obj6(q):
    pp=P0.copy(); pp[FREE]=q; return objective(pp)
res = minimize(obj6, P0[FREE], method='Powell', bounds=BND6,
               options={'maxiter':40,'xtol':2e-3,'ftol':1e-4})
p = P0.copy(); p[FREE] = res.x
after_pv, W = per_view(p, detail=True)
after = sum(after_pv.values())/3.0
print('優化後 Chamfer', {k:round(v,5) for k,v in after_pv.items()},
      '平均', round(after,5))
print('下降 %.2f%%  評估 %d 次  success=%s'%((1-after/before)*100,EVAL[0],res.success))
print('p =', np.round(p,5).tolist())

OUT = {'p':[round(float(v),6) for v in p],
       'before':round(before,6),'after':round(after,6),
       'perView':{k:round(v,6) for k,v in after_pv.items()},
       'perViewBefore':{k:round(v,6) for k,v in before_pv.items()},
       'iterations':EVAL[0],'optimizer':'Powell / bounded (10 free dims; head frozen at STF)',
       'objective':'mean three-view Chamfer + 0.012·‖p−p0‖²',
       'freeDims':FREE,'frozenHead':True,
       'lambda':0.012,'bounds':BOUNDS}
with open(os.path.join(HERE,'最优参数.json'),'w',encoding='utf-8') as f:
    json.dump(OUT,f,ensure_ascii=False,separators=(',',':'))
print('✓ 最优参数.json')

# ── 疊加圖：原稿輪廓（藍）／優化前模型（紅）／優化後模型（綠） ──────────
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
W0 = transform(V0, P0)
fig, axes = plt.subplots(1,3,figsize=(13.5,7.2),facecolor='#faf8f2')
for ax,(name,yaw) in zip(axes,VIEWS):
    T=TARGET[name]
    S0=model_silhouette(W0,yaw)
    S1=model_silhouette(W,yaw)
    ax.plot(T[:,0],T[:,1],'-',color='#2c6fc9',lw=2.0,label='Fig53 contour (Fourier-smoothed)')
    # 用 Fourier 平滑後的輪廓作藍線更乾淨
    Sm=np.array(C['views'][name]['smoothUnit'],float)
    ax.plot(Sm[:,0],Sm[:,1],'-',color='#7aa6e0',lw=1.0,alpha=.8)
    ax.plot(S0[:,0],S0[:,1],'.',color='#d84040',ms=2.2,label='model before')
    ax.plot(S1[:,0],S1[:,1],'.',color='#1d9c5b',ms=2.2,label='model after')
    ax.set_title('%s  %.4f → %.4f unit'%(name,before_pv[name],after_pv[name]),fontsize=11)
    ax.set_aspect('equal');ax.grid(alpha=.25);ax.set_xlim(-1.9,1.9);ax.set_ylim(-0.3,5.5)
    ax.legend(fontsize=8,loc='upper right')
fig.suptitle('Chamfer optimisation  |  three-view silhouette alignment (1 unit = 243 px)',
             fontsize=12)
fig.tight_layout()
fig.savefig(os.path.join(HERE,'m02_Chamfer优化轮廓叠加.png'),dpi=130,facecolor='#faf8f2')
print('✓ m02_Chamfer优化轮廓叠加.png')
