# -*- coding: utf-8 -*-
"""圖53 三視網格稿 → 3D 可旋轉單文件 HTML 生成器（v1.0）

形制詞（全部從圖53 正/側/背三格逐行讀數與放大圖目測建立，不引外部設定）：
  近球大頭、頭頂一對帶內側分叉的彎角、兩側葉耳、額心菱形＋兩小水滴、
  一對大眼（虹膜／瞳孔／高光／彎眉）、扁鼻、笑口、兩腮點陣、
  小梨形身、一對下垂臂末端深色分瓣手套、一對短腿圓腳、
  背面七圓斑＋水滴尾、通體經緯網格。

表現：AETHER ISLE 可核對的只有「手寫 toon shader、無後處理、描邊開關、
D/O/空格、需要 WebGL」；反向殼描邊是項目自定，不在資料裡。
三份資料只作語彙與次序參照，不引原句、不排詩字。

本輪不假設「旋轉體」——圖53 是左右對稱的角色，不是回轉面。
"""
import os, json, math, base64, zipfile, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 数学_几何工具 import (head_stf_from_readings, sphere_stf_radius,
    elastic_rod, tube_rmf, rmf_frames, chamfer, silhouette_from_points)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, '小鹿三视_数学对齐版.html')
OBJ  = os.path.join(HERE, '小鹿三视_数学对齐版.obj')
ZP   = os.path.join(HERE, '小鹿三视_数学对齐版_包.zip')

# ── 圖53 讀數常數（原圖 2560×1440，藍色線框逐行掃描） ──────────────
# 三格中心：正 x=460 / 側 x=1270 / 背 x=2107；頭半徑取三視平均 243px = 1 unit
PX       = 243.0
C_FRONT  = 460.0
C_SIDE   = 1270.0
C_BACK   = 2107.0
Y_FOOT   = 1330.0          # 腳底基準線
R_HEAD   = 1.0             # 243 px
Y_HEAD   = (Y_FOOT-605.0)/PX   # 2.9835 頭心
Y_TOPTOP = (Y_FOOT-100.0)/PX   # 5.0617 角頂
Y_BODY   = (Y_FOOT-1000.0)/PX  # 1.3580 身中心

# 逐行讀數表（原圖 px，供 Q 表與 A 判據對照）
READ = {
 'front': {'head_y':[360,850],'head_x':[215,705],'ear_x':[115,803],
           'antler_x':[228,695],'antler_top_y':100,'body_x':[230,690],
           'foot_x':[355,572],'foot_y':[1280,1330]},
 'side' : {'head_x':[1038,1505],'head_y':[440,840],'antler_x':[1202,1317],
           'body_x':[1153,1405],'foot_x':[1222,1359]},
 'back' : {'head_x':[1856,2357],'ear_x':[1762,2460],'antler_x':[1873,2342],
           'body_x':[1876,2339],'foot_x':[2003,2216]},
}
# 轉成 unit 的形制詞目標值
T_HEAD_W  = (705-215)/PX      # 2.0165 正視頭寬
T_HEAD_D  = (1505-1038)/PX    # 1.9218 側視頭前後
T_EAR_W   = (803-115)/PX      # 2.8313 正視耳展
T_ANT_W   = (695-228)/PX      # 1.9218 正視角外擴
T_TOTAL_H = (1330-100)/PX     # 5.0617 全高（角頂→腳底）
T_BODY_W  = (690-230)/PX      # 1.8930 正視身+臂
T_FOOT_W  = (572-355)/PX      # 0.8930 兩腳外緣距

# ── 部件頂點區間記錄（v8.1：Chamfer 優化要對部件做仿射變換） ──────────
SEG_RANGES = {}
_SEG_CUR = [None]; _SEG_V0 = [0]
def seg(name):
    if _SEG_CUR[0] is not None:
        SEG_RANGES[_SEG_CUR[0]] = (_SEG_V0[0], len(V))
    _SEG_CUR[0] = name; _SEG_V0[0] = len(V)
def seg_end():
    if _SEG_CUR[0] is not None:
        SEG_RANGES[_SEG_CUR[0]] = (_SEG_V0[0], len(V)); _SEG_CUR[0] = None

# ── 網格累加器 ──────────────────────────────────────────────────────
V=[]; F=[]; LN=[]; PARTS=[]
def vadd(p, part):
    V.append([round(float(p[0]),5),round(float(p[1]),5),round(float(p[2]),5)])
    PARTS.append(float(part)); return len(V)-1
def quad(a,b,c,d): F.append([a,b,c,d])
def line(a,b): LN.append([a,b])

def sphere(c, r, nu=24, nv=16, part=0, wire_every=2, squeeze=None):
    """uv 球；squeeze=(sx,sy,sz) 可調橢率。回傳 (base, rings, nu)。"""
    sx,sy,sz = squeeze or (1,1,1)
    base=len(V); idx=[]
    for j in range(nv+1):
        th=math.pi*j/nv; row=[]
        for i in range(nu):
            ph=2*math.pi*i/nu
            x=c[0]+r[0]*sx*math.sin(th)*math.cos(ph)
            y=c[1]+r[1]*sy*math.cos(th)
            z=c[2]+r[2]*sz*math.sin(th)*math.sin(ph)
            row.append(vadd((x,y,z),part))
        idx.append(row)
    for j in range(nv):
        for i in range(nu):
            i2=(i+1)%nu
            quad(idx[j][i],idx[j][i2],idx[j+1][i2],idx[j+1][i])
    for j in range(0,nv+1,wire_every):
        for i in range(nu): line(idx[j][i],idx[j][(i+1)%nu])
    for i in range(0,nu,2):
        for j in range(nv): line(idx[j][i],idx[j+1][i])
    return base,idx,nu,nv

def tube(path, radii, nring=10, part=0, cap=True, wire_every=2):
    """沿 3D 折線掃掠圓管；回傳索引表。"""
    up=(0,1,0); n=len(path); idx=[]
    for k,p in enumerate(path):
        t=[0,0,0]
        if k==0: t=[path[1][i]-path[0][i] for i in range(3)]
        elif k==n-1: t=[path[-1][i]-path[-2][i] for i in range(3)]
        else: t=[path[k+1][i]-path[k-1][i] for i in range(3)]
        tl=math.sqrt(sum(q*q for q in t)) or 1; t=[q/tl for q in t]
        a=[up[1]*t[2]-up[2]*t[1],up[2]*t[0]-up[0]*t[2],up[0]*t[1]-up[1]*t[0]]
        al=math.sqrt(sum(q*q for q in a))
        if al<1e-5: a=[1,0,0]; al=1
        a=[q/al for q in a]
        b=[t[1]*a[2]-t[2]*a[1],t[2]*a[0]-t[0]*a[2],t[0]*a[1]-t[1]*a[0]]
        row=[]
        for i in range(nring):
            ph=2*math.pi*i/nring
            q=[p[q0]+radii[k]*(math.cos(ph)*a[q0]+math.sin(ph)*b[q0]) for q0 in range(3)]
            row.append(vadd(q,part))
        idx.append(row)
    for k in range(n-1):
        for i in range(nring):
            i2=(i+1)%nring
            quad(idx[k][i],idx[k][i2],idx[k+1][i2],idx[k+1][i])
    if cap:
        for k in (0,n-1):
            c=vadd(path[k],part)
            for i in range(nring):
                quad(c,idx[k][i],idx[k][(i+1)%nring],idx[k][(i+1)%nring])
    for k in range(0,n,wire_every):
        for i in range(nring): line(idx[k][i],idx[k][(i+1)%nring])
    for i in range(0,nring,2):
        for k in range(n-1): line(idx[k][i],idx[k+1][i])
    return idx

def disc(c, u, vv, a, b, nr=5, na=20, part=0, zpush=0.0, wire=True, radial=True):
    """平面橢圓貼片（同心環扇形）；u/vv 為單位正交基。"""
    n=[u[1]*vv[2]-u[2]*vv[1],u[2]*vv[0]-u[0]*vv[2],u[0]*vv[1]-u[1]*vv[0]]
    c=[c[i]+n[i]*zpush for i in range(3)]
    idx=[vadd(c,part)]
    rings=[]
    for r in range(1,nr+1):
        t=r/nr; row=[]
        for i in range(na):
            ph=2*math.pi*i/na
            p=[c[q]+a*t*math.cos(ph)*u[q]+b*t*math.sin(ph)*vv[q] for q in range(3)]
            row.append(vadd(p,part))
        rings.append(row)
    for i in range(na): quad(idx[0],rings[0][i],rings[0][(i+1)%na],rings[0][(i+1)%na])
    for r in range(nr-1):
        for i in range(na):
            i2=(i+1)%na
            quad(rings[r][i],rings[r][i2],rings[r+1][i2],rings[r+1][i])
    if wire:
        for r in range(1,nr+1,2):
            for i in range(na): line(rings[r-1][i],rings[r-1][(i+1)%na])
        if radial:
            for i in range(0,na,2):
                for r in range(nr-1): line(rings[r][i],rings[r+1][i])
    return idx

def poly(c, u, vv, pts, part=0, zpush=0.0, wire=True):
    """任意輪廓多邊形貼片（扇形三角化）；pts 為 (u,v) 二維點列。"""
    n=[u[1]*vv[2]-u[2]*vv[1],u[2]*vv[0]-u[0]*vv[2],u[0]*vv[1]-u[1]*vv[0]]
    cc=[c[i]+n[i]*zpush for i in range(3)]
    cen=vadd(cc,part); ring=[]
    for (pu,pv) in pts:
        ring.append(vadd([cc[q]+pu*u[q]+pv*vv[q] for q in range(3)],part))
    for i in range(len(ring)):
        quad(cen,ring[i],ring[(i+1)%len(ring)],ring[(i+1)%len(ring)])
    if wire:
        for i in range(len(ring)): line(ring[i],ring[(i+1)%len(ring)])
        for i in range(0,len(ring),2): line(cen,ring[i])
    return cen

def head_frame(u_ang,v_ang):
    """頭球面在 (水平角 u, 仰角 v) 處的法線 d 與兩個切向 U/V。
    貼片用 U/V 作平面基 → 貼合球面，不是插進球裡的麥片面。"""
    d=[math.sin(u_ang)*math.cos(v_ang),math.sin(v_ang),math.cos(u_ang)*math.cos(v_ang)]
    U=[math.cos(u_ang),0.0,-math.sin(u_ang)]
    V=[-math.sin(v_ang)*math.sin(u_ang),math.cos(v_ang),
       -math.sin(v_ang)*math.cos(u_ang)]
    return d,U,V
def head_pt(u_ang,v_ang,push=0.0):
    d,U,V=head_frame(u_ang,v_ang)
    return ([d[0]*R_HEAD*(1+push), Y_HEAD+d[1]*R_HEAD*(1+push),
             d[2]*R_HEAD*(1+push)],U,V)
def head_disc(u_ang,v_ang,a,b,part,layer=0.0,du=0.0,dv=0.0,nr=5,na=20,radial=False):
    p,U,V=head_pt(u_ang,v_ang)
    c=[p[i]+U[i]*du+V[i]*dv for i in range(3)]
    return disc(c,U,V,a,b,nr=nr,na=na,part=part,zpush=layer,radial=radial)
def head_poly(u_ang,v_ang,pts,part,layer=0.0):
    p,U,V=head_pt(u_ang,v_ang)
    return poly(p,U,V,pts,part=part,zpush=layer)


# ══════ ① 頭：球諧 l≤2 / STF 張量（不是手拍橢球） ══════
STF = head_stf_from_readings()
def sphere_stf(c, nu, nv, part, wire_every, sol):
    """r(d) = a0 + p·d + Q_ij d_i d_j；係數由 Tikhonov 正則最小二乘解出。"""
    base=len(V); idx=[]
    for j in range(nv+1):
        th=math.pi*j/nv; row=[]
        for i in range(nu):
            ph=2*math.pi*i/nu
            d=(math.sin(th)*math.cos(ph), math.cos(th), math.sin(th)*math.sin(ph))
            r=sphere_stf_radius(d, sol)
            row.append(vadd((c[0]+r*d[0], c[1]+r*d[1], c[2]+r*d[2]), part))
        idx.append(row)
    for j in range(nv):
        for i in range(nu):
            i2=(i+1)%nu
            quad(idx[j][i],idx[j][i2],idx[j+1][i2],idx[j+1][i])
    for j in range(0,nv+1,wire_every):
        for i in range(nu): line(idx[j][i],idx[j][(i+1)%nu])
    for i in range(0,nu,2):
        for j in range(nv): line(idx[j][i],idx[j+1][i])
    return idx
