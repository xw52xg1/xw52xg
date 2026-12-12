# -*- coding: utf-8 -*-
import json, os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F = dict(
    cn='/tmp/fonts/NotoSerifSC-Regular.otf',
    cnsb='/tmp/fonts/NotoSerifSC-SemiBold.otf',
    xw='/tmp/fonts/XiaoWei.otf',
    shan='/tmp/fonts/MaShanZheng.otf',
    cin='/tmp/fonts/Cinzel-Regular.otf',
    cinsb='/tmp/fonts/Cinzel-SemiBold.otf',
    corm='/tmp/fonts/CormorantGaramond-Regular.otf',
    corm5='/tmp/fonts/CormorantGaramond-Medium.otf',
    par='/tmp/fonts/Parisienne.otf',
    yel='/tmp/fonts/Yellowtail.otf',
)
W, H = 2064, 4608

def font(key, size):
    return ImageFont.truetype(F[key], size)

def text_w(f, s, tracking=0):
    w = f.getlength(s)
    return w + tracking * max(0, len(s)-1)

def draw_text(d, xy, s, f, fill, anchor='l', tracking=0):
    x, y = xy
    if tracking == 0:
        d.text((x, y), s, font=f, fill=fill, anchor=anchor)
        return
    total = text_w(f, s, tracking)
    if anchor.startswith('m'):
        x -= total/2
    elif anchor.endswith('r'):
        x -= total
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill, anchor='l'+anchor[1:] if len(anchor)>1 else 'l')
        x += f.getlength(ch) + tracking

def wrap(s, f, maxw, tracking=0):
    words, cur, lines = s.split(' '), '', []
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if text_w(f, t, tracking) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines

def vignette(img, top=0.0, bottom=0.0, side=0.0, tint=(0,0,0)):
    a = np.asarray(img).astype(np.float32)
    h, w, _ = a.shape
    yy = np.linspace(0,1,h)[:,None]
    xx = np.linspace(0,1,w)[None,:]
    mask = np.zeros((h,w), np.float32)
    if top:
        mask += np.clip((1-yy/0.62),0,1)**1.6 * top
    if bottom:
        mask += np.clip((yy-0.42)/0.34,0,1)**1.3 * bottom
    if side:
        e = np.abs(xx-0.5)*2
        mask += np.clip((e-0.55)/0.45,0,1)**1.4 * side
    mask = np.clip(mask, 0, 0.9)[...,None]
    t = np.array(tint, np.float32)[None,None,:]
    out = a*(1-mask) + t*mask
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))

def grain(img, amount=5.0, seed=7):
    a = np.asarray(img).astype(np.float32)
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (a.shape[0], a.shape[1], 1))
    n = np.repeat(n, 3, axis=2)
    return Image.fromarray(np.clip(a+n,0,255).astype(np.uint8))

def glow_layer(size, drawfn, blur=18, color=(255,240,210,255)):
    lay = Image.new('RGBA', size, (0,0,0,0))
    dd = ImageDraw.Draw(lay)
    drawfn(dd)
    return lay

def apply_glow(img, lay, blur=18, strength=0.55):
    g = lay.filter(ImageFilter.GaussianBlur(blur))
    base = img.convert('RGBA')
    gl = g.copy()
    a = gl.split()[3].point(lambda v: int(v*strength))
    gl.putalpha(a)
    return Image.alpha_composite(base, gl).convert('RGB')
