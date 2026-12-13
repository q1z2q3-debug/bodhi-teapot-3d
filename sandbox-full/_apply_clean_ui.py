# -*- coding: utf-8 -*-
"""v5.1：默认净屏，前景文字全部收起；N / P / L / Q / U / M 可唤回。
同时把补丁写进 _build_v5.py，保证重跑派生链不回退。
"""
import os

GEN = '生成_稿1直锥流定稿版.py'
DRV = '_build_v5.py'

def patch(src):
    # 幂等
    if 'body.clean #hd' in src:
        return src, 0
    n = 0
    def rp(o, x, c=1):
        nonlocal src, n
        assert o in src, 'MISS: ' + o[:120]
        src = src.replace(o, x, c); n += 1

    # ① CSS：净屏隐藏所有前景文字层（!important 压过 draw() 的 inline display）
    rp('#info.hide{display:none}\n',
       '#info.hide{display:none}\n'
       'body.clean #hd,body.clean #badge,body.clean #plate,body.clean #info,body.clean #ratio,\n'
       'body.clean #ruler,body.clean #scale,body.clean #mark{display:none!important}\n')

    # ② body 初始即净屏，避免首帧闪一下文字
    rp('</style></head><body>', '</style></head><body class="clean">')

    # ③ 说明面板初始 hide
    rp('<div id="info">', '<div id="info" class="hide">')

    # ④ 状态：默认收起说明/版式/标注，clean=true；新增 setClean / reveal
    rp(" ink:true,plate:true,mark:true,coax:false,ruler:false,ratio:false,g1:true,\n"
       " view:0,views:['自由','正视','侧视','俯视'],panel:true,labels:[]};",
       " ink:true,plate:false,mark:false,coax:false,ruler:false,ratio:false,g1:true,\n"
       " view:0,views:['自由','正视','侧视','俯视'],panel:false,clean:true,labels:[]};\n"
       "function setClean(v){S.clean=v;document.body.classList.toggle('clean',v);}\n"
       "function reveal(){if(S.clean)setClean(false);}")

    # ⑤ 说明里补「净屏」条目与 N 键
    rp(' <table id="ptable"></table>\n',
       ' <table id="ptable"></table>\n'
       ' <p><b>淨屏（默認開）</b>　前景文字（題頭／徽標／說明／版式／經文／比例表／標尺／側視標註）'
       ' default 全部收起，只留 3D 與底部工具條；按 <code>N</code> 或點「N 淨屏」可來回切換。'
       ' 按 P／L／Q／U／M 會自動退出淨屏，把對應面板喚回。</p>\n')
    rp(' <p><b>鍵位</b>：拖拽 · 滾輪 · <b>B 稿1/弧版</b> · C 共線 · U 標尺 · Q 比例表 · T 三視 · W 三態 ·',
       ' <p><b>鍵位</b>：拖拽 · 滾輪 · <b>N 淨屏</b> · <b>B 稿1/弧版</b> · C 共線 · U 標尺 · Q 比例表 · T 三視 · W 三態 ·')

    # ⑥ 按钮：唤回类操作先退出净屏；末尾加 N；点击后同步按钮态
    rp("['S OBJ',exportOBJ],['A 自检',audit],['P 说明',function(){S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}],",
       "['S OBJ',exportOBJ],['A 自检',audit],['P 说明',function(){reveal();S.panel=!S.panel;document.getElementById('info').classList.toggle('hide',!S.panel);}],")
    rp("['L 版式',function(){S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}],",
       "['L 版式',function(){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}],")
    rp("['M 侧视标注',function(){S.mark=!S.mark;}],",
       "['M 侧视标注',function(){reveal();S.mark=!S.mark;}],")
    rp("['U 标尺',function(){S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}],",
       "['U 标尺',function(){reveal();S.ruler=!S.ruler;if(S.ruler){S.day=false;document.body.classList.add('light');}drawRuler();}],")
    rp("['Q 比例表',function(){S.ratio=!S.ratio;refillRatio();}],",
       "['Q 比例表',function(){reveal();S.ratio=!S.ratio;refillRatio();}],")
    rp(" ['B 稿1/弧版',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}]\n];",
       " ['B 稿1/弧版',function(){S.g1=!S.g1;CUR=pick();BUF=build(CUR);PARTC=BUF.C;refillRatio();}],\n"
       " ['N 净屏',function(){setClean(!S.clean);}]\n];")
    rp(' e.onclick=b[1];bar.appendChild(e);});',
       ' e.onclick=function(){b[1]();syncBar();};bar.appendChild(e);});')
    rp('(i===18&&S.ratio)||(i===19&&S.g1);',
       '(i===18&&S.ratio)||(i===19&&S.g1)||(i===20&&S.clean);')

    # ⑦ 键盘：同样唤回 + N
    rp("else if(k==='l'){S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}",
       "else if(k==='l'){reveal();S.plate=!S.plate;if(S.plate){S.day=false;document.body.classList.add('light');}}")
    rp(" else if(k==='m'){S.mark=!S.mark;}", " else if(k==='m'){reveal();S.mark=!S.mark;}")
    rp(" else if(k==='u'){S.ruler=!S.ruler;", " else if(k==='u'){reveal();S.ruler=!S.ruler;")
    rp(" else if(k==='q'){S.ratio=!S.ratio;refillRatio();}", " else if(k==='q'){reveal();S.ratio=!S.ratio;refillRatio();}")
    rp(" else if(k==='p'){S.panel=!S.panel;", " else if(k==='p'){reveal();S.panel=!S.panel;")
    rp(" else return;syncBar();});", " else if(k==='n'){setClean(!S.clean);}\n else return;syncBar();});")

    # ⑧ 初始化：状态与 body class 对齐
    rp('window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;\nCUR=pick();',
       'window.__MESH__=MESH;window.__S__=S;window.__GL__=gl;\nsetClean(S.clean);\nCUR=pick();')

    # ⑨ 自检：两条净屏硬断言（不永久改状态，切两次还原）
    rp(" toast('自检 '+(all?'全部通过':'有失败')+",
       """ all&=ok('默认净屏 · 前景文字收起',document.body.classList.contains('clean')&&
   getComputedStyle(document.getElementById('hd')).display==='none'&&
   getComputedStyle(document.getElementById('plate')).display==='none'&&
   getComputedStyle(document.getElementById('info')).display==='none'&&
   getComputedStyle(document.getElementById('ratio')).display==='none',
   '题头/徽标/版式/经文/说明/比例表全收起');
 var _c0=S.clean;setClean(!_c0);
 var _vis=getComputedStyle(document.getElementById('hd')).display!=='none'&&
   getComputedStyle(document.getElementById('badge')).display!=='none';
 setClean(_c0);
 all&=ok('N 净屏可来回切换',_vis&&S.clean===_c0,'恢复时题头与徽标可见');
 toast('自检 '+(all?'全部通过':'有失败')+""")
    return src, n

# ── 1) 直接补丁当前生成器 ──
t = open(GEN, encoding='utf-8').read()
t2, n = patch(t)
open(GEN, 'w', encoding='utf-8').write(t2)
print('✓ 生成器已补丁', n, '处')

# ── 2) 把同一补丁逻辑挂进派生脚本末尾，重跑不回退 ──
d = open(DRV, encoding='utf-8').read()
marker = "open('生成_稿1直锥流定稿版.py', 'w', encoding='utf-8').write(src)"
if '_apply_clean_ui' not in d:
    assert marker in d
    hook = """

# ── v5.1 净屏补丁：派生完成后对生成器二次写入（幂等） ──
import subprocess as _sp, sys as _sys
_sp.run([_sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '_apply_clean_ui.py')],
        cwd=os.path.dirname(os.path.abspath(__file__)), check=True)
"""
    d = d.replace(marker, marker + hook, 1)
    open(DRV, 'w', encoding='utf-8').write(d)
    print('✓ 派生脚本已挂接净屏补丁')
else:
    print('· 派生脚本已有挂接，跳过')