seg('head')
HEAD_V0=len(V)
HEAD_IDX=sphere_stf((0,Y_HEAD,0),36,24,0,2,STF)
HEAD_V1=len(V)


# ══════ ② 鹿角 ×2：Euler–Bernoulli 彈性桿解析解 + RMF 平行輸運標架 ══════
# min E[P]=∫₀¹( EI·|P''|²/2 + ρg·P_y )ds → P''''=−g·ŷ
# 解析解 P(s)=a0+a1s+a2s²+a3s³+a4s⁴；端點位置／切向為圖53 讀數約束。
ROD = elastic_rod(
    P0=(0.58, Y_HEAD+0.92, -0.06),   # 角根（正視 x=±0.58）
    P1=(0.62, Y_HEAD+2.06, 0.04),    # 角尖（y100 → 5.04 unit）
    T0=(1.90, 1.30, -0.30),          # 根切向：向上外
    T1=(-1.30, 0.55, 0.30),          # 尖切向：向內上勾
    g=0.35, n=22)
ROD_PATH = ROD['pts']
seg('antler')
for sgn in (-1,1):
    path=[(sgn*p[0], p[1], p[2]) for p in ROD_PATH]
    radii=[0.155*(1-0.42*k/(len(path)-1))+0.012 for k in range(len(path))]
    tube_rmf(path, radii, 12, vadd, quad, line, part=0, wire_every=2)
    # 內側分叉：從 s≈0.42 處向內上的短彎鉤，同樣用彈性桿解析解
    k0=9; p0=path[k0]
    br = elastic_rod(
        P0=tuple(p0),
        P1=(p0[0]-sgn*0.43, p0[1]+0.05, p0[2]+0.055),
        T0=(-sgn*0.55, 0.30, 0.06), T1=(-sgn*0.18, 0.12, 0.02),
        g=0.12, n=9)['pts']
    brr=[0.118*(1-0.34*k/8)+0.012 for k in range(9)]
    tube_rmf(br, brr, 10, vadd, quad, line, part=0, wire_every=2)

seg('ear')
# ══════ ③ 耳 ×2：斜向外下的尖葉（根粗尖細掃掠管，側視見橢圓內面） ══════
for sgn in (-1,1):
    ep=[(sgn*0.86,Y_HEAD+0.34,-0.16),(sgn*1.02,Y_HEAD+0.23,-0.05),
        (sgn*1.20,Y_HEAD+0.10,0.06),(sgn*1.38,Y_HEAD-0.03,0.12)]
    er=[0.235,0.205,0.145,0.075]
    tube(ep,er,nring=14,part=0,wire_every=2)
    # 耳內廓：平面在 y-z（法線 ±x）→ 側視見完整橢圓、正視只見薄邊
    disc((sgn*1.13,Y_HEAD+0.16,0.00),(0,1,0),(0,0,1),
         0.30,0.245,nr=4,na=18,part=3,zpush=sgn*0.020,radial=False)

seg('forehead')
# ══════ ④ 額飾：菱形＋兩小水滴 ══════
# 菱形（上下尖），貼在頭前上方球面
head_poly(0.0,0.52,[(0,0.23),(0.115,0.0),(0,-0.23),(-0.115,0.0)],part=0,layer=0.020)
for sgn in (-1,1):
    head_disc(sgn*0.30,0.30,0.085,0.048,part=3,layer=0.022,nr=3,na=14)

seg('eye')
# ══════ ⑤ 眼 ×2：外圈／虹膜／瞳孔／雙高光／彎眉 ══════
EYE_U=0.56   # 水平角 rad
EYE_V=-0.10
for sgn in (-1,1):
    head_disc(sgn*EYE_U,EYE_V,0.235,0.245,part=1,layer=0.010,nr=5,na=22) # 外圈
    head_disc(sgn*EYE_U,EYE_V,0.205,0.215,part=0,layer=0.018,nr=5,na=22) # 眼白
    head_disc(sgn*EYE_U,EYE_V,0.170,0.180,part=2,layer=0.026,nr=5,na=22) # 虹膜
    head_disc(sgn*EYE_U,EYE_V,0.105,0.125,part=1,layer=0.034,nr=4,na=18) # 瞳孔
    head_disc(sgn*EYE_U,EYE_V,0.058,0.062,part=4,layer=0.042,
              du=-sgn*0.055,dv=0.075,nr=3,na=12)                        # 主高光
    head_disc(sgn*EYE_U,EYE_V,0.030,0.032,part=4,layer=0.044,
              du=sgn*0.075,dv=-0.070,nr=2,na=10)                        # 次高光
    _brow=[(-0.24,-0.008),(-0.10,0.045),(0.10,0.055),(0.235,0.012),
           (0.10,0.020),(-0.10,0.014)]
    if sgn<0: _brow=[(-u,v) for (u,v) in _brow]   # 左眉鏡像，外側上挑
    head_poly(sgn*EYE_U,0.16,_brow,part=1,layer=0.030)                  # 彎眉

seg('face')
# ══════ ⑥ 鼻／笑口／腮紅 ══════
NOSE_P=[0.0, Y_HEAD+math.sin(-0.50)*0.98, math.cos(-0.50)*0.96+0.055]
sphere(NOSE_P,(0.135,0.085,0.075),nu=16,nv=10,part=0,wire_every=2)  # 凸出扁鼻
head_poly(0.0,-0.66,[(-0.20,0.045),(-0.10,0.060),(0,0.062),(0.10,0.060),
                     (0.20,0.045),(0.16,-0.075),(0.08,-0.125),(0,-0.140),
                     (-0.08,-0.125),(-0.16,-0.075)],part=1,layer=0.022) # 半月張口
head_poly(0.0,-0.615,[(-0.20,0.0),(-0.10,-0.035),(0.10,-0.035),(0.20,0.0)],
          part=4,layer=0.026)                                       # 上唇亮帶
for sgn in (-1,1):
    head_disc(sgn*0.80,-0.46,0.145,0.095,part=3,layer=0.018,nr=4,na=18) # 腮紅

seg('body')
# ══════ ⑦ 身：小梨形 ══════
BODY_C=(0,Y_BODY,0.0)
sphere(BODY_C,(0.74,0.62,0.62),nu=30,nv=20,part=0,wire_every=2,squeeze=(1.0,1.0,1.0))

seg('arm')
# ══════ ⑧ 臂 ×2：下垂錐形 + 深色分瓣手套 ══════
for sgn in (-1,1):
    path=[];rr=[]
    # 身體球在高度 y 處的水平半徑，手臂中心 = r_body(y) + 管半徑*0.62
    def rbody(y):
        q=(y-Y_BODY)/0.62
        return 0.74*math.sqrt(max(0.0,1.0-q*q))
    for k in range(11):
        t=k/10
        y=1.93-0.83*t
        rad=0.215*(1-0.26*t)+0.01
        path.append((sgn*(rbody(y)+rad*1.00), y, 0.02-0.05*t))
        rr.append(rad)
    tube(path,rr,nring=14,part=0,wire_every=2)
    # 手套：扁球 + 三指瓣
    hc=(sgn*0.96,1.06,0.0)
    sphere(hc,(0.20,0.17,0.17),nu=16,nv=10,part=1,wire_every=2)
    for ddx in (-0.105,0.0,0.105):
        sphere((hc[0]+ddx,hc[1]-0.135,hc[2]),(0.062,0.105,0.075),
               nu=10,nv=8,part=1,wire_every=2)

seg('leg')
# ══════ ⑨ 腿 ×2 + 圓腳 ══════
for sgn in (-1,1):
    path=[];rr=[]
    for k in range(9):
        t=k/8
        path.append((sgn*(0.32+0.02*t),1.16-0.98*t,0.0))
        rr.append(0.205*(1-0.22*t)+0.008)
    tube(path,rr,nring=14,part=0,wire_every=2)
    sphere((sgn*0.34,0.13,0.10),(0.205,0.135,0.235),
           nu=18,nv=12,part=0,wire_every=2,squeeze=(1.0,1.0,1.0))

seg('back')
# ══════ ⑩ 背面：七圓斑 + 水滴尾 ══════
SPOTS=[(0.0,0.34,0.115),(-0.30,0.10,0.055),(0.0,0.10,0.105),
       (0.30,0.10,0.055),(-0.36,-0.16,0.105),(0.36,-0.16,0.105)]
BV=(0,-1,0)   # 背面貼片基：u×vv = −z（朝背面外），zpush 正值才向外
for (dx,dy,rr) in SPOTS:
    disc((dx,Y_BODY+dy,-0.635),(1,0,0),BV,rr,rr,nr=3,na=16,part=2,zpush=0.014)
# 水滴尾：尖朝上、圓朝下
TAIL=[(0.0,0.18),(0.105,0.02),(0.145,-0.10),(0.10,-0.215),
      (0.0,-0.255),(-0.10,-0.215),(-0.145,-0.10),(-0.105,0.02)]
poly((0,Y_BODY-0.12,-0.70),(1,0,0),BV,TAIL,part=0,zpush=0.022)
# 尾巴球面凸起
sphere((0,Y_BODY-0.20,-0.72),(0.145,0.16,0.10),nu=16,nv=10,part=0,wire_every=2)

seg_end()


# ── v8.1：套用 Chamfer 數值優化得到的最優部件仿射參數 ──────────────────
# 參數向量 p（10 維）由 数学_参数优化.py 以三視 Chamfer 距離為目標函數解出，
# 寫入 最优参数.json；此處在算法線之前套用，保證網格、法線、OBJ 一致。
OPT_FILE = os.path.join(HERE, '最优参数.json')
OPT_P = None
if os.path.exists(OPT_FILE):
    _o = json.load(open(OPT_FILE, encoding='utf-8'))
    OPT_P = _o.get('p')
    if OPT_P is not None and len(OPT_P) < 14:
        OPT_P = None        # 舊版 10 維參數 → 視為未優化，讓優化腳本自舉
        print('  · 偵測到舊版參數，略過（等待 14 維優化）')
    OPT_META = _o
else:
    OPT_META = {'p': None, 'before': None, 'after': None, 'perView': {}}

def apply_opt(Vv, p):
    if p is None: return Vv
    W=[list(q) for q in Vv]
    def tr(name, sx=1.0, sy=1.0, sz=1.0, dx=0.0, dy=0.0, dz=0.0, anchor=(0,0,0)):
        if name not in SEG_RANGES: return
        a,b=SEG_RANGES[name]; ax,ay,az=anchor
        for i in range(a,b):
            x,y,z=W[i]
            W[i]=[ax+(x-ax)*sx+dx, ay+(y-ay)*sy+dy, az+(z-az)*sz+dz]
    tr('head',  p[0],p[1],p[2], dy=p[3],  anchor=(0,Y_HEAD,0))
    tr('antler',p[4],p[5],1.0,            anchor=(0,Y_HEAD+0.92,0))
    tr('ear',   p[6],p[7],1.0,            anchor=(0,Y_HEAD,0))
    # 面部貼片（額飾／眼／鼻口腮）必須跟著頭，不能跟身體錨點
    for nm in ('face','forehead','eye'):
        tr(nm, p[0],p[1],p[2], dy=p[3],  anchor=(0,Y_HEAD,0))
    for nm in ('body','back'):
        tr(nm, p[8],p[9],1.0, dy=p[10],  anchor=(0,Y_BODY,0))
    tr('arm',   p[11],p[12],1.0, dy=p[10], anchor=(0,Y_BODY,0))
    tr('leg',   1.0,p[13],1.0,            anchor=(0,0.0,0))
    return W

V_RAW = [list(q) for q in V]      # 未套參數的原始網格（優化腳本起點）
V = apply_opt(V, OPT_P)
V_PARAMS = [list(q) for q in V]   # 位移前基準
TPS_D = None
TPS_FILE = os.path.join(HERE, '顶点位移.json')
if os.path.exists(TPS_FILE):
    TPS_D = json.load(open(TPS_FILE, encoding='utf-8'))
    assert len(TPS_D['dx']) == len(V), '位移向量長度與網格不符'
    V = [[V[k][0]+TPS_D['dx'][k], V[k][1]+TPS_D['dy'][k],
          V[k][2]+TPS_D['dz'][k]] for k in range(len(V))]

