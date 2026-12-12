#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四套「纸本档案 · 窗中光（双语版）」任务记录 docx。"""
import json
import os
import sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig3_prompts import full_prompt  # noqa: E402
from orig3_typeset import TEXT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "20261212_V3O3")
man = sorted(json.load(open(os.path.join(OUT, "manifest.json"), encoding="utf-8")),
             key=lambda m: m["index"])
SCENE = {
    "01": "灯笼夜摊：暖朱砂光对墨蓝夜、烟与飞屑",
    "02": "雨后黄昏的璃月屋顶：湿石泛紫、远处灯火、云里余电",
    "03": "静夜神社殿堂：刀架、漆面烛影、远后一点暖灯",
    "04": "黄昏神社回廊：绘马与纸灯、飘樱、暖玫瑰光",
    "05": "夜里私人起居室：丝绒桌、纸牌、蓝玻璃瓶、一盏暖灯",
    "06": "黄昏雪山隘口：一面飘动的红符、蓝雪光、远处暖灯",
    "07": "夜里的高阁金殿：露台外的浮灯、纱帘、金对深漆",
    "08": "冰封庭院之夜：喷泉结冰、霜枝间的月光、远处一扇暖窗",
    "09": "午后水上亭台：池面雨圈、纸门竹影、青瓷色光",
    "10": "雨林冠层清晨：巨叶间雾气、金色光柱、苔绿暗部",
}


