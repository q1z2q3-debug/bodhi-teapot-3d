# -*- coding: utf-8 -*-
"""v8.3：把「自主自評 · 自問自答 · 系統升級」接進頁面

前置：生成_自问自答引擎.py（已跑，產 自问自答引擎.json）
     + 生成_指导回路.py（已跑，emergentVerdicts 真判定）

只改表現層與判據層，**不進 VB、不改幾何、不讓面板預設彈出（C6）**：
  ① GEO.selfQA / GEO.loop 帶 emergentVerdicts
  ② R 表加「自主自評」段：六問 Q/A、五條元判據、系統升級、Q5 恆紅
  ③ `A` 17→18：新增「引擎就位且 selfCertified 恆 false」硬斷言
  ④ `J` 7→8：新增 ⑧ 自主自評 O/C/V/A/R（沿用 v8.2b 修好的 5 參格式）
  ⑤ 版本／徽標／說明補一句
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '生成_小鹿三视_数学对齐版.py')
s = open(SRC, encoding='utf-8').read()
assert 'v8.3 已接' not in s, '已套用過'

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS :: ' + repr(a[:170])
    s = s.replace(a, b, cnt)

def ins(mark, text):
    global s
    assert mark in s, 'MISS mark ' + repr(mark[:100])
    s = s.replace(mark, text + mark, 1)

# ══════ ① Python 側讀引擎帳本 ══════
ins("LOOP_FILE = os.path.join(HERE, '指导回路.json')", r"""SELFQA_FILE = os.path.join(HERE, '自问自答引擎.json')
SELFQA = (json.load(open(SELFQA_FILE, encoding='utf-8'))
          if os.path.exists(SELFQA_FILE) else
          {'round':0,'selfCertified':True,'questions':[],'metaCriteria':{},
           'boundary':[],'systemUpgrade':{},'externalStillNeeded':[]})

""")
rep(" 'loop':LOOP,\n 'userOverride':USER_OVERRIDE,",
    " 'loop':LOOP,\n 'selfQA':SELFQA,\n 'userOverride':USER_OVERRIDE,")
rep(" 'version':'v8.2 生成↔設計融合回路（球諧／彈性桿／傅里葉／Chamfer／R表）'",
    " 'version':'v8.3 自主自評·自問自答·系統升級（球諧／彈性桿／傅里葉／Chamfer／R表）'")
rep("DEER · 生成↔設計 · v8.2", "DEER · 自主自評 · v8.3")

# ══════ ② R 表：自主自評段（插在「如實邊界」之前） ══════
SECT = r"""
 /* ── v8.3 自主自評 · 自問自答 · 系統升級（資料來自 GEO.selfQA，非手寫結論） ── */
 var Q=GEO.selfQA||{},QS=Q.questions||[],MT=Q.metaCriteria||{},SU=Q.systemUpgrade||{};
 x+='<h2>自主自評 · 自問自答 R'+(Q.round||0)+'（焦點 '+esc(Q.focus||'—')+'）</h2>';
 x+='<p><b>用戶第 14 句</b>　'+esc(Q.userWords||'')
   +'<br><b>selfCertified = '+String(Q.selfCertified)+'</b>　'
   +'<span class="'+((Q.selfCertified===false)?'ok':'no')+'">'
   +((Q.selfCertified===false)?'✓ 未自稱最佳／完成':'✗ 自證未關閉')+'</span>'
   +'　Q5 故意判不通過；問題重複率 vs 上一輪 = '+esc(Q.qRepetitionVsPrev)+'</p>';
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

