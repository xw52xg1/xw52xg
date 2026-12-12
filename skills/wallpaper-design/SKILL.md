# Wallpaper Design Skill — Original Theatrical Paper-Collage Series

## Goal
Create original, high-quality Genshin/Furina-inspired vertical wallpaper artwork using reference images only for character recognition and broad material mood. Never copy source artwork composition, layout, or wording. Any English or Chinese copy must be newly written for the current batch and recorded with the prompts.

## Reference and export requirements
- Current reference: `20261212_V3R_01-芙宁娜-剧场书简_2064x4608.jpg` from Google Drive, folder `04-01复古纸艺帖-复刻10张_20261212`.
- Match the source canvas exactly: **2064 × 4608 px**, aspect ratio **43:96**. Validate final output dimensions with `identify` before packaging.
- Keep face, hands, silhouette, title panel, and core props inside a centered safe area to allow exact-ratio crop/fit from the image model's native portrait size.
- Style direction: theatrical, richly layered handmade-paper collage, torn parchment, dark blue velvet, stage lighting, lace, pressed flowers, wax seals and engraved architecture; polished character illustration remains the focal point.

## Text and originality workflow
- The image model should generate the artwork with a reserved blank parchment title panel and **no generated text**. This avoids malformed or accidentally copied typography.
- Add exact Chinese + English title pairs in a deterministic typography pass after image generation. Every image in a batch must receive distinct original copy; do not reuse the reference's slogans, headings, dates, names, ticket text, or any phrase from earlier batches.
- Check the output visually for accidental pseudo-writing before delivery. If pseudo-writing is prominent, revise/replace the paper prop area or request a new text-free background rather than claiming it is clean.
- Store each round's exact generation prompts and overlay copy under this skill directory: `round-01.md`, `round-02.md`, `round-03.md`, etc.

## Batch log
- Round 1: first ten scrapbook-wallpaper concepts — see `round-01.md`.
- Round 2: revision after composition/ratio/text feedback — see `round-02.md`.
- Round 3: Furina theatre-letter originals at 2064×4608 with distinct bilingual titles — see `round-03.md`.

## Delivery checklist
1. Generate ten separate images, not a grid or contact sheet.
2. Save exact prompt text and the associated bilingual overlay copy.
3. Crop or extend each image to 43:96 without distorting the character; export at 2064×4608.
4. Confirm the Chinese and English lines are unique, correct, and clearly legible; no borrowed source wording.
5. Package the ten JPGs plus prompt log and README, then commit and push only to the active Arena branch when requested.
