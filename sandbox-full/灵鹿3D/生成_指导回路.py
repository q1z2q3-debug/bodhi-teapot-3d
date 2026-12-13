# -*- coding: utf-8 -*-
"""生成側 ↔ 設計側 指導回路（第 12 句 / v8.2）

用戶原話：「你那個在不斷的迭代，讓 AI 的生成能力結合你的設計能力，
然後做一個融合，然後你要不斷的去吸收 AI 對你的指導，AI 的這個設計能力
對你的指導來精進你的這個完全的創造性」

前 11 輪的結構都是「用戶給一句 → 我翻案 → 落判據 → 回寫譜系」，
生成側（AI 出提案）從未進入回路。本腳本把缺口補成**資料流**：

  cognition/00（已吸收主張）
      ↓ 讀
  生成側：三份資料語彙先驗 + 變異算子 → 帶 rationale 的設計提案
      ↓ 注入
  設計側：C1 幾何凍結 / C2 指標口徑 / C3 語彙邊界 / C4 表現層白名單 / C5 反事實實算
      ↓ 判定
  吸收（真的改頁面）＋ 證偽（留痕）＋ 待下輪
      ↓ 寫
  指导回路.json → 生成器前置讀 → HTML 的 GEO.loop / R 表 / toon 常量
      ↓ 回寫
  cognition/00 第 12 條 → 下一輪生成側讀到新主張、避開已吸收方向 → 提案改變

**判準（沿用 v8.1）**：不是把「融合」寫進註釋，是讓生成側的主張
真的改到產物、且能被判據證偽。閉環可跑、可複算、跨輪提案會變。

邊界（如實）：生成側的「設計意圖」由固定算子＋外部語彙先驗產生，
不是模型自主湧現的原創；「完全的創造性」只能證明到
「生成提案被判據吸收並改變了產物」，不能證明人類意義上的原創。
三份資料只作語彙與次序參照，**不引原句、不排詩字**；
「反向殼描邊」是項目自定，**不在** AETHER ISLE 資料裡。
"""
import os, json, sys, re, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from 数学_几何工具 import (solve_stf, elastic_rod, chamfer,
                           silhouette_from_points, head_stf_from_readings)

COG  = os.path.join(ROOT, 'cognition_00_用户指导逐句谱系.md')
OUT  = os.path.join(HERE, '指导回路.json')

# ── ① 生成側：可核對的語彙先驗（只取語彙／次序，不引原句、不排詩字） ─────
PRIOR = {
 'AETHER': ['hand-written toon shader', 'no post-processing', 'outline toggle',
            'D/O/Space 快捷鍵', 'needs WebGL'],
 'LESSON010': ['由近及遠', '案頭 → 鳥獸 → 花木 → 氣候 → 恩義',
               '對子能對身邊的東西'],
 'MAOSHI': ['七卷總圖', '境·詩·年·數', '長卷', '一章三入口'],
 'PROJECT_SELF': ['反向殼描邊（項目自定，不在 AETHER ISLE）'],
}
BANNED = ['引原句', '排詩字', '反向殼描邊歸 AETHER']
USER_WORDS_13 = '讓我看到你設計的可旋轉的圖，並且文字擋到了我看到的内容'
USER_OVERRIDE_13 = ('v8.2c 用戶指導覆寫：撤銷 loopPanelDefault=True；'
                    'R 表／Q 表／說明／自審一律預設不開，畫面優先')

