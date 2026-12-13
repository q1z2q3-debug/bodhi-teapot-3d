# -*- coding: utf-8 -*-
"""v5.2：窄屏（竖屏手机）自动拉远相机，默认净屏后整器完整入画。"""
GEN = '生成_稿1直锥流定稿版.py'
t = open(GEN, encoding='utf-8').read()
if 'var D0=' not in t:
    n = 0
    def rp(o, x, c=1):
        global t, n
        assert o in t, 'MISS: ' + o[:120]
        t = t.replace(o, x, c); n += 1

    # ① 初始距离按屏幕长宽比选：竖屏 8.6，横屏 5.4
    rp('var S={yaw:0.18,pitch:-0.12,dist:5.4,mode:0,tri:false,topo:true,day:true,light:true,',
       'var _asp0=(innerWidth||1440)/(innerHeight||900);\n'
       'var D0=_asp0<0.70?8.6:5.4;\n'
       'var S={yaw:0.18,pitch:-0.12,dist:D0,mode:0,tri:false,topo:true,day:true,light:true,')
    # ② 复位也回到该基准
    rp('S.dist=5.4', 'S.dist=D0', 2)
    # ③ 正交单视（非三视）也按 viewport 宽高比取景
    rp(' var V=view(yaw,pitch,S.tri?5.2:(S.view===0?S.dist:5.2));',
       ' var _a=w/h||1,_fd=(_a<0.70?8.6:5.2);\n'
       ' var V=view(yaw,pitch,S.tri?5.2:(S.view===0?S.dist:_fd));')
    # ④ 自检硬断言
    rp(" toast('自检 '+(all?'全部通过':'有失败')+",
       """ all&=ok('窄屏自动取景',typeof D0!=='undefined'&&
   ((innerWidth/innerHeight)>=0.70?D0===5.4:D0===8.6),
   '竖屏 dist=8.6 / 横屏 dist=5.4');
 toast('自检 '+(all?'全部通过':'有失败')+""")
    open(GEN, 'w', encoding='utf-8').write(t)
    print('✓ 窄屏取景补丁', n, '处')
else:
    print('· 窄屏取景已存在，跳过')
