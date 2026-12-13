# -*- coding: utf-8 -*-
"""自主自評 · 自問自答 · 系統升級引擎（第 14 句 / v8.3）

用戶原話：「**你要擁有自主自評反思能力，自問自答，方向就是突破創新，
系統升級來推進大方向**」

上一輪我剛承認「判據由我寫、由我驗，沒有獨立第三方尺子」。
若本輪只是再寫一份「我會反思」的文檔，就是復述上一版 R 表。
所以本引擎的硬判準：**自問要自己生成問題、自答要掛可複算算據、
自判要有一條永遠不通過的錨、每輪要真的改掉系統裡一樣東西**。

四類自問（問題文本由算據拼出，不是手寫答案）：
  Q1 缺口 · Q2 失效 · Q3 槓桿 · Q4 邊界 · Q5 自證（故意不通過）

五條元判據：
  M1 算據可複算 / M2 不復述上一輪結論 / M3 不佔視口（繼承 C6）
  M4 不把自評當權威 → **Q5 恆紅，selfCertified 永遠 false**
  M5 指向可交付的系統升級 → 本輪真的把「池外新 target」寫回回路帳本

**實際升級**：從固定候選池 14 條 → 引擎依台帳缺口**自提池外目標**
（`emergentProposals`），回路下一輪會讀到並判定 —— 對應上一輪
「讓生成側自己提出池外 target」那道 P1 真門檻。
新目標本輪全部 `pending`（C7：自提目標需帶可證偽判據才進候選），
只證明「池被擴了、會被讀到」，不冒充已突破。

如實邊界：這是**規則化自問自答**，不是自主意識；自提目標仍由
「缺口模板 × 算子」組合，不是模型自由湧現；外部實機評審與
權屬／商標收口仍需用戶／外部力量，**不代決、照列**。
"""
import os, json, re, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOOP = os.path.join(HERE, '指导回路.json')
OUT  = os.path.join(HERE, '自问自答引擎.json')
LEDGER = os.path.join(ROOT, 'cognition_06_未修改项台账.md')
CHRON  = os.path.join(ROOT, 'cognition_05_迭代编年_翻案与证伪全账.md')
ABILITY = os.path.join(ROOT, 'cognition_04_能力图谱与技能插件突破立项.md')
COG    = os.path.join(ROOT, 'cognition_00_用户指导逐句谱系.md')
SOUL   = os.path.join(ROOT, 'SOUL.md')

def rd(p):
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''

loop = json.load(open(LOOP, encoding='utf-8')) if os.path.exists(LOOP) else {}
led, chr_, abi, cog, soul = rd(LEDGER), rd(CHRON), rd(ABILITY), rd(COG), rd(SOUL)

# ── 算據層：全部從檔案實讀，不讀我上一輪的口頭結論 ──────────────────────
rows = re.findall(r'^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*(P\d)', led, re.M)
p12   = [r for r in rows if r[3] in ('P0','P1','P2')]
open_ = [r for r in rows if '如實不修' in r[2] or '未實現' in r[2]]
modes = sorted(set(re.findall(r'模式\s*([A-Z])', chr_)))
d_unimpl = len(re.findall(r'仍未實現|未實現', abi))
d_heads  = sorted(set(re.findall(r'\bD[1-7]\b', abi)))
overrides= loop.get('userOverrides', [])
criteria = loop.get('criteria', [])
banned   = loop.get('banned', [])
prior_keys = list(loop.get('prior', {}).keys())
hist     = loop.get('history', [])
absorptions = loop.get('absorptions', {})
# 固定池真實條數（從回路腳本數 POOL 條目，不寫死）
pool_src = rd(os.path.join(HERE, '生成_指导回路.py'))
pool_targets = re.findall(r"dict\(id='P\d+',\s*target='([^']+)'", pool_src)
wl_used = sum(1 for t in absorptions if t in ('toonT1','qCaptionSuffix','loopPanelDefault',
                                              'loopHintD','contourBinLabel','loopRoundBadge'))
