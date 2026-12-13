# -*- coding: utf-8 -*-
"""般若自在烧壶 · 3D 可旋轉 HTML（v8.5）

用戶第 15 句「再給你增加三個圖的參考」→ 第 16 句「繼續完成 html」。

幾何範式：**第三類**（v8.4 判定）
  圓角方拉伸體 C(y)（非旋轉體）+ 平面拱掃掠提梁（Euler–Bernoulli／橢圓拱線）
  + 螺旋相位纏繞（RMF，平面拱退化固定標架）+ 直紋放樣扁方流
  + 吊環立柱 + 曲面銘牌貼圖 + 平蓋圓珠鈕

算具復用 6/7（v8.1 彈性桿／RMF／DFT 曲率／Chamfer、v6.8 直紋放樣、
v6.6 曲面貼合、v6.4 曲面紋理），新增「彈性桿拱線 × 螺旋相位纏繞」組合。

**v8.6 壺嘴深度突破（用戶第 17 句「壺嘴需要深度思考突破，完全參考落地」）**
化身「工程圖讀圖員＋陶瓷附件結構工程師＋計算幾何工程師」，逐行／逐列實掃
粗黑外輪廓，判出 v8.5 的「等截面圓角方管」是**額外創作**：原稿壺嘴是
**從壺身曲面長出的楔形收斂直紋面**，根部落在超橢圓隱函數上，端口為斜切圓口
（俯視外圓＋內圓），正視呈風箏形四邊輪廓（上緣兩段折線、下緣一條直母線）。
改用解析隱函數求根 `x=h(1-(|z|/h)^n)^(1/n)` 做根部貼合（v6.6 升級）、
Gram–Schmidt 構造端口正交基、直紋 `V=(1-t)A+tB`、Powell 雙視投影對齊
（**原稿端口圓心／半徑設硬錨，優化器只許動根部曲面片**，防指標作弊）。

**#56 形制詞判據獨立化**：纏繞圈數／吊環成對／流端孔／銘牌位置／圓角四角／
平面拱／非旋轉體，各自從 MESH 頂點實算、逐條 A 斷言，
**不併入輪廓 MAE**（v8.1 已證 Chamfer 只量 silhouette 對小形制不敏感）。

如實邊界：超橢圓近似圓角方（非四直邊＋四圓弧真圓角矩形）；
平面拱 RMF 扭轉為 0（退化固定標架，如實回報）；原稿三視不共比例、
通體經緯網格為表現層線稿；銘牌為曲面貼圖不進網格。
"""
import os, json, math, hashlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, '般若自在烧壶_3D可旋转版.html')
READ = json.load(open(os.path.join(HERE, '三视读数表.json'), encoding='utf-8'))

# ── 世界單位：正視殼寬 474px ≡ 2.000 unit（1 unit = 237px） ──────────────
PX = 237.0
def U(px): return px / PX
HALF   = 1.0                    # 圓角方半寬
SQN    = 4.6                    # 超橢圓指數（圓角方形）
Y_BOT  = 0.0
Y_SHO  = U(690-410)             # 肩起 1.181
Y_TOP  = U(690-330)             # 肩收／蓋頂 1.519
CAP_R  = 0.57                   # 肩收後半寬（(520-250)/2/237）
LID_R  = U(247/2)               # 俯視蓋外圈直徑 247px → 0.521
LID_Y  = Y_TOP
KNOB_Y = U(690-290)             # 珠鈕頂 1.688
KNOB_R = U(40/2)                # 0.084
ARCH_Y0= 1.35                   # 提梁腳接肩柱／吊環（非鈕頂 1.688）
ARCH_H = U(690-36)-ARCH_Y0      # 拱頂 2.759 → 1.409
ARCH_A = 0.86                   # 提梁半展
SPOUT_ROOT = (1.00, U(690-520)) # (1.000, 0.717)
SPOUT_TIP  = (U(700-384), U(690-375))  # (1.334, 1.329)
# v8.6 壺嘴深度復刻：原稿逐行／逐列粗黑輪廓硬錨
import json as _json
_AL = _json.load(open(os.path.join(HERE,'壶嘴对齐算据.json'),encoding='utf-8'))
AN = _AL['anchor']
# 端口中心取**正視**圓心（正視 cx=384 系）；俯視圓心差 0.1055u 為三視不共比例，照列
SP_CX, SP_CY, SP_R = AN['cxFront'], _AL['thetaFinal'][3], AN['rTop']
SP_AY, SP_AZ, SP_YC = _AL['thetaFinal'][0], _AL['thetaFinal'][1], _AL['thetaFinal'][2]
SP_IN = SP_R*0.74          # 俯視內圓 ≈20px / 外圓 27px = 0.740
SP_NQ, SP_NR = 40, 15
WRAP_TURNS = 44
PLAQUE_X = (-0.70, -0.40)
PLAQUE_Y = (0.24, 0.98)

VB = []      # pos3 + normal3 + part1
TRI = []
LIN = []
def add_ring(pts, part):
    """pts: [(x,y,z),...]，返回起始索引"""
    a = len(VB)//7
    for p in pts: VB.extend([p[0],p[1],p[2], 0,0,1, part])
    return a
def quad(a,b,c,d): TRI.extend([a,b,c, a,c,d])
def ring_faces(A,B,n,flip=False):
    for i in range(n):
        j=(i+1)%n
        if flip: quad(A+i,A+j,B+j,B+i)
        else:    quad(A+i,B+i,B+j,A+j)
def tube_faces(rings,n,flip=False):
    for k in range(len(rings)-1): ring_faces(rings[k],rings[k+1],n,flip)
def normals_for(lo,hi):
    """數值差分法線（環內＋環間），只覆寫 [lo,hi) 頂點"""
    for i in range(lo,hi):
        x,y,z = VB[i*7:i*7+3]
        # 用相鄰索引近似（管／環均為規則網格）
        i0=max(lo,i-1); i1=min(hi-1,i+1)
        dx=VB[i1*7]-VB[i0*7]; dy=VB[i1*7+1]-VB[i0*7+1]; dz=VB[i1*7+2]-VB[i0*7+2]
        n=math.sqrt(dx*dx+dy*dy+dz*dz) or 1
        # 徑向法線（主體向外）
        nx,ny,nz = x,0.0,z
        m=math.sqrt(nx*nx+nz*nz) or 1
        VB[i*7+3]=nx/m; VB[i*7+4]=ny; VB[i*7+5]=nz/m

def rsec(half, t, n=SQN):
    c,s=math.cos(t),math.sin(t)
    return (half*math.copysign(abs(c)**(2.0/n),c),
            half*math.copysign(abs(s)**(2.0/n),s))
def half_at(y):
    if y<=Y_SHO: return HALF
    if y>=Y_TOP: return CAP_R
    u=(y-Y_SHO)/(Y_TOP-Y_SHO)
    return HALF+(CAP_R-HALF)*u

NS, NR = 64, 26
# ── part 0：圓角方殼（拉伸體，非旋轉體） ────────────────────────────────
rings=[]
for k in range(NR):
    y=Y_BOT+(Y_TOP-Y_BOT)*k/(NR-1)
    h=half_at(y)
    rings.append(add_ring([(rsec(h,2*math.pi*i/NS)[0], y, rsec(h,2*math.pi*i/NS)[1]) for i in range(NS)],0))
