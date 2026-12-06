<p align="center">
  <img src="src/paralab-icon.svg" width="96" height="96" alt="ParaLab flask logo">
</p>

# ParaLab

An offline ROM Lab for **Tamagotchi Paradise** and **My Lab**. Explore characters and sprites, edit a copy of your ROM, back up saves, and prepare device updates or experimental My Lab firmware for Paradise hardware. ROMs, saves, and device keys are processed locally in your browser.

**Open ParaLab in your browser:** [https://x43x61x69.github.io/ParaLab/](https://x43x61x69.github.io/ParaLab/)

[Report a problem](https://github.com/x43x61x69/ParaLab/issues) · [Guide](https://x43x61x69.github.io/ParaLab/#guide-demos) · [Change Log](https://x43x61x69.github.io/ParaLab/#changelog)

## Quick Start

1. In **Workspace**, choose **Open ROM** and select a dump from your own Paradise or My Lab. If you need a backup first, use **Device Console → Read ROM**.
2. Browse or edit the ROM, then choose **Save As** to export a copy.
3. Before writing to a device, back up its ROM and saves, check the UART wiring, and keep the device powered throughout the write.

To use ParaLab offline, run `node build.js` from the repository root and open `dist/ParaLab.html`. [Build instructions and source layout](docs/BUILD.md)

## Workspace

| Tool | What you can do |
| --- | --- |
| 🎨 [**Characters · All Sprites**](docs/WORKSPACE.md) | Browse sprites and exchange PNG sheets as ZIP files. |
| 🎁 [**Lab Items**](docs/LAB_ITEM_GUIDE.md) | Browse, edit, or add Lab Items to your ROM. |
| 🛠️ [**Menu · Garden · Field**](docs/WORKSPACE.md#menu-garden-and-fields) | Prepare on-device menu changes, edit My Lab Garden characters, or use Paradise field tools. |
| 💾 [**Names · Saves**](docs/WORKSPACE.md#save-editor-and-older-backup-formats) | Edit names, back up saves, or open the Save Editor. |
| 🌐 [**Translate**](docs/WORKSPACE.md#translate-rom-text) | Convert supported ROM text to Traditional Chinese. |
| 💿 [**Update File**](docs/MY_LAB_UPDATES.md) | Prepare a My Lab microSD update, install the Menu, or update Flash Tool. |
| 🔀 [**Experimental → Porting**](docs/MY_LAB_PORTING_GUIDE.md) | Adapt supported My Lab firmware to Paradise hardware. |

## Device Console

| Tool | What you can do |
| --- | --- |
| 🔌 [**ROM Transfer · Save Backup & Restore**](docs/DEVICE_CONSOLE.md) | Read or write ROMs and saves over USB–UART, manage Lab Items, or set the device clock. |
| 🤝 [**Playdate · Remote Connection**](docs/DEVICE_CONSOLE.md#remote-connection) | Set up a visit or connect two devices over the internet. |
| 🎁 [**Send Gift · Send Lab Item**](docs/DEVICE_CONSOLE.md#send-a-gift) | Send a Paradise gift or [edit and send a Lab Item](docs/LAB_ITEM_GUIDE.md). |

<a id="paralab-link"></a>

## More Guides

- 🔌 [**ParaLink**](docs/DEVICE_CONSOLE.md#paralink) — H717 and K191 devices, wiring, and USB updates.
- 🔎 [**Lab & Shop Codes**](docs/WORKSPACE.md#lab-codes) — Paradise Lab Sticker Codes and Shop Codes.

## Credits and Licenses

| Contribution | Attribution |
| --- | --- |
| ROM workspace, on-device menu, and Flash Tool | [Paramix Studio by mameise](https://github.com/mameise/Paramix-Studio) and its contributors |
| Traditional Chinese ROM conversion | [tamagotchi-paradise-zh-patcher by sawaYch](https://github.com/sawaYch/tamagotchi-paradise-zh-patcher) and [x43x61x69’s My Lab fork](https://github.com/x43x61x69/tamagotchi-paradise-zh-patcher) |
| Translation dictionaries and glyphs | OpenCC dictionaries, Cubic 11, and Fusion Pixel. See the [included license notices](src/translation/). |

ParaLab is maintained by **x43x61x69** and licensed under [GPL-3.0-or-later](LICENSE). The settings code also carries an [MIT notice](licenses/paradise-zh-patcher-MIT.txt).

ParaLab is an unofficial fan project intended for personal, non-commercial use. The GPL permits commercial use of the covered code. Rights to third-party trademarks, artwork, characters, and game ROMs remain with their respective owners. Bring your own ROMs, saves, and device keys. Tamagotchi is a trademark of Bandai and its affiliates.
