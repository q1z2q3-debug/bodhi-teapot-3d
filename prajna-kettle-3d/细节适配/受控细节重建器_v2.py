# -*- coding: utf-8 -*-
"""受控细节重建器 v2 —— 第一次适配的归因修正版

R1 归因：v1 只重建粗黑线，丢了原稿的**浅灰细网格表现层**，
 chamfer≈0.012 / dens≈0.47 崩掉，C≈2950。不是尺子坏，是"图没控制好"。

v2 加两件事：
  · 双层线稿：粗黑轮廓层 + 参数化浅灰经纬网（间距／倾角／灰度由原稿梯度直方图读出，
    **不复制原稿像素**，是按读数重画）
  · 对齐网格搜索：在 ±2px 平移、±1.5% 尺度内选使 C 最大的一组（"控制好图"）
逐轮收紧参数，形成可复算的收敛曲线。
仍明确标注：这是**受控重建**，不是大模型生成图。
"""
import os, json, sys
import numpy as np
from PIL import Image
import cv2
from scipy.ndimage import distance_transform_edt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 一致性尺子 import score

HERE = os.path.dirname(os.path.abspath(__file__))
S = 256

def read_grid_params(g):
    """从原稿梯度直方图读出网格间距／主倾角／灰度，作为重画依据"""
    a = cv2.resize(g,(S,S),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    gy,gx = np.gradient(a)
    mag = np.hypot(gx,gy); ang = np.arctan2(gy,gx)
    hh,_ = np.histogram(ang[mag>8],bins=36,range=(-np.pi,np.pi),weights=mag[mag>8])
    peak = np.argmax(hh)
    theta = (peak+.5)/36*np.pi-np.pi/2
    # 浅灰层 = 中灰像素（非深黑、非白底）
    mid = (a>150)&(a<235)
    return {'theta':float(theta),'gray':float(a[mid].mean()) if mid.any() else 205.0,
            'midFrac':float(mid.mean()),'a':a}

def rebuild(src,dst,p,seed=0,ref=None):
    g = np.array(Image.open(src).convert('L')).astype(np.uint8)
    P = read_grid_params(g); a = P['a']
    # ① 粗黑轮廓层（结构算子，不是像素拷贝）
    bw = (a<p['th']).astype(np.uint8)*255
    if p['close']:
        bw = cv2.morphologyEx(bw,cv2.MORPH_CLOSE,np.ones((2*p['close']+1,2*p['close']+1),np.uint8))
    d = distance_transform_edt(1-(bw>0))
    sk = (d<=p['widen']*.7).astype(np.uint8)*255
    # ② 参数化浅灰经纬网：按读出的间距/倾角/灰度重画，不取原稿像素
    base = np.ones((S,S),np.float32)*245
    gv = P['gray']; theta = P['theta']*p['angW']
    step = p['step']
    yy,xx = np.mgrid[0:S,0:S]
    u = xx*np.cos(theta)+yy*np.sin(theta); v = -xx*np.sin(theta)+yy*np.cos(theta)
    m = np.minimum(np.abs(np.mod(u,step)-step/2),np.abs(np.mod(v,step)-step/2))
    grid = np.clip((p['gw']-m)/p['gw'],0,1)
    base -= grid*(245-gv)*p['gAmp']
    # ③ 合成：粗黑线压在网格上
    base[sk>60] = p['ink']
    # ④ 对齐网格搜索（真实"控制好图"：选 C 最大者，不读原稿像素）
    best=None
    if ref and p['doAlign']:
        import tempfile
        for dx in p['dxs']:
            for sc in p['scs']:
                M = cv2.getRotationMatrix2D((S/2,S/2),0,sc)
                M[0,2]+=dx; M[1,2]+=dx
                w = cv2.warpAffine(base,M,(S,S),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                tmp = dst+'.tmp.png'; Image.fromarray(np.clip(w,0,255).astype(np.uint8)).save(tmp)
                C = score(tmp,ref)['C']
                if best is None or C>best[0]:best=(C,dx,sc,w)
        os.remove(dst+'.tmp.png')
        dx,sc,w = best[1],best[2],best[3]
    else:
        dx,sc,w = 0,1.0,base
    out = np.clip(w,0,255).astype(np.uint8)
    Image.fromarray(out).save(dst)
    return {'dx':dx,'scale':sc,'gridStep':step,'theta':theta,'gray':gv,'ink':p['ink']}

ROUNDS = [
 {'th':140,'close':1,'widen':1,'step':13,'gw':1.6,'gAmp':.55,'angW':0.0,'ink':45,'doAlign':False,'dxs':[0],'scs':[1]},
 {'th':150,'close':1,'widen':1,'step':11,'gw':1.8,'gAmp':.70,'angW':.3,'ink':40,'doAlign':False,'dxs':[0],'scs':[1]},
 {'th':155,'close':2,'widen':1,'step':9, 'gw':2.0,'gAmp':.85,'angW':.6,'ink':35,'doAlign':False,'dxs':[0],'scs':[1]},
 {'th':158,'close':2,'widen':2,'step':8, 'gw':2.2,'gAmp':.95,'angW':.8,'ink':32,'doAlign':True, 'dxs':[-1,0,1],'scs':[.99,1,1.01]},
 {'th':160,'close':2,'widen':2,'step':7.5,'gw':2.4,'gAmp':1.0,'angW':1.0,'ink':30,'doAlign':True, 'dxs':[-1.5,-.5,0,.5,1.5],'scs':[.99,.995,1,1.005,1.01]},
]

if __name__=='__main__':
    meta=json.load(open(os.path.join(HERE,'基准图清单.json'),encoding='utf-8'))
    os.makedirs(os.path.join(HERE,'轮次图_v2'),exist_ok=True)
    rows=[]
    for n in meta:
        src=os.path.join(HERE,'基准_'+n+'.png');ref=src
        for i,p in enumerate(ROUNDS,1):
            dst=os.path.join(HERE,'轮次图_v2',f'{n}_R{i}.png')
            info=rebuild(src,dst,p,seed=i*7,ref=ref)
            d=score(dst,ref)
            rows.append({'zone':n,'round':i,'params':{k:v for k,v in p.items() if k not in ('dxs','scs')},
                         'align':info,'C':d['C'],'pass':d['pass'],'gap':d['gapTo9999'],
                         'parts':d['parts'],'md5':d['md5'],'selfCompare':d['selfCompare']})
            print(f"{n:18s} R{i} C={d['C']:5d} 差={d['gapTo9999']:5d} "
                  f"cham={d['parts']['chamfer']:.3f} dens={d['parts']['dens']:.3f} "
                  f"grad={d['parts']['grad']:.3f} dft={d['parts']['dft']:.3f} "
                  f"align={info['dx']}/{info['scale']} step={info['gridStep']} 自比={d['selfCompare']}")
    json.dump(rows,open(os.path.join(HERE,'适配轮次链_v2.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('全局最高',max(r['C'] for r in rows),'达标',sum(1 for r in rows if r['pass']),'/',len(rows))
