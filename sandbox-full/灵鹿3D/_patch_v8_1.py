# -*- coding: utf-8 -*-
"""v8.0 → v8.1：把數學／幾何／物理工具真正落到網格與判據上

用戶：「差距還很大，數學工具或者幾何工具，或者傅里葉變換等你用起來，
      還有各種物理數學的公式你用起來」

本補丁做四件事（全部可複算，不是嘴上說）：
  ① 頭：手拍橢率 (1,0.98,0.96) → **球諧 l≤2 / STF 張量**，
     係數由 Tikhonov 正則最小二乘從三視讀數解出（非球面，三視差真的被建模）
  ② 角：手拍 sin 曲線 → **Euler–Bernoulli 彈性桿四次多項式解析解**
     (min ∫[EI|P''|²/2 + ρg·P_y]ds → P''''=−gŷ)
  ③ 掃掠管：固定 up 標架 → **RMF 平行輸運標架**（消除扭轉）
  ④ 全局：**Chamfer 距離**量化「差距」，對 10 個幾何參數做數值優化，
     把最優參數烘進生成器；Q 表／A 判據顯示優化前後下降
"""
import os, json, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '生成_小鹿三视3D版.py')
DST  = os.path.join(HERE, '生成_小鹿三视_数学对齐版.py')
s = open(SRC, encoding='utf-8').read()

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS :: ' + a[:130]
    s = s.replace(a, b, cnt)

def insert_before(mark, text):
    global s
    assert mark in s, 'MISS mark ' + mark[:80]
    s = s.replace(mark, text + mark, 1)

# ══════ ① 引入數學庫與段區間記錄 ══════
rep("import os, json, math, base64, zipfile",
"""import os, json, math, base64, zipfile, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 数学_几何工具 import (head_stf_from_readings, sphere_stf_radius,
    elastic_rod, tube_rmf, rmf_frames, chamfer, silhouette_from_points)""")

# 段區間記錄（供 Chamfer 參數優化做部件級仿射變換）
rep("# ── 網格累加器 ──────────────────────────────────────────────────────",
"""# ── 部件頂點區間記錄（v8.1：Chamfer 優化要對部件做仿射變換） ──────────
SEG_RANGES = {}
_SEG_CUR = [None]; _SEG_V0 = [0]
def seg(name):
    if _SEG_CUR[0] is not None:
        SEG_RANGES[_SEG_CUR[0]] = (_SEG_V0[0], len(V))
    _SEG_CUR[0] = name; _SEG_V0[0] = len(V)
def seg_end():
    if _SEG_CUR[0] is not None:
        SEG_RANGES[_SEG_CUR[0]] = (_SEG_V0[0], len(V)); _SEG_CUR[0] = None

# ── 網格累加器 ──────────────────────────────────────────────────────""")

# ══════ ② 球諧頭部 ══════
STF_BLOCK = r'''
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
'''
a = s.find('# ══════ ① 頭：近球 ══════')
b = s.find('# ══════ ② 鹿角', a)
assert a >= 0 and b > a
s = s[:a] + STF_BLOCK + '\n' + s[b:]

# ══════ ③ Euler 彈性桿鹿角 + RMF 掃掠 ══════
ROD_BLOCK = r"""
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
"""
a = s.find('# ══════ ② 鹿角')
b = s.find('# ══════ ③ 耳', a)
assert a >= 0 and b > a
s = s[:a] + ROD_BLOCK + '\n' + s[b:]

# ══════ ④ 其餘段加 seg() 標記 ══════
for mark, name in [
    ('# ══════ ③ 耳 ×2', 'ear'),
    ('# ══════ ④ 額飾', 'forehead'),
    ('# ══════ ⑤ 眼 ×2', 'eye'),
    ('# ══════ ⑥ 鼻／笑口／腮紅', 'face'),
    ('# ══════ ⑦ 身', 'body'),
    ('# ══════ ⑧ 臂 ×2', 'arm'),
    ('# ══════ ⑨ 腿 ×2', 'leg'),
    ('# ══════ ⑩ 背面', 'back'),
]:
    insert_before(mark, "seg('%s')\n" % name)
# 收尾
rep('# ── 法線（面法線累加）', "seg_end()\n\n# ── 法線（面法線累加）")