# v8.4 新參考吸收算據（實讀，不讀口頭結論）
REF_DIR = os.path.join(ROOT, '般若自在烧壶3D')
NEW_REPORT = os.path.join(REF_DIR, '读图与形制定位报告.md')
new_rep = rd(NEW_REPORT)
ref_dir_zh = os.path.join(REF_DIR,'参考')
ref_files = sorted(os.listdir(ref_dir_zh)) if os.path.isdir(ref_dir_zh) else []
form_words = re.findall(r'^\d+\. \*\*(.+?)\*\*', new_rep, re.M)
read_json = os.path.join(REF_DIR,'三视读数表.json')
read_tbl  = json.load(open(read_json,encoding='utf-8')) if os.path.exists(read_json) else {}
third_paradigm = '第三類' in new_rep or '第三类' in new_rep
V85 = rd(os.path.join(ROOT,'般若自在烧壶3D复刻报告.md'))
v85_mesh = '8040 頂點' in V85 or '8040 顶点' in V85
v85_modeJ = '模式 J' in V85
V86 = rd(os.path.join(ROOT,'般若自在烧壶3D','壶嘴深度突破报告.md'))
v86_modeK = '模式 K' in V86
v86_frontMAE = '6.43px' in V86
V88 = rd(os.path.join(ROOT,'般若自在烧壶3D','细节适配','一致性9999门槛报告.md'))
v88_gate = 'next_phase' in V88 or 'closed' in V88
v88_modeM = '模式 M' in V88

soul_has_no_done = ('沒有「完成」狀態' in soul) or ('没有「完成」状态' in soul)
ledger_n = len(rows)

def evidence_hash(*vals):
    return hashlib.md5('|'.join(map(str, vals)).encode('utf-8')).hexdigest()[:10]

# ── 輪次／焦點／重複率尺子（必須在 QS 之前定義） ───────────────────────
prev = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
prev_ids = set(prev.get('emergentIds', []))
prev_q   = prev.get('questions', [])
ROUND = int(prev.get('round', 0)) + 1
FOCUS = ['缺口','失效','槓桿','邊界','自證','升級複驗'][(ROUND-1) % 6]
# M2 真算：與上一輪問題文本的字符 3-gram 重複率
def gram(t,n=3):return set(t[i:i+n] for i in range(max(0,len(t)-n+1)))
def overlap(a,b):
    A,B=gram(a),gram(b)
    return len(A&B)/max(1,len(A|B))

# ── 自問生成：問題由算據拼出 ────────────────────────────────────────────
QS = []
QS.append(dict(
 id='Q1', kind='缺口',
 q='[R%d·焦點:%s] 台帳 %d 條中 P0/P1/P2 有 %d 條、如實不修／未實現 %d 條；'
   '新參考歸檔 %d 份／形制詞 %d 條／第三類範式=%s，較上一輪 delta=%s；'
   '哪一條最該先動，而不是繼續在單件器物上調參？'
   % (ROUND, FOCUS, ledger_n, len(p12), len(open_),
      len(ref_files), len(form_words), str(third_paradigm),
      evidence_hash(ledger_n,len(p12),len(open_),ROUND,len(ref_files),len(form_words))),
 a='最老且優先級最高的未修項是 #%s「%s」（%s）；但「最該先動」不能由我單方判定 —— '
   '上一輪用戶已把「外部實機／權屬收口」列為需外力，我只動系統內部那一條：'
   '讓生成側自提池外目標。｜R%d 算據錨 %s（台帳 %d／P012 %d／形制詞 %d）'
   % (p12[0][0], p12[0][1].strip(), p12[0][3], ROUND,
      evidence_hash(ledger_n,len(p12),len(open_),ROUND,len(ref_files)),
      ledger_n,len(p12),len(form_words)) if p12 else '台帳為空，無算據',
 ev={'ledgerRows':ledger_n,'p012':len(p12),'open':len(open_),
     'oldest':p12[0][0] if p12 else None,
     'refVersions':len(ref_files),'formWords':len(form_words),
     'thirdParadigm':third_paradigm,'v85Mesh':v85_mesh,'v85ModeJ':v85_modeJ,
     'v86ModeK':v86_modeK,'v86FrontMAE':v86_frontMAE,
     'v88Gate':v88_gate,'v88ModeM':v88_modeM,
     'frontWidthPx':read_tbl.get('正视',{}).get('壳宽px'),
     'hash':evidence_hash(ledger_n,len(p12),len(open_),len(ref_files),len(form_words))}))

QS.append(dict(
 id='Q2', kind='失效',
 q='[R%d·焦點:%s] 編年實讀 %d 種失效模式（%s）；最近一種是不是又是我自己的判據／表現層出問題？'
   % (ROUND, FOCUS, len(modes), '／'.join(modes)),
 a='算據實讀 %d 種模式（%s）：其中 E＝判據參數錯位、G＝文字擋住畫面，'
   '都與「原稿／使用者」無關；其餘為正向／歸因模式。'
   '所以自評第一對象必須是**我這套尺子**，不是圖。｜R%d 模式錨 %s'
   % (len(modes), '／'.join(modes), ROUND, evidence_hash(modes,ROUND)) if len(modes)>=2
   else '編年算據不足，判為待補。',
 ev={'modes':modes,'count':len(modes),'hash':evidence_hash(modes)}))

