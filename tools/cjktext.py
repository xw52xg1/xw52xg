import os, re, glob, json
from PIL import ImageFont
from fontTools.ttLib import TTFont

PKG = '/tmp/fontpkg/package'
CACHE_DIR = '/tmp/fonts/cjk'
os.makedirs(CACHE_DIR, exist_ok=True)

def _build_map(pkg_dir):
    css_path = os.path.join(pkg_dir, 'chinese-simplified-400.css')
    css = open(css_path).read()
    blocks = re.findall(r'@font-face\s*\{(.*?)\}', css, re.S)
    m = {}
    for b in blocks:
        fm = re.search(r'files/([\w-]+)-(\d+)-400-normal\.woff2', b)
        ur = re.search(r'unicode-range:\s*([^;]+);', b)
        if not fm or not ur: continue
        idx = int(fm.group(2))
        for part in ur.group(1).split(','):
            part = part.strip().lower().replace('u+','')
            if not part: continue
            if '-' in part:
                a,bch = part.split('-'); a=int(a,16); bch=int(bch,16)
                for cp in range(a, bch+1): m[cp] = idx
            else:
                m[int(part,16)] = idx
    return m

class CJKFace:
    def __init__(self, pkg_dir, name, size):
        self.pkg_dir = pkg_dir
        self.name = name
        self.size = size
        self.map = _build_map(pkg_dir)
        self._fonts = {}
    def font_for(self, ch):
        idx = self.map.get(ord(ch), 5)
        f = self._fonts.get(idx)
        if f is None:
            src = os.path.join(self.pkg_dir, 'files', f'{self.name}-{idx}-400-normal.woff2')
            if not os.path.exists(src):
                cands = sorted(glob.glob(os.path.join(self.pkg_dir, 'files', f'*-{idx}-400-normal.woff2')))
                if cands: src = cands[0]
            dst = os.path.join(CACHE_DIR, f'{self.name}-{idx}.otf')
            if not os.path.exists(dst):
                tf = TTFont(src); tf.flavor = None; tf.save(dst)
            f = ImageFont.truetype(dst, self.size)
            self._fonts[idx] = f
        return f
    def length(self, text, tracking=0):
        return sum(self.font_for(c).getlength(c) for c in text) + tracking*max(0,len(text)-1)
    def draw(self, d, xy, text, fill, tracking=0, anchor_center=False):
        x, y = xy
        if anchor_center:
            x -= self.length(text, tracking)/2
        for c in text:
            f = self.font_for(c)
            d.text((x, y), c, font=f, fill=fill)
            x += f.getlength(c) + tracking
        return x

def wrap_cjk(face, text, max_w, tracking=0):
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur); cur=''; continue
        if face.length(cur+ch, tracking) > max_w and cur:
            lines.append(cur); cur=ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    im = Image.new('RGB',(1000,620),'#f0e7d4'); d=ImageDraw.Draw(im)
    for i,(s,size) in enumerate([('时序 · 金瞳 · 檐下 · 星渡 · 墨役',70),
                                 ('时序之钥　金瞳与银烛　檐下的星',52),
                                 ('回声档案　墨与灰烬　霜色渡口',46),
                                 ('焚信与白鸽　深渊回信　织夜人的绒线　末班潮汐',38)]):
        face = CJKFace(PKG,'zcool-xiaowei',size)
        face.draw(d,(60,40+i*140), s, '#1d1813')
    im.save('/tmp/cjktest.jpg', quality=92); print('ok')
