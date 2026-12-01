"""Shared @fresiprints 9:16 Reel production helpers."""
import os
import wave
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT_PATH = "/System/Library/Fonts/Avenir Next.ttc"

VF_VERT = f"scale=-2:{H},crop={W}:{H},setsar=1"
VF_SPEECH = f"scale={W}:{H},setsar=1"


def run_ffmpeg(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def generate_felt_piano(out_wav, duration=56.0, sr=48000, seed=42):
    """Synthesize a warm, intimate acoustic felt-piano progression (Fmaj7-C/E-Dm9-Bbmaj7)."""
    n_samples = int(sr * duration)
    left = np.zeros(n_samples, dtype=np.float64)
    right = np.zeros(n_samples, dtype=np.float64)

    def midi_to_freq(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    def add_note(start_s, midi_note, vel=0.5, dur=4.0, pan=0.0):
        i0 = int(start_s * sr)
        n = int(dur * sr)
        if i0 >= len(left):
            return
        n = min(n, len(left) - i0)
        t = np.arange(n, dtype=np.float64) / sr
        f0 = midi_to_freq(midi_note)
        harmonics = [
            (1.0000, 1.00, 0.45),
            (1.0006, 0.35, 0.50),
            (2.0005, 0.42, 1.10),
            (3.0018, 0.14, 2.20),
            (4.0035, 0.05, 3.60),
            (5.0060, 0.018, 5.20),
        ]
        sig = np.zeros(n, dtype=np.float64)
        rng_n = np.random.default_rng(int(start_s * 1000) + midi_note)
        for ratio, amp, decay in harmonics:
            f = f0 * ratio
            if f > 9000:
                continue
            phase = rng_n.uniform(0, 2 * np.pi)
            sig += amp * np.exp(-decay * t) * np.sin(2.0 * np.pi * f * t + phase)

        attack_n = max(1, int(0.018 * sr))
        env_a = np.ones(n, dtype=np.float64)
        env_a[:attack_n] = np.sin(np.linspace(0, np.pi / 2, attack_n)) ** 2
        rel_n = min(n, int(0.35 * sr))
        env_a[-rel_n:] *= np.linspace(1.0, 0.0, rel_n) ** 1.5

        thump_n = min(n, int(0.03 * sr))
        sig[:thump_n] += rng_n.normal(0, 1, thump_n) * np.exp(-np.linspace(0, 14, thump_n)) * 0.018
        sig *= env_a * vel

        pan_val = np.clip(pan + (midi_note - 60) * 0.012, -0.55, 0.55)
        left[i0:i0 + n] += sig * np.cos((pan_val + 1) * np.pi / 4)
        right[i0:i0 + n] += sig * np.sin((pan_val + 1) * np.pi / 4)

    beat = 60.0 / 72.0
    chords = [
        (41, 53, [60, 64, 69, 64]),
        (40, 52, [60, 64, 67, 64]),
        (38, 50, [57, 60, 64, 69]),
        (46, 58, [62, 65, 69, 65]),
    ]
    t = 0.2
    bar_idx = 0
    rng = np.random.default_rng(seed)
    while t < duration - 4.5:
        bass, lh, rh = chords[bar_idx % len(chords)]
        add_note(t + rng.uniform(-0.01, 0.01), bass, vel=0.34, dur=4.2)
        add_note(t + 0.04, lh, vel=0.26, dur=3.8)
        for b, note in enumerate(rh):
            vel = 0.24 + (0.05 if b in (0, 2) else 0.0) + rng.uniform(-0.02, 0.02)
            add_note(t + b * beat + rng.uniform(-0.015, 0.015), note, vel=vel, dur=3.4)
        if bar_idx % 2 == 1:
            sparkle = rh[2] + 12 if bar_idx % 4 == 1 else rh[1] + 12
            add_note(t + 2.5 * beat, sparkle, vel=0.14, dur=3.0)
        t += 4.0 * beat
        bar_idx += 1

    for idx, n_midi in enumerate([41, 53, 60, 64, 69, 72]):
        add_note(t + idx * 0.08, n_midi, vel=0.24, dur=5.0)

    out_l, out_r = left.copy(), right.copy()
    for delay_s, gain in [(0.029, 0.18), (0.047, 0.14), (0.073, 0.11), (0.113, 0.08), (0.167, 0.055), (0.241, 0.035)]:
        d = int(delay_s * sr)
        out_l[d:] += right[:-d] * gain
        out_r[d:] += left[:-d] * gain

    peak = max(np.max(np.abs(out_l)), np.max(np.abs(out_r)), 1e-6)
    scale = 0.5 / peak
    interleaved = np.empty((n_samples * 2,), dtype=np.int16)
    interleaved[0::2] = np.clip(out_l * scale * 32767, -32768, 32767).astype(np.int16)
    interleaved[1::2] = np.clip(out_r * scale * 32767, -32768, 32767).astype(np.int16)

    os.makedirs(os.path.dirname(out_wav), exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(interleaved.tobytes())
    return out_wav


def make_end_card(
    out_png,
    headline_lines=("More dark pink toys", "coming soon"),
    subline="Follow to stay tuned",
    handle="@fresiprints",
    cta_keyword=None,
    cta_action="to receive the STL files",
    kicker="Want to print this?",
):
    """Render the signature @fresiprints dark-pink 9:16 end card.

    When cta_keyword is provided (e.g. 'FRACTIONS'), renders the standardized
    comment-to-receive CTA layout:
      [Geometric 4-quarter mark]
      kicker ("Want to print this?")
      "Follow & comment"
      ['FRACTIONS']  (dark frosted pill with #FF5298 bold text)
      cta_action ("to receive the STL files")
      [@fresiprints]
    """
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.5) / (W * 0.85)
    dy = (yy - H * 0.44) / (H * 0.65)
    dist = np.clip(np.sqrt(dx * dx + dy * dy), 0, 1.3)
    r = np.clip(220 - 102 * (dist ** 1.25), 75, 230).astype(np.uint8)
    g = np.clip(30 - 20 * (dist ** 1.25), 8, 50).astype(np.uint8)
    b = np.clip(104 - 46 * (dist ** 1.25), 40, 120).astype(np.uint8)
    img = Image.fromarray(np.dstack([r, g, b])).convert("RGBA")
    draw = ImageDraw.Draw(img)

    # Geometric 4-quarter fraction mark with green knobs
    cx, cy, s = W // 2, (535 if cta_keyword else 600), 112
    draw.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=22, outline=(255, 255, 255, 255), width=6)
    draw.line([cx - s + 12, cy - s + 12, cx + s - 12, cy + s - 12], fill=(255, 255, 255, 255), width=5)
    draw.line([cx + s - 12, cy - s + 12, cx - s + 12, cy + s - 12], fill=(255, 255, 255, 255), width=5)
    for kx, ky in [(cx, cy - 50), (cx, cy + 50), (cx - 50, cy), (cx + 50, cy)]:
        draw.ellipse([kx - 14, ky - 14, kx + 14, ky + 14], fill=(102, 217, 118, 255))

    font_big = ImageFont.truetype(FONT_PATH, 62, index=0)
    font_kw = ImageFont.truetype(FONT_PATH, 64, index=0)
    font_sub = ImageFont.truetype(FONT_PATH, 44, index=2)
    font_kicker = ImageFont.truetype(FONT_PATH, 38, index=2)
    font_handle = ImageFont.truetype(FONT_PATH, 52, index=0)

    def draw_centered(text, y, font, fill=(255, 255, 255, 255)):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2 - bbox[0], y - bbox[1]), text, font=font, fill=fill)
        return bbox[3] - bbox[1]

    if cta_keyword:
        y_cur = 720
        if kicker:
            draw_centered(kicker, y_cur, font_kicker, (255, 224, 236, 240))
            y_cur += 68

        draw_centered("Follow & comment", y_cur, font_big, (255, 255, 255, 255))
        y_cur += 92

        kw_text = f"'{cta_keyword.strip().strip(chr(39)).strip(chr(34))}'"
        kb = draw.textbbox((0, 0), kw_text, font=font_kw)
        kw, kh = kb[2] - kb[0], kb[3] - kb[1]
        kpx, kpy = 46, 20
        pill_x0 = (W - kw) // 2 - kpx
        pill_y0 = y_cur
        pill_x1 = (W + kw) // 2 + kpx
        pill_y1 = y_cur + kh + kpy * 2
        draw.rounded_rectangle(
            [pill_x0, pill_y0, pill_x1, pill_y1],
            radius=32,
            fill=(18, 10, 16, 155),
            outline=(255, 224, 236, 140),
            width=3,
        )
        draw.text((pill_x0 + kpx - kb[0], pill_y0 + kpy - kb[1]), kw_text, font=font_kw, fill=(255, 82, 152, 255))
        y_cur = pill_y1 + 36

        draw_centered(cta_action, y_cur, font_sub, (255, 224, 236, 255))
        pill_y = y_cur + 135
    else:
        y_cur = 795
        for line in headline_lines:
            draw_centered(line, y_cur, font_big, (255, 255, 255, 255))
            y_cur += 77
        draw_centered(subline, y_cur + 23, font_sub, (255, 224, 236, 255))
        pill_y = y_cur + 156

    bbox = draw.textbbox((0, 0), handle, font=font_handle)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px, py = 62, 24
    draw.rounded_rectangle(
        [(W - tw) // 2 - px, pill_y - py, (W + tw) // 2 + px, pill_y + th + py + 6],
        radius=48,
        fill=(255, 255, 255, 255),
    )
    draw.text(((W - tw) // 2 - bbox[0], pill_y - bbox[1]), handle, font=font_handle, fill=(173, 20, 87, 255))

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    img.convert("RGB").save(out_png)
    return out_png


def make_cover(
    src_image,
    out_png,
    eyebrow,
    headline_line1,
    headline_line2,
    subline="zero CAD  •  built with AI  •  @fresiprints",
    y_offset=0,
    photo_crop_top_ratio=0.0,
):
    """Render a consistent @fresiprints 9:16 Instagram Reels cover (3:4 profile-grid safe).

    eyebrow: str (rendered uppercase in #C2185B pill, Avenir Next Bold)
    headline_line1 / headline_line2: list of (text, color_key) where color_key is 'white' or 'pink'
    subline: str (Avenir Next DemiBold in #FFE0EC)
    """
    from PIL import ImageOps

    img = ImageOps.exif_transpose(Image.open(src_image)).convert("RGB")
    iw, ih = img.size
    if photo_crop_top_ratio > 0:
        cut_y = int(round(ih * photo_crop_top_ratio))
        img = img.crop((0, cut_y, iw, ih))
        iw, ih = img.size

    scale = W / iw
    nw, nh = W, int(round(ih * scale))
    img = img.resize((nw, nh), Image.Resampling.LANCZOS)

    img = ImageEnhance.Contrast(img).enhance(1.06)
    img = ImageEnhance.Color(img).enhance(1.10)
    img = ImageEnhance.Sharpness(img).enhance(1.12)

    canvas = Image.new("RGB", (W, H), (18, 10, 16))
    canvas.paste(img, (0, y_offset))
    bottom_y = y_offset + nh
    if bottom_y < H:
        strip_h = min(160, nh)
        strip = img.crop((0, nh - strip_h, W, nh)).resize((W, H - bottom_y), Image.Resampling.BILINEAR)
        strip = strip.filter(ImageFilter.GaussianBlur(28))
        canvas.paste(strip, (0, bottom_y))

    canvas = canvas.convert("RGBA")

    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(scrim)
    for y in range(H):
        if y >= 1040:
            t = min(1.0, (y - 1040) / 420.0)
            t = t * t * (3 - 2 * t)
            alpha = int(238 * t)
            sdraw.line([(0, y), (W, y)], fill=(18, 10, 16, alpha))
        elif y < 220:
            t = 1.0 - (y / 220.0)
            alpha = int(65 * t * t)
            sdraw.line([(0, y), (W, y)], fill=(18, 10, 16, alpha))

    canvas = Image.alpha_composite(canvas, scrim)
    draw = ImageDraw.Draw(canvas)

    # Same Avenir Next Bold (index=0) for both Eyebrow pill and Headline
    font_pill = ImageFont.truetype(FONT_PATH, 34, index=0)
    font_h1 = ImageFont.truetype(FONT_PATH, 96, index=0)
    font_sub = ImageFont.truetype(FONT_PATH, 38, index=2)

    def text_size(text, font):
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox[2] - bbox[0], bbox[3] - bbox[1], bbox[0], bbox[1]

    # 1. Eyebrow pill
    pill_text = eyebrow.upper()
    pw, ph, pbx, pby = text_size(pill_text, font_pill)
    pad_x, pad_y = 32, 15
    pill_w = pw + pad_x * 2
    pill_h = ph + pad_y * 2
    pill_x = (W - pill_w) // 2
    pill_y = 1188

    shadow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh_draw = ImageDraw.Draw(shadow_layer)
    sh_draw.rounded_rectangle(
        [pill_x, pill_y + 6, pill_x + pill_w, pill_y + pill_h + 6],
        radius=pill_h // 2,
        fill=(0, 0, 0, 130),
    )
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(10))
    canvas = Image.alpha_composite(canvas, shadow_layer)
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle(
        [pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
        radius=pill_h // 2,
        fill=(194, 24, 91, 245),
    )
    draw.text((pill_x + pad_x - pbx, pill_y + pad_y - pby), pill_text, font=font_pill, fill=(255, 255, 255, 255))

    # 2. Big 2-line Headline
    palette = {
        "white": (255, 255, 255, 255),
        "pink": (255, 82, 152, 255),
    }

    def draw_centered_segments(y_top, segments, font):
        total_w = sum(draw.textlength(txt, font=font) for txt, _ in segments)
        x = (W - total_w) / 2.0
        for txt, color_key in segments:
            color = palette.get(color_key, palette["white"])
            draw.text((x + 3, y_top + 5), txt, font=font, fill=(0, 0, 0, 185))
            draw.text((x, y_top), txt, font=font, fill=color)
            x += draw.textlength(txt, font=font)

    draw_centered_segments(1282, headline_line1, font_h1)
    draw_centered_segments(1386, headline_line2, font_h1)

    # 3. Clean subline
    sw, sh, sbx, sby = text_size(subline, font_sub)
    sx = (W - sw) // 2
    sy = 1522
    draw.text((sx + 2, sy + 3), subline, font=font_sub, fill=(0, 0, 0, 160))
    draw.text((sx, sy), subline, font=font_sub, fill=(255, 224, 236, 245))

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    canvas.convert("RGB").save(out_png, "PNG", optimize=True)
    return out_png


def replace_end_card(in_mp4, end_png, out_mp4, replace_from_s):
    """Replace the video from replace_from_s to EOF with end_png while preserving original audio."""
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    run_ffmpeg([
        "ffmpeg", "-y",
        "-i", in_mp4,
        "-loop", "1", "-framerate", str(FPS), "-i", end_png,
        "-filter_complex",
        f"[1:v]scale={W}:{H},setsar=1[card];[0:v][card]overlay=0:0:enable='gte(t,{replace_from_s:.3f})':shortest=1,format=yuv420p[vout]",
        "-map", "[vout]", "-map", "0:a:0",
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "copy",
        out_mp4,
    ])
    return out_mp4


def render_clip(out_mp4, dur, v_in, v_ss, vf, a_in=None, a_ss=0.0, a_gain=1.0, is_still=False):
    """Render a single hard-cut 1080x1920 30fps segment."""
    cmd = ["ffmpeg", "-y"]
    if is_still:
        cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", v_in]
    else:
        cmd += ["-ss", f"{v_ss:.3f}", "-t", f"{dur:.3f}", "-i", v_in]

    if a_in is None:
        cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        af = "anull"
    else:
        cmd += ["-ss", f"{a_ss:.3f}", "-t", f"{dur:.3f}", "-i", a_in]
        af = (
            f"aformat=sample_rates=48000:channel_layouts=stereo,volume={a_gain:.3f},"
            f"afade=t=in:st=0:d=0.04,afade=t=out:st={max(0.0, dur - 0.05):.3f}:d=0.05"
        )

    cmd += [
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", vf, "-af", af,
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{dur:.3f}",
        out_mp4,
    ]
    run_ffmpeg(cmd)
    return out_mp4


def render_overlays(captions, callouts, total_dur, ov_dir, caption_y=1360):
    """Render Reels-safe captions & callout pills to transparent PNGs + ffmpeg concat file.

    captions: list of (t_start, t_end, words_list, highlight_indices_or_int_or_None[, custom_y])
    callouts: list of (t_start, t_end, text, y_pos, style)  # style: 'pill' | 'hero_pill'
    """
    os.makedirs(ov_dir, exist_ok=True)
    font_cap = ImageFont.truetype(FONT_PATH, 58, index=0)   # Crisp upright Bold
    font_pill = ImageFont.truetype(FONT_PATH, 34, index=0)
    font_hero = ImageFont.truetype(FONT_PATH, 46, index=0)

    def draw_frame(t):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        for item in captions:
            cs, ce, words, hi = item[:4]
            cy = item[4] if len(item) > 4 else caption_y
            if cs <= t < ce:
                hi_set = set()
                if isinstance(hi, int):
                    hi_set.add(hi)
                    if hi < len(words) - 1 and words[hi].lower() == "dark" and words[hi + 1].lower().startswith("pink"):
                        hi_set.add(hi + 1)
                elif isinstance(hi, (list, tuple, set)):
                    hi_set.update(hi)

                def measure(wlist):
                    return draw.textbbox((0, 0), " ".join(wlist), font=font_cap)[2]

                if len(words) >= 5 or measure(words) > 840:
                    mid = (len(words) + 1) // 2
                    lines = [(words[:mid], 0), (words[mid:], mid)]
                else:
                    lines = [(words, 0)]

                line_h = 76
                total_h = len(lines) * line_h
                max_w = max(measure(wl) for wl, _ in lines)
                y0 = cy - total_h // 2

                pad_x, pad_y = 36, 20
                draw.rounded_rectangle(
                    [(W - max_w) // 2 - pad_x, y0 - pad_y, (W + max_w) // 2 + pad_x, y0 + total_h + pad_y - 6],
                    radius=28,
                    fill=(14, 12, 16, 182),
                )
                for li, (wl, base_idx) in enumerate(lines):
                    lw = measure(wl)
                    x = (W - lw) // 2
                    y = y0 + li * line_h
                    for wi, word in enumerate(wl):
                        color = (255, 82, 152, 255) if (base_idx + wi) in hi_set else (255, 255, 255, 255)
                        draw.text((x + 2, y + 3), word, font=font_cap, fill=(0, 0, 0, 160))
                        draw.text((x, y), word, font=font_cap, fill=color)
                        x += draw.textbbox((0, 0), word + " ", font=font_cap)[2]
                break

        for os_s, os_e, text, y_pos, style in callouts:
            if os_s <= t < os_e:
                fnt = font_hero if style == "hero_pill" else font_pill
                bbox = draw.textbbox((0, 0), text, font=fnt)
                tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
                px, py = (34, 18) if style == "hero_pill" else (26, 12)
                bg = (194, 24, 91, 222) if style == "hero_pill" else (18, 16, 22, 180)
                draw.rounded_rectangle(
                    [(W - tw) // 2 - px, y_pos - py, (W + tw) // 2 + px, y_pos + th + py + 6],
                    radius=26,
                    fill=bg,
                )
                draw.text(((W - tw) // 2, y_pos), text, font=fnt, fill=(255, 255, 255, 255))

        return img

    events = {0.0, total_dur}
    for item in captions:
        events.add(item[0]); events.add(item[1])
    for os_s, os_e, _, _, _ in callouts:
        events.add(os_s); events.add(os_e)
    sorted_ev = sorted(e for e in events if 0.0 <= e <= total_dur)

    ov_concat = os.path.join(ov_dir, "ov_concat.txt")
    last_png = None
    with open(ov_concat, "w") as fp:
        for i in range(len(sorted_ev) - 1):
            t0, t1 = sorted_ev[i], sorted_ev[i + 1]
            dur = t1 - t0
            if dur <= 0.001:
                continue
            png_path = os.path.join(ov_dir, f"ov_{i:03d}.png")
            draw_frame((t0 + t1) / 2.0).save(png_path)
            fp.write(f"file '{png_path}'\n")
            fp.write(f"duration {dur:.4f}\n")
            last_png = png_path
        if last_png:
            fp.write(f"file '{last_png}'\n")
    return ov_concat


def render_final_reel(base_video, ov_concat, piano_wav, out_path, total_dur, vol_expr):
    """Composite overlays and automated felt-piano bed onto base_video."""
    filter_complex = (
        f"[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[vout];"
        f"[0:a]highpass=f=85,acompressor=threshold=-18dB:ratio=2.2:attack=10:release=120:makeup=1.5dB[nat];"
        f"[2:a]atrim=0:{total_dur:.3f},asetpts=PTS-STARTPTS,lowpass=f=2400,volume='{vol_expr}':eval=frame[piano];"
        f"[nat][piano]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[aout]"
    )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    run_ffmpeg([
        "ffmpeg", "-y",
        "-i", base_video,
        "-f", "concat", "-safe", "0", "-i", ov_concat,
        "-i", piano_wav,
        "-filter_complex", filter_complex,
        "-map", "[vout]", "-map", "[aout]",
        "-r", str(FPS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-t", f"{total_dur:.3f}",
        out_path,
    ])
    return out_path
