#!/usr/bin/env python3
"""Generate all 16 native 2880x1800 (16:10) framed WebP wallpapers for
"VINTAGE CHIPS" (`vintage-chips`) Omarchy 4.6+ light theme.

Architecture:
  - Strict aspect-ratio containment: zero cropping, zero stretching, and zero
    distortion of all 16 curated vintage computer photographs.
  - Background Canvas: Warm yellowed vintage-computer beige/cream (#e5dac2)
    with subtle #d6c8ab matte ABS plastic micro-texture, very faint technical
    blueprint grid lines, and a gentle warm edge vignette.
  - Hardware Bezel Framing:
      * Clean beveled CRT/chassis hairline border (#a3967e / #6f6554) with
        subtle inner highlight bevel (#f2ead8), tiny machined corner screws
        and cooling vent slots, and a crisp classic Macintosh/Commodore
        6-color rainbow accent stripe (#61bb46, #fdb827, #f5821f, #e03a3e,
        #963d97, #009ddc).
  - Smart Aspect Handling:
      * Landscape/Widescreen plates: Centered cleanly on the vintage cream
        canvas inside the beveled CRT chassis frame with rainbow accent stripe,
        lower plate title (`PLATE XX — <NAME>`), and bottom-right watermark.
      * Portrait & Square plates (aspect <= 1.15): Centered inside the beveled
        chassis frame with balanced flanks:
          - Left Flank: Minimalist vertical spec-card strip showing plate
            number (`01 / 16` – `16 / 16`), machine/plate name, subtitle,
            and `VINTAGE CHIPS` in dark espresso-charcoal (#2a2620).
          - Right Flank: Subtle low-contrast line-art hardware emblem
            (alternating minimalist 3.5" floppy disk, retro chassis vent slots,
            or 8-bit DIP chip outline).
  - Watermark: Wide-tracked `BUILT BY TECHAERIS` stamped cleanly in the
    bottom-right corner (#595043 at ~60% opacity).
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
from PIL import Image, ImageOps

WIDTH = 2880
HEIGHT = 1800

# Vintage Cream / Matte ABS Palette
CREAM_BASE = (229, 218, 194)     # #e5dac2 Aged Vintage Cream
PUTTY_EDGE = (214, 200, 171)     # #d6c8ab Matte ABS Putty Vignette
IVORY_LIFT = (237, 229, 211)     # #ede5d3 Subtle Matte Center Lift

BEZEL_LIGHT = "#f2ead8"
BEZEL_MID = "#a3967e"
BEZEL_DARK = "#6f6554"
BEZEL_SHADOW = "#3e372d"
ESPRESSO_HEX = "#2a2620"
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
    motif: str  # "floppy" | "vents" | "chip"


PLATES: list[PlateSpec] = [
    PlateSpec(1,  "dan-counsell-BTYss0CHM2w-unsplash.jpg",     "01-commodore-amiga-1200",       "COMMODORE AMIGA 1200",       "BOMB JACK • 1084S MONITOR",         "floppy"),
    PlateSpec(2,  "jason-leung-VeUSCLJrLf4-unsplash.jpg",      "02-macintosh-128k-1984",        "MACINTOSH 128K (1984)",      "APPLE PERSONAL COMPUTER • 68000",   "floppy"),
    PlateSpec(3,  "museums-victoria-HFo5k0rnoDo-unsplash.jpg", "03-apple-lisa-workstation",     "APPLE LISA WORKSTATION",     "GUI PIONEER • CUPERTINO 1983",      "vents"),
    PlateSpec(4,  "marissa-lewis-B5BTFxsZ92M-unsplash.jpg",    "04-macintosh-classic-badge",    "MACINTOSH CLASSIC BADGE",    "SIX-COLOR RAINBOW EMBLEM",          "chip"),
    PlateSpec(5,  "lorenzo-herrera-yP89apz2TAA-unsplash.jpg",  "05-commodore-pet-cbm",          "COMMODORE PET CBM",          "MOS 6502 • ALL-IN-ONE TERMINAL",    "chip"),
    PlateSpec(6,  "bert-b-Zd6PL6PSW5E-unsplash.jpg",           "06-beige-crt-workstation",      "BEIGE CRT WORKSTATION",      "5.25\" FLOPPY STACK & MONITOR",     "vents"),
    PlateSpec(7,  "matt-benson-rvfm_b1C6lc-unsplash.jpg",      "07-macintosh-se-chassis",       "MACINTOSH SE CHASSIS",       "SYSTEM EXPANSION • DUAL DRIVE",     "floppy"),
    PlateSpec(8,  "niklas-konig-1cTFuvI14J4-unsplash.jpg",     "08-robotron-1715-terminal",     "ROBOTRON 1715 TERMINAL",     "DUAL 5.25\" DRIVE • U880 CPU",      "floppy"),
    PlateSpec(9,  "theo-QZePhoGqD7w-unsplash.jpg",             "09-green-phosphor-apple-ii",    "GREEN PHOSPHOR APPLE II",    "CRT MATRIX • 8-BIT ARCHITECTURE",   "chip"),
    PlateSpec(10, "marissa-lewis-PoL7eR-p4Z0-unsplash.jpg",    "10-macintosh-classic-study",    "MACINTOSH CLASSIC STUDY",    "WARM PLATINUM DESK PROFILE",        "vents"),
    PlateSpec(11, "tomas-martinez-9ah3OEzPSXI-unsplash.jpg",   "11-retro-mac-studio",           "RETRO MAC STUDIO",           "BLUE CRT GLOW • EXTERNAL DRIVE",    "floppy"),
    PlateSpec(12, "ivan-prokhorov-wEs7LdRoKus-unsplash.jpg",   "12-macintosh-desk-setup",       "MACINTOSH DESK SETUP",       "SYSTEM 6 DESKTOP WORKBENCH",        "chip"),
    PlateSpec(13, "scarbor-siu-GxDkmNVDnhY-unsplash.jpg",      "13-macintosh-classic-ii",       "MACINTOSH CLASSIC II",       "MOTOROLA 68030 • COMPACT MAC",      "vents"),
    PlateSpec(14, "melvin-lauber-E1ZWQdhHO1w-unsplash.jpg",    "14-macintosh-classic-monolith", "MACINTOSH CLASSIC MONOLITH", "FRONT ELEVATION • PLATINUM ABS",    "floppy"),
    PlateSpec(15, "callum-mullin-J1yATCIy4PQ-unsplash.jpg",    "15-noir-microcomputer",         "NOIR MICROCOMPUTER",         "CHIAROSCURO CRT PROFILE",           "vents"),
    PlateSpec(16, "yuheng-ouyang-okgMMgpliIk-unsplash.jpg",    "16-ibm-pc-5150-desk",           "IBM PC 5150 DESK",           "INTEL 8088 • MODEL F KEYBOARD",     "chip"),
]


def build_vintage_canvas() -> Image.Image:
    """Create the 2880x1800 warm yellowed vintage-computer beige/cream (#e5dac2)
    canvas with #d6c8ab matte ABS plastic texture, subtle vignette, and faint
    technical blueprint grid lines."""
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

    # Subtle matte ABS injection-molded pebble texture
    rng = np.random.default_rng(1984)
    grain = rng.normal(0.0, 1.55, (HEIGHT, WIDTH, 1)).astype(np.float32)
    abs_pebble = (np.sin(xx * 0.31) * np.cos(yy * 0.29) * 0.65)[:, :, None]

    # Very faint drafting / blueprint grid lines (major every 120px, minor every 40px)
    minor_grid = (((xx.astype(np.int32) % 40) == 0) | ((yy.astype(np.int32) % 40) == 0)).astype(np.float32)
    major_grid = (((xx.astype(np.int32) % 120) == 0) | ((yy.astype(np.int32) % 120) == 0)).astype(np.float32)
    grid_darken = (minor_grid * 2.2 + major_grid * 3.8)[:, :, None]

    rgb = np.clip(base + grain + abs_pebble - grid_darken, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB").convert("RGBA")


def screw_svg(cx: float, cy: float, r: float = 7.5, angle: float = 35.0) -> str:
    """Machined chassis corner screw detail."""
    return (
        f'  <g transform="translate({cx:.1f},{cy:.1f})">\n'
        f'    <circle cx="0" cy="0" r="{r:.1f}" fill="{PUTTY_HEX}" stroke="{BEZEL_DARK}" stroke-width="1.4" opacity="0.88"/>\n'
        f'    <circle cx="-0.8" cy="-0.8" r="{r - 1.4:.1f}" fill="none" stroke="{BEZEL_LIGHT}" stroke-width="0.9" opacity="0.75"/>\n'
        f'    <line x1="{-r * 0.62:.1f}" y1="0" x2="{r * 0.62:.1f}" y2="0" stroke="{BEZEL_DARK}" stroke-width="1.4" transform="rotate({angle:.1f})" opacity="0.82"/>\n'
        "  </g>"
    )


def corner_vents_svg(x: float, y: float, count: int = 5, horizontal: bool = True) -> str:
    """Tiny retro chassis cooling vent slots."""
    elems = []
    for i in range(count):
        if horizontal:
            vx = x + i * 11
            elems.append(f'    <rect x="{vx:.1f}" y="{y:.1f}" width="6" height="22" rx="3" fill="{BEZEL_DARK}" opacity="0.34"/>')
            elems.append(f'    <rect x="{vx + 1:.1f}" y="{y + 1:.1f}" width="4" height="20" rx="2" fill="{BEZEL_LIGHT}" opacity="0.22"/>')
        else:
            vy = y + i * 11
            elems.append(f'    <rect x="{x:.1f}" y="{vy:.1f}" width="24" height="5.5" rx="2.75" fill="{BEZEL_DARK}" opacity="0.34"/>')
            elems.append(f'    <rect x="{x + 1:.1f}" y="{vy + 1:.1f}" width="22" height="3.5" rx="1.75" fill="{BEZEL_LIGHT}" opacity="0.22"/>')
    return "  <g>\n" + "\n".join(elems) + "\n  </g>"


def rainbow_stripe_svg(x: float, y: float, total_w: float, h: float = 8.0) -> str:
    """Classic 6-color Macintosh / Commodore horizontal rainbow accent stripe."""
    seg_w = total_w / len(RAINBOW_STOPS)
    elems = []
    for i, col in enumerate(RAINBOW_STOPS):
        sx = x + i * seg_w
        sw = seg_w + (0.6 if i < len(RAINBOW_STOPS) - 1 else 0.0)
        elems.append(f'    <rect x="{sx:.2f}" y="{y:.2f}" width="{sw:.2f}" height="{h:.2f}" fill="{col}" opacity="0.92"/>')
    return "  <g>\n" + "\n".join(elems) + "\n  </g>"


def flank_emblem_svg(motif: str, cx: float, cy: float) -> str:
    """Low-contrast line-art hardware emblem for the right flank of portrait/square plates."""
    stroke_main = BEZEL_DARK
    stroke_soft = BEZEL_MID
    if motif == "floppy":
        # Minimalist 3.5" floppy disk line-art emblem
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
        # Retro Macintosh / Apple Lisa chassis louver vents & power LED schematic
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

    # Default: "chip" — 8-bit 40-pin DIP IC (6502 / Z80 / 68000 style)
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


def render_overlay_svg(
    plate: PlateSpec,
    art_x: int,
    art_y: int,
    art_w: int,
    art_h: int,
    is_flanked: bool,
    watermark: str,
) -> Image.Image:
    """Render crisp vector chassis bevels, corner hardware, rainbow accent stripe,
    portrait flanks, plate titling, and watermark at full 2880x1800 resolution."""
    pad = 22
    bx0, by0 = art_x - pad, art_y - pad
    bw, bh = art_w + 2 * pad, art_h + 2 * pad
    bx1, by1 = bx0 + bw, by0 + bh

    title_esc = sax.escape(plate.title)
    sub_esc = sax.escape(plate.subtitle)
    wm_esc = sax.escape(watermark)
    plate_num_str = f"{plate.num:02d} / {len(PLATES):02d}"
    plate_header = f"PLATE {plate.num:02d}  —  {title_esc}"

    elems: list[str] = []

    # 1. Subtle outer drafting border across the full 2880x1800 canvas
    elems.append(
        f'  <rect x="44" y="44" width="{WIDTH - 88}" height="{HEIGHT - 88}" rx="4" '
        f'fill="none" stroke="{BEZEL_MID}" stroke-width="1.5" opacity="0.62"/>'
    )
    elems.append(
        f'  <rect x="54" y="54" width="{WIDTH - 108}" height="{HEIGHT - 108}" rx="2" '
        f'fill="none" stroke="{BEZEL_LIGHT}" stroke-width="1.0" opacity="0.65"/>'
    )

    # Corner machined screws & subtle cooling vent slots on outer canvas frame
    elems.append(screw_svg(76, 76, 7.0, 32))
    elems.append(screw_svg(WIDTH - 76, 76, 7.0, -40))
    elems.append(screw_svg(76, HEIGHT - 76, 7.0, -28))
    elems.append(screw_svg(WIDTH - 76, HEIGHT - 76, 7.0, 44))
    elems.append(corner_vents_svg(112, 66, count=6, horizontal=True))
    elems.append(corner_vents_svg(WIDTH - 178, 66, count=6, horizontal=True))

    # Subtle top-center hardware colophon
    elems.append(
        f'  <text x="{WIDTH // 2}" y="82" text-anchor="middle" '
        f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
        f'font-size="14" font-weight="600" letter-spacing="6" fill="{TAUPE_HEX}" opacity="0.72">'
        f'VINTAGE CHIPS  //  ARCHIVE EDITION  •  16:10 MASTER</text>'
    )

    # 2. Beveled CRT / Chassis Hardware Frame around the artwork
    # Soft drop shadow behind chassis frame
    elems.append(
        f'  <rect x="{bx0 + 6}" y="{by0 + 8}" width="{bw}" height="{bh}" rx="6" '
        f'fill="{BEZEL_SHADOW}" opacity="0.16"/>'
    )
    # Outer chassis casing rim
    elems.append(
        f'  <rect x="{bx0}" y="{by0}" width="{bw}" height="{bh}" rx="5" '
        f'fill="{PUTTY_HEX}" fill-opacity="0.72" stroke="{BEZEL_DARK}" stroke-width="2.4"/>'
    )
    # Top/left light bevel highlight & bottom/right recessed shadow
    elems.append(
        f'  <path d="M {bx0 + 3},{by1 - 3} V {by0 + 3} H {bx1 - 3}" '
        f'fill="none" stroke="{BEZEL_LIGHT}" stroke-width="2.0" opacity="0.90"/>'
    )
    elems.append(
        f'  <path d="M {bx0 + 3},{by1 - 3} H {bx1 - 3} V {by0 + 3}" '
        f'fill="none" stroke="{BEZEL_DARK}" stroke-width="1.6" opacity="0.70"/>'
    )
    # Inner CRT aperture bezel hairline
    elems.append(
        f'  <rect x="{art_x - 5}" y="{art_y - 5}" width="{art_w + 10}" height="{art_h + 10}" rx="2" '
        f'fill="none" stroke="{BEZEL_DARK}" stroke-width="2.2" opacity="0.88"/>'
    )
    elems.append(
        f'  <rect x="{art_x - 10}" y="{art_y - 10}" width="{art_w + 20}" height="{art_h + 20}" rx="3" '
        f'fill="none" stroke="{BEZEL_MID}" stroke-width="1.2" opacity="0.72"/>'
    )

    # Tiny machined rivets on the bezel corners
    for rx, ry in [(bx0 + 11, by0 + 11), (bx1 - 11, by0 + 11), (bx0 + 11, by1 - 11), (bx1 - 11, by1 - 11)]:
        elems.append(f'  <circle cx="{rx}" cy="{ry}" r="2.6" fill="{BEZEL_DARK}" opacity="0.65"/>')

    # 3. Classic 6-color Macintosh / Commodore rainbow accent stripe along bottom edge of bezel
    stripe_w = min(bw - 44, 420)
    if plate.num % 2 == 1:
        stripe_x = bx0 + 22
    else:
        stripe_x = bx1 - 22 - stripe_w
    elems.append(rainbow_stripe_svg(stripe_x, by1 + 8, stripe_w, h=7.5))

    # 4. Smart Aspect Flanks for Portrait / Square Plates
    if is_flanked:
        left_cx = (56 + bx0) / 2.0
        right_cx = (bx1 + (WIDTH - 56)) / 2.0
        card_w = min(380, max(260, int(bx0 - 150)))
        card_x0 = left_cx - card_w / 2.0
        card_y0 = HEIGHT / 2.0 - 250
        card_h = 500

        # Left Flank: Minimalist vertical spec-card strip
        elems.append(
            f'  <rect x="{card_x0:.1f}" y="{card_y0:.1f}" width="{card_w}" height="{card_h}" rx="4" '
            f'fill="{CREAM_HEX}" fill-opacity="0.58" stroke="{BEZEL_MID}" stroke-width="1.8"/>'
        )
        elems.append(
            f'  <rect x="{card_x0 + 8:.1f}" y="{card_y0 + 8:.1f}" width="{card_w - 16}" height="{card_h - 16}" rx="2" '
            f'fill="none" stroke="{BEZEL_LIGHT}" stroke-width="1.1" opacity="0.85"/>'
        )
        # Mini rainbow stripe header inside spec card
        elems.append(rainbow_stripe_svg(card_x0 + 24, card_y0 + 28, card_w - 48, h=5.5))

        # Spec card typography in dark espresso-charcoal (#2a2620)
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 78:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="14" font-weight="700" letter-spacing="5" fill="{TAUPE_HEX}">SPECIFICATION CARD</text>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 154:.1f}" text-anchor="middle" '
            f'font-family="Commissioner, Adwaita Sans, sans-serif" '
            f'font-size="56" font-weight="800" letter-spacing="3" fill="{ESPRESSO_HEX}">{plate_num_str}</text>'
        )
        elems.append(
            f'  <line x1="{card_x0 + 36:.1f}" y1="{card_y0 + 186:.1f}" x2="{card_x0 + card_w - 36:.1f}" y2="{card_y0 + 186:.1f}" '
            f'stroke="{BEZEL_MID}" stroke-width="1.4"/>'
        )

        # Wrap plate title cleanly into 1-2 lines if needed
        words = plate.title.split()
        if len(plate.title) > 16 and len(words) >= 2:
            mid = len(words) // 2
            line1 = sax.escape(" ".join(words[:mid]))
            line2 = sax.escape(" ".join(words[mid:]))
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 236:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="24" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{line1}</text>'
            )
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 270:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="24" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{line2}</text>'
            )
        else:
            elems.append(
                f'  <text x="{left_cx:.1f}" y="{card_y0 + 252:.1f}" text-anchor="middle" '
                f'font-family="Commissioner, Adwaita Sans, sans-serif" '
                f'font-size="24" font-weight="700" letter-spacing="2" fill="{ESPRESSO_HEX}">{title_esc}</text>'
            )

        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 318:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="13" letter-spacing="1.6" fill="{TAUPE_HEX}">{sub_esc}</text>'
        )

        # Decorative technical key/value lines
        elems.append(
            f'  <line x1="{card_x0 + 36:.1f}" y1="{card_y0 + 354:.1f}" x2="{card_x0 + card_w - 36:.1f}" y2="{card_y0 + 354:.1f}" '
            f'stroke="{BEZEL_MID}" stroke-width="1.2" stroke-dasharray="4 4"/>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 394:.1f}" text-anchor="middle" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="13" letter-spacing="3.5" fill="{TAUPE_HEX}">SERIES  //  OMARCHY 4.6</text>'
        )
        elems.append(
            f'  <text x="{left_cx:.1f}" y="{card_y0 + 448:.1f}" text-anchor="middle" '
            f'font-family="Commissioner, Adwaita Sans, sans-serif" '
            f'font-size="22" font-weight="800" letter-spacing="6" fill="{ESPRESSO_HEX}">VINTAGE CHIPS</text>'
        )

        # Right Flank: Subtle low-contrast hardware line-art emblem
        elems.append(flank_emblem_svg(plate.motif, right_cx, HEIGHT / 2.0))

    # 5. Bottom-Left Plate Caption (`PLATE XX — <NAME>`)
    elems.append(
        f'  <text x="116" y="{HEIGHT - 74}" text-anchor="start" '
        f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
        f'font-size="18" font-weight="700" letter-spacing="3.5" fill="{ESPRESSO_HEX}" opacity="0.86">'
        f'{plate_header}</text>'
    )
    if not is_flanked:
        elems.append(
            f'  <text x="116" y="{HEIGHT - 52}" text-anchor="start" '
            f'font-family="JetBrainsMono Nerd Font, Liberation Mono, monospace" '
            f'font-size="12" letter-spacing="2.6" fill="{TAUPE_HEX}" opacity="0.78">'
            f'{sub_esc}  •  PLATE {plate_num_str}</text>'
        )

    # 6. Subtle wide-tracked bottom-right watermark (`BUILT BY TECHAERIS`, #595043 at 60% opacity)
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


def process_plate(
    plate: PlateSpec,
    source_dir: Path,
    output_dir: Path,
    assets_dir: Path | None,
    base_canvas: Image.Image,
    watermark: str,
) -> tuple[int, str, str, int, int, int]:
    src_path = source_dir / plate.source_file
    if not src_path.is_file():
        raise FileNotFoundError(f"Missing source wallpaper: {src_path}")

    with Image.open(src_path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")

    sw, sh = im.size
    aspect = sw / sh
    is_flanked = aspect <= 1.15

    if is_flanked:
        # Leave balanced flanks (~750px-950px each side) while keeping tall crisp presentation
        max_w = 1360
        max_h = 1420
        layout_label = "Portrait" if aspect < 0.95 else "Square (Flanked)"
    else:
        # Generous centered landscape frame leaving clean cream border + top/bottom colophon
        max_w = 2240
        max_h = 1390
        layout_label = "Landscape"

    scale = min(max_w / sw, max_h / sh)
    nw = max(1, int(round(sw * scale)))
    nh = max(1, int(round(sh * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)

    art_x = (WIDTH - nw) // 2
    art_y = (HEIGHT - nh) // 2 - 4

    # Composite: Vintage cream canvas -> vector bevel/flanks -> artwork inside aperture
    canvas = base_canvas.copy()
    overlay = render_overlay_svg(plate, art_x, art_y, nw, nh, is_flanked, watermark)
    canvas.alpha_composite(overlay)
    canvas.paste(resized, (art_x, art_y))

    out_path = output_dir / f"{plate.slug}.webp"
    final_rgb = canvas.convert("RGB")
    final_rgb.save(out_path, format="WEBP", quality=82, method=6)

    if assets_dir is not None:
        thumb = final_rgb.resize((720, 450), Image.Resampling.LANCZOS)
        thumb.save(assets_dir / f"preview-{plate.slug}.webp", format="WEBP", quality=82, method=6)

    return (plate.num, out_path.name, layout_label, nw, nh, out_path.stat().st_size)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 16 framed 2880x1800 WebP wallpapers for VINTAGE CHIPS.")
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--assets-dir", type=Path, default=None)
    parser.add_argument("--watermark", type=str, default="BUILT BY TECHAERIS")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.assets_dir is not None:
        args.assets_dir.mkdir(parents=True, exist_ok=True)

    print("Building 2880x1800 matte ABS vintage cream canvas...")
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
    for num, fname, layout, nw, nh, sz in results:
        total_bytes += sz
        print(f"  [{num:02d}/16] {fname:36s}  {layout:16s}  art={nw}x{nh}  size={sz // 1024:4d} KiB")

    print(f"Done! Generated {len(results)} plates ({total_bytes / (1024 * 1024):.2f} MiB total).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
