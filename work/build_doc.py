#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成任务记录 docx。"""
import json
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prompts import full_prompt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
man = json.load(open(os.path.join(ROOT, "work", "manifest.json"), encoding="utf-8"))
man = sorted(man, key=lambda m: m["index"])

THEME = {
    "01": ("剧场书简", "坐在剧院化妆台边，单手托腮，正面直视", "靛蓝", "CURTAIN CALL / A brighter day for a kinder world"),
    "02": ("午后茶笺", "花园咖啡座半身，手肘撑桌、下巴轻搭指节", "香槟金", "AFTERNOON TEA / slow afternoons, sweet nothings"),
    "03": ("紫藤长夜", "缘侧三膝以上站姿，持折扇形扇骨于锁骨旁", "深紫", "THE ETERNAL LEDGER / nothing changes, yet everything does"),
    "04": ("神签狐嫁", "坐姿抱枕，一手持绘马一手执笔", "樱粉+朱", "FORTUNE, AS YOU LIKE IT / a little mischief, a little luck"),
    "05": ("夜阑赌局", "俯身桌面，单手推牌，正面近半身", "深海蓝", "NIGHT LEDGER / the house always tells the truth"),
    "06": ("璃月快信", "窗边半转身回眸，手执未拆信", "丁香紫", "LETTERS FROM LIYUE / some letters arrive late, but they arrive"),
    "07": ("初雪朱绳", "石阶坐姿，抱膝托腮，正面平视", "朱红", "THE FIRST SNOW / I learned warmth from the cold"),
    "08": ("鎏金账簿", "侧坐漆凳双腿交叠，执扇与珠算豆", "鎏金", "THE JADE CHAMBER / every number has a story"),
    "09": ("冰上独舞", "站姿三七步，回望过肩，手按剑柄", "冰蓝", "A DANCE IN FROST / vengeance, served cold and quiet"),
    "10": ("晚版胡蝶", "反坐椅背托腮，侧头坏笑，正面近半身", "朱砂", "THE LATE EDITION / everything ends; that is what makes it lovely"),
}


