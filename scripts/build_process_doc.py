#!/usr/bin/env python3
"""Generate the Chinese end-to-end production record as a formatted DOCX."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SERIES = ROOT / "workflow" / "series.json"
DEFAULT_OUT = ROOT / "deliverables" / "20261212_复古纸艺手记_复刻10张"
INK = "4B3628"
MUTED = "776250"
ACCENT = "8B5E47"
PAPER = "F5EFE3"
RULE = "D5C2A6"


def rgb(hex_color: str) -> RGBColor:
    value = hex_color.lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def set_run_font(run, size: float = 10, bold: bool = False, color: str = INK, latin: str = "Georgia", east_asia: str = "Noto Serif SC") -> None:
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = rgb(color)
    props = run._element.get_or_add_rPr()
    fonts = props.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        props.insert(0, fonts)
    fonts.set(qn("w:ascii"), latin)
    fonts.set(qn("w:hAnsi"), latin)
    fonts.set(qn("w:eastAsia"), east_asia)


def shade_cell(cell, fill: str) -> None:
    props = cell._tc.get_or_add_tcPr()
    shading = props.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        props.append(shading)
    shading.set(qn("w:fill"), fill.lstrip("#"))


def cell_margins(cell, top: int = 90, start: int = 110, bottom: int = 90, end: int = 110) -> None:
    props = cell._tc.get_or_add_tcPr()
    margins = props.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        props.append(margins)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def repeat_table_header(row) -> None:
    props = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    props.append(header)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("—  ")
    set_run_font(run, 8, color=MUTED, latin="DejaVu Sans")
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, end])
    tail = paragraph.add_run("  —")
    set_run_font(tail, 8, color=MUTED, latin="DejaVu Sans")


def add_body(doc: Document, text: str, bold_prefix: str | None = None, size: float = 10, color: str = INK):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(5)
    paragraph.paragraph_format.line_spacing = 1.28
    if bold_prefix and text.startswith(bold_prefix):
        first = paragraph.add_run(bold_prefix)
        set_run_font(first, size, True, color)
        rest = paragraph.add_run(text[len(bold_prefix):])
        set_run_font(rest, size, False, color)
    else:
        run = paragraph.add_run(text)
        set_run_font(run, size, False, color)
    return paragraph


def add_bullet(doc: Document, text: str, size: float = 9.8):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(3)
    paragraph.paragraph_format.line_spacing = 1.2
    set_run_font(paragraph.add_run(text), size, color=INK)
    return paragraph


def add_heading(doc: Document, text: str, level: int = 1):
    paragraph = doc.add_heading(level=level)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    paragraph.paragraph_format.space_after = Pt(6 if level == 1 else 4)
    run = paragraph.add_run(text)
    set_run_font(run, 18 if level == 1 else 12.5, True, INK if level == 1 else ACCENT)
    return paragraph


def add_info_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float], font_size: float = 8.8):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    header = table.rows[0]
    repeat_table_header(header)
    for index, (text, width) in enumerate(zip(headers, widths)):
        cell = header.cells[index]
        cell.width = Inches(width)
        shade_cell(cell, "E6D8C1")
        cell_margins(cell)
        paragraph = cell.paragraphs[0]
        set_run_font(paragraph.add_run(text), font_size, True, INK)
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for index, (text, width) in enumerate(zip(values, widths)):
            cell = cells[index]
            cell.width = Inches(width)
            cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index % 2:
                shade_cell(cell, "FAF6EE")
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.12
            set_run_font(paragraph.add_run(str(text)), font_size, color=INK, latin="DejaVu Sans" if font_size < 8 else "Georgia")
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def image_thumbnail_bytes(path: Path) -> io.BytesIO:
    with Image.open(path) as image:
        thumb = image.convert("RGB").resize((344, 768), Image.Resampling.LANCZOS)
        stream = io.BytesIO()
        thumb.save(stream, "JPEG", quality=89, optimize=True)
    stream.seek(0)
    return stream


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_revision() -> str:
    try:
        commit = subprocess.check_output(["git", "rev-parse", "--short=12", "HEAD"], cwd=ROOT, text=True).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip())
        return f"{commit} ({'工作区有未提交改动' if dirty else 'clean'})"
    except (OSError, subprocess.CalledProcessError):
        return "未读取"


def build_doc(series_path: Path, output: Path) -> Path:
    data = json.loads(series_path.read_text(encoding="utf-8"))
    series = data["series"]
    items = data["items"]
    docs_dir = output / "04_制作记录"
    docs_dir.mkdir(parents=True, exist_ok=True)
    preview_path = output / "03_预览" / f"{series['id']}_总预览10张.jpg"
    manifest_path = docs_dir / "文件清单与校验.csv"
    if not preview_path.exists() or not manifest_path.exists():
        raise FileNotFoundError("Run build_wallpaper_package.py before building the process document")
    with manifest_path.open(encoding="utf-8-sig", newline="") as handle:
        manifest = list(csv.DictReader(handle))
    image_records = [record for record in manifest if record["role"] in {"base_png", "hd_jpeg", "preview"}]

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.62)
    section.bottom_margin = Inches(0.62)
    section.left_margin = Inches(0.66)
    section.right_margin = Inches(0.66)
    section.header_distance = Inches(0.28)
    section.footer_distance = Inches(0.28)

    normal = doc.styles["Normal"]
    normal.font.name = "Georgia"
    normal.font.size = Pt(10)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Serif SC")
    header_p = section.header.paragraphs[0]
    set_run_font(header_p.add_run("复古纸艺手记  ·  全流程制作记录  /  2026.12.12"), 8, color=MUTED)
    add_page_number(section.footer.paragraphs[0])

    # Cover.
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    set_run_font(p.add_run("GENSHIN FAN ART  ·  VINTAGE SCRAPBOOK SERIES"), 8.5, color=MUTED, latin="DejaVu Sans")
    title = doc.add_paragraph()
    title.paragraph_format.space_after = Pt(1)
    set_run_font(title.add_run("复古纸艺手记"), 29, True, INK)
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(8)
    set_run_font(subtitle.add_run("参考原帖复刻 10 张｜原片拆解 · 分镜 · 提示词 · 精修 · 双尺寸 · 质检 · 归档"), 11, color=ACCENT)
    doc.add_picture(str(preview_path), width=Inches(6.45))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover_rows = [
        ["交付内容", "10 张 688×1536 PNG + 10 张 2064×4608 JPG + 总览 + 本记录 + 校验清单"],
        ["参考范围", "仅「01-复古纸艺帖」两张原片；不混入黑金、玻璃花房或钢琴参考"],
        ["制作日期", "2026-12-12"],
        ["源码分支", series["branch"]],
        ["构建版本", git_revision()],
    ]
    add_info_table(doc, ["项目", "说明"], cover_rows, [1.15, 5.65], 8.5)
    doc.add_page_break()

    # 1. Brief and deliverables.
    add_heading(doc, "01  任务界定与交付概览")
    add_body(doc, "本轮任务：参考云盘「20261112_V3_01-复古纸艺帖-原片2张.zip」对应的同一组两张原片，完成 10 张全新《原神》竖屏壁纸及全流程归档。上一版四帖混合结果保留不动，本轮单独建立新目录。")
    add_bullet(doc, "人物配置：甘雨、尼可、芙宁娜、雷电将军、八重神子、刻晴、凝光、申鹤、娜维娅、优菈；10 位角色各 1 张，不重复角色。")
    add_bullet(doc, "统一语言：暖 ivory/sepia 旧纸、水彩动漫人物、欧洲复古旅行手账、撕纸与书信、邮戳、旧照片、干花/植物标本、火漆和蕾丝。")
    add_bullet(doc, "差异化分镜：街角画室、日报花店、歌剧茶室、旧书店、邮局、旅行地图、古董店、雪山标本站、烘焙坊、月下舞会。")
    add_bullet(doc, "原尺寸：688×1536 PNG，严格 43:96；高清尺寸：2064×4608 JPEG，严格 43:96，quality=97、4:4:4、progressive。")
    add_bullet(doc, "真实性说明：高清版由原尺寸以 3× Lanczos 重采样获得，不宣称原生 4K 或新增原生细节。")
    add_bullet(doc, "结果 ZIP 不含参考原片、下载缓存、脚本、字体或 Skill 源码；可复现配置和制作说明随包附带。")

    add_heading(doc, "02  参考来源与隔离原则", 1)
    source_rows = [
        ["云盘参考包", series["reference_drive_zip"], "保持原文件不变，不覆盖"],
        ["公开原帖", f"{series['reference_creator']} / 笔记 {series['reference_note_id']}", series["reference_note_url"]],
        ["原片角色", "甘雨（街角画师）、尼可（旧报花店）", "仅作审美与角色锚点"],
        ["本轮排除", "芙宁娜壁纸帖、黑金绮梦帖、钢琴帖", "避免风格混杂"],
    ]
    add_info_table(doc, ["项目", "来源/范围", "处理"], source_rows, [1.15, 3.45, 2.2], 8.3)
    add_body(doc, "工作区不能直接连接原图 CDN，因此风格目检使用同一公开原帖的 192×341 分析副本；该副本只用于本地读图与生成参考，不进入结果 ZIP，也不替代云盘原始 ZIP。公开源码库不记录用户的云盘文件 ID。")
    doc.add_page_break()

    # 2. Style analysis.
    add_heading(doc, "03  原片视觉拆解与系列规范")
    add_body(doc, "关键判断：参考帖的“纸艺”并不是立体折纸或剪纸雕塑，而是“复古欧洲手账 / 旅行剪贴簿”材质体系与柔和水彩动漫人物的结合。复刻重点是纸张、套色、叙事道具和人物神态，而非机械加统一边框。", bold_prefix="关键判断：")
    style_rows = [
        ["底层纸基", "暖象牙色棉纸/旧报纸、茶渍、水彩晕染、细纸纤维", "避免纯白数码底、塑料质感"],
        ["人物绘制", "大而清晰的眼神、细发丝、柔光、细褐色线稿", "避免脸部过小、油腻高光、僵硬站姿"],
        ["场景关系", "人物坐在画架/桌边或倚窗行动，与场景互动", "避免把人物贴成孤立立牌"],
        ["剪贴层", "明信片、信封、邮戳、车票、乐谱、拍立得、蜡封", "非对称叠放，保留呼吸区"],
        ["植物层", "干花、压花、标本叶、细枝，连接上下构图", "每张绑定一种主植物"],
        ["画幅节奏", "43:96 极长竖幅；面部位于上中段，下部承载故事道具", "顶部留白按锁屏与参考密度平衡"],
    ]
    add_info_table(doc, ["层级", "保留特征", "控制边界"], style_rows, [1.0, 3.3, 2.5], 8.5)
    add_heading(doc, "系列主色", 2)
    palette_rows = [
        ["旧纸象牙", "#F3EAD8", "全组底色"],
        ["茶水褐", "#9A7657", "线稿、木桌、服装"],
        ["酒红火漆", "#793342", "小面积视觉锚点"],
        ["灰蓝/雾紫", "#91A8B8 / #8B789E", "角色个性色，需降饱和"],
        ["标本鼠尾草", "#7B8A70", "叶片与冷色平衡"],
    ]
    add_info_table(doc, ["色彩", "参考色值", "用途"], palette_rows, [1.5, 2.0, 3.3], 8.8)
    add_heading(doc, "文字与瑕疵控制", 2)
    add_body(doc, "不要求画面出现大标题；旧报、书信、乐谱和票面主要作为装饰纹理。AI 生成的小字号印刷/手写内容可能含非语义化微字或个别拼写偏差，不作为可读文案交付。主画面不添加角色名、Logo、水印或现代 UI。")
    doc.add_page_break()

    # 3. Storyboard table.
    add_heading(doc, "04  10 张分镜策划")
    storyboard_rows = []
    for item in items:
        storyboard_rows.append([
            item["number"],
            item["character"],
            item["title"],
            item["concept_en"],
            item["design_note"],
        ])
    add_info_table(doc, ["#", "角色", "中文题名", "英文概念", "分镜与差异化重点"], storyboard_rows, [0.35, 0.85, 1.05, 1.65, 2.9], 8.1)
    add_body(doc, "系列节奏：01–02 直接承接两张参考的角色和材质锚点；03–07 在蓝、紫、粉、金角色色中保持暖纸统一；08 与 10 用克制的冷蓝形成前后呼应；09 以焦糖与蔷薇回到暖色中心。")
    doc.add_page_break()

    # 4. SOP.
    add_heading(doc, "05  全流程 SOP 与实际执行记录")
    sop = [
        ("Step 1｜定位与隔离参考", "从 Google Drive 定位项目根目录、参考 ZIP 与历史制作记录；只选 01 复古纸艺帖。新建独立交付目录，不覆盖 02-重新设计结果-10张。"),
        ("Step 2｜读图与风格拆解", "核对原帖两张图为甘雨和尼可；提炼旧纸、水彩、剪贴、邮戳、植物、火漆六层语言。明确排除立体剪纸、黑金霓虹和钢琴反光。"),
        ("Step 3｜角色与分镜矩阵", "先确定 10 位角色，再为每位指定动作、场景、主植物和三类叙事道具，避免十张同姿势、同边框、只换发色。"),
        ("Step 4｜锚点先行", "先生成甘雨街角速写，打开检查人物占比、纸纹、画笔/调色板和 688×1552 原始输出；确认有效后再批量生成。"),
        ("Step 5｜逐张独立生成", "10 张均独立调用图像生成工具，并挂载真正下载/读取的参考图；每张使用专属场景提示词，同时重复共同材质和负向约束。完整原文见第 06 节。"),
        ("Step 6｜原始文件验证", "10 张原始 PNG 均为 RGB、688×1552，逐张解码 verify；比目标 688×1536 高 16px，为标准上下裁切预留空间。"),
        ("Step 7｜精修与二次取景", "01、07、09、10 经标准版/紧凑版并排目检后采用保比例紧凑取景；其余上下各裁 8px。02 的无关旧人物照片采用同图花卉透视合成进行本地替换。"),
        ("Step 8｜双尺寸导出", "标准版保存无损 PNG；高清版以 Lanczos 放大 3 倍至 2064×4608，JPEG quality=97、subsampling=0（4:4:4）、optimize、progressive。无拉伸、无纯色补边。"),
        ("Step 9｜总览与自动质检", "生成 2500×2400 中文 5×2 总览；逐文件解码，检查像素、格式、数量及 width×96 == height×43；记录文件大小与 SHA-256。"),
        ("Step 10｜打包、云盘与源码", "结果 ZIP 做 CRC testzip，且控制在 100 MiB 上传限制内；云盘上传 10 张高清单图、总览、DOCX 和双尺寸 ZIP。公开 Git 分支只保留脚本、配置与文档，不提交原片、字体或成品大图。"),
    ]
    for title_text, body in sop:
        add_heading(doc, title_text, 2)
        add_body(doc, body, size=9.5)
    add_heading(doc, "关于第 02 张的本地修补", 2)
    add_body(doc, series["generation_note"] + " 具体做法：从第 02 张自身左下玫瑰区域取材，降低饱和度并做暖 sepia 匹配，通过四点透视变换贴入右上角相纸内芯；相纸外框、倾斜角度与金属别针均保留。修补后已放大目检。")
    doc.add_page_break()

    # 5. Per-item prompts and records.
    add_heading(doc, "06  逐张提示词与后期参数")
    add_body(doc, "以下英文为实际提交给图像生成工具的完整提示词，不做省略。每张同时挂载两张参考图；第 02 张以尼可原片为第一张身份参考。")
    doc.add_page_break()
    for item_index, item in enumerate(items):
        add_heading(doc, f"{item['number']}  {item['character']} · {item['title']}")
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        set_run_font(p.add_run(item["concept_en"]), 10, False, MUTED, latin="Georgia")
        table = doc.add_table(rows=1, cols=2)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        left, right = table.rows[0].cells
        left.width = Inches(1.95)
        right.width = Inches(4.85)
        cell_margins(left, 100, 100, 100, 100)
        cell_margins(right, 110, 140, 110, 140)
        base_file = f"01_原尺寸_688x1536/{series['id']}_{item['number']}-{item['character']}-{item['title']}_688x1536.png"
        hd_file = f"02_高清_2064x4608/{series['id']}_{item['number']}-{item['character']}-{item['title']}_2064x4608.jpg"
        picture_p = left.paragraphs[0]
        picture_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        picture_p.add_run().add_picture(image_thumbnail_bytes(output / base_file), width=Inches(1.68))
        details = [
            ("分镜设计", item["design_note"]),
            ("原始输出", f"work/raw/{item['raw_file']}  /  RGB PNG 688×1552"),
            ("后期取景", item["postprocess"]["note"]),
            ("原尺寸文件", base_file),
            ("高清文件", hd_file),
        ]
        right.paragraphs[0].clear()
        for detail_index, (label, value) in enumerate(details):
            paragraph = right.paragraphs[0] if detail_index == 0 else right.add_paragraph()
            paragraph.paragraph_format.space_after = Pt(5)
            paragraph.paragraph_format.line_spacing = 1.16
            set_run_font(paragraph.add_run(label + "\n"), 8.5, True, ACCENT)
            set_run_font(paragraph.add_run(value), 8.3, color=INK, latin="DejaVu Sans" if "文件" in label or "输出" in label else "Georgia")
        palette_p = right.add_paragraph()
        set_run_font(palette_p.add_run("主色  "), 8.5, True, ACCENT)
        set_run_font(palette_p.add_run("  /  ".join(item["palette"])), 8.2, color=MUTED, latin="DejaVu Sans")

        add_heading(doc, "完整生成提示词 / Prompt", 2)
        prompt_table = doc.add_table(rows=1, cols=1)
        prompt_table.style = "Table Grid"
        prompt_cell = prompt_table.cell(0, 0)
        shade_cell(prompt_cell, PAPER)
        cell_margins(prompt_cell, 110, 140, 110, 140)
        prompt_p = prompt_cell.paragraphs[0]
        prompt_p.paragraph_format.line_spacing = 1.03
        prompt_p.paragraph_format.space_after = Pt(0)
        set_run_font(prompt_p.add_run(item["prompt"]), 7.7, color=INK, latin="DejaVu Sans")

        base_record = next(record for record in image_records if record["file"] == base_file)
        hd_record = next(record for record in image_records if record["file"] == hd_file)
        qa_p = doc.add_paragraph()
        qa_p.paragraph_format.space_before = Pt(5)
        qa_p.paragraph_format.space_after = Pt(0)
        set_run_font(qa_p.add_run("验收  "), 8.4, True, ACCENT)
        set_run_font(
            qa_p.add_run(
                f"PASS  |  PNG {base_record['width']}×{base_record['height']}  |  JPG {hd_record['width']}×{hd_record['height']}  |  "
                f"SHA-256 {base_record['sha256'][:12]}… / {hd_record['sha256'][:12]}…"
            ),
            8.1,
            color=MUTED,
            latin="DejaVu Sans",
        )
        if item_index < len(items) - 1:
            doc.add_page_break()
    doc.add_page_break()

    # 6. QA and hashes.
    add_heading(doc, "07  验收结果与质量边界")
    qa_rows = []
    for item in items:
        stem = f"{series['id']}_{item['number']}-{item['character']}-{item['title']}"
        base_record = next(r for r in image_records if r["file"].endswith(f"{stem}_688x1536.png"))
        hd_record = next(r for r in image_records if r["file"].endswith(f"{stem}_2064x4608.jpg"))
        qa_rows.append([
            item["number"] + " " + item["character"],
            f"{base_record['width']}×{base_record['height']}",
            f"{hd_record['width']}×{hd_record['height']}",
            f"{int(base_record['bytes'])/1048576:.2f} / {int(hd_record['bytes'])/1048576:.2f} MiB",
            "PASS",
        ])
    add_info_table(doc, ["作品", "PNG", "JPG", "体积 PNG/JPG", "比例/解码"], qa_rows, [1.2, 1.15, 1.3, 1.75, 1.1], 8.3)
    add_bullet(doc, "已实际打开并查看 10 张首轮图、02 修补细节、01/07/09/10 取景对比以及最终 10 张总览。")
    add_bullet(doc, "主人物无多余人物；02 角落无关旧照片已替换为同画风玫瑰照片。其余小照片均为建筑、街道、山峦或室内空景。")
    add_bullet(doc, "装饰性报纸、书信、票面和标签可能存在微小伪文字或拼写偏差；不属于标题文案，不影响作为壁纸使用。")
    add_bullet(doc, "3× 高清版适合手机高清显示与归档，但重采样不会创造真实新笔触；不宣称原生 4K。")

    add_heading(doc, "图像文件 SHA-256", 2)
    hash_rows = [[record["file"], record["sha256"]] for record in image_records]
    add_info_table(doc, ["相对路径", "SHA-256"], hash_rows, [3.25, 3.55], 6.4)
    add_body(doc, "注：制作参数 JSON、本 DOCX 及全部交付文件的最终哈希以随包 04_制作记录/SHA256SUMS.txt 和 文件清单与校验.csv 为准。", size=8.5, color=MUTED)
    doc.add_page_break()

    # 7. Reproduction and rights.
    add_heading(doc, "08  目录结构、复现命令与归档")
    tree = """20261212_复古纸艺手记_复刻10张/
