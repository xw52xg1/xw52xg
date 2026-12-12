#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二套「纸本档案 · 淡彩压印」任务记录 docx。"""
import json
import os
import sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig_prompts import full_prompt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "20261212_V3O")
man = sorted(json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8")),
             key=lambda m: m["index"])

DETAIL = {
    "01": ("潮汐标本", "剧院礼服、海玻璃与贝壳压片", "潮", "ARCHIVE 01 / SPECIMEN 03"),
    "02": ("黄铜标本", "格纹洋装、黄铜齿轮与压花玫瑰", "藤", "ARCHIVE 02 / SPECIMEN 11"),
    "03": ("岩层切片", "黑色长外套、三块编号岩片与金箔", "岩", "ARCHIVE 03 / SPECIMEN 06"),
    "04": ("清心甘露", "白蓝旗袍、清心压花与折扇", "露", "ARCHIVE 04 / SPECIMEN 09"),
    "05": ("烬羽档案", "黑西装、黑羽与朱红缝线", "烬", "ARCHIVE 05 / SPECIMEN 02"),
    "06": ("织物火纹", "红金战衣、编织布片与钉痕", "焰", "ARCHIVE 06 / SPECIMEN 14"),
    "07": ("深潮图谱", "巫女服、海图网格与珊瑚", "汐", "ARCHIVE 07 / SPECIMEN 21"),
    "08": ("雪见和纸", "蓝白和服、和纸纤维与银箔", "雪", "ARCHIVE 08 / SPECIMEN 05"),
    "09": ("草本图鉴", "叶形白裙、标本页与编号标签", "芽", "ARCHIVE 09 / SPECIMEN 17"),
    "10": ("水脉图", "深蓝礼服、水纹图与蓝箔", "渊", "ARCHIVE 10 / SPECIMEN 31"),
}

CONTRAST = [
    ("底材", "旧报纸、茶水染纸、牛皮信封", "厚棉浆纸、切齐纸板、和纸、亚麻布、木纹薄片"),
    ("边缘", "手撕毛边、烧边", "切齐为主，仅少量纤维毛边；纸片按安静网格轻微旋转"),
    ("标志物", "邮戳邮票、火漆蜡封、怀表、宝丽来照片", "硫酸纸压片袋、金箔/银箔碎、索引卡、缝线、活版压印框、单字纸印"),
    ("文字", "整版报头 + 密排小字 + 花体法语/英语手写", "仅两处：极小字距拉开的英文档案编号 + 一枚单字纸印"),
    ("色彩", "茶褐/胡桃为主，重做旧、明显暗角", "高明度月白底，灰绿/靛青/藤黄点缀，单一朱砂强调，无暗角"),
    ("人物画法", "厚涂不透明，人物几乎无外轮廓线", "细墨线 + 透明水彩薄涂，可见线稿与颜料边缘沉积，少量不透明高光"),
    ("光源", "烛光/台灯暖色，强冷暖对比", "平光日光，柔和层影，靠纸白留出呼吸"),
]


def p(doc, text, bold=False, size=None, italic=False):
    par = doc.add_paragraph()
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    return par