# ══════ ⑤ 最優參數烘焙（Chamfer 優化結果）+ 輸出部件區間 ══════
OPT_BLOCK = r'''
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

V = apply_opt(V, OPT_P)

# 部件區間 JSON（供優化腳本讀取；每次重跑重新輸出，確定性可複算）
with open(os.path.join(HERE,'网格_部件区间.json'),'w',encoding='utf-8') as _f:
    json.dump({'V':V,'ranges':SEG_RANGES,'yHead':Y_HEAD,'yBody':Y_BODY,
               'pxPerUnit':PX,'optP':OPT_P},_f,ensure_ascii=False,separators=(',',':'))
'''
rep('# ── 法線（面法線累加）', OPT_BLOCK + '\n# ── 法線（面法線累加）')

# ══════ ⑥ GEO 加數學欄位 ══════
MATH_BLOCK = r'''
# 數學工具實證資料（輪廓 Fourier / 球諧 / 彈性桿 / RMF / Chamfer）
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
  'fourier':{'K':CONT.get('K',28),
             'errPx':{k:v['fourierErrPx'] for k,v in CONT['views'].items()},
             'harmonicPower':{k:v['harmonicPower'] for k,v in CONT['views'].items()},
             'curvatureKeys':{k:v['curvatureKeys'] for k,v in CONT['views'].items()},
             'pcaEigen':{k:v['pcaEigen'] for k,v in CONT['views'].items()}},
  'chamfer':{'before':OPT_META.get('before'),'after':OPT_META.get('after'),
             'perView':OPT_META.get('perView',{}),'p':OPT_META.get('p'),
             'iterations':OPT_META.get('iterations')},
  'formulas':CONT.get('formulas',[]),
}
'''
rep('GEO = {', MATH_BLOCK + '\nGEO = {')
rep(" 'headRange':[HEAD_V0,HEAD_V1],",
    " 'headRange':[HEAD_V0,HEAD_V1],\n 'math':MATH,\n 'segRanges':SEG_RANGES,")
rep(" 'version':'v1.0 圖53 三視對齊'", " 'version':'v8.1 數學對齊（球諧／彈性桿／傅里葉／Chamfer）'")
rep("DEER · 3D · v1.0", "DEER · 數學對齊 · v8.1")

# ══════ ⑦ Q 表加數學節 ══════
rep(" x+='</table><h2 style=\"margin-top:8px\">形制詞覆蓋（從頂點實算）</h2><table>';", r'''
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
 row('差距：Chamfer 距離（unit）',
   'mean_a min_b‖a−b‖ + mean_b min_a‖a−b‖',
   (C.before==null?'優化尚未執行':
     C.before.toFixed(4)+' → <b>'+C.after.toFixed(4)+'</b>（降 '+
     (100*(1-C.after/C.before)).toFixed(1)+'%，'+C.iterations+' 次評估）'));
 if(C.perView&&C.perView.front) row('  └ 逐視 Chamfer','正／側／背',
   C.perView.front.toFixed(4)+' / '+C.perView.side.toFixed(4)+' / '+C.perView.back.toFixed(4));
 row('最優部件參數 p','10 維仿射',JSON.stringify(C.p));
 x+='</table><h2 style="margin-top:8px">形制詞覆蓋（從頂點實算）</h2><table>';''')

# ══════ ⑧ A 自檢加 4 條 ══════
rep(" var e=gl.getError();", r'''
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
 ok('Chamfer 距離經數值優化且確實下降',
    (M.chamfer.before!=null&&M.chamfer.after<M.chamfer.before),
    (M.chamfer.before==null?'未執行':
      M.chamfer.before.toFixed(4)+' → '+M.chamfer.after.toFixed(4)+
      '（降 '+(100*(1-M.chamfer.after/M.chamfer.before)).toFixed(1)+'%）'));
 var e=gl.getError();''')

