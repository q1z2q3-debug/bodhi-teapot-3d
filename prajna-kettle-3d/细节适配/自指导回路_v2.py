# -*- coding: utf-8 -*-
"""自指导回路 v2 —— 第一版自证伪后的规则改写（v8.8 S2）

自指导 v1 抓到的自身缺陷（留痕不改尺子）：
  · distinctGuides=1，36 轮弱项恒为 dens，指导语一字不变
    ⇒ 模式 M：自指导退化为复读机（模式 H「反思变形式主义」的近亲）
  · dens 动作方向错：无条件收紧 th 让暗像素更少，C 从 9802 掉到 9389，
    是「按弱项名称」而非「按误差方向」下指导

v2 改写：
  1. 规则按误差符号选动作：读 dark=[生成暗占比, 基准暗占比]，
     dp<dg ⇒ 提高 th／加线宽（补线）；dp>dg ⇒ 降 th／收线宽（减线）
  2. 元规则：同一（弱项, 指导语）连续 >=3 轮 ⇒ 强制把焦点轮转给次弱分量，
     打破复读；focusSwitches 与 distinctGuides 落账
  3. 尺子权重与 9999 阈值仍是常量，回路不得修改
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 受控细节重建器_v2 import rebuild
from 一致性尺子 import score, diff_png, W

HERE = os.path.dirname(os.path.abspath(__file__))
TH = 9999
OUT = os.path.join(HERE, '轮次图_自指导v2')
os.makedirs(OUT, exist_ok=True)

RULES = {
 'dens':   ('暗像素覆盖与连通域偏差：线的粗细／灰度没控制到原稿密度',
            lambda s: (('暗密度偏低，需补线','下一轮提高深线阈值、微增线宽，把断线与浅灰网格补回，禁止改轮廓',
                        {'th':+6,'widen':+0.25,'ink':-1}) if s>0 else
                       ('暗密度偏高，需减线','下一轮降低深线阈值、微收线宽，去掉多出的深线，禁止改轮廓',
                        {'th':-6,'widen':-0.25,'ink':+1}))),
 'chamfer':('线位仍有亚像素偏移：粗黑外轮廓与基准未完全重合',
            lambda s: ('线位偏移','下一轮启用平移／尺度对齐搜索，只动相机级对齐量，不动形状',
                       {'doAlign':True,'dxs':[-1,-.5,0,.5,1],'scs':[.995,1,1.005]})),
 'row':    ('逐行剖面重心漂移：横向线段的疏密节奏不对',
            lambda s: ('行节奏偏','下一轮微调经纬网间距与灰度幅度，保持线与线的相对次序',
                       {'step':-0.5,'gAmp':+0.05})),
 'col':    ('逐列剖面相关偏低：竖向线位或圈距的非均匀性没复现',
            lambda s: ('列节奏偏','下一轮调整网格倾角权重，重画竖向节奏，不新增线条',
                       {'angW':+0.10,'gw':+0.1})),
 'dft':    ('低频结构谱有偏差：整体块面分布还没贴合',
            lambda s: ('低频偏','下一轮小幅收回网格幅度，优先保整体后保细节',
                       {'gAmp':-0.05,'step':+0.5})),
 'grad':   ('网格角度分布偏离：经纬线方向与原稿主峰不一致',
            lambda s: ('角度偏','下一轮按原稿梯度主峰重设倾角权重，只改方向不改位置',
                       {'angW':+0.15})),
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
    ledger=[]; best={}; switches=0
    for z in zones:
        src=os.path.join(HERE,'基准_'+z+'.png'); p=base_params()
        streak=0; lastKey=None
        for r in range(1,rounds+1):
            dst=os.path.join(OUT,f'{z}_H{r:02d}.png')
            info=rebuild(src,dst,p,seed=2000+r,ref=src)
            d=score(dst,src)
            parts=d['parts']; ordered=sorted(parts,key=parts.get)
            weak=ordered[0]
            # 元规则：连续同焦点 >=3 轮强制轮转给次弱项
            forced=False
            key=(weak,round(parts[weak],4))
            if lastKey is not None and key[0]==lastKey and r>=4 and streak>=3:
                weak=ordered[1] if len(ordered)>1 else ordered[0]; forced=True
                switches+=1; streak=0
            else:
                streak = streak+1 if (lastKey==key[0]) else 1
            lastKey=weak
            # 误差符号：dens 以 dark=[dp,dg] 的 dg-dp 为号；其余用 1-分量 恒正
            sign = (d['dark'][1]-d['dark'][0]) if weak=='dens' else (1-parts[weak])
            obs,fn=RULES[weak]; tag,guide,act=fn(sign)
            diff_png(dst,src,os.path.join(OUT,f'{z}_H{r:02d}_diff.png'))
            e={'round':r,'zone':z,'C':d['C'],'gap':d['gapTo9999'],'parts':parts,
               'weakest':weak,'weakVal':parts[weak],'focusForced':forced,'errorSign':round(sign,5),
               'O_观察':obs,'指导标签':tag,'指导语':guide,'A_动作':act,
               'params':{k:v for k,v in p.items() if k not in ('dxs','scs')},
               'align':info,'md5':d['md5'],'selfCompare':d['selfCompare'],
               'pass':d['pass'],'next_phase':'open' if d['pass'] else 'closed','path':dst}
            ledger.append(e)
            if z not in best or e['C']>best[z]['C']:best[z]=e
            print(f"{z:18s} H{r:02d} C={e['C']:5d} 差={e['gap']:4d} 焦点={weak}({e['weakVal']:.4f})"
                  f"{' 轮转' if forced else ''} ⇒ {tag} 放行={e['next_phase']}")
            p=apply(p,act)
    json.dump(ledger,open(os.path.join(HERE,'自指导账本_v2.json'),'w',encoding='utf-8'),
              ensure_ascii=False,indent=1)
    gate={'threshold':TH,'weights':W,'weightsUnchanged':W=={'chamfer':.26,'row':.16,'col':.16,
          'dft':.14,'grad':.14,'dens':.14},'totalRounds':len(ledger),
          'bestC':max(e['C'] for e in ledger),'passRounds':sum(1 for e in ledger if e['pass']),
          'selfCompareAny':any(e['selfCompare'] for e in ledger),
          'nextPhase':'open' if any(e['pass'] for e in ledger) else 'closed',
          'distinctGuides':len(set(e['指导语'] for e in ledger)),
          'distinctFocus':len(set(e['weakest'] for e in ledger)),
          'focusSwitches':switches,
          'v1DefectFixed':'distinctGuides 1→'+str(len(set(e['指导语'] for e in ledger)))}
    json.dump(gate,open(os.path.join(HERE,'闸门状态_v2.json'),'w',encoding='utf-8'),
              ensure_ascii=False,indent=1)
    print('\n=== 闸门 v2 ===');print(json.dumps(gate,ensure_ascii=False,indent=1))
    for z,e in best.items():print(' 最优',z,'H%02d'%e['round'],'C=',e['C'],'差',e['gap'])
    return ledger,gate

if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
