# -*- coding: utf-8 -*-
"""數學／幾何工具庫（v8.1）—— 全部為可複算的公式，不含手拍曲線

① 球諧 l≤2 / STF 張量 + Tikhonov 正則最小二乘
   r(d) = a0 + p·d + Q_ij d_i d_j ,  Q 對稱無跡（5 自由度）
   min_q ‖Aq − b‖² + λ‖q‖²  →  q = (AᵀA+λI)⁻¹Aᵀb
   用於把「正 490 / 側 467 / 背 501px」三視差落成一個真實的非球面。

② Euler–Bernoulli 彈性桿（小撓度）
   E[P] = ∫₀¹ ( EI·|P''(s)|²/2 + ρg·P_y(s) ) ds
   Euler–Lagrange: P''''(s) = −(ρg/EI)·ŷ  →  四次多項式解析解
   P(s)=a0+a1s+a2s²+a3s³+a4s⁴，a4=−g/24·ŷ，
   其餘係數由 P(0),P(1),P'(0),P'(1) 四個端點約束解線性方程。
   無重力時退化為三次 Hermite（= 最小 ∫|P''|² 的唯一解）。

③ Rotation-Minimizing Frame / 平行輸運
   dN/ds = −(T·N′)T；離散用羅德里格旋轉把 t_{i−1} 轉到 t_i，
   同步旋轉 n_{i−1}→n_i，再 Gram–Schmidt 正交化。消除掃掠管扭轉。

④ 弧長 DFT / 橢圓傅里葉 / 離散曲率 / Chamfer 距離
"""
import math
import numpy as np

# ── ① 球諧 l≤2（實基底，等價對稱無跡張量 STF） ──────────────────────
def stf_basis(d):
    """實球諧 l=0,1,2 在單位方向 d 上的值（9 個基函數）。"""
    x,y,z=d
    Y0=1.0
    Y1=[y,z,x]                                   # l=1 (p_y,p_z,p_x)
    Y2=[0.5*(3*y*y-1.0),                        # Y20
        x*y*1.7320508075688772,                  # √3·xy
        y*z*1.7320508075688772,                  # √3·yz
        0.5*(x*x-z*z)*1.7320508075688772,        # √3/2·(x²−z²)
        x*z*1.7320508075688772]                  # √3·xz
    return np.array([Y0]+Y1+Y2,float)

def solve_stf(observations, lam=1e-3):
    """observations: [(d_unit, r_observed), ...]
    Tikhonov 正則最小二乘 → 係數 q、預測值、殘差、條件數。"""
    A=np.array([stf_basis(d) for d,_ in observations],float)
    b=np.array([r for _,r in observations],float)
    q=np.linalg.solve(A.T@A+lam*np.eye(A.shape[1]),A.T@b)
    pred=A@q
    return {'q':q.tolist(),'pred':pred.tolist(),'residual':(pred-b).tolist(),
            'rmse':float(np.sqrt(np.mean((pred-b)**2))),
            'cond':float(np.linalg.cond(A.T@A+lam*np.eye(A.shape[1]))),'lambda':lam}

def head_stf_from_readings():
    """把圖53 三視讀數轉成 STF 係數。
    正 490 / 背 501px 都是 x 方向（同一軸），取平均；側 467px 是 z；
    頭高 y360→840 = 480px 是 y。半徑皆除以 243px(=1 unit) 再除以 2。
    正背差 2.2% 為原稿自身三視衝突，如實照列，不替原稿選死。"""
    rx=(490.0+501.0)/2.0/243.0/2.0      # 1.01955
    rz=467.0/243.0/2.0                  # 0.96091
    ry=480.0/243.0/2.0                  # 0.98765
    obs=[((1,0,0),rx),((0,1,0),ry),((0,0,1),rz),
         ((-1,0,0),rx),((0,-1,0),ry),((0,0,-1),rz)]
    sol=solve_stf(obs)
    # 等價 STF 張量形式 r(d)=a0+Q_ij d_i d_j（對稱無跡）
    a0=float((rx+ry+rz)/3.0)
    Q=np.diag([rx-a0,ry-a0,rz-a0])
    sol.update({'rx':rx,'ry':ry,'rz':rz,'a0':a0,
                'Q':Q.tolist(),'traceQ':float(np.trace(Q)),
                'readingsPx':{'front':490,'side':467,'back':501,'height':480},
                'frontBackConflictPct':abs(501-490)/495.5*100})
    return sol

def sphere_stf_radius(d, sol):
    """給定單位方向 d，回傳球諧半徑 r(d)。"""
    return float(stf_basis(d) @ np.array(sol['q']))

