---
name: fresiprints-reel-maker
description: >
  Produces 9:16 vertical Instagram Reels / TikTok / YouTube Shorts for @fresiprints
  with consistent dark-pink brand theming, Reels-safe burned-in captions, warm felt-piano
  audio beds, strict child-privacy framing (hands only, never face), and the signature
  @fresiprints end card. Use whenever creating, editing, or re-rendering a @fresiprints
  reel from raw clips in reels/reel N/raw/.
---

# @fresiprints Reel Maker

Standardized production workflow and visual identity for `@fresiprints` 9:16 vertical reels.

## Brand Identity & Visual System

- **Output Spec**: `1080×1920` (9:16 vertical), `30 fps`, H.264 (`libx264`, `crf 17`, `yuv420p`, `+faststart`), AAC `192 kbps`, `48 kHz` stereo.
- **Color Palette**:
  - Brand dark-pink radial gradient: `#DC1E68` (center) → `#7B0D3E` (edge)
  - Caption emphasis highlight: `#FF5298` (vibrant magenta-pink)
  - Hero callout pill fill: `rgba(194, 24, 91, 0.86)` (`#C2185B`)
  - Frosted caption / subtle badge pill: `rgba(14, 12, 16, 0.70)`
  - Green knob brand accent: `#66D976`
  - Soft blush secondary text: `#FFE0EC`
- **Typography** (`/System/Library/Fonts/Avenir Next.ttc`):
  - **Burned-in Captions**: `60 px`, bold (`index=1` or upright `index=0`), 2–4 words per chunk, white text with subtle drop shadow inside a frosted dark rounded pill, key emphasis word(s) highlighted in `#FF5298`.
  - **Safe Zone**: Center captions around `Y = 1360 px` with `≥ 110 px` left/right margins (clear of Instagram/TikTok bottom description and right-side action buttons). Adjust vertically (e.g., `Y = 1060 px` or `Y = 1480 px`) when needed so text never blocks the hero toy/action.
  - **Hero Callout Pills**: `48 px` inside `#C2185B` pill (e.g., `"Four quarters = one whole"`).
  - **Subtle Info Pills**: `34 px` inside frosted dark pill (e.g., `"PLA • filter + purifier on"`, `"now @fresiprints"`).
  - **Signature End Card (`3.0 s`)**: Dark-pink radial gradient (`#DC1E68` → `#7B0D3E`), minimal geometric 4-quarter fraction mark with 4 green knob dots, and the standardized **comment-to-receive CTA** (`cta_keyword`, e.g., `"FRACTIONS"`):
    - Kicker (`38 px` DemiBold `#FFE0EC`): `Want to print this?`
    - Headline (`62 px` Bold `#FFFFFF`): `Follow & comment`
    - Keyword Pill (`64 px` Bold `#FF5298` on dark frosted pill): `'FRACTIONS'`
    - Action line (`44 px` DemiBold `#FFE0EC`): `to receive the STL files`
    - Handle pill (`52 px` Bold `#AD1457` on white pill): `@fresiprints`
  - **Design System & Cover/Caption Suite**: Always follow `.agents/skills/fresiprints-design-system/SKILL.md` for tokens/rules and `.agents/skills/fresiprints-cover-and-caption/SKILL.md` for generating the grid-safe cover (`fresiprints_reel_N_cover.png`) and IG caption (`caption.txt`).

## Non-Negotiable Editorial & Privacy Rules

1. **Zero Kid Face**: NEVER show the child's face (not even chin or side profile) in any frame. Use hands-only, torso+hands, or straight top-down back-of-head shots. Always inspect contact sheets of candidate windows *before* rendering and verify the final rendered reel *after* rendering.
2. **Hard Cuts Only**: No flashy transitions, zooms-between-cuts, or whoosh SFX. (A gentle ~10% slow Ken Burns push-in is permitted on still build-plate photos.)
3. **Pink Dominant**: Favor clips and vertical crops where the dark-pink/magenta prints fill the frame. For landscape screen recordings (`gemini.mov`, `bambu-studio.mov`), crop a crisp `1195×2124` (9:16) window centered on the pink model or readable chat column rather than letterboxing.
4. **Audio Mix**:
   - **Voiceover-led reels** (when a speaking clip exists in `raw/`): Keep the user's real voiceover as the narrative backbone (tightening dead air cleanly), lightly processed (`highpass=85`, gentle compressor). Duck the felt-piano bed low (`0.085`) under speech, lift smoothly (`0.26`) during a breathing payoff beat with natural toy/kid sounds up, and fade out cleanly on the end card (`0.21 → 0.0`).
   - **Faceless / text-led reels** (no speaking clip in `raw/`): Drive the story with crisp burned-in narrative captions + authentic natural toy/kid audio (`0.85–1.05`) + warm felt-piano bed (`0.14` during setup/problem, `0.26` lifting on the solution/payoff, `0.21 → 0.0` fade-out on the end card).

## Production Workflow

1. **Probe & Inspect Raw Assets**:
   - Run `ffprobe` on everything in `reels/reel N/raw/`.
   - Generate timestamped contact sheets for every video and listen to any speech/natural-sound clips.
   - Flag and exclude any clip/window where the child's face or chin enters frame.
2. **Map the Narrative & Hard Cuts**:
   - Structure: **Hook / Problem** → **Iteration / Insight / Solution** → **Payoff (let it breathe with natural sound + piano lift)** → **@fresiprints End Card (`3.0s`)**.
   - Keep visual cuts moving every `2.5–5.5 s`.
3. **Build with `scripts/reel_lib.py`**:
   - Import the shared helpers from `.agents/skills/fresiprints-reel-maker/scripts/reel_lib.py`:
     - `generate_felt_piano(out_wav, duration)` — warm Fmaj7/C/E/Dm9/Bbmaj7 acoustic felt-piano bed.
     - `make_end_card(out_png, ..., cta_keyword="FRACTIONS", cta_action="to receive the STL files")` — brand CTA end card.
     - `make_cover(src_image, out_png, eyebrow, headline_line1, headline_line2, subline)` — consistent 9:16 grid-safe Instagram cover.
     - `replace_end_card(in_mp4, end_png, out_mp4, replace_from_s)` — swap the closing end card while preserving audio.
     - `render_clip(...)` — trims, crops/scales to `1080×1920 @ 30fps`, attaches synced audio.
     - `render_overlays(captions, callouts, total_dur, ov_dir)` — generates transparent PNG overlays + ffmpeg concat manifest.
     - `render_final_reel(base_video, ov_concat, piano_wav, out_path, total_dur, vol_expr)` — composites video, captions, and automated audio mix.
   - Save deliverables to `reels/reel N/`:
     - `fresiprints_reel_N.mp4` (9:16 reel with 3.0s CTA end card)
     - `fresiprints_reel_N_cover.png` (9:16 grid-safe cover)
     - `caption.txt` (hooking IG caption + hashtags + pinned comment)
4. **Mandatory Verification**:
   - Extract a 2-second-interval contact sheet of the rendered MP4 and visually inspect **every frame** for: zero kid face, clean caption safe-zone placement (no overlap with hero toy/knobs), crisp screen crops, and clean CTA end card.
   - Visually inspect `fresiprints_reel_N_cover.png` for zero kid face, consistent `Avenir Next Bold` eyebrow + headline typography, and 3:4 grid-safe framing.
   - Extract and listen to the final mixed audio MP3 to verify levels, natural sound clarity, piano lift, and smooth end-card fade-out.