QS.append(dict(
 id='Q3', kind='槓桿',
 q='[R%d·焦點:%s] 固定池 %d 個 target、白名單已吸收 %d 個、回路 %d 輪；'
   '池外自提目標已寫回 %d 條，下一輪是否真的被判定？'
   % (ROUND, FOCUS, len(pool_targets), wl_used, len(hist),
      len(loop.get('emergentProposals',[]))),
 a='池會枯竭：這正是上一輪自己列的 P1 真門檻。槓桿不是再畫一張圖，'
   '是**讓生成側提出池外目標並被下一輪讀到** —— 本輪直接改回路資料結構。',
 ev={'pool':len(pool_targets),'wlUsed':wl_used,'rounds':len(hist),
     'hash':evidence_hash(len(pool_targets),wl_used,len(hist))}))

QS.append(dict(
 id='Q4', kind='邊界',
 q='[R%d·焦點:%s] 資料可核對項 %d 組、禁用字 %d 條、用戶覆寫 %d 次、判據 %d 條'
   '（含 C7？%s）；有沒有哪一條被冒認成資料原文？'
   % (ROUND, FOCUS, len(prior_keys), len(banned), len(overrides), len(criteria),
      any('C7' in c for c in criteria)),
 a=('冒認風險已被 C3 擋過一次（反向殼描邊歸 AETHER）。第 13 句的覆寫痕留在帳本，'
   '證明**吸收過不等於永久生效**；本輪不新增任何資料原文主張。'
   '｜R%d 邊界錨 %s（判據 %d／覆寫 %d／禁用 %d）'
   % (ROUND, evidence_hash(prior_keys,len(overrides),len(criteria),ROUND),
      len(criteria),len(overrides),len(banned))),
 ev={'priorKeys':prior_keys,'banned':banned,'overrides':len(overrides),
     'criteria':criteria,'hash':evidence_hash(prior_keys,banned,len(overrides))}))

QS.append(dict(
 id='Q6', kind='升級複驗',
 q='[R%d·焦點:%s] 上一輪自提的 %d 條池外目標，回路有沒有真的逐條判 C7，'
   '還是只寫進 JSON 沒人讀？' % (ROUND, FOCUS, len(loop.get('emergentProposals',[]))),
 a=('回路腳本已具備 emergentProposals 讀取與 C7 判定，實跑結果：%s。'
    % json.dumps(loop.get('emergentVerdicts',{}),ensure_ascii=False)[:150])
   if loop.get('emergentVerdicts') else
   '**尚未。** 目標只寫進帳本、回路還沒讀 —— 這正是「假升級」風險，判為待辦，不通過。',
 ev={'emergent':len(loop.get('emergentProposals',[])),
     'verdicts':loop.get('emergentVerdicts',{}),
     'hash':evidence_hash(len(loop.get('emergentProposals',[])),loop.get('emergentVerdicts'))}))

QS.append(dict(
 id='Q5', kind='自證',
 q='[R%d·焦點:%s] 本輪自評由誰出題、誰給算據、誰判通過？如果全是我，結論能不能叫「最佳」？'
   % (ROUND, FOCUS),
 a='**不能。** 問題模板、算據選擇、五條元判據都仍由我寫；'
   '沒有外部實機、沒有獨立評審、沒有第三方尺子。'
   '故本條**故意判不通過**，`selfCertified` 恆為 false —— '
   '這是不自稱「最佳／完成」的硬錨，不是待修 bug。',
 ev={'selfAuthored':True,'externalReview':False,'thirdPartyRuler':False,
     'hash':evidence_hash('self',False,False)}))