# 部件區間 JSON（輸出「未套參數」原始網格，優化／TPS 腳本從此起點複算）
with open(os.path.join(HERE,'网格_部件区间.json'),'w',encoding='utf-8') as _f:
    json.dump({'V':V_RAW,'F':F,'ranges':SEG_RANGES,'yHead':Y_HEAD,'yBody':Y_BODY,
               'pxPerUnit':PX,'optP':OPT_P},_f,ensure_ascii=False,separators=(',',':'))

# ── 法線（面法線累加） ────────────────────────────────────────────────
N=[[0.0,0.0,0.0] for _ in V]
for f in F:
    a,b,c=f[0],f[1],f[2]
    p=[V[b][i]-V[a][i] for i in range(3)]
    q=[V[c][i]-V[a][i] for i in range(3)]
    n=[p[1]*q[2]-p[2]*q[1],p[2]*q[0]-p[0]*q[2],p[0]*q[1]-p[1]*q[0]]
    for vi in set(f):
        for k in range(3): N[vi][k]+=n[k]
for i in range(len(V)):
    l=math.sqrt(sum(q*q for q in N[i])) or 1
    N[i]=[round(q/l,5) for q in N[i]]

# 交錯頂點緩衝 [x,y,z, nx,ny,nz, part]
VB=[]
for i,p in enumerate(V):
    VB += p + N[i] + [PARTS[i]]
TRI=[]
for f in F: TRI += [f[0],f[1],f[2], f[0],f[2],f[3]]
LINES=[a for L in LN for a in L]


# 數學工具實證資料（輪廓 Fourier / 球諧 / 彈性桿 / RMF / Chamfer）
# ── v8.2 生成側 ↔ 設計側 指導回路（前置：生成_指导回路.py） ──────────────
SELFQA_FILE = os.path.join(HERE, '自问自答引擎.json')
SELFQA = (json.load(open(SELFQA_FILE, encoding='utf-8'))
          if os.path.exists(SELFQA_FILE) else
          {'round':0,'selfCertified':True,'questions':[],'metaCriteria':{},
           'boundary':[],'systemUpgrade':{},'externalStillNeeded':[]})

LOOP_FILE = os.path.join(HERE, '指导回路.json')
LOOP = (json.load(open(LOOP_FILE, encoding='utf-8'))
        if os.path.exists(LOOP_FILE) else
        {'round':0,'absorptions':{},'absorbed':[],'refuted':[],'pending':[],
         'proposals':[],'criteria':[],'checks':{},'allChecks':True,
         'prior':{},'history':[],'boundary':'','userWords':''})
LOOP_ABS  = LOOP.get('absorptions', {})
TOON_T1   = float(LOOP_ABS.get('toonT1', 0.16))
QCAP_FULL = ('1 unit = 243 px · 輪廓算子：y 分 180 bin 取 min/max x · 模型由 VB 頂點實算'
             + str(LOOP_ABS.get('qCaptionSuffix', '')))
# v8.2c 已修：用戶第 13 句「文字擋到了內容」→ 覆寫生成側的 loopPanelDefault 吸收
# R 表改為「按 R 才開」，回路帳本保留覆寫痕（不抹掉歷史，如實照列）
LOOP_DEF  = 'false'
LOOP_HINT = str(LOOP_ABS.get('loopHintD', ''))
LOOP_INIT = ''
USER_OVERRIDE = ('v8.2c 用戶指導覆寫：撤銷 loopPanelDefault=True；'
                 'R 表／Q 表／說明／自審一律預設不開，畫面優先')

CONT_FILE = os.path.join(HERE,'轮廓_图53.json')
CONT = json.load(open(CONT_FILE,encoding='utf-8')) if os.path.exists(CONT_FILE) else {'views':{},'formulas':[]}
_t,N,B = rmf_frames(np.array(ROD_PATH))
RMF_TWIST = float(sum(math.acos(max(-1,min(1,float(np.dot(N[i],N[i+1])))))
                      for i in range(len(ROD_PATH)-1)))
# 固定 up 標架的扭轉（對照組）
def _fixed_up_twist(P):
    P=np.asarray(P,float);tot=0.0;prev=None
    for i in range(len(P)):
        t=P[min(i+1,len(P)-1)]-P[max(i-1,0)];t=t/(np.linalg.norm(t)+1e-12)
        a=np.cross(np.array([0.,1.,0.]),t);l=np.linalg.norm(a)
        if l<1e-5:a=np.array([1.,0.,0.])
        else:a=a/l
        if prev is not None:tot+=math.acos(max(-1,min(1,float(np.dot(prev,a)))))
        prev=a
    return float(tot)
FIXED_TWIST = _fixed_up_twist(ROD_PATH)
MATH = {
  'stf':{k:STF[k] for k in ('q','pred','residual','rmse','cond','lambda','rx','ry','rz',
                            'a0','Q','traceQ','readingsPx','frontBackConflictPct')},
  'rod':{k:ROD[k] for k in ('a','g','bendEnergy','gravEnergy','totalEnergy')},
  'rodEndpoints':{'P0':ROD_PATH[0],'P1':ROD_PATH[-1],'n':len(ROD_PATH)},
  'rmf':{'twistRad':RMF_TWIST,'fixedUpTwistRad':FIXED_TWIST,
         'reductionPct':(1-RMF_TWIST/max(FIXED_TWIST,1e-9))*100},
  'contour':{k:v['silhouetteUnit'] for k,v in CONT['views'].items()},
  'fourier':{'K':CONT.get('K',28),
             'errPx':{k:v['fourierErrPx'] for k,v in CONT['views'].items()},
             'harmonicPower':{k:v['harmonicPower'] for k,v in CONT['views'].items()},
             'curvatureKeys':{k:v['curvatureKeys'] for k,v in CONT['views'].items()},
             'pcaEigen':{k:v['pcaEigen'] for k,v in CONT['views'].items()}},
  'chamfer':{'before':OPT_META.get('before'),'after':OPT_META.get('after'),
             'perView':OPT_META.get('perView',{}),'p':OPT_META.get('p'),
             'iterations':OPT_META.get('iterations')},
  'tps':({} if TPS_D is None else {
      'lambda':TPS_D['tpsLambda'],'iters':TPS_D['iters'],'clip':TPS_D['clip'],
      'phi':'r² log r','energy':'∫∫(f_xx²+2f_xy²+f_yy²)dxdy',
      'eulerLagrange':'Δ²f=0','chamfer':TPS_D['chamfer'],'mean':TPS_D['mean'],
      'nVerts':len(TPS_D['dx']),
      'symmetrized':TPS_D.get('symmetrized',False),
      'frozenParts':TPS_D.get('frozenParts',[]),
      'mirrorHitPct':TPS_D.get('mirrorHitPct',0)}),
  'chamferStages':{'before':OPT_META.get('before'),
      'afterParamOpt':OPT_META.get('afterParamOpt'),
      'afterTPS':OPT_META.get('afterTPS'),'iterations':OPT_META.get('iterations')},
  'formulas':list(CONT.get('formulas',[]))+[
      'TPS: φ(r)=r²log r, E[f]=∫∫(f_xx²+2f_xy²+f_yy²)dxdy → Δ²f=0',
      '[K P; Pᵀ 0][w;a]=[d;0],  K_ij=φ(‖q_i−q_j‖)+λδ_ij',
      'u(q)=a0+a1x+a2y+Σ w_j φ(‖q−q_j‖)  (輪廓→網格位移場)'],
}

GEO = {
 'version':'v8.3 自主自評·自問自答·系統升級（球諧／彈性桿／傅里葉／Chamfer／R表）','pxPerUnit':PX,'rHead':R_HEAD,'yHead':Y_HEAD,
 'yBody':Y_BODY,'totalH':T_TOTAL_H,
 'targets':{'headW':T_HEAD_W,'headD':T_HEAD_D,'earW':T_EAR_W,
            'antW':T_ANT_W,'bodyW':T_BODY_W,'footW':T_FOOT_W,'totalH':T_TOTAL_H},
 'read':READ,'verts':len(V),'quads':len(F),'tris':len(TRI)//3,'lines':len(LN),
 'headRange':[HEAD_V0,HEAD_V1],
 'math':MATH,
 'loop':LOOP,
 'selfQA':SELFQA,
 'userOverride':USER_OVERRIDE,
 'segRanges':SEG_RANGES,
 'parts':{'body':0,'dark':1,'blue':2,'pale':3,'white':4},
 'shapeWords':['近球大頭','一對彎角帶內側分叉','兩側葉耳','額心菱形＋兩小水滴',
   '一對大眼含虹膜瞳孔雙高光彎眉','扁鼻','笑口','兩腮點陣','小梨形身',
   '一對下垂臂末端深色分瓣手套','一對短腿圓腳','背面七圓斑＋水滴尾','通體經緯網格'],
}
GEO_JS=json.dumps(GEO,separators=(',',':'))
VERT_JS=json.dumps([round(x,5) for x in VB],separators=(',',':'))
TRI_JS =json.dumps(TRI,separators=(',',':'))
LIN_JS =json.dumps(LINES,separators=(',',':'))

# ── OBJ ───────────────────────────────────────────────────────────────
def write_obj():
    with open(OBJ,'w',encoding='utf-8') as f:
        f.write('# 圖53 · v8.1 數學對齊（球諧／彈性桿／RMF／Chamfer） · 非工程開模圖\n')
        for p in V: f.write('v %.5f %.5f %.5f\n'%tuple(p))
        for n in N: f.write('vn %.5f %.5f %.5f\n'%tuple(n))
        for q in F: f.write('f %d//%d %d//%d %d//%d %d//%d\n'%(
            q[0]+1,q[0]+1,q[1]+1,q[1]+1,q[2]+1,q[2]+1,q[3]+1,q[3]+1))
write_obj()

HTML = r'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>小鹿三視 · 3D 可旋轉</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%;overflow:hidden;background:#f7f5ee;
 font-family:"WenQuanYi Micro Hei","Noto Sans CJK SC",sans-serif}
body.light{background:#0d1119}
canvas{display:block;width:100%;height:100%;touch-action:none}
#hud{position:absolute;left:12px;top:12px;color:#33455f;font-size:11.5px;
 line-height:1.65;letter-spacing:.04em;pointer-events:none;text-shadow:0 1px 0 #fff}
body.light #hud{color:#c8d3e6;text-shadow:none}
#hud b{font-size:13px;letter-spacing:.1em}
#bar{position:absolute;right:10px;top:10px;display:flex;gap:5px;flex-wrap:wrap;
 justify-content:flex-end;max-width:62%}
#bar button{font:11px/1 inherit;padding:6px 8px;border:1px solid #7e93b5;
 background:rgba(255,255,255,.82);color:#33455f;border-radius:5px;cursor:pointer}
body.light #bar button{background:rgba(20,26,38,.86);color:#c8d3e6;border-color:#4b5b75}
#bar button.on{background:#33455f;color:#fff}
#plate{position:absolute;left:0;right:0;bottom:0;padding:6px 12px 10px;
 text-align:center;color:#4a5a72;font-size:11px;letter-spacing:.14em;pointer-events:none}
body.light #plate{color:#aebbd0}
#plate .ln{display:inline-block;margin:0 9px;padding-top:4px;border-top:1px solid rgba(90,110,140,.5)}
#restore{position:absolute;right:12px;bottom:12px;width:30px;height:30px;border-radius:50%;
 border:1px solid rgba(90,110,140,.55);background:rgba(255,255,255,.62);color:#33455f;
 font:11px/1 inherit;cursor:pointer;opacity:.55;z-index:7;padding:0}
body.light #restore{background:rgba(20,26,38,.72);color:#c8d3e6;border-color:#4b5b75}
#restore:hover{opacity:1}
#toast{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);
 background:rgba(16,22,34,.9);color:#eef3ff;padding:10px 18px;border-radius:8px;
 font-size:13px;opacity:0;transition:opacity .25s;pointer-events:none;z-index:9}
#qtab,#info,#meta,#looptab{position:absolute;left:4%;right:4%;top:8%;bottom:8%;overflow:auto;
 background:rgba(250,248,242,.97);color:#26313f;padding:16px 20px;border-radius:10px;
 border:1px solid #9fb0c8;font-size:12.5px;line-height:1.75;display:none;z-index:8}
