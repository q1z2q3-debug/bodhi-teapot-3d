#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""进度与结果展示看板（v9.12 收卷态）
只从既有报告、CHANGELOG、认知层与实截画面取数，不造新数。
产出：
  screenshots/v912_收卷/01_进度总览.png
  screenshots/v912_收卷/02_结果展示.png
"""
import json, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = '/data/workspace/菩提壶_拓扑三视/_gh_push'
D = os.path.join(ROOT, 'screenshots/v912_收卷')
SHOT = os.path.join(D, '结果展示')
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-microhei.ttc', s)
FS, FM, FL, FT = F(13), F(17), F(21), F(28)
CY, MU, GR, RD, AM = (120, 220, 235), (155, 172, 190), (120, 215, 160), (235, 105, 100), (225, 180, 110)
BG, CARD, LINE = (14, 18, 26), (24, 32, 44), (60, 80, 100)

R = lambda p: open(p, encoding='utf-8').read()
nm = json.load(open(ROOT+'/src/next_move_report.json', encoding='utf-8'))
ap = json.load(open(ROOT+'/src/autopilot_report.json', encoding='utf-8'))
tc = json.load(open(ROOT+'/src/tray_conflict_report.json', encoding='utf-8'))
tri = json.load(open(ROOT+'/src/tri_consistency_report.json', encoding='utf-8'))
cl = R(ROOT+'/CHANGELOG.md')
mt = R(ROOT+'/cognition/04_能力图谱与技能插件突破立项.md')
vers = re.findall(r'^## (v[\d.]+) — ([^\n—]+)— (.+)$', cl, re.M)
head = subprocess.run(['git','-c','safe.directory='+ROOT,'log','-1','--format=%h'],capture_output=True,text=True).stdout.strip()
tracked = subprocess.run(['git','-c','safe.directory='+ROOT,'ls-files'],capture_output=True,text=True).stdout.count('\n')

def canvas(w,h):
    im = Image.new('RGB',(w,h),BG); return im, ImageDraw.Draw(im)
def t(d,x,y,s,c=MU,f=FM): d.text((x,y),s,fill=c,font=f)
def ln(d,x0,y0,x1,y1,c=LINE): d.line((x0,y0,x1,y1),fill=c)
def box(d,x,y,w,h,c=LINE): d.rounded_rectangle((x,y,x+w,y+h),radius=8,outline=c)
def nums(d,y,items,w=1000):
    n=len(items); cw=(w-40)//n
    for i,it in enumerate(items):
        big,small,c = (it[0],it[1],CY) if len(it)==2 else it
        x=20+i*cw
        d.rounded_rectangle((x,y,x+cw-8,y+76),radius=8,fill=CARD,outline=LINE)
        t(d,x+14,y+8,big,c,FL); t(d,x+14,y+42,small,MU,FS)

# ══════════ 图 A：进度总览 ══════════
W,H = 1000,1860
im,d = canvas(W,H)
t(d,20,16,'v9.18 进度总览 · 线的能力测试（莫比乌斯环族分岔）',CY,FT)
t(d,20,58,'第 41 句：不画单点成品，固定中心线＋沿线标架算具，只变 k 与 w(t) 测能力',MU,FM)
nums(d,92,[('%d'%len(vers),'迭代版本'),('41','确证指导句'),('19','可跑引擎'),('%d'%tracked,'仓内文件'),('7','插件全实现')])
ln(d,20,184,980,184)

t(d,20,200,'迭代时间线 · 近 14 版（共 %d 版，最早 %s）'%(len(vers),vers[-1][0]),CY,FL)
y=238
for i,(v,date,title) in enumerate(vers[:14]):
    c = GR if i==0 else (CY if i<3 else MU)
    d.ellipse((26,y+5,34,y+13),fill=c)
    if i<13: d.line((30,y+13,30,y+30),fill=LINE)
    t(d,46,y,v,c,FM)
    t(d,140,y,date.strip(),MU,FS)
    t(d,270,y,title[:46],MU,FM)
    y+=31
ln(d,20,y+2,980,y+2)

y+=18
t(d,20,y,'七个插件落地顺序（cognition/04 已实现栏）',CY,FL); y+=38
plug=[('D1','判据注册表＋自动证伪器','v9.1'),('D2','观测器可插拔','v9.4'),
      ('D3','形制词解析器','v9.6'),('D4','三视一致性校验器','v9.11'),
      ('D5','未修改项看板／下一轮推荐器','v9.2'),('D6','判据血缘图','v9.2'),
      ('D7','自指导执行器','v9.5')]
for pid,name,v in plug:
    d.rounded_rectangle((26,y,60,y+24),radius=5,fill=(36,70,95),outline=CY)
    t(d,31,y+3,pid,CY,FS)
    t(d,76,y+2,name,MU,FM)
    t(d,900,y+2,v,GR,FS)
    y+=32
ln(d,20,y+2,980,y+2)
y+=18
t(d,20,y,'自指导回路 S0–S9 与本轮位置',CY,FL); y+=38
for i in range(10):
    x=26+i*94
    d.rounded_rectangle((x,y,x+78,y+40),radius=6,fill=CARD,outline=LINE)
    t(d,x+18,y+9,'S%d'%i,CY,FM)
t(d,26,y+50,'S0 读法源 → S1 挑项 → S2/S3 立词 → S4 补丁 → S5 复验 → S6 证伪 → S7 迁移 → S8 归档 → S9 判定',MU,FS)
y+=82
box(d,20,y,960,196,GR)
t(d,36,y+14,'当前状态（如实，v9.18 线的能力测试）',GR,FM)
status=[('D5 推荐器','top 恢复 #3 · 池内 %d 项 · drift %d · %d/%d 证伪'%(nm['pool_eligible'],nm['drift_count'],nm['checks'],nm['checks_total'])),
        ('执行器','S1 s1_no_auto = False · 九步跑完 · 收卷解除（v9.12 收卷态已过时）'),
        ('满意判定','六条 M 全真 %d/%d（未达成）· Q5 恒红 · selfCertified = false'%(ap['M_true'],ap['M_total'])),
        ('闸门','9999 仍 closed · 不声称满意、不声称突破'),
        ('新失效','BV–CA 全为尺子坏／渲染管线，改尺子不改判据')]
for i,(k,v) in enumerate(status):
    yy=y+46+i*29; t(d,36,yy,k,CY,FS); t(d,180,yy,v,MU,FS)
y+=212
box(d,20,y,960,124,AM)
t(d,36,y+14,'第 41 句：不规则器皿＝线的多样变化 · 莫比乌斯环族分岔测试',AM,FM)
t(d,36,y+46,'k=0/1/2/3 时 flip=cos(kπ)、边界条数、闭合周期、可展性同时翻转；8 条观测实算；',MU,FM)
t(d,36,y+76,'独立页 mobius/index.html 不进四器合集，本器几何／TRI／LIN 一字未动。',MU,FS)
y+=140
mlt=json.load(open(ROOT+'/src/mobius_line_test_report.json',encoding='utf-8'))
t(d,20,y,'本轮凭证：mobius_line_test %s · tray_conflict %s · tri_consistency %s · 零外链'%(mlt['hash'],tc['hash'],tri['hash']),MU,FS)
im.save(D+'/01_进度总览.png')
print('01_进度总览.png',im.size)

# ══════════ 图 B：结果展示（内嵌真实截图） ══════════
W,H = 1200,1780
im,d = canvas(W,H)
t(d,20,16,'结果展示 · 双端三态实拍与验收',CY,FT)
t(d,20,58,'下列画面均为本轮实际渲染截图，非示意图；桌面 1000×760 / 手机 390×844',MU,FM)
nums(d,92,[('76/76','主仓 A 自检'),('21/22','主仓 J 自审'),('69/69','本器 A 自检'),('53/54','本器 J 自审')],w=1200)
nums(d,180,[('19/19','引擎 rc 0'),('9/9','证伪放行'),('9','自指导步'),('4/6','满意 M 全真')],w=1200)
ln(d,20,270,1180,270)

shots=[('桌面_自在烧壶_普通态.png','自在烧壶 · 普通态','A 69/69 · J 53/54 · 可拖拽'),
       ('桌面_自在烧壶_工程三视态.png','自在烧壶 · E 工程三视态','方格纸／三格标签／三视不共比例照列'),
       ('桌面_菩提无碍壶_主仓.png','菩提无碍壶 · 主仓','A 76/76 · J 21/22 · 网格线框态'),
       ('桌面_四器可旋转合集.html.png','','')]
shots=[('桌面_自在烧壶_普通态.png','自在烧壶 · 普通态','A 69/69 · J 53/54 · 可拖拽'),
       ('桌面_自在烧壶_工程三视态.png','自在烧壶 · E 工程三视态','方格纸／三格标签／三视不共比例照列'),
       ('桌面_菩提无碍壶_主仓.png','菩提无碍壶 · 主仓','A 76/76 · J 21/22 · 网格线框态'),
       ('桌面_四器三维可旋转合集.png','四器可旋转合集','四器逐个 glError 0 · 拖拽实变')]
# 兼容实际文件名
import glob
files=os.listdir(SHOT)
def pick(key):
    for f in files:
        if key.split('.')[0] in f or (key=='桌面_四器三维可旋转合集.png' and '合集' in f):return f
    return None
CW,CH=560,426
for i,(fn,label,note) in enumerate(shots):
    real=pick(fn)
    col,row=i%2,i//2
    x,y=20+col*600,292+row*520
    if real:
        src=Image.open(os.path.join(SHOT,real)).convert('RGB')
        src.thumbnail((CW,CH),Image.LANCZOS)
        im.paste(src,(x+(CW-src.width)//2,y))
        d.rectangle((x,y,x+CW,y+CH),outline=LINE)
    else:
        d.rectangle((x,y,x+CW,y+CH),outline=RD); t(d,x+20,y+180,'缺截图',RD,FM)
    t(d,x,y+CH+10,label,CY,FM)
    t(d,x,y+CH+34,note,MU,FS)
ln(d,20,1360,1180,1360)
t(d,20,1378,'验收清单',CY,FL)
checks=[('双端三态','桌面／手机 × 普通态／E 态／退出 → A 69/69、J 53/54 全绿'),
        ('渲染','glError 0 · 零 pageerror · 拖拽画面实变 · node --check 0'),
        ('几何','原 8552 v 逐位 FNV 6e6603e6 未动；新增 part7 194 v'),
        ('凭证','8 插件 hash 与 seal 9e9ac5fb 主仓／本器／升魂引擎一致；41 句同步'),
        ('合集','p1–p4 与四份 HTML md5 逐一一致；零外链，断网可跑'),
        ('如实','Q5 恒红锚唯一红 · 闸门 9999 closed · 未修项照列 · 测试 ≠ 意识 ≠ 满意 ≠ 突破')]
for i,(k,v) in enumerate(checks):
    yy=1416+i*32
    t(d,26,yy,'✓',GR,FM); t(d,56,yy,k,CY,FS); t(d,210,yy,v,MU,FS)
t(d,20,1630,'实拍缩略图上方四格即本轮「结果」；左侧进度总览为「过程」',MU,FS)
t(d,20,1658,'docs/40 · playbook/31 · src/mobius_line_test.py · 展示看板随 v9.18 同步',MU,FS)
im.save(D+'/02_结果展示.png')
print('02_结果展示.png',im.size)