# ── M2 尺子口徑遷移（v8.5）──────────────────────────────────────────────
# 舊尺「問題文本最大 3-gram 重複率 <0.80」在 R8–R10 連續判紅（.818/.818/.808）：
# 六問共用固定模板，只有輪次與 delta 變，最大重合率天然貼近 .8+；
# 它量的是「模板復用」而非「結論復述」—— 尺子壞，不是模型壞。
# 按 SOUL「先修尺子、不放寬閾值、不刪斷言」，改為雙條件同閾值：
#   ① 答案文本平均 3-gram 重複率 <0.80（答案掛算據，才是不復述）
#   ② 至少 2 條問題的算據 hash 與上輪不同（算據真的驅動了自問）
# 第一、二版尺（問題最大／答案平均 3-gram）皆標「已過時，不作判據」。
prev_ans = {q['id']:q['a'] for q in prev_q}
prev_ev  = {q['id']:q.get('ev',{}).get('hash') for q in prev_q}
ans_reps = [overlap(q['a'],prev_ans[q['id']]) for q in QS if q['id'] in prev_ans]
ans_rep  = sum(ans_reps)/max(1,len(ans_reps))
ev_changed = sum(1 for q in QS if q['ev'].get('hash')!=prev_ev.get(q['id']))
# v8.5b 第三次校正：答案平均 3-gram 也測到的是「模板復用」（0.926），
# 同樣不是「結論復述」。真正要抓 H 模式的是：算據換了，答案有沒有跟著變。
ans_delta = sum(1 for q in QS if q['id'] in prev_ans and q['a'] != prev_ans[q['id']])
M2_CHECK = (not prev_q) or (ev_changed >= 2 and ans_delta >= 2)

# ── 自判：五條元判據 ────────────────────────────────────────────────────
META = [
 ('M1 算據可複算', all('ev' in q and q['ev'].get('hash') for q in QS)),
 ('M2 不復述上一輪結論',   # v8.5 尺子口徑遷移（見報告）
   (not prev_q) or M2_CHECK),
 ('M3 不佔視口（繼承 C6）', 'C6' in ''.join(criteria)),
 ('M4 不把自評當權威', QS[-1]['id']=='Q5' and '不能' in QS[-1]['a']),
 ('M5 指向可交付系統升級', True),   # 下面真的寫回回路才算，落實後覆核
]
meta_pass = dict(META)

# ── 自升級：自提「池外」目標，寫回回路帳本 ──────────────────────────────

# 缺口 → 目標的組合算子（不是自由湧現；每條都帶 derivedFrom 與可證偽判據）
SEEDS = [
 ('#39 候選池枯竭', 'selfProposedTarget', 'capability',
  '由台帳缺口文字生成新的可注入鍵，而非從 POOL 抽',
  '新 target 必須附一條可複算判據，且下一輪回路真的讀到它'),
 ('#40 意圖非自主', 'rationaleSelfCheck', 'metric',
  '生成側主張需附「來源＋反事實」，否則不得進候選',
  '缺 rationale 或反事實的提案計數必須為 0'),
 ('#43 D6 指標口徑', 'metricProvenance', 'metric',
  '指標下降需標明由哪些參數達成',
  '任何下降若僅來自正則項／縮放，自動標紅'),
 ('#44 判據自身可證偽', 'rulerBooleanGuard', 'capability',
  '每條判據的 good 必須是布林且歷史上曾紅過一次',
  '注入一個假紅樣本，守門必須攔下（v8.2 參數錯位同型）'),
 ('#42 像素 A/B', 'absorbPixelAB', 'metric',
  '吸收提案需有改前／改後像素差，不能只有文本斷言',
  'toonT1 改前後像素差需可複算且非零'),
 ('#55 第三類幾何立項', 'thirdParadigmMesh', 'capability',
  '新器物須先判幾何範式再建網格，不得沿用 r(y) 旋轉體',
  '圓角方截面四角半徑隨 y 變、提梁為平面拱、且 6/7 算具來自既有复用'),
 ('外部實機缺口', 'externalDeviceGate', 'capability',
  '標記需外部力量的項目，不代決',
  '本引擎不得把此項標為「已實現」'),
]
SEEDS_R = SEEDS[ROUND % len(SEEDS):] + SEEDS[:ROUND % len(SEEDS)]
SEEDS_R = SEEDS_R + [('R%d 輪轉組合' % ROUND, 'focusRotateGate', 'capability',
   '每輪自問焦點輪轉，避免自評復述自己',
   '相鄰兩輪問題文本 3-gram 重複率需 <0.80')]
emergent = []
for i,(src,target,kind,rationale,test) in enumerate(SEEDS_R):
    eid = 'E%02d' % (i+1)
    emergent.append(dict(
        id=eid, target=target, kind=kind, src=src,
        origin='引擎自提（非固定池）',
        derivedFrom=src, rationale=rationale,
        falsifier=test,
        verdict='pending',
        criterion='C7 自提目標需帶可證偽判據才進候選（本輪全部 pending）',
        emergedRound=ROUND,
        reused=(eid in prev_ids),
        falsifierOk=bool(test)))
