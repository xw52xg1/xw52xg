#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第六套「纸本档案 · 窗中光（档案夹版）」任务记录 docx。"""
import json
import os
import sys

from docx import Document
from docx.shared import Pt, RGBColor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig5_prompts import full_prompt  # noqa: E402
from orig5_typeset import TEXT, MATERIALS, CN_NUM  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "20261212_V3O5")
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

    doc.add_heading("纸本档案 · 窗中光（档案夹版）｜整套提示词归档与排版说明", 0)
    p(doc, "纸窗与暖调厚涂不变，图内仍不出现任何文字；右侧那张手撕卡纸加宽到四分之一，并真正当档案卡用："
           "贴上场景小照片、取色卡、方章与文字，卡纸下半留给压花与手撕纸片。第六轮提示词同步归档进 skills/。", italic=True, size=9)

    doc.add_heading("一、这一轮做了什么", 1)
    for line in [
        "修掉“右边只有字”：上一版卡纸上虽然排满版式，但仍以文字为主；这一版让卡纸同时承载实物——"
        "一张从画面里截下来的场景小照片（米色卡边、细线、投影、微旋 2.4°）、三枚从该张画里取色的色卡、朱红方章、材料行与脚注。",
        "卡纸加宽：提示词里写明 about one quarter of the width，出图后整条卡纸从图片边缘一直通到底，留出贴片空间。",
        "分区：上半是“标签区”（表头—照片—竖栏—方章—索引—色卡—材料行—脚注，结束在约 3100px），下半是“标本区”，"
        "用出图时生成的压花、金屑与两张手撕纸片收尾，两区之间一道细分隔线。",
        "十张齐全。排版在 2064×4608 上完成，再降采样出 688×1536，两个尺寸的字完全一致。",
        "提示词归档：六轮完整提示词在 skills/prompts/round1…round6，每轮含 _shared.txt 与 01–10.txt；"
        "另有 skills/README.md 与六份 SKILL.md。",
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
        ("卡纸墨线双框", "—", "外 2px α0.64 / 内 1px α0.28", "rgba(84,66,46,·)", "x 1650–2008，y 786–4400"),
        ("表头", "NotoSerifCJKsc / DejaVuSans", "40 / 字距 14；18 / 5", "rgba(60,49,38,0.92)", "居中 x 1829，基线 846 / 896"),
        ("场景小照片", "—", "画心 276×330，卡边 12，细线 1，投影 60x8，旋转 −2.4°", "—", "顶边 y 958，居中"),
        ("中文竖栏", "NotoSerifCJKsc-Regular", "150 / 逐字步进 214", "#2b2419", "中心 x 1829，首字顶 y 1420"),
        ("英文侧栏（旋转 90°）", "DejaVuSans", "28 / 5", "#3b3128", "x 1688，与竖栏同起 y 1420"),
        ("方章", "NotoSerifCJKsc", "0.72×印面 150", "字 #f4ead8 / 底 #a6332b", "竖栏末字下 56"),
        ("索引 / 色卡", "DejaVuSans / —", "30 / 6；三枚 84px 见方、卡边 6、旋转 ±1.5°", "取色自每张画面", "索引 y 2732；色卡行 y 2806"),
        ("材料行", "NotoSerifCJKsc", "30 / 2", "rgba(60,49,38,0.90)", "居中 y 2952"),
        ("脚注", "NotoSerifCJKsc / DejaVuSans", "52 / 6；22 / 3", "rgba(70,52,34,0.90)", "y 3058 / 3134，上方 3016 分隔线"),
    ]:
        row = t2.add_row().cells
        for i, v in enumerate(row_data):
            row[i].text = v
    p(doc, "实现脚本 work/orig5_typeset.py；文案在 TEXT、材料行在 MATERIALS，色卡由 palette() 从该张画面里取色，换文案只改字典，不必重出图。", size=9.5)

    doc.add_heading("四、生成方式", 1)
    p(doc, "十张各自独立纯文生图；参考原片未作输入，也未把前几套生成图喂回去。提示词 = 共用系统段（材料 + 签条 + 无字约束 + "
           "暖调厚涂画法）+ 单张角色段 + 纸窗场景段 + 收尾段。逐字全文见 skills/prompts/round6-paper-window-file/。")

    doc.add_heading("五、逐张完整提示词", 1)
    for key in sorted(TEXT):
        title, cn, en, seal = TEXT[key]
        doc.add_heading(f"{key}｜{title}　　{cn} / {en}", 2)
        for para in full_prompt(key).split("\n\n"):
            p(doc, para, size=9.3)
        p(doc, f"排版：中文竖栏「{cn}」；英文侧栏「{en}」；方章「{seal}」；材料行「{MATERIALS[key][0]}」；"
               f"索引 {key} / 10；脚注 第{CN_NUM[key]}张；色卡取色自该张画面。", size=9)

    doc.add_heading("六、验收", 1)
    p(doc, "十张齐全：688×1536 PNG 与 2064×4608 JPEG 逐张断言尺寸，43:96 误差 0；原生 838–842 × 1869–1877，"
           "裁切单边最多 3 像素。逐张放大检查：图内无残留文字、竖栏字序正确、英文旋转方向一致、"
           "标签区结束在压花与纸片之上，没有文字压在标本上。")
    p(doc, "版面提示：4 字标题（02 刻晴、03 雷电将军）比方章位置高 214px；色卡、材料行、脚注用固定 y，"
           "十张因此齐整。卡纸宽度在 0.66–0.73 W 之间浮动，版式一律按 0.80–0.97 W 走，不出界。", size=9.5)

    doc.add_heading("七、文件校验（十张）", 1)
    for m in man:
        p(doc, f"{m['small']} | 688x1536 | SHA256 {m['small_sha256']}", size=8.5)
        p(doc, f"{m['big']} | 2064x4608 | {m['big_bytes']} bytes | SHA256 {m['big_sha256']}", size=8.5)

    doc.add_heading("八、提示词归档（skills）", 1)
    p(doc, "skills/README.md：六轮索引与全局出图规格；skills/01…06-*/SKILL.md：每轮的风格、变量轴、负向约束、出图规格、验收清单、"
           "踩过的坑；skills/prompts/round1…round6/：每张一份可直接复制的完整提示词，外加该轮的 _shared.txt。")
    p(doc, "生成器脚本：work/prompts.py（round1）、work/orig_prompts.py（round2）、work/orig2_prompts.py（round3，含英文串审计）、"
           "work/orig3_prompts.py（round4）、work/orig4_prompts.py（round5）、work/orig5_prompts.py（round6）；"
           "导出脚本 work/export_skills_prompts.py。")

    doc.add_heading("九、交付位置", 1)
    p(doc, "云盘：20261112_V3_原神壁纸_四帖参考重新设计 / 09-纸本档案-档案夹版10张_20261212。")
    p(doc, "仓库：分支 arena/7e08a219-xw52xg，results/20261212_V3O5/ 与 skills/。ZIP 只放云盘。")

    doc.add_heading("十、版权与文案口径", 1)
    p(doc, "角色与世界观权利归米哈游；画面为 AI 同人插画，仅作风格学习与自用壁纸。中英文文案全部自写，"
           "不复用参考帖英文（The Daily Chronicle、Good News Today、Art for a Quieter World. 等），"
           "也不与已出各套重复；第一套里那句 A brighter day for a kinder world 属参考帖文案，此后各套均不再使用。")

    out = os.path.join(OUT, "20261212_V3O5_纸本档案档案夹_提示词与排版记录.docx")
    doc.save(out)
    print("docx:", out, os.path.getsize(out))


if __name__ == "__main__":
    main()
