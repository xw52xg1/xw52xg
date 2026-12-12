# tools · 排版与字体拼接工具（可复现本系列版式）

这些脚本不是壁纸成品，是**制作工具**，用于把原创中英文字排进 AI 母版。

## 依赖

```bash
pip install pillow numpy fonttools brotli
npm pack @fontsource/noto-serif-sc @fontsource/zcool-xiaowei \
         @fontsource/ma-shan-zheng @fontsource/cinzel \
         @fontsource/cormorant-garamond @fontsource/parisienne @fontsource/yellowtail
```

字体解包到 `/tmp/fontpkg/`，然后把各 family 的完整版 `.woff` 转成 `.otf` 放到 `/tmp/fonts/`：

```python
from fontTools.ttLib import TTFont
f = TTFont('/tmp/fontpkg/package/files/zcool-xiaowei-chinese-simplified-400-normal.woff')
f.flavor = None; f.save('/tmp/fonts/XiaoWei.otf')
```

| 文件 | 作用 |
|---|---|
| `compose.py` | 字体加载、字距绘制、CJK 断行、颗粒 |
| `data_r2.py` | 2026-R2 十张的原创中英双语文案数据 |
| `render3.py` | 最终版式渲染（自适应压暗、档案面板、印章、页脚） |

## 用法

```bash
# 母版放 work/prep/p01.png ... p10.png（1032×2304 或任意，脚本会重采样）
python3 tools/render3.py          # 全部
python3 tools/render3.py 01 05    # 指定张
```

## 注意

- `cjktext.py` / `fonttool.py` 是早期实验（逐字子集拼接），最终版未使用；保留仅作参考。
- 中文字体必须用完整版 `*-chinese-simplified-*.woff`，`unicode-range` 分片版会让 PIL 找不到字形（显示方框）。
- 不要对 `*-latin-*` 子集字体渲染中文。
