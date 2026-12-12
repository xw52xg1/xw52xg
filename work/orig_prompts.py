#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二套「纸本档案 · 淡彩压印」的完整提示词（自有风格系统）。"""

HEAD = (
    "One standalone original mixed-media archive-sheet artwork, extremely tall narrow vertical "
    "composition (roughly 43:96). Original visual system, not a vintage newspaper scrapbook: ground "
    "of thick cotton-rag paper; overlapping trimmed rectangular paper panels, slightly rotated on a "
    "quiet grid, edges cut clean with only a few feathered fibrous deckles; translucent tracing-paper "
    "pockets holding pressed botanical specimens and thin fragments of gold leaf; pale ruled index "
    "cards with hand-stamped archive numbers; a visible linen saddle-stitch thread running down one "
    "edge; a blind letterpress debossed hairline border; soft watercolor blooms and faint tide-stain "
    "rings bleeding out from beneath the paper; a strip of natural linen and a sliver of pale "
    "woodgrain veneer; one small square paper seal stamped with a single Chinese character. "
    "Typography is limited to two elements only: a very small, widely letterspaced sans-serif "
    "archive line (such as \"ARCHIVE 07 / SPECIMEN 03\") and that single character seal. No newspaper "
    "mastheads, no headlines, no postage stamps, no wax seals, no polaroid photos, no pocket watches, "
    "no French handwriting. Palette high-key and quiet: moon white, mist grey-green, rattan yellow, "
    "indigo, warm ivory paper, with a single cinnabar accent; flat soft daylight, gentle layered "
    "shadows, no heavy sepia staining, no strong vignette. The character is anime fan illustration "
    "in Genshin Impact style, drawn as a fine ink line with translucent watercolor wash, visible "
    "linework, pigment pooling softly at the edges, a few small opaque gouache accents, pasted as the "
    "topmost layer. "
)

TAIL = (
    " Framing half-body to knee-up, face between one fifth and one sixth of the frame height so the eyes read at wallpaper size, large expressive eyes with detailed irises and "
    "soft eyelids, fine translucent hair strands, soft daylight rim light. Full bleed to all edges, "
    "no outer frame, no UI, no watermark, no signature, no duplicated figure."
)