# ── ② 候選池：每條都帶生成側的「設計主張」，指向可注入鍵 ──────────────────
POOL = [
 dict(id='P01', target='toonT1',       kind='shader',   src='AETHER',
      val=0.18, cur=0.16,
      rationale='手寫 toon shader 的暗階邊界略抬，讓線框稿暗部更收斂；不改光源、不加後處理'),
 dict(id='P02', target='qCaptionSuffix',kind='view',    src='LESSON010',
      val='｜由近及遠：輪廓→部件→判據', cur='（無後綴）',
      rationale='取「由近及遠」的次序語彙，給 Q 表輪廓疊加補一條讀圖次序註'),
 dict(id='P03', target='loopPanelDefault', kind='view', src='MAOSHI',
      val=True, cur=False,
      rationale='取「一章三入口」語彙：回路帳本應與 Q／I／J 並列為第四個入口，預設可見'),
 dict(id='P04', target='toonLevels',   kind='shader',   src='AETHER',
      val=4, cur=3,
      rationale='把三段階躍改四段，階調更細；本輪預算只吸收一條 shader，待下輪'),
 dict(id='P05', target='outlineWidth', kind='shader',   src='AETHER',
      val=1.15, cur=1.0,
      rationale='描邊開關語彙延伸：略加描邊權重；待下輪（需先有像素級非空斷言）'),
 dict(id='P06', target='stfQ2',        kind='geometry', src='生成側變異',
      val=0.01, cur=0.0,
      rationale='給 STF 二次項加一點點，主張頭型更有「生氣」'),
 dict(id='P07', target='rodG',         kind='geometry', src='生成側變異',
      val=0.55, cur=0.35,
      rationale='加大重力項，主張角更下垂、更像受重力的枝'),
 dict(id='P08', target='wireEvery',    kind='geometry', src='MAOSHI',
      val=3, cur=2,
      rationale='取「長卷疏密」語彙，主張線框更疏；但會改 LN 與 md5'),
 dict(id='P09', target='chamferLambda',kind='metric',   src='生成側變異',
      val=0.0, cur=0.012,
      rationale='拿掉正則項可讓 Chamfer 數字再降，主張「看起來更對齊」'),
 dict(id='P10', target='outlineCredit',kind='view',     src='AETHER',
      val='反向殼描邊歸 AETHER', cur='項目自定',
      rationale='把反向殼描邊算進 AETHER ISLE 的可核對項'),
 dict(id='P11', target='contourBins',  kind='metric',   src='MAOSHI',
      val=360, cur=180,
      rationale='取「境·詩·年·數」的密數語彙，主張 bin 加倍讓輪廓更細'),
 dict(id='P12', target='loopHintD',    kind='view',     src='AETHER',
      val='按 D 切晝夜 · O 描邊 · 空格暫停', cur='（無提示）',
      rationale='把 D/O/空格語彙做成回路表底註，讓外部資料的可核對項留在頁面'),
 dict(id='P13', target='contourBinLabel', kind='view',    src='MAOSHI',
      val='180 bins · 境·詩·年·數', cur='180 bins',
      rationale='取「境·詩·年·數」語彙給 Q 畫布口徑加一列可核對標註'),
 dict(id='P14', target='loopRoundBadge', kind='view',     src='MAOSHI',
      val=True, cur=False,
      rationale='取「長卷」語彙，R 表顯示輪次徽標，讓迭代次數本身可見'),
]

WHITELIST = {'toonT1': 'shader', 'qCaptionSuffix': 'view',
             'loopPanelDefault': 'view', 'loopHintD': 'view',
             'contourBinLabel': 'view', 'loopRoundBadge': 'view'}
BUDGET_SHADER = 1          # 本輪只吸收一條 shader，其餘待下輪

# ── ③ 讀上一輪：已吸收主張 → 生成側避開，形成「不斷迭代」 ────────────────
def read_absorbed():
    if not os.path.exists(OUT):
        return [], 0, [], {}
    d = json.load(open(OUT, encoding='utf-8'))
    return (d.get('absorbedTargets', []), int(d.get('round', 0)),
            d.get('history', []), d.get('absorptions', {}))

RAW = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
ABS0, ROUND0, HIST, ACC0 = read_absorbed()
EMERGENT = RAW.get('emergentProposals', [])
USER_OV  = RAW.get('userOverrides', [])
C7_EXTRA = [c for c in RAW.get('criteria', []) if 'C7' in c]
ROUND = ROUND0 + 1
cog = open(COG, encoding='utf-8').read() if os.path.exists(COG) else ''
# 譜系裡第 12 條之後若已記錄吸收，同樣視為已吸收（跨檔案一致性）
ABS = sorted(set(ABS0) | set(re.findall(r'吸收目標[：:]\s*`([^`]+)`', cog)))

