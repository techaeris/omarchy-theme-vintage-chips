#!/usr/bin/env python3
"""Build the RetroBeige dual XCursor (24/32/48px), native SVG Hyprcursor (.hlc)
pack, and cursor preview sheet (`assets/cursor-preview.webp`).

Designed for "VINTAGE CHIPS" (`vintage-chips`):
  - Classic crisp geometric pointer inspired by vintage 1984 Macintosh / Amiga
    aesthetics: dark espresso-charcoal fill (#23201b), crisp vintage-beige
    outline (#e8dec8), subtle six-color rainbow / amber & steel-blue pixel
    inner detail (#d49b35 / #5d8aa8), and faint shadow so it stays razor-sharp
    on both light cream windows and dark photography.
  - 8-frame rotating vintage rainbow disk / segmented wheel wait spinner
    (`wait` & `progress`) cycling through classic Macintosh/Commodore accents
    (#61bb46, #fdb827, #f5821f, #e03a3e, #963d97, #009ddc).
  - Full 24-shape XCursor + Hyprcursor set with complete X11/Wayland symlinks
    (`default`, `left_ptr`, `pointer`, `text`, `wait`, `progress`, `arrow`,
    `crosshair`, `help`, `move`, `not-allowed`, `grab`, `grabbing`, `hand1`,
    `hand2`, `col-resize`, `row-resize`, etc.).
  - Strict permissions (`0755` dirs, `0644` files) and built-in binary/zip
    integrity verification so cursors are guaranteed 100% visible.

Requirements:
  - rsvg-convert (librsvg)
  - Pillow (`uv run --with pillow python3 cursors/build-cursors.py`)
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

THEME_NAME = "RetroBeige"
THEME_COMMENT = "Vintage Chips — Classic 1984 Mac/Amiga geometric espresso & vintage-beige pointer + 8-frame rainbow wheel for Omarchy"

# RetroBeige Palette
ESPRESSO = "#23201b"
CRT_INK = "#12100d"
BEIGE_OUTLINE = "#e8dec8"
PLATINUM_BG = "#e6dcc6"
PUTTY_SURF = "#d8ccb2"
BEZEL_GRAY = "#cbc0a6"
BEZEL_LINE = "#a3967e"
TAUPE_MUTED = "#6a6255"
SKY_SELECT = "#c5d4e2"

AMBER_PIXEL = "#d49b35"
AMIGA_STEEL = "#5d8aa8"
C64_BLUE = "#2b5e8f"

# Classic 6-Color Macintosh / Commodore Rainbow Accents
MAC_GREEN = "#61bb46"
MAC_YELLOW = "#fdb827"
MAC_ORANGE = "#f5821f"
MAC_RED = "#e03a3e"
MAC_PURPLE = "#963d97"
MAC_BLUE = "#009ddc"

RAINBOW = [
    MAC_GREEN,
    MAC_YELLOW,
    MAC_ORANGE,
    MAC_RED,
    MAC_PURPLE,
    MAC_BLUE,
]

SIZES = (24, 32, 48)
FRAME_DELAY_MS = 85

OVERRIDES: dict[str, list[str]] = {
    "alias": ["3085a0e285430894940527032f8b26df", "dnd-link", "link"],
    "all-resize": ["all-scroll", "fleur", "size_all", "move"],
    "col-resize": ["split_h"],
    "context-menu": ["dnd-ask"],
    "copy": ["1081e37283d90000800003c07f3ef6bf", "dnd-copy"],
    "crosshair": ["cross", "cross_reverse", "diamond_cross", "tcross"],
    "default": ["X_cursor", "arrow", "dnd-move", "left_ptr", "top_left_arrow"],
    "ew-resize": ["e-resize", "h_double_arrow", "left_side", "right_side", "sb_h_double_arrow", "size_hor", "w-resize"],
    "grab": ["hand1", "openhand"],
    "grabbing": ["closedhand", "dnd-none"],
    "help": ["d9ce0ab605698f320427677b458ad60b", "question_arrow", "whats_this"],
    "nesw-resize": ["bottom_left_corner", "fd_double_arrow", "ne-resize", "size_bdiag", "sw-resize", "top_right_corner"],
    "not-allowed": ["03b6e0fcb3499374a867c041f52298f0", "crossed_circle", "forbidden", "no-drop"],
    "ns-resize": ["bottom_side", "n-resize", "s-resize", "sb_v_double_arrow", "size_ver", "top_side", "v_double_arrow"],
    "nwse-resize": ["bd_double_arrow", "bottom_right_corner", "nw-resize", "se-resize", "size_fdiag", "top_left_corner"],
    "pointer": ["9d800788f1b08800ae810202380a0822", "e29285e634086352946a0e7090d73106", "hand", "hand2", "pointing_hand"],
    "progress": ["08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599", "half-busy", "left_ptr_watch"],
    "row-resize": ["split_v"],
    "text": ["ibeam", "xterm"],
    "wait": ["watch"],
}

HOTSPOTS: dict[str, tuple[float, float]] = {
    "default": (3.0, 2.5),
    "pointer": (11.0, 3.0),
    "text": (16.0, 16.0),
    "vertical-text": (16.0, 16.0),
    "crosshair": (16.0, 16.0),
    "cell": (16.0, 16.0),
    "grab": (16.0, 14.0),
    "grabbing": (16.0, 15.0),
    "all-resize": (16.0, 16.0),
    "ew-resize": (16.0, 16.0),
    "ns-resize": (16.0, 16.0),
    "nwse-resize": (16.0, 16.0),
    "nesw-resize": (16.0, 16.0),
    "col-resize": (16.0, 16.0),
    "row-resize": (16.0, 16.0),
    "not-allowed": (16.0, 16.0),
    "help": (3.0, 2.5),
    "context-menu": (3.0, 2.5),
    "copy": (3.0, 2.5),
    "alias": (3.0, 2.5),
    "zoom-in": (14.0, 14.0),
    "zoom-out": (14.0, 14.0),
    "wait": (16.0, 16.0),
    "progress": (3.0, 2.5),
}


def svg_wrap(body: str) -> str:
    """Clean, filter-free SVG compatible with both librsvg and Hyprcursor."""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">\n'
        "  <defs>\n"
        '    <linearGradient id="espressoCore" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        '      <stop offset="0%" stop-color="#332e26"/>\n'
        f'      <stop offset="50%" stop-color="{ESPRESSO}"/>\n'
        f'      <stop offset="100%" stop-color="{CRT_INK}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="retroPixelAccent" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{AMBER_PIXEL}"/>\n'
        f'      <stop offset="100%" stop-color="{AMIGA_STEEL}"/>\n'
        "    </linearGradient>\n"
        '    <linearGradient id="macRainbow" x1="0%" y1="0%" x2="100%" y2="100%">\n'
        f'      <stop offset="0%" stop-color="{MAC_GREEN}"/>\n'
        f'      <stop offset="20%" stop-color="{MAC_YELLOW}"/>\n'
        f'      <stop offset="40%" stop-color="{MAC_ORANGE}"/>\n'
        f'      <stop offset="60%" stop-color="{MAC_RED}"/>\n'
        f'      <stop offset="80%" stop-color="{MAC_PURPLE}"/>\n'
        f'      <stop offset="100%" stop-color="{MAC_BLUE}"/>\n'
        "    </linearGradient>\n"
        "  </defs>\n"
        f"{body}\n"
        "</svg>\n"
    )


def retro_mac_pointer(scale: float = 1.0) -> str:
    """Classic crisp geometric pointer inspired by 1984 Macintosh / Amiga aesthetics:
    - Dark espresso-charcoal fill (#23201b)
    - Crisp vintage-beige outline (#e8dec8) with subtle ink drop edge for light-mode clarity
    - Subtle amber (#d49b35) / Amiga steel-blue (#5d8aa8) & micro rainbow pixel inner detail
    """
    tf = f' transform="scale({scale:.3f})"' if scale != 1.0 else ""
    pts = "3.0,2.5 3.0,24.4 8.8,19.1 13.0,28.5 16.4,27.0 12.2,17.6 20.6,17.6"
    return (
        f"  <g{tf}>\n"
        # Soft dark drop silhouette for visibility over light vintage-cream windows
        f'    <polygon points="{pts}" transform="translate(1.0, 1.2)" fill="{CRT_INK}" fill-opacity="0.38"/>\n'
        # Crisp Vintage-Beige outer rim (#e8dec8) framed by hairline dark edge for light surfaces
        f'    <polygon points="{pts}" fill="none" stroke="{CRT_INK}" stroke-width="3.6" stroke-linejoin="miter" stroke-miterlimit="3" stroke-opacity="0.48"/>\n'
        f'    <polygon points="{pts}" fill="none" stroke="{BEIGE_OUTLINE}" stroke-width="2.55" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Dark Espresso-Charcoal (#23201b) classic Macintosh geometric pointer body
        f'    <polygon points="{pts}" fill="url(#espressoCore)" stroke="{CRT_INK}" stroke-width="0.55" stroke-linejoin="miter" stroke-miterlimit="3"/>\n'
        # Classic 1984 geometric inner stepped pixel detail (Amber #d49b35 + Steel Blue #5d8aa8 + mini rainbow pips)
        f'    <rect x="5.4" y="8.2" width="2.2" height="2.2" fill="{AMBER_PIXEL}"/>\n'
        f'    <rect x="7.8" y="10.6" width="2.2" height="2.2" fill="{AMIGA_STEEL}"/>\n'
        f'    <rect x="5.4" y="13.0" width="2.2" height="2.2" fill="{MAC_GREEN}"/>\n'
        f'    <rect x="7.8" y="13.0" width="2.2" height="2.2" fill="{MAC_YELLOW}"/>\n'
        f'    <rect x="10.2" y="13.0" width="2.2" height="2.2" fill="{MAC_RED}"/>\n'
        f'    <rect x="12.6" y="13.0" width="2.2" height="2.2" fill="{MAC_BLUE}"/>\n'
        # Subtle amber/steel tail shaft pixel stripe
        f'    <line x1="11.2" y1="20.4" x2="14.1" y2="26.5" stroke="url(#retroPixelAccent)" stroke-width="1.35" stroke-linecap="square"/>\n'
        # Crisp vintage-beige tip pixel highlight
        f'    <polygon points="3.0,2.5 5.6,4.8 4.2,5.8" fill="{BEIGE_OUTLINE}"/>\n'
        "  </g>"
    )


def retro_rainbow_wheel_svg(cx: float, cy: float, r: float, frame_idx: int) -> str:
    """1 of 8 frames of a rotating vintage rainbow disk / segmented wheel cycling
    through classic Macintosh/Commodore accents:
    Green (#61bb46), Yellow (#fdb827), Orange (#f5821f), Red (#e03a3e),
    Purple (#963d97), Blue (#009ddc)."""
    angle = frame_idx * 45.0
    r_hub = r * 0.34

    def wedge_path(rad_outer: float, rad_inner: float, deg0: float, deg1: float) -> str:
        a0, a1 = math.radians(deg0), math.radians(deg1)
        x0, y0 = cx + rad_outer * math.cos(a0), cy + rad_outer * math.sin(a0)
        x1, y1 = cx + rad_outer * math.cos(a1), cy + rad_outer * math.sin(a1)
        x2, y2 = cx + rad_inner * math.cos(a1), cy + rad_inner * math.sin(a1)
        x3, y3 = cx + rad_inner * math.cos(a0), cy + rad_inner * math.sin(a0)
        large = 1 if (deg1 - deg0) > 180 else 0
        return (
            f"M {x0:.2f},{y0:.2f} "
            f"A {rad_outer:.2f},{rad_outer:.2f} 0 {large},1 {x1:.2f},{y1:.2f} "
            f"L {x2:.2f},{y2:.2f} "
            f"A {rad_inner:.2f},{rad_inner:.2f} 0 {large},0 {x3:.2f},{y3:.2f} Z"
        )

    wedges = []
    for k, col in enumerate(RAINBOW):
        a_start = angle + k * 60.0 + 3.0
        a_end = angle + (k + 1) * 60.0 - 3.0
        wedges.append(
            f'    <path d="{wedge_path(r, r_hub + 0.8, a_start, a_end)}" fill="{col}" stroke="{ESPRESSO}" stroke-width="0.45"/>'
        )

    # Floppy/disk spindle notch rotating with wheel
    notch_a = math.radians(angle - 90.0)
    nx = cx + (r_hub * 0.55) * math.cos(notch_a)
    ny = cy + (r_hub * 0.55) * math.sin(notch_a)

    return (
        "  <g>\n"
        # Soft drop shadow + dark espresso rim + vintage beige bezel ring
        f'    <circle cx="{cx + 0.7:.2f}" cy="{cy + 0.8:.2f}" r="{r + 2.3:.2f}" fill="{CRT_INK}" fill-opacity="0.32"/>\n'
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r + 2.3:.2f}" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.35"/>\n'
        + "\n".join(wedges) + "\n"
        # Center vintage floppy hub
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r_hub:.2f}" fill="{BEIGE_OUTLINE}" stroke="{ESPRESSO}" stroke-width="1.15"/>\n'
        f'    <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{max(1.1, r * 0.14):.2f}" fill="{ESPRESSO}"/>\n'
        f'    <circle cx="{nx:.2f}" cy="{ny:.2f}" r="{max(0.8, r * 0.09):.2f}" fill="{AMBER_PIXEL}"/>\n'
        "  </g>"
    )


def arrow_double_svg(angle_deg: float, accent: str = AMBER_PIXEL) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <path d="M 3.5,16 L 10.5,10.5 L 10.5,13.6 L 21.5,13.6 L 21.5,10.5 L 28.5,16 L 21.5,21.5 L 21.5,18.4 L 10.5,18.4 L 10.5,21.5 Z" '
        f'fill="none" stroke="{CRT_INK}" stroke-width="3.0" stroke-linejoin="miter" stroke-opacity="0.40"/>\n'
        f'    <path d="M 3.5,16 L 10.5,10.5 L 10.5,13.6 L 21.5,13.6 L 21.5,10.5 L 28.5,16 L 21.5,21.5 L 21.5,18.4 L 10.5,18.4 L 10.5,21.5 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.8" stroke-linejoin="miter"/>\n'
        f'    <rect x="14.2" y="14.2" width="3.6" height="3.6" fill="{accent}"/>\n'
        "  </g>"
    )


def split_resize_svg(angle_deg: float) -> str:
    return (
        f'  <g transform="rotate({angle_deg} 16 16)">\n'
        f'    <rect x="14.0" y="4.5" width="4.0" height="23" rx="1.2" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.5"/>\n'
        f'    <line x1="16" y1="6.5" x2="16" y2="25.5" stroke="url(#retroPixelAccent)" stroke-width="1.4" stroke-linecap="square"/>\n'
        f'    <polygon points="3.5,16 11,11 11,21" fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.6" stroke-linejoin="miter"/>\n'
        f'    <polygon points="28.5,16 21,11 21,21" fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.6" stroke-linejoin="miter"/>\n'
        "  </g>"
    )


def badge_on_pointer(badge_body: str) -> str:
    return retro_mac_pointer(0.84) + "\n" + badge_body


def build_svg_map() -> dict[str, list[str]]:
    svgs: dict[str, list[str]] = {}

    svgs["default"] = [svg_wrap(retro_mac_pointer())]

    # Classic crisp pointing hand with retro pixel cuff stripe
    svgs["pointer"] = [svg_wrap(
        f'  <path d="M 11,3.2 C 12.6,3.2 13.4,4.4 13.4,6 L 13.4,12.5 L 15.6,11.6 C 17,11.6 17.8,12.5 18,13.6 '
        f'L 20.1,12.9 C 21.5,12.9 22.4,13.8 22.5,15 L 24.4,14.8 C 25.6,15 26.3,16 26.3,17.4 L 25.7,22.8 '
        f'C 25.3,26.2 22.5,28.5 18.8,28.5 L 13.8,28.5 C 10.9,28.5 8.8,26.8 7.5,24.2 L 4.8,18.8 '
        f'C 4.1,17.3 4.8,15.8 6.3,15.5 C 7.5,15.3 8.4,16 9.1,17.2 L 9.1,6 C 9.1,4.4 9.7,3.2 11,3.2 Z" '
        f'fill="none" stroke="{CRT_INK}" stroke-width="3.2" stroke-linejoin="round" stroke-opacity="0.38"/>\n'
        f'  <path d="M 11,3.2 C 12.6,3.2 13.4,4.4 13.4,6 L 13.4,12.5 L 15.6,11.6 C 17,11.6 17.8,12.5 18,13.6 '
        f'L 20.1,12.9 C 21.5,12.9 22.4,13.8 22.5,15 L 24.4,14.8 C 25.6,15 26.3,16 26.3,17.4 L 25.7,22.8 '
        f'C 25.3,26.2 22.5,28.5 18.8,28.5 L 13.8,28.5 C 10.9,28.5 8.8,26.8 7.5,24.2 L 4.8,18.8 '
        f'C 4.1,17.3 4.8,15.8 6.3,15.5 C 7.5,15.3 8.4,16 9.1,17.2 L 9.1,6 C 9.1,4.4 9.7,3.2 11,3.2 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.9" stroke-linejoin="round"/>\n'
        f'  <line x1="11.2" y1="6.4" x2="11.2" y2="15.0" stroke="{AMBER_PIXEL}" stroke-width="1.45" stroke-linecap="square"/>\n'
        f'  <line x1="12.0" y1="24.6" x2="21.4" y2="24.6" stroke="url(#macRainbow)" stroke-width="2.0" stroke-linecap="square"/>'
    )]

    # Classic Macintosh I-beam text cursor (dark espresso core with crisp beige halo)
    svgs["text"] = [svg_wrap(
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{BEIGE_OUTLINE}" stroke-width="4.8" stroke-linecap="square"/>\n'
        f'  <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{ESPRESSO}" stroke-width="2.2" stroke-linecap="square"/>\n'
        f'  <line x1="12.8" y1="16" x2="19.2" y2="16" stroke="{AMBER_PIXEL}" stroke-width="1.9" stroke-linecap="square"/>'
    )]

    svgs["vertical-text"] = [svg_wrap(
        f'  <g transform="rotate(90 16 16)">\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{BEIGE_OUTLINE}" stroke-width="4.8" stroke-linecap="square"/>\n'
        f'    <path d="M 10.5,4.5 L 21.5,4.5 M 10.5,27.5 L 21.5,27.5 M 16,4.5 L 16,27.5" '
        f'fill="none" stroke="{ESPRESSO}" stroke-width="2.2" stroke-linecap="square"/>\n'
        f'    <line x1="12.8" y1="16" x2="19.2" y2="16" stroke="{AMBER_PIXEL}" stroke-width="1.9" stroke-linecap="square"/>\n'
        "  </g>"
    )]

    # Retro CAD / MacDraw crosshair
    svgs["crosshair"] = [svg_wrap(
        f'  <rect x="9.5" y="9.5" width="13" height="13" fill="none" stroke="{BEIGE_OUTLINE}" stroke-width="3.2"/>\n'
        f'  <rect x="9.5" y="9.5" width="13" height="13" fill="none" stroke="{ESPRESSO}" stroke-width="1.4"/>\n'
        f'  <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{BEIGE_OUTLINE}" stroke-width="4.0" stroke-linecap="square"/>\n'
        f'  <path d="M 16,3.5 L 16,11.5 M 16,20.5 L 16,28.5 M 3.5,16 L 11.5,16 M 20.5,16 L 28.5,16" '
        f'stroke="{ESPRESSO}" stroke-width="1.9" stroke-linecap="square"/>\n'
        f'  <rect x="14.5" y="14.5" width="3.0" height="3.0" fill="{AMBER_PIXEL}"/>'
    )]

    svgs["cell"] = [svg_wrap(
        f'  <path d="M 13,4.5 H 19 V 13 H 27.5 V 19 H 19 V 27.5 H 13 V 19 H 4.5 V 13 H 13 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.9" stroke-linejoin="miter"/>\n'
        f'  <rect x="14.3" y="14.3" width="3.4" height="3.4" fill="{MAC_GREEN}"/>'
    )]

    # Open grab hand
    svgs["grab"] = [svg_wrap(
        f'  <path d="M 10,12 L 10,7.5 C 10,6.3 12.2,6.3 12.2,7.5 L 12.2,12 L 13.8,6.5 C 13.8,5.3 16.2,5.3 16.2,6.5 '
        f'L 16.2,12 L 17.8,7.2 C 17.8,6 20.2,6 20.2,7.2 L 20.2,12.5 L 21.8,9.5 C 21.8,8.4 24,8.6 24,10 L 24,19 '
        f'C 24,23.5 21,26.8 16.5,26.8 L 13.5,26.8 C 9.8,26.8 7.5,24.2 6.8,20.5 L 5.8,14.8 C 5.6,13.4 7.6,12.6 8.6,14 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.9" stroke-linejoin="round"/>\n'
        f'  <line x1="11" y1="22.8" x2="20.5" y2="22.8" stroke="url(#retroPixelAccent)" stroke-width="1.8" stroke-linecap="square"/>'
    )]

    # Closed grab fist
    svgs["grabbing"] = [svg_wrap(
        f'  <path d="M 8.5,14.5 C 8.5,11.2 11,10 13.2,11 C 14.5,9.8 17.5,9.8 18.8,11 C 21,10.2 23.5,11.6 23.5,14.5 '
        f'L 23.5,20 C 23.5,24.2 20.5,26.8 16.2,26.8 L 13.8,26.8 C 10,26.8 8,24 8,20 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.9" stroke-linejoin="round"/>\n'
        f'  <line x1="11.5" y1="22.4" x2="20" y2="22.4" stroke="{AMBER_PIXEL}" stroke-width="1.8" stroke-linecap="square"/>'
    )]

    # 4-way move / all-resize
    svgs["all-resize"] = [svg_wrap(
        f'  <path d="M 16,3 L 20.5,8.5 H 17.8 V 14.2 H 23.5 V 11.5 L 29,16 L 23.5,20.5 V 17.8 H 17.8 V 23.5 H 20.5 '
        f'L 16,29 L 11.5,23.5 H 14.2 V 17.8 H 8.5 V 20.5 L 3,16 L 8.5,11.5 V 14.2 H 14.2 V 8.5 H 11.5 Z" '
        f'fill="url(#espressoCore)" stroke="{BEIGE_OUTLINE}" stroke-width="1.75" stroke-linejoin="miter"/>\n'
        f'  <rect x="14.2" y="14.2" width="3.6" height="3.6" fill="{AMIGA_STEEL}"/>'
    )]

    svgs["ew-resize"] = [svg_wrap(arrow_double_svg(0, AMIGA_STEEL))]
    svgs["ns-resize"] = [svg_wrap(arrow_double_svg(90, AMBER_PIXEL))]
    svgs["nwse-resize"] = [svg_wrap(arrow_double_svg(45, MAC_GREEN))]
    svgs["nesw-resize"] = [svg_wrap(arrow_double_svg(-45, MAC_ORANGE))]
    svgs["col-resize"] = [svg_wrap(split_resize_svg(0))]
    svgs["row-resize"] = [svg_wrap(split_resize_svg(90))]

    # Retro Apple Red not-allowed
    svgs["not-allowed"] = [svg_wrap(
        f'  <circle cx="16" cy="16" r="10.4" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="2.0"/>\n'
        f'  <circle cx="16" cy="16" r="8.0" fill="none" stroke="{MAC_RED}" stroke-width="2.3"/>\n'
        f'  <line x1="10.3" y1="10.3" x2="21.7" y2="21.7" stroke="{MAC_YELLOW}" stroke-width="2.3" stroke-linecap="square"/>'
    )]

    # Help badge
    svgs["help"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="16.5" y="17.2" width="12.2" height="12.2" rx="2.0" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.5"/>\n'
        f'  <rect x="17.7" y="18.4" width="9.8" height="9.8" rx="1.2" fill="none" stroke="{AMIGA_STEEL}" stroke-width="1.1"/>\n'
        f'  <text x="22.6" y="26.8" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="10.5" fill="{BEIGE_OUTLINE}">?</text>'
    ))]

    # Context menu badge (mini classic Mac window menu)
    svgs["context-menu"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="16.8" y="18.0" width="12.0" height="11.0" rx="1.2" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.45"/>\n'
        f'  <line x1="19.2" y1="21.0" x2="26.4" y2="21.0" stroke="{MAC_GREEN}" stroke-width="1.35" stroke-linecap="square"/>\n'
        f'  <line x1="19.2" y1="23.5" x2="26.4" y2="23.5" stroke="{MAC_YELLOW}" stroke-width="1.35" stroke-linecap="square"/>\n'
        f'  <line x1="19.2" y1="26.0" x2="24.8" y2="26.0" stroke="{MAC_BLUE}" stroke-width="1.35" stroke-linecap="square"/>'
    ))]

    # Copy badge
    svgs["copy"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="16.8" y="17.6" width="11.6" height="11.6" rx="2.0" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.45"/>\n'
        f'  <path d="M 22.6,20.2 V 26.6 M 19.4,23.4 H 25.8" stroke="{MAC_GREEN}" stroke-width="2.0" stroke-linecap="square"/>'
    ))]

    # Alias / link badge
    svgs["alias"] = [svg_wrap(badge_on_pointer(
        f'  <rect x="16.8" y="17.6" width="11.6" height="11.6" rx="2.0" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.45"/>\n'
        f'  <path d="M 19.6,26.0 C 19.8,23.0 21.8,21.5 25.0,21.5 M 23.0,19.7 L 25.4,21.5 L 23.0,23.3" '
        f'fill="none" stroke="{AMBER_PIXEL}" stroke-width="1.65" stroke-linecap="square" stroke-linejoin="miter"/>'
    ))]

    # Zoom-in / Zoom-out
    for zname, plus in [("zoom-in", True), ("zoom-out", False)]:
        vert = f'<line x1="13.5" y1="10.4" x2="13.5" y2="16.6" stroke="{AMBER_PIXEL}" stroke-width="1.8" stroke-linecap="square"/>' if plus else ""
        svgs[zname] = [svg_wrap(
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{BEIGE_OUTLINE}" stroke-width="4.2" stroke-linecap="square"/>\n'
            f'  <line x1="19.5" y1="19.5" x2="27.2" y2="27.2" stroke="{ESPRESSO}" stroke-width="2.2" stroke-linecap="square"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="8.2" fill="{ESPRESSO}" stroke="{BEIGE_OUTLINE}" stroke-width="1.95"/>\n'
            f'  <circle cx="13.5" cy="13.5" r="6.4" fill="none" stroke="{AMIGA_STEEL}" stroke-width="1.1"/>\n'
            f'  <line x1="10.4" y1="13.5" x2="16.6" y2="13.5" stroke="{AMBER_PIXEL}" stroke-width="1.8" stroke-linecap="square"/>\n'
            f'  {vert}'
        )]

    # 8-frame rotating vintage rainbow disk / wheel spinner
    svgs["wait"] = [svg_wrap(retro_rainbow_wheel_svg(16.0, 16.0, 10.6, i)) for i in range(8)]
    # 8-frame progress (RetroBeige pointer + rotating rainbow wheel badge)
    svgs["progress"] = [
        svg_wrap(badge_on_pointer(retro_rainbow_wheel_svg(22.4, 23.4, 6.2, i)))
        for i in range(8)
    ]

    return svgs