def p(doc, text, size=None, bold=False, italic=False):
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

    doc.add_heading("纸本档案 · 窗中光（双语版）｜整套提示词归档与排版说明", 0)
    p(doc, "沿用第三套的纸窗与暖调厚涂，图内不出现任何文字；中文竖栏、英文侧栏与朱红纸印由排版层叠加。"
           "同时把四轮提示词全部归档进 skills/。", italic=True, size=9)

    doc.add_heading("一、这一轮做了什么", 1)
    for line in [
        "双语：每张一条中文竖栏（自写五言）+ 一条英文侧栏（自写短句）+ 一枚单字朱印 + nn / 10 索引。",
        "图内无字：提示词明确要求“no lettering of any kind”，并让画面外侧留出约五分之一空纸；文字全部后期排版，中文用思源宋体，英文用 DejaVu Sans，字形不会崩。",
        "排版在 2064×4608 上完成，再降采样出 688×1536，两个尺寸的字完全一致。",
        "十张里已完成 9 张；第 10 张（提纳里）因本轮生成张数触顶（单轮 10 张）顺延，下一轮补齐后更新预览、ZIP 与本记录。",
        "提示词归档：四轮的完整提示词导出到 skills/prompts/round1…round4，每轮含 _shared.txt 与 01–10.txt；"
        "另有 skills/README.md 与四份 SKILL.md 说明复用方法。",
    ]:
        doc.add_paragraph(line, style="List Bullet")

    doc.add_heading("二、十张与文案", 1)
    t = doc.add_table(rows=1, cols=6)
    t.style = "Light Grid Accent 1"
    for i, h in enumerate(["#", "角色", "纸窗后的场景", "中文竖栏", "英文侧栏", "纸印"]):
        t.rows[0].cells[i].text = h
    for key in sorted(TEXT):
        title, cn, en, seal = TEXT[key]
        row = t.add_row().cells
        row[0].text = key
        row[1].text = title.split("-")[0]
        row[2].text = SCENE[key]
        row[3].text = cn
        row[4].text = en
        row[5].text = seal
        if key not in {m["index"] for m in man}:
            for c in row:
                c.text = c.text + "（待补）"

    doc.add_heading("三、排版规格", 1)
    t2 = doc.add_table(rows=1, cols=5)
    t2.style = "Light Grid Accent 1"
    for i, h in enumerate(["元素", "字体", "字号 / 字距", "颜色", "位置（2064×4608 基准）"]):
        t2.rows[0].cells[i].text = h
    for row_data in [
        ("中文竖栏", "NotoSerifCJKsc-Regular", "96 / 逐字步进 116", "#2b2419", "右侧留白，中心 x≈1935，首字 y≈700"),
        ("英文侧栏（旋转 90°）", "DejaVuSans", "27 / 6", "#3b3128", "x≈1792，与中文同起 y≈700"),
        ("纸印", "NotoSerifCJKsc", "0.72×印面", "字 #f4ead8 / 底 #a6332b", "中文末字下方 +40，印面 128×128"),
        ("索引", "DejaVuSans", "26 / 4", "#4a3f33", "纸印下方 +60，nn / 10"),
    ]:
        row = t2.add_row().cells
        for i, v in enumerate(row_data):
            row[i].text = v
    p(doc, "实现脚本 work/orig3_typeset.py；文案数据在 work/orig3_typeset.py 的 TEXT 字典里，换文案只需改这一个字典，不必重出图。", size=9.5)

    doc.add_heading("四、生成方式", 1)
    p(doc, "十张各自独立纯文生图；参考原片未作输入，也未把前几套生成图喂回去。提示词 = 共用系统段（材料 + 无字约束 + 留白 + "
           "暖调厚涂画法）+ 单张角色段 + 纸窗场景段 + 收尾段。逐字全文见 skills/prompts/round4-paper-window-bilingual/。")

    doc.add_heading("五、逐张完整提示词（含待补的第 10 张）", 1)
    for key in sorted(TEXT):
        title, cn, en, seal = TEXT[key]
        doc.add_heading(f"{key}｜{title}　　{cn} / {en}", 2)
        for para in full_prompt(key).split("\n\n"):
            p(doc, para, size=9.3)
        p(doc, f"排版：中文竖栏「{cn}」；英文侧栏「{en}」；纸印「{seal}」；索引 {key} / 10。", size=9)

    doc.add_heading("六、验收", 1)
    p(doc, "已完成 9 张：688×1536 PNG 与 2064×4608 JPEG 逐张断言尺寸，43:96 误差 0；原生 837–853 × 1844–1879，"
           "裁切单边最多 13 像素。逐张放大检查：图内无残留文字、竖栏字序正确、英文旋转方向一致、纸印不压人物。")
    p(doc, "待补：第 10 张（提纳里）——提示词已写好并归档，下一轮生成后排同一套版。", size=9.5)

    doc.add_heading("七、文件校验（已完成 9 张）", 1)
    for m in man:
        p(doc, f"{m['small']} | 688x1536 | SHA256 {m['small_sha256']}", size=8.5)
        p(doc, f"{m['big']} | 2064x4608 | {m['big_bytes']} bytes | SHA256 {m['big_sha256']}", size=8.5)

    doc.add_heading("八、提示词归档（skills）", 1)
    p(doc, "skills/README.md：四轮索引与全局出图规格；skills/01…04-*/SKILL.md：每轮的风格、变量轴、负向约束、出图规格、验收清单、"
           "踩过的坑；skills/prompts/round1…round4/：每张一份可直接复制的完整提示词，外加该轮的 _shared.txt。")
    p(doc, "生成器脚本：work/prompts.py（round1）、work/orig_prompts.py（round2）、work/orig2_prompts.py（round3，含英文串审计）、"
           "work/orig3_prompts.py（round4）；导出脚本 work/export_skills_prompts.py。")

    doc.add_heading("九、交付位置", 1)
    p(doc, "云盘：20261112_V3_原神壁纸_四帖参考重新设计 / 07-纸本档案-双语版10张_20261212。")
    p(doc, "仓库：分支 arena/7e08a219-xw52xg，results/20261212_V3O3/ 与 skills/。ZIP 只放云盘。")

    doc.add_heading("十、版权与文案口径", 1)
    p(doc, "角色与世界观权利归米哈游；画面为 AI 同人插画，仅作风格学习与自用壁纸。中英文文案全部自写，"
           "不复用参考帖英文（The Daily Chronicle、Good News Today、Art for a Quieter World. 等），"
           "也不与前三套重复；第一套里那句 A brighter day for a kinder world 属参考帖文案，此后各套均不再使用。")

    out = os.path.join(OUT, "20261212_V3O3_纸本档案双语_提示词与排版记录.docx")
    doc.save(out)
    print("docx:", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
