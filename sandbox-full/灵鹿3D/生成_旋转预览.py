# -*- coding: utf-8 -*-
"""把「可旋轉的圖」直接產成可看的媒介

用戶第 13 句：「讓我看到你設計的可旋轉的圖，而且文字擋到了內容」。
HTML 本身可拖曳／自轉，但對話裡也要看得見 → 逐幀設 S.yaw 截圖合成 GIF。

幀：24 幀 / 360°，yaw_k = 2πk/24，關掉自轉以免疊加；
淨屏態（hud/bar/plate/面板全收），只留右下 30px 的 UI 恢復點。
另出桌面／手機淨屏靜態 PNG 各一張。
"""
import os, math
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
U = 'file://' + os.path.join(HERE, '小鹿三视_数学对齐版.html')
FR = os.path.join(HERE, '_frames')
os.makedirs(FR, exist_ok=True)
N = 24
errs = []

with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, executable_path='/usr/local/bin/chromium',
        args=['--no-sandbox','--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader'])
    p = b.new_page(viewport={'width':1000,'height':760}, device_scale_factor=1)
    p.on('pageerror', lambda e: errs.append(str(e)[:180]))
    p.on('console', lambda m: errs.append(m.text[:180]) if m.type=='error' else None)
    p.goto(U, wait_until='load', timeout=120000)
    p.wait_for_timeout(2200)
    # 淨屏＋關自轉，逐幀設 yaw
    p.evaluate("S.clean=true;S.spin=false;setClean(true);")
    p.wait_for_timeout(300)
    for k in range(N):
        p.evaluate('S.yaw=%f;' % (2*math.pi*k/N))
        p.wait_for_timeout(90)
        p.screenshot(path=os.path.join(FR, 'f%02d.png' % k))
    p.screenshot(path=os.path.join(HERE, 'e20_净屏默认.png'))
    print('桌面逐幀完成', N, '幀')
    p.close()

    m = b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True,
                   device_scale_factor=1)
    m.on('pageerror', lambda e: errs.append(str(e)[:180]))
    m.goto(U, wait_until='load', timeout=120000)
    m.wait_for_timeout(2200)
    m.screenshot(path=os.path.join(HERE, 'e21_手机净屏.png'))
    print('手機淨屏完成')
    m.close(); b.close()

# 合成 GIF（縮到 620 寬、256 色、90ms/幀、無限循環）
imgs = []
for k in range(N):
    im = Image.open(os.path.join(FR,'f%02d.png'%k)).convert('RGB')
    im = im.resize((620, 471), Image.LANCZOS)
    imgs.append(im.quantize(colors=192, method=Image.MEDIANCUT))
gif = os.path.join(HERE, 'e22_小鹿可旋转360度.gif')
imgs[0].save(gif, save_all=True, append_images=imgs[1:], duration=90, loop=0,
             optimize=True, disposal=2)
print('✓', gif, round(os.path.getsize(gif)/1024/1024,2), 'MB')

# 九宮格關鍵幀板（靜態也能看出在轉）
from PIL import ImageDraw, ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
fs=ImageFont.truetype(F,14)
board=Image.new('RGB',(3*310,3*240),(246,242,232))
for i,k in enumerate([0,3,6,9,12,15,18,21,23]):
    im=Image.open(os.path.join(FR,'f%02d.png'%k)).convert('RGB').resize((310,236),Image.LANCZOS)
    x=(i%3)*310;y=(i//3)*240
    board.paste(im,(x,y));ImageDraw.Draw(board).text((x+6,y+4),'%d°'%(k*15),fill=(28,40,52),font=fs)
board.save(os.path.join(HERE,'e23_旋转九宫格.jpg'),'JPEG',quality=88,optimize=True)
print('✓ e23 九宮格')
print('报错', errs[:5] if errs else '零报错')