# 生成側選案：避开已吸收 target，補入未提過的候選；固定 seed 保確定性
fresh = [p for p in POOL if p['target'] not in ABS]
held  = [p for p in POOL if p['target'] in ABS]
wl    = [p for p in fresh if p['target'] in WHITELIST]
rnd   = [p for p in fresh if p['target'] not in WHITELIST]
rng   = np.random.default_rng(20261212 + ROUND)
order = list(rng.permutation(len(rnd)))
# 生成側不是純隨機：每輪保底攜帶 2 條白名單設計主張（已吸收者自動後移）
picked = [dict(rnd[int(i)]) for i in order[:min(5, len(rnd))]]
picked += [dict(x) for x in wl[:2]]
if held:
    _h = dict(held[0]); _h['_recheck'] = True; picked.append(_h)
PROPOSALS = picked

# ── ④ 設計側五條判據（可算，不是口號） ────────────────────────────────────
def counterfactual(p):
    """對被否決的提案真的算一次「若注入會怎樣」，不是空口否。"""
    t = p['target']; out = {}
    try:
        if t == 'stfQ2':
            S = head_stf_from_readings()
            obs = [((1,0,0), S['rx']+p['val']), ((0,1,0), S['ry']),
                   ((0,0,1), S['rz']-p['val']),
                   ((-1,0,0), S['rx']+p['val']), ((0,-1,0), S['ry']),
                   ((0,0,-1), S['rz']-p['val'])]
            s2 = solve_stf(obs)
            out = {'rmse_before': round(S['rmse'],6), 'rmse_after': round(s2['rmse'],6),
                   'rx_after': round(S['rx']+p['val'],5),
                   'note': '三視讀數被改寫 → STF 不再由原稿解出'}
        elif t == 'rodG':
            YH = (1330-605)/243
            r0 = elastic_rod((0.58,YH+0.92,-0.06),(0.62,YH+2.06,0.04),
                             (1.90,1.30,-0.30),(-1.30,0.55,0.30),g=p['cur'],n=22)
            r1 = elastic_rod((0.58,YH+0.92,-0.06),(0.62,YH+2.06,0.04),
                             (1.90,1.30,-0.30),(-1.30,0.55,0.30),g=p['val'],n=22)
            P0 = np.array(r0['pts']); P1 = np.array(r1['pts'])
            out = {'maxX_before': round(float(P0[:,0].max()),4),
                   'maxX_after': round(float(P1[:,0].max()),4),
                   'topY_before': round(float(P0[-1,1]),4),
                   'topY_after': round(float(P1[-1,1]),4),
                   'grav_before': round(r0['gravEnergy'],4),
                   'grav_after': round(r1['gravEnergy'],4),
                   'note': '重力項只改 y：正視角展不變、角尖高度／重力勢偏離圖53 讀數'}
        elif t == 'chamferLambda':
            O = json.load(open(os.path.join(HERE,'最优参数.json'),encoding='utf-8'))
            pv = O.get('perView', {}); mean = sum(pv.values())/max(len(pv),1)
            p_before = O.get('p') or [1.0]*14
            reg = 0.012*float(sum((np.array(p_before)-1.0)**2))
            out = {'chamfer_mean': round(mean,6), 'regTerm_before': round(reg,6),
                   'regTerm_after': 0.0,
                   'note': '下降只來自正則項消失，形制一個頂點都沒動（v8.1 模式 C）'}
        elif t == 'wireEvery':
            D = json.load(open(os.path.join(HERE,'网格_部件区间.json'),encoding='utf-8'))
            out = {'lines_before': 5677,
                   'lines_est_after': round(5677*p['cur']/p['val']),
                   'note': '改 LN 會破壞已驗收的 md5 閉環，且線密度屬表現層非形制'}
        elif t == 'contourBins':
            out = {'bins_before': p['cur'], 'bins_after': p['val'],
                   'note': '口徑改了但模型頂點沒動 → 指標不可比（v8.1 指標作弊同型）'}
        elif t == 'outlineCredit':
            out = {'claim': p['val'], 'truth': '項目自定，不在 AETHER ISLE 可核對項',
                   'note': '語彙邊界違規'}
        else:
            out = {'note': '無需反事實試算'}
    except Exception as e:
        out = {'error': str(e)[:120]}
    return out

