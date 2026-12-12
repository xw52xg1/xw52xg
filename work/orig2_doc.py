#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三套「纸本档案 · 窗中光」任务记录 docx。"""
import json
import os
import re
import sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig2_prompts import full_prompt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "20261212_V3O2")
man = sorted(json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8")),
             key=lambda m: m["index"])

BEHIND = {
    "01": ("潮汐剧场", "黄昏歌剧院包厢：红丝绒、金色栏杆、吊灯，窗外是海", "潮", "PLATE 01 / NOTE 03"),
    "02": ("黄铜茶室", "午后四点的茶室：蕾丝窗帘、黄铜灯、光束里的浮尘", "藤", "PLATE 02 / NOTE 11"),
    "03": ("岩层书斋", "夜里的石室：烛光、卷轴、石桌", "岩", "PLATE 03 / NOTE 06"),
    "04": ("云上露台", "云海上的清晨露台：石栏、远峰、杏色晨光", "露", "PLATE 04 / NOTE 09"),
    "05": ("烬羽暖阁", "壁炉书房：黑墙、深红扶手椅、飘落的黑羽", "烬", "PLATE 05 / NOTE 02"),
    "06": ("熔火工坊", "金色时刻的锻造庭院：石墙、挂布、飞火星", "焰", "PLATE 06 / NOTE 14"),
    "07": ("深潮圣殿", "水下的神殿：光柱、水母、暖灯", "汐", "PLATE 07 / NOTE 21"),
    "08": ("雪见茶屋", "雪夜茶屋檐廊：障子门、石灯笼、落雪", "雪", "PLATE 08 / NOTE 05"),
    "09": ("温室标本", "午后的玻璃温室：铁架、吊篮、叶隙阳光", "芽", "PLATE 09 / NOTE 17"),
    "10": ("雨窗书房", "黄昏的雨窗书房：水痕、蓝调光、一盏暖灯", "渊", "PLATE 10 / NOTE 31"),
}

REFERENCE_EN = [
    "The Daily Chronicle", "A brighter day for a Kinder World.",
    "A story for every wanderer.", "NEWSPAPERS · BOOKS · MAGAZINES · POSTCARDS",
    "News, Flowers, People and Gentle Days.", "READ · DISCOVER · BELONG.",
    "Good News Today", "Same Sun Still Beautiful.",
    "Art for a Quieter World.",
    "Brushstrokes capture the warmth and turn the ordinary into something beautiful.",
    "Some places stay in the heart, like a painting that never fades.",
    "To the Brighter Tomorrow.",
]

PREVIOUS_EN = [
    "CURTAIN CALL", "A brighter day for a kinder world", "AFTERNOON TEA",
    "slow afternoons, sweet nothings", "THE ETERNAL LEDGER", "nothing changes, yet everything does",
    "FORTUNE, AS YOU LIKE IT", "a little mischief, a little luck", "NIGHT LEDGER",
    "the house always tells the truth", "LETTERS FROM LIYUE",
    "some letters arrive late, but they arrive", "THE FIRST SNOW",
    "I learned warmth from the cold", "THE JADE CHAMBER", "every number has a story",
    "A DANCE IN FROST", "vengeance, served cold and quiet", "THE LATE EDITION",
    "everything ends; that is what makes it lovely",
    "ARCHIVE nn / SPECIMEN nn",
]

NEW_EN = ["PLATE 01 / NOTE 03", "PLATE 02 / NOTE 11", "PLATE 03 / NOTE 06", "PLATE 04 / NOTE 09",
          "PLATE 05 / NOTE 02", "PLATE 06 / NOTE 14", "PLATE 07 / NOTE 21", "PLATE 08 / NOTE 05",
          "PLATE 09 / NOTE 17", "PLATE 10 / NOTE 31"]