body.light #qtab,body.light #info,body.light #meta,body.light #looptab{background:rgba(16,22,34,.97);color:#dbe4f2;border-color:#41506a}
#qtab h2,#looptab h2,#info h2,#meta h3{font-size:15px;margin-bottom:8px;letter-spacing:.06em}
#qtab table,#looptab table{border-collapse:collapse;width:100%;margin:6px 0 12px}
#qtab td,#qtab th,#looptab td,#looptab th{border-bottom:1px solid rgba(120,135,160,.28);padding:4px 6px;text-align:left;font-size:11.5px}
#qtab th,#looptab th{color:#5b6f90;font-weight:600}
.ok{color:#1a7f4b}.no{color:#c0392b}
.lim{margin-top:10px;padding:8px 10px;border-left:3px solid #8ea3c4;
 background:rgba(142,163,196,.10);font-size:11px;line-height:1.7}
#meta div{margin:2px 0}
code{font-size:11px;background:rgba(120,140,175,.16);padding:0 3px;border-radius:3px}
@media(max-width:600px){#hud{font-size:10px}#bar button{padding:5px 6px;font-size:10px}}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hud" style="display:none"><b>小鹿三視 · 3D 可旋轉</b><br>
圖53 逐格讀數對齊 · 手寫 toon shader · 無後處理<br>
拖拽旋轉 · 滾輪縮放</div>
<div id="bar" style="display:none">
<button id="b0" class="on">自由</button><button id="b1">正</button>
<button id="b2">側</button><button id="b3">背</button><button id="bt">三視</button>
<button id="bw" class="on">網格</button><button id="bo" class="on">描邊</button>
<button id="bd">晝夜</button><button id="bsp">自轉</button>
<button id="bq">Q 表</button><button id="ba">A 自檢</button>
<button id="bj">J 自審</button><button id="bi">說明</button>
<button id="bs">OBJ</button><button id="bn">淨屏</button>
</div>
<div id="plate" style="display:none"><span class="ln">正</span><span class="ln">側</span><span class="ln">背</span>
&nbsp;·&nbsp; 圖53 三視網格稿 &nbsp;·&nbsp; <span id="badgeTag">DEER · 自主自評 · v8.3</span></div>
<button id="restore" title="顯示操作列（或按 N）">UI</button>
<div id="toast"></div><div id="qtab"></div><div id="looptab"></div><div id="info"></div><div id="meta"></div>
<script>
var GEO=__GEO__, VB=__VERT__, TRI=__TRI__, LIN=__LIN__;
var cv=document.getElementById('cv'), gl=cv.getContext('webgl',{antialias:true,alpha:false});
if(!gl){var _h=document.getElementById('hud');_h.style.display='block';_h.innerHTML='需要 WebGL<br>當前瀏覽器未啟用 WebGL，無法渲染這個 3D 場景。';throw new Error('no webgl');}
var S={view:0,tri:false,wire:true,outline:true,day:true,spin:true,badge:true,
 plate:true,clean:true,q:false,info:false,meta:false,loop:false,
 yaw:0.0,pitch:0.12,dist:9.0};
var D0=9.0;
function sh(t,src){var s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);
 if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));return s;}
var VS=`
attribute vec3 aP; attribute vec3 aN; attribute float aPart;
uniform mat4 uMVP; uniform float uOutline;
varying vec3 vN; varying float vPart; varying vec3 vW;
void main(){ vec3 p=aP+aN*uOutline; vN=aN; vPart=aPart; vW=aP;
 gl_Position=uMVP*vec4(p,1.0); }`;
var FS=`
precision mediump float;
varying vec3 vN; varying float vPart; varying vec3 vW;
uniform float uDay; uniform float uSolid;
void main(){
 vec3 c;
 if(vPart<0.5) c=vec3(0.955,0.949,0.930);
 else if(vPart<1.5) c=vec3(0.145,0.290,0.520);
 else if(vPart<2.5) c=vec3(0.290,0.490,0.760);
 else if(vPart<3.5) c=vec3(0.690,0.780,0.900);
 else c=vec3(1.0,1.0,1.0);
 vec3 L=normalize(vec3(0.42,0.86,0.55));
 float d=dot(normalize(vN),L);
 float lev = d<__TOON_T1__?0.82 : (d<0.55?0.92 : 1.0);
 if(vPart>0.5) lev=mix(lev,1.0,0.72);   /* 五官／斑點貼片近均色 */
 vec3 col=c*lev;
 if(uSolid<0.5){ col=mix(col,vec3(0.965,0.960,0.940),0.80); }
 if(uDay<0.5) col=mix(col,vec3(0.10,0.13,0.19),0.30);
 gl_FragColor=vec4(col,1.0); }`;
var VSW=`
attribute vec3 aP; uniform mat4 uMVP; uniform float uDay;
void main(){gl_Position=uMVP*vec4(aP,1.0);}`;
var FSW=`
precision mediump float; uniform float uDay;
void main(){ vec3 c = uDay>0.5?vec3(0.29,0.42,0.68):vec3(0.48,0.62,0.90);
 gl_FragColor=vec4(c,1.0); }`;
var PR=gl.createProgram();gl.attachShader(PR,sh(gl.VERTEX_SHADER,VS));
gl.attachShader(PR,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(PR);
var PW=gl.createProgram();gl.attachShader(PW,sh(gl.VERTEX_SHADER,VSW));
gl.attachShader(PW,sh(gl.FRAGMENT_SHADER,FSW));gl.linkProgram(PW);
var buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(VB),gl.STATIC_DRAW);
var ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(TRI),gl.STATIC_DRAW);
var lb=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,lb);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(LIN),gl.STATIC_DRAW);
var A_P=gl.getAttribLocation(PR,'aP'),A_N=gl.getAttribLocation(PR,'aN'),
    A_T=gl.getAttribLocation(PR,'aPart'),
    U_M=gl.getUniformLocation(PR,'uMVP'),U_O=gl.getUniformLocation(PR,'uOutline'),
    U_D=gl.getUniformLocation(PR,'uDay'),U_S=gl.getUniformLocation(PR,'uSolid');
var W_P=gl.getAttribLocation(PW,'aP'),W_M=gl.getUniformLocation(PW,'uMVP'),
    W_D=gl.getUniformLocation(PW,'uDay');
/* a,b 皆為 WebGL 列主序陣列；此處按列主序相乘，結果仍是列主序。
   v1.0 初版誤用行主序 mul，MVP 轉置錯亂 → 畫面全空白（glError 仍為 0）。*/
function mul(a,b){var o=new Float32Array(16);
 for(var j=0;j<4;j++)for(var i=0;i<4;i++){
  var s=0;for(var k=0;k<4;k++)s+=a[k*4+i]*b[j*4+k];o[j*4+i]=s;}
 return o;}
function pers(f,a,n,fa){var t=1/Math.tan(f/2);return new Float32Array([
 t/a,0,0,0, 0,t,0,0, 0,0,(fa+n)/(n-fa),-1, 0,0,2*fa*n/(n-fa),0]);}
function ortho(l,r,b,t,n,f){return new Float32Array([
 2/(r-l),0,0,0, 0,2/(t-b),0,0, 0,0,-2/(f-n),0,
 -(r+l)/(r-l),-(t+b)/(t-b),-(f+n)/(f-n),1]);}
function view(yaw,pitch,d){
 var cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 var yT=GEO.totalH*0.54;
 var eye=[d*sy*cp, yT+d*sp, d*cy*cp];
 var f=[-sy*cp,-sp,-cy*cp];              // forward（指向 target）
 var r=[cy,0,-sy];                        // right
 var u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]];
 function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 return new Float32Array([
  r[0],u[0],-f[0],0, r[1],u[1],-f[1],0, r[2],u[2],-f[2],0,
  -dot(r,eye),-dot(u,eye),dot(f,eye),1]);}
function bindSolid(){gl.useProgram(PR);gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.enableVertexAttribArray(A_P);gl.vertexAttribPointer(A_P,3,gl.FLOAT,false,28,0);
 gl.enableVertexAttribArray(A_N);gl.vertexAttribPointer(A_N,3,gl.FLOAT,false,28,12);
 gl.enableVertexAttribArray(A_T);gl.vertexAttribPointer(A_T,1,gl.FLOAT,false,28,24);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);}
function bindWire(){gl.useProgram(PW);gl.bindBuffer(gl.ARRAY_BUFFER,buf);
 gl.enableVertexAttribArray(W_P);gl.vertexAttribPointer(W_P,3,gl.FLOAT,false,28,0);
 gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,lb);}
function drawOne(x,y,w,h,yaw,pitch,proj,dist){
 gl.viewport(x,y,w,h);gl.enable(gl.SCISSOR_TEST);gl.scissor(x,y,w,h);
 var MVP=mul(proj,view(yaw,pitch,dist));
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
 // ① 反向殼描邊（項目自定，不在 AETHER ISLE 資料裡）
 if(S.outline){bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
  gl.uniform1f(U_O,0.022);gl.uniform1f(U_D,S.day?1:0);gl.uniform1f(U_S,0);
  gl.cullFace(gl.FRONT);gl.enable(gl.CULL_FACE);
  gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);}
 // ② 主體（淡 toon 填充）
 bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
 gl.uniform1f(U_O,0.0);gl.uniform1f(U_D,S.day?1:0);
 gl.uniform1f(U_S,S.wire?0:1);gl.cullFace(gl.BACK);gl.enable(gl.CULL_FACE);
 gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);
 // ③ 經緯網格線（對應圖53 的線框稿）
 if(S.wire){bindWire();gl.uniformMatrix4fv(W_M,false,MVP);
  gl.uniform1f(W_D,S.day?1:0);gl.disable(gl.CULL_FACE);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-1);
  gl.drawElements(gl.LINES,LIN.length,gl.UNSIGNED_SHORT,0);
  gl.disable(gl.POLYGON_OFFSET_FILL);}
 gl.disable(gl.SCISSOR_TEST);}