def render_svg_to_rgba(svg_text: str, size: int, tmp_dir: Path) -> Image.Image:
    svg_path = tmp_dir / "icon.svg"
    png_path = tmp_dir / f"icon_{size}.png"
    svg_path.write_text(svg_text, encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-w", str(size), "-h", str(size), str(svg_path), "-o", str(png_path)],
        check=True,
    )
    with Image.open(png_path) as im:
        return im.convert("RGBA")


def write_xcursor(out_path: Path, frames: list[tuple[int, int, int, int, Image.Image]]) -> None:
    """Write standard Xcursor binary file (premultiplied ARGB little-endian)."""
    ntoc = len(frames)
    toc_entries = bytearray()
    chunks = bytearray()
    cursor_pos = 16 + ntoc * 12

    for size, hx, hy, delay, img in frames:
        w, h = img.size
        rgba = img.tobytes("raw", "RGBA")
        pixels = bytearray(w * h * 4)
        for i in range(0, len(rgba), 4):
            r, g, b, a = rgba[i], rgba[i + 1], rgba[i + 2], rgba[i + 3]
            pr = (r * a + 127) // 255
            pg = (g * a + 127) // 255
            pb = (b * a + 127) // 255
            pixels[i] = pb
            pixels[i + 1] = pg
            pixels[i + 2] = pr
            pixels[i + 3] = a

        toc_entries += struct.pack("<III", 0xFFFD0002, size, cursor_pos)
        chunks += struct.pack("<9I", 36, 0xFFFD0002, size, 1, w, h, hx, hy, delay)
        chunks += pixels
        cursor_pos += 36 + len(pixels)

    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, ntoc)
    out_path.write_bytes(header + toc_entries + chunks)


