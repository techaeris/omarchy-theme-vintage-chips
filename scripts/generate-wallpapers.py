#!/usr/bin/env python3
"""Generate all 16 native 2880x1800 (16:10) aged Polaroid framed WebP wallpapers
for the "VINTAGE CHIPS" (`vintage-chips`) Omarchy 4.6+ light theme.

Architecture:
  - Strict aspect-ratio containment: zero cropping, zero stretching, and zero
    distortion of all 16 curated vintage computer photographs.
  - Background Desk Canvas: Warm yellowed vintage-computer beige/cream (#e5dac2)
    with subtle #d6c8ab matte ABS plastic micro-texture, very faint technical
    blueprint grid lines, gentle vignette, beveled outer drafting border,
    machined corner screws & cooling vent slots, classic 6-color Macintosh /
    Commodore rainbow accent stripe, and subtle bottom-right `BUILT BY TECHAERIS`
    watermark.
  - Aged Polaroid Instant Photo Mount:
      * Warm aged off-white photographic paper (#f2ede0 yellowing subtly toward
        #e3dac6 along outer edges) with fine paper grain, even top/left/right
        margins, and a classic taller bottom chin (~3.3x side border).
      * Subtle 1980s film pass on the photo itself: warm highlight cast, tiny
        lift to the blacks/fade, fine analog film grain, gentle corner vignette,
        and a crisp recessed inner photo-well shadow.
      * Chin caption stamped in faded dark charcoal-sepia ink (#3b352c):
        `PLATE 01 — <NAME>` through `PLATE 16 — <NAME>`, subtle subtitle,
        micro `VINTAGE CHIPS` mark, and classic rainbow micro-bar.
      * Subtle alternating organic tilt (-1.8deg to +1.8deg) with a natural
        two-layer soft drop shadow onto the vintage cream desk underneath.
  - Smart Aspect Handling:
      * Landscape plates: Centered Polaroid print on the vintage cream desk.
      * Portrait & Square plates (aspect <= 1.15): Taller Polaroid frame cleanly
        flanked on the cream desk by:
          - Left Flank: Minimalist vertical spec-card strip (`01 / 16` – `16 / 16`,
            machine/plate name, subtitle, `VINTAGE CHIPS`).
          - Right Flank: Subtle low-contrast hardware line-art emblem
            (alternating 3.5" floppy disk, retro chassis louver vents, or
            8-bit DIP-40 chip outline).
  - Output: 2880x1800 WebP (-quality 82, stripped metadata) in `backgrounds/`
    plus 720x450 README gallery thumbnails in `assets/`.

License Notice:
  This script and its generated framing overlays are MIT-licensed. The MIT
  License does NOT apply to the 16 curated source photographs/wallpapers
  (see CREDITS.md).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import subprocess
import xml.sax.saxutils as sax
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter, ImageOps

WIDTH = 2880
HEIGHT = 1800

# Vintage Cream / Matte ABS Desk Palette
CREAM_BASE = (229, 218, 194)     # #e5dac2 Aged Vintage Cream
PUTTY_EDGE = (214, 200, 171)     # #d6c8ab Matte ABS Putty Vignette
IVORY_LIFT = (237, 229, 211)     # #ede5d3 Subtle Matte Center Lift

# Aged Polaroid Paper Palette
PAPER_CENTER = (242, 237, 224)   # #f2ede0 Aged Off-White Photographic Paper
PAPER_EDGE = (227, 218, 198)     # #e3dac6 Yellowed Perimeter Aging

BEZEL_LIGHT = "#f2ead8"
BEZEL_MID = "#a3967e"
BEZEL_DARK = "#6f6554"
ESPRESSO_HEX = "#2a2620"
CHIN_INK_HEX = "#3b352c"
CHIN_SUB_HEX = "#695f51"
TAUPE_HEX = "#6a6255"
WATERMARK_HEX = "#595043"
PUTTY_HEX = "#d6c8ab"
CREAM_HEX = "#e5dac2"

RAINBOW_STOPS = [
    "#61bb46",  # Classic Apple Green
    "#fdb827",  # Classic Apple Yellow
    "#f5821f",  # Classic Apple Orange
    "#e03a3e",  # Classic Apple Red
    "#963d97",  # Classic Apple Purple
    "#009ddc",  # Classic Apple / Commodore Blue
]


@dataclass(frozen=True)
class PlateSpec:
    num: int
    source_file: str
    slug: str
    title: str
    subtitle: str
    motif: str     # "floppy" | "vents" | "chip"
    tilt_deg: float  # Subtle organic tilt in [-1.8, +1.8]


PLATES: list[PlateSpec] = [
    PlateSpec(1,  "dan-counsell-BTYss0CHM2w-unsplash.jpg",     "01-commodore-amiga-1200",       "COMMODORE AMIGA 1200",       "BOMB JACK • 1084S MONITOR",         "floppy", -1.45),
    PlateSpec(2,  "jason-leung-VeUSCLJrLf4-unsplash.jpg",      "02-macintosh-128k-1984",        "MACINTOSH 128K (1984)",      "APPLE PERSONAL COMPUTER • 68000",   "floppy",  1.55),
    PlateSpec(3,  "museums-victoria-HFo5k0rnoDo-unsplash.jpg", "03-apple-lisa-workstation",     "APPLE LISA WORKSTATION",     "GUI PIONEER • CUPERTINO 1983",      "vents",  -1.20),
    PlateSpec(4,  "marissa-lewis-B5BTFxsZ92M-unsplash.jpg",    "04-macintosh-classic-badge",    "MACINTOSH CLASSIC BADGE",    "SIX-COLOR RAINBOW EMBLEM",          "chip",    1.40),
    PlateSpec(5,  "lorenzo-herrera-yP89apz2TAA-unsplash.jpg",  "05-commodore-pet-cbm",          "COMMODORE PET CBM",          "MOS 6502 • ALL-IN-ONE TERMINAL",    "chip",   -1.65),
    PlateSpec(6,  "bert-b-Zd6PL6PSW5E-unsplash.jpg",           "06-beige-crt-workstation",      "BEIGE CRT WORKSTATION",      "5.25\" FLOPPY STACK & MONITOR",     "vents",   1.30),
    PlateSpec(7,  "matt-benson-rvfm_b1C6lc-unsplash.jpg",      "07-macintosh-se-chassis",       "MACINTOSH SE CHASSIS",       "SYSTEM EXPANSION • DUAL DRIVE",     "floppy", -1.35),
    PlateSpec(8,  "niklas-konig-1cTFuvI14J4-unsplash.jpg",     "08-robotron-1715-terminal",     "ROBOTRON 1715 TERMINAL",     "DUAL 5.25\" DRIVE • U880 CPU",      "floppy",  1.75),
    PlateSpec(9,  "theo-QZePhoGqD7w-unsplash.jpg",             "09-green-phosphor-apple-ii",    "GREEN PHOSPHOR APPLE II",    "CRT MATRIX • 8-BIT ARCHITECTURE",   "chip",   -1.30),
    PlateSpec(10, "marissa-lewis-PoL7eR-p4Z0-unsplash.jpg",    "10-macintosh-classic-study",    "MACINTOSH CLASSIC STUDY",    "WARM PLATINUM DESK PROFILE",        "vents",   1.50),
    PlateSpec(11, "tomas-martinez-9ah3OEzPSXI-unsplash.jpg",   "11-retro-mac-studio",           "RETRO MAC STUDIO",           "BLUE CRT GLOW • EXTERNAL DRIVE",    "floppy", -1.60),
    PlateSpec(12, "ivan-prokhorov-wEs7LdRoKus-unsplash.jpg",   "12-macintosh-desk-setup",       "MACINTOSH DESK SETUP",       "SYSTEM 6 DESKTOP WORKBENCH",        "chip",    1.45),
    PlateSpec(13, "scarbor-siu-GxDkmNVDnhY-unsplash.jpg",      "13-macintosh-classic-ii",       "MACINTOSH CLASSIC II",       "MOTOROLA 68030 • COMPACT MAC",      "vents",  -1.15),
    PlateSpec(14, "melvin-lauber-E1ZWQdhHO1w-unsplash.jpg",    "14-macintosh-classic-monolith", "MACINTOSH CLASSIC MONOLITH", "FRONT ELEVATION • PLATINUM ABS",    "floppy",  1.70),
    PlateSpec(15, "callum-mullin-J1yATCIy4PQ-unsplash.jpg",    "15-noir-microcomputer",         "NOIR MICROCOMPUTER",         "CHIAROSCURO CRT PROFILE",           "vents",  -1.50),
    PlateSpec(16, "yuheng-ouyang-okgMMgpliIk-unsplash.jpg",    "16-ibm-pc-5150-desk",           "IBM PC 5150 DESK",           "INTEL 8088 • MODEL F KEYBOARD",     "chip",    1.25),
]


def build_vintage_canvas() -> Image.Image:
    """Create the 2880x1800 warm yellowed vintage-computer beige/cream (#e5dac2)
    desk canvas with #d6c8ab matte ABS plastic texture, subtle vignette, and
    faint technical blueprint grid lines."""
    yy, xx = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    nx = (xx - WIDTH * 0.5) / (WIDTH * 0.5)
    ny = (yy - HEIGHT * 0.5) / (HEIGHT * 0.5)

    dist = np.sqrt((nx * 0.92) ** 2 + (ny * 1.02) ** 2)
    t = np.clip(dist / 1.18, 0.0, 1.0)
    t_smooth = t * t * (3.0 - 2.0 * t)
    halo = np.exp(-((nx * 1.05) ** 2 + (ny * 1.10) ** 2) * 1.35)

    base = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
    for c in range(3):
        mid = CREAM_BASE[c] * (1.0 - t_smooth) + PUTTY_EDGE[c] * t_smooth
        lifted = mid + (IVORY_LIFT[c] - CREAM_BASE[c]) * halo * 0.55
        base[:, :, c] = lifted

    rng = np.random.default_rng(1984)
    grain = rng.normal(0.0, 1.55, (HEIGHT, WIDTH, 1)).astype(np.float32)
    abs_pebble = (np.sin(xx * 0.31) * np.cos(yy * 0.29) * 0.65)[:, :, None]

    minor_grid = (((xx.astype(np.int32) % 40) == 0) | ((yy.astype(np.int32) % 40) == 0)).astype(np.float32)
    major_grid = (((xx.astype(np.int32) % 120) == 0) | ((yy.astype(np.int32) % 120) == 0)).astype(np.float32)
    grid_darken = (minor_grid * 2.2 + major_grid * 3.8)[:, :, None]

    rgb = np.clip(base + grain + abs_pebble - grid_darken, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB").convert("RGBA")


def apply_polaroid_film_pass(photo: Image.Image, seed: int) -> Image.Image:
    """Apply a subtle 1980s Polaroid film pass without losing crisp detail:
    - Tiny lift to the blacks/fade (soft analog toe)
    - Subtle warm highlight cast (classic SX-70 / 600 warmth)
    - Gentle corner vignette
    - Fine analog film grain
    """
    arr = np.asarray(photo.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape

    # 1. Soft lifted blacks & gentle analog fade (preserves crisp midtone detail)
    arr = arr * 0.945 + 10.5

    # 2. Subtle warm highlight cast (slightly richer cream highlights, cooler deep shadows slightly warmed)
    norm = np.clip(arr / 255.0, 0.0, 1.0)
    hi_weight = norm * norm  # stronger in upper midtones/highlights
    arr[:, :, 0] += hi_weight[:, :, 0] * 7.5 + 1.5   # gentle warm red lift
    arr[:, :, 1] += hi_weight[:, :, 1] * 3.8 + 0.5   # subtle golden green
    arr[:, :, 2] -= hi_weight[:, :, 2] * 5.8         # soften clinical blue in highlights

    # 3. Gentle corner vignette (~11% max falloff at extreme corners)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    r2 = nx * nx + ny * ny
    vig = 1.0 - np.clip((r2 - 0.55) * 0.115, 0.0, 0.14)
    arr *= vig[:, :, None]

    # 4. Fine analog film grain
    rng = np.random.default_rng(1980 + seed * 37)
    luma_grain = rng.normal(0.0, 2.35, (h, w, 1)).astype(np.float32)
    chroma_grain = rng.normal(0.0, 0.65, (h, w, 3)).astype(np.float32)
    arr += luma_grain + chroma_grain

    rgb = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB").convert("RGBA")


def build_polaroid_paper(card_w: int, card_h: int, seed: int) -> Image.Image:
    """Create the warm aged off-white Polaroid photographic paper surface (#f2ede0)
    with subtle yellowing toward #e3dac6 along outer edges and fine paper grain."""
    yy, xx = np.mgrid[0:card_h, 0:card_w].astype(np.float32)

    # Distance from each edge normalized so outer ~22% yellows subtly
    dx = np.minimum(xx, card_w - 1 - xx) / (min(card_w, card_h) * 0.24)
    dy = np.minimum(yy, card_h - 1 - yy) / (min(card_w, card_h) * 0.24)
    edge_d = np.clip(np.minimum(dx, dy), 0.0, 1.0)
    # Smooth yellowing factor (1 at outer edge -> 0 in center)
    yellow_t = (1.0 - edge_d) ** 1.65

    # Slight corner extra warmth (classic handling patina on Polaroid corners)
    nx = (xx - card_w * 0.5) / (card_w * 0.5)
    ny = (yy - card_h * 0.5) / (card_h * 0.5)
    corner_patina = np.clip((nx * nx + ny * ny - 0.85) * 0.22, 0.0, 0.28)
    age_t = np.clip(yellow_t * 0.82 + corner_patina, 0.0, 1.0)

    paper = np.zeros((card_h, card_w, 3), dtype=np.float32)
    for c in range(3):
        paper[:, :, c] = PAPER_CENTER[c] * (1.0 - age_t) + PAPER_EDGE[c] * age_t

    rng = np.random.default_rng(8400 + seed * 19)
    fiber_grain = rng.normal(0.0, 1.45, (card_h, card_w, 1)).astype(np.float32)
    paper_weave = (np.sin(xx * 0.55) * np.cos(yy * 0.55) * 0.45)[:, :, None]
    rgb = np.clip(paper + fiber_grain + paper_weave, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB").convert("RGBA")


def screw_svg(cx: float, cy: float, r: float = 7.5, angle: float = 35.0) -> str:
    return (
        f'  <g transform="translate({cx:.1f},{cy:.1f})">\n'
        f'    <circle cx="0" cy="0" r="{r:.1f}" fill="{PUTTY_HEX}" stroke="{BEZEL_DARK}" stroke-width="1.4" opacity="0.88"/>\n'
        f'    <circle cx="-0.8" cy="-0.8" r="{r - 1.4:.1f}" fill="none" stroke="{BEZEL_LIGHT}" stroke-width="0.9" opacity="0.75"/>\n'
        f'    <line x1="{-r * 0.62:.1f}" y1="0" x2="{r * 0.62:.1f}" y2="0" stroke="{BEZEL_DARK}" stroke-width="1.4" transform="rotate({angle:.1f})" opacity="0.82"/>\n'
        "  </g>"
    )


def corner_vents_svg(x: float, y: float, count: int = 6) -> str:
    elems = []
    for i in range(count):
        vx = x + i * 11
        elems.append(f'    <rect x="{vx:.1f}" y="{y:.1f}" width="6" height="22" rx="3" fill="{BEZEL_DARK}" opacity="0.34"/>')
        elems.append(f'    <rect x="{vx + 1:.1f}" y="{y + 1:.1f}" width="4" height="20" rx="2" fill="{BEZEL_LIGHT}" opacity="0.22"/>')
    return "  <g>\n" + "\n".join(elems) + "\n  </g>"


def rainbow_stripe_svg(x: float, y: float, total_w: float, h: float = 7.5) -> str:
    seg_w = total_w / len(RAINBOW_STOPS)
    elems = []
    for i, col in enumerate(RAINBOW_STOPS):
        sx = x + i * seg_w
        sw = seg_w + (0.6 if i < len(RAINBOW_STOPS) - 1 else 0.0)
        elems.append(f'    <rect x="{sx:.2f}" y="{y:.2f}" width="{sw:.2f}" height="{h:.2f}" fill="{col}" opacity="0.90"/>')
    return "  <g>\n" + "\n".join(elems) + "\n  </g>"


def flank_emblem_svg(motif: str, cx: float, cy: float) -> str:
    """Low-contrast line-art hardware emblem for the right flank of portrait/square plates."""
    stroke_main = BEZEL_DARK
    stroke_soft = BEZEL_MID
    if motif == "floppy":
        x0, y0, w, h = cx - 108, cy - 114, 216, 228
        return (
            f'  <g opacity="0.46" fill="none" stroke="{stroke_main}" stroke-linecap="square" stroke-linejoin="miter">\n'
            f'    <path d="M {x0},{y0} H {x0 + w - 34} L {x0 + w},{y0 + 34} V {y0 + h} H {x0} Z" stroke-width="2.6"/>\n'
            f'    <rect x="{x0 + 36}" y="{y0}" width="128" height="78" stroke-width="2.0"/>\n'
            f'    <rect x="{x0 + 114}" y="{y0 + 14}" width="30" height="50" stroke-width="2.0" fill="{stroke_soft}" fill-opacity="0.18"/>\n'
            f'    <rect x="{x0 + 26}" y="{y0 + 112}" width="164" height="102" rx="4" stroke-width="2.0"/>\n'
            f'    <line x1="{x0 + 42}" y1="{y0 + 140}" x2="{x0 + 174}" y2="{y0 + 140}" stroke="{stroke_soft}" stroke-width="1.6"/>\n'
            f'    <line x1="{x0 + 42}" y1="{y0 + 162}" x2="{x0 + 174}" y2="{y0 + 162}" stroke="{stroke_soft}" stroke-width="1.6"/>\n'
            f'    <line x1="{x0 + 42}" y1="{y0 + 184}" x2="{x0 + 142}" y2="{y0 + 184}" stroke="{stroke_soft}" stroke-width="1.6"/>\n'
            f'    <rect x="{x0 + 12}" y="{y0 + 196}" width="10" height="10" stroke-width="1.5"/>\n'
            f'    <rect x="{x0 + w - 22}" y="{y0 + 196}" width="10" height="10" stroke-width="1.5"/>\n'
            f'    <text x="{cx}" y="{y0 + h + 34}" text-anchor="middle" font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" font-size="14" letter-spacing="4" fill="{stroke_main}" stroke="none">3.5&quot; HIGH DENSITY</text>\n'
            "  </g>"
        )
    if motif == "vents":
        x0, y0, w, h = cx - 108, cy - 118, 216, 236
        lines = [
            f'  <g opacity="0.46" fill="none" stroke="{stroke_main}" stroke-linecap="round">',
            f'    <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="12" stroke-width="2.4"/>',
            f'    <rect x="{x0 + 14}" y="{y0 + 14}" width="{w - 28}" height="{h - 28}" rx="6" stroke="{stroke_soft}" stroke-width="1.4"/>',
        ]
        for row in range(11):
            vy = y0 + 34 + row * 14
            lines.append(f'    <line x1="{x0 + 30}" y1="{vy}" x2="{x0 + w - 30}" y2="{vy}" stroke-width="3.2"/>')
        lines.append(f'    <rect x="{x0 + 30}" y="{y0 + h - 42}" width="64" height="14" rx="2" stroke-width="1.8"/>')
        lines.append(f'    <circle cx="{x0 + w - 38}" cy="{y0 + h - 35}" r="6" stroke-width="1.8"/>')
        lines.append(f'    <text x="{cx}" y="{y0 + h + 34}" text-anchor="middle" font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" font-size="14" letter-spacing="4" fill="{stroke_main}" stroke="none">CHASSIS LOUVER</text>')
        lines.append("  </g>")
        return "\n".join(lines)

    # "chip" — 8-bit 40-pin DIP IC
    w, h = 114, 240
    x0, y0 = cx - w / 2, cy - h / 2
    pins = []
    for i in range(10):
        py = y0 + 22 + i * 21.5
        pins.append(f'    <path d="M {x0 - 28},{py} H {x0} M {x0 + w},{py} H {x0 + w + 28}" stroke-width="2.2"/>')
        pins.append(f'    <rect x="{x0 - 34}" y="{py - 4}" width="6" height="8" stroke-width="1.4"/>')
        pins.append(f'    <rect x="{x0 + w + 28}" y="{py - 4}" width="6" height="8" stroke-width="1.4"/>')
    return (
        f'  <g opacity="0.46" fill="none" stroke="{stroke_main}" stroke-linecap="square">\n'
        f'    <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="4" stroke-width="2.6"/>\n'
        f'    <rect x="{x0 + 12}" y="{y0 + 12}" width="{w - 24}" height="{h - 24}" stroke="{stroke_soft}" stroke-width="1.3"/>\n'
        f'    <path d="M {cx - 16},{y0} A 16,16 0 0,0 {cx + 16},{y0}" stroke-width="2.2"/>\n'
        f'    <circle cx="{x0 + 24}" cy="{y0 + 26}" r="4.5" stroke-width="1.8"/>\n'
        + "\n".join(pins) + "\n"
        f'    <text x="{cx}" y="{cy - 8}" text-anchor="middle" font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" font-size="16" font-weight="bold" letter-spacing="3" fill="{stroke_main}" stroke="none">DIP-40</text>\n'
        f'    <text x="{cx}" y="{cy + 16}" text-anchor="middle" font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" font-size="12" letter-spacing="2" fill="{stroke_soft}" stroke="none">8/16-BIT</text>\n'
        f'    <text x="{cx}" y="{y0 + h + 34}" text-anchor="middle" font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" font-size="14" letter-spacing="4" fill="{stroke_main}" stroke="none">SILICON ARCHIVE</text>\n'
        "  </g>"
    )


def render_desk_overlay_svg(
    plate: PlateSpec,
    card_left: int,
    card_right: int,
    is_flanked: bool,
    watermark: str,
) -> Image.Image:
    """Render the vintage cream desk layer (outer drafting frame, screws, vents,
    rainbow accent stripe, optional portrait flanks, and bottom-right watermark)."""
    title_esc = sax.escape(plate.title)
    sub_esc = sax.escape(plate.subtitle)
    wm_esc = sax.escape(watermark)
    plate_num_str = f"{plate.num:02d} / {len(PLATES):02d}"

    elems: list[str] = []

    # 1. Outer drafting hairline frame
    elems.append(
        f'  <rect x="44" y="44" width="{WIDTH - 88}" height="{HEIGHT - 88}" rx="4" '
        f'fill="none" stroke="{BEZEL_MID}" stroke-width="1.5" opacity="0.62"/>'
    )
    elems.append(
        f'  <rect x="54" y="54" width="{WIDTH - 108}" height="{HEIGHT - 108}" rx="2" '
        f'fill="none" stroke="{BEZEL_LIGHT}" stroke-width="1.0" opacity="0.65"/>'
    )

    # Corner machined screws & cooling vent slots
    elems.append(screw_svg(76, 76, 7.0, 32))
    elems.append(screw_svg(WIDTH - 76, 76, 7.0, -40))
    elems.append(screw_svg(76, HEIGHT - 76, 7.0, -28))
    elems.append(screw_svg(WIDTH - 76, HEIGHT - 76, 7.0, 44))
    elems.append(corner_vents_svg(112, 66, count=6))
    elems.append(corner_vents_svg(WIDTH - 178, 66, count=6))

    # Top-center subtle hardware colophon & classic rainbow accent stripe
    elems.append(
        f'  <text x="{WIDTH // 2}" y="82" text-anchor="middle" '
        f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
        f'font-size="14" font-weight="600" letter-spacing="6" fill="{TAUPE_HEX}" opacity="0.72">'
        f'VINTAGE CHIPS  //  INSTANT ARCHIVE  •  16:10 MASTER</text>'
    )

    # Classic 6-color Macintosh/Commodore rainbow accent stripe along bottom-left canvas edge
    elems.append(rainbow_stripe_svg(116, HEIGHT - 84, 312, h=7.5))
    elems.append(
        f'  <text x="446" y="{HEIGHT - 74}" text-anchor="start" '
        f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
        f'font-size="13" font-weight="600" letter-spacing="3.5" fill="{TAUPE_HEX}" opacity="0.72">'
        f'VINTAGE CHIPS  •  PLATE {plate_num_str}</text>'
    )

    # 2. Balanced Cream Flanks for Portrait / Square Polaroids
    if is_flanked:
        left_cx = (56 + card_left) / 2.0
        right_cx = (card_right + (WIDTH - 56)) / 2.0
        card_w = min(370, max(250, int(card_left - 150)))
        card_x0 = left_cx - card_w / 2.0
        card_y0 = HEIGHT / 2.0 - 245
        card_h = 490

        elems.append(
            f'  <rect x="{card_x0:.1f}" y="{card_y0:.1f}" width="{card_w}" height="{card_h}" rx="4" '
            f'fill="{CREAM_HEX}" fill-opacity="0.58" stroke="{BEZEL_MID}" stroke-width="1.8"/>'
        )
        elems.append(
            f'  <rect x="{card_x0 + 8:.1f}" y="{card_y0 + 8:.1f}" width="{card_w - 16}" height="{card_h - 16}" rx="2" '
            f'fill="none" stroke="{BEZEL_LIGHT}" stroke-width="1.1" opacity="0.85"/>'
        )
        elems.append(rainbow_stripe_svg(card_x0 + 24, card_y0 + 28, card_w - 48, h=5.5))

        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 78:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="14" font-weight="700" letter-spacing="5" fill="{TAUPE_HEX}">SPECIFICATION CARD</text>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 152:.1f}" text-anchor="middle" '
            f'font-family="Commissioner, Adwaita Sans, sans-serif" '
            f'font-size="54" font-weight="800" letter-spacing="3" fill="{ESPRESSO_HEX}">{plate_num_str}</text>'
        )
        elems.append(
            f'  <line x1="{card_x0 + 34:.1f}" y1="{card_y0 + 184:.1f}" x2="{card_x0 + card_w - 34:.1f}" y2="{card_y0 + 184:.1f}" '
            f'stroke="{BEZEL_MID}" stroke-width="1.4"/>'
        )

        words = plate.title.split()
        if len(plate.title) > 16 and len(words) >= 2:
            mid = len(words) // 2
            line1 = sax.escape(" ".join(words[:mid]))
            line2 = sax.escape(" ".join(words[mid:]))
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 232:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="23" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{line1}</text>'
            )
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 266:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="23" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{line2}</text>'
            )
        else:
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 248:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="23" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{title_esc}</text>'
            )

        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 314:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="13" letter-spacing="1.6" fill="{TAUPE_HEX}">{sub_esc}</text>'
        )
        elems.append(
            f'  <line x1="{card_x0 + 34:.1f}" y1="{card_y0 + 350:.1f}" x2="{card_x0 + card_w - 34:.1f}" y2="{card_y0 + 350:.1f}" '
            f'stroke="{BEZEL_MID}" stroke-width="1.2" stroke-dasharray="4 4"/>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 388:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="13" letter-spacing="3.5" fill="{TAUPE_HEX}">SERIES  //  OMARCHY 4.6</text>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 442:.1f}" text-anchor="middle" '
            f'font-family="Commissioner, Adwaita Sans, sans-serif" '
            f'font-size="21" font-weight="800" letter-spacing="6" fill="{ESPRESSO_HEX}">VINTAGE CHIPS</text>'
        )

        # Right Flank hardware line-art emblem
        elems.append(flank_emblem_svg(plate.motif, right_cx, HEIGHT / 2.0))

    # 3. Bottom-right wide-tracked watermark (`BUILT BY TECHAERIS`, #595043 at 60% opacity)
    elems.append(
        f'  <text x="{WIDTH - 116}" y="{HEIGHT - 72}" text-anchor="end" '
        f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
        f'font-size="16" font-weight="600" letter-spacing="5.5" fill="{WATERMARK_HEX}" opacity="0.60">'
        f'{wm_esc}</text>'
    )

    svg_doc = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">\n'
        + "\n".join(elems) + "\n"
        "</svg>\n"
    )
    png_bytes = subprocess.check_output(
        ["rsvg-convert", "-w", str(WIDTH), "-h", str(HEIGHT)],
        input=svg_doc.encode("utf-8"),
    )
    with Image.open(io.BytesIO(png_bytes)) as overlay:
        return overlay.convert("RGBA")


