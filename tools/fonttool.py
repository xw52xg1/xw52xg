import json, re, os, sys, shutil, glob
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options
from fontTools.merge import Merger

PKG = '/tmp/fontpkg/package/files'

def parse_ranges(s):
    out=set()
    for part in s.split(','):
        part=part.strip().lower().replace('u+','')
        if not part: continue
        if '-' in part:
            a,b=part.split('-'); out.add(int(a,16)); out.add(int(b,16))
        else:
            out.add(int(part,16))
    return out

def build_unicode_map(pkgdir):
    import glob
    files=glob.glob(os.path.join(pkgdir,'*-400.css'))
    css=open(files[0]).read()
    blocks=re.findall(r'@font-face\s*\{(.*?)\}', css, re.S)
    m={}
    for b in blocks:
        fm=re.search(r'files/[\w-]+-(\d+)-400-normal\.woff2', b)
        ur=re.search(r'unicode-range:\s*([^;]+);', b)
        if not fm or not ur: continue
        idx=int(fm.group(1))
        pts=parse_ranges(ur.group(1))
        # only singletons matter for lookup
        # store ranges list instead
        m[idx]=ur.group(1)
    return m

def build_singleton_map(pkgdir):
    pass
    import glob
    css=open(os.path.join('/tmp/fontpkg/package','400.css')).read()
    blocks=re.findall(r'@font-face\s*\{(.*?)\}', css, re.S)
    m={}
    for b in blocks:
        fm=re.search(r'files/[\w-]+-(\d+)-400-normal\.woff2', b)
        ur=re.search(r'unicode-range:\s*([^;]+);', b)
        if not fm or not ur: continue
        idx=int(fm.group(1)); s=set()
        for part in ur.group(1).split(','):
            part=part.strip().lower().replace('u+','')
            if not part: continue
            if '-' in part: 
                a,b=part.split('-'); s.update(range(int(a,16),int(b,16)+1))
            else: s.add(int(part,16))
        m[idx]=s
    return m

def subsets_for_chars(pkgdir, chars):
    m=build_singleton_map(pkgdir)
    need=set()
    for ch in chars:
        cp=ord(ch)
        for idx,s in m.items():
            if cp in s:
                need.add(idx); break
    return sorted(need)

def build_cjk_otf(pkgdir, chars, outpath, family=None):
    idxs=subsets_for_chars(pkgdir, chars)
    print('subsets needed:', len(idxs), idxs[:10])
    tmp='/tmp/_cjkparts'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    names=[]
    for i in idxs:
        src=os.path.join('/tmp/fontpkg/package/files', f'zcool-xiaowei-{i}-400-normal.woff2')
        if not os.path.exists(src):
            cand=glob.glob(os.path.join('/tmp/fontpkg/package/files', f'*-{i}-400-normal.woff2'))
            if not cand: continue
            src=cand[0]
        f=TTFont(src)
        opt=Options(); opt.drop_tables += ['DSIG']; opt.desubroutinize=True
        ss=Subsetter(options=opt); ss.populate(text=chars); ss.subset(f)
        p=os.path.join(tmp, f'{i}.otf')
        f.flavor=None; f.save(p); names.append(p)
    print('parts', len(names))
    merger=Merger()
    font=merger.merge(names)
    if family:
        # rewrite name ids
        for rec in font['name'].names:
            if rec.nameID in (1,16): rec.string=family
        font['name'].setName(family, 1, 3, 1, 0x409)
        font['name'].setName(family, 4, 3, 1, 0x409)
        font['name'].setName(family, 6, 3, 1, 0x409)
    font.save(outpath)
    print('saved', outpath, os.path.getsize(outpath))

if __name__=='__main__':
    text=open(sys.argv[1]).read()
    chars=set(ch for ch in text if ord(ch)>127)
    build_cjk_otf('/tmp/fontpkg/package/files', ''.join(sorted(chars)), sys.argv[2], 'EchoArchive XiaoWei')
