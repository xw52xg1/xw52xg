#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四套「纸本档案 · 窗中光 / 双语气质版」：图内不出现任何文字，排版后期用真实字体叠加。

为什么这样：模型渲染中文字形极易崩坏；把文字交回 ImageMagick + Noto Serif CJK 排版，
中英都清楚、可校对、可改文案，并且成为系列统一的版式语言。
"""

HEAD = (
    "One standalone mixed-media archive painting, extremely tall narrow vertical composition "
    "(roughly 43:96). Own visual language — a paper archive with a cut window: ground of warm oat "
    "cotton-rag paper; a torn-open window in the paper reveals a fully painted scene behind it, "
    "which gives real depth; the paper layers sit in front with soft cast shadows; translucent "
    "vellum pockets holding pressed specimens; crumbs of gold leaf; a linen-bound spine with visible "
    "stitching down one edge; small colour swatch strips and a blind-embossed hairline border; a "
    "faint frottage of woodgrain. The paper must carry no lettering of any kind — no headlines, no "
    "labels, no numbers, no stamps, no seal, no signature, no watermark; keep one quiet margin of "
    "plain paper along the outer edge, about one fifth of the width, free of props and gold leaf, "
    "reserved as empty space. Rendering must be warm, rich and luminous: cream and oat paper against "
    "deep umber shadow, one saturated colour story per sheet, directional warm light with soft "
    "falloff, painterly depth and clear tonal contrast. The figure is anime fan illustration in "
    "Genshin Impact style, drawn with a fine ink line, translucent watercolor wash and soft opaque "
    "gouache modelling over the face, hands and key fabric folds, so the portrait reads lush and "
    "dimensional; visible linework kept in hair and cloth; warm rim light against cool shadow; "
    "painted inside the paper window. "
)

TAIL = (
    " Half-body or knee-up framing, face about one fifth of the frame height, large expressive eyes "
    "with detailed irises and soft eyelids, fine translucent hair strands. Full bleed to all edges, "
    "no outer frame, no UI. Leave the reserved margin clean and empty."
)

PROMPTS = {
    "01": (
        "Hu Tao: dark brown twin tails under a black wide-brim hat with a red plum ornament, crimson "
        "flower-shaped pupils, dark brown and red Wangsheng coat with gold trim, a paper butterfly on "
        "one finger; seated on the window ledge, chin on her hand, sideways glance and a sly grin.\n\n"
        "Behind the window: a lamplit night stall of lanterns and paper butterflies, warm vermilion "
        "glow against deep ink-blue night, smoke and drifting sparks.\n\n"
        "Paper layer: pressed plum twig, a folded paper butterfly under vellum, a red silk strip, an "
        "ink stain, stitched linen spine. Colour story: vermilion on ink."
    ),
    "02": (
        "Keqing: long lilac hair in twin tails with a cat-ear shaped hairpin, violet eyes, deep violet "
        "mandarin-collar jacket over cream silk with gold embroidery; standing three-quarter, one hand "
        "raised with a spark of electro light between her fingers, cool confident gaze.\n\n"
        "Behind the window: a rooftop of Liyue at dusk after rain, wet stone glowing violet, distant "
        "lanterns, storm light still flickering in the clouds.\n\n"
        "Paper layer: pressed violet flower, a thin copper coil under vellum, indigo-grey wash, lilac "
        "silk strip, graphite grid. Colour story: lilac on slate."
    ),
    "03": (
        "Raiden Shogun: long deep-violet hair braided over one shoulder, dark indigo kimono with a "
        "purple obi and golden hairpin, a folded fan; standing three-quarter beside the window's "
        "edge, eyes lowered, expression calm and closed.\n\n"
        "Behind the window: a still shrine hall at night with a single sword on a stand, candle "
        "reflections on lacquer, deep plum shadow, one warm light source far back.\n\n"
        "Paper layer: pressed wisteria, a violet glaze pool, gold crumbs, indigo silk strip, stitched "
        "linen spine. Colour story: plum on charcoal."
    ),
    "04": (
        "Yae Miko: voluminous pink hair with two ear-like tufts, violet eyes, white and red shrine "
        "robe with wide sleeves and gold ornaments; seated cross-legged among cushions, holding a "
        "brush, teasing half-smile toward the viewer.\n\n"
        "Behind the window: a shrine corridor at dusk with hanging ema plaques and a paper lantern, "
        "cherry petals drifting, warm rose light with cool shadow at the far end.\n\n"
        "Paper layer: pressed cherry blossom, a red thread stitched through a paper band, salmon wash, "
        "brocade swatch, stitched linen spine. Colour story: rose on ash."
    ),
    "05": (
        "Yelan: short navy bob with a long side lock, teal eyes, dark blue gambler coat over a white "
        "shirt, black gloves, a die at her belt; half-body, leaning one forearm on the window's lower "
        "rim, looking up at the viewer with a cool, appraising half-smile.\n\n"
        "Behind the window: a lamplit private room with a velvet table, scattered cards, a glass of "
        "amber liquor, deep teal shadow and one warm lamp.\n\n"
        "Paper layer: a playing card under vellum, a small blue bottle, teal wash, navy pinstripe "
        "swatch, stitched linen spine. Colour story: teal on umber."
    ),
    "06": (
        "Shenhe: long pure white hair tied with a red cord, pale grey eyes, white and black Adepti "
        "robe with a high collar, red ropes coiled on her arms; seated on the window sill, one knee "
        "up, quiet distant gaze at the viewer.\n\n"
        "Behind the window: a snowbound mountain pass at dusk, a single red talisman fluttering, blue "
        "snow light with one warm distant lamp.\n\n"
        "Paper layer: pressed white plum, a red cord under vellum, cinnabar seal stain, pale wool "
        "swatch, stitched linen spine. Colour story: cinnabar on snow blue."
    ),
    "07": (
        "Ningguang: long white hair pinned up with a jewelled golden hairpin, coral-red eyes, white "
        "and gold qipao with a high slit, golden nail guards; seated sideways on the window ledge, "
        "legs crossed, chin lifted, composed gaze down at the viewer.\n\n"
        "Behind the window: a high golden chamber at night, floating lanterns beyond a terrace, silk "
        "curtains, warm gold against deep lacquer shadow.\n\n"
        "Paper layer: gold leaf crumbs, pressed osmanthus, gold brocade swatch, amber wash, stitched "
        "linen spine. Colour story: gold on lacquer."
    ),
    "08": (
        "Eula: pale ice-blue hair with a dark blue ornament, cold blue eyes, navy and black fencing "
        "coat with silver filigree, a white cravat, one gloved hand on a rapier hilt; standing "
        "three-quarter, head turned back over her shoulder, proud expression.\n\n"
        "Behind the window: a frozen courtyard at night, ice on the fountain, moonlight through "
        "frosted branches, cold blue with one warm window far off.\n\n"
        "Paper layer: pressed blue flower, silver leaf flakes, frost-white gouache marks, navy wool "
        "swatch, stitched linen spine. Colour story: ice blue on slate."
    ),
    "09": (
        "Kamisato Ayato: pale blue-white hair, pale violet eyes, a white and indigo formal robe with "
        "silver trim, a boba cup set aside; standing three-quarter, one hand behind his back, the "
        "other holding a small porcelain cup, faintly amused, composed gaze.\n\n"
        "Behind the window: a quiet pavilion over water in the afternoon, rain rings on the pond, "
        "bamboo shadow on paper screens, cool blue-green with a warm tea light.\n\n"
        "Paper layer: pressed bamboo leaf, a porcelain shard under vellum, pale green wash, indigo "
        "silk strip, stitched linen spine. Colour story: celadon on ink."
    ),
    "10": (
        "Tighnari: dark green-black hair with pale green streaks and long ears, bright green-gold "
        "eyes, a dark green forest ranger outfit with pale green accents, a bow over his shoulder; "
        "half-body, crouched at the window's edge looking out, alert and warm at once.\n\n"
        "Behind the window: a rainforest canopy at dawn, mist between giant leaves, shafts of gold "
        "light, deep green shadow with warm highlights.\n\n"
        "Paper layer: herbarium leaves with small labels, pale green washes, a pressed seed pod, "
        "linen thread, stitched linen spine. Colour story: moss on gold."
    ),
}


def full_prompt(key: str) -> str:
    return HEAD + PROMPTS[key] + TAIL


if __name__ == "__main__":
    for k in sorted(PROMPTS):
        print("=====", k)
        print(full_prompt(k))