def style_doc(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Open Sans"
    normal.font.size = Pt(10.5)
    for s in ("Heading 1", "Heading 2"):
        f = doc.styles[s].font
        f.color.rgb = RGBColor(0x2C, 0x26, 0x20)
        f.name = "Open Sans"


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
    style_doc(doc)
    doc.add_heading("第 3 版｜01 复古纸艺帖：复刻全流程与任务记录", 0)
    p(doc, "文件夹：20261112_V3_原神壁纸_四帖参考重新设计 / 01-参考原片-四帖分开 / "
           "20261112_V3_01-复古纸艺帖-原片2张 复刻全流程十张", italic=True, size=9)

    doc.add_heading("一、用户要求", 1)
    p(doc, "用户给出云盘路径：I:\\我的云端硬盘\\20261112_V3_原神壁纸_四帖参考重新设计\\01-参考原片-四帖分开\\"
           "20261112_V3_01-复古纸艺帖-原片2张 复刻全流程十张。")
    p(doc, "据此执行：取该帖 2 张参考原片（不重绘、不改字节）→ 逐张拆解其纸张拼贴风格 → 按同一风格复刻 10 张壁纸，"
           "沿用此前固定的 688×1536（43:96）真实尺寸、3 倍重采样 2064×4608 高清、总预览、云盘归档、"
           "提示词与任务记录、GitHub 分支记录，结果图不进源码仓库。")

    doc.add_heading("二、参考原片（4 张中的第 1 帖，实际 2 张）", 1)
    p(doc, "作者：衰小孩的灵感屋　笔记 ID：6b1c2213000000000b005a91　链接：https://xhslink.com/o/8Q3Hzw2E1QO")
    p(doc, "实际文件：01.png（1440×2560，7,806,142 字节）、02.png（1440×2560，7,497,546 字节），"
           "图片解码验证通过；云盘内原文件字节未被覆盖。")
    p(doc, "两图均为人像居中的纵幅：01 为剧院/报社案头场景（金发角色、格纹裙、报纸与信封），"
           "02 为街边画架场景（蓝发角色、画板与调色盘）。共同点是「人物照片被贴进旧纸拼贴里」。")

    doc.add_heading("三、风格拆解（复刻要点）", 1)
    for line in [
        "纸张层：奶油色/茶水染旧纸为主，边缘为手撕毛边（deckled edge），层层叠压且带投影；局部露出布纹、蕾丝、丝绒、格纹呢料。",
        "印刷元素：整版老报纸（粗衬线报头 + 密排小字）、戏剧节目单、茶单、账簿、电报、赛马卡、旧年鉴、邮戳与邮票、火漆印、怀表表盘、植物图版、半调照片。",
        "书写痕迹：褪色墨水手写体英文长句，另有少量竖排毛笔汉字/符纸；字迹略歪、有渗墨。",
        "照片道具：2–3 张白边小照片，用黄铜夹/回形针夹在纸面上，内容是同一角色的其他瞬间（情绪对照）。",
        "色彩：象牙白、米色、茶褐、胡桃木、褪墨灰为主体；每张只允许一个克制的主色点缀（来自角色的发色或主题色），不整体染色。",
        "人物：以上层「剪贴照片」的方式出现，画风是厚涂二次元，面部占比大、眼睛与睫毛细节足、发丝透光；人物侧有暖色轮廓光，纸面偏冷，形成冷暖差。",
        "质感统一：全图叠加纸纤维颗粒与轻微印刷错位（套印不准），边缘轻微暗角，仍保持满版出血，不加外框。",
    ]:
        doc.add_paragraph(line, style="List Bullet")

    doc.add_heading("四、与第 3 版（V3）十张、V4 十一至二十张的关系", 1)
    p(doc, "V3/V4 是「四帖混合参考」画的十张与十一至二十张，人物占画面主导、几乎不带纸艺外框。"
           "本轮是回到第 1 帖单独复刻：把「旧纸拼贴」这件事本身作为画面主体结构，"
           "因此十张都保留报纸/邮票/火漆/手写体等母题，但版式各不相同：")
    p(doc, "01 上部整版节目单压顶、人物坐中；02 三角式茶单+全景桌面；03 竖长条报纸贴左、人物偏右；"
           "04 上部神签与狐面、下部图版；05 上部赛马卡+电报、人物俯身压住中心；06 大面积图版墙、人物靠右窗洞；"
           "07 左上年鉴+右上雪景照、人物坐左下；08 账簿铺满上部、人物侧坐占下半；09 节目单+夜景照、人物纵贯；"
           "10 报头压顶、人物反坐椅背正面近身。", size=10)
    p(doc, "上一版被指出的「人物脸太小、纸框太强、站姿雷同」在本轮的处理：每张人脸高度控制在画幅的 12%–20%；"
           "纸艺只做层叠与局部覆盖，不四边围框；十张里 6 张坐姿、3 张站姿、1 张倚靠，取景从近半身到膝上。")

    doc.add_heading("五、十张清单", 1)
    table = doc.add_table(rows=1, cols=6)
    table.style = "Light Grid Accent 1"
    for i, h in enumerate(["序号", "角色", "主题", "构图/姿态", "主色", "纸面文字"]):
        table.rows[0].cells[i].text = h
    for m in man:
        k = m["index"]
        t = THEME[k]
        row = table.add_row().cells
        row[0].text = k
        row[1].text = m["title"].split("-")[0]
        row[2].text = t[0]
        row[3].text = t[1]
        row[4].text = t[2]
        row[5].text = t[3]

    doc.add_heading("六、生成方式与共同约束", 1)
    p(doc, "10 张各自独立调用图像生成工具，纯文生图，不使用任何一张参考原片作为图生图或风格迁移输入，"
           "也不用上一版生成图作为审美依据；参考原片只用于人工读图后写提示词。")
    p(doc, "共同约束：one standalone collage artwork；extremely tall narrow vertical 43:96；"
           "torn deckled paper layers / masthead / stamps / wax seal / pocket-watch / botanical plate / brass-clipped photo prints；"
           "单一克制主色；半身至膝上景别；大眼与睫毛细节；纸纤维颗粒与套印错位；满版无外框；no UI / no watermark / no signature。")

    doc.add_heading("七、逐张完整提示词", 1)
    for m in man:
        k = m["index"]
        doc.add_heading(f"{k}｜{m['title']}", 2)
        for para in full_prompt(k).split("\n\n"):
            p(doc, para, size=9.5)

    doc.add_heading("八、尺寸与验收", 1)
    p(doc, "生成工具原生输出为 838–841 × 1870–1877，比例已接近 43:96。逐张居中裁切到精确 43:96（单边最多裁 4 像素），"
           "Lanczos 缩放到 688×1536 作为真实尺寸 PNG；再 3 倍 Lanczos 重采样并轻微锐化，输出 2064×4608 JPEG（quality 97、4:4:4）。"
           "高清版为重采样放大，不宣称原生 4K。")
    p(doc, "验收：10 张 PNG 均为 688×1536，10 张 JPEG 均为 2064×4608，43:96 比例误差 0；逐张检查人脸、手指、纸层遮挡与文字乱码；"
           "已实际打开总预览逐张比对版式差异。", size=10)

    doc.add_heading("九、文件校验", 1)
    for m in man:
        p(doc, f"{m['small']} | {m['small_size']} | SHA256 {m['small_sha256']}", size=8.5)
        p(doc, f"{m['big']} | {m['big_size']} | {m['big_bytes']} bytes | SHA256 {m['big_sha256']}", size=8.5)

    doc.add_heading("十、云盘交付结构", 1)
    p(doc, "新建文件夹「04-01复古纸艺帖-复刻10张_20261212」，内含：10 张 2064×4608 高清单图、10 张 688×1536 原尺寸 PNG、"
           "总预览 1 张、本文档、双尺寸结果 ZIP（仅结果，不含参考原片、不含脚本）。参考原片继续留在 01-参考原片-四帖分开 内，不覆盖。")

    doc.add_heading("十一、版权与说明", 1)
    p(doc, "原图权利归原作者（衰小孩的灵感屋）及相关权利人，本次仅作风格学习与自用壁纸，不代表获得商业授权，"
           "也不冒充原作者或官方作品。生成图是 AI 同人插画，不承诺与参考画师相同的画功或像素级复现；"
           "换角色、换姿势不改变同人性质与版权归属。")

    doc.add_heading("十二、GitHub 分支记录", 1)
    p(doc, "仓库 xw52xg1/xw52xg，分支 arena/7e08a219-xw52xg。本轮提交仅含文字记录、提示词与处理脚本说明，"
           "不提交结果图与参考原片；沿用此前「结果不上传源码」的约定。")

    out = os.path.join(ROOT, "out", "20261212_V3R_复古纸艺帖复刻_参考拆解_提示词与任务记录.docx")
    doc.save(out)
    print("docx:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
