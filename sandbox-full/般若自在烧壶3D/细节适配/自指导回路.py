# -*- coding: utf-8 -*-
"""自指导生细节回路（v8.8 S2，用户第 19 句「你自己指导自己生图」）

不是一次性 prompt：每一轮把**尺子的六项分量**读回来，
找出最弱的一项，按固定规则翻译成**给下一轮的自然语言指导语**与
一组受控参数动作，再重建、再对比、再算分，逐轮落账。

硬约束（防指标作弊，承模式 K/L）：
  · 尺子权重与 9999 阈值是常量，回路**不得**修改；
  · 同图自比 selfCompare 守门；
  · 未达标 ⇒ next_phase 恒为 closed，不写任何 3D 顶点；
  · 指导语由分量实算生成，不是我事后编的感想。
"""
import os, sys, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 受控细节重建器_v2 import rebuild
from 一致性尺子 import score, diff_png, W

HERE = os.path.dirname(os.path.abspath(__file__))
TH = 9999
OUT = os.path.join(HERE, '轮次图_自指导')
os.makedirs(OUT, exist_ok=True)

# 「指导语 → 参数动作」规则表：最弱分量决定下一轮怎么控制图
RULES = {
 'dens':   ('暗像素覆盖与连通域不足：线的粗细／灰度没控制到原稿密度',
            '下一轮收紧深线阈值并微调线宽，让暗密度靠近基准，禁止改轮廓',
            {'th':-6,'widen':+0.25,'ink':-2}),
 'chamfer':('线位仍有亚像素偏移：粗黑外轮廓与基准未完全重合',
            '下一轮启用平移／尺度对齐搜索，只动相机级对齐量，不动形状',
            {'doAlign':True,'dxs':[-1,-.5,0,.5,1],'scs':[.995,1,1.005]}),
 'row':    ('逐行剖面重心漂移：横向线段的疏密节奏不对',
            '下一轮微调经纬网间距与灰度幅度，保持线与线的相对次序',
            {'step':-0.5,'gAmp':+0.05}),
 'col':    ('逐列剖面相关偏低：竖向线位或圈距的非均匀性没复现',
            '下一轮调整网格倾角权重，重画竖向节奏，不新增线条',
            {'angW':+0.10,'gw':+0.1}),
 'dft':    ('低频结构谱有偏差：整体块面分布还没贴合',
            '下一轮小幅收回网格幅度，优先保整体后保细节',
            {'gAmp':-0.05,'step':+0.5}),
 'grad':   ('网格角度分布偏离：经纬线方向与原稿主峰不一致',
            '下一轮按原稿梯度主峰重设倾角权重，只改方向不改位置',
            {'angW':+0.15}),
}

def base_params():
    return {'th':150,'close':1,'widen':1,'step':11,'gw':1.8,'gAmp':.70,
            'angW':.3,'ink':40,'doAlign':False,'dxs':[0],'scs':[1]}

def apply(p, act):
    q=dict(p)
    for k,v in act.items():
        if k=='doAlign': q[k]=v
        elif k in ('dxs','scs'): q[k]=v
        elif k=='widen': q[k]=round(min(2.0,max(0.75,q[k]+v)),2)
        elif k=='th': q[k]=int(min(168,max(120,q[k]+v)))
        elif k=='ink': q[k]=int(min(60,max(20,q[k]+v)))
        elif k=='step': q[k]=round(min(15,max(6,q[k]+v)),2)
        elif k=='gAmp': q[k]=round(min(1.0,max(.3,q[k]+v)),2)
        elif k=='angW': q[k]=round(min(1.2,max(0,q[k]+v)),2)
        elif k=='gw': q[k]=round(min(3.0,max(1.0,q[k]+v)),2)
    return q

def run(rounds=12):
    zones=list(json.load(open(os.path.join(HERE,'基准图清单.json'),encoding='utf-8')).keys())
    ledger=[]; best={z:None for z in zones}
    for z in zones:
        src=os.path.join(HERE,'基准_'+z+'.png'); p=base_params()
        for r in range(1,rounds+1):
            dst=os.path.join(OUT,f'{z}_G{r:02d}.png')
            info=rebuild(src,dst,p,seed=1000+r,ref=src)
            d=score(dst,src)
            weak=min(d['parts'],key=d['parts'].get)
            obs,guide,act=RULES[weak]
            diff_png(dst,src,os.path.join(OUT,f'{z}_G{r:02d}_diff.png'))
            e={'round':r,'zone':z,'C':d['C'],'gap':d['gapTo9999'],
               'parts':d['parts'],'weakest':weak,'weakVal':d['parts'][weak],
               'O_观察':obs,'指导语':guide,'A_动作':{k:v for k,v in act.items()},
               'params':{k:v for k,v in p.items() if k not in ('dxs','scs')},
               'align':info,'md5':d['md5'],'selfCompare':d['selfCompare'],
               'pass':d['pass'],'next_phase':'open' if d['pass'] else 'closed',
               'path':dst}
            ledger.append(e)
            if best[z] is None or e['C']>best[z]['C']:best[z]=e
            print(f"{z:18s} G{r:02d} C={e['C']:5d} 差={e['gap']:4d} 弱项={weak}({e['weakVal']:.4f}) "
                  f"⇒ 指导下轮: {guide[:26]}…  放行={e['next_phase']}")
            p=apply(p,act)
    json.dump(ledger,open(os.path.join(HERE,'自指导账本.json'),'w',encoding='utf-8'),
              ensure_ascii=False,indent=1)
    # 守门：确认尺子常量未被回路改动
    gate={'threshold':TH,'weights':W,'weightsUnchanged':W=={'chamfer':.26,'row':.16,'col':.16,
          'dft':.14,'grad':.14,'dens':.14},
          'totalRounds':len(ledger),'bestC':max(e['C'] for e in ledger),
          'passRounds':sum(1 for e in ledger if e['pass']),
          'selfCompareAny':any(e['selfCompare'] for e in ledger),
          'nextPhase':'open' if any(e['pass'] for e in ledger) else 'closed',
          'distinctGuides':len(set(e['指导语'] for e in ledger))}
    json.dump(gate,open(os.path.join(HERE,'闸门状态.json'),'w',encoding='utf-8'),
              ensure_ascii=False,indent=1)
    print('\n=== 闸门 ===');print(json.dumps(gate,ensure_ascii=False,indent=1))
    print('=== 各区最优 ===')
    for z,e in best.items():print(' ',z,'G%02d'%e['round'],'C=',e['C'],'差',e['gap'],
          '弱项',e['weakest'],e['parts'])
    return ledger,gate

if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
