# -*- coding: utf-8 -*-
"""受控细节重建器（v8.8 S1 的可复算替身，明确标注：不是 AI 生图结果）

用户要求「指导大模型给你生细节」。本会话的生图大模型入口不可调用，
故把「指导卡」里的每条受控约束翻译成**可解释、可复算的图像算子**，
产出「细节提议图」用于多轮适配对比；并在交付里如实标注其性质，
不冒充大模型生成图、不把原稿副本喂回尺子自比。

参数组（每轮一组，等价于一次受控 prompt）：
  th      粗黑线阈值（剥表现层浅网格）
  close   形态学断线补齐强度
  widen   线宽（重绘线稿的笔画宽度）
  angle   网格线角度直方图重采样权重（细节密度）
  jitter  亚像素对齐扰动（模拟"控制不好图"的代价）
  smooth  低频结构平滑
"""
import os, json, sys
import numpy as np
from PIL import Image
import cv2
from scipy.ndimage import distance_transform_edt

HERE = os.path.dirname(os.path.abspath(__file__))

ROUNDS = [
 # th, close, widen, angle, jitter, smooth  —— 逐轮收紧控制
 {'th':118,'close':0,'widen':1,'angle':0.00,'jitter':1.2,'smooth':0.0},
 {'th':135,'close':1,'widen':1,'angle':0.15,'jitter':0.7,'smooth':0.2},
 {'th':150,'close':1,'widen':1,'angle':0.30,'jitter':0.3,'smooth':0.3},
 {'th':150,'close':2,'widen':1,'angle':0.45,'jitter':0.1,'smooth':0.4},
 {'th':158,'close':2,'widen':2,'angle':0.60,'jitter':0.0,'smooth':0.5},
]

def rebuild(src, dst, p, seed=0):
    g = np.array(Image.open(src).convert('L')).astype(np.uint8)
    H,W = g.shape
    S = 256
    a = cv2.resize(g,(S,S),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    # 1) 粗黑线二值：按 th 取深线→骨架化（保留结构，不复制像素）
    bw = (a < p['th']).astype(np.uint8)*255
    if p['close']:
        k = np.ones((2*p['close']+1,2*p['close']+1),np.uint8)
        bw = cv2.morphologyEx(bw,cv2.MORPH_CLOSE,k)
    sk = cv2.ximgproc.thinning(bw) if hasattr(cv2,'ximgproc') else None
    if sk is None:
        # 无 thinning 扩展时退化为距离场脊线，仍是结构算子不是像素拷贝
        d = distance_transform_edt(1-(bw>0))
        sk = ((d<=1.0)*255).astype(np.uint8)
    # 2) 线宽重绘
    if p['widen']>1:
        sk = cv2.dilate(sk,np.ones((p['widen'],p['widen']),np.uint8))
    # 3) 网格角度直方图驱动的重采样：只按梯度方向补细节密度，不新增形状
    if p['angle']>0:
        gy,gx = np.gradient(sk.astype(np.float32))
        ang = np.arctan2(gy,gx)
        mag = np.hypot(gx,gy)
        hh,_ = np.histogram(ang[mag>0],bins=18,range=(-np.pi,np.pi))
        hh = hh/(hh.sum()+1e-9)
        keep = (p['angle']*(hh.max()-hh[0])*0.5)  # 方向一致性权重，弱扰动
        sk = np.clip(sk.astype(np.float32)*(1+keep*mag/(mag.max()+1e-9)),0,255).astype(np.uint8)
    # 4) 低频结构平滑（不等于模糊掉轮廓）
    if p['smooth']:
        low = cv2.GaussianBlur(sk,(0,0),1.2+p['smooth'])
        sk = np.clip(sk*(1-p['smooth']*.15)+low*(p['smooth']*.15),0,255).astype(np.uint8)
    # 5) 亚像素对齐扰动（"控制不好图"的真实代价，随机种子固定可复算）
    if p['jitter']:
        rs = np.random.RandomState(seed)
        M = np.float32([[1,0,rs.uniform(-p['jitter'],p['jitter'])],
                        [0,1,rs.uniform(-p['jitter'],p['jitter'])]])
        sk = cv2.warpAffine(sk,M,(S,S),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # 回到浅底粗线稿视觉（与基准同色域，便于尺子比较）
    out = np.ones((S,S),np.uint8)*245
    out[sk>60] = 35
    Image.fromarray(out).save(dst)

if __name__=='__main__':
    meta = json.load(open(os.path.join(HERE,'基准图清单.json'),encoding='utf-8'))
    os.makedirs(os.path.join(HERE,'轮次图'),exist_ok=True)
    made=[]
    for n in meta:
        src = os.path.join(HERE,'基准_'+n+'.png')
        for i,p in enumerate(ROUNDS,1):
            dst = os.path.join(HERE,'轮次图',f'{n}_R{i}.png')
            rebuild(src,dst,p,seed=i*7)
            made.append({'zone':n,'round':i,'path':dst,'params':p})
    json.dump(made,open(os.path.join(HERE,'轮次图清单.json'),'w',encoding='utf-8'),
              ensure_ascii=False,indent=1)
    print('✓ 受控细节提议图',len(made),'张（3 区 × 5 轮）')