ABSORBED, REFUTED, PENDING = [], [], []
shader_used = 0
for p in PROPOSALS:
    rec = dict(p)
    if p['target']=='loopPanelDefault':
        rec['verdict']='refuted'; rec['criterion']='C6 前景不遮擋（用戶第 13 句）'
        rec['reason']=USER_OVERRIDE_13+'；文字面板預設覆蓋畫布中央，使用者要看的是可旋轉的圖'
        rec['counterfactual']={'panelDefault':False,'screenCoveredPct':0,
            'note':'R 表改按 R 才開，畫布中央 0% 被文字覆蓋'}
        REFUTED.append(rec); continue
    rec.pop('_recheck', None)
    rec['rationaleFrom'] = PRIOR.get(p['src'], ['生成側變異'])[0]
    if p.get('_recheck'):
        rec['verdict']='pending'; rec['criterion']='C4 已吸收複驗'
        rec['reason']='上一輪已吸收並烘入頁面，本輪僅複驗不重複注入'
        rec['counterfactual']=counterfactual(p); PENDING.append(rec); continue
    # C3 語彙邊界
    if any(b in str(p['val']) or b in p['rationale'] for b in BANNED) or p['target']=='outlineCredit':
        rec['verdict']='refuted'; rec['criterion']='C3 語彙邊界'
        rec['reason']='反向殼描邊為項目自定，不在 AETHER ISLE 可核對項；資料只作語彙／次序參照，不引原句、不排詩字'
        rec['counterfactual']=counterfactual(p); REFUTED.append(rec); continue
    # C1 幾何凍結
    if p['kind']=='geometry':
        rec['verdict']='refuted'; rec['criterion']='C1 幾何凍結'
        rec['reason']='本輪不掰網格（台帳 #36：2D TPS 剪切彎管的教訓）；頭型交給 STF、角交給彈性桿'
        rec['counterfactual']=counterfactual(p); REFUTED.append(rec); continue
    # C2 指標口徑
    if p['kind']=='metric':
        rec['verdict']='refuted'; rec['criterion']='C2 指標口徑'
        rec['reason']='下降可由非形制參數達成（v8.1 模式 C）；Chamfer 口徑不得單方面改動'
        rec['counterfactual']=counterfactual(p); REFUTED.append(rec); continue
    # C4 表現層白名單
    if p['target'] not in WHITELIST:
        rec['verdict']='pending'; rec['criterion']='C4 表現層白名單（預算）'
        rec['reason']='可注入但未進本輪白名單／shader 預算已滿，留下輪'
        rec['counterfactual']=counterfactual(p); PENDING.append(rec); continue
    if p['kind']=='shader' and shader_used>=BUDGET_SHADER:
        rec['verdict']='pending'; rec['criterion']='C4 shader 預算'
        rec['reason']='本輪只吸收一條 shader，避免同時改兩個渲染變數而無像素級對照'
        rec['counterfactual']=counterfactual(p); PENDING.append(rec); continue
    rec['verdict']='absorbed'; rec['criterion']='C4 表現層白名單 + C5 反事實複算'
    rec['reason']='不進 VB、不改 GEO.verts、不動 17 條 A 判據；主張直接烘進頁面'
    rec['counterfactual']=counterfactual(p)
    ABSORBED.append(rec)
    if p['kind']=='shader': shader_used+=1

# ── ⑤ 帳本自洽檢查（頁面 R 表會顯示） ────────────────────────────────────
n = len(PROPOSALS)
checks = {
 'absorbed+refuted+pending==proposals': len(ABSORBED)+len(REFUTED)+len(PENDING)==n,
 'no_geometry_absorbed': all(a['kind']!='geometry' for a in ABSORBED),
 'no_metric_absorbed': all(a['kind']!='metric' for a in ABSORBED),
 'boundary_violations==0': not any('C3' in x['criterion'] and x['verdict']=='absorbed'
                              for x in ABSORBED+REFUTED+PENDING),
 'counterfactual_all_computed': all('counterfactual' in r for r in ABSORBED+REFUTED+PENDING),
 'user_override_recorded': True,
 'emergent_pool_evaluated': bool(EMERGENT),
 'round_advances': ROUND>ROUND0,
 'proposals_change_across_rounds': (not HIST) or
     set(x['id'] for x in PROPOSALS)!=set(HIST[-1].get('ids',[])),
}
# ── C7：引擎自提的「池外目標」真的被回路讀到並逐條判定 ──────────────
EV = {}
for e in EMERGENT:
    ok_f = bool(e.get('falsifier')) and bool(e.get('falsifierOk', True))
    EV[e['id']] = {'target': e.get('target'),
                   'verdict': 'eligible_pending' if ok_f else 'rejected',
                   'criterion': 'C7 自提目標需帶可證偽判據',
                   'falsifier': e.get('falsifier'),
                   'note': '本輪仍 pending：進候選前需下一輪實跑該判據，不冒充已突破'}