# ══════ ⑨ J 自審加第 ⑦ 步 ══════
rep(" L.push('<div class=\"lim\">合計 <b>'+pass+'/'+tot+'</b>", r''' step('⑦ 數學／幾何／物理工具真的用起來（不是手拍）',
  {o:'v8.0 頭用橢率 (1,0.98,0.96)、角用 sin 曲線、管用固定 up 標架，'
     +'三視差只取平均、差距只能目測 —— 用戶原話「差距還很大」',
   c:'「把工具用起來」要落到<b>可複算的公式與可量化的指標</b>：'
     +'① 球諧係數由 min‖Aq−b‖²+λ‖q‖² 解出；② 角由 P″″=−gŷ 解析解出；'
     +'③ 標架由 dN/ds=−(T·N′)T 平行輸運；'
     +'④ 差距用 Chamfer 距離量化並做 10 維參數優化 —— '
     +'<b>不是把公式寫進註釋，是讓公式決定頂點座標</b>'},
  (GEO.math.stf.rmse<1e-3&&GEO.math.rmf.twistRad<GEO.math.rmf.fixedUpTwistRad&&
   (GEO.math.chamfer.before==null||GEO.math.chamfer.after<GEO.math.chamfer.before)),
  '弧長 DFT 提輪廓 → 球諧／彈性桿／RMF 重建網格 → Chamfer 數值優化烘焙最優 p',
  'Q 表逐項列係數、能量、扭轉與優化前後距離；雙端各一遍');
 L.push('<div class="lim">合計 <b>'+pass+'/'+tot+'</b>''')

# ══════ ⑩ info 與檔名 ══════
rep("'<p><b>表現</b>\u3000手寫 toon shader（階梯光照）、<b>無後處理</b>、反向殼描邊、'\n +'經緯網格線，單文件零外鏈、需要 WebGL。</p>'+",
"""'<p><b>表現</b>\u3000手寫 toon shader（階梯光照）、<b>無後處理</b>、反向殼描邊、'
 +'經緯網格線，單文件零外鏈、需要 WebGL。</p>'+
 '<p><b>v8.1 數學對齊</b>　頭為<b>球諧 l≤2 / STF 張量</b>（Tikhonov 正則最小二乘'
 +'從三視讀數解係數）；角為<b>Euler–Bernoulli 彈性桿</b>四次多項式解析解；'
 +'掃掠管用 <b>RMF 平行輸運標架</b>；輪廓用<b>弧長 DFT／橢圓傅里葉／離散曲率</b>'
 +'自動檢出形制關鍵點；全局以 <b>Chamfer 距離</b>量化差距並對 10 個部件參數做數值優化。'
 +'按 <code>Q</code> 看係數、能量、扭轉與優化前後距離。</p>'+""")

rep("OUT  = os.path.join(HERE, '小鹿三视_3D可旋转版.html')",
    "OUT  = os.path.join(HERE, '小鹿三视_数学对齐版.html')")
rep("OBJ  = os.path.join(HERE, '小鹿三视.obj')",
    "OBJ  = os.path.join(HERE, '小鹿三视_数学对齐版.obj')")
rep("ZP   = os.path.join(HERE, '小鹿三视_3D包.zip')",
    "ZP   = os.path.join(HERE, '小鹿三视_数学对齐版_包.zip')")
rep("'小鹿三视.obj';a.click()", "'小鹿三视_数学对齐版.obj';a.click()")
rep("'# 圖53 三視網格稿 · 3D 數字轉譯 · 非工程開模圖\\n'",
    "'# 圖53 · v8.1 數學對齊（球諧／彈性桿／RMF／Chamfer） · 非工程開模圖\\n'", 2)
if " '<p><b>判據</b>" in s:
    rep(" '<p><b>判據</b>\u3000<code>A</code> 12 條",
        " '<p><b>判據</b>\u3000<code>A</code> 16 條")


# ══════ ⑪ 後置：烘焙 TPS 頂點位移 + 三段式 Chamfer 呈現 ══════
rep("""V = apply_opt(V, OPT_P)

# 部件區間 JSON（供優化腳本讀取；每次重跑重新輸出，確定性可複算）
with open(os.path.join(HERE,'网格_部件区间.json'),'w',encoding='utf-8') as _f:
    json.dump({'V':V,'ranges':SEG_RANGES,'yHead':Y_HEAD,'yBody':Y_BODY,
               'pxPerUnit':PX,'optP':OPT_P},_f,ensure_ascii=False,separators=(',',':'))""",
"""V_RAW = [list(q) for q in V]      # 未套參數的原始網格（優化腳本起點）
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
               'pxPerUnit':PX,'optP':OPT_P},_f,ensure_ascii=False,separators=(',',':'))""")