# ── ② Euler–Bernoulli 彈性桿：四次多項式解析解 ────────────────────────
def elastic_rod(P0, P1, T0, T1, g=0.35, n=22):
    """min ∫(|P''|²·EI/2 + ρg·P_y)ds → P''''=−g·ŷ
    解析解 P(s)=Σ a_k s^k；a4=−g/24·ŷ，
    a0=P0, a1=T0, a2=3B−C, a3=C−2B，
    B=P1−P0−T0−a4, C=T1−T0−4a4。"""
    P0=np.array(P0,float);P1=np.array(P1,float)
    T0=np.array(T0,float);T1=np.array(T1,float)
    a4=np.array([0.0,-g/24.0,0.0],float)
    B=P1-P0-T0-a4
    C=T1-T0-4*a4
    a2=3*B-C; a3=C-2*B
    s=np.linspace(0,1,n)
    pts=np.array([P0+T0*t+a2*t**2+a3*t**3+a4*t**4 for t in s])
    # 彎曲能量與重力勢能（離散實算，供 Q 表）
    sec=np.roll(pts,-1,axis=0)-2*pts+np.roll(pts,1,axis=0)
    bend=float(np.sum(sec[1:-1]**2))
    grav=float(g*np.sum(pts[:,1]))
    return {'pts':[p.tolist() for p in pts],'a':[P0.tolist(),T0.tolist(),
            a2.tolist(),a3.tolist(),a4.tolist()],
            'g':g,'bendEnergy':bend,'gravEnergy':grav,'totalEnergy':bend+grav}

# ── ③ Rotation-Minimizing Frame（平行輸運） ───────────────────────────
def _norm(v):
    l=float(np.linalg.norm(v));return v/l if l>1e-12 else np.array([1.,0.,0.])
def rmf_frames(path):
    """回傳每點 (t,n,b)；n 沿曲線平行輸運，無多餘扭轉。"""
    P=np.asarray(path,float);m=len(P)
    t=np.array([_norm(P[min(i+1,m-1)]-P[max(i-1,0)]) for i in range(m)])
    n0=np.array([1.,0.,0.]);n0=_norm(n0-np.dot(n0,t[0])*t[0])
    N=[n0];B=[np.cross(t[0],n0)]
    for i in range(1,m):
        v=np.cross(t[i-1],t[i]);c=float(np.dot(t[i-1],t[i]))
        ni=N[-1].copy()
        s=float(np.linalg.norm(v))
        if s>1e-9:
            k=v/s;th=math.atan2(s,c)
            ni=(ni*math.cos(th)+np.cross(k,ni)*math.sin(th)
                +k*np.dot(k,ni)*(1-math.cos(th)))     # 羅德里格
        ni=_norm(ni-np.dot(ni,t[i])*t[i])            # Gram–Schmidt
        N.append(ni);B.append(np.cross(t[i],ni))
    return t,np.array(N),np.array(B)

def tube_rmf(path, radii, nring, add_v, add_q, add_l, part=0, wire_every=2):
    """用 RMF 標架掃掠圓管；add_v/add_q/add_l 為主網格累加器回呼。"""
    P=np.asarray(path,float);m=len(P)
    t,N,B=rmf_frames(P)
    idx=[]
    for i in range(m):
        row=[]
        for j in range(nring):
            ph=2*math.pi*j/nring
            q=P[i]+radii[i]*(math.cos(ph)*N[i]+math.sin(ph)*B[i])
            row.append(add_v(q,part))
        idx.append(row)
    for i in range(m-1):
        for j in range(nring):
            j2=(j+1)%nring
            add_q(idx[i][j],idx[i][j2],idx[i+1][j2],idx[i+1][j])
    # 端蓋（扇形三角化，不新增中心點以免破壞對稱）
    for i in (0,m-1):
        for j in range(nring):
            add_q(idx[i][j],idx[i][(j+1)%nring],
                  idx[i][(j+1)%nring],idx[i][(j+1)%nring])
    for i in range(0,m,wire_every):
        for j in range(nring): add_l(idx[i][j],idx[i][(j+1)%nring])
    for j in range(0,nring,2):
        for i in range(m-1): add_l(idx[i][j],idx[i+1][j])
    # 扭轉量實算：相鄰標架 n 的夾角總和（固定 up 標架會大很多）
    twist=float(sum(math.acos(max(-1,min(1,float(np.dot(N[i],N[i+1])))))
                    for i in range(m-1)))
    return {'frames':m,'totalTwistRad':twist,'idx':idx}

# ── ④ Chamfer / Hausdorff（數值化「差距」） ────────────────────────────
def chamfer(A,B):
    from scipy.spatial import cKDTree
    A=np.asarray(A,float);B=np.asarray(B,float)
    tB=cKDTree(B);tA=cKDTree(A)
    dA=tB.query(A)[0];dB=tA.query(B)[0]
    return {'chamfer':float(dA.mean()+dB.mean()),
            'hausdorff':float(max(dA.max(),dB.max())),
            'meanA':float(dA.mean()),'meanB':float(dB.mean())}

def silhouette_from_points(XY, nb=180):
    """點雲 → 2D 外輪廓：按 y 分 bin 取 min/max x，補上下端點。"""
    XY=np.asarray(XY,float)
    y0,y1=XY[:,1].min(),XY[:,1].max()
    edges=np.linspace(y0,y1,nb+1);out=[]
    for i in range(nb):
        m=(XY[:,1]>=edges[i])&(XY[:,1]<edges[i+1])
        if m.sum()==0:continue
        xs=XY[m,0];yc=(edges[i]+edges[i+1])/2
        out.append([xs.min(),yc]);out.append([xs.max(),yc])
    return np.array(out,float)
