#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把每一轮的完整提示词导出到 skills/prompts/，作为可复用的提示词库。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "work"))

import prompts as r1            # noqa: E402  第一轮：复古纸艺复刻
import orig_prompts as r2       # noqa: E402  第二轮：纸本档案 · 淡彩压印
import orig2_prompts as r22     # noqa: E402  第三轮：纸本档案 · 窗中光
import orig3_prompts as r23     # noqa: E402  第四轮：纸本档案 · 窗中光（双语）
import orig4_prompts as r24    # noqa: E402  第五轮：纸本档案 · 窗中光（签条版）
import orig5_prompts as r25    # noqa: E402  第六轮：纸本档案 · 窗中光（档案夹版）

OUT = os.path.join(ROOT, "skills", "prompts")


def write_round(folder, head, tail, prompts, titles, extra=None):
    d = os.path.join(OUT, folder)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + head + "\n\nSHARED TAIL\n===========\n" + tail + "\n")
    for key in sorted(prompts):
        full = head + prompts[key] + tail
        body = f"# {folder} / {key} {titles.get(key, '')}\n\n{full}\n"
        if extra:
            e = extra(key)
            if e:
                body += "\n\n" + e + "\n"
        with open(os.path.join(d, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(body)
    print(f"{folder}: {len(prompts)} 条")


def main():
    os.makedirs(OUT, exist_ok=True)

    r1_titles = {
        "01": "芙宁娜-剧场书简", "02": "娜维娅-午后茶笺", "03": "雷电将军-紫藤长夜",
        "04": "八重神子-神签狐嫁", "05": "夜兰-夜阑赌局", "06": "刻晴-璃月快信",
        "07": "申鹤-初雪朱绳", "08": "凝光-鎏金账簿", "09": "优菈-冰上独舞",
        "10": "胡桃-晚版胡蝶",
    }
    write_round("round1-vintage-paper-collage", r1.HEAD, r1.TAIL, r1.PROMPTS, r1_titles)

    # round2 的 HEAD/TAIL 与逐张文本分开存放
    d2 = os.path.join(OUT, "round2-paper-archive-watercolor")
    os.makedirs(d2, exist_ok=True)
    with open(os.path.join(d2, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + r2.HEAD + "\n\nSHARED TAIL\n===========\n" + r2.TAIL + "\n")
    for key in sorted(r2.PROMPTS):
        with open(os.path.join(d2, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# round2 / {key}\n\n{r2.full_prompt(key)}\n")
    print(f"round2-paper-archive-watercolor: {len(r2.PROMPTS)} 条")

    # round3
    d3 = os.path.join(OUT, "round3-paper-window")
    os.makedirs(d3, exist_ok=True)
    with open(os.path.join(d3, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + r22.HEAD + "\n\nSHARED TAIL\n===========\n" + r22.TAIL + "\n")
    for key in sorted(r22.PROMPTS):
        with open(os.path.join(d3, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# round3 / {key}\n\n{r22.full_prompt(key)}\n")
    print(f"round3-paper-window: {len(r22.PROMPTS)} 条")

    # round4
    d4 = os.path.join(OUT, "round4-paper-window-bilingual")
    os.makedirs(d4, exist_ok=True)
    with open(os.path.join(d4, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + r23.HEAD + "\n\nSHARED TAIL\n===========\n" + r23.TAIL + "\n")
    sys.path.insert(0, os.path.join(ROOT, "work"))
    from orig3_typeset import TEXT  # noqa: E402
    for key in sorted(r23.PROMPTS):
        t = TEXT[key]
        with open(os.path.join(d4, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# round4 / {key} {t[0]}\n\n{r23.full_prompt(key)}\n\n"
                    f"TYPESET\n=======\n中文竖栏：{t[1]}\n英文侧栏：{t[2]}\n纸印单字：{t[3]}\n"
                    f"索引：{key} / 10\n")
    print(f"round4-paper-window-bilingual: {len(r23.PROMPTS)} 条")

    # round5：签条版，图内仍无字，右侧手撕签条 + 材料行
    d5 = os.path.join(OUT, "round5-paper-window-slip")
    os.makedirs(d5, exist_ok=True)
    with open(os.path.join(d5, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + r24.HEAD + "\n\nSHARED TAIL\n===========\n" + r24.TAIL + "\n")
    from orig4_typeset import TEXT as T5, MATERIALS as M5
    for key in sorted(r24.PROMPTS):
        t = T5[key]
        with open(os.path.join(d5, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# round5 / {key} {t[0]}\n\n{r24.full_prompt(key)}\n\n"
                    f"TYPESET\n=======\n中文竖栏：{t[1]}\n英文侧栏：{t[2]}\n纸印单字：{t[3]}\n"
                    f"材料行：{M5[key][0]}（{M5[key][1]}）\n索引：{key} / 10\n")
    print(f"round5-paper-window-slip: {len(r24.PROMPTS)} 条")

    # round6：档案夹版，卡纸加宽到四分之一，贴照片 + 取色卡
    d6 = os.path.join(OUT, "round6-paper-window-file")
    os.makedirs(d6, exist_ok=True)
    with open(os.path.join(d6, "_shared.txt"), "w", encoding="utf-8") as f:
        f.write("SHARED HEAD\n===========\n" + r25.HEAD + "\n\nSHARED TAIL\n===========\n" + r25.TAIL + "\n")
    from orig5_typeset import TEXT as T6, MATERIALS as M6
    for key in sorted(r25.PROMPTS):
        t = T6[key]
        with open(os.path.join(d6, f"{key}.txt"), "w", encoding="utf-8") as f:
            f.write(f"# round6 / {key} {t[0]}\n\n{r25.full_prompt(key)}\n\n"
                    f"TYPESET\n=======\n中文竖栏：{t[1]}\n英文侧栏：{t[2]}\n纸印单字：{t[3]}\n"
                    f"材料行：{M6[key][0]}（{M6[key][1]}）\n"
                    f"贴片：场景小照片（画面 0.25–0.51 W / 0.16–0.32 H 处截取）＋ 三枚取色卡\n"
                    f"索引：{key} / 10\n")
    print(f"round6-paper-window-file: {len(r25.PROMPTS)} 条")


if __name__ == "__main__":
    main()
