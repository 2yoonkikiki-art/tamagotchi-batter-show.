# NEW TAMAGOTCHI PARDISE

**NEW TAMAGOTCHI PARDISE** is a browser-based Tamagotchi Paradise ROM lab, built from the open-source [ParaLab](https://github.com/x43x61x69/ParaLab) project. Its workspace, sprite/reference tools, ROM editors, Lab Items, save tools, translation utility, device console, menu and firmware tools are included. ROMs and saves stay in the browser unless the user explicitly chooses a device connection feature.

The hosted site is built from `ParaLab/` and deployed with GitHub Pages on pushes to `main` (Pages must use GitHub Actions in repository settings).

## Quick ROM range editor

The ParaLab page includes **ROM Range Editor**. It reads a selected byte range as hexadecimal, applies edits in browser memory, and downloads a separate full ROM copy. It does not upload or overwrite the source file; each read/write operation is capped at 64 KiB.

## ROM language limits

The current Paradise/My Lab language archive has nine fixed language slots. ParaLab's built-in ROM conversion handles supported Chinese-to-Traditional-Chinese variants and glyph sets. The requested 80-language list cannot be enabled by adding a menu option: each added language needs translated text, glyph data, archive changes, and game/firmware runtime support. This site reports that limit and does not claim that an unsupported ROM was translated.

## License and attribution

ParaLab source and included assets are retained in `ParaLab/` with its GPL-3.0-or-later license and upstream attribution. Original ParaLab contributors and third-party notices are preserved. Local additions in this repository extend the website with the ROM range editor.

## Battery overlay patcher

A separate Windows desktop utility remains in [`BatteryOverlayPatcher/`](BatteryOverlayPatcher/README_KO.md). It creates a battery overlay for recognized Paradise ROM layouts. The browser range editor complements it; it does not run the Python patcher in the browser.