SEALS = ["潮", "藤", "岩", "露", "烬", "焰", "汐", "雪", "芽", "渊"]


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

    doc.add_heading("纸本档案 · 窗中光｜第二修十张 · 提示词与英文口径", 0)
    p(doc, "针对“上一套不如复刻那套好看”与“英文别留下抄袭痕迹”两条反馈重做：把第二套的清淡水彩改成暖调厚涂，"
           "在纸面上开出撕口做的“纸窗”，窗外是完整场景；英文全部改为自造编号，并附逐字对照。", italic=True, size=9)

    doc.add_heading("一、这一轮改了什么", 1)
    for line in [
        "纵深：第二套是平贴的纸面，人物浮在中间；这一套在纸上撕出窗口，窗后是完整绘制的室内或外景，纸层压在最前面并带投影，画面有了里外三层。",
        "明度与对比：第二套整体偏灰白、发飘；这一套把纸底留在米黄，暗部压到深褐，一张一个主色（红丝绒、蜜色、青铜、云蓝、烬红、熔橙、水青、雪蓝、苔绿、靛青），暗角只做轻微。",
        "厚度：人物从“细线+薄水彩”改为“细线打底 + 水彩 + 关键部位不透明水粉塑形”，脸、手、衣褶有体积，接近复刻那套的质感，但保留线稿，和那一套的纯厚涂仍然区分。",
        "脸部：占比提到画幅约五分之一，半身到膝上取景，壁纸尺寸下眼神可读。",
        "装饰：保留自有符号（缝线书脊、硫酸纸压片、金箔碎、色卡条、活版压印边、单字纸印），去掉一切报纸/邮票/火漆/宝丽来/怀表。",
    ]:
        doc.add_paragraph(line, style="List Bullet")

    doc.add_heading("二、英文口径（逐个交代）", 1)
    p(doc, "先说一句该说的：第一套复刻的 01 号里出现过 “A brighter day for a kinder world”，那句是从参考图 01 上直接读下来的，"
           "属于参考帖的文案，严格说不该沿用——这正是你担心的那类痕迹。第二套改成 ARCHIVE/SPECIMEN 编号，已经不含参考文案；"
           "这一套再换一套编号体系，并把所有用到的英文逐条列在下面，便于你自己核对。")
    p(doc, "本套只用一种英文样式：PLATE nn / NOTE nn（十张各一条），其余文字一律是单字中文纸印。不出现报纸报头、"
           "不出现密排小字栏、不出现标语、不出现花体手写。")
    doc.add_heading("本套实际出现的英文（全部）", 2)
    for e in NEW_EN:
        doc.add_paragraph(e, style="List Bullet")
    doc.add_heading("参考帖画面上的英文（本套一条都没用）", 2)
    for e in REFERENCE_EN:
        doc.add_paragraph(e, style="List Bullet")
    doc.add_heading("前两套用过的英文（本套一条都没重复）", 2)
    for e in PREVIOUS_EN:
        doc.add_paragraph(e, style="List Bullet")
    p(doc, "自动校验：work/orig2_prompts.py 里的 audit() 会把本套提示词拼成全文，逐条搜索参考帖与前两套的英文串，"
           "并把“PLATE / NOTE”以外的英文样式写进负向约束。", size=9.5)
    p(doc, "另外说明：模型渲染极小号英文时偶有字母粘连（如个别张的 NOTE 字距），属装饰性排版，不承载信息；"
           "如需绝对干净，可以改成只留数字编号，我可以再出一版。", size=9.5)

    doc.add_heading("三、十张清单", 1)
    t = doc.add_table(rows=1, cols=5)
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(["序号", "角色", "主题", "纸窗后的场景", "纸印 / 编号"]):
        t.rows[0].cells[i].text = h
    for m in man:
        d = BEHIND[m["index"]]
        row = t.add_row().cells
        row[0].text = m["index"]
        row[1].text = m["title"].split("-")[0]
        row[2].text = d[0]
        row[3].text = d[1]
        row[4].text = f"{d[2]} / {d[3]}"

    doc.add_heading("四、生成方式", 1)
    p(doc, "十张各自独立调用图像生成工具，纯文生图；参考原片未作为图生图或风格迁移输入，也没有把前两套生成图当参考喂回去。"
           "提示词 = 共用系统段（材料/字体/色彩/画法/负向约束）+ 单张角色段 + 纸窗场景段 + 收尾约束段，逐字见下一节。")

    doc.add_heading("五、逐张完整提示词", 1)
    for m in man:
        doc.add_heading(f"{m['index']}｜{m['title']}", 2)
        for para in full_prompt(m["index"]).split("\n\n"):
            p(doc, para, size=9.5)

    doc.add_heading("六、尺寸与验收", 1)
    p(doc, "原生 839–843 × 1866–1875，已近 43:96；逐张居中裁到精确 43:96（单边最多裁 3 像素）→ 688×1536 PNG；"
           "再 3 倍 Lanczos 重采样并轻微锐化 → 2064×4608 JPEG（quality 97、4:4:4）。高清为放大重采样，不宣称原生 4K。"
           "20 个文件逐张断言尺寸，比例误差 0；总预览逐张核对，十张的窗形、朝向、色系互不重复。")

    doc.add_heading("七、文件校验", 1)
    for m in man:
        p(doc, f"{m['small']} | {m['small_size']} | SHA256 {m['small_sha256']}", size=8.5)
        p(doc, f"{m['big']} | {m['big_size']} | {m['big_bytes']} bytes | SHA256 {m['big_sha256']}", size=8.5)

    doc.add_heading("八、交付位置", 1)
    p(doc, "云盘：20261112_V3_原神壁纸_四帖参考重新设计 / 06-纸本档案-窗中光10张_20261212。")
    p(doc, "仓库：分支 arena/7e08a219-xw52xg 下 results/20261212_V3O2/（10 张 2064×4608 + 10 张 688×1536 + 总预览 + 本文档 + manifest），"
           "ZIP 只放云盘。")

    doc.add_heading("九、版权", 1)
    p(doc, "角色与世界观权利归米哈游；画面为 AI 同人插画，仅作风格学习与自用壁纸。风格系统为自建（纸窗＋缝线档案＋单字纸印＋PLATE 编号），"
           "英文文案全部自造，不复用参考帖文案。")

    out = os.path.join(OUT, "20261212_V3O2_纸本档案窗中光_提示词与英文口径.docx")
    doc.save(out)
    print("docx:", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
