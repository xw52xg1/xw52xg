# -*- coding: utf-8 -*-
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from compose import font, text_w, wrap
from data_r2 import CARDS

W, H = 2064, 4608
BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ART = os.path.join(BASE, 'work', 'prep')
OUT = os.path.join(BASE, 'work', 'out_r2')
os.makedirs(OUT, exist_ok=True)
M = 150

def wrap_cn(s, f, maxw, tracking=2):
    lines, cur = [], ''
    for ch in s:
        if text_w(f, cur+ch, tracking) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def band_lum(img, y0, y1):
    a = np.asarray(img.crop((0,y0,W,y1)).convert('L'), float)/255
    return float(a.mean())

def darken(img, y0, y1, strength, feather=520, power=1.35):
    """multiply darkening between y0..y1 with very soft ends"""
    a = np.asarray(img).astype(np.float32)/255
    h = a.shape[0]
    yy = np.arange(h, dtype=np.float32)
    t_in = np.clip((yy - (y0-feather))/feather, 0, 1)
    t_in = t_in*t_in*(3-2*t_in)      # smoothstep
    t_out = np.clip(((y1+feather) - yy)/feather, 0, 1)
    t_out = t_out*t_out*(3-2*t_out)
    v = (t_in*t_out)**power * strength
    v = np.clip(v, 0, 0.92)[:,None,None]
    a = a*(1-v) + np.array([0.06,0.058,0.068], np.float32)*v
    return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))

def soft_panel(size, box, alpha=0.42, radius=0, blur=26, color=(9,9,12)):
    """feathered translucent panel"""
    lay = Image.new('L', size, 0)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, radius=radius, fill=int(alpha*255))
    lay = lay.filter(ImageFilter.GaussianBlur(blur))
    panel = Image.new('RGBA', size, color+(0,))
    panel.putalpha(lay)
    return panel

def draw_text(d, xy, s, f, fill, anchor='la', tracking=0, shadow=0, spacing=None):
    x,y = xy
    def _one(dx,dy,col):
        if tracking:
            tw = text_w(f, s, tracking)
            sx = x - (tw/2 if anchor[0]=='m' else tw if anchor[0]=='r' else 0)
            for ch in s:
                d.text((sx+dx, y+dy), ch, font=f, fill=col, anchor='l'+anchor[1])
                sx += f.getlength(ch)+tracking
        else:
            d.text((x+dx, y+dy), s, font=f, fill=col, anchor=anchor, spacing=spacing)
    if shadow:
        _one(0, shadow, (0,0,0,120))
    _one(0, 0, fill)

