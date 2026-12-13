# -*- coding: utf-8 -*-
import base64, hashlib, os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '生成_般若自在烧壶_TEA02.py')
s = open(p, encoding='utf-8').read()
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'TEA02细节')
raw = open(os.path.join(D, 'DETAIL.png'), 'rb').read()
md5 = hashlib.md5(raw).hexdigest()[:12]
B64 = base64.b64encode(raw).decode()
print('DETAIL', len(raw), 'md5', md5, 'b64', len(B64))

def rp(a, b):
    global s
    assert a in s, 'MISS ' + repr(a[:120])
    s = s.replace(a, b, 1)

rp("'detailMd5':None,'nonUniformPhase':True},", "'detailMd5':'" + md5 + "','nonUniformPhase':True},")
rp("#toast{position:absolute;left:50%;top:18px;transform:translateX(-50%);z-index:12;", """#refp{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);z-index:14;
 max-width:92vw;max-height:88vh;overflow:auto;background:#fffdf7;border:1px solid #c9c2b2;
 border-radius:8px;padding:8px;display:none;box-shadow:0 8px 40px rgba(20,30,45,.35)}
#refp img{width:min(86vw,900px);display:block}
body.clean #refp{display:none!important}
#toast{position:absolute;left:50%;top:18px;transform:translateX(-50%);z-index:12;""")
rp('<button id="restore" title="顯示操作列（或按 N）">UI</button><div id="toast"></div>',
   '<button id="restore" title="顯示操作列（或按 N）">UI</button><div id="toast"></div>\n'
   '<div id="refp" onclick="this.style.display=\'none\'"><img src="data:image/png;base64,__DETAIL__" alt="TEA-02 細節圖"></div>')
rp(" ['J','自審'],['Q','讀數'],['R','形制'],['I','說明'],['S','OBJ']];",
   " ['J','自審'],['Q','讀數'],['R','形制'],['I','說明'],['S','OBJ'],['P','細節圖']];")
rp(" if(k==='n'){setClean(!S.clean);return;}",
   " if(k==='p'){var e=document.getElementById('refp');e.style.display=e.style.display==='block'?'none':'block';return;}\n"
   " if(k==='n'){setClean(!S.clean);return;}")
anchor = " ok('Q5 恆紅 · 不自證「最佳／完成」',GEO.selfCertified===false,"
ins = """ ok('【TEA-02④】細節圖內嵌可對照（P）· 零外鏈',
    document.getElementById('refp').innerHTML.indexOf('data:image/png;base64,')>=0&&
    GEO.tea02.detailMd5.length===12&&
    !/(src|href)\\s*=\\s*["']https?:/i.test(document.documentElement.outerHTML),
    '原稿 1504×1552 · md5 '+GEO.tea02.detailMd5+' · P 開關 / 淨屏自動收起');
"""
assert anchor in s
s = s.replace(anchor, ins + anchor, 1)
old = "h = (HTML.replace('__GEO__'"
new = "h = (HTML.replace('__DETAIL__', '" + B64 + "')\n         .replace('__GEO__'"
rp(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('✓ 生成器', round(len(s.encode()) / 1048576, 2), 'MB')
