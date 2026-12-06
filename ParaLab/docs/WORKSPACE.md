# Workspace reference

| Tool | What you can do |
| --- | --- |
| 🎨 **Characters · All Sprites** | Browse sprites and exchange PNG sheets as ZIP files. My Lab packages the Main and Boot archives together. Keep the PNG paths and dimensions, then use **Save ROM** to export the applied edits. |
| 🎁 **Lab Items** | Browse downloaded Lab Items in a Paradise ROM, edit or export them, or queue built-in items to include when saving the ROM. |
| 🛠️ **Menu · Garden · Field** | Prepare on-device menu changes for either device, edit My Lab Garden characters, or use Paradise field tools. |
| 💾 **Names · Saves** | Edit names, export backups, or open the Save Editor for the loaded ROM. |
| 🌐 **Translate** | Convert supported ROM text to Traditional Chinese. Choose Taiwan, Hong Kong, or Standard Traditional and a glyph font. Choose **Use Translated ROM** to continue in Workspace, or **Download Translated ROM** to save a copy. |
| 💿 **Update File** | Create or patch a My Lab microSD update using a supported stock ROM and the matching device key. |
| 🔀 **Experimental → Porting** | Adapt a supported My Lab ROM to run on Paradise hardware. |

## Save Editor and older backup formats

Open a backup from the home screen with **Open Save File…** or drop it onto the ROM Lab card. In **Save Editor**, choose the save in the loaded ROM or select **Connect and Read Save** to open a device save after connecting. Paradise and My Lab backups use `.sav`. ParaLab identifies the device family from the file contents. It also opens legacy Paradise `.tamasave` and My Lab `.tamastate` or `.mylabsave` backups. Load a matching ROM to see character and item previews. Download an edited save, choose **Apply to Current ROM** and then **Export New ROM**, or review the target and block count before writing the save to a connected device.

Program saves also export as `.sav`, preserving their native bytes. Older `.bin` and `.eep` saves can still be imported. If another program expects an exact filename, use that name when transferring the export.

## Menu, Garden, and Fields

Use **Menu** to prepare on-device menu changes for either device. Use **Garden** to edit My Lab Garden characters, or **Field** for Paradise field tools.

In Neon Planets, open **Save Editor → Planet Residents** to add, replace, move or remove residents in the loaded ROM or a matching `.sav` backup. For on-device editing, enable **Tama Editor** in **Menu** before exporting the ROM. On Neon Planets, open **ParaLab → Progress → Planet Residents** to add an adult Tama, edit its appearance, move residents between planets or remove them.

In Neon Planets, open **ParaLab → Tama → Planet Travel** to let Young and Adult Tama move between unlocked planets. The switch starts off and is saved with the active game.

For supported Paradise ROMs, enable **Single-slot outdoor toys** under **Menu → Optional ROM Patches** before exporting. On the device, **ParaLab → Tama → 1-SLOT TOYS** starts off and saves its setting with the active game. The switch applies when you place or reposition a toy. It can change how Tamagotchi characters interact with toys. A Ferris Wheel placed in one slot seats only one Tamagotchi, and large artwork can overlap neighboring toys.

On Paradise ROMs with imported Neon characters, the baby follows the original evolution route for its field by default. To choose the Neon route, hold **A** from just before the baby evolves until the animation begins. Feed a Neon Kid meals from its planet to collect food cells for its next evolution. Open and save an already patched ROM to update its evolution behavior.

To update the planet artwork in Tama Files and add the original Neon food cell icons on an existing Tropical or Glacier ROM with imported Neon characters, choose the original Neon Planets ROM again in **Menu** before saving. For the updated Matching Meals animations on an existing six-field ROM, choose its Land, Water or Sky source ROM again.

On Paradise, open **ParaLab → Tama → Stars (Past Tamas)**. Select an empty slot to set the appearance, age and cause of death, then confirm to save. Select an occupied slot to edit appearance, age or cause of death individually.

## Translate ROM Text

Open **Translate** to convert supported ROM text to Traditional Chinese. Choose Taiwan, Hong Kong, or Standard Traditional and a glyph font. Select **Use Translated ROM** to continue in Workspace or **Download Translated ROM** to save a copy.

### Language and names

The language menu remembers your choice. On first use, ParaLab uses a supported browser language or defaults to English. Game names and menu terms come from the loaded ROM or item data when available. The Taiwanese Traditional Chinese interface shows reviewed Traditional names and uses OpenCC for other names in the original Chinese slot. Exports and transfers use the source data. Edition selectors use Bandai’s regional model names where available and the official international name elsewhere.

## Lab Codes

Open **Lab & Shop Codes** in the main navigation to search Paradise Lab Sticker Codes and Shop Codes by name or code. The offline build includes both lists. Character portraits load from the [official Tama Collection](https://tamagotchi-official.com/us/series/paradise/character/) when online. A loaded ROM supplies a local preview if the official image is unavailable.

Code references include the Tamagotchi Center [Lab Sticker Codes](https://tamagotchicenter.com/paradise/microscope-lab-sticker-codes) and [Shop Codes](https://tamagotchicenter.com/paradise/shop-codes).
