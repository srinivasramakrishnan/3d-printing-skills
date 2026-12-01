---
name: fresiprints-cover-and-caption
description: >
  Creates consistent, grid-safe 9:16 Instagram Reels cover images and hooking IG captions
  for @fresiprints reels following the fresiprints-design-system. Use whenever generating
  or updating a reel cover, writing or rewriting an Instagram caption, or preparing
  reels/reel N/ for posting.
---

# @fresiprints Cover & Caption Maker

Produces cohesive Instagram profile-grid covers and scroll-stopping captions for every `@fresiprints` reel.

**Prerequisite:** Always follow the tokens and rules in `.agents/skills/fresiprints-design-system/SKILL.md`.

---

## Part 1: Consistent 9:16 Cover Image (`fresiprints_reel_N_cover.png`)

1. **Select the Hero Frame:**
   - Extract candidate frames from `reels/reel N/raw/` (prefer crisp full-res frames from `.MOV` or `.HEIC`).
   - Visually inspect candidates to verify:
     - **Zero kid face** (hands-only or toy-only).
     - Dark-pink toy + green knobs are sharp, bright, and fill the upper-middle frame.
     - No motion blur and no burned-in video captions.
2. **Draft the 3-Part Cover Copy:**
   - **Eyebrow pill (4–6 words, ALL CAPS):** The tension/problem (e.g., `NO STORE SELLS DARK PINK TOYS` or `MY 3D-PRINTED TOY FRUSTRATED HER`).
   - **2-line Headline (5–7 words total):** The twist/payoff, with 1–2 words highlighted in `#FF5298` (e.g., `So I 3D-printed` / `her fractions toy`, or `A 10-second fix` / `changed everything`).
   - **Subline:** 3 short metadata tags ending in `@fresiprints` (e.g., `zero CAD  •  built with AI  •  @fresiprints`).
3. **Render with `reel_lib.make_cover(...)`:**
   ```python
   import sys
   sys.path.insert(0, "/Users/srini/Documents/Projects/3d-prints/.agents/skills/fresiprints-reel-maker/scripts")
   import reel_lib

   reel_lib.make_cover(
       src_image="/path/to/clean_hero_frame.jpg",
       out_png="reels/reel N/fresiprints_reel_N_cover.png",
       eyebrow="NO STORE SELLS DARK PINK TOYS",
       headline_line1=[("So I ", "white"), ("3D-printed", "pink")],
       headline_line2=[("her fractions toy", "white")],
       subline="zero CAD  •  built with AI  •  @fresiprints",
   )
   ```
4. **Mandatory Visual Verification:**
   - Open `fresiprints_reel_N_cover.png` with `read_file` and verify:
     - Zero kid face.
     - Eyebrow pill and Headline use the **exact same `Avenir Next Bold` font**.
     - No text overlaps the hero toy or green knobs.
     - `#FF5298` text sits cleanly over the dark-plum scrim (`#120A10`).
     - Both toy and text fit cleanly inside the 3:4 profile grid crop (`Y = 240–1680`).

---

## Part 2: Instagram Caption & Pinned Comment (`caption.txt`)

If the user supplies a draft, preserve their authentic voice while trimming noise; if they don't, generate a fresh caption from the reel's script/timeline.

1. **Structure:**
   - **Line 1 (Hook, <100 chars):** Must land completely before Instagram's `...more` fold. Use escalation, result-first, or curiosity-gap framing.
   - **Body (2 short paragraphs, 1–2 sentences each):** Concrete story beat + why it matters to other parents/makers. Cut filler words.
   - **CTA Line:** Match the exact end-card keyword (e.g., `follow & comment FRACTIONS and i’ll send you the STL files 🍓`).
   - **Hashtags (6–8 tags):** Always start with `#Fresiprints`, followed by `#3DPrintedToys`, `#ToddlerLearning`, and 3–5 reel-specific tags.
2. **Pinned First Comment:**
   - Include a warm, low-friction question to spark replies (e.g., *"what’s the one hyper-specific thing your kid insists on right now?"*).
3. **Save:** Write the final chosen caption + pinned comment to `reels/reel N/caption.txt`.