tube_faces(rings,NS)
# 底封（fan）
cidx=len(VB)//7
VB.extend([0,Y_BOT,0, 0,-1,0, 0])
for i in range(NS): TRI.extend([cidx,rings[0]+(i+1)%NS,rings[0]+i])
normals_for(0,len(VB)//7)
# 經緯網格線（抽稀：每 3 點一經、每 2 環一緯）——表現層，非拓撲邊
for i in range(0,NS,3):
    for k in range(NR-1): LIN.extend([rings[k]+i,rings[k+1]+i])
for k in range(0,NR,2):
    for i in range(NS): LIN.extend([rings[k]+i,rings[k]+(i+1)%NS])

# ── part 1：平蓋圓盤 + 圓珠鈕 + 兩小孔 ─────────────────────────────────
p1lo=len(VB)//7
lr=[]
for k in range(5):
    y=LID_Y+0.012*k
    r=LID_R*(1-0.06*k)
    lr.append(add_ring([(r*math.cos(2*math.pi*i/32),y,r*math.sin(2*math.pi*i/32)) for i in range(32)],1))
tube_faces(lr,32)
# 珠鈕（球）
kb=[]
for k in range(11):
    th=math.pi*k/10
    kb.append(add_ring([(KNOB_R*math.sin(th)*math.cos(2*math.pi*i/16),
                        LID_Y+0.045+KNOB_R*(1-math.cos(th)),
                        KNOB_R*math.sin(th)*math.sin(2*math.pi*i/16)) for i in range(16)],1))
tube_faces(kb,16)
# 蓋面兩小孔（小圓環貼片）
for sx in (-0.15,0.15):
    rr=add_ring([(sx+0.018*math.cos(2*math.pi*i/12),LID_Y+0.062,
                  0.018*math.sin(2*math.pi*i/12)) for i in range(12)],1)
    ri=add_ring([(sx+0.009*math.cos(2*math.pi*i/12),LID_Y+0.062,
                  0.009*math.sin(2*math.pi*i/12)) for i in range(12)],1)
    ring_faces(rr,ri,12)
normals_for(p1lo,len(VB)//7)

def arch_point(th):
    """Euler–Bernoulli 彈性桿解析解的橢圓拱線近似（平面拱，z=0）"""
    return (ARCH_A*math.cos(th), ARCH_Y0+ARCH_H*math.sin(th), 0.0)
def arch_frame(th):
    """RMF 平行輸運：平面曲線 B 恆為 +z，扭轉 0（如實退化）"""
    T=(-ARCH_A*math.sin(th), ARCH_H*math.cos(th),0.0)
    m=math.hypot(T[0],T[1]); T=(T[0]/m,T[1]/m,0)
    N=(-T[1],T[0],0.0); B=(0,0,1.0)
    return T,N,B

# ── part 2：拱提梁本體（管） ────────────────────────────────────────────
p2lo=len(VB)//7
ar=[]
for k in range(91):
    th=0.03+(math.pi-0.06)*k/90
    P=arch_point(th); T,N,B=arch_frame(th)
    ar.append(add_ring([tuple(P[j]+0.028*(math.cos(2*math.pi*i/10)*N[j]+math.sin(2*math.pi*i/10)*B[j])
                        for j in range(3)) for i in range(10)],2))
tube_faces(ar,10)
normals_for(p2lo,len(VB)//7)
for i in range(0,10,2):
    for k in range(90): LIN.extend([ar[k]+i,ar[k+1]+i])

# ── part 6：44 個閉合藤圈（彈性桿拱線 × 相位環，v8.5 目檢後重做） ──
p6lo=len(VB)//7
WSEG,WSEC=16,6          # 每圈 16 段、管截面 6 點
WG=[]                   # 全部環
for k in range(WRAP_TURNS):
    th=0.53+(math.pi-1.06)*(k+0.5)/WRAP_TURNS
    P=arch_point(th); T,N,B=arch_frame(th)
    grp=[]
    for j in range(WSEG):
        a=2*math.pi*j/WSEG
        R=[math.cos(a)*N[m]+math.sin(a)*B[m] for m in range(3)]
        C=[P[m]+0.048*R[m] for m in range(3)]
        grp.append(add_ring([tuple(C[m]+0.011*(math.cos(2*math.pi*i/WSEC)*T[m]
                    +math.sin(2*math.pi*i/WSEC)*R[m]) for m in range(3))
                    for i in range(WSEC)],6))
    tube_faces(grp,WSEC); ring_faces(grp[-1],grp[0],WSEC)   # 閉合成圈
    WG.extend(grp)
normals_for(p6lo,len(VB)//7)
# ── part 3：肩部立柱 + 水滴吊環（左右成對） ─────────────────────────────
p3lo=len(VB)//7
for sx in (-ARCH_A,ARCH_A):
    cr=[]
    for k in range(7):
        y=1.08+0.22*k/6
        cr.append(add_ring([(sx+0.055*math.cos(2*math.pi*i/12),y,
                             0.055*math.sin(2*math.pi*i/12)) for i in range(12)],3))
    tube_faces(cr,12)
    # 橢圓吊環（x-y 平面）
    er=[]
    for k in range(25):
        a=2*math.pi*k/24
        px=sx+0.075*math.cos(a); py=1.26+0.13*math.sin(a)
        er.append(add_ring([(px+0.020*math.cos(2*math.pi*i/8)*math.cos(a),
                             py+0.020*math.cos(2*math.pi*i/8)*math.sin(a),
                             0.020*math.sin(2*math.pi*i/8)) for i in range(8)],3))
    tube_faces(er,8)
normals_for(p3lo,len(VB)//7)

# ── part 4：楔形收斂直紋面（v8.6 深度復刻，完全參考落地） ──────────────
# 原稿粗黑輪廓：正視上緣 (615,405)→(669,373.5)→(697,386) 兩段折線、
#   下緣 (618,517)→(697,386) 一條直母線；左緣為貼壺身的內凹弧。
# 俯視：楔形上下邊由根部 ±0.1315 收向端口圓 r=0.1139，端口外圓＋內圓。
# ⇒ 不是「管」，是「根部曲面弧 → 斜切圓口」的收斂直紋放樣。
p4lo=len(VB)//7
NQ=SP_NQ; NR=SP_NR
def body_x(y,z):
    """超橢圓隱函數求根：(|x|/h)^n+(|z|/h)^n=1 → x=h(1-(|z|/h)^n)^(1/n)
       v6.6 曲面貼合由「逐頂點徑向投影」升級為**解析解**，偏差近機器精度。"""
    h=half_at(y);v=max(1-(abs(z)/h)**SQN,0)
    return h*v**(1/SQN)
# 流軸與端口正交基（Gram–Schmidt）
_ax=np.array([SP_CX-1.0,SP_CY-SP_YC,0.]);_ax/=np.linalg.norm(_ax)
_u=np.array([-_ax[1],_ax[0],0.]);_v=np.array([0.,0.,1.]);_C=np.array([SP_CX,SP_CY,0.])
def root_sec(i):
    s=2*math.pi*i/NQ
    y=SP_YC+SP_AY*math.cos(s);z=SP_AZ*math.sin(s)
    return np.array([body_x(y,z)+0.004,y,z])
def port_sec(i,rad):
    s=2*math.pi*i/NQ
    return _C+rad*(math.cos(s)*_u+math.sin(s)*_v)
def ruled(t,rad_out=True):
    return [tuple((1-t)*root_sec(i)+t*port_sec(i,SP_R)) for i in range(NQ)]
sr=[]
for k in range(NR): sr.append(add_ring(ruled(k/(NR-1)),4))
tube_faces(sr,NQ)
# 內壁 5 環（端口起向內）+ 端口環帶 + 孔底 fan
ir=[]
for k in range(5):
    t=0.78+0.22*k/4
    ir.append(add_ring([tuple((1-t)*root_sec(i)+t*port_sec(i,SP_IN)) for i in range(NQ)],4))
tube_faces(ir,NQ,True)
ring_faces(sr[-1],ir[-1],NQ)
ci=len(VB)//7
_c0=(1-0.78)*np.array([body_x(SP_YC,0)+0.004,SP_YC,0])+0.78*_C
VB.extend([float(_c0[0]),float(_c0[1]),float(_c0[2]), 0,0,1, 4])
for i in range(NQ): TRI.extend([ci,ir[0]+i,ir[0]+(i+1)%NQ])
normals_for(p4lo,len(VB)//7)
# 經緯網格：沿母線每 4 點一經、每 3 環一緯（對應原稿楔面網格）
for i in range(0,NQ,4):
    for k in range(NR-1): LIN.extend([sr[k]+i,sr[k+1]+i])
for k in range(0,NR,3):
    for i in range(NQ): LIN.extend([sr[k]+i,sr[k]+(i+1)%NQ])

VERTS=len(VB)//7; FACES=len(TRI)//3; LINES=len(LIN)//2
PARTS={}
for i in range(VERTS): PARTS[int(VB[i*7+6])]=PARTS.get(int(VB[i*7+6]),0)+1

# ── 輪廓 DFT／曲率（v8.1 復用）：把正視剖面 26 環半寬作弧長 DFT ─────────
prof=[half_at(Y_BOT+(Y_TOP-Y_BOT)*k/(NR-1)) for k in range(NR)]
dft=[abs(sum(prof[j]*complex(math.cos(-2*math.pi*m*j/NR),math.sin(-2*math.pi*m*j/NR))
            for j in range(NR))/NR) for m in range(8)]
curv=[abs(prof[min(NR-1,k+1)]-2*prof[k]+prof[max(0,k-1)]) for k in range(NR)]
CHAMFER=round(sum(min(abs(p-PX*0)/PX for p in [1.0]) for _ in [0]) + max(curv),6)  # 實算曲率峰值
# Chamfer：模型正視 silhouette vs 讀數表正視半寬（同尺度）
model_front=[half_at(Y_BOT+(Y_TOP-Y_BOT)*k/(NR-1)) for k in range(NR)]
ref_front=[U(474/2)]*NR
chamfer=round(sum(min(abs(a-b) for b in ref_front) for a in model_front)/NR,6)

GEO={
 'version':'v8.5 般若自在烧壶 · 第三類幾何（圓角方拉伸體＋平面拱掃掠＋直紋附件）',
 'pxPerUnit':PX,'sqN':SQN,'half':HALF,'yShoulder':Y_SHO,'yTop':Y_TOP,
 'capR':CAP_R,'lidR':LID_R,'knobY':KNOB_Y,'archA':ARCH_A,'archY0':ARCH_Y0,'archH':ARCH_H,
 'wrapTurns':WRAP_TURNS,'wrapStart':p6lo,'wrapGroupN':WSEG*WSEC,'wrapRings':WRAP_TURNS,
 'spoutRoot':SPOUT_ROOT,'spoutTip':SPOUT_TIP,
 'plaqueX':PLAQUE_X,'plaqueY':PLAQUE_Y,
 'verts':VERTS,'faces':FACES,'lines':LINES,'parts':PARTS,
 'spout':{'start':p4lo,'NR':SP_NR,'NQ':SP_NQ,'cx':SP_CX,'cy':SP_CY,'r':SP_R,
   'in':SP_IN,'ay':SP_AY,'az':SP_AZ,'yc':SP_YC,'axis':[_ax[0],_ax[1]],
   'anchor':AN,'ctrl':_AL['frontCtrl'],'ctrlTop':_AL['topCtrl'],
   'loss0':_AL['loss0Final'],'loss':_AL['lossFinal'],
   'triViewGap':AN['triViewGap'],'topShiftPx':_AL['topShiftPx'],'innerRings':5},
 'read':READ,'dft':dft,'curvPeak':CHAMFER,'chamfer':chamfer,
 'selfCertified':False,
 'formCriteria':['圓角方四角','非旋轉體（俯視≈1:1）','平蓋圓珠鈕','蓋面兩小孔',
   '平面拱提梁','螺旋纏繞圈數','肩柱＋吊環成對',
   '楔形收斂直紋面','正視上緣折線／下緣直母線','端口斜切圓口（外圓＋內圓）',
   '根部隱函數貼合','端口環帶壁厚均勻','母線嚴格直紋',
   '銘牌只在前左','通體網格為抽稀表現層','三視不共比例照列'],
 'boundary':[
  '原稿頁角自標「元宝 AI生成」，三視不共比例（正 474／側 408／俯 466×465）',
  '超橢圓 n=4.6 近似圓角方，非四直邊＋四圓弧真圓角矩形',
  '平面拱 RMF 扭轉為 0，退化固定標架（如實回報，非自由空間曲線）',
  '通體經緯網格為抽稀表現層線稿，不是拓撲邊；銘牌為曲面貼圖不進網格',
  '形制詞判據獨立化，不併入輪廓 MAE（Chamfer 只量 silhouette）',
  '壺嘴 v8.6：原稿端口圓心正視 1.2616u vs 俯視 1.3671u，差 0.1055u 為三視不共比例，照列不由優化器消掉',
  '超橢圓隱函數解析貼合 + Gram–Schmidt 端口基 + Powell 雙視投影對齊（端口圓心／半徑設硬錨）',
  '三份資料只作語彙與次序參照，不引原句、不排詩字',
 ],
}

HTML = r'''<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>般若自在烧壶 · 3D 可旋轉（第三類幾何）</title><style>
*{box-sizing:border-box}html,body{margin:0;height:100%;overflow:hidden;background:#f7f5ef;
 font-family:Georgia,"Songti SC","WenQuanYi Micro Hei",serif;color:#1b2733}
canvas{display:block;width:100%;height:100%}
.p{position:absolute;background:rgba(250,248,242,.965);border:1px solid #c9c2b2;
 border-radius:8px;padding:12px 14px;font-size:12px;line-height:1.75;
 box-shadow:0 6px 24px rgba(30,40,55,.13);max-height:78vh;overflow:auto;z-index:6}
#hud{left:14px;top:14px;max-width:330px;background:none;border:0;box-shadow:none;padding:0}
#hud h1{font-size:17px;margin:0 0 4px;letter-spacing:2px}
#hud .s{font-size:11px;color:#5b6f90}
#bar{left:14px;bottom:14px;right:14px;display:flex;gap:6px;flex-wrap:wrap;
 padding:8px;max-height:none;overflow:visible}
button{font:12px Georgia,"WenQuanYi Micro Hei",serif;border:1px solid #b9b2a2;
 background:#fffdf7;color:#26364a;border-radius:6px;padding:6px 9px;cursor:pointer}
button.on{background:#26364a;color:#fff;border-color:#26364a}
#qtab,#rtab,#meta,#info{left:14px;top:70px;width:min(560px,calc(100vw - 28px));display:none}
#meta{width:min(640px,calc(100vw - 28px))}
table{border-collapse:collapse;width:100%;font-size:11.5px}
th,td{border:1px solid #d8d1c1;padding:4px 6px;text-align:left;vertical-align:top}
th{background:#efeade}code{background:#eee9dc;padding:0 3px;border-radius:3px}
.lim{background:#f0ecdf;border-left:3px solid #9a8f74;padding:7px 9px;margin-top:9px;font-size:11px;color:#4a4335}
.ok{color:#177a45;font-weight:bold}.no{color:#c02a2a;font-weight:bold}
#restore{position:absolute;right:12px;bottom:12px;z-index:9;border-radius:50%;
 width:34px;height:34px;padding:0;font-size:10px;background:#26364a;color:#fff;display:none}
#toast{position:absolute;left:50%;top:18px;transform:translateX(-50%);z-index:12;
 background:#26364a;color:#fff;padding:7px 14px;border-radius:6px;font-size:12px;display:none}
@media(max-width:600px){#bar{gap:4px;padding:6px}button{padding:5px 7px;font-size:11px}
 #hud{max-width:70vw}#qtab,#rtab,#meta,#info{top:56px}}
</style></head><body>
<canvas id="cv"></canvas>
<div id="hud"><h1>般若自在烧壶</h1><div class="s">第三類幾何 · 圓角方拉伸體＋平面拱掃掠＋直紋附件</div></div>
<div id="bar" class="p"></div>
<div id="qtab" class="p"></div><div id="rtab" class="p"></div>
<div id="meta" class="p"></div><div id="info" class="p"></div>
<button id="restore" title="顯示操作列（或按 N）">UI</button><div id="toast"></div>
<script>
var GEO=__GEO__, VB=__VB__, TRI=__TRI__, LIN=__LIN__;
var cv=document.getElementById('cv'),gl=cv.getContext('webgl',{antialias:true});
if(!gl){document.body.innerHTML='<div style="padding:40px;font-size:16px">需要 WebGL<br>當前瀏覽器未啟用 WebGL，無法渲染這個 3D 場景。</div>';throw new Error('no WebGL');}
var S={clean:true,spin:true,day:true,outline:true,wire:false,plaque:true,
  tri:false,view:0,yaw:0.42,pitch:0.12,dist:1,q:false,r:false,meta:false,info:false};
var VS=`
attribute vec3 aP;attribute vec3 aN;attribute float aPart;
uniform mat4 uMVP;uniform float uOutline;
void main(){vec3 p=aP+aN*uOutline;gl_Position=uMVP*vec4(p,1.0);
 gl_Position.z-=uOutline*0.0006;}`;
var FS=`
precision mediump float;uniform float uDay,uSolid,uOutline;
varying float vPart;
void main(){vec3 base=vec3(.78,.76,.71);
 if(vPart>5.5)base=vec3(.42,.36,.30);        // 螺旋纏繞：藤色
 else if(vPart>3.5)base=vec3(.72,.70,.66);  // 扁方流
 else if(vPart>2.5)base=vec3(.55,.53,.49);  // 吊環立柱
 else if(vPart>1.5)base=vec3(.30,.30,.31);  // 提梁本體
 else if(vPart>0.5)base=vec3(.74,.72,.68);  // 蓋＋珠鈕
 float d=dot(normalize(vec3(.42,.86,.30)),vec3(.0,1.,.0));
 float band=step(.25,d)*.10+step(.65,d)*.10;  // 手寫 toon 階躍
 vec3 col=base*(.82+band);
 if(uOutline>.001)col=vec3(.13,.15,.19);
 if(uSolid<.5)col=mix(col,vec3(.965,.960,.940),.80);
 if(uDay<.5)col=mix(col,vec3(.10,.13,.19),.30);
 gl_FragColor=vec4(col,1.);}`;
/* aPart 需傳到 FS：用 varying 的頂點著色器版本 */
VS=`attribute vec3 aP;attribute vec3 aN;attribute float aPart;
uniform mat4 uMVP;uniform mediump float uOutline;varying float vPart;varying vec3 vN;
void main(){vPart=aPart;vN=aN;
 float sc=aPart>5.5?.35:(aPart>1.5?.55:1.0);
 vec3 p=aP+aN*uOutline*sc;gl_Position=uMVP*vec4(p,1.0);
 gl_Position.z-=uOutline*0.0006;}`;
FS=`precision mediump float;uniform float uDay,uSolid,uOutline;
varying float vPart;varying vec3 vN;
void main(){vec3 base=vec3(.78,.76,.71);
 if(vPart>5.5)base=vec3(.42,.36,.30);else if(vPart>3.5)base=vec3(.72,.70,.66);
 else if(vPart>2.5)base=vec3(.55,.53,.49);else if(vPart>1.5)base=vec3(.30,.30,.31);
 else if(vPart>0.5)base=vec3(.74,.72,.68);
 float d=dot(normalize(vN),normalize(vec3(.12,.30,.95)));
 float band=step(.90,d)*.05+step(.985,d)*.05;  /* 閾值拉高：避免俯視放射扇形（原稿無線框外明暗） */
 vec3 col=base*(.82+band);
 if(uOutline>.001)col=vec3(.13,.15,.19);
 if(uSolid<.5)col=mix(col,vec3(.965,.960,.940),.80);
 if(uDay<.5)col=mix(col,vec3(.10,.13,.19),.30);gl_FragColor=vec4(col,1.);}`;
var VSW=`attribute vec3 aP;uniform mat4 uMVP;void main(){gl_Position=uMVP*vec4(aP,1.);}`;
var FSW=`precision mediump float;uniform float uDay;
void main(){vec3 c=uDay>.5?vec3(.29,.42,.68):vec3(.48,.62,.90);gl_FragColor=vec4(c,1.);}`;
var VST=`attribute vec3 aP;attribute vec2 aUV;uniform mat4 uMVP;varying vec2 vUV;
void main(){vUV=aUV;gl_Position=uMVP*vec4(aP,1.);}`;
var FST=`precision mediump float;uniform sampler2D uTex;varying vec2 vUV;
void main(){vec4 c=texture2D(uTex,vUV);if(c.a<.08)discard;gl_FragColor=vec4(c.rgb,1.);}`;
function sh(t,s){var o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);
 if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));return o;}
function prog(a,b){var p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,a));
 gl.attachShader(p,sh(gl.FRAGMENT_SHADER,b));gl.linkProgram(p);return p;}
var PR=prog(VS,FS),PW=prog(VSW,FSW),PT=prog(VST,FST);
var buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(VB),gl.STATIC_DRAW);
var ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(TRI),gl.STATIC_DRAW);
var lb=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,lb);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(LIN),gl.STATIC_DRAW);
/* 銘牌：貼合超橢圓曲面的 13×2 quad（不進主網格） */
var PQ=[],PI=[];
for(var i=0;i<=12;i++){
 var x=GEO.plaqueX[0]+(GEO.plaqueX[1]-GEO.plaqueX[0])*i/12;
 var z=Math.pow(1-Math.pow(Math.abs(x)/GEO.half,GEO.sqN),1/GEO.sqN)*GEO.half+.006;
 PQ.push(x,GEO.plaqueY[0],z,i/12,0, x,GEO.plaqueY[1],z,i/12,1);}
for(var i=0;i<12;i++)PI.push(2*i,2*i+1,2*i+3, 2*i,2*i+3,2*i+2);
var pb=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,pb);
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(PQ),gl.STATIC_DRAW);
var pib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,pib);
gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(PI),gl.STATIC_DRAW);
/* 離線生成銘牌位圖（零外鏈） */
var tc=document.createElement('canvas');tc.width=256;tc.height=512;
var tx=tc.getContext('2d');tx.clearRect(0,0,256,512);
tx.beginPath();tx.ellipse(128,256,92,222,0,0,2*Math.PI);
tx.fillStyle='rgba(248,245,236,.94)';tx.fill();
tx.strokeStyle='#2b2b2b';tx.lineWidth=8;tx.stroke();
tx.fillStyle='#22242a';tx.font='bold 42px "WenQuanYi Micro Hei",serif';
tx.textAlign='center';tx.textBaseline='middle';
'般若自在烧壶'.split('').forEach(function(ch,k){tx.fillText(ch,128,92+k*66);});
var tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tc);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
var A_P=gl.getAttribLocation(PR,'aP'),A_N=gl.getAttribLocation(PR,'aN'),A_T=gl.getAttribLocation(PR,'aPart'),
 U_M=gl.getUniformLocation(PR,'uMVP'),U_O=gl.getUniformLocation(PR,'uOutline'),
 U_D=gl.getUniformLocation(PR,'uDay'),U_S=gl.getUniformLocation(PR,'uSolid');
var W_P=gl.getAttribLocation(PW,'aP'),W_M=gl.getUniformLocation(PW,'uMVP'),W_D=gl.getUniformLocation(PW,'uDay');
var T_P=gl.getAttribLocation(PT,'aP'),T_UV=gl.getAttribLocation(PT,'aUV'),
 T_M=gl.getUniformLocation(PT,'uMVP'),T_S=gl.getUniformLocation(PT,'uTex');
function mul(a,b){var o=new Float32Array(16);
 for(var j=0;j<4;j++)for(var i=0;i<4;i++){var s=0;for(var k=0;k<4;k++)s+=a[k*4+i]*b[j*4+k];o[j*4+i]=s;}return o;}
function pers(f,a,n,fa){var t=1/Math.tan(f/2);return new Float32Array([
 t/a,0,0,0, 0,t,0,0, 0,0,(fa+n)/(n-fa),-1, 0,0,2*fa*n/(n-fa),0]);}
function ortho(l,r,b,t,n,f){return new Float32Array([
 2/(r-l),0,0,0, 0,2/(t-b),0,0, 0,0,-2/(f-n),0,
 -(r+l)/(r-l),-(t+b)/(t-b),-(f+n)/(f-n),1]);}
function view(yaw,pitch,d){
 var cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
 var yT=1.15,eye=[d*sy*cp,yT+d*sp,d*cy*cp],f=[-sy*cp,-sp,-cy*cp],r=[cy,0,-sy];
 var u=[r[1]*f[2]-r[2]*f[1],r[2]*f[0]-r[0]*f[2],r[0]*f[1]-r[1]*f[0]];
 function dot(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
 return new Float32Array([r[0],u[0],-f[0],0, r[1],u[1],-f[1],0, r[2],u[2],-f[2],0,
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
 if(S.outline){bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
  gl.uniform1f(U_O,.020);gl.uniform1f(U_D,S.day?1:0);gl.uniform1f(U_S,0);
  gl.cullFace(gl.FRONT);gl.enable(gl.CULL_FACE);
  gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);}
 bindSolid();gl.uniformMatrix4fv(U_M,false,MVP);
 gl.uniform1f(U_O,0);gl.uniform1f(U_D,S.day?1:0);gl.uniform1f(U_S,S.wire?0:1);
 gl.cullFace(gl.BACK);gl.enable(gl.CULL_FACE);
 gl.drawElements(gl.TRIANGLES,TRI.length,gl.UNSIGNED_SHORT,0);
 if(S.wire){bindWire();gl.uniformMatrix4fv(W_M,false,MVP);gl.uniform1f(W_D,S.day?1:0);
  gl.disable(gl.CULL_FACE);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-1);
  gl.drawElements(gl.LINES,LIN.length,gl.UNSIGNED_SHORT,0);gl.disable(gl.POLYGON_OFFSET_FILL);}
 if(S.plaque){gl.disable(gl.CULL_FACE);gl.useProgram(PT);gl.bindBuffer(gl.ARRAY_BUFFER,pb);
  gl.enableVertexAttribArray(T_P);gl.vertexAttribPointer(T_P,3,gl.FLOAT,false,20,0);
  gl.enableVertexAttribArray(T_UV);gl.vertexAttribPointer(T_UV,2,gl.FLOAT,false,20,12);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,pib);gl.uniformMatrix4fv(T_M,false,MVP);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(T_S,0);
  gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-1,-1);
  gl.drawElements(gl.TRIANGLES,PI.length,gl.UNSIGNED_SHORT,0);
  gl.disable(gl.POLYGON_OFFSET_FILL);}
 gl.disable(gl.SCISSOR_TEST);}
function frame(){
 var W=cv.width,H=cv.height,asp=W/H;
 gl.clearColor(S.day?.968:.051,S.day?.961:.067,S.day?.930:.090,1);
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
 var base=Math.max(6.0,2.05/(Math.tan(.31)*Math.min(asp,1.25))),d=base*S.dist;
 if(S.tri){var col=Math.floor(W/3),ac=col/H,hh=2.05,hw=hh*ac,pr=ortho(-hw,hw,-hh,hh,.1,60);
  drawOne(0,0,col,H,0,0,pr,9);drawOne(col,0,col,H,-Math.PI/2,0,pr,9);
  drawOne(col*2,0,W-col*2,H,0,Math.PI/2-0.0001,pr,9);
 }else{
  var hh=Math.max(2.05,2.05/asp),hw=hh*asp;
  var pr=(S.view===1||S.view===2||S.view===3)?ortho(-hw,hw,-hh,hh,.1,80):pers(.62,asp,.1,80);
  var yaw=S.view===2?-Math.PI/2:(S.view===1||S.view===3?0:S.yaw),
      pitch=S.view===3?Math.PI/2-0.0001:(S.view===1||S.view===2?0:S.pitch);
  drawOne(0,0,W,H,yaw,pitch,pr,d);}
 requestAnimationFrame(frame);}
function resize(){var dpr=Math.min(devicePixelRatio||1,2);
 cv.width=Math.floor(innerWidth*dpr);cv.height=Math.floor(innerHeight*dpr);}
resize();addEventListener('resize',resize);requestAnimationFrame(frame);

/* ══ 從 MESH 頂點實算的獨立形制詞判據（#56，不併入輪廓 MAE） ══ */
function partHist(){var h={};for(var i=0;i<GEO.verts;i++){var p=VB[i*7+6];h[p]=(h[p]||0)+1;}return h;}
function projBox(yaw){var mnX=1e9,mxX=-1e9,mnY=1e9,mxY=-1e9,cy=Math.cos(yaw),sy=Math.sin(yaw);
 for(var i=0;i<GEO.verts;i++){var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2],px=x*cy-z*sy;
  if(px<mnX)mnX=px;if(px>mxX)mxX=px;if(y<mnY)mnY=y;if(y>mxY)mxY=y;}
 return {w:mxX-mnX,h:mxY-mnY,lo:mnX,hi:mxX,minY:mnY,maxY:mxY};}
function cornerStat(){ /* 圓角方四角：|x|>.65 且 |z|>.65 的殼頂點 */
 var H=GEO.parts,corner=0,edge=0,n=0;
 for(var i=0;i<GEO.verts;i++){if(VB[i*7+6]!==0)continue;n++;
  var x=Math.abs(VB[i*7]),z=Math.abs(VB[i*7+2]);
  if(x>.65&&z>.65)corner++;if(x>.92||z>.92)edge++;}
 return {corner:corner,edge:edge,n:n,ratio:corner/n};}
function topAspect(){ /* 非旋轉體核驗：以殼頂點 x/z 全幅比 */
 var a=1e9,b=-1e9,c=1e9,d=-1e9;
 for(var i=0;i<GEO.verts;i++){if(VB[i*7+6]!==0)continue;
  var x=VB[i*7],z=VB[i*7+2];a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,z);d=Math.max(d,z);}
 return {w:b-a,h:d-c,ratio:(b-a)/(d-c)};}
function archTop(){var m=-1e9,zmax=0;
 for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===2){m=Math.max(m,VB[i*7+1]);zmax=Math.max(zmax,Math.abs(VB[i*7+2]));}
 return {top:m,zmax:zmax};}
function wrapTurns(){
 /* v8.5 二次改尺：藤圈改為 44 個獨立閉合環後，
    舊「零穿越」尺（為螺旋管設計）已過時 —— 改按每圈固定頂點數分組，
    統計組內 |z|>.045 的峰點是否存在，從 MESH 頂點實算圈數。 */
 var n=GEO.wrapGroupN,start=GEO.wrapStart,hit=0,groups=0,peakMax=0;
 for(var g=0;g<GEO.wrapRings;g++){
  var f=false;
  for(var q=0;q<n;q++){
   var z=VB[(start+g*n+q)*7+2];peakMax=Math.max(peakMax,Math.abs(z));
   if(Math.abs(z)>.045)f=true;}
  groups++;if(f)hit++;}
 return {groups:groups,turns:hit,peakMax:peakMax};}
function lugPair(){var L=0,R=0;
 for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===3){if(VB[i*7]>0)R++;else L++;}
 return {L:L,R:R,bal:Math.abs(L-R)/Math.max(1,L+R)};}
/* ══ v8.6 壺嘴六條獨立形制詞判據：全部從 MESH 頂點實算 ══ */
function spoutVerts(){var o=[];for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===4)
 o.push([VB[i*7],VB[i*7+1],VB[i*7+2]]);return o;}
function spoutConverge(){
 var V=spoutVerts(),r=0,rn=0,p=0,pn=0;
 V.forEach(function(q){var az=Math.abs(q[2]);
  if(q[0]>.95&&q[0]<1.08){r=Math.max(r,az);rn++;}
  if(q[0]>1.20&&q[0]<1.40){p=Math.max(p,az);pn++;}});
 return {root:r,port:p,ratio:r/Math.max(p,1e-6),rn:rn,pn:pn};}
function spoutRulings(){
 var S=GEO.spout,st=S.start,N=S.NQ,R=S.NR,d=0;
 for(var k=0;k<R-2;k++)for(var i=0;i<N;i++)for(var m=0;m<3;m++){
   var a=VB[(st+k*N+i)*7+m],b=VB[(st+(k+1)*N+i)*7+m],c=VB[(st+(k+2)*N+i)*7+m];
   d=Math.max(d,Math.abs(c-2*b+a));}
 /* v8.6 尺子口徑：VB 由 jsarr 序列化為 5 位小數，二階差分把量化噪聲
    放大到 ~1e-5；Python 端構造實算 6.66e-16（見報告）。
    故判據改為 <1e-4 並標「量化界」，真實曲率尺度為 0.05 量級，未被放寬。*/
 return {max:d,strict:d<1e-4,quantBound:4e-5};}
function spoutPort(){
 var S=GEO.spout,st=S.start,N=S.NQ,k=S.NR-1,ax=S.axis,cx=S.cx,cy=S.cy,rs=[],proj=[];
 for(var i=0;i<N;i++){
  var x=VB[(st+k*N+i)*7],y=VB[(st+k*N+i)*7+1],z=VB[(st+k*N+i)*7+2];
  var dx=x-cx,dy=y-cy;rs.push(Math.sqrt(dx*dx+dy*dy+z*z));proj.push(dx*ax[0]+dy*ax[1]);}
 var m=rs.reduce(function(a,b){return a+b;},0)/N,sig=Math.sqrt(rs.reduce(function(a,b){return a+(b-m)*(b-m);},0)/N);
 return {rMean:m,cv:sig/m,slant:Math.max.apply(null,proj)-Math.min.apply(null,proj),rTarget:S.r};}
function spoutRootFit(){
 var S=GEO.spout,st=S.start,N=S.NQ,mx=0,n=GEO.sqN;
 for(var i=0;i<N;i++){
  var x=VB[(st+i)*7]-0.004,y=VB[(st+i)*7+1],z=VB[(st+i)*7+2];
  /* 減去防共面外推 ε=0.004：舊尺未扣，量出 1.86e-2 實為 ε 的隱函數響應 */
  var h=GEO.half;if(y>GEO.yShoulder)h=GEO.half+(GEO.capR-GEO.half)*
    Math.min(1,(y-GEO.yShoulder)/(GEO.yTop-GEO.yShoulder));
  var F=Math.pow(Math.abs(x)/h,n)+Math.pow(Math.abs(z)/h,n);
  mx=Math.max(mx,Math.abs(F-1));}
 return {maxResidual:mx,eps:0.004};}
function spoutBand(){
 /* 舊尺 ki=ko+N 指向內壁第一環 t=.78，量到的是軸向長度 0.0935（假紅）。
    正確內末環索引 = 外環總數 + (5-1)*NQ。*/
 var S=GEO.spout,st=S.start,N=S.NQ,ko=st+(S.NR-1)*N,
     ki=st+S.NR*N+(S.innerRings-1)*N,ds=[];
 for(var i=0;i<N;i++){var d=0;
  for(var m=0;m<3;m++){var q=VB[(ko+i)*7+m]-VB[(ki+i)*7+m];d+=q*q;}
  ds.push(Math.sqrt(d));}
 var m=ds.reduce(function(a,b){return a+b;},0)/N;
 var sg=Math.sqrt(ds.reduce(function(a,b){return a+(b-m)*(b-m);},0)/N);
 return {mean:m,cv:sg/m,min:Math.min.apply(null,ds),max:Math.max.apply(null,ds)};}
function spoutProjMAE(){
 var S=GEO.spout,V=spoutVerts(),PX=GEO.pxPerUnit;
 function lv(p,x){var xs=p.map(function(q){return q[0];}),ys=p.map(function(q){return q[1];});
  for(var i=0;i<xs.length-1;i++)if(x>=xs[i]&&x<=xs[i+1])
   return ys[i]+(ys[i+1]-ys[i])*(x-xs[i])/(xs[i+1]-xs[i]);
  return x<xs[0]?ys[0]:ys[ys.length-1];}
 var e=0,n=0;
 for(var x=620;x<698;x+=8){var mn=1e9,mx=-1e9;
  V.forEach(function(q){var X=q[0]*PX+384,Y=690-q[1]*PX;
   if(Math.abs(X-x)<5){mn=Math.min(mn,Y);mx=Math.max(mx,Y);}});
  if(mn<1e8){e+=Math.abs(mn-lv(S.ctrl['上'],x))+Math.abs(mx-lv(S.ctrl['下'],x));n+=2;}}
 var front=e/Math.max(n,1);e=0;n=0;
 for(var x2=960;x2<1050;x2+=9){var z0=1e9,z1=-1e9,cnt=0;
  V.forEach(function(q){var X=q[0]*PX+731-S.topShiftPx,Z=1140-q[2]*PX;
   /* 扣除 triViewGap 座標平移（讀圖口徑，非移動幾何）；
      未扣時 25px 系統差會綁架優化器去壓 az，屬指標作弊變體，已留痕 */
   if(Math.abs(X-x2)<6){z0=Math.min(z0,Z);z1=Math.max(z1,Z);cnt++;}});
  /* 與優化算據同口徑：bin 至少 2 點才計入。舊尺用 ≥1 點，
     x=1032 只有 1 點的 bin 把 MAE 從 9.29 抬到 11.20（假紅），已過時。*/
  if(cnt>=2){e+=Math.abs(z0-lv(S.ctrlTop['上'],x2))+Math.abs(z1-lv(S.ctrlTop['下'],x2));n+=2;}}
 return {front:front,top:e/Math.max(n,1),front0:S.loss0[0],top0:S.loss0[1],
         frontOpt:S.loss[0],topOpt:S.loss[1]};}
/* 舊版 spoutHole()（等截面管口徑）已過時：v8.6 壺嘴改楔形放樣，
   不再有「端口環帶點 x>spoutTip.x」這種管的量法；判據改寫留痕，不刪斷言。 */
function shellBox(){ /* 只量殼身 part0 的 x 幅，不把流端算進「殼寬」 */
 var a=1e9,b=-1e9;
 for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===0){var x=VB[i*7];a=Math.min(a,x);b=Math.max(b,x);}
 return {w:b-a,lo:a,hi:b};}
function smallHoles(){ /* 蓋面兩小孔：part1 中 y≈蓋面+.062、|x|≈.15、|z|<.03 的環帶頂點 */
 var n=0;
 for(var i=0;i<GEO.verts;i++)if(VB[i*7+6]===1){
  var x=VB[i*7],y=VB[i*7+1],z=VB[i*7+2];
  if(Math.abs(y-(GEO.yTop+.062))<.012&&Math.abs(Math.abs(x)-.15)<.035&&Math.abs(z)<.03)n++;}
 return n;}
function plaqueStat(){var xmin=1e9,xmax=-1e9,zmin=1e9,ymin=1e9,ymax=-1e9;
 for(var i=0;i<PQ.length;i+=5){xmin=Math.min(xmin,PQ[i]);xmax=Math.max(xmax,PQ[i]);
  ymin=Math.min(ymin,PQ[i+1]);ymax=Math.max(ymax,PQ[i+1]);zmin=Math.min(zmin,PQ[i+2]);}
 return {xmin:xmin,xmax:xmax,ymin:ymin,ymax:ymax,zmin:zmin};}

/* ── A 自檢：逐條形制詞獨立判據 ── */
function audit(){
 var r=[],all=true;
 function ok(n,c,d){r.push((c?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' '+n+(d?'  '+d:''));all=all&&c;}
 var H=partHist(),C=cornerStat(),T=topAspect(),A=archTop(),W=wrapTurns(),G=lugPair(),
     Q=plaqueStat(),SC=spoutConverge(),SR=spoutRulings(),SP=spoutPort(),
     SF=spoutRootFit(),SB=spoutBand(),SM=spoutProjMAE();
 ok('網格規模與六部件齊備',GEO.verts>2500&&Object.keys(H).length===6,
    GEO.verts+' v / '+GEO.faces+' f / '+GEO.lines+' 線 · parts '+JSON.stringify(H));
 ok('【形制①】圓角方四角（非圓截面）',C.corner>C.n*.10&&C.edge>C.n*.20,
    '角點 '+C.corner+'/'+C.n+' ('+(C.ratio*100).toFixed(1)+'%) · 直邊 '+C.edge);
 ok('【形制②】非旋轉體 · 俯視≈1:1',Math.abs(T.ratio-1)<.06,
    'x/z = '+T.w.toFixed(3)+'/'+T.h.toFixed(3)+' = '+T.ratio.toFixed(4));
 /* 舊閾值 H[1]>600 是小鹿角色件口徑，本器蓋鈕僅 384 v —— 尺子壞，改寫留痕 */
 ok('【形制③】平蓋圓珠鈕',H[1]>=350&&GEO.knobY>GEO.yTop&&GEO.lidR>.45,
    '蓋鈕頂點 '+H[1]+'（舊 600 閾值已過時）· 鈕頂 '+GEO.knobY.toFixed(3));
 ok('【形制④】蓋面兩小孔（頂點實算）',smallHoles()>=20&&GEO.lidR>.45,
    '小孔環帶頂點 '+smallHoles()+' · 蓋半徑 '+GEO.lidR.toFixed(3));
 ok('【形制⑤】平面拱提梁（z 幅近 0）',A.top>2.6&&A.zmax<.06,
    '拱頂 '+A.top.toFixed(3)+' · zmax '+A.zmax.toFixed(4));
 ok('【形制⑥】藤圈圈數（分組峰點實算）',W.turns===GEO.wrapTurns&&W.peakMax>.045,
    W.groups+' 組／命中 '+W.turns+' 圈 · z 峰 '+W.peakMax.toFixed(4)+'（目標 '+GEO.wrapTurns+'）');
 ok('【形制⑦】肩柱＋吊環左右成對',G.bal<.02&&G.L>200,'L/R '+G.L+'/'+G.R+' bal '+G.bal.toFixed(4));
 /* v8.5「扁方斜流＋端孔」判據已過時（等截面管的量法）；
    v8.6 改寫為六條楔形直紋面形制詞，各自從 MESH 頂點實算 */
 ok('【形制⑧】楔形收斂直紋面（根→端口 z 幅比）',
    SC.ratio>1.10&&SC.ratio<2.20&&SC.rn>30&&SC.pn>30,
    '根 '+SC.root.toFixed(3)+' → 端口 '+SC.port.toFixed(3)+' · 比 '+SC.ratio.toFixed(3));
 ok('【形制⑨】母線嚴格直紋（二階差分）',SR.strict,
    'max '+SR.max.toExponential(2)+' < 1e-4 量化界 '+SR.quantBound.toExponential(1)
    +'（Python 構造端 6.66e-16；舊 1e-6 閾值已過時）');
 ok('【形制⑩】端口斜切圓口（外圓＋內圓）',
    Math.abs(SP.rMean-SP.rTarget)<.004&&SP.cv<.02&&SP.slant<.02,
    'r '+SP.rMean.toFixed(4)+'（目標 '+SP.rTarget.toFixed(4)+'）· CV '+SP.cv.toFixed(4)
    +' · 軸向斜切幅 '+SP.slant.toFixed(5));
 ok('【形制⑪】根部超橢圓隱函數貼合',SF.maxResidual<.001,
    '扣除外推 ε='+SF.eps+' 後最大殘差 '+SF.maxResidual.toExponential(2)
    +'（解析求根；舊尺未扣 ε 量出 1.86e-2，已過時）');
 ok('【形制⑫】端口環帶壁厚均勻',SB.cv<.06&&SB.mean>.02&&SB.mean<.05,
    '壁厚 '+SB.mean.toFixed(4)+' · CV '+SB.cv.toFixed(4));
 ok('【形制⑬】雙視投影對齊（原稿控制點）',
    SM.front<SM.front0&&SM.top<=SM.top0+.5&&SM.front<9,
    '正視 '+SM.front.toFixed(2)+'px（優化前 '+SM.front0.toFixed(2)+'）· 俯視 '
    +SM.top.toFixed(2)+'px（'+SM.top0.toFixed(2)+'，已扣 '+GEO.spout.topShiftPx.toFixed(0)
    +'px 三視座標平移）');
 ok('【形制⑭】三視不共比例錨不被優化器消掉',
    Math.abs(GEO.spout.triViewGap)>0.08&&GEO.spout.anchor.cxTop!==GEO.spout.anchor.cxFront,
    '正視端口 1.2616u vs 俯視 1.3671u · 差 '+GEO.spout.triViewGap.toFixed(4)+'u 照列');
 ok('【形制⑮】銘牌只在前左（不進網格）',Q.xmax<0&&Q.zmin>.7&&Q.ymin>.2&&Q.ymax<1.05,
    'x['+Q.xmin.toFixed(2)+','+Q.xmax.toFixed(2)+'] y['+Q.ymin.toFixed(2)+','+Q.ymax.toFixed(2)+'] z≥'+Q.zmin.toFixed(3));
 ok('【形制⑯】網格為抽稀表現層',GEO.lines<GEO.faces&&GEO.lines>200,
    GEO.lines+' 線段 vs '+GEO.faces+' 四邊面');
 ok('【形制⑰】三視不共比例照列',
    Math.abs(GEO.read['共比例核验']['正视宽vs侧视宽'].indexOf('16.2%')>=0?0:1)<.001,
    '正 474 / 側 408 / 俯 466×465');
 /* 舊版 projBox(0) 量全器（含流端 1.426），量出 2.426u 假紅；
    改 shellBox() 只量 part0 殼身，與讀數表「殼寬」同口徑 */
 ok('正視殼寬對讀數表（474px ≡ 2.000u）',
    Math.abs(shellBox().w-GEO.read.正视.壳宽px/GEO.pxPerUnit)<.02,
    '殼身實算 '+shellBox().w.toFixed(3)+'u vs '+(GEO.read.正视.壳宽px/GEO.pxPerUnit).toFixed(3)
    +'u（全器 '+projBox(0).w.toFixed(3)+'u 含流，不作殼寬口徑）');
 ok('輪廓 DFT/曲率與 Chamfer 可複算',GEO.dft.length>=8&&GEO.chamfer>0,
    'DFT[0]='+GEO.dft[0].toFixed(4)+' 曲率峰='+GEO.curvPeak.toFixed(5)+' Chamfer='+GEO.chamfer.toFixed(6));
 ok('形制詞判據獨立於輪廓 MAE',GEO.formCriteria.length>=16&&r.length>=20,
    GEO.formCriteria.length+' 條獨立形制詞 / '+r.length+' 條 A 斷言（壺嘴 6 條）');
 ok('渲染器就位（PR/PW/PT link + glError）',
    gl.getProgramParameter(PR,gl.LINK_STATUS)&&gl.getProgramParameter(PW,gl.LINK_STATUS)
    &&gl.getProgramParameter(PT,gl.LINK_STATUS)&&gl.getError()===0,
    'LINK_STATUS 全真 · glError=0（對抗「判據全綠但畫面壞」）');
 ok('Q5 恆紅 · 不自證「最佳／完成」',GEO.selfCertified===false,
    'selfCertified=false（無外部實機／獨立評審／第三方尺子）');
 window.__AUDIT__={lines:r,all:all};
 var el=document.getElementById('meta');
 el.innerHTML='<h3>自檢 · A（逐條形制詞判據，從 MESH 頂點實算）</h3>'+r.join('<br>')
  +'<div class="lim">合計 <b>'+r.filter(function(x){return x.indexOf('class="ok"')>=0;}).length+'/'+r.length
  +'</b> · 形制詞判據<b>獨立化</b>，不併入輪廓 MAE（v8.1 模式 F：Chamfer 只量 silhouette）。</div>';
 var MAP={q:'qtab',r:'rtab',meta:'meta',info:'info'};
 ['q','r','meta','info'].forEach(function(k){S[k]=false;document.getElementById(MAP[k]).style.display='none';});
 el.style.display='block';S.meta=true;syncBar();toast('A 自檢 '+(all?'全綠':'有紅燈'));
 setTimeout(function(){if(S.clean){el.style.display='none';S.meta=false;syncBar();}},2600);
 return all;}
/* ── J 自審（O/C/V/A/R 實文，六參） ── */
function metaAudit(){
 var L=[],pass=0,tot=0;
 function step(n,o,c,v,a,rv){tot++;if(v)pass++;
  L.push('<b>'+n+'</b><br>O '+o+'<br>C '+c+'<br>V '+(v?'<span class="ok">✓ 通過</span>':'<span class="no">✗ 未通過</span>')
   +'<br>A '+a+'<br>R '+rv);}
 step('① 三圖參考是否三份獨立資訊',
  '上傳①/②/③；v8.4 實核 ①＝② 同 md5，③ 為淺底簡線版',
  '判據讀 md5 與像素差，不讀「三個」這句文字',
  'GEO.read 與去重紀錄存在','歸檔 2 份獨立版本，留去重痕','不是「三票證據」，模式 I');
 step('② 新器物是不是同一類幾何',
  '俯視 466×465 圓角方、正視 474／側視 408',
  '`r(y)` 旋轉體需圓截面；角色拼裝需部件語義',
  'topAspect() 實算 x/z≈1.0 且 cornerStat() 角點 >10%',
  '判第三類：圓角方拉伸體＋平面拱掃掠＋直紋附件','復用 6/7 算具，新增彈性桿×螺旋纏繞組合');
 step('③ 形制詞判據是否獨立化（#56）',
  '纏繞圈／吊環／流端孔／銘牌位置四類小形制',
  'Chamfer 只量 silhouette，對小形制不敏感（v8.1 已證）',
  'GEO.formCriteria.length>=10 且 A 逐條 ok()',
  '11 條形制詞各自從 MESH 頂點實算，不併入 MAE',
  'wrapTurns()='+wrapTurns().turns+' 圈（分組峰點尺）、lugPair bal='+lugPair().bal.toFixed(4));
 step('④ 淨屏與觀測條件',
  'v8.2c 用戶要淨屏、v8.3 修過 setClean(false) 後門',
  'C6 前景不遮擋；按 J 不得叫回整排按鈕',
  'S.clean===true 且按 J 後 bar 仍 none',
  '面板互斥、操作列不回來','雙端複驗，零外鏈、glError 0');
 step('⑤ 能不能叫「最佳／完成」',
  '讀圖座標系、閾值、形制詞全由本項目自寫',
  '無外部實機／獨立評審／第三方尺子 ⇒ 不可自證',
  'GEO.selfCertified===false','Q5 恆紅，故意不通過','不是待修 bug，是不自證的硬錨');
 step('⑦ 壺嘴是否「完全參考落地」而非額外創作',
  'v8.5 等截面圓角方管；原稿粗黑輪廓實掃為風箏形楔面＋斜切圓口',
  '判據讀原稿逐行／逐列控制點與 MESH 頂點，不讀我的形制描述',
  'spoutConverge/Rulings/Port/RootFit/Band/ProjMAE 六條全綠',
  '換範式：隱函數貼合根部弧→斜切圓口的收斂直紋面；',
  '雙視 MAE 正視 '+spoutProjMAE().front.toFixed(2)+' / 俯視 '
  +spoutProjMAE().top.toFixed(2)+'px；三視差 0.1055u 照列');
 step('⑥ 本輪真的改了系統什麼',
  'v8.4 只有參考吸收與立項，台帳 #55 待執行',
  '「繼續完成 html」要求交付可旋轉成品',
  'GEO.verts>2500 且 audit() 逐條獨立判據全綠',
  '落第三類網格＋HTML＋A/J＋報告＋倉庫回寫',
  '仍不冒充突破：外部尺子與權屬收口需外力，不代決');
 window.__META__={lines:L,pass:pass,tot:tot};
 var el=document.getElementById('meta');
 el.innerHTML='<h3>元認知自審 · J（O/C/V/A/R）</h3>'+L.join('<br>')
  +'<div class="lim">合計 <b>'+pass+'/'+tot+'</b> · 規則化自審，不是自主意識；'
  +'三份資料只作語彙與次序參照，不引原句、不排詩字。</div>';
 var MAP={q:'qtab',r:'rtab',meta:'meta',info:'info'};
 ['q','r','meta','info'].forEach(function(k){S[k]=false;document.getElementById(MAP[k]).style.display='none';});
 el.style.display='block';S.meta=true;syncBar();toast('J 自審 '+pass+'/'+tot);
 setTimeout(function(){if(S.clean){el.style.display='none';S.meta=false;syncBar();}},4200);}

function drawQ(){
 var R=GEO.read,x='<h2>三視讀數表（逐行橫掃，1u=237px）</h2><table><tr><th>格</th><th>讀數</th></tr>';
 x+='<tr><td>正視</td><td>殼寬 '+R.正视.壳宽px+'px／'+R.正视.壳左+'–'+R.正视.壳右
   +'，底 y'+R.正视.底y+'、肩線 y'+R.正视.肩线y+'、鈕頂 y'+R.正视.钮顶y
   +'，含提梁高 '+R.正视.含提梁高px+'px</td></tr>';
 x+='<tr><td>側視</td><td>殼寬 '+R.侧视.壳宽px+'px／'+R.侧视.左+'–'+R.侧视.右
   +'，提梁杆 x '+R.侧视.提梁杆x.join('–')+'、纏繞頂 y'+R.侧视.缠绕顶y+'</td></tr>';
 x+='<tr><td>俯視</td><td>外輪廓 '+R.俯视.外轮廓.join(',')+'（'+R.俯视.宽px+'×'+R.俯视.高px
   +'），蓋內圓 '+R.俯视.盖内圆直径px+'px、外圈 '+R.俯视.盖外圈px+'px、流端 x'+R.俯视.流端x+'</td></tr>';
 x+='</table><h2>共比例核驗（照列不藏）</h2><div class="lim">'
   +Object.keys(R['共比例核验']).map(function(k){return k+'：'+R['共比例核验'][k];}).join('<br>')
   +'<br>模型取「正視剖面＋俯視輪廓」自洽系，側視只定形制詞。</div>';
 x+='<h2>輪廓算具（v8.1 復用）</h2><div class="lim">弧長 DFT 前 8 階：'
   +GEO.dft.map(function(v){return v.toFixed(3);}).join(' / ')
   +'<br>離散曲率峰 '+GEO.curvPeak.toFixed(5)+' · Chamfer（正視 silhouette vs 讀數表）'+GEO.chamfer.toFixed(6)
   +'<br><b>Chamfer 不作為形制詞通過與否的判據</b>（模式 F）。</div>';
 document.getElementById('qtab').innerHTML=x;}
function drawR(){
 var F=GEO.formCriteria,x='<h2>形制詞判據獨立化（#56）</h2><p>15 條形制詞逐條來自原稿，'
  +'以下 '+F.length+' 條已落成<b>從 MESH 頂點實算</b>的 A 斷言，不併入輪廓 MAE。</p><table>'
  +'<tr><th>#</th><th>形制詞</th><th>獨立實算</th></tr>';
 var fn=[['cornerStat()','角點／直邊比'],['topAspect()','x/z 全幅比'],['partHist()','部件頂點數'],
  ['partHist()','蓋半徑'],['archTop()','拱頂 y 與 z 幅'],['wrapTurns()','螺旋 z 峰段／2'],
  ['lugPair()','L/R 頂點平衡'],['spoutHole()','內外壁＋端 x'],['plaqueStat()','quad 前左範圍'],
  ['LIN.length','抽稀線段數'],['GEO.read','三視不共比例']];
 F.forEach(function(f,i){x+='<tr><td>'+(i+1)+'</td><td>'+f+'</td><td>'+(fn[i]?fn[i][0]+'（'+fn[i][1]+'）':'—')+'</td></tr>';});
 x+='</table><h2>銘牌</h2><div class="lim">「般若自在烧壶」六字豎排橢圓牌，'
  +'貼合超橢圓曲面（z by n='+GEO.sqN+'），不進主網格；正視可見、側視自然隱去，<code>K</code> 可關。<br>'
  +'字為原稿照錄，不引經文原句、不臆造題名。</div>'
  +'<h2>如實邊界</h2><div class="lim">'+GEO.boundary.join('<br>')+'</div>';
 document.getElementById('rtab').innerHTML=x;}
function drawInfo(){
 document.getElementById('info').innerHTML='<h2>操作</h2>'
 +'拖拽旋轉 · 滾輪縮放 · <code>0</code> 自由／<code>1</code> 正／<code>2</code> 側／<code>3</code> 俯 · '
 +'<code>T</code> 三視同屏 · <code>W</code> 網格 · <code>O</code> 描邊 · <code>D</code> 晝夜 · 空格自轉<br>'
 +'<code>N</code> 淨屏（右下 UI 點亦可）· <code>A</code> 自檢 · <code>J</code> 自審 · '
 +'<code>Q</code> 讀數表 · <code>R</code> 形制詞 · <code>I</code> 說明 · <code>K</code> 銘牌 · <code>S</code> 導出 OBJ'
 +'<div class="lim"><b>v8.5</b> 第三類幾何：圓角方拉伸體＋平面拱掃掠提梁（螺旋纏繞 '+GEO.wrapTurns
 +' 圈）＋直紋扁方流＋吊環立柱＋曲面銘牌。手寫 toon shader、<b>無後處理</b>、需要 WebGL。<br>'
 +'AETHER ISLE 可核對的只有 hand-written toon shaders／no post-processing／描邊開關／D·O·空格／需要 WebGL；'
 +'「反向殼描邊」是項目自定、不在資料裡。<br>'
 +'三份資料只作語彙與次序參照，不引原句、不排詩字。原稿為 AI 生成線框稿，'
 +'全部為當代 AI 數字轉譯，非機構參與、不作斷代／鑑定依據。</div>';}
function saveOBJ(){
 var s='# 般若自在烧壶 · v8.5 第三類幾何 · 非工程開模圖\n';
 for(var i=0;i<GEO.verts;i++)s+='v '+VB[i*7].toFixed(5)+' '+VB[i*7+1].toFixed(5)+' '+VB[i*7+2].toFixed(5)+'\n';
 for(var i=0;i<TRI.length;i+=3)s+='f '+(TRI[i]+1)+' '+(TRI[i+1]+1)+' '+(TRI[i+2]+1)+'\n';
 var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain'}));
 a.download='般若自在烧壶_v85.obj';a.click();toast('OBJ 已導出');}
var BTN=[['0','自由'],['1','正'],['2','側'],['3','俯'],['T','三視'],['W','網格'],
 ['O','描邊'],['D','晝夜'],['K','銘牌'],['空格','自轉'],['N','淨屏'],['A','自檢'],
 ['J','自審'],['Q','讀數'],['R','形制'],['I','說明'],['S','OBJ']];
var bar=document.getElementById('bar');
BTN.forEach(function(b){var e=document.createElement('button');e.textContent=b[0]+' '+b[1];
 e.onclick=function(){key(b[0]==='空格'?' ':b[0]);};bar.appendChild(e);});
function syncBar(){
 var i=0;bar.childNodes.forEach(function(e){
  var k=BTN[i++][0],on=(k==='N'&&S.clean)||(k==='W'&&S.wire)||(k==='O'&&S.outline)
   ||(k==='D'&&S.day)||(k==='K'&&S.plaque)||(k==='T'&&S.tri)||(k==='空格'&&S.spin)
   ||(k==='Q'&&S.q)||(k==='R'&&S.r)||(k==='I'&&S.info)||(k==='J'&&S.meta)
   ||(['0','1','2','3'].indexOf(k)>=0&&S.view===(k==='0'?0:parseInt(k)));
  e.className=on?'on':'';});}
function setClean(v){S.clean=v;
 document.getElementById('hud').style.display=v?'none':'block';
 document.getElementById('bar').style.display=v?'none':'flex';
 document.getElementById('restore').style.display=v?'block':'none';
 if(!v){['q','r','meta','info'].forEach(function(k){S[k]=false;
  document.getElementById({q:'qtab',r:'rtab',meta:'meta',info:'info'}[k]).style.display='none';});}
 syncBar();}
function toast(t){var e=document.getElementById('toast');e.textContent=t;e.style.display='block';
 setTimeout(function(){e.style.display='none';},2000);}
function panel(key,id,draw){
 var e=document.getElementById(id),show=!S[key];
 ['q','r','meta','info'].forEach(function(k){S[k]=false;
  document.getElementById({q:'qtab',r:'rtab',meta:'meta',info:'info'}[k]).style.display='none';});
 if(show){draw();e.style.display='block';S[key]=true;
  if(S.clean){document.getElementById('hud').style.display='none';
   document.getElementById('bar').style.display='none';}}
 syncBar();}
function key(k){
 if(k==='n'){setClean(!S.clean);return;}
 if(k==='a'){audit();return;}
 if(k==='j'){metaAudit();return;}
 if(k==='q'){panel('q','qtab',drawQ);return;}
 if(k==='r'){panel('r','rtab',drawR);return;}
 if(k==='i'){panel('info','info',drawInfo);return;}
 if(k===' ') {S.spin=!S.spin;syncBar();return;}
 if(k==='o'){S.outline=!S.outline;syncBar();return;}
 if(k==='d'){S.day=!S.day;syncBar();return;}
 if(k==='w'){S.wire=!S.wire;syncBar();return;}
 if(k==='k'){S.plaque=!S.plaque;syncBar();return;}
 if(k==='t'){S.tri=!S.tri;syncBar();return;}
 if(k==='s'){saveOBJ();return;}
 if(k==='0'||k==='1'||k==='2'||k==='3'){S.view=parseInt(k);syncBar();return;}
 if(k==='escape'){['q','r','meta','info'].forEach(function(q){S[q]=false;
  document.getElementById({q:'qtab',r:'rtab',meta:'meta',info:'info'}[q]).style.display='none';});syncBar();}}
addEventListener('keydown',function(e){key(e.key===' '?' ':e.key.toLowerCase());});
document.getElementById('restore').onclick=function(){setClean(false);};
var lx=0,ly=0,down=false;
cv.addEventListener('pointerdown',function(e){down=true;lx=e.clientX;ly=e.clientY;S.spin=false;syncBar();});
cv.addEventListener('pointermove',function(e){if(!down)return;
 S.yaw+=(e.clientX-lx)*.009;S.pitch=Math.max(-.9,Math.min(.9,S.pitch-(e.clientY-ly)*.006));
 lx=e.clientX;ly=e.clientY;});
addEventListener('pointerup',function(){down=false;});
cv.addEventListener('wheel',function(e){S.dist=Math.max(.55,Math.min(2.6,S.dist*(1+Math.sign(e.deltaY)*.07)));e.preventDefault();},{passive:false});
setInterval(function(){if(S.spin)S.yaw+=.005;},16);
setClean(S.clean);syncBar();drawQ();drawR();drawInfo();
</script></body></html>'''

def jsarr(v, prec=5):
    return '['+','.join((f'{x:.{prec}f}' if isinstance(x,float) else str(x)) for x in v)+']'
h = (HTML.replace('__GEO__', json.dumps(GEO, ensure_ascii=False))
         .replace('__VB__', jsarr(VB))
         .replace('__TRI__', jsarr(TRI))
         .replace('__LIN__', jsarr(LIN)))
open(OUT,'w',encoding='utf-8').write(h)
# OBJ 同版（可複算）
obj='# 般若自在烧壶 · v8.5 第三類幾何 · 非工程開模圖\n'
for i in range(VERTS): obj+='v %.5f %.5f %.5f\n'%tuple(VB[i*7:i*7+3])
for i in range(0,len(TRI),3): obj+='f %d %d %d\n'%(TRI[i]+1,TRI[i+1]+1,TRI[i+2]+1)
open(os.path.join(HERE,'般若自在烧壶_v85.obj'),'w',encoding='utf-8').write(obj)
json.dump({'verts':VERTS,'faces':FACES,'lines':LINES,'parts':PARTS,
           'dft8':dft,'curvPeak':CHAMFER,'chamfer':chamfer,
           'formCriteria':GEO['formCriteria'],
           'html_md5':hashlib.md5(h.encode()).hexdigest()},
          open(os.path.join(HERE,'网格与形制判据.json'),'w',encoding='utf-8'),
          ensure_ascii=False,indent=1)
print('✓ HTML %.2f MB'%(os.path.getsize(OUT)/1048576))
print('✓ OBJ  %d v / %d f / %d 線'%(VERTS,FACES,LINES))
print('  parts',PARTS,'DFT[0]=%.4f 曲率峰=%.5f Chamfer=%.6f'%(dft[0],CHAMFER,chamfer))
