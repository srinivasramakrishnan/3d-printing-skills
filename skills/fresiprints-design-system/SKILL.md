---
name: fresiprints-design-system
description: >
  Canonical brand design system for @fresiprints Instagram Reels, covers, end cards,
  scripts, and captions. Defines exact colors, typography, framing/privacy rules,
  grid-safe cover anatomy, comment-CTA end cards, and copywriting voice. Always read
  this before creating or editing any @fresiprints video, cover, script, or caption.
---

# @fresiprints Design System

Single source of truth so every Reel, cover thumbnail, end card, and caption on `@fresiprints` looks unmistakably cohesive on the Instagram profile grid and Reels feed.

---

## 1. Color Tokens

| Token | Hex | RGBA / RGB | Usage |
|---|---|---|---|
| **Brand Gradient Center** | `#DC1E68` | `(220, 30, 104)` | End card radial gradient center |
| **Brand Gradient Edge** | `#7B0D3E` | `(123, 13, 62)` | End card radial gradient edge |
| **Brand Pill Pink** | `#C2185B` | `(194, 24, 91, 245)` | Cover eyebrow pill, in-video hero callout pills |
| **Hook Emphasis Pink** | `#FF5298` | `(255, 82, 152, 255)` | Highlighted hook words on covers & burned-in captions |
| **Green Knob Accent** | `#66D976` | `(102, 217, 118)` | Geometric 4-quarter brand mark knob dots |
| **Blush Secondary** | `#FFE0EC` | `(255, 224, 236, 245)` | Cover sublines, end-card secondary text |
| **Dark Plum Scrim** | `#120A10` | `(18, 10, 16, α)` | Cover bottom gradient scrim, frosted caption pill backing |
| **Pure White** | `#FFFFFF` | `(255, 255, 255, 255)` | Primary headlines, captions, handle pill background |
| **Handle Text Pink** | `#AD1457` | `(173, 20, 87)` | `@fresiprints` text inside white handle pill |

**Color Rules for Hooks & Emphasis:**
- Never put `#FF5298` text directly over bright pink plastic—always place it over the `#120A10` dark-plum scrim (on covers) or frosted dark pill (in video captions) for crisp contrast.
- Highlight **only 1–2 key hook words** per headline or caption chunk in `#FF5298`; keep the rest `#FFFFFF`.

---

## 2. Typography Tokens

**Font Family:** `/System/Library/Fonts/Avenir Next.ttc`

| Element | Weight / TTC Index | Size | Case / Style |
|---|---|---|---|
| **Cover Eyebrow Pill** | `Avenir Next Bold` (`index=0`) | `34 px` | `ALL CAPS`, white on `#C2185B` pill |
| **Cover Headline** | `Avenir Next Bold` (`index=0`) | `96 px` | Sentence case, 2 lines max, `#FFFFFF` + `#FF5298` highlight |
| **Cover Subline** | `Avenir Next DemiBold` (`index=2`) | `38 px` | Lowercase / mixed, `#FFE0EC`, `•`-separated ending with `@fresiprints` |
| **Video Burned-in Captions** | `Avenir Next Bold` (`index=0`) | `58 px` | 2–5 words/chunk, `#FFFFFF` + `#FF5298` emphasis inside dark frosted pill |
| **Video Hero Callout Pill** | `Avenir Next Bold` (`index=0`) | `46 px` | `#FFFFFF` on `#C2185B` pill |
| **Video Info Pill** | `Avenir Next Bold` (`index=0`) | `34 px` | `#FFFFFF` on frosted dark pill |
| **End Card Headline** | `Avenir Next Bold` (`index=0`) | `60 px` | `#FFFFFF`, crisp centered lines |
| **End Card Keyword Pill** | `Avenir Next Bold` (`index=0`) | `60 px` | `'KEYWORD'` in `#FF5298` inside dark frosted pill (`rgba(18,10,16,0.55)`) |
| **End Card Subline** | `Avenir Next DemiBold` (`index=2`) | `42 px` | `#FFE0EC` |
| **End Card Handle Pill** | `Avenir Next Bold` (`index=0`) | `52 px` | `#AD1457` on `#FFFFFF` rounded pill |

> **Rule:** Always use the **exact same weight (`Avenir Next Bold`, `index=0`)** for the Cover Eyebrow Pill and Cover Headline so they read as one unified type system.

---

## 3. Framing, Privacy & Safe Zones

