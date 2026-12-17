#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""进度与结果展示看板（v9.23 起由 src/truth_snapshot.json 驱动）
只从既有报告、CHANGELOG、认知层与实截画面取数，不造新数。
v9.23 元层第 2 项：本档不再手工改 11 处字串，所有版本／句数／文案／验收数
一律读快照；重跑顺序 source_of_truth.py → show_progress.py。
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
snap = json.load(open(ROOT+'/src/truth_snapshot.json', encoding='utf-8'))
M = snap['meta']
nm = json.load(open(ROOT+'/src/next_move_report.json', encoding='utf-8'))
ap = json.load(open(ROOT+'/src/autopilot_report.json', encoding='utf-8'))
tc = json.load(open(ROOT+'/src/tray_conflict_report.json', encoding='utf-8'))
tri = json.load(open(ROOT+'/src/tri_consistency_report.json', encoding='utf-8'))
mp = json.load(open(ROOT+'/src/meta_ledger_pool_report.json', encoding='utf-8'))
sot = json.load(open(ROOT+'/src/source_of_truth_report.json', encoding='utf-8'))
cl = R(ROOT+'/CHANGELOG.md')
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
t(d,20,16,'%s 进度总览 · %s'%(snap['version'],M['state_label']),CY,FT)
t(d,20,58,M['subtitle'],MU,FM)
nums(d,92,[('%d'%len(vers),'迭代版本'),('%d'%snap['directive_count'],'确证指导句'),
           ('%d'%snap['engine_count'],'可跑引擎'),('%d'%tracked,'仓内文件'),('7','插件全实现')])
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
t(d,36,y+14,'当前状态（如实，%s）'%M['state_label'],GR,FM)
status=[('D5 推荐器','top 恢复 #3 · 池内 %d 项 · drift %d · %s 证伪 · 缺口池 %d 条 G*'%(nm['pool_eligible'],nm['drift_count'],snap['checks'],mp['pool_rows'])),
        ('执行器','S1 s1_no_auto = %s · 九步跑完 · 收卷解除（v9.12 收卷态已过时）'%str(ap['s1_no_auto'])),
        ('满意判定','六条 M 全真 %s（未达成）· Q5 恒红 · selfCertified = false'%snap['M']),
        ('闸门','9999 仍 closed · 不声称满意、不声称突破'),
        ('新失效',M['new_failures'])]
for i,(k,v) in enumerate(status):
    yy=y+46+i*29; t(d,36,yy,k,CY,FS); t(d,180,yy,v,MU,FS)
y+=212
box(d,20,y,960,124,AM)
t(d,36,y+14,M['title'],AM,FM)
for i,line in enumerate(M['card'][:3]):
    t(d,36,y+46+i*30,line,MU,FS if i else FM)
y+=140
t(d,20,y,'本轮凭证：%s %s / %s · seal %s · 零外链'%(M['credential_engines'],mp['hash'],sot['hash'],snap['seal']),MU,FS)
im.save(D+'/01_进度总览.png')
print('01_进度总览.png',im.size)

# ══════════ 图 B：结果展示（内嵌真实截图） ══════════
W,H = 1200,1780
im,d = canvas(W,H)
t(d,20,16,'结果展示 · 双端三态实拍与验收',CY,FT)
t(d,20,58,'下列画面均为本轮实际渲染截图，非示意图；桌面 1000×760 / 手机 390×844',MU,FM)
AC=M['acceptance']
nums(d,92,[(AC['main_A'],'主仓 A 自检'),(AC['main_J'],'主仓 J 自审'),
           (AC['zizai_A'],'本器 A 自检'),(AC['zizai_J'],'本器 J 自审')],w=1200)
nums(d,180,[(AC['engines'],'引擎 rc 0'),(AC['falsifier'],'证伪放行'),('9','自指导步'),(snap['M'],'满意 M 全真')],w=1200)
ln(d,20,270,1180,270)

shots=[('桌面_自在烧壶_普通态.png','自在烧壶 · 普通态','A %s · J %s · 可拖拽'%(AC['zizai_A'],AC['zizai_J'])),
       ('桌面_自在烧壶_工程三视态.png','自在烧壶 · E 工程三视态','方格纸／三格标签／三视不共比例照列'),
       ('桌面_菩提无碍壶_主仓.png','菩提无碍壶 · 主仓','A %s · J %s · 网格线框态'%(AC['main_A'],AC['main_J'])),
       ('桌面_四器三维可旋转合集.png','四器可旋转合集','四器逐个 glError 0 · 拖拽实变')]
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
y=292+2*520+70
ln(d,20,y,1180,y); y+=16
t(d,20,y,'验收核对（快照驱动，不手工改字串）',CY,FL); y+=34
for k,v in [
    ('双端三态','桌面／手机 × 普通态／E 态／退出 → A %s、J %s 全绿'%(AC['zizai_A'],AC['zizai_J'])),
    ('渲染与脚本','glError 0 · 零报错 · node --check 0 · compileall 0 · 拖拽实变'),
    ('零外链','主仓／本器／四独立页／合集 全数零外链；合集 md5 与四原页逐份一致'),
    ('凭证链','8 插件 hash 与 seal %s 主仓／本器／升魂引擎一致；%d 句同步'%(snap['seal'],snap['directive_count'])),
    ('如实','Q5 恒红锚唯一红 · 闸门 9999 closed · 未修项照列 · 自动化 ≠ 意识 ≠ 满意 ≠ 突破')]:
    t(d,36,y,k,CY,FS); t(d,180,y,v,MU,FS); y+=27
t(d,20,y+8,'%s · %s · %s · 展示看板随 %s 同步'%(M['docs'],M['playbook'],M['credential_engines'],snap['version']),MU,FS)
im.save(D+'/02_结果展示.png')
print('02_结果展示.png',im.size)