├─ 01_原尺寸_688x1536/       10 张无损 PNG
├─ 02_高清_2064x4608/        10 张 3× 高清 JPG
├─ 03_预览/                  中文 5×2 总预览
├─ 04_制作记录/              DOCX、制作参数 JSON、CSV、SHA256SUMS
└─ 20261212_复古纸艺手记_10张双尺寸_仅结果.zip"""
    box = doc.add_table(rows=1, cols=1)
    box.style = "Table Grid"
    shade_cell(box.cell(0, 0), PAPER)
    cell_margins(box.cell(0, 0), 130, 160, 130, 160)
    p = box.cell(0, 0).paragraphs[0]
    set_run_font(p.add_run(tree), 8.6, color=INK, latin="DejaVu Sans Mono")
    add_heading(doc, "本地复现", 2)
    commands = """python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_wallpaper_package.py
.venv/bin/python scripts/build_process_doc.py
.venv/bin/python scripts/build_wallpaper_package.py"""
    add_body(doc, commands, size=8.8)
    add_body(doc, "第一步生成双尺寸、总览和初始校验；第二步写入本 DOCX；第三步保留 DOCX，重建确定性图片与总览，更新总清单并生成/校验 ZIP。图像生成环节本身由工具完成，脚本只负责可复现的后期、排版与验收。")
    add_bullet(doc, f"源码分支：{series['branch']}；构建版本：{git_revision()}。")
    add_bullet(doc, "云盘归档位置：项目根目录下新建 03-复古纸艺手记-复刻10张_20261212；原四帖参考和上一版结果不覆盖。")
    add_bullet(doc, "Git 忽略：references/、work/、deliverables/、assets/fonts/、image-search/、.venv/；避免公开仓库出现原片、私有云盘 ID 或大体积成品。")

    add_heading(doc, "09  版权与使用说明")
    add_body(doc, "本系列为受参考帖启发的 AI 同人插画实验，不是《原神》官方作品，也不冒充参考作者原作。角色及相关知识产权归原权利方所有；参考图仅用于审美分析。更换角色、姿势或构图不等于自动消除版权风险。个人壁纸使用之外，如用于商业发布、印刷售卖或授权，请自行确认角色 IP、参考素材及所用生成服务的许可条款。")
    add_body(doc, "字体说明：中文总览使用开源 Noto Serif SC（SIL Open Font License）；字体文件不进入结果 ZIP。", size=8.8, color=MUTED)

    doc_path = docs_dir / f"{series['id']}_全流程制作记录.docx"
    doc.save(doc_path)
    # Validate the produced OpenXML package and reload it.
    import zipfile

    with zipfile.ZipFile(doc_path) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"DOCX package CRC failure: {bad}")
    reloaded = Document(doc_path)
    print(
        f"DOCX: {doc_path} | paragraphs={len(reloaded.paragraphs)} "
        f"tables={len(reloaded.tables)} | size={doc_path.stat().st_size / 1048576:.2f} MiB | sha256={sha256(doc_path)}"
    )
    return doc_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--series", type=Path, default=DEFAULT_SERIES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    build_doc(args.series.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