def main():
    doc = Document()
    doc.styles["Normal"].font.name = "Open Sans"
    doc.styles["Normal"].font.size = Pt(10.5)
    for s in ("Heading 1", "Heading 2"):
        doc.styles[s].font.color.rgb = RGBColor(0x2C, 0x26, 0x20)

    doc.add_heading("纸本档案 · 淡彩压印｜自有风格十张与提示词记录", 0)
    p(doc, "在 01 复古纸艺帖复刻之后按用户要求另起的一套：保留“纸与档案”的气质，更换整套材料、排版、字体与画法，"
           "使画面不再指向某一帖作者的具体配方。", italic=True, size=9)

    doc.add_heading("一、本轮要求", 1)
    p(doc, "用户原话要点：①超级喜欢上一套的旧纸质感；②担心被当作抄袭；③要“稍微改一改，改成能属于自己原创的一样好看的风格”；"
           "④提示词要保存；⑤结果要推到分支；⑥再来十张。")
    p(doc, "处理原则：不复制原帖的具体道具与版式（报纸/邮票/火漆/怀表/宝丽来/花体手写是那一帖的识别符号），"
           "只保留“纸张、压片、手作、档案”这类通用工艺语汇，再建立一套可复用的自有规则，并用同一套规则生产十张。")

    doc.add_heading("二、为什么这套不属于抄袭（同时也说明它的边界）", 1)
    p(doc, "风格与画法可以分为两类：一类是通用工艺语汇（纸张、压印、拼贴、水彩、留白），谁都可以用；"
           "另一类是某位作者的签名配方（特定道具组合 + 特定版式 + 特定字体 + 特定色调）。上一套复刻用的是第二类，"
           "所以像；这一套把签名配方整套换掉，只留第一类。")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(["层面", "01 帖参考（不复用）", "本套自有系统"]):
        table.rows[0].cells[i].text = h
    for a, b, c in CONTRAST:
        row = table.add_row().cells
        row[0].text, row[1].text, row[2].text = a, b, c
    p(doc, "边界说明：角色仍属《原神》与米哈游的知识产权，本套是 AI 同人插画，不冒充官方、不做商用授权声明；"
           "换掉风格系统降低的是“被误认成某位画师作品”的风险，不改变同人的性质。若要对外发布，建议保留作者水印与"
           "“AI 同人”标注，并避免与原帖同标题、同封面、同文案排版。")

    doc.add_heading("三、系统定义（可复用规则）", 1)
    for line in [
        "底材：厚棉浆纸为地，上面叠切齐的纸板/和纸/亚麻布/木纹薄片，按安静网格轻微旋转，不做撕边与烧边。",
        "收藏物：硫酸纸压片袋装干花、贝壳、羽毛、矿物薄片；金箔/银箔碎；索引卡；一根可见的亚麻缝线；活版压印细边框。",
        "字体只有两处：字距拉开的极小英文档案行（ARCHIVE 编号 / SPECIMEN 编号）+ 一枚单字纸印（潮、藤、岩、露、烬、焰、汐、雪、芽、渊）。",
        "色彩：高明度月白纸底，灰绿/靛青/藤黄为次，单一朱砂强调；不做旧黄化，不加暗角。",
        "人物：细墨线起稿 + 透明水彩薄涂，保留线稿与颜料边缘沉积，少量不透明高光；作为最上层贴在纸面上。",
        "取景：半身到膝上，人脸占画幅 1/5 至 1/6，眼睛在壁纸尺寸下仍能看清。",
        "整体：满版出血、无外框；层影柔和；不出现 UI、水印、签名与重复人物。",
    ]:
        doc.add_paragraph(line, style="List Bullet")

    doc.add_heading("四、十张清单", 1)
    t = doc.add_table(rows=1, cols=5)
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(["序号", "角色", "主题", "画面内容", "纸印 / 档案行"]):
        t.rows[0].cells[i].text = h
    for m in man:
        d = DETAIL[m["index"]]
        row = t.add_row().cells
        row[0].text = m["index"]
        row[1].text = m["title"].split("-")[0]
        row[2].text = d[0]
        row[3].text = d[1]
        row[4].text = f"{d[2]} / {d[3]}"

    doc.add_heading("五、生成方式", 1)
    p(doc, "十张各自独立调用图像生成工具，纯文生图；任何参考原片都没有作为图生图或风格迁移输入，也没有拿上一套生成图当参考。"
           "提示词由“共用系统段 + 单张角色段 + 收尾约束段”拼接，完整逐字内容见下一节，代码见 work/orig_prompts.py。")

    doc.add_heading("六、逐张完整提示词", 1)
    for m in man:
        doc.add_heading(f"{m['index']}｜{m['title']}", 2)
        for para in full_prompt(m["index"]).split("\n\n"):
            p(doc, para, size=9.5)

    doc.add_heading("七、尺寸与验收", 1)
    p(doc, "原生输出 839–841 × 1871–1875，已近 43:96；逐张居中裁到精确 43:96（单边最多裁 3 像素）→ 688×1536 PNG；"
           "再 3 倍 Lanczos 重采样 + 轻微锐化 → 2064×4608 JPEG（quality 97、4:4:4）。高清为重采样放大，不宣称原生 4K。"
           "20 个文件逐张断言尺寸，比例误差 0；已打开总预览逐张比对，确认十张版式互不重复。")
    p(doc, "已知小瑕疵：模型渲染的极小号英文档案行偶有字母变形（如第 10 张），字号在成品中约 6 像素，属装饰性文字，不承担信息功能。",
      size=9.5)

    doc.add_heading("八、文件校验", 1)
    for m in man:
        p(doc, f"{m['small']} | {m['small_size']} | SHA256 {m['small_sha256']}", size=8.5)
        p(doc, f"{m['big']} | {m['big_size']} | {m['big_bytes']} bytes | SHA256 {m['big_sha256']}", size=8.5)

    doc.add_heading("九、交付位置", 1)
    p(doc, "云盘：20261112_V3_原神壁纸_四帖参考重新设计 / 05-纸本档案-自有风格10张_20261212，"
           "含 10 张 2064×4608、10 张 688×1536、总预览、本记录、双尺寸 ZIP。")
    p(doc, "仓库：分支 arena/7e08a219-xw52xg 下的 results/20261212_V3O/（10 张 2064×4608 JPEG + 10 张 688×1536 PNG + 总预览 + manifest），"
           "ZIP 只放云盘，不进仓库。")

    out = os.path.join(OUT, "20261212_V3O_纸本档案_提示词与任务记录.docx")
    doc.save(out)
    print("docx:", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