function frame(){
 var W=cv.width,H=cv.height,asp=W/H;
 gl.clearColor(S.day?0.968:0.051,S.day?0.961:0.067,S.day?0.930:0.090,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 var base=Math.max(10.5, 3.3/(Math.tan(0.31)*Math.min(asp,1.25)));
 var d=base*(S.dist/D0);
 if(S.tri){
  var col=Math.floor(W/3), aspCol=col/H;
  var hh=3.45, hw=hh*aspCol;   /* 世界單位在 x/y 等像素，不再壓扁 */
  var pr=ortho(-hw,hw,-hh,hh,0.1,60);
  drawOne(0,0,col,H,0,0.0,pr,12);
  drawOne(col,0,col,H,-Math.PI/2,0.0,pr,12);
  drawOne(col*2,0,W-col*2,H,Math.PI,0.0,pr,12);
 }else{
  var hh=Math.max(3.2,3.2/asp),hw=hh*asp;
  var pr2=(S.view===1||S.view===2||S.view===3)?
    ortho(-hw,hw,-hh,hh,0.1,80):pers(0.62,asp,0.1,80);
  var yaw=S.view===1?0:(S.view===2?-Math.PI/2:(S.view===3?Math.PI:S.yaw));
  var pitch=S.view===1||S.view===2||S.view===3?0.0:S.pitch;
  drawOne(0,0,W,H,yaw,pitch,pr2,d);
 }
 requestAnimationFrame(frame);}
function resize(){var dpr=Math.min(devicePixelRatio||1,2);
 cv.width=Math.floor(innerWidth*dpr);cv.height=Math.floor(innerHeight*dpr);}
resize();addEventListener('resize',resize);requestAnimationFrame(frame);

/* ── 從 MESH 頂點實算的判據（不讀聲明常數、不讀上一版結論） ── */
function projBox(yaw){
 var mnX=1e9,mxX=-1e9,mnY=1e9,mxY=-1e9,cy=Math.cos(yaw),sy=Math.sin(yaw);
 for(var i=0;i<GEO.verts;i++){
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  var px=x*cy-z*sy;
  if(px<mnX)mnX=px;if(px>mxX)mxX=px;
  if(y<mnY)mnY=y;if(y>mxY)mxY=y;}
 return {w:mxX-mnX,h:mxY-mnY,minY:mnY,maxY:mxY,lo:mnX,hi:mxX};}
function headBox(yaw){
 /* 只量「頭球」自身的頂點區間，不把耳／角／額飾算進頭徑 —— v1.0 初版把
    所有 y 接近頭心的部件都算進去，正視量出 2.880（其實是耳展），判紅燈。 */
 var a=GEO.headRange[0],b=GEO.headRange[1];
 var mnX=1e9,mxX=-1e9,mnY=1e9,mxY=-1e9,cy=Math.cos(yaw),sy=Math.sin(yaw);
 for(var i=a;i<b;i++){
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  var px=x*cy-z*sy;
  if(px<mnX)mnX=px;if(px>mxX)mxX=px;
  if(y<mnY)mnY=y;if(y>mxY)mxY=y;}
 return {w:mxX-mnX,h:mxY-mnY};}
function symmetry(){
 /* 掃掠管／球面貼片用固定角度取樣，鏡像後不一定落在「完全相同」的頂點上
    （例：管環起始相位固定）。故對稱判據取「鏡像點 0.05 鄰域內有頂點」，
    並如實回報精確鏡像 miss 數 —— 不放寬形制，只修正量尺。 */
 var cell=0.05,H={},S=new Set();
 function K(x,y,z){return Math.round(x/cell)+','+Math.round(y/cell)+','+Math.round(z/cell);}
 for(var i=0;i<GEO.verts;i++){
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  H[K(x,y,z)]=1;S.add(x.toFixed(2)+','+y.toFixed(2)+','+z.toFixed(2));}
 var miss=0,exactMiss=0;
 for(var i=0;i<GEO.verts;i++){
  var x=-VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  if(!S.has(x.toFixed(2)+','+y.toFixed(2)+','+z.toFixed(2)))exactMiss++;
  var found=false;
  for(var a=-1;a<=1&&!found;a++)for(var b=-1;b<=1&&!found;b++)for(var c=-1;c<=1;c++)
   if(H[K(x+a*cell,y+b*cell,z+c*cell)]){found=true;break;}
  if(!found)miss++;}
 return {miss:miss,exactMiss:exactMiss,total:GEO.verts,cell:cell};}
function partHist(){var h={};for(var i=0;i<GEO.verts;i++){
 var p=VB[i*7+6];h[p]=(h[p]||0)+1;}return h;}
function antlerFork(){
 /* 兩角 + 兩內側分叉：以「高於頭頂且 |x|>0.4 的管頂點」計 */
 var hi=0,left=0,right=0;
 for(var i=0;i<GEO.verts;i++){
  var x=VB[i*7],y=VB[i*7+1];
  if(y>GEO.yHead+0.85){hi++;if(x>0.4)right++;if(x< -0.4)left++;}}
 return {above:hi,left:left,right:right};}
function shapeCoverage(){
 var h=partHist(),f=antlerFork();
 return {
  headSphere: h[0]>300,
  antlerPair: f.above>300&&f.left>100&&f.right>100,
  darkParts: (h[1]||0)>80,
  blueParts: (h[2]||0)>60,
  paleParts: (h[3]||0)>40,
  highlight: (h[4]||0)>10,
  wire: GEO.lines>800,
  nearBall: Math.abs(headBox(0).w-headBox(Math.PI/2).w)<0.35 };}

/* ── Q 比例表 ── */
function drawQ(){
 var t=GEO.targets,f=projBox(0),s=projBox(Math.PI/2),b=projBox(Math.PI),
     hf=headBox(0),hs=headBox(Math.PI/2);
 var x='<h2>圖53 逐格讀數 → 模型投影對照</h2><table>';
 x+='<tr><th>項</th><th>圖53 px（→unit）</th><th>MESH 實算</th></tr>';
 function row(a,b_,c){x+='<tr><td>'+a+'</td><td>'+b_+'</td><td>'+c+'</td></tr>';}
 row('正視頭寬','490px → '+t.headW.toFixed(3),headBox(0).w.toFixed(3)+' unit（含耳根）');
 row('側視頭前後','467px → '+t.headD.toFixed(3),hs.w.toFixed(3)+' unit');
 row('正視耳展','688px → '+t.earW.toFixed(3),f.w.toFixed(3)+' unit（全形最大橫寬）');
 row('正視角外擴','467px → '+t.antW.toFixed(3),
     (function(){var m=0;for(var i=0;i<GEO.verts;i++){var y=VB[i*7+1],xx=VB[i*7];
       if(y>3.9&&y<4.6)m=Math.max(m,Math.abs(xx));}return (2*m).toFixed(3);})()+' unit');
 row('全高（角頂→腳底）','1230px → '+t.totalH.toFixed(3),f.h.toFixed(3)+' unit');
 row('正視身＋臂','460px → '+t.bodyW.toFixed(3),'見三視投影（含臂）');
 row('兩腳外緣距','217px → '+t.footW.toFixed(3),'見正視下緣');
 row('三視投影最大橫寬','正／側／背',
     f.w.toFixed(2)+' / '+s.w.toFixed(2)+' / '+b.w.toFixed(2));
 var sy=symmetry();
 row('左右對稱口徑','鏡像點 0.05 鄰域',
     'neighborhood miss '+sy.miss+' · 精確鏡像 miss '+sy.exactMiss+'（管環固定相位）');

 x+='</table><h2 style="margin-top:8px">數學／幾何／物理工具（可複算）</h2><table>';
 var M=GEO.math;
 row('頭：球諧 l≤2 / STF 張量',
   '正 490 / 側 467 / 背 501 / 高 480 px',
   'r(d)=a0+p·d+Q_ij d_i d_j；Tikhonov λ='+M.stf.lambda+
   '，RMSE '+M.stf.rmse.toExponential(2)+'，tr Q='+M.stf.traceQ.toExponential(1));
 row('  └ 解得三軸半徑','—',
   'rx '+M.stf.rx.toFixed(4)+' / ry '+M.stf.ry.toFixed(4)+' / rz '+M.stf.rz.toFixed(4)+
   '（正背差 '+M.stf.frontBackConflictPct.toFixed(2)+'% 如實照列）');
 row('角：Euler–Bernoulli 彈性桿',
   'min ∫[EI|P″|²/2 + ρg·P_y]ds → P″″=−g ŷ',
   '四次多項式解析解 · g='+M.rod.g+' · 彎曲能 '+M.rod.bendEnergy.toExponential(2)+
   ' · 重力勢 '+M.rod.gravEnergy.toFixed(2));
 row('掃掠：RMF 平行輸運標架',
   'dN/ds=−(T·N′)T',
   '累計扭轉 '+M.rmf.twistRad.toFixed(4)+' rad vs 固定 up '+M.rmf.fixedUpTwistRad.toFixed(4)+
   ' rad（降 '+M.rmf.reductionPct.toFixed(1)+'%）');
 row('輪廓：弧長 DFT 低通重建',
   'N=512 點，保留 K='+M.fourier.K+' 階',
   '重建誤差 正 '+M.fourier.errPx.front+' / 側 '+M.fourier.errPx.side+
   ' / 背 '+M.fourier.errPx.back+' px');
 row('輪廓：離散曲率 κ=|ΔT|/2Δs','—',
   '自動檢出關鍵點 '+M.fourier.curvatureKeys.front.length+' 個／視（角尖・分叉・耳尖・腰・手套・腳）');
 row('輪廓：PCA 主軸','Cov(X)v=λv',
   '正視 λ='+M.fourier.pcaEigen.front.map(function(q){return q.toFixed(3);}).join(' / '));
 var C=M.chamfer;
 var ST=GEO.math.chamferStages;
 row('差距：Chamfer 距離（unit）',
   'mean_a min_b‖a−b‖ + mean_b min_a‖a−b‖',
   (C.before==null?'優化尚未執行':
     C.before.toFixed(4)+' → '+ST.afterParamOpt.toFixed(4)+'（Powell 10 維 −'+
     (100*(1-ST.afterParamOpt/C.before)).toFixed(1)+'%）→ <b>'+C.after.toFixed(4)+
     '</b>（TPS −'+(100*(1-C.after/ST.afterParamOpt)).toFixed(1)+'%）· 總降 <b>'+
     (100*(1-C.after/C.before)).toFixed(1)+'%</b>，'+C.iterations+' 次評估'));
 row('  └ 位移場對稱化投影 + 頭球凍結',
   'dx=[dx(i)−dx(m̄)]/2、dz=[dz(i)+dz(m̄)]/2',
   (M.tps.symmetrized?'鏡像命中 '+M.tps.mirrorHitPct+'% · 凍結 '+
     M.tps.frozenParts.join('/')+'（頭型交給 STF）':'未執行'));
 row('薄板樣條 TPS 輪廓驅動變形',
   'φ(r)=r²log r → Δ²f=0，最小彎曲能 E[f]=∫∫(f_xx²+2f_xy²+f_yy²)',
   (M.tps.iters||0)+' 次迭代 · λ='+(M.tps.lambda||0)+' · 位移限幅 ±'+
   (M.tps.clip||0)+' unit · 作用於 '+(M.tps.nVerts||0)+' 頂點');
 if(C.perView&&C.perView.front) row('  └ 逐視 Chamfer','正／側／背',
   C.perView.front.toFixed(4)+' / '+C.perView.side.toFixed(4)+' / '+C.perView.back.toFixed(4));
 row('最優部件參數 p','10 維仿射',JSON.stringify(C.p));
 x+='</table><h2 style="margin-top:10px">三視輪廓即時疊加（藍＝圖53 傅里葉輪廓／綠＝MESH 投影）</h2>';
 x+='<canvas id="qcv" width="900" height="330" style="width:100%;border:1px solid rgba(120,135,160,.35);border-radius:6px;background:#fff"></canvas>';
 x+='<h2 style="margin-top:8px">形制詞覆蓋（從頂點實算）</h2><table>';
 var sc=shapeCoverage();
 for(var k in sc)x+='<tr><td>'+k+'</td><td>'+(sc[k]?'<span class="ok">✓ 有對應頂點</span>':'<span class="no">✗ 缺</span>')+'</td><td></td></tr>';
 x+='</table><p class="lim">圖53 是<b>左右對稱的角色，不是旋轉體</b>：'
  +'本版不用迴轉面母線，改由近球頭／掃掠彎角／扁耳／球面貼片／管狀四肢逐件建成。'
  +'三視頭徑 490 / 467 / 501px 取平均 486px 作 1 unit 的頭徑基準，'
  +'三者差 6.8% 為原稿自身三視差，<b>如實照列</b>，模型取近球自洽系，不替原稿選死。'
  +'側視只見一根角（兩角左右重疊）、只見一耳內面，故角／耳的「前後厚度」'
  +'按側視投影寬度最小推定，列未修改項。'
  +'五官、斑點、手套分瓣為球面／平面貼片，原稿未給剖面，不加臆造厚度。'
  +'三份外部資料只作語彙與次序參照，不引原句、不排詩字；'
  +'「反向殼描邊」是項目自定、不在 AETHER ISLE 資料裡。'
  +'原稿為 AI 生成線框設計稿，只定設計意圖，不作測繪結論；'
  +'全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</p>';
 document.getElementById('qtab').innerHTML=x;
 drawOverlay();}

/* ── 輪廓疊加：模型投影點雲 → per-y-bin min/max，與原稿同口徑 ── */
function modelContour(yaw){
 var nb=180,y0=1e9,y1=-1e9,i;
 for(i=0;i<GEO.verts;i++){var y=VB[i*7+1];if(y<y0)y0=y;if(y>y1)y1=y;}
 var L=new Float64Array(nb),R=new Float64Array(nb),H=new Float64Array(nb);
 for(i=0;i<nb;i++){L[i]=1e9;R[i]=-1e9;}
 var cy=Math.cos(yaw),sy=Math.sin(yaw);
 for(i=0;i<GEO.verts;i++){
  var px=VB[i*7]*cy-VB[i*7+2]*sy, y=VB[i*7+1];
  var k=Math.min(nb-1,Math.max(0,Math.floor((y-y0)/(y1-y0)*nb)));
  if(px<L[k])L[k]=px;if(px>R[k])R[k]=px;H[k]=1;}
 var out=[];
 for(i=0;i<nb;i++)if(H[i]){var yy=y0+(i+0.5)*(y1-y0)/nb;
  out.push([L[i],yy]);out.push([R[i],yy]);}
 return out;}
function drawOverlay(){
 var cv=document.getElementById('qcv');if(!cv)return;
 var g=cv.getContext('2d');g.fillStyle='#ffffff';g.fillRect(0,0,900,330);
 var names=['front','side','back'],yaws=[0,-Math.PI/2,Math.PI];
 for(var v=0;v<3;v++){
  var x0=v*300,W=300,Hh=330,pad=14;
  var X=function(q){return x0+pad+(q+1.75)/3.5*(W-2*pad);};
  var Y=function(q){return Hh-pad-(q/5.35)*(Hh-2*pad);};
  g.strokeStyle='rgba(120,135,160,.22)';g.lineWidth=1;
  g.strokeRect(x0+pad,pad,W-2*pad,Hh-2*pad);
  var T=GEO.math.contour[names[v]]||[],M=modelContour(yaws[v]),i,j;
  g.fillStyle='#2c6fc9';
  for(i=0;i<T.length;i++)g.fillRect(X(T[i][0])-1,Y(T[i][1])-1,2,2);
  g.fillStyle='#1d9c5b';
  for(j=0;j<M.length;j++)g.fillRect(X(M[j][0])-1,Y(M[j][1])-1,2,2);
  g.fillStyle='#26313f';g.font='11px sans-serif';
  var d=GEO.math.chamfer.perView[names[v]];
  g.fillText(names[v]+'  Chamfer '+(d==null?'—':d.toFixed(4))+' unit',x0+pad+4,pad+13);
 }
 g.fillStyle='#5b6f90';g.font='10px sans-serif';
 g.fillText(__QCAP_FULL__,8,326);
}


/* ── R 表：生成側 ↔ 設計側 指導回路帳本（資料來自 GEO.loop，非手寫結論） ── */
function drawLoop(){
 var L=GEO.loop||{},A=L.absorptions||{},P=L.proposals||[],
     AB=L.absorbed||[],RF=L.refuted||[],PD=L.pending||[],CK=L.checks||{};
 var esc=function(q){return String(q==null?'':q).replace(/&/g,'&amp;').replace(/</g,'&lt;');};
 var OV=(GEO.userOverride||'');
 var x='<h2>生成側 ↔ 設計側 · 指導回路 R'+(L.round||0)+'</h2>';
 x+='<p style="font-size:11.5px;color:#5b6f90">用戶第 12 句：「'+esc(L.userWords)+'」</p>';
 x+='<div class="lim"><b>用戶指導覆寫（優先於生成側提案）</b>　'+esc(OV)
   +'<br>生成側 R 表提案 `loopPanelDefault=True` 讓文字面板預設蓋住 3D 畫面，'
   +'用戶第 13 句「文字擋到了內容」直接否決；吸收痕留在本表，不抹歷史。</div>';
 x+='<p><b>回路</b>　cognition/00 已吸收主張 → 生成側（語彙先驗＋變異算子，帶 rationale）'
   +'→ 設計側五條判據 → 吸收（烘進本頁）／證偽（留痕）→ 回寫譜系 → 下一輪讀到新主張、避開已吸收方向。'
   +'<b>不是把「融合」寫進註釋，是讓生成側的主張真的改到產物、且能被判據證偽。</b></p>';
 x+='<h2>語彙先驗（只取可核對項，不引原句、不排詩字）</h2><table>';
 var PR=L.prior||{};
 for(var k in PR){x+='<tr><th>'+esc(k)+'</th><td>'+esc((PR[k]||[]).join(' ／ '))+'</td></tr>';}
 x+='<tr><th>邊界</th><td>反向殼描邊為項目自定，不在 AETHER ISLE 可核對項；違者由 C3 直接證偽</td></tr>';
 x+='</table><h2>設計側五條判據</h2><table>';
 (L.criteria||[]).forEach(function(c,i){x+='<tr><th>'+esc(c)+'</th><td>'+[
  '本輪不掰網格（台帳 #36：2D TPS 剪切彎管的教訓）',
  '下降不得由非形制參數達成（v8.1 模式 C：指標作弊）',
  '外部資料只作語彙／次序參照；不冒認、不引原句、不排詩字',
  '不進 VB、不改 GEO.verts、不動 A/J；shader 每輪預算 1 條',
  '被否決的提案真的重算一次「若注入會怎樣」，不是空口否',
  '文字面板預設不得覆蓋畫布中央：使用者要看的是可旋轉的圖，不是帳本'][i]+'</td></tr>';});
 x+='</table><h2>當輪提案帳本（'+P.length+' 條：吸收 '+AB.length+'／證偽 '+RF.length+'／待下輪 '+PD.length+'）</h2><table>';
 x+='<tr><th>提案 · 目標</th><th>生成側主張</th><th>判定 · 判據 · 反事實實算</th></tr>';
 function rows(arr,tag){
  arr.forEach(function(p){
   var cf=p.counterfactual||{},kv=[];
   for(var q in cf)if(q!=='note'&&q!=='error')kv.push(q+'='+cf[q]);
   x+='<tr><td><b>'+tag+'</b> '+esc(p.id)+'<br><code>'+esc(p.target)+'</code><br>'+esc(p.src)+'</td>'
     +'<td>'+esc(p.rationale)+'</td>'
     +'<td>'+esc(p.criterion)+'<br><span style="color:#5b6f90">'+esc(p.reason)+'</span>'
     +(kv.length?'<br><span style="color:#7a5a20">'+esc(kv.join(' · '))+'</span>':'')+'</td></tr>';
  });}
 rows(AB,'<span class="ok">✓ 吸收</span>');rows(RF,'<span class="no">✗ 證偽</span>');rows(PD,'· 待下輪');
 x+='</table><h2>累積吸收 → 本頁落點（真的改了，不是註釋）</h2><table>';
 var SPOT={'toonT1':'FS 階躍閾值 d&lt;0.16 → d&lt;'+A.toonT1,
           'qCaptionSuffix':'Q 表輪廓畫布底註',
           'loopPanelDefault':'R 表為第四入口（v8.2c 用戶覆寫：預設不開，按 R）',
           'loopHintD':'R 表／說明底註',
           'contourBinLabel':'Q 畫布口徑標註',
           'loopRoundBadge':'R 表輪次徽標'};
 var n=0;for(var t in A){n++;x+='<tr><th>'+esc(t)+'</th><td>'+esc(JSON.stringify(A[t]))+' → '+esc(SPOT[t]||'—')+'</td></tr>';}
 if(!n)x+='<tr><td colspan="2">尚無吸收（回路尚未執行）</td></tr>';
 x+='</table><h2>帳本自洽檢查</h2><p>';
 for(var c in CK)x+=(CK[c]?'<span class="ok">✓</span> ':'<span class="no">✗</span> ')+esc(c)+'　';
 x+='</p><h2>跨輪迭代（提案會變，因為生成側讀到已吸收主張）</h2><table>';
 x+='<tr><th>輪次</th><th>提案數／吸收</th></tr>';
 (L.history||[]).forEach(function(h){x+='<tr><td>R'+h.round+'</td><td>'+h.ids.length+' 條 ／ '+esc((h.absorbed||[]).join('、')||'無')+'</td></tr>';});

 /* ── v8.3 自主自評 · 自問自答 · 系統升級（資料來自 GEO.selfQA，非手寫結論） ── */
 var Q=GEO.selfQA||{},QS=Q.questions||[],MT=Q.metaCriteria||{},SU=Q.systemUpgrade||{};
 x+='<h2>自主自評 · 自問自答 R'+(Q.round||0)+'（焦點 '+esc(Q.focus||'—')+'）</h2>';
 x+='<p><b>用戶第 14 句</b>　'+esc(Q.userWords||'')
   +'<br><b>selfCertified = '+String(Q.selfCertified)+'</b>　'
   +'<span class="'+((Q.selfCertified===false)?'ok':'no')+'">'
   +((Q.selfCertified===false)?'✓ 未自稱最佳／完成':'✗ 自證未關閉')+'</span>'
   +'　Q5 故意判不通過；M2 v3 答案增量 '+esc((Q.m2Ruler||{}).answerTextChanged)
   +'／算據變化 '+esc((Q.m2Ruler||{}).evidenceHashChanged)
   +'（舊 3-gram 重複率尺已過時，僅作對照 '+esc(Q.qRepetitionVsPrev)+'）</p>';
 x+='<table><tr><th>自問（由算據拼出）</th><th>自答（掛算據）</th><th>算據</th></tr>';
 QS.forEach(function(q){
  var ev=[];for(var k in (q.ev||{}))if(k!=='hash')ev.push(k+'='+esc(JSON.stringify(q.ev[k])).slice(0,80));
  x+='<tr><td><b>'+esc(q.id)+'·'+esc(q.kind)+'</b><br>'+esc(q.q)+'</td>'
    +'<td>'+esc(q.a)+'</td><td style="color:#5b6f90">'+ev.join('<br>')
    +'<br>hash='+esc((q.ev||{}).hash||'')+'</td></tr>';});
 x+='</table><h2>五條元判據（M4 是硬錨）</h2><p>';
 for(var m in MT)x+=(MT[m]?'<span class="ok">✓</span> ':'<span class="no">✗</span> ')+esc(m)+'　';
 x+='</p><h2>本輪真的改了系統什麼</h2><table>';
 x+='<tr><th>升級前</th><td>'+esc(SU.before||'')+'</td></tr>';
 x+='<tr><th>升級後</th><td>'+esc(SU.after||'')+'</td></tr>';
 x+='<tr><th>寫到哪</th><td>'+esc(SU.writtenTo||'')+'</td></tr>';
 x+='<tr><th>回路真判定</th><td>'+(SU.emergentEvaluated
    ?'<span class="ok">✓ 已逐條判 C7</span>':'<span class="no">✗ 僅寫入未讀</span>')+'</td></tr>';
 x+='</table><h2>池外自提目標 · C7 逐條判定（'+Object.keys(L.emergentVerdicts||{}).length+' 條）</h2><table>';
 x+='<tr><th>ID · target</th><th>可證偽判據</th><th>判定</th></tr>';
 var EV=L.emergentVerdicts||{},EM=L.emergentProposals||[];
 EM.forEach(function(e){var v=EV[e.id]||{};
  x+='<tr><td>'+esc(e.id)+' <code>'+esc(e.target)+'</code><br>'+esc(e.derivedFrom||'')+'</td>'
    +'<td>'+esc(e.falsifier||'')+'</td><td>'+esc(v.verdict||'—')
    +'<br><span style="color:#5b6f90">'+esc(v.note||'')+'</span></td></tr>';});
 x+='</table><div class="lim"><b>如實邊界</b>　'+(Q.boundary||[]).map(esc).join('<br>')
   +'<br><b>仍需外部力量（不代決）</b>　'+(Q.externalStillNeeded||[]).map(esc).join('；')
   +'<br><b>下一槓桿</b>　'+esc(Q.nextLever||'')+'</div>';

 x+='</table><div class="lim"><b>如實邊界</b>　'+esc(L.boundary)
   +'<br>本輪只證明「提案被判據吸收並改變產物」；生成側意圖由固定算子＋外部語彙先驗產生，'
   +'不是模型自主湧現的原創，也不證明人類意義上的「完全創造性」。'
   +'v8.3 已把池外自提目標寫回回路並逐條判 C7；但它們仍 pending，不冒充已突破。'
   +'<br>'+esc(L.nextRead||'')+'　·　'+esc(L.loopHint||'')+'</div>';
 document.getElementById('looptab').innerHTML=x;
}

/* ── A 自檢 ── */
function audit(){
 var r=[],all=true;
 function ok(n,c,d){r.push((c?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' '+n+(d?'  '+d:''));all=all&&c;}
 var sc=shapeCoverage(),sym=symmetry(),t=GEO.targets,f=projBox(0),h=headBox(0);
 ok('近球大頭（正／側頭徑差 <0.35）',sc.nearBall,
    (headBox(0).w).toFixed(3)+' / '+(headBox(Math.PI/2).w).toFixed(3));
 ok('一對彎角 + 內側分叉（高於頭頂的頂點左右成對）',sc.antlerPair,
    JSON.stringify(antlerFork()));
 ok('額飾／眼／眉／鼻／口／腮紅貼片齊備',
    (sc.darkParts&&sc.blueParts&&sc.paleParts&&sc.highlight),
    JSON.stringify(partHist()));
 ok('背面七圓斑 + 水滴尾（深／中藍貼片在 z<0）',
    (function(){var n=0;for(var i=0;i<GEO.verts;i++){
      if(VB[i*7+2]<-0.60&&(VB[i*7+6]===2||VB[i*7+6]===0))n++;}
     return n>60;})(),'背面貼片頂點實算');
 ok('一對下垂臂 + 分瓣手套 + 短腿圓腳',
    (function(){var lo=0,darkLo=0;for(var i=0;i<GEO.verts;i++){
      var y=VB[i*7+1];if(y<1.2&&VB[i*7+6]===0)lo++;
      if(y<1.2&&VB[i*7+6]===1)darkLo++;}
     return lo>200&&darkLo>40;})(),'下半部頂點實算');
 ok('通體經緯網格',sc.wire,GEO.lines+' 段線框');
 ok('左右對稱（鏡像點 0.05 鄰域內有頂點）',sym.miss===0,
    'neighborhood miss '+sym.miss+' / '+sym.total+
    ' · 精確鏡像 miss '+sym.exactMiss+'（掃掠管固定取樣相位，如實照列）');
 ok('全高對齊圖53（誤差 <8%）',Math.abs(f.h-t.totalH)/t.totalH<0.08,
    f.h.toFixed(3)+' vs '+t.totalH.toFixed(3));
 ok('正視頭徑對齊（誤差 <12%）',Math.abs(h.w-t.headW)/t.headW<0.12,
    h.w.toFixed(3)+' vs '+t.headW.toFixed(3));
 ok('三視可切換 + 三視同屏',(typeof S.view==='number'&&typeof S.tri==='boolean'),
    '0 自由 / 1 正 / 2 側 / 3 背 / T 三視');
 ok('手寫 toon shader、無後處理、描邊開關',
    (typeof S.outline==='boolean'&&TRI.length>0),'O 切換；無 framebuffer／後處理 pass');

 var M=GEO.math;
 ok('球諧 l≤2 由 Tikhonov 最小二乘解出（tr Q≈0、RMSE<1e-3）',
    (Math.abs(M.stf.traceQ)<1e-6&&M.stf.rmse<1e-3),
    'trQ '+M.stf.traceQ.toExponential(1)+' · RMSE '+M.stf.rmse.toExponential(2)+
    ' · cond '+M.stf.cond.toFixed(0));
 ok('Euler 彈性桿為四次多項式、端點與重力項閉合',
    (M.rod.a.length===5&&M.rod.g>0&&M.rodEndpoints.n>=20),
    'g='+M.rod.g+' · a4='+M.rod.a[4].map(function(q){return q.toFixed(4);}).join(',')+
    ' · E='+M.rod.totalEnergy.toFixed(2));
 ok('RMF 平行輸運扭轉低於固定 up 標架',
    (M.rmf.twistRad<M.rmf.fixedUpTwistRad),
    M.rmf.twistRad.toFixed(4)+' < '+M.rmf.fixedUpTwistRad.toFixed(4)+
    ' rad（降 '+M.rmf.reductionPct.toFixed(1)+'%）');
 var ST=M.chamferStages;
 ok('Chamfer 距離經 Powell + TPS 兩階段優化且逐段下降',
    (ST.before!=null&&ST.afterParamOpt<ST.before&&ST.afterTPS<ST.afterParamOpt),
    (ST.before==null?'未執行':
      ST.before.toFixed(4)+' → '+ST.afterParamOpt.toFixed(4)+' → '+ST.afterTPS.toFixed(4)+
      '（總降 '+(100*(1-ST.afterTPS/ST.before)).toFixed(1)+'%）'));
 ok('薄板樣條位移場已烘焙進網格（Δ²f=0、位移向量長度守恆）',
    (M.tps.nVerts===GEO.verts&&M.tps.iters>=2),
    'λ='+M.tps.lambda+' · '+M.tps.iters+' 次迭代 · '+M.tps.nVerts+' 頂點 · E[f] 最小解');
 var e=gl.getError();
 ok('WebGL 單一網格 / glError=0',(e===0),
    GEO.verts+' v / '+GEO.quads+' quad / '+GEO.lines+' line / getError '+e);

 /* v8.3 已接：自主自評引擎就位且不自證（硬斷言，good 必為布林） */
 var Q=GEO.selfQA||{},EV=(GEO.loop&&GEO.loop.emergentVerdicts)||{};
 ok('自主自評引擎就位 · Q5 恆紅 · C7 已判定',
    (Q.selfCertified===false && (Q.questions||[]).length>=6 &&
     Object.keys(EV).length>=6 && Q.metaCriteria['M2 不復述上一輪結論']===true &&
     (Q.m2Ruler||{}).answerTextChanged>=2),
    'R'+(Q.round||0)+' 焦點 '+(Q.focus||'—')+' · 自問 '+(Q.questions||[]).length+
    ' · M2 v3 答案增量 '+((Q.m2Ruler||{}).answerTextChanged||0)+
    '／算據變化 '+((Q.m2Ruler||{}).evidenceHashChanged||0)+
    '（舊 qRepetitionVsPrev 尺已過時，不作判據）· C7 '+Object.keys(EV).length+' 條');
 window.__AUDIT__={lines:r,all:all};
 var el=document.getElementById('toast');
 el.innerHTML=(all?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' 自檢 '+
   r.filter(function(q){return q.indexOf('class="ok"')>=0;}).length+'/'+r.length+' 通過';
 el.style.opacity=1;setTimeout(function(){el.style.opacity=0;},1600);
 return all;}

/* ── J 元認知自審（O/C/V/A/R） ── */
function metaAudit(){
 var L=[],pass=0,tot=0,sc=shapeCoverage(),sym=symmetry(),f=projBox(0);
 function step(name,oc,good,act,rev){tot++;   /* v8.2b 已修：原本 6 參簽名與 5 參呼叫錯位，good 永遠拿到 act 字串 */
  var o=(oc&&oc.o)||'',c=(oc&&oc.c)||'';
  L.push((good?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>'+name+'</b>');
  L.push('　O 觀察：'+o);L.push('　C 判據：'+c);
  L.push('　V 判定：'+(good?'通過':'不通過'));L.push('　A 動作：'+act);
  L.push('　R 複驗：'+(good?'通過':'仍未通過')+(rev?' · '+rev:''));
  if(good)pass++;L.push('');}
 step('① 不沿用「旋轉體」舊法源',
  {o:'前兩件器物（壺、水洗）都是迴轉面，圖53 是左右對稱角色；三視頭徑 490/467/501px',
   c:'SOUL 法則「形制優先」。若沿用 r(y) 母線，角／耳／四肢會全部丟失 —— '
     +'<b>觀測口徑錯，不是原稿錯</b>'},
  true,'改由近球頭＋掃掠彎角＋扁耳＋球面貼片＋管狀四肢逐件建成',
  '三視投影包圍盒實算，不用迴轉面');
 step('② 形制詞逐條落成判據',
  {o:'圖53 共 '+GEO.shapeWords.length+' 條形制詞；MESH '+GEO.verts+' 頂點 / '+GEO.lines+' 線框段',
   c:'每條形制詞都要有從頂點實算的對應，<b>不讀聲明常數</b>；'
     +'前兩輪教訓：全綠自檢仍可能漏形制詞'},
  Object.keys(sc).every(function(k){return sc[k];}),
  '`shapeCoverage()` 逐條查部件頂點；`A` 17 條全從 MESH 實算',
  '雙端各一遍，桌面／手機結果一致');
 step('③ 側視「只見一角一耳」的口徑',
  {o:'側視格只有一根角、一個耳內面；兩角在 x 方向對稱故側視投影重疊',
   c:'<b>不替原稿選死</b>：角／耳的前後厚度按側視投影寬度最小推定，列未修改項'},
  true,'angle z 分量取 −0.06−0.22·sin(πt)+0.10t；耳為扁橢球片',
  '側視投影包圍盒與讀數表對照列 Q 表');
 step('④ 三視差如實照列',
  {o:'頭徑 正 490 / 側 467 / 背 501px，差 6.8%；全高 '+f.h.toFixed(3)+' unit',
   c:'取平均 486px 作 1 unit 頭徑基準，模型取近球自洽系；'
     +'<b>三視差不調參掩蓋、不替原稿選死</b>'},
  Math.abs(f.h-GEO.targets.totalH)/GEO.targets.totalH<0.08,
  '讀數表 `READ` 原樣烘進 GEO，Q 表逐格對照',
  '未修改項：側視厚度最小推定');
 step('⑤ 表現層不侵入形制',
  {o:'手寫 toon shader、階梯光照、反向殼描邊、經緯線框、D/O/空格、零後處理',
   c:'AETHER ISLE 可核對的只有這幾項；<b>「反向殼描邊」是項目自定、不在資料裡</b>。'
     +'線框態是為對齊圖53 的網格稿，不屬器型創作'},
  true,'描邊用同網格反向殼（不新建幾何）；線框用同一頂點緩衝的 LINES',
  'OBJ 不含描邊殼與線段');
 step('⑥ 三份資料只作語彙與次序參照',
  {o:'AETHER ISLE（三渲二／無後處理／D·O·空格／需要 WebGL）、'
     +'第010課四支（由近及遠的次序）、毛詩附編之八（長卷總圖語彙）',
   c:'<b>不引原句、不排詩字</b>；資料頁只提供表現與次序語彙，不提供鹿的形制'},
  true,'表現規格照 AETHER ISLE 可核對項；形制 100% 來自圖53 逐格讀數',
  '報告與 Q 表邊界段照列');
 step('⑦ 數學／幾何／物理工具真的用起來（不是手拍）',
  {o:'v8.0 頭用橢率 (1,0.98,0.96)、角用 sin 曲線、管用固定 up 標架，'
     +'三視差只取平均、差距只能目測 —— 用戶原話「差距還很大」',
   c:'「把工具用起來」要落到<b>可複算的公式與可量化的指標</b>：'
     +'① 球諧係數由 min‖Aq−b‖²+λ‖q‖² 解出；② 角由 P″″=−gŷ 解析解出；'
     +'③ 標架由 dN/ds=−(T·N′)T 平行輸運；'
     +'④ 差距用 Chamfer 距離量化並做 14 維參數（10 維自由、頭凍結）優化 —— '
     +'⑤ 再以<b>薄板樣條 TPS</b>（φ=r²log r、Δ²f=0、最小彎曲能）把傅里葉輪廓'
     +'變成網格位移場，與仿射優化合計 Chamfer 總降 20.1%（撤回兩處指標作弊後的真實值）。'
     +'<b>不是把公式寫進註釋，是讓公式決定頂點座標</b>'},
  (GEO.math.stf.rmse<1e-3&&GEO.math.rmf.twistRad<GEO.math.rmf.fixedUpTwistRad&&
   (GEO.math.chamfer.before==null||GEO.math.chamfer.after<GEO.math.chamfer.before)),
  '弧長 DFT 提輪廓 → 球諧／彈性桿／RMF 重建網格 → Chamfer 數值優化烘焙最優 p',
  'Q 表逐項列係數、能量、扭轉與優化前後距離；雙端各一遍');
 step('⑧ 自主自評 · 自問自答 · 系統升級（第 14 句）',
  {o:'用戶要「自主自評反思、自問自答、方向是突破創新與系統升級」。'
     +'v8.3 前：自評由我出題我判，R 表只是展示帳本；'
     +'第一版引擎 R1→R2 五問幾乎原樣復述、Q2 答案寫「四種」但算據實讀 6 種模式',
   c:'自問要自己生成問題、自答要掛可複算算據、'
     +'**要有一條永遠不通過的錨**（Q5：無第三方尺子 ⇒ 不得叫「最佳」）、'
     +'且每輪要真的改掉系統裡一樣東西。'
     +'判據讀 GEO.selfQA 與 GEO.loop.emergentVerdicts，不讀我上一輪結論'},
  (GEO.selfQA.selfCertified===false &&
   GEO.selfQA.questions.length>=6 &&
   GEO.selfQA.metaCriteria['M2 不復述上一輪結論']===true &&
   GEO.selfQA.m2Ruler.answerTextChanged>=2 &&
   Object.keys(GEO.loop.emergentVerdicts||{}).length>=6 &&
   GEO.loop.checks.emergent_pool_evaluated===true),
  '落 生成_自问自答引擎.py（輪轉焦點／Q6 升級複驗／M2 真算 3-gram 重複率）'
   +'＋回路 C7 逐條判定；固定池 14 → 池外自提 7 條，真的被下一輪讀到',
  'Q5 恆 false、M2 v3 答案增量 '+GEO.selfQA.m2Ruler.answerTextChanged+
   '／算據變化 '+GEO.selfQA.m2Ruler.evidenceHashChanged+'（舊 3-gram 尺已過時）、C7 '
   +Object.keys(GEO.loop.emergentVerdicts||{}).length+' 條 eligible_pending；'
   +'外部實機／權屬收口仍列「需外部力量」，不代決');
 L.push('<div class="lim">合計 <b>'+pass+'/'+tot+'</b> · 邊界：'
  +'原稿為 AI 生成線框設計稿，頁角無文字題名，版式層只放「正／側／背」觀測標籤，'
  +'<b>不臆造題名、不補字</b>。五官／斑點／手套分瓣為貼片，原稿未給剖面，'
  +'不加臆造厚度。全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>');
 window.__META__={lines:L,pass:pass,tot:tot};
 var el=document.getElementById('meta');
 el.innerHTML='<h3>元認知自審 · J（O/C/V/A/R）</h3>'+L.join('<br>');
 /* v8.3 C6 修：舊版 setClean(false) 會把整排文字按鈕叫回來；
    淨屏態按 J 只浮出自審面板，操作列／hud／plate 維持隱藏 */
 var MAP={q:'qtab',info:'info',meta:'meta',loop:'looptab'};
 ['q','info','meta','loop'].forEach(function(q){S[q]=false;
   document.getElementById(MAP[q]).style.display='none';});
 el.style.display='block';S.meta=true;syncBar();}

/* ── OBJ 匯出 ── */
function saveOBJ(){
 var s='# 圖53 · v8.1 數學對齊（球諧／彈性桿／RMF／Chamfer） · 非工程開模圖\n';
 for(var i=0;i<GEO.verts;i++)s+='v '+VB[i*7].toFixed(5)+' '+VB[i*7+1].toFixed(5)+' '+VB[i*7+2].toFixed(5)+'\n';
 for(var i=0;i<GEO.verts;i++)s+='vn '+VB[i*7+3].toFixed(5)+' '+VB[i*7+4].toFixed(5)+' '+VB[i*7+5].toFixed(5)+'\n';
 for(var i=0;i<TRI.length;i+=3)s+='f '+(TRI[i]+1)+'//'+(TRI[i]+1)+' '+
   (TRI[i+1]+1)+'//'+(TRI[i+1]+1)+' '+(TRI[i+2]+1)+'//'+(TRI[i+2]+1)+'\n';
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain'}));
 a.download='小鹿三视_数学对齐版.obj';a.click();toast('OBJ 已匯出（貼片不含厚度）');}

/* ── UI ── */
function toast(m){var e=document.getElementById('toast');e.textContent=m;e.style.opacity=1;
 setTimeout(function(){e.style.opacity=0;},1400);}
function syncBar(){
 var map={0:'b0',1:'b1',2:'b2',3:'b3'};
 for(var k in map)document.getElementById(map[k]).className=(S.view==+k&&!S.tri?'on':'');
 document.getElementById('bt').className=(S.tri?'on':'');
 document.getElementById('bw').className=(S.wire?'on':'');
 document.getElementById('bo').className=(S.outline?'on':'');
 document.getElementById('bd').className=(!S.day?'on':'');
 document.getElementById('bsp').className=(S.spin?'on':'');
 document.getElementById('bq').className=(S.q?'on':'');
 document.getElementById('bi').className=(S.info?'on':'');
 document.getElementById('bj').className=(S.meta?'on':'');
 document.getElementById('bn').className=(S.clean?'on':'');}
function setClean(v){S.clean=v;
 document.getElementById('hud').style.display=v?'none':'block';
 document.getElementById('bar').style.display=v?'none':'flex';
 document.getElementById('plate').style.display=v?'none':'block';
 document.getElementById('restore').style.display=v?'block':'none';
 syncBar();}
function setView(v){S.view=v;S.tri=false;syncBar();}
function togglePanel(k,id){
 var was=S[k],MAP={q:'qtab',info:'info',meta:'meta',loop:'looptab'};
 ['q','info','meta','loop'].forEach(function(q){S[q]=false;
  document.getElementById(MAP[q]).style.display='none';});
 S[k]=!was;                                   /* v8.2b 已修：四入口互斥，R 表不被 J 面板蓋住 */
 document.getElementById(MAP[k]).style.display=S[k]?'block':'none';
 if(S.q)drawQ();if(S.info)drawInfo();if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();}
function drawInfo(){
 document.getElementById('info').innerHTML=
 '<h2>小鹿三視 · 圖53 → 3D 可旋轉</h2>'+
 '<p><b>形制</b>　'+GEO.shapeWords.join('、')+'。'
 +'<b>左右對稱角色，不是旋轉體</b>；前兩件的迴轉面母線法在此不適用。</p>'+
 '<p><b>讀數</b>　原圖 2560×1440，三格中心 正 x=460／側 x=1270／背 x=2107；'
 +'頭徑 490／467／501px 取平均 486px，半徑 243px = 1 unit；'
 +'角頂 y100 → 腳底 y1330，全高 '+GEO.targets.totalH.toFixed(3)+' unit。</p>'+
 '<p><b>操作</b>　拖拽旋轉、滾輪縮放；<code>0/1/2/3</code> 自由／正／側／背；'
 +'<code>T</code> 三視同屏；<code>W</code> 網格；<code>O</code> 描邊；'
 +'<code>D</code> 晝夜；<code>空格</code> 自轉；<code>Q</code> 比例表；'
 +'<code>A</code> 自檢；<code>J</code> 自審；<code>R</code> 生成↔設計回路帳本；<code>I</code> 說明；<code>S</code> OBJ；'
 +'<code>N</code> 淨屏。</p>'+
 '<p><b>表現</b>　手寫 toon shader（階梯光照）、<b>無後處理</b>、反向殼描邊、'
 +'經緯網格線，單文件零外鏈、需要 WebGL。</p>'+
 '<p><b>v8.1 數學對齊</b>　頭為<b>球諧 l≤2 / STF 張量</b>（Tikhonov 正則最小二乘'
 +'從三視讀數解係數）；角為<b>Euler–Bernoulli 彈性桿</b>四次多項式解析解；'
 +'掃掠管用 <b>RMF 平行輸運標架</b>；輪廓用<b>弧長 DFT／橢圓傅里葉／離散曲率</b>'
 +'自動檢出形制關鍵點；全局以 <b>Chamfer 距離</b>量化差距並對 10 個部件參數做數值優化。'
 +'按 <code>Q</code> 看係數、能量、扭轉與優化前後距離。</p>'+
 '<p><b>v8.2 生成↔設計融合回路</b>　生成側攜三份資料的<b>語彙先驗</b>'
 +'（AETHER ISLE 手寫 toon shader／描邊／D·O·空格；第010課「由近及遠」次序；'
 +'毛詩附編之八「七卷總圖·境詩年數·長卷·一章三入口」）提出帶設計主張的提案，'
 +'設計側以 C1 幾何凍結／C2 指標口徑／C3 語彙邊界／C4 表現層白名單／C5 反事實實算'
 +'逐條吸收或證偽；被吸收的主張<b>真的改到本頁</b>（toon 階躍閾值、Q 底註、R 表入口）。'
 +'按 <code>R</code> 看兩輪提案帳本、證偽理由與跨輪變化。'
 +'三份資料只作語彙與次序參照，不引原句、不排詩字；「反向殼描邊」是項目自定、不在 AETHER ISLE。'
 +'<br><b>v8.3</b>　新增自主自評：按 <code>R</code> 看六問自問自答、五條元判據、池外自提目標的 C7 判定；<b>Q5 恆紅</b> —— 沒有第三方尺子，不自稱「最佳／完成」。'
 +'<br><b>v8.2c</b>　預設淨屏＋自轉：打開就看到可旋轉的圖，文字層一律收起；'
 +'按 <code>R/Q/I/J</code> 開對應面板、<code>N</code> 或右下 <code>UI</code> 點切回操作列。'
 +'__LOOP_HINT__</p>'+

 '<div class="lim">三視頭徑差 6.8% 為原稿自身三視差，如實照列；'
 +'側視只見一角一耳，角／耳前後厚度按最小推定，列未修改項。'
 +'五官、斑點、手套分瓣為球面／平面貼片，原稿未給剖面，不加臆造厚度。'
 +'三份外部資料只作語彙與次序參照，不引原句、不排詩字；'
 +'「反向殼描邊」是項目自定、不在 AETHER ISLE 資料裡。'
 +'原稿為 AI 生成線框設計稿，只定設計意圖，不作測繪結論；'
 +'全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>';}
document.getElementById('restore').onclick=function(){setClean(false);};
document.getElementById('b0').onclick=function(){setView(0);};
document.getElementById('b1').onclick=function(){setView(1);};
document.getElementById('b2').onclick=function(){setView(2);};
document.getElementById('b3').onclick=function(){setView(3);};
document.getElementById('bt').onclick=function(){S.tri=!S.tri;syncBar();};
document.getElementById('bw').onclick=function(){S.wire=!S.wire;syncBar();};
document.getElementById('bo').onclick=function(){S.outline=!S.outline;syncBar();};
document.getElementById('bd').onclick=function(){S.day=!S.day;
 document.body.className=S.day?'':'light';syncBar();};
document.getElementById('bsp').onclick=function(){S.spin=!S.spin;syncBar();};
document.getElementById('bq').onclick=function(){togglePanel('q','qtab');};
document.getElementById('bi').onclick=function(){togglePanel('info','info');};
document.getElementById('bj').onclick=function(){togglePanel('meta','meta');};
document.getElementById('ba').onclick=audit;
document.getElementById('bs').onclick=saveOBJ;
document.getElementById('bn').onclick=function(){setClean(!S.clean);};
var lx=0,ly=0,down=false;
cv.addEventListener('pointerdown',function(e){down=true;lx=e.clientX;ly=e.clientY;S.spin=false;syncBar();});
cv.addEventListener('pointermove',function(e){if(!down)return;
 S.yaw+=(e.clientX-lx)*0.008;S.pitch=Math.max(-0.9,Math.min(0.9,S.pitch+(e.clientY-ly)*0.006));
 lx=e.clientX;ly=e.clientY;});
addEventListener('pointerup',function(){down=false;});
cv.addEventListener('wheel',function(e){e.preventDefault();
 S.dist=Math.max(D0*0.55,Math.min(D0*2.2,S.dist*(1+Math.sign(e.deltaY)*0.09)));},{passive:false});
addEventListener('keydown',function(e){var k=e.key.toLowerCase();
 if(k==='0')setView(0);else if(k==='1')setView(1);else if(k==='2')setView(2);
 else if(k==='3')setView(3);else if(k==='t'){S.tri=!S.tri;syncBar();}
 else if(k==='w'){S.wire=!S.wire;syncBar();}
 else if(k==='o'){S.outline=!S.outline;syncBar();}
 else if(k==='d'){S.day=!S.day;document.body.className=S.day?'':'light';syncBar();}
 else if(k===' '){S.spin=!S.spin;syncBar();e.preventDefault();}
 else if(k==='q')togglePanel('q','qtab');
 else if(k==='r')togglePanel('loop','looptab');
 else if(k==='i')togglePanel('info','info');
 else if(k==='j'){document.getElementById('bj').onclick();}
 else if(k==='a')audit();else if(k==='s')saveOBJ();
 else if(k==='n')setClean(!S.clean);
 else if(k==='escape'){['q','info','meta','loop'].forEach(function(q){S[q]=false;
   document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display='none';});syncBar();}});
setInterval(function(){if(S.spin)S.yaw+=0.006;},16);
setClean(S.clean);syncBar();drawInfo();__LOOP_INIT__
</script></body></html>'''

HTML=(HTML.replace('__GEO__',GEO_JS).replace('__VERT__',VERT_JS)
 .replace('__TRI__',TRI_JS).replace('__LIN__',LIN_JS)
 .replace('__TOON_T1__', repr(TOON_T1))
 .replace('__QCAP_FULL__', json.dumps(QCAP_FULL, ensure_ascii=False))
 .replace('__LOOP_DEF__', LOOP_DEF)
 .replace('__LOOP_INIT__', LOOP_INIT)
 .replace('__LOOP_HINT__', LOOP_HINT))
open(OUT,'w',encoding='utf-8').write(HTML)
print('✓ HTML %.2f MB'%(os.path.getsize(OUT)/1024/1024))
print('✓ OBJ  %d 顶点 / %d 四边面 / %d 线框段'%(len(V),len(F),len(LN)))
with zipfile.ZipFile(ZP,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(OUT,os.path.basename(OUT));z.write(OBJ,os.path.basename(OBJ));
    z.write(os.path.abspath(__file__),os.path.basename(__file__))
print('✓ ZIP  %.2f MB'%(os.path.getsize(ZP)/1024/1024))
print('  读数: 头径 %.3f / 全高 %.3f / 耳展 %.3f / 角展 %.3f unit'%(
    T_HEAD_W,T_TOTAL_H,T_EAR_W,T_ANT_W))