def write_hlc(
    out_path: Path,
    name: str,
    svg_frames: list[str],
    hx_norm: float,
    hy_norm: float,
    overrides: list[str],
) -> None:
    """Package a native SVG Hyprcursor (.hlc) zip archive."""
    meta_lines = [
        "resize_algorithm = none",
        f"hotspot_x = {hx_norm:.4f}",
        f"hotspot_y = {hy_norm:.4f}",
    ]
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if len(svg_frames) == 1:
            fname = f"{name}.svg"
            meta_lines.append(f"define_size = 0, {fname}")
            zf.writestr(fname, svg_frames[0])
        else:
            for idx, frame in enumerate(svg_frames):
                fname = f"{name}_{idx:02d}.svg"
                meta_lines.append(f"define_size = 0, {fname}, {FRAME_DELAY_MS}")
                zf.writestr(fname, frame)
        for ov in overrides:
            meta_lines.append(f"define_override = {ov}")
        zf.writestr("meta.hl", "\n".join(meta_lines) + "\n")


def resolve_font(pattern: str) -> str:
    return subprocess.check_output(["fc-match", "-f", "%{file}", pattern], text=True).strip()


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def render_cursor_preview_sheet(svg_map: dict[str, list[str]], out_path: Path, tmp_dir: Path) -> None:
    """Render a RetroBeige-styled light vintage cream cursor contact sheet."""
    W, H = 1600, 820
    bg = hex_rgb(PLATINUM_BG)
    surf = hex_rgb(PUTTY_SURF)
    well = hex_rgb(BEZEL_GRAY)
    border = hex_rgb(BEZEL_LINE)
    ink = hex_rgb(CRT_INK)
    fg = hex_rgb(ESPRESSO)
    muted = hex_rgb(TAUPE_MUTED)
    c64 = hex_rgb(C64_BLUE)
    sky = hex_rgb(SKY_SELECT)
    rainbow_rgbs = [hex_rgb(c) for c in RAINBOW]

    img = Image.new("RGBA", (W, H), (*bg, 255))
    draw = ImageDraw.Draw(img)

    # Retro beveled chassis border
    draw.rectangle([14, 14, W - 14, H - 14], outline=(*border, 255), width=2)
    draw.rectangle([22, 22, W - 22, H - 22], outline=(*muted, 180), width=1)

    f_disp_path = resolve_font("Commissioner:style=Bold")
    f_bold_path = resolve_font("JetBrainsMono Nerd Font:style=Bold")
    f_reg_path = resolve_font("JetBrainsMono Nerd Font:style=Regular")
    f_title = ImageFont.truetype(f_disp_path, 46)
    f_sub = ImageFont.truetype(f_reg_path, 14)
    f_badge = ImageFont.truetype(f_bold_path, 13)
    f_name = ImageFont.truetype(f_bold_path, 13)
    f_desc = ImageFont.truetype(f_reg_path, 11)
    f_sec = ImageFont.truetype(f_bold_path, 14)

    # Header
    draw.text((48, 28), "RETROBEIGE", font=f_title, fill=(*ink, 255))
    draw.text((48, 86), "CUSTOM CURSOR PACK  //  VINTAGE CHIPS  •  1984 MAC & AMIGA GEOMETRY  •  #E6DCC6", font=f_sub, fill=(*fg, 235))

    # Spec pill badge
    bx0, by0, bx1, by1 = 958, 44, 1552, 84
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill=(*surf, 255), outline=(*c64, 220), width=1)
    draw.text((bx0 + 20, by0 + 12), "XCURSOR 24/32/48px  •  HYPRCURSOR .HLC  •  94 ENTRIES", font=f_badge, fill=(*ink, 255))

    # Classic 6-color Macintosh/Commodore rainbow stripe
    seg_w = (W - 96) // 6
    for i, col in enumerate(rainbow_rgbs):
        x0 = 48 + i * seg_w
        x1 = (48 + (i + 1) * seg_w - 6) if i < 5 else (W - 48)
        draw.rectangle([x0, 112, x1, 117], fill=(*col, 255))

    grid_items = [
        ("default", "1984 Pointer"),
        ("pointer", "Hand Pointer"),
        ("text", "Mac I-Beam"),
        ("crosshair", "CAD Reticle"),
        ("grab", "Open Hand"),
        ("grabbing", "Grabbed"),
        ("all-resize", "4-Way Move"),
        ("not-allowed", "Apple Stop"),
        ("ew-resize", "Resize H"),
        ("ns-resize", "Resize V"),
        ("nwse-resize", "Resize NW-SE"),
        ("nesw-resize", "Resize NE-SW"),
        ("col-resize", "Split Col"),
        ("row-resize", "Split Row"),
        ("help", "Help Query"),
        ("progress", "Ptr + Wheel"),
    ]

    cols = 8
    margin_x = 48
    gap_x = 14
    card_w = (W - 2 * margin_x - (cols - 1) * gap_x) // cols
    card_h = 178
    row_ys = [136, 330]

    for idx, (cname, cdesc) in enumerate(grid_items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + gap_x)
        y0 = row_ys[r]
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rounded_rectangle([x0, y0, x1, y1], radius=5, fill=(*surf, 255), outline=(*border, 240), width=1)
        top_accent = rainbow_rgbs[idx % len(rainbow_rgbs)]
        draw.rectangle([x0 + 10, y0, x1 - 10, y0 + 3], fill=(*top_accent, 235))

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 12, x1 - 12, y0 + 122
        # Alternate light cream & muted Commodore sky wells to prove crisp visibility on light surfaces
        well_fill = (*bg, 255) if (idx % 2 == 0) else (*sky, 255)
        draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=4, fill=well_fill, outline=(*border, 220), width=1)

        icon = render_svg_to_rgba(svg_map[cname][0], 84, tmp_dir)
        img.alpha_composite(icon, ((sx0 + sx1) // 2 - 42, (sy0 + sy1) // 2 - 42))

        tw1 = draw.textlength(cname, font=f_name)
        tw2 = draw.textlength(cdesc, font=f_desc)
        draw.text(((x0 + x1) / 2 - tw1 / 2, y0 + 132), cname, font=f_name, fill=(*ink, 255))
        draw.text(((x0 + x1) / 2 - tw2 / 2, y0 + 153), cdesc, font=f_desc, fill=(*muted, 245))

    # Bottom 8-frame rotating rainbow disk wheel showcase
    draw.text(
        (48, 532),
        "WAIT SPINNER  //  8-FRAME ROTATING VINTAGE RAINBOW WHEEL (GREEN • YELLOW • ORANGE • RED • PURPLE • BLUE  |  85ms)",
        font=f_sec,
        fill=(*c64, 255),
    )

    box_x0, box_y0, box_x1, box_y1 = 48, 562, W - 48, 760
    draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=6, fill=(*surf, 255), outline=(*border, 245), width=1)

    f_pad_x = 18
    f_gap = 14
    fw = (box_x1 - box_x0 - 2 * f_pad_x - 7 * f_gap) // 8
    for i in range(8):
        fx0 = box_x0 + f_pad_x + i * (fw + f_gap)
        fy0 = box_y0 + 16
        fx1 = fx0 + fw
        fy1 = fy0 + 116
        draw.rounded_rectangle([fx0, fy0, fx1, fy1], radius=4, fill=(*bg, 255), outline=(*border, 230), width=1)

        frame_img = render_svg_to_rgba(svg_map["wait"][i], 84, tmp_dir)
        img.alpha_composite(frame_img, ((fx0 + fx1) // 2 - 42, (fy0 + fy1) // 2 - 42))

        lbl = f"FRAME {i + 1:02d}"
        deg = f"{i * 45}°"
        draw.text(((fx0 + fx1) / 2 - draw.textlength(lbl, font=f_name) / 2, fy1 + 12), lbl, font=f_name, fill=(*ink, 255))
        draw.text(((fx0 + fx1) / 2 - draw.textlength(deg, font=f_desc) / 2, fy1 + 33), deg, font=f_desc, fill=(*c64, 255))

    # Footer
    draw.text(
        (48, 778),
        "PALETTE: ESPRESSO #23201B  •  VINTAGE BEIGE #E8DEC8  •  AMBER #D49B35  •  STEEL #5D8AA8  •  RAINBOW #61BB46 #FDB827 #F5821F #E03A3E #963D97 #009DDC",
        font=f_desc,
        fill=(*fg, 220),
    )
    colophon = "VINTAGE CHIPS  •  BUILT BY TECHAERIS"
    draw.text((W - 48 - draw.textlength(colophon, font=f_desc), 778), colophon, font=f_desc, fill=(*muted, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, format="WEBP", quality=88, method=6)


def enforce_permissions(base_dir: Path) -> None:
    os.chmod(base_dir, 0o755)
    for root, dirs, files in os.walk(base_dir):
        os.chmod(root, 0o755)
        for d in dirs:
            os.chmod(Path(root) / d, 0o755)
        for f in files:
            p = Path(root) / f
            if not p.is_symlink():
                os.chmod(p, 0o644)


def verify_cursor_pack(base_dir: Path) -> None:
    """Validate every manifest, XCursor binary, symlink, and Hyprcursor .hlc archive."""
    for mf in ("index.theme", "manifest.hl"):
        p = base_dir / mf
        assert p.is_file() and p.stat().st_size > 20, f"Invalid or empty manifest: {p}"

    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"

    essential = [
        "default", "left_ptr", "pointer", "text", "wait", "progress",
        "arrow", "crosshair", "help", "move", "not-allowed", "grab",
        "grabbing", "hand1", "hand2", "col-resize", "row-resize",
    ]
    for name in essential:
        p = xcur_dir / name
        assert p.exists(), f"Missing essential XCursor entry: {p}"
        resolved = p.resolve()
        assert resolved.is_file() and resolved.stat().st_size > 64, f"Empty/broken cursor target: {p} -> {resolved}"
        assert resolved.read_bytes()[:4] == b"Xcur", f"Invalid XCursor header: {resolved}"

    for entry in xcur_dir.iterdir():
        resolved = entry.resolve()
        assert resolved.is_file() and resolved.stat().st_size > 64, f"Broken XCursor entry: {entry}"
        assert resolved.read_bytes()[:4] == b"Xcur", f"Invalid XCursor magic: {entry}"

    for hlc in hcur_dir.glob("*.hlc"):
        assert hlc.stat().st_size > 64, f"Empty .hlc archive: {hlc}"
        with zipfile.ZipFile(hlc, "r") as zf:
            names = zf.namelist()
            assert "meta.hl" in names, f"Missing meta.hl in {hlc}"
            svgs = [n for n in names if n.endswith(".svg")]
            assert len(svgs) >= 1, f"Missing SVG payload in {hlc}"
            for s in svgs:
                assert len(zf.read(s)) > 50, f"Empty SVG {s} in {hlc}"


def main() -> int:
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir / THEME_NAME
    xcur_dir = base_dir / "cursors"
    hcur_dir = base_dir / "hyprcursors"
    xcur_dir.mkdir(parents=True, exist_ok=True)
    hcur_dir.mkdir(parents=True, exist_ok=True)

    (base_dir / "index.theme").write_text(
        f"[Icon Theme]\nName={THEME_NAME}\nComment={THEME_COMMENT}\nInherits=Adwaita\n",
        encoding="utf-8",
    )
    (base_dir / "manifest.hl").write_text(
        f"name = {THEME_NAME}\n"
        f"description = {THEME_COMMENT}\n"
        "version = 1.0\n"
        "cursors_directory = hyprcursors\n",
        encoding="utf-8",
    )

    svg_map = build_svg_map()
    alias_count = 0

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for name, frames in svg_map.items():
            hx32, hy32 = HOTSPOTS[name]
            hx_norm = hx32 / 32.0
            hy_norm = hy32 / 32.0
            overrides = OVERRIDES.get(name, [])

            xcursor_frames: list[tuple[int, int, int, int, Image.Image]] = []
            for size in SIZES:
                hx = int(round(hx_norm * size))
                hy = int(round(hy_norm * size))
                delay = FRAME_DELAY_MS if len(frames) > 1 else 50
                for frame_svg in frames:
                    img = render_svg_to_rgba(frame_svg, size, tmp_path)
                    xcursor_frames.append((size, hx, hy, delay, img))
            write_xcursor(xcur_dir / name, xcursor_frames)

            for alias in overrides:
                link_path = xcur_dir / alias
                if link_path.exists() or link_path.is_symlink():
                    link_path.unlink()
                os.symlink(name, link_path)
                alias_count += 1

            write_hlc(hcur_dir / f"{name}.hlc", name, frames, hx_norm, hy_norm, overrides)

        preview_out = script_dir.parent / "assets" / "cursor-preview.webp"
        render_cursor_preview_sheet(svg_map, preview_out, tmp_path)
        print(f"Rendered cursor preview sheet -> {preview_out} ({preview_out.stat().st_size // 1024} KiB)")

    enforce_permissions(base_dir)
    verify_cursor_pack(base_dir)
    print(f"Verified {len(svg_map)} XCursor binaries (24/32/48px, {alias_count} symlinks) + {len(svg_map)} SVG Hyprcursors in {base_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