PROMPTS = {
    "01": (
        "Furina: pale white-blue hair in long loose waves with one blue streak, a small pale hat tilted "
        "back, a white lace blouse with indigo ribbons, a stage coat falling open, one gloved hand "
        "resting on the paper edge as if she were a specimen pinned by light, seated knee-up on the "
        "archive sheet, chin lifted, looking straight out at the viewer.\n\n"
        "Sheet content: sea glass and a small spiral shell held in a vellum pocket, indigo ink blots "
        "shaped like tide lines, a pressed pale blue flower, a ruled index card, linen strip. Seal "
        "character: 潮. Archive line: \"ARCHIVE 01 / SPECIMEN 03\"."
    ),
    "02": (
        "Navia: long wavy champagne-blonde hair, wide-brimmed brown hat with a brass flower, a cream lace "
        "blouse under a brown plaid corset dress, gloves; half-body, leaning one elbow on a stack of "
        "paper panels, warm confident smile toward the viewer, tilted head.\n\n"
        "Sheet content: a brass gear and a small key in a vellum pocket, a pressed crimson rose, a "
        "sample of brown plaid wool pinned with a brass pin, an index card with a stamped number, "
        "rattan-yellow watercolor bloom. Seal character: 藤. Archive line: \"ARCHIVE 02 / SPECIMEN 11\"."
    ),
    "03": (
        "Zhongli: long dark brown hair tied low, amber-gold eyes, a dark brown and black long coat with "
        "gold ornament and a high collar, gloves; standing three-quarter, one hand behind his back, the "
        "other holding a thin stone slice, calm gaze to the viewer.\n\n"
        "Sheet content: three labelled stone slices on white cards, a leaf of gold, a fine geological "
        "grid drawn in graphite, a strip of dark walnut veneer, an ink wash the colour of wet slate. "
        "Seal character: 岩. Archive line: \"ARCHIVE 03 / SPECIMEN 06\"."
    ),
    "04": (
        "Ganyu: long pale blue hair with small red horns, gold-violet eyes, a white and blue qipao-like "
        "robe with gold trim, a bell at her waist; half-body, seated with a folded fan of pressed "
        "flowers in her lap, gentle downward gaze toward the viewer.\n\n"
        "Sheet content: pressed qingxin flowers on a specimen card, faint blue watercolor dew rings, a "
        "vellum sleeve with a single thin seed pod, an index card, a strip of pale blue silk. Seal "
        "character: 露. Archive line: \"ARCHIVE 04 / SPECIMEN 09\"."
    ),
    "05": (
        "Arlecchino: short white hair with a black fringe, crimson eyes with cross-shaped pupils, a "
        "black tailored suit with dark red lining and a white cravat, black gloves; half-body, seated "
        "sideways on the edge of the sheet, one leg crossed, gazing down at the viewer with cold "
        "composure.\n\n"
        "Sheet content: a black feather under vellum, a crimson thread stitched across a paper band, "
        "one deep red ink stain, a strip of black wool, an index card with a stamped number. Seal "
        "character: 烬. Archive line: \"ARCHIVE 05 / SPECIMEN 02\"."
    ),
    "06": (
        "Mavuika: long flame-red hair with orange-gold ends, sunlit amber eyes, dark red and gold "
        "fighting attire with woven cords, a long coat over one shoulder; standing three-quarter, one "
        "hand on her hip, chin up, warm fearless gaze at the viewer.\n\n"
        "Sheet content: a fragment of woven fibre cloth, gold leaf flakes scattered under vellum, a "
        "rusted iron nail, a warm watercolor bloom spreading like heat haze, a linen strip. Seal "
        "character: 焰. Archive line: \"ARCHIVE 06 / SPECIMEN 14\"."
    ),
    "07": (
        "Kokomi: long pink-blue hair with a fish-fin ornament, violet-blue eyes, a white and blue "
        "shrine-maiden robe with translucent sleeves; half-body, sitting with her knees drawn to one "
        "side, one hand resting palm-up as if holding water, quiet steady gaze at the viewer.\n\n"
        "Sheet content: a hand-drawn sea chart grid in pale indigo, a translucent blue glaze pool, dried "
        "coral and a small shell under vellum, a strip of pale blue silk, an index card. Seal character: "
        "汐. Archive line: \"ARCHIVE 07 / SPECIMEN 21\"."
    ),
    "08": (
        "Kamisato Ayaka: pale blue-white hair in a high ponytail with a dark blue ornament, pale blue "
        "eyes, a white and indigo kimono with silver embroidery and a folding fan; standing "
        "three-quarter, fan half-open at her chest, calm polite gaze toward the viewer.\n\n"
        "Sheet content: a sheet of textured washi with visible fibres, silver leaf flakes, pressed white "
        "plum blossom, a fine snow-crystal drawing in white gouache, a strip of indigo silk. Seal "
        "character: 雪. Archive line: \"ARCHIVE 08 / SPECIMEN 05\"."
    ),
    "09": (
        "Nahida: short pale green-white hair with two long side locks, bright green eyes, a white dress "
        "with green leaf-shaped panels and a small flower crown; sitting cross-legged, a seedling in a "
        "paper cup held in both hands, curious bright gaze at the viewer.\n\n"
        "Sheet content: a herbarium page of small pressed leaves with numbered labels, a lined index "
        "card, pale green watercolor washes, a thin linen thread, a wooden plant label. Seal character: "
        "芽. Archive line: \"ARCHIVE 09 / SPECIMEN 17\"."
    ),
    "10": (
        "Neuvillette: long silver-white hair with blue streaks, pale violet eyes, an indigo-black formal "
        "coat with a high collar and silver trim, white gloves; standing three-quarter, one hand raised "
        "slightly as if sensing rain, serene grave gaze at the viewer.\n\n"
        "Sheet content: a hand-drawn water-current diagram in indigo ink, blue foil fragments under "
        "vellum, a small shell, a pale grey wash like rain on paper, a strip of deep indigo silk. Seal "
        "character: 渊. Archive line: \"ARCHIVE 10 / SPECIMEN 31\"."
    ),
}


def full_prompt(key: str) -> str:
    return HEAD + PROMPTS[key] + TAIL