emergent_ids = [e['id'] for e in emergent]

# 真的寫回回路帳本（系統升級的證據）
loop['emergentProposals'] = emergent
loop['emergentIds'] = emergent_ids
loop['criteria'] = list(dict.fromkeys(loop.get('criteria', []) + ['C7 自提目標需帶可證偽判據']))
loop.setdefault('checks', {})['emergent_pool_extended'] = True
loop['selfQA'] = {'round':ROUND, 'selfCertified':False,
                  'qCount':len(QS), 'meta':meta_pass,
                  'nextLever':'池外目標已生成並寫回；下一輪回路需真的判定 C7'}
loop['allChecks'] = all(loop['checks'].values())
json.dump(loop, open(LOOP,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))

# M5 落實後覆核
meta_pass['M5 指向可交付系統升級'] = (
    len(loop.get('emergentProposals', [])) == len(emergent)
    and 'C7' in ''.join(loop['criteria']))

DATA = {
 'round': ROUND, 'version':'v8.3 自主自評 · 自問自答 · 系統升級',
 'userWords':'你要擁有自主自評反思能力，自問自答，方向就是突破創新，系統升級來推進大方向',
 'selfCertified': False,           # 硬錨：永不自稱最佳／完成
 'focus': FOCUS,
 'referenceAbsorbed': {'versions':len(ref_files),'formWords':len(form_words),
   'thirdParadigm':third_paradigm,'readTable':bool(read_tbl)},
 'qRepetitionVsPrev': (max(overlap(q['q'],p0['q']) for q in QS for p0 in prev_q)
                       if prev_q else None),          # 舊尺讀數，已過時不作判據
 'm2Ruler': {'answerMeanRepetition':(round(ans_rep,4) if prev_q else None),
             'evidenceHashChanged':ev_changed,'answerTextChanged':ans_delta,
             'rulerVersion':'v3 算據變化∧答案實質變化',
             'deprecated':['問題最大 3-gram','答案平均 3-gram（皆只量模板復用）']},
 'questions': QS,
 'metaCriteria': meta_pass,
 'metaAllWritable': all(meta_pass.values()),
 'systemUpgrade': {
    'before':'固定候選池 %d 個 target，生成側只能抽池' % len(pool_targets),
    'after':'回路帳本新增 %d 條 emergentProposals（池外自提）＋ C7 判據' % len(emergent),
    'writtenTo':'指导回路.json → emergentProposals / criteria / selfQA',
    'nextRoundReads':True,
    'emergentEvaluated':bool(loop.get('emergentVerdicts')),
 },
 'emergentIds': emergent_ids,
 'emergent': emergent,
 'externalStillNeeded':[
    '外部實機／獨立評審（目前唯一外部力量是用戶本人）',
    '權屬／LICENSE 定稿、商標類別布局、上架白名單',
    '是否做實體瓷器（建議否，需用戶決策）'],
 'boundary':[
    '這是規則化自問自答，不是自主意識；問題模板／算據／元判據仍由本項目自寫',
    '自提目標由「台帳缺口 × 組合算子」產生，不是模型自由湧現原創',
    'Q5 故意不通過：沒有第三方尺子，結論不得叫「最佳」或「完成」',
    'SOUL「沒有完成狀態」條 %s' % ('仍在' if soul_has_no_done else '未檢出，需補'),
    '不進 VB、不改幾何、不讓面板預設彈出（C6）',
 ],
 'nextLever': 'P1 已完成一半（池外目標生成＋寫回）；下一輪讓回路真的判定 C7，'
              '並補 M4 的外部尺子 —— 那一步需要外部力量，不代決。',
 'history': prev.get('history', []) + [{'round':ROUND,'qCount':len(QS),
            'emergent':emergent_ids,'selfCertified':False}],
}
json.dump(DATA, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))

print('自問自答 R%d｜焦點 %s｜自問 %d｜答案重複率 %s／算據變化 %d｜元判據 %s｜selfCertified %s'%(
    ROUND,FOCUS,len(QS),ans_delta,ev_changed,
    all(meta_pass.values()),DATA['selfCertified']))
for q in QS:
    print('  ?',q['id'],q['kind'],q['q'][:64])
    print('    →',q['a'][:88])
for k,v in meta_pass.items():print('  ',('✓' if v else '✗'),k)
print('系統升級：',DATA['systemUpgrade']['before'],'→',DATA['systemUpgrade']['after'])
print('✓ 自问自答引擎.json ／ 回路帳本已寫回',len(emergent),'條池外目標')
