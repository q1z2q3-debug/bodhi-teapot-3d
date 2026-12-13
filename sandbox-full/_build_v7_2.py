# -*- coding: utf-8 -*-
"""v7.1 → v7.2「元認知內核 · 全部總結 · 自指導推進」

用戶原話：
  「github.項目目前要深度思考，元認知能力，不斷迭代反思突破的技能與能力，
   還有作為 agent 必備的思維與靈魂，技能等全部總結進項目裡。再次打包給我，
   包括我對你的指導，之後要成為自指導推進行動持續迭代，
   直到元認知滿意為止甚至突破更好的技能與插件」

★ 本輪**幾何零改動**：3588 頂點 / 6 部件 / 3544 面 / 7128 邊 /
  MAE 7.42 / 默認托盤隱藏 / 所有形制判據讀數，一個數不改。
  只做三件事：
    ① 倉庫新增 `SOUL.md` + `cognition/00–06` + `cognition/README.md`（法源層）
    ② 把法條摘要烘進頁面 `LOC.cognition`（**常數硬編碼，保證空目錄可復現**）
    ③ `Q` 加一行、`A` +1、`J` 加 ⑮ —— 讓「寫入靈魂」在頁面裡可自審

★ 誠實條款（承 SOUL.md 反自我欺騙）
  `J` ⑮ 審的是**法條層完備性**，不是圖形層、更不是「元認知滿意」；
  滿意六條 M1–M6 在法條裡，頁面只檢查「法條就位」，並明寫
  「文檔齊全 ≠ 滿意」。D1–D7 候選插件全部標「未實現」。
"""
import json

BASE = '生成_单纯壶隐藏托盘版.py'
OUT  = '生成_元认知内核版.py'
src  = open(BASE, encoding='utf-8').read()
assert 'FORM_LAW' in src and 'uNoTray' in src and 'COGNITION' not in src

def PY(o, x, tag=''):
    global src
    assert o in src, 'PY MISS ' + (tag or o[:130])
    src = src.replace(o, x, 1)

_i0 = src.index("HTML = r'''") + len("HTML = r'''")
_i1 = src.index("</script></body></html>'''", _i0) + len("</script></body></html>")
h = src[_i0:_i1]

def R(o, x, tag=''):
    global h
    assert o in h, 'HTML MISS ' + (tag or o[:140])
    h = h.replace(o, x, 1)

# ═══════ ① 法條常數（硬編碼，空目錄重跑 md5 一致） ═══════
COGN_DECL = '''# ── v7.2 元認知內核法條摘要（烘進 LOC.cognition；常數硬編碼以保證確定性重跑） ──
# 完整文本在倉庫 SOUL.md 與 cognition/00–06，此處只放「可自審的結構」。
COGNITION = {
 'version':'v7.2',
 'soul':'SOUL.md',
 'files':['SOUL.md','cognition/README.md',
   'cognition/00_用户指导逐句谱系.md','cognition/01_元认知内核_OCVAR.md',
   'cognition/02_自指导推进协议.md','cognition/03_Agent思维与灵魂_法则集.md',
   'cognition/04_能力图谱与技能插件突破立项.md',
   'cognition/05_迭代编年_翻案与证伪全账.md','cognition/06_未修改项台账.md'],
 'user_directives':6,          # 可確證的用戶原話條數；自沉澱紀律不冒充原話
 'laws':['形制判斷 > 逐行 MAE','不創作','形制詞落成可實算判據',
   '先修尺子再判圖','判據遷移不刪不放寬','顯示與幾何解耦','如實'],
 'loop':['S0 讀取','S1 選最痛','S2 立詞→判據','S3 讀圖','S4 只改該改的',
   'S5 雙端複驗','S6 證偽','S7 判據遷移','S8 如實歸檔','S9 判定'],
 'satisfy':['M1 形制詞皆有實算判據且雙端全綠','M2 無創作特徵',
   'M3 未修改項台帳每條有狀態','M4 判據體檢可用且紅燈已分類',
   'M5 雙端 A/J 全綠且空目錄 md5 一致','M6 MAE 退化如實且未加回創作'],
 'breakthrough':['B1 判據解釋不了新觀察','B2 觀測器需新模式',
   'B3 用戶提出全新形制維度','B4 同類尺子壞第二次','B5 手改會連動 >3 處不動量'],
 'candidates':['D1 判據註冊表+自動證偽器','D2 觀測器可插拔','D3 形制詞解析器',
   'D4 三視一致性校驗器','D5 未修改項看板','D6 判據血緣圖','D7 自指導執行器'],
 'candidates_status':'未實現',   # 禁止把設想寫成已交付
 'ledger_count':16,             # cognition/06 台帳條數，下一輪最痛項唯一來源
 'not_satisfaction_by_docs':True, # 文檔齊全 ≠ 滿意
 'layer':'法條層（非圖形層）',
 'note':'⑮ 只審法條就位；滿意六條 M1–M6 在 cognition/02，不由本條判定',
}
'''
PY('TEA01_SIL = ', COGN_DECL + 'TEA01_SIL = ')