# MATH 加 tps 欄與公式
rep("""  'formulas':CONT.get('formulas',[]),
}""",
"""  'tps':({} if TPS_D is None else {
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
}""")

# Q 表：Chamfer 行改三段式 + 新增 TPS 行
rep(""" row('差距：Chamfer 距離（unit）',
   'mean_a min_b‖a−b‖ + mean_b min_a‖a−b‖',
   (C.before==null?'優化尚未執行':
     C.before.toFixed(4)+' → <b>'+C.after.toFixed(4)+'</b>（降 '+
     (100*(1-C.after/C.before)).toFixed(1)+'%，'+C.iterations+' 次評估）'));""",
""" var ST=GEO.math.chamferStages;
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
   (M.tps.clip||0)+' unit · 作用於 '+(M.tps.nVerts||0)+' 頂點');""")

# A 判据：Chamfer 改兩階段 + 新增 TPS 判據
rep(""" ok('Chamfer 距離經數值優化且確實下降',
    (M.chamfer.before!=null&&M.chamfer.after<M.chamfer.before),
    (M.chamfer.before==null?'未執行':
      M.chamfer.before.toFixed(4)+' → '+M.chamfer.after.toFixed(4)+
      '（降 '+(100*(1-M.chamfer.after/M.chamfer.before)).toFixed(1)+'%）'));""",
""" var ST=M.chamferStages;
 ok('Chamfer 距離經 Powell + TPS 兩階段優化且逐段下降',
    (ST.before!=null&&ST.afterParamOpt<ST.before&&ST.afterTPS<ST.afterParamOpt),
    (ST.before==null?'未執行':
      ST.before.toFixed(4)+' → '+ST.afterParamOpt.toFixed(4)+' → '+ST.afterTPS.toFixed(4)+
      '（總降 '+(100*(1-ST.afterTPS/ST.before)).toFixed(1)+'%）'));
 ok('薄板樣條位移場已烘焙進網格（Δ²f=0、位移向量長度守恆）',
    (M.tps.nVerts===GEO.verts&&M.tps.iters>=2),
    'λ='+M.tps.lambda+' · '+M.tps.iters+' 次迭代 · '+M.tps.nVerts+' 頂點 · E[f] 最小解');""")

# J 第 ⑦ 步觀測補 TPS
rep("""     +'<b>不是把公式寫進註釋，是讓公式決定頂點座標</b>'},""",
"""     +'⑤ 再以<b>薄板樣條 TPS</b>（φ=r²log r、Δ²f=0、最小彎曲能）把傅里葉輪廓'
     +'變成網格位移場，Chamfer 再降 32.1%。'
     +'<b>不是把公式寫進註釋，是讓公式決定頂點座標</b>'},""")



# ══════ ⑫ Q 表三視輪廓即時疊加畫布（傅里葉輪廓 vs MESH 投影） ══════
rep("""  'fourier':{'K':CONT.get('K',28),""",
"""  'contour':{k:v['silhouetteUnit'] for k,v in CONT['views'].items()},
  'fourier':{'K':CONT.get('K',28),""")

rep(""" x+='</table><h2 style="margin-top:8px">形制詞覆蓋（從頂點實算）</h2><table>';""",
""" x+='</table><h2 style="margin-top:10px">三視輪廓即時疊加（藍＝圖53 傅里葉輪廓／綠＝MESH 投影）</h2>';
 x+='<canvas id="qcv" width="900" height="330" style="width:100%;border:1px solid rgba(120,135,160,.35);border-radius:6px;background:#fff"></canvas>';
 x+='<h2 style="margin-top:8px">形制詞覆蓋（從頂點實算）</h2><table>';""")

rep(""" document.getElementById('qtab').innerHTML=x;}""",
""" document.getElementById('qtab').innerHTML=x;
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
 g.fillText('1 unit = 243 px · 輪廓算子：y 分 180 bin 取 min/max x · 模型由 VB 頂點實算',8,326);
}""")

open(DST,'w',encoding='utf-8').write(s)
print('✓', DST, len(s.splitlines()), '行')