"""
rep(" x+='</table><div class=\"lim\"><b>如實邊界</b>　'+esc(L.boundary)", SECT + " x+='</table><div class=\"lim\"><b>如實邊界</b>　'+esc(L.boundary)")

# 如實邊界舊文案更新（池已擴）
rep(" +'候選池 14 條終會枯竭 —— 擴池／讓生成側自提新目標，是下一輪缺口。'",
    " +'v8.3 已把池外自提目標寫回回路並逐條判 C7；但它們仍 pending，不冒充已突破。'")

# ══════ ③ A 自檢 17→18 ══════
A_ADD = r"""
 /* v8.3 已接：自主自評引擎就位且不自證（硬斷言，good 必為布林） */
 var Q=GEO.selfQA||{},EV=(GEO.loop&&GEO.loop.emergentVerdicts)||{};
 ok('自主自評引擎就位 · Q5 恆紅 · C7 已判定',
    (Q.selfCertified===false && (Q.questions||[]).length>=6 &&
     Object.keys(EV).length>=6 && Q.qRepetitionVsPrev<0.80),
    'R'+(Q.round||0)+' 焦點 '+(Q.focus||'—')+' · 自問 '+(Q.questions||[]).length+
    ' · 重複率 '+(Q.qRepetitionVsPrev||0).toFixed(3)+' · C7 '+Object.keys(EV).length+' 條');
"""
# 插在 audit() 回傳前：找 __AUDIT__ 賦值
rep(" window.__AUDIT__={lines:r,all:all};", A_ADD + " window.__AUDIT__={lines:r,all:all};")

# ══════ ④ J 自審 7→8（沿用 5 參 step 格式） ══════
J_ADD = r""" step('⑧ 自主自評 · 自問自答 · 系統升級（第 14 句）',
  {o:'用戶要「自主自評反思、自問自答、方向是突破創新與系統升級」。'
     +'v8.3 前：自評由我出題我判，R 表只是展示帳本；'
     +'第一版引擎 R1→R2 五問幾乎原樣復述、Q2 答案寫「四種」但算據實讀 6 種模式',
   c:'自問要自己生成問題、自答要掛可複算算據、'
     +'**要有一條永遠不通過的錨**（Q5：無第三方尺子 ⇒ 不得叫「最佳」）、'
     +'且每輪要真的改掉系統裡一樣東西。'
     +'判據讀 GEO.selfQA 與 GEO.loop.emergentVerdicts，不讀我上一輪結論'},
  (GEO.selfQA.selfCertified===false &&
   GEO.selfQA.questions.length>=6 &&
   GEO.selfQA.qRepetitionVsPrev<0.80 &&
   Object.keys(GEO.loop.emergentVerdicts||{}).length>=6 &&
   GEO.loop.checks.emergent_pool_evaluated===true),
  '落 生成_自问自答引擎.py（輪轉焦點／Q6 升級複驗／M2 真算 3-gram 重複率）'
   +'＋回路 C7 逐條判定；固定池 14 → 池外自提 7 條，真的被下一輪讀到',
  'Q5 恆 false、重複率 '+GEO.selfQA.qRepetitionVsPrev.toFixed(3)+
   '、C7 '+Object.keys(GEO.loop.emergentVerdicts||{}).length+' 條 eligible_pending；'
   +'外部實機／權屬收口仍列「需外部力量」，不代決');
"""
rep(" L.push('<div class=\"lim\">合計 <b>'+pass+'/'+tot+'</b> · 邊界：'",
    J_ADD + " L.push('<div class=\"lim\">合計 <b>'+pass+'/'+tot+'</b> · 邊界：'")

# ══════ ⑤ 說明補一句 ══════
rep(" +'<br><b>v8.2c</b>　預設淨屏＋自轉：",
    " +'<br><b>v8.3</b>　新增自主自評：按 <code>R</code> 看六問自問自答、五條元判據、"
    "池外自提目標的 C7 判定；<b>Q5 恆紅</b> —— 沒有第三方尺子，不自稱「最佳／完成」。'\n"
    " +'<br><b>v8.2c</b>　預設淨屏＋自轉：")

open(SRC, 'w', encoding='utf-8').write(s)
print('✓ v8.3 已接：GEO.selfQA / R 表段 / A 18 / J 8 / 版本')