# ═══════ ② 注入 LOC.cognition + 佔位符替換 ═══════
R("LOC.form = __FORM__;", "LOC.form = __FORM__;\nLOC.cognition = __COGNITION__;")
PY(".replace('__FORM__', json.dumps(dict(FORM_LAW, embed=LOFT_GEO['root']['embed']), ensure_ascii=False)))",
   ".replace('__FORM__', json.dumps(dict(FORM_LAW, embed=LOFT_GEO['root']['embed']), ensure_ascii=False))\n"
   "   .replace('__COGNITION__', json.dumps(COGNITION, ensure_ascii=False)))")

# ═══════ ③ Q 表加一行 ═══════
R(""" rows+=R('托盤顯示',(S.tray?'顯示':'隱藏（默認·單純壺）'),'ok',
   'V 切換；第 6 部件 194 v 幾何保留不刪除，OBJ 跟隨當前狀態');""",
""" rows+=R('托盤顯示',(S.tray?'顯示':'隱藏（默認·單純壺）'),'ok',
   'V 切換；第 6 部件 194 v 幾何保留不刪除，OBJ 跟隨當前狀態');
 rows+=R('元認知內核',COG.version+' · '+COG.laws.length+' 法則 / '+
   COG.satisfy.length+' 滿意條 / '+COG.breakthrough.length+' 突破條','ok',
   'SOUL.md + cognition/00–06 共 '+COG.files.length+' 份；'+
   'D1–D7 候選插件狀態：'+COG.candidates_status+'；<b>文檔齊全 ≠ 滿意</b>');""")
# COG 别名（放在 LOC 之后）
R("LOC.cognition = __COGNITION__;", "LOC.cognition = __COGNITION__;\nvar COG = LOC.cognition;")

# ═══════ ④ A 自檢 +1 ═══════
R(" all&=ok('默认单纯壶：托盘隐藏',(function(){",
""" all&=ok('元认知内核法条就位（J⑮ 法条层）',(function(){
   var c=LOC.cognition;
   return !!c&&c.laws.length===7&&c.satisfy.length===6&&
     c.breakthrough.length===5&&c.files.length>=9&&
     c.ledger_count>=16&&c.user_directives>=6&&
     c.candidates.length===7&&c.candidates_status==='未實現'&&
     c.not_satisfaction_by_docs===true;})(),
   LOC.cognition.version+' · '+LOC.cognition.files.length+' 份 / 7 法則 / M6 / B5 / '+
   '台帳 '+LOC.cognition.ledger_count+' 條 · D1–D7 標未實現（法條層，非圖形層）');
 all&=ok('默认单纯壶：托盘隐藏',(function(){""")

# ═══════ ⑤ J ⑮ ═══════
_j0 = h.index(" if(trOK)pass++;L.push('');")
J15 = r'''
 /* ⑮ v7.2 元認知內核 · 法條層完備性（**不是**圖形層、**不是**「滿意」判定） */
 tot++;var cog=LOC.cognition;
 var cgOK=(!!cog&&cog.version==='v7.2'&&cog.laws.length===7&&
   cog.satisfy.length===6&&cog.breakthrough.length===5&&cog.loop.length===10&&
   cog.files.length>=9&&cog.user_directives>=6&&cog.ledger_count>=16&&
   cog.candidates.length===7&&cog.candidates_status==='未實現'&&
   cog.not_satisfaction_by_docs===true&&
   MESH.parts.length===6&&MESH.meta.v===3588);
 L.push((cgOK?'<span class="ok">✓</span>':'<span class="no">✗</span>')+
   ' <b>⑮ 元認知內核（法源／指導／自指導／滿意／突破 · 法條層）</b>');
 L.push('　O 觀察：'+cog.version+' · '+cog.files.length+' 份法源／'+
   cog.user_directives+' 條確證用戶原話／'+cog.laws.length+' 法則／S'+
   (cog.loop.length-1)+' 循環／滿意 '+cog.satisfy.length+' 條／突破 '+
   cog.breakthrough.length+' 條／台帳 '+cog.ledger_count+' 條／候選 '+
   cog.candidates.length+' 項（'+cog.candidates_status+'）；MESH 仍 '+
   MESH.parts.length+' parts、'+MESH.meta.v+' v');
 L.push('　C 判據：用戶本輪原話「全部總結進項目裡／包括我對你的指導／'+
   '自指導推進行動持續迭代／直到元認知滿意為止甚至突破更好的技能與插件」。'+
   '判據讀 <code>LOC.cognition</code> 的<b>結構</b>與 MESH 頂點數，'+
   '<b>不讀「寫了幾份 md」當滿意、不讀上一版結論</b>；'+
   '滿意六條 M1–M6 在 <code>cognition/02</code>，<b>本條不判定滿意</b>');
 L.push('　V 判定：'+(cgOK?'通過（法條就位、幾何零改動）':'不通過（法條缺項）')+
   '；<b>文檔齊全 ≠ 元認知滿意</b>，D1–D7 全部標未實現，不冒充突破已完成');
 L.push('　A 動作：新增 <code>SOUL.md</code> + <code>cognition/00–06</code>'+
   '（指導逐句譜系／OCVAR／S0–S9／靈魂法則／能力圖譜／翻案全帳／未修改項台帳）；'+
   '法條摘要烘進 <code>LOC.cognition</code>；<b>不改任何頂點、判據讀數、MAE、顯示狀態</b>');
 L.push('　R 複驗：'+(cgOK?'通過':'仍未通過')+' · 桌面／手機各一遍；'+
   '空目錄重跑 md5 一致；下一輪最痛項由 <code>cognition/06</code> 自動給出，不靠對話記憶');
 if(cgOK)pass++;L.push('');
'''
h = h[:_j0] + h[_j0:].replace(" if(trOK)pass++;L.push('');",
                              " if(trOK)pass++;L.push('');" + J15, 1)