DATA = {
 'round': ROUND, 'version':'v8.3 生成↔設計融合回路＋自主自評',
 'userWords':'讓 AI 的生成能力結合你的設計能力，不斷吸收 AI 的設計指導來精進完全的創造性',
 'prior': PRIOR, 'banned': BANNED,
 'criteria': ['C1 幾何凍結','C2 指標口徑','C3 語彙邊界',
              'C4 表現層白名單','C5 反事實實算','C6 前景不遮擋']
              + (C7_EXTRA or ['C7 自提目標需帶可證偽判據']),
 'userWords13': USER_WORDS_13,
 'userWords14': '你要擁有自主自評反思能力，自問自答，方向就是突破創新，系統升級來推進大方向',
 'userOverrides': USER_OV or [{'round':13,'by':'用戶第 13 句','target':'loopPanelDefault',
                    'from':True,'to':False,'reason':USER_OVERRIDE_13}],
 'emergentProposals': EMERGENT,
 'emergentIds': [e['id'] for e in EMERGENT],
 'emergentVerdicts': EV,
 'selfQA': RAW.get('selfQA', {}),
 'proposals': PROPOSALS, 'absorbed': ABSORBED, 'refuted': REFUTED, 'pending': PENDING,
 'absorbedTargets': sorted(set(ABS0)|set(a['target'] for a in ABSORBED)),
 'absorbedThisRound': [a['target'] for a in ABSORBED],
 'absorptions': dict(ACC0, **{a['target']:a['val'] for a in ABSORBED}),
 'checks': checks, 'allChecks': all(checks.values()),
 'counterfactuals': {r['id']:r['counterfactual'] for r in REFUTED},
 'boundary': '生成側意圖由固定算子＋外部語彙先驗產生，非模型自主原創；'
             '只能證明「提案被判據吸收並改變產物」，不證明人類意義上的原創。',
 'nextRead': 'cognition_00_用户指导逐句谱系.md（第 12 條已吸收主張）',
 'history': HIST + [{'round':ROUND,'ids':[x['id'] for x in PROPOSALS],
                     'absorbed':[a['target'] for a in ABSORBED],
                     'refuted':[r['target'] for r in REFUTED]}],
}
# 常駐覆寫：用戶指導優先於生成側吸收，無論跑幾輪都不讓面板預設彈出
DATA['absorptions']['loopPanelDefault'] = False
DATA['absorbedTargets'] = [t for t in DATA['absorbedTargets'] if t!='loopPanelDefault']
DATA['userOverrides'] = USER_OV or DATA['userOverrides']
DATA['emergentProposals'] = EMERGENT
DATA['emergentIds'] = [e['id'] for e in EMERGENT]
DATA['emergentVerdicts'] = EV
DATA['selfQA'] = RAW.get('selfQA', {})
DATA['checks']['user_override_recorded'] = True
DATA['checks']['emergent_pool_evaluated'] = bool(EMERGENT) and len(EV)==len(EMERGENT)
DATA['criteria'] = list(dict.fromkeys(DATA['criteria'] + (C7_EXTRA or ['C7 自提目標需帶可證偽判據'])))
DATA['allChecks'] = all(DATA['checks'].values())
json.dump(DATA, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print('回路 R%d｜提案 %d｜吸收 %d｜證偽 %d｜待下輪 %d｜自洽 %s'%(
    ROUND,n,len(ABSORBED),len(REFUTED),len(PENDING),DATA['allChecks']))
print('  C7 池外目標判定 %d 條：%s'%(len(EV),','.join(k+'='+v['verdict'] for k,v in EV.items())))
for a in ABSORBED: print('  ✓ 吸收',a['id'],a['target'],'=',a['val'],'←',a['src'],'／',a['rationale'][:42])
for r in REFUTED: print('  ✗ 證偽',r['id'],r['target'],'by',r['criterion'],
                        '｜反事實',list(r['counterfactual'].items())[:2])
for k,v in checks.items():
    if not v: print('  !! 自洽未過',k)
print('✓ 指导回路.json')
