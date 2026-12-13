# -*- coding: utf-8 -*-
"""v8.2b：R2 驗收抓出的實質缺陷修復（不是新提案，是回路核驗帶出來的）

抓到：metaAudit 的 step() 簽名是 6 參 (name,o,c,good,act,rev)，
但 7 處呼叫全傳 5 參 (name,{o,c},good,act,rev) →
  o 印成 [object Object]、c 印成 true、good 拿到 act 字串（永遠 truthy）
  ⇒ **J 7/7 是假全綠**。這正是認知譜系裡「全綠自檢仍可能空轉」的第三種失效。

同時修：
  ① togglePanel 改互斥（第四個入口 R 才不會被 J 面板蓋住）
  ② 第 ②／⑦ 步文案漂移（A 12→17 條、Chamfer 32.1%→總降 20.1%、10 維→10 維自由）
  ③ bj 按鈕統一走 togglePanel
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, '生成_小鹿三视_数学对齐版.py')
s = open(SRC, encoding='utf-8').read()
assert 'v8.2b 已修' not in s, '已套用過'

def rep(a, b, cnt=1):
    global s
    assert a in s, 'MISS :: ' + a[:160]
    s = s.replace(a, b, cnt)

# ① step 簽名對齊（5 參呼叫 + oc 物件）
rep(""" function step(name,o,c,good,act,rev){tot++;
  L.push((good?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>'+name+'</b>');
  L.push('　O 觀察：'+o);L.push('　C 判據：'+c);""",
""" function step(name,oc,good,act,rev){tot++;   /* v8.2b 已修：原本 6 參簽名與 5 參呼叫錯位，good 永遠拿到 act 字串 */
  var o=(oc&&oc.o)||'',c=(oc&&oc.c)||'';
  L.push((good?'<span class="ok">✓</span>':'<span class="no">✗</span>')+' <b>'+name+'</b>');
  L.push('　O 觀察：'+o);L.push('　C 判據：'+c);""")

# ② 面板互斥
rep("""function togglePanel(k,id){
 S[k]=!S[k];
 ['q','info','meta','loop'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display=S[q]?'block':'none';});
 if(S.q)drawQ();if(S.info)drawInfo();if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();}""",
"""function togglePanel(k,id){
 var was=S[k],MAP={q:'qtab',info:'info',meta:'meta',loop:'looptab'};
 ['q','info','meta','loop'].forEach(function(q){S[q]=false;
  document.getElementById(MAP[q]).style.display='none';});
 S[k]=!was;                                   /* v8.2b 已修：四入口互斥，R 表不被 J 面板蓋住 */
 document.getElementById(MAP[k]).style.display=S[k]?'block':'none';
 if(S.q)drawQ();if(S.info)drawInfo();if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();}""")

rep("""document.getElementById('bj').onclick=function(){S.meta=!S.meta;
 ['q','info','meta','loop'].forEach(function(q){
  document.getElementById({q:'qtab',info:'info',meta:'meta',loop:'looptab'}[q]).style.display=S[q]?'block':'none';});
 if(S.meta)metaAudit();if(S.loop)drawLoop();syncBar();};""",
"""document.getElementById('bj').onclick=function(){togglePanel('meta','meta');};""")

# ③ 文案漂移
rep("'`shapeCoverage()` 逐條查部件頂點；`A` 12 條全從 MESH 實算'",
    "'`shapeCoverage()` 逐條查部件頂點；`A` 17 條全從 MESH 實算'")
rep("'④ 差距用 Chamfer 距離量化並做 10 維參數優化 —— '",
    "'④ 差距用 Chamfer 距離量化並做 14 維參數（10 維自由、頭凍結）優化 —— '")
rep(" +'變成網格位移場，Chamfer 再降 32.1%。'",
    " +'變成網格位移場，與仿射優化合計 Chamfer 總降 20.1%（撤回兩處指標作弊後的真實值）。'")

open(SRC, 'w', encoding='utf-8').write(s)
print('✓ v8.2b：J 自審參數對齊／四入口互斥／文案校正')
