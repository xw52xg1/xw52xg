#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三套「纸本档案 · 窗中光」：在第一套的厚实好看与第二套的自有系统之间取长补短。

硬约束：
1) 英文只用自造编号 "PLATE nn / NOTE nn"，不出现任何参考帖的英文；
2) 不使用报纸报头、密排小字栏、邮票、火漆、宝丽来、怀表、花体手写、标语；
3) 画面要比第二套更暖、更厚、更有纵深（纸窗后是完整场景）。
"""

HEAD = (
    "One standalone mixed-media archive painting, extremely tall narrow vertical composition "
    "(roughly 43:96). Own visual language — a paper archive with a cut window, not a newspaper "
    "scrapbook: ground of warm oat cotton-rag paper; a torn-open window in the paper reveals a "
    "fully painted scene behind it, which gives real depth; the paper layers sit in front with soft "
    "cast shadows; translucent vellum pockets holding pressed specimens; crumbs of gold leaf; a "
    "linen-bound spine with visible stitching down one edge; small colour swatch strips and a "
    "blind-embossed hairline border; a faint frottage of woodgrain; one small square paper seal "
    "stamped with a single Chinese character. Typography is limited to one tiny typeset line in "
    "wide letterspacing (such as \"PLATE 03 / NOTE 07\") plus that single seal — nothing else: no "
    "newspaper mastheads, no headlines, no columns of small print, no slogans, no postage stamps, "
    "no wax seals, no polaroids, no pocket watches, no cursive English or French handwriting. "
    "Rendering must be warm, rich and luminous rather than pale: cream and oat paper against deep "
    "umber shadow, one saturated colour story per sheet, directional warm light with soft falloff, "
    "painterly depth and clear tonal contrast. The figure is anime fan illustration in Genshin "
    "Impact style, drawn with a fine ink line, translucent watercolor wash and soft opaque gouache "
    "modelling over the face, hands and key fabric folds, so the portrait reads lush and "
    "dimensional; visible linework kept in hair and cloth; warm rim light against cool shadow; "
    "painted inside the paper window and close to the front paper layer. "
)

TAIL = (
    " Half-body or knee-up framing, face about one fifth of the frame height, large expressive eyes "
    "with detailed irises and soft eyelids, fine translucent hair strands. Full bleed to all edges, "
    "no outer frame, no UI, no watermark, no signature, no duplicated figure."
)

PROMPTS = {
    "01": (
        "Furina: pale white-blue hair in long loose waves with one blue streak, a small indigo hat "
        "tilted back, white lace blouse with indigo ribbons, an open stage coat with gold buttons; "
        "seated on the sill of the paper window, one knee drawn up, chin lifted, looking straight at "
        "the viewer with a proud, slightly wounded smile.\n\n"
        "Behind the window: a warm opera house box at dusk — deep red velvet, gilded balustrade, a "
        "single chandelier, the sea far beyond the tall arched glass; amber light from inside against "
        "indigo evening outside.\n\n"
        "Paper layer: pressed pale-blue blossoms in a vellum pocket, sea glass, gold crumbs, indigo "
        "and sand swatch strips, stitched linen spine. Seal character: 潮. Typeset line: "
        "\"PLATE 01 / NOTE 03\"."
    ),
    "02": (
        "Navia: long wavy champagne-blonde hair, wide-brimmed brown hat with a brass flower, cream lace "
        "blouse under a brown plaid corset dress, gloves; half-body, leaning one elbow on the lower "
        "edge of the paper window, warm confident smile toward the viewer, head tilted.\n\n"
        "Behind the window: a sunlit tea room at four in the afternoon — tall windows with lace "
        "curtains, low table with porcelain, brass lamp, dust in the light beam, deep brown shadow in "
        "the corners; amber and honey tones with one crimson accent.\n\n"
        "Paper layer: pressed crimson rose, a brass gear, plaid wool swatch pinned with a brass pin, "
        "rattan-yellow watercolor pool, stitched linen spine. Seal character: 藤. Typeset line: "
        "\"PLATE 02 / NOTE 11\"."
    ),
    "03": (
        "Zhongli: long dark brown hair tied low, amber-gold eyes, a dark brown and black long coat with "
        "gold ornament and high collar, gloves; standing three-quarter, one hand behind his back, the "
        "other holding a thin stone slice, calm gaze to the viewer.\n\n"
        "Behind the window: a warm stone study at night — carved rock walls, a bronze lamp, scrolls and "
        "a stone table, umber shadow with a single shaft of lamplight; deep brown, bronze and muted "
        "gold.\n\n"
        "Paper layer: three small labelled stone slices, gold leaf, graphite grid, walnut veneer strip, "
        "a dark ink wash. Seal character: 岩. Typeset line: \"PLATE 03 / NOTE 06\"."
    ),
    "04": (
        "Ganyu: long pale blue hair with small red horns, gold-violet eyes, white and blue robe with "
        "gold trim, a bell at her waist; half-body, seated with a folded fan of pressed flowers in her "
        "lap, gentle downward gaze toward the viewer.\n\n"
        "Behind the window: a terrace above the clouds at dawn — pale blue mist, stone balustrade, "
        "distant peaks, cool light with a warm apricot edge on the horizon; deep teal shadow, apricot "
        "highlight.\n\n"
        "Paper layer: pressed qingxin flowers, dew-ring watercolor stains, a vellum sleeve with a seed "
        "pod, pale blue silk strip, stitched linen spine. Seal character: 露. Typeset line: "
        "\"PLATE 04 / NOTE 09\"."
    ),
    "05": (
        "Arlecchino: short white hair with a black fringe, crimson eyes with cross-shaped pupils, a "
        "black tailored suit with dark red lining and white cravat, black gloves; half-body, seated "
        "sideways on the paper window's ledge, one leg crossed, gazing down at the viewer.\n\n"
        "Behind the window: a dark study lit by a fire — black walls, a deep red armchair, a single "
        "black feather drifting, embers in the air; near-black umber with one hot crimson glow.\n\n"
        "Paper layer: a black feather under vellum, crimson thread stitched through a paper band, one "
        "deep red ink stain, black wool swatch, stitched linen spine. Seal character: 烬. Typeset line: "
        "\"PLATE 05 / NOTE 02\"."
    ),
    "06": (
        "Mavuika: long flame-red hair with orange-gold ends, sunlit amber eyes, dark red and gold "
        "fighting attire with woven cords, a long coat over one shoulder; standing three-quarter, one "
        "hand on her hip, chin up, warm fearless gaze at the viewer.\n\n"
        "Behind the window: a forge courtyard at golden hour — stone walls, hanging woven cloth, "
        "sparks rising, heat shimmer; burnt orange, rust and gold against deep umber shadow.\n\n"
        "Paper layer: woven fibre fragment, gold-leaf flakes, a rusted nail, a heat-haze watercolor "
        "bloom, linen strip. Seal character: 焰. Typeset line: \"PLATE 06 / NOTE 14\"."
    ),
    "07": (
        "Kokomi: long pink-blue hair with a fish-fin ornament, violet-blue eyes, a white and blue "
        "shrine-maiden robe with translucent sleeves; half-body, seated with knees drawn to one side, "
        "one hand palm-up as if holding water, quiet steady gaze at the viewer.\n\n"
        "Behind the window: a submerged shrine hall — columns of light through water, drifting "
        "jellyfish, blue-green glow with warm lantern points; deep teal shadow, pale aqua light.\n\n"
        "Paper layer: a hand-drawn sea-chart grid in indigo, blue glaze pool, dried coral and a shell "
        "under vellum, pale blue silk strip. Seal character: 汐. Typeset line: \"PLATE 07 / NOTE 21\"."
    ),
    "08": (
        "Kamisato Ayaka: pale blue-white hair in a high ponytail with a dark blue ornament, pale blue "
        "eyes, white and indigo kimono with silver embroidery and a folding fan; standing "
        "three-quarter, fan half-open at her chest, calm polite gaze toward the viewer.\n\n"
        "Behind the window: a snowy tea house veranda at night — shoji screens, a stone lantern, "
        "falling snow caught in warm lamplight; cold indigo shadow with warm amber pools.\n\n"
        "Paper layer: textured washi with visible fibres, silver leaf flakes, pressed white plum "
        "blossom, a white-gouache snow crystal, indigo silk strip. Seal character: 雪. Typeset line: "
        "\"PLATE 08 / NOTE 05\"."
    ),
    "09": (
        "Nahida: short pale green-white hair with two long side locks, bright green eyes, white dress "
        "with leaf-shaped panels and a small flower crown; sitting cross-legged, a seedling in a paper "
        "cup held in both hands, curious bright gaze at the viewer.\n\n"
        "Behind the window: a glass conservatory in the afternoon — iron frames, hanging planters, "
        "sunlight through leaves, warm mossy shadow with gold highlights.\n\n"
        "Paper layer: herbarium page of small pressed leaves with numbered labels, pale green washes, "
        "linen thread, wooden plant label. Seal character: 芽. Typeset line: \"PLATE 09 / NOTE 17\"."
    ),
    "10": (
        "Neuvillette: long silver-white hair with blue streaks, pale violet eyes, an indigo-black "
        "formal coat with high collar and silver trim, white gloves; standing three-quarter, one hand "
        "raised slightly as if sensing rain, serene grave gaze at the viewer.\n\n"
        "Behind the window: a rain-streaked study at dusk — tall windows, water running down the "
        "glass, blue hour light with a single warm desk lamp; deep indigo shadow, silver highlights.\n\n"
        "Paper layer: hand-drawn water-current diagram in indigo ink, blue foil under vellum, a small "
        "shell, grey rain wash, deep indigo silk strip. Seal character: 渊. Typeset line: "
        "\"PLATE 10 / NOTE 31\"."
    ),
}


def full_prompt(key: str) -> str:
    return HEAD + PROMPTS[key] + TAIL


# 参考帖（01 复古纸艺帖）画面中可见的英文，本套一律不复用，也用于自动校验
REFERENCE_STRINGS = [
    "the daily chronicle",
    "a brighter day for a kinder world",
    "a story for every wanderer",
    "newspapers books magazines postcards",
    "news flowers people and gentle days",
    "read discover belong",
    "good news today",
    "same sun still beautiful",
    "art for a quieter world",
    "brushstrokes capture the warmth",
    "some places stay in the heart",
    "to the brighter tomorrow",
]

# 前两套用过的英文，本套也不重复
PREVIOUS_STRINGS = [
    "curtain call", "afternoon tea", "slow afternoons", "the eternal ledger", "night ledger",
    "fortune as you like it", "letters from liyue", "the first snow", "the jade chamber",
    "a dance in frost", "the late edition", "archive", "specimen",
]


def audit():
    """校验本套提示词里出现的英文串没有命中参考帖/前两套的句子。"""
    keys = sorted(PROMPTS)
    text = " ".join(full_prompt(k) for k in keys).lower()
    banned = REFERENCE_STRINGS + PREVIOUS_STRINGS
    hits = [b for b in banned if b in text]
    return hits


if __name__ == "__main__":
    hits = audit()
    print("命中禁用英文：", hits if hits else "无")
    for k in sorted(PROMPTS):
        print("=====", k)
        print(full_prompt(k))