def render(c, idx):
    im = Image.open(os.path.join(ART, f'p{c["no"]}.png')).convert('RGB').resize((W,H), Image.LANCZOS)
    ink, gold = c['ink'], c['gold']

    # --- adaptive darkening: top title zone and bottom archive zone
    tl = band_lum(im, 120, 1050)
    bl = band_lum(im, 3000, 4520)
    strong = tl > 0.42
    im = darken(im, 0, 1000, strength=(0.30 if strong else 0.06), feather=700)
    im = darken(im, 3060, 4608, strength=float(np.clip((bl-0.04)*1.20, 0.42, 0.90)), feather=560)

    # film grain
    arr = np.asarray(im).astype(np.float32)
    rng = np.random.default_rng(300+idx)
    arr += rng.normal(0, 2.4, (H, W, 1)).repeat(3, axis=2)
    im = Image.fromarray(np.clip(arr,0,255).astype(np.uint8))

    canvas = im.convert('RGBA')

    # soft local shade behind the title block only (keeps the art bright)
    if True:
        lay = Image.new('L', (W,H), 0)
        dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((M-70, 240, M+1520, 1000), radius=130, fill=(150 if strong else 84))
        lay = lay.filter(ImageFilter.GaussianBlur(110))
        panel = Image.new('RGBA', (W,H), (6,7,10,0))
        panel.putalpha(lay)
        canvas = Image.alpha_composite(canvas, panel)

    # --- layout metrics for bottom block ------------------------------
    cn_f, cn_lh = font('cn', 63), 96
    en_f, en_lh = font('corm', 53), 72
    body_max = 1648
    cn_lines = wrap_cn(c['body_cn'], cn_f, body_max, 2)
    en_lines = wrap(c['body_en'], en_f, body_max+6)
    mot_cn_f, mot_en_f = font('shan', 66), font('cin', 29)
    block_h = len(cn_lines)*cn_lh + 30 + len(en_lines)*en_lh + 56 + 104 + 60 + 96
    by = H - 214 - block_h

    # panel behind archive block
    panel = soft_panel((W,H), (M-46, by-138, W-M+46, H-152), alpha=0.40, radius=44, blur=30)
    canvas = Image.alpha_composite(canvas, panel)
    d = ImageDraw.Draw(canvas)

    # decorative frame + corners
    def corner(x, y, dx, dy, ln=54):
        d.line([(x,y),(x+dx*ln,y)], fill=gold+(185,), width=3)
        d.line([(x,y),(x,y+dy*ln)], fill=gold+(185,), width=3)
    corner(M-46, by-138, 1, 1); corner(W-M+46, by-138, -1, 1)
    corner(M-46, H-152, 1, -1); corner(W-M+46, H-152, -1, -1)
    d.rounded_rectangle((M-46, by-138, W-M+46, H-152), radius=44, outline=gold+(78,), width=2)

    # --------------------------- top block ----------------------------
    # thin rule + series line
    d.line([(M, 236),(M+150,236)], fill=gold+(205,), width=3)
    draw_text(d, (M+186, 212), 'ORIGINAL WALLPAPER SERIES', font('cin',30), gold, tracking=7, shadow=4)
    draw_text(d, (W-M, 212), f'No.{c["no"]} / 10', font('cin',30), gold, anchor='ra', tracking=4, shadow=4)
    d.line([(W-M-150,236),(W-M,236)], fill=gold+(205,), width=3)

    # eyebrow
    draw_text(d, (M, 316), '回声档案', font('xw',48), ink, shadow=5)
    draw_text(d, (M+268, 330), 'ECHO  ARCHIVE', font('cin',31), gold, tracking=6, shadow=4)
    draw_text(d, (M+268, 378), '原创 · 中英双语', font('cn',29), (ink[0],ink[1],ink[2],205), spacing=2)

    # CJK title
    draw_text(d, (M-10, 432), c['cn'], font('cn',178), (252,246,236,255), shadow=8)
    # rule under title
    tw = text_w(font('cn',178), c['cn'])
    d.line([(M+4, 700),(M+4+min(tw,1500)+60, 700)], fill=gold+(170,), width=2)
    # EN title
    draw_text(d, (M+6, 730), c['en'], font('cin',72), ink, tracking=3, shadow=5)
    # tag
    draw_text(d, (M+6, 860), c['tag'], font('shan',56), (ink[0],ink[1],ink[2],238), shadow=5)

    # vertical seal: 回声档案
    sw, sh = 96, 356
    sx, sy = W-M-96, 470
    d.rounded_rectangle((sx, sy, sx+sw, sy+sh), radius=8, outline=gold+(210,), width=4)
    d.rounded_rectangle((sx+11, sy+11, sx+sw-11, sy+sh-11), radius=5, outline=gold+(105,), width=2)
    for k, ch in enumerate('回声档案'):
        d.text((sx+sw/2, sy+26+k*80), ch, font=font('xw',54), fill=gold+(232,), anchor='ma')

    # ------------------------- archive block ---------------------------
    yy = by
    # section label
    d.line([(M, by-64),(M, by-64)], fill=gold+(120,), width=2)
    draw_text(d, (M, by-104), '档 案 / ARCHIVE', font('cin',26), gold, tracking=6, shadow=4)
    d.line([(M+330, by-92),(W-M-260, by-92)], fill=gold+(70,), width=1)
    draw_text(d, (W-M, by-104), f'{c["no"]} · {c["cn"]}', font('cn',26), (ink[0],ink[1],ink[2],190), anchor='ra')

    for ln in cn_lines:
        draw_text(d, (M, yy), ln, cn_f, ink, tracking=2, shadow=5)
        yy += cn_lh
    yy += 18
    for ln in en_lines:
        d.text((M, yy), ln, font=en_f, fill=(ink[0],ink[1],ink[2],235), anchor='la')
        yy += en_lh
    yy += 52
    draw_text(d, (M, yy), c['motto_cn'], mot_cn_f, gold, shadow=5)
    d.line([(M, yy+104),(M+text_w(mot_cn_f, c['motto_cn'])+6, yy+104)], fill=gold+(110,), width=1)
    draw_text(d, (M, yy+120), c['motto_en'], mot_en_f, (ink[0],ink[1],ink[2],225), tracking=4, shadow=4)
    draw_text(d, (W-M, yy+2), c['card_cn'], font('cn',40), ink, anchor='ra', shadow=4)
    draw_text(d, (W-M, yy+58), c['card_en'], font('cin',23), (ink[0],ink[1],ink[2],200), anchor='ra', tracking=3)
    draw_text(d, (W-M, yy+112), '原画 / 文案 / 排版 · 原创', font('cn',24), (gold[0],gold[1],gold[2],220), anchor='ra')

    # --------------------------- footer -------------------------------
    d.line([(M, H-118),(W-M, H-118)], fill=gold+(110,), width=1)
    draw_text(d, (M, H-94), 'ORIGINAL ART, COPY & TYPESETTING BY ECHO ARCHIVE', font('cin',22), (ink[0],ink[1],ink[2],200), tracking=4)
    draw_text(d, (W-M, H-96), 'MMXXVI', font('cin',30), gold, anchor='ra', tracking=5)

    out = canvas.convert('RGB')
    p = os.path.join(OUT, f'R2_{c["no"]}-{c["slug"].split("-")[1]}_{c["cn"]}_2064x4608.png')
    out.save(p)
    return p

if __name__ == '__main__':
    pick = sys.argv[1:] or [c['no'] for c in CARDS]
    for i,c in enumerate(CARDS):
        if c['no'] in pick:
            print('done', os.path.basename(render(c,i)))