def render_polaroid_overlay_svg(
    plate: PlateSpec,
    card_w: int,
    card_h: int,
    side_pad: int,
    photo_w: int,
    photo_h: int,
    chin_pad: int,
) -> Image.Image:
    """Render recessed inner photo-well edge, outer paper bevel, and faded
    dark charcoal-sepia (#3b352c) chin caption onto the Polaroid card."""
    title_esc = sax.escape(f"PLATE {plate.num:02d} — {plate.title}")
    sub_esc = sax.escape(plate.subtitle)
    chin_top = side_pad + photo_h
    chin_mid = chin_top + chin_pad * 0.50

    # Dynamically size chin typography so even long titles on narrow 9:16 portrait Polaroids have ample breathing room
    full_title = f"PLATE {plate.num:02d} — {plate.title}"
    is_narrow = card_w < 1150
    stripe_w = 86 if card_w < 920 else (106 if is_narrow else 150)
    avail_w = card_w - 2 * side_pad - stripe_w - 36
    base_size = 24.0 if is_narrow else 30.0
    letter_sp = 1.6 if is_narrow else 2.2
    est_w = len(full_title) * (base_size * 0.62 + letter_sp)
    if est_w > avail_w:
        scale_f = avail_w / est_w
        title_size = max(15.5, round(base_size * scale_f, 1))
        letter_sp = max(0.8, round(letter_sp * scale_f, 2))
    else:
        title_size = base_size
    sub_size = 11.5 if card_w < 920 else (13.0 if is_narrow else 15.0)
    sub_sp = 1.2 if card_w < 920 else 2.0

    svg_doc = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{card_w}" height="{card_h}" viewBox="0 0 {card_w} {card_h}">
  <!-- Subtle aged paper edge contour & top-left light catch -->
  <rect x="0.75" y="0.75" width="{card_w - 1.5}" height="{card_h - 1.5}" rx="3" fill="none" stroke="#c8beaa" stroke-width="1.6"/>
  <path d="M 2,{card_h - 2} V 2 H {card_w - 2}" fill="none" stroke="#faf6ee" stroke-width="1.3" opacity="0.80"/>
  <path d="M 2,{card_h - 2} H {card_w - 2} V 2" fill="none" stroke="#b9ae98" stroke-width="1.2" opacity="0.65"/>

  <!-- Recessed glossy photo-well shadow bevel around the photograph -->
  <rect x="{side_pad - 2}" y="{side_pad - 2}" width="{photo_w + 4}" height="{photo_h + 4}" fill="none" stroke="#b8ad96" stroke-width="2.0" opacity="0.78"/>
  <path d="M {side_pad - 1},{side_pad + photo_h + 1} V {side_pad - 1} H {side_pad + photo_w + 1}" fill="none" stroke="#8f836e" stroke-width="1.8" opacity="0.65"/>
  <path d="M {side_pad - 1},{side_pad + photo_h + 1} H {side_pad + photo_w + 1} V {side_pad - 1}" fill="none" stroke="#faf7f0" stroke-width="1.4" opacity="0.85"/>

  <!-- Bottom Polaroid Chin Caption in faded dark charcoal-sepia ink (#3b352c) -->
  <text x="{side_pad + 4}" y="{chin_mid - 2:.1f}" text-anchor="start"
        font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace"
        font-size="{title_size}" font-weight="700" letter-spacing="{letter_sp}" fill="{CHIN_INK_HEX}" opacity="0.88">{title_esc}</text>
  <text x="{side_pad + 4}" y="{chin_mid + 26:.1f}" text-anchor="start"
        font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace"
        font-size="{sub_size}" font-weight="500" letter-spacing="{sub_sp}" fill="{CHIN_SUB_HEX}" opacity="0.76">{sub_esc}</text>

  <!-- Subtle Polaroid/Vintage Chips micro-stamp & 6-color rainbow bar on right of chin -->
  {rainbow_stripe_svg(card_w - side_pad - stripe_w, chin_mid - 16, stripe_w, h=5.5)}
  <text x="{card_w - side_pad}" y="{chin_mid + 12:.1f}" text-anchor="end"
        font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace"
        font-size="11.5" font-weight="700" letter-spacing="3.2" fill="{CHIN_SUB_HEX}" opacity="0.68">VINTAGE CHIPS</text>
  <text x="{card_w - side_pad}" y="{chin_mid + 30:.1f}" text-anchor="end"
        font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace"
        font-size="10.5" font-weight="500" letter-spacing="2.4" fill="{CHIN_SUB_HEX}" opacity="0.54">INSTANT {plate.num:02d} / {len(PLATES):02d}</text>
</svg>
'''
    png_bytes = subprocess.check_output(
        ["rsvg-convert", "-w", str(card_w), "-h", str(card_h)],
        input=svg_doc.encode("utf-8"),
    )
    with Image.open(io.BytesIO(png_bytes)) as overlay:
        return overlay.convert("RGBA")


def build_tilted_polaroid_with_shadow(
    plate: PlateSpec,
    photo_aged: Image.Image,
    is_flanked: bool,
) -> tuple[Image.Image, int, int]:
    """Assemble the aged Polaroid print, apply subtle tilt, and build a soft
    two-layer natural drop shadow onto transparent RGBA padding."""
    pw, ph = photo_aged.size
    side_pad = 44 if is_flanked else 48
    chin_pad = int(round(side_pad * 3.32))  # ~3.3x thicker classic Polaroid bottom chin
    card_w = pw + 2 * side_pad
    card_h = ph + side_pad + chin_pad

    # Assemble unrotated Polaroid card
    card = build_polaroid_paper(card_w, card_h, seed=plate.num)
    card.alpha_composite(photo_aged, (side_pad, side_pad))
    chin_overlay = render_polaroid_overlay_svg(plate, card_w, card_h, side_pad, pw, ph, chin_pad)
    card.alpha_composite(chin_overlay)

    # Rotate Polaroid organically with transparent expansion
    rotated_card = card.rotate(plate.tilt_deg, resample=Image.Resampling.BICUBIC, expand=True)
    rw, rh = rotated_card.size

    # Build natural two-layer drop shadow from the rotated alpha silhouette
    pad = 64
    comp_w = rw + 2 * pad
    comp_h = rh + 2 * pad
    comp = Image.new("RGBA", (comp_w, comp_h), (0, 0, 0, 0))

    alpha_mask = rotated_card.getchannel("A")

    # Layer 1: Soft wide ambient desk shadow
    amb_canvas = Image.new("L", (comp_w, comp_h), 0)
    amb_canvas.paste(alpha_mask, (pad + 12, pad + 18))
    amb_blur = amb_canvas.filter(ImageFilter.GaussianBlur(radius=22))
    amb_alpha = amb_blur.point(lambda p: int(p * 0.25))
    amb_layer = Image.new("RGBA", (comp_w, comp_h), (42, 35, 26, 255))
    amb_layer.putalpha(amb_alpha)
    comp.alpha_composite(amb_layer)

    # Layer 2: Crisp contact shadow directly beneath paper edges
    con_canvas = Image.new("L", (comp_w, comp_h), 0)
    con_canvas.paste(alpha_mask, (pad + 4, pad + 7))
    con_blur = con_canvas.filter(ImageFilter.GaussianBlur(radius=6))
    con_alpha = con_blur.point(lambda p: int(p * 0.28))
    con_layer = Image.new("RGBA", (comp_w, comp_h), (34, 28, 20, 255))
    con_layer.putalpha(con_alpha)
    comp.alpha_composite(con_layer)

    # Composite the tilted Polaroid on top of its shadows
    comp.alpha_composite(rotated_card, (pad, pad))
    return comp, rw, rh


def process_plate(
    plate: PlateSpec,
    source_dir: Path,
    output_dir: Path,
    assets_dir: Path | None,
    base_canvas: Image.Image,
    watermark: str,
) -> tuple[int, str, str, int, int, float, int]:
    src_path = source_dir / plate.source_file
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing source wallpaper: {src_path}")

    with Image.open(src_path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")

    sw, sh = im.size
    aspect = sw / sh
    is_flanked = aspect <= 1.15

    if is_flanked:
        if aspect < 0.95:
            max_w, max_h = 980, 1250
            layout_label = "Portrait Polaroid"
        else:
            max_w, max_h = 1130, 1130
            layout_label = "Square Polaroid"
    else:
        max_w, max_h = 1940, 1210
        layout_label = "Landscape Polaroid"

    scale = min(max_w / sw, max_h / sh)
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

    # Subtle 1980s Polaroid film pass
    aged_photo = apply_polaroid_film_pass(resized, seed=plate.num)

    # Build tilted aged Polaroid with natural drop shadow
    polaroid_comp, rot_w, rot_h = build_tilted_polaroid_with_shadow(plate, aged_photo, is_flanked)

    # Center Polaroid slightly above bottom margin for clean visual equilibrium
    cx = WIDTH // 2
    cy = HEIGHT // 2 - 4
    paste_x = cx - polaroid_comp.width // 2
    paste_y = cy - polaroid_comp.height // 2

    card_left = cx - rot_w // 2
    card_right = cx + rot_w // 2

    canvas = base_canvas.copy()
    desk_overlay = render_desk_overlay_svg(plate, card_left, card_right, is_flanked, watermark)
    canvas.alpha_composite(desk_overlay)
    canvas.alpha_composite(polaroid_comp, (paste_x, paste_y))

    out_path = output_dir / f"{plate.slug}.webp"
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_path, format="WEBP", quality=82, method=6)

    if assets_dir is not None:
        thumb = final_rgb.resize((720, 450), Image.Resampling.LANCZOS)
        thumb.save(assets_dir / f"preview-{plate.slug}.webp", format="WEBP", quality=82, method=6)

    return (plate.num, out_path.name, layout_label, nw, nh, plate.tilt_deg, out_path.stat().st_size)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 16 aged Polaroid framed 2880x1800 WebP wallpapers for VINTAGE CHIPS.")
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--assets-dir", type=Path, default=None)
    parser.add_argument("--watermark", type=str, default="BUILT BY TECHAERIS")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.assets_dir is not None:
        args.assets_dir.mkdir(parents=True, exist_ok=True)

    print("Building 2880x1800 matte ABS vintage cream desk canvas...")
    base_canvas = build_vintage_canvas()

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        futs = [
            ex.submit(process_plate, p, args.source_dir, args.output_dir, args.assets_dir, base_canvas, args.watermark)
            for p in PLATES
        ]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())

    results.sort(key=lambda r: r[0])
    total_bytes = 0
    for num, fname, layout, nw, nh, tilt, sz in results:
        total_bytes += sz
        print(f"  [{num:02d}/16] {fname:36s}  {layout:18s}  photo={nw}x{nh}  tilt={tilt:+.2f}°  size={sz // 1024:4d} KiB")

    print(f"Done! Generated {len(results)} Polaroid plates ({total_bytes / (1024 * 1024):.2f} MiB total).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