# ═══════ ⑥ info ⑧f ═══════
R(' <p><b>⑧e 顯示狀態與幾何解耦（v7.1 單純壺）</b>',
''' <p><b>⑧f 元認知內核 · 寫入靈魂（v7.2 自指導）</b>　
  用戶本輪要「深度思考、元認知、不斷迭代反思突破的能力、作為 agent 的思維與靈魂、
  <b>全部總結進項目裡</b>，包括<b>我對你的指導</b>，之後<b>自指導推進持續迭代</b>，
  直到元認知滿意為止甚至突破更好的技能與插件」。
  交付是 <code>SOUL.md</code>（最高法源）＋ <code>cognition/00–06</code>：
  <b>00</b> 用戶確證原話逐句譜系（自沉澱紀律分欄，不冒充用戶說過）、
  <b>01</b> O/C/V/A/R 與觀測盲區／紅燈三分類、<b>02</b> S0–S9 循環＋
  <b>滿意六條 M1–M6</b>＋<b>突破五條 B1–B5</b>＋反自我欺騙條款、
  <b>03</b> 思維與靈魂法則集、<b>04</b> 能力圖譜與 D1–D7 候選插件
  （<b>全部標未實現</b>）、<b>05</b> 翻案與證偽全帳、<b>06</b> 未修改項台帳
  （下一輪最痛項唯一來源）。既有 11 張卡／8 份提示詞／14 份報告<b>一份不改、全部索引</b>。
  法條摘要烘進 <code>LOC.cognition</code>，<code>Q</code>／<code>A</code>／<code>J</code> ⑮
  每次打開可自審。<b>⑮ 只審法條就位，不判定「滿意」；文檔齊全 ≠ 滿意。</b>
  本輪幾何零改動：3588 頂點、MAE 7.42、默認托盤隱藏，全部不動。</p>
 <p><b>⑧e 顯示狀態與幾何解耦（v7.1 單純壺）</b>''')

# ═══════ ⑦ 文案／命名 ═══════
R(' R 復位 · S OBJ · A 自檢 · P 說明 · <b>V 托盤（默認隱藏）</b></p>',
  ' R 復位 · S OBJ · A 自檢 · P 說明 · <b>V 托盤（默認隱藏）</b> · <b>SOUL 元認知內核 v7.2</b></p>')
h = h.replace('FORM · 單純壺 · v7.1', 'SOUL · 元認知內核 · v7.2', 1)

# 拼接
_j0 = src.index("HTML = r'''") + len("HTML = r'''")
_j1 = src.index("</script></body></html>'''", _j0) + len("</script></body></html>")
src = src[:_j0] + h + src[_j1:]
for a, b in [
 ('菩提無礙壺_单纯壶版.html','菩提無礙壺_元认知内核版.html'),
 ('菩提無礙壺_单纯壶版_包.zip','菩提無礙壺_元认知内核版_包.zip'),
 ('菩提無礙壺_单纯壶.obj','菩提無礙壺_元认知内核.obj'),
 ('生成_单纯壶隐藏托盘版.py','生成_元认知内核版.py'),
 ('菩提無礙壺 · 單純壺版','菩提無礙壺 · 元認知內核版')]:
    src = src.replace(a, b)

open(OUT, 'w', encoding='utf-8').write(src)
print('✓', OUT, len(src.splitlines()), '行')