1. **Zero Kid Face (Non-Negotiable):** NEVER show the child's face, chin, or side profile in any video frame or cover image. Use hands-only, torso+hands, or top-down back-of-head framing. Always inspect contact sheets before and after rendering.
2. **Pink-Dominant Composition:** Favor shots where the dark-pink/magenta 3D print fills the visual center. For landscape screen recordings, crop a crisp 9:16 window rather than letterboxing.
3. **Hard Cuts Only:** Move cuts every `2.5–5.5 s`. No flashy transitions or whoosh SFX. Gentle ~10% slow Ken Burns motion is allowed on still photos.
4. **Canvas & Safe Zones (`1080 × 1920`, 9:16):**
   - **Instagram Reels UI Safe Zone:** Keep captions & callouts within `Y = 390–1480` and `≥ 110 px` left/right margins (clear of bottom description and right-side buttons).
   - **Instagram Profile Grid Safe Zone (3:4 center crop):** `Y = 240–1680`. On covers, both the hero toy AND the entire text stack must sit inside `Y = 240–1680` so nothing is clipped on the profile grid.

---

## 4. Cover Image Anatomy (Grid Consistency)

Every Reel cover is generated via `reel_lib.make_cover(...)` at `1080 × 1920`:

1. **Hero Photo (`Y = 0..1440`):** Full-width 3:4 portrait frame (no horizontal cropping that cuts off pieces/hands), subtle contrast (`1.06`), color (`1.10`), and sharpness (`1.12`) boost. Toy + hands must sit cleanly above `Y = 1160`.
2. **Seamless Bottom Scrim:** Soft blurred wood/surface extension below `Y = 1440` covered by a smoothstep `#120A10` scrim starting at `Y = 1040` → `α = 238` by `Y = 1460`, plus a light top vignette (`Y = 0..220`).
3. **Centered Text Stack (`Y = 1188..1560`, 100% inside 3:4 grid crop):**
   - **Eyebrow Pill (`Y = 1188`):** 4–6 uppercase words stating the relatable problem or setup (e.g., `NO STORE SELLS DARK PINK TOYS`).
   - **2-Line Headline (`Y = 1282, 1386`):** 5–7 words total, punchy payoff or twist, with 1–2 words in `#FF5298` (e.g., `So I 3D-printed` / `her fractions toy`).
   - **Subline (`Y = 1522`):** 3 short bullets ending in `@fresiprints` (e.g., `zero CAD  •  built with AI  •  @fresiprints`).

---

## 5. End Card / Last Frame Anatomy (`3.0 s`)

Every Reel closes with a `3.0 s` dark-pink brand end card generated via `reel_lib.make_end_card(...)` with a **comment-to-receive STL CTA**:

1. **Background:** Radial gradient `#DC1E68` → `#7B0D3E`.
2. **Brand Mark (`Y = 520`):** Minimal white rounded square with diagonal X and 4 `#66D976` green knob dots.
3. **CTA Block (`Y = 710..1130`):**
   - **Kicker (optional, `40 px` DemiBold `#FFE0EC`):** e.g., `Want to print this?`
   - **Primary CTA (`60 px` Bold `#FFFFFF`):** `Follow & comment`
   - **Keyword Pill (`60 px` Bold `#FF5298` on dark frosted pill):** e.g., `'FRACTIONS'`
   - **Action Line (`44 px` DemiBold `#FFE0EC`):** `to receive the STL files`
4. **Handle Pill (`Y = 1240`):** White rounded pill with `@fresiprints` in `#AD1457`.

> If a reel has no STL giveaway, omit `cta_keyword` to fall back to the default `More dark pink toys / coming soon` card.

---

## 6. Script & Caption Voice

- **4-Beat Narrative Arc:**
  1. **Hook / Problem (0–4 s):** Hyper-specific, relatable parent or maker tension.
  2. **Twist / Iteration:** Zero CAD + AI design, or a clever real-world shortcut.
  3. **Payoff:** Let the toddler-hands moment breathe with natural toy sounds + felt-piano lift.
  4. **CTA (Last 3.0 s):** Comment keyword to receive STL files.
- **Instagram Caption Rules:**
  - Warm, lowercase, authentic parent-maker voice (use `colour` if matching user's spelling).
  - **Line 1 under 100 characters** so the entire hook reads cleanly before Instagram's `...more` fold.
  - Include the **comment CTA** matching the end card keyword (e.g., `comment FRACTIONS and i’ll send you the STL files 🍓`).
  - **6–8 focused hashtags** starting with `#Fresiprints`.
  - Suggest a **1-line pinned comment** to spark replies without cluttering the caption.
