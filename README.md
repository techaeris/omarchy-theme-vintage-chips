<div align="center">

<img src="assets/hero.webp" alt="VINTAGE CHIPS Theme for Omarchy 4.6+ Hero Banner" width="100%" />

# VINTAGE CHIPS for Omarchy

**A warm yellowed-beige 1984 Macintosh & Commodore 64 light desktop theme featuring 16 custom-framed vintage computer plates, classic 6-color rainbow borders, and the custom `RetroBeige` cursor pack for Omarchy 4.6+, Arch Linux & Hyprland**

[![Omarchy 4.6+](https://img.shields.io/badge/Omarchy-4.6%2B-2b5e8f?style=for-the-badge&labelColor=e6dcc6)](https://omarchy.org/)
[![Mode: Light](https://img.shields.io/badge/Mode-Light-23201b?style=for-the-badge&labelColor=e6dcc6)](#color-palette--vintage-contrast-matrix)
[![Hyprland](https://img.shields.io/badge/Hyprland-6--Color%20Retro%2045%C2%B0-61bb46?style=for-the-badge&labelColor=e6dcc6)](https://hyprland.org/)
[![Cursors](https://img.shields.io/badge/Cursors-RetroBeige-9e670e?style=for-the-badge&labelColor=e6dcc6)](#custom-cursor-pack--retrobeige)
[![License: MIT](https://img.shields.io/badge/License-MIT-7d357e?style=for-the-badge&labelColor=e6dcc6)](LICENSE)
[![More Themes](https://img.shields.io/badge/Techaeris-Omarchy%20Themes-009ddc?style=for-the-badge&labelColor=e6dcc6)](https://techaeris.com/omarchy-themes-github/)

<br />

### Quick One-Line Install (Omarchy 4.6+)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-vintage-chips
```

</div>

---

## Overview

**VINTAGE CHIPS** (`vintage-chips`) brings the warm, tactile industrial design of classic 1980s personal computers—**Macintosh 128K**, **Apple Lisa**, **Commodore 64**, **Amiga 1200**, **Robotron 1715**, and **IBM PC 5150**—to **Omarchy 4.6+** as a crisp, high-contrast **Light Mode** desktop. Anchored on **Aged Platinum Beige** (`#e6dcc6`), **Warm Putty Plastic** (`#d8ccb2`), and **Bezel Shadow Gray** (`#cbc0a6`) surfaces with **Deep Espresso Charcoal** (`#23201b`) and **CRT Ink Black** (`#12100d`) typography, the palette pairs **Muted Commodore Sky** (`#c5d4e2`) selection highlights with **Commodore 64 Blue** (`#2b5e8f`) and classic 6-color retro rainbow accents—validated via `omarchy agent look theme` (`problems: none`).

> **16 Curated Polaroid Plates & License Exclusion:** Every wallpaper in [`backgrounds/`](backgrounds/) frames curated vintage computer photography as a slightly aged **Polaroid instant photograph** (warm `#f2ede0` → `#e3dac6` photographic stock, classic 3.3× taller bottom chin with charcoal-sepia `#3b352c` plate caption, subtle 1980s film pass, alternating `-1.8°` to `+1.8°` organic tilt, and natural soft drop shadow) resting atop a native `2880x1800` (16:10) WebP (`-quality 82`, stripped metadata) matte ABS vintage-beige blueprint desk canvas with strict aspect-ratio containment (zero cropping or stretching), corner screws & cooling vents, classic 6-color rainbow accent stripe, balanced spec-card & hardware line-art flanks for portrait/square plates, and a subtle `BUILT BY TECHAERIS` watermark. **The MIT License in [`LICENSE`](LICENSE) covers all theme configs, scripts, CSS, QML, cursor builders/packs, and framing overlays, and does NOT apply to the curated source artwork/wallpapers** (see [`CREDITS.md`](CREDITS.md)).

Built natively on Omarchy 4.6's `colors.toml` template engine—shipping **zero `.lua` or terminal config overrides**—so both `omarchy-theme-install` and `./install.sh` apply cleanly without dropped files.

### What Is Themed

- **Omarchy 4.6 Native Palette ([`colors.toml`](colors.toml)):** Drives Hyprland `45deg` 6-color retro rainbow active window borders (`#61bb46` → `#fdb827` → `#f5821f` → `#e03a3e` → `#963d97` → `#009ddc`), Bezel Shadow Gray inactive borders (`#cbc0a6`), **Foot**, **Ghostty**, **Alacritty**, **Kitty**, **Neovim**, **Helix**, **VS Code**, **Qt**, **Obsidian**, **fcitx5**, and RGB keyboard lighting directly via Omarchy's template engine.
- **Omarchy 4.6 Shell & Waybar ([`shell.toml`](shell.toml), [`waybar.css`](waybar.css)):** Skins the bar, launcher, Omarchy menu, notifications, OSD, polkit prompts, background picker, and lockscreen with Aged Platinum Beige, Warm Putty Plastic, Muted Commodore Sky selection (`#c5d4e2`), and Commodore 64 Blue accents.
- **System Monitors, Browsers & Icons ([`btop.theme`](btop.theme), [`chromium.theme`](chromium.theme), [`icons.theme`](icons.theme)):** Light vintage telemetry graphs for `btop`, matching Chromium/Helium chrome (`230,220,198`), and `Yaru-blue` icon tinting.
- **GTK 3 & GTK 4 ([`gtk.css`](gtk.css) + [`hooks/60-gtk-css-sync`](hooks/60-gtk-css-sync)):** Cohesive `#e6dcc6` windows, `#efe7d5` views, `#d8ccb2` sidebars & headerbars, `#c5d4e2` selection highlights, and Commodore Blue accents across GTK 3 & GTK 4 apps.
- **File Managers (Strata & Flea):** Live Omarchy sync plus a standalone [`strata.toml`](strata.toml) custom palette for Strata's theme library.
- **16 Framed `2880x1800` WebP Wallpapers ([`backgrounds/`](backgrounds/)):** All 16 curated vintage computer plates preserved with strict aspect containment (7 landscape + 8 portrait + 1 flanked square), cleanly regenerable via [`scripts/adapt-wallpapers.sh`](scripts/adapt-wallpapers.sh).
- **Custom Cursor Pack ([`cursors/RetroBeige/`](cursors/RetroBeige/)):** Dual multi-size XCursor (`24`, `32`, `48` px, 94 entries & symlinks) + native SVG Hyprcursor (`24` `.hlc` archives) featuring a 1984 Macintosh / Amiga geometric Espresso-Charcoal & Vintage-Beige pointer with amber/steel pixel details and an **8-frame rotating 6-color vintage rainbow disk wheel**, backed by pre-flight visibility verification and safe `Adwaita` fallback in [`install.sh`](install.sh).
- **2 Lockscreen Explorer QML Presets ([`lock-designs/ClassicMac.qml`](lock-designs/ClassicMac.qml) & [`lock-designs/CommodorePrompt.qml`](lock-designs/CommodorePrompt.qml)):** Minimalist vintage beige Macintosh screen frame (`ClassicMac.qml`) and classic Commodore 64 blue window card floating over the desktop wallpaper (`CommodorePrompt.qml`).
- **Fastfetch Telemetry Layout ([`fastfetch/`](fastfetch/)):** Minimalist 3.5" floppy disk & DIP-40 chip ASCII emblem ([`fastfetch/vintage-chips.txt`](fastfetch/vintage-chips.txt)) paired with high-contrast dark-on-light system telemetry ([`fastfetch/config.jsonc`](fastfetch/config.jsonc)).
- **Custom ASCII Screensaver ([`screensaver/vintage-chips.txt`](screensaver/vintage-chips.txt)):** Zero-wrap `68×20` UTF-8 block-art retro computer, DIP-40 chip & floppy disk emblem with tracked-out `VINTAGE CHIPS` wordmark for `omarchy-screensaver` / `tte`.
- **Self-Contained Discord / Vencord Theme ([`vencord.theme.css`](vencord.theme.css)):** Vintage cream & warm putty light surfaces with high-contrast espresso charcoal text and classic Apple/C64 accents for Vencord, Vesktop, and BetterDiscord (zero external `@import` dependencies).

---

## Terminal & Editor Legibility Note (Light Mode)

> **Tip for Translucent Terminals & Editors (Ghostty / Antigravity):**
> Because **VINTAGE CHIPS** uses a light yellowed-cream (`#e6dcc6`) palette, faint or dimmed text, inline comments, and muted links can look washed out in translucent terminals and editors (such as **Ghostty** or **Antigravity**) when background opacity or blur is enabled over detailed wallpapers. For razor-sharp contrast:
>
> 1. **Use opaque terminal/editor backgrounds:** Set `background-opacity = 1.0` in `~/.config/ghostty/config` (or add an opaque Hyprland window rule for Ghostty / Antigravity):
>    ```ini
>    # ~/.config/ghostty/config
>    background-opacity = 1.0
>    ```
>    ```ini
>    # Optional Hyprland window rule (~/.config/hypr/looknfeel.conf)
>    windowrulev2 = opacity 1.0 1.0, class:^(com\.mitchellh\.ghostty|antigravity)$
>    ```
> 2. **Optionally deepen foreground/muted/link tokens:** If you prefer even heavier ink contrast in [`colors.toml`](colors.toml), darken these four keys and re-apply (`omarchy theme set "Vintage Chips"`):
>    ```toml
>    foreground = "#12100d"
>    color7 = "#12100d"
>    color8 = "#4a4338"
>    color4 = "#1d466d"
>    ```
> 3. **Sharpen editor typography:** Increasing your terminal/editor font weight slightly (e.g., Medium `500`) or disabling translucent background blur in **Antigravity** and other GUI editors makes light-mode text significantly crisper during long coding sessions.

---

## Desktop Showcase

<div align="center">
  <img src="preview.png" alt="VINTAGE CHIPS Desktop Showcase" width="100%" />
  <br />
  <em>Omarchy 4.6 light desktop featuring Hero Plate 01 (<code>01-commodore-amiga-1200.webp</code>), 45° 6-color retro rainbow active window border, themed shell bar, Vintage Chips Fastfetch telemetry, and ANSI palette swatches</em>
</div>

---

## Color Palette — Vintage Contrast Matrix

All foreground and semantic accent colors are validated against **Aged Platinum Beige** (`#e6dcc6`) via `omarchy agent look theme` (`problems: none`). Body typography achieves **11.92:1 / 13.94:1 (WCAG AAA)**.

| Role | Name | Hex | Contrast on `#e6dcc6` |
| :--- | :--- | :---: | :---: |
| Background (`color0`) | Aged Platinum Beige | `#e6dcc6` | — |
| Secondary Surface | Warm Putty Plastic | `#d8ccb2` | — |
| Raised Surface (`color8`) | Bezel Shadow Gray | `#cbc0a6` | — |
| Selection Background | Muted Commodore Sky | `#c5d4e2` | `12.56:1` (`#12100d` on sel) |
| Foreground (`color7`) | Deep Espresso Charcoal | `#23201b` | `11.92:1` (AAA) |
| Bright Foreground (`color15`) | CRT Ink Black | `#12100d` | `13.94:1` (AAA) |
| Muted / Dark Foreground | Faded Keycap Taupe | `#6a6255` | `4.42:1` (AA) |
| Red (`color1` / `color9`) | Classic Apple Red | `#b83232` / `#d94848` | `4.35:1` / `3.10:1` |
| Green (`color2` / `color10`) | Phosphor / Apple Green | `#3d8c30` / `#55a846` | `3.09:1` / `2.18:1` |
| Yellow / Amber (`color3` / `color11`) | Warm CRT Amber | `#9e670e` / `#b57a18` | `3.50:1` / `2.68:1` |
| Blue (`color4` / `color12`) | Commodore 64 Blue *(Primary Accent)* | `#2b5e8f` / `#3e7cb5` | `4.97:1` (AA) / `3.24:1` |
| Magenta / Purple (`color5` / `color13`) | Classic Plum | `#7d357e` / `#9c4b9e` | `5.75:1` (AA) / `3.94:1` |
| Cyan (`color6` / `color14`) | Retro Teal | `#1c7c94` / `#2c9ab8` | `3.54:1` / `2.40:1` |
| Hyprland Active Border | Classic 6-Color Rainbow (`45deg`) | `#61bb46` → `#fdb827` → `#f5821f` → `#e03a3e` → `#963d97` → `#009ddc` | — |

---

## 16-Plate Archive Gallery (`2880x1800` WebP)

All **16 curated plates** are preserved with strict aspect containment (zero cropping or stretching) inside [`backgrounds/`](backgrounds/) as slightly aged **Polaroid instant photos** with alternating `-1.8°` to `+1.8°` tilts, soft drop shadows, subtle 1980s film aging, and charcoal-sepia chin captions—highlighting **7 landscape** and **9 flanked portrait/square** (`Plates 02, 04, 06, 08, 10, 12, 14, 15, 16`) layouts over the vintage cream desk canvas. Click any thumbnail to view the full `2880x1800` WebP master.

<div align="center">

#### Hero Plate `01 / 16` — *Commodore Amiga 1200* (*Bomb Jack • 1084S Monitor • Landscape*)

[![Plate 01 Commodore Amiga 1200](assets/preview-01-commodore-amiga-1200.webp)](backgrounds/01-commodore-amiga-1200.webp)

</div>

| `PLATE 02 / 16` *(Portrait • Floppy)*<br/>*Macintosh 128K (1984)* | `PLATE 03 / 16` *(Landscape)*<br/>*Apple Lisa Workstation* | `PLATE 04 / 16` *(Portrait • DIP Chip)*<br/>*Macintosh Classic Badge* |
| :---: | :---: | :---: |
| [![Plate 02](assets/preview-02-macintosh-128k-1984.webp)](backgrounds/02-macintosh-128k-1984.webp) | [![Plate 03](assets/preview-03-apple-lisa-workstation.webp)](backgrounds/03-apple-lisa-workstation.webp) | [![Plate 04](assets/preview-04-macintosh-classic-badge.webp)](backgrounds/04-macintosh-classic-badge.webp) |

| `PLATE 05 / 16` *(Landscape)*<br/>*Commodore PET CBM* | `PLATE 06 / 16` *(Portrait • Vents)*<br/>*Beige CRT Workstation* | `PLATE 07 / 16` *(Landscape)*<br/>*Macintosh SE Chassis* |
| :---: | :---: | :---: |
| [![Plate 05](assets/preview-05-commodore-pet-cbm.webp)](backgrounds/05-commodore-pet-cbm.webp) | [![Plate 06](assets/preview-06-beige-crt-workstation.webp)](backgrounds/06-beige-crt-workstation.webp) | [![Plate 07](assets/preview-07-macintosh-se-chassis.webp)](backgrounds/07-macintosh-se-chassis.webp) |

| `PLATE 08 / 16` *(Portrait • Floppy)*<br/>*Robotron 1715 Terminal* | `PLATE 09 / 16` *(Landscape)*<br/>*Green Phosphor Apple II* | `PLATE 10 / 16` *(Portrait • Vents)*<br/>*Macintosh Classic Study* |
| :---: | :---: | :---: |
| [![Plate 08](assets/preview-08-robotron-1715-terminal.webp)](backgrounds/08-robotron-1715-terminal.webp) | [![Plate 09](assets/preview-09-green-phosphor-apple-ii.webp)](backgrounds/09-green-phosphor-apple-ii.webp) | [![Plate 10](assets/preview-10-macintosh-classic-study.webp)](backgrounds/10-macintosh-classic-study.webp) |

| `PLATE 11 / 16` *(Landscape)*<br/>*Retro Mac Studio* | `PLATE 12 / 16` *(Portrait • DIP Chip)*<br/>*Macintosh Desk Setup* | `PLATE 13 / 16` *(Landscape)*<br/>*Macintosh Classic II* |
| :---: | :---: | :---: |
| [![Plate 11](assets/preview-11-retro-mac-studio.webp)](backgrounds/11-retro-mac-studio.webp) | [![Plate 12](assets/preview-12-macintosh-desk-setup.webp)](backgrounds/12-macintosh-desk-setup.webp) | [![Plate 13](assets/preview-13-macintosh-classic-ii.webp)](backgrounds/13-macintosh-classic-ii.webp) |

| `PLATE 14 / 16` *(Portrait • Floppy)*<br/>*Macintosh Classic Monolith* | `PLATE 15 / 16` *(Portrait • Vents)*<br/>*Noir Microcomputer* | `PLATE 16 / 16` *(Square • DIP Chip)*<br/>*IBM PC 5150 Desk* |
| :---: | :---: | :---: |
| [![Plate 14](assets/preview-14-macintosh-classic-monolith.webp)](backgrounds/14-macintosh-classic-monolith.webp) | [![Plate 15](assets/preview-15-noir-microcomputer.webp)](backgrounds/15-noir-microcomputer.webp) | [![Plate 16](assets/preview-16-ibm-pc-5150-desk.webp)](backgrounds/16-ibm-pc-5150-desk.webp) |

See [`CREDITS.md`](CREDITS.md) for the complete 16-plate index and artwork attribution details.

---

## Custom Cursor Pack — `RetroBeige`

<div align="center">
  <img src="assets/cursor-preview.webp" alt="RetroBeige Custom Cursor Pack Preview" width="100%" />
</div>

The bundled **`RetroBeige`** cursor pack ships both **multi-size XCursor** (`24`, `32`, `48` px, 94 entries & symlinks including `default`, `left_ptr`, `pointer`, `text`, `wait`, `progress`, `arrow`, `crosshair`, `help`, `move`, `not-allowed`, `grab`, `grabbing`, `hand1`, `hand2`, `col-resize`, `row-resize`) and **native SVG Hyprcursor** (`24` `.hlc` archives) with validated `index.theme` and `manifest.hl` metadata (`755` directories, `644` files):

- **Pointer (`default` / `left_ptr`):** Classic geometric 1984 Macintosh / Amiga pointer with Dark Espresso-Charcoal fill (`#23201b`), crisp Vintage-Beige outline (`#e8dec8`), and subtle amber (`#d49b35`), steel-blue (`#5d8aa8`), and six-color rainbow pixel inner detail.
- **Animated Wait Spinner (`wait` / `progress`):** 8-frame rotating vintage rainbow disk wheel cycling through classic Macintosh/Commodore accents (`#61bb46`, `#fdb827`, `#f5821f`, `#e03a3e`, `#963d97`, `#009ddc`).
- **Pre-Flight Visibility Safety:** [`install.sh`](install.sh) installs `RetroBeige` into both `~/.icons/RetroBeige/` and `~/.local/share/icons/RetroBeige/`, validates every XCursor binary and `.hlc` archive via `file` and size checks, applies via `hyprctl setcursor RetroBeige 24` and `gsettings`, and automatically falls back safely to `Adwaita` with a loud warning if any asset ever fails validation.

```bash
mkdir -p ~/.icons ~/.local/share/icons
cp -a cursors/RetroBeige ~/.icons/RetroBeige
cp -a cursors/RetroBeige ~/.local/share/icons/RetroBeige
hyprctl setcursor RetroBeige 24
gsettings set org.gnome.desktop.interface cursor-theme "RetroBeige"
```

---

## Lockscreen Explorer QML Presets

Two custom QML lockscreen presets are included in [`lock-designs/`](lock-designs/) for **Omarchy Lockscreen Explorer**:

| `ClassicMac.qml` — Vintage Beige Frame | `CommodorePrompt.qml` — C64 Blue Window Card |
| :---: | :---: |
| ![ClassicMac Lockscreen Preview](assets/lockscreen-classic-mac.webp) | ![CommodorePrompt Lockscreen Preview](assets/lockscreen-commodore-prompt.webp) |
| Minimalist Aged Platinum Beige (`#e6dcc6`) & Warm Putty (`#d8ccb2`) screen frame with crisp Deep Espresso Charcoal clock, tiny 6-color Macintosh rainbow stripe accent, live weather readout, and centered passcode input. | Classic Commodore 64 Blue (`#2b5e8f`) window card framed in Muted Commodore Sky (`#c5d4e2`) floating over the vintage cream desktop wallpaper with authentic `BASIC V2` / `READY.` styling and crisp monospace clock. |

```bash
mkdir -p ~/.config/omarchy/lock-designs
cp lock-designs/ClassicMac.qml lock-designs/CommodorePrompt.qml ~/.config/omarchy/lock-designs/
omarchy-shell lock rescanDesigns
```

---

## Fastfetch Telemetry Layout

<div align="center">
  <img src="assets/fastfetch-preview.webp" alt="VINTAGE CHIPS Fastfetch Preview" width="90%" />
</div>

[`fastfetch/vintage-chips.txt`](fastfetch/vintage-chips.txt) and [`fastfetch/config.jsonc`](fastfetch/config.jsonc) pair a minimalist **3.5" floppy disk & DIP-40 chip** ASCII emblem with high-contrast charcoal, Commodore 64 Blue, and retro rainbow telemetry tuned for light backgrounds.

```bash
mkdir -p ~/.config/fastfetch
cp fastfetch/config.jsonc fastfetch/vintage-chips.txt ~/.config/fastfetch/
fastfetch
```

---

## Custom ASCII Screensaver

<div align="center">
  <img src="assets/screensaver-preview.webp" alt="VINTAGE CHIPS Custom ASCII Screensaver Preview" width="88%" />
</div>

[`screensaver/vintage-chips.txt`](screensaver/vintage-chips.txt) renders a zero-wrap `68×20` UTF-8 block-art **retro computer, 6502 DIP-40 chip & 3.5" floppy disk** emblem paired with a tracked-out `VINTAGE CHIPS` wordmark engineered for `omarchy-screensaver` / `tte`.

```bash
cp ~/.config/omarchy/branding/screensaver.txt ~/.config/omarchy/branding/screensaver.txt.bak.$(date +%Y%m%d-%H%M%S)
cp screensaver/vintage-chips.txt ~/.config/omarchy/branding/screensaver.txt
```

---

## Discord / Vencord Theme

A self-contained [`vencord.theme.css`](vencord.theme.css) theme file (compatible with **Vencord**, **Vesktop**, and **BetterDiscord**, with zero external `@import` dependencies) maps Discord light surfaces, active channel rails, mentions, code blocks, and buttons strictly to the **VINTAGE CHIPS** Aged Platinum Beige & Commodore palette.

1. Copy [`vencord.theme.css`](vencord.theme.css) into your Discord client's `themes/` directory:
   ```bash
   # Vesktop
   mkdir -p ~/.config/vesktop/themes
   cp vencord.theme.css ~/.config/vesktop/themes/vintage-chips.theme.css

   # Vencord (standalone)
   mkdir -p ~/.config/Vencord/themes
   cp vencord.theme.css ~/.config/Vencord/themes/vintage-chips.theme.css

   # BetterDiscord
   mkdir -p ~/.config/BetterDiscord/themes
   cp vencord.theme.css ~/.config/BetterDiscord/themes/vintage-chips.theme.css
   ```
2. Open Discord / Vesktop → **Settings → Themes** (or **Vencord → Themes**) and toggle **Vintage Chips** on.

---

## Installation

### Option 1: Omarchy CLI (Recommended)

```bash
omarchy-theme-install https://github.com/techaeris/omarchy-theme-vintage-chips
```

### Option 2: Full Local Install (Includes `RetroBeige` Cursors + Visibility Verification, GTK Sync Hook, Lockscreen QML Presets & Strata Palette)

```bash
git clone https://github.com/techaeris/omarchy-theme-vintage-chips.git
cd omarchy-theme-vintage-chips
./install.sh
omarchy-theme-set vintage-chips
```

### Using Tern?

This theme works automatically with **[Omarchy for Tern](https://github.com/acrogenesis/tern-omarchy)** by [@acrogenesis](https://github.com/acrogenesis). Install the plugin once inside Tern and it will sync your tabs, sidebar, cursor, selection, and all 16 ANSI colors live whenever you switch Omarchy themes:

```bash
tern plugin install github.com/acrogenesis/tern-omarchy
```

---

## License & Original Artwork Attribution

- **Theme Code & Original Overlays ([`LICENSE`](LICENSE)):** Released under the **MIT License**. Covers all theme configurations (`colors.toml`, `shell.toml`, `waybar.css`, `gtk.css`, `btop.theme`, `chromium.theme`, `icons.theme`, `strata.toml`, `vencord.theme.css`), scripts (`install.sh`, `scripts/adapt-wallpapers.sh`, `scripts/generate-wallpapers.py`), hooks (`hooks/60-gtk-css-sync`), the `RetroBeige` dual XCursor/Hyprcursor builder and cursor pack (`cursors/`), Lockscreen Explorer QML presets (`lock-designs/`), Fastfetch layout (`fastfetch/`), custom ASCII screensaver (`screensaver/`), and all original beveled CRT/chassis framing overlays.
- **Curated Source Artwork / Wallpapers ([`CREDITS.md`](CREDITS.md)):** **The MIT License does NOT apply to the 16 curated vintage computer source photographs and wallpapers** contained inside [`backgrounds/`](backgrounds/). All rights to the original photography and depicted hardware trademarks remain solely with their respective photographers and copyright holders.

---

<div align="center">

Explore more custom Omarchy themes at **[techaeris.com/omarchy-themes-github](https://techaeris.com/omarchy-themes-github/)**

</div>
