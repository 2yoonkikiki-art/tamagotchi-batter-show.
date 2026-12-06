# Device Console reference

| Tool | What you can do |
| --- | --- |
| 🔌 **ROM Transfer** | Connect with a USB-UART adapter. Use **Read ROM** or **Quick Read ROM** to save a backup, or **Review and Write…** to check the prepared image and target before writing. For My Lab images, the review shows whether the ROM includes a ParaLab Menu for reopening Flash Tool and links to Menu settings when available. |
| 💾 **Save Backup & Restore** | Read or restore supported saves over UART. |
| 📦 **Downloaded Lab Items** | Use **Read Lab Items** to preview, edit, or export items. Choose **Add from Lab Item Catalog…** to install selected items directly through a connected Flash Tool. |
| 🕒 **Device Clock** | Read the device time in Flash Tool. With a writable Flash Tool, set a date and time manually or sync to the computer’s local time, then return to the game. |
| 🤝 **Playdate** | Choose a ROM character, import a character file, or reuse a visitor saved in your browser. Use the hidden-character presets to track visits from different editions. Select an adult visitor to try a breeding Playdate. |
| **Remote Connection** | Link two Paradise consoles, or a Paradise and a My Lab, with a short-lived code or invitation link. Requires a configured relay and a USB–UART adapter at each end. |
| 🎁 **Send Gift · Send Lab Item** | Browse gifts by Paradise edition or preview Lab Items and edit their prices before sending. |

**Read ROM** uses 64 KiB UART batches with Flash Tool v2.2.9 or later. Each batch streams sixteen 4 KiB packets with checksums. With an older Flash Tool, ParaLab automatically reads one 4 KiB packet at a time.

Writing a ROM over UART requires Flash Tool v2.2.7 or later with reset protection enabled. Standard writing is available when fast transfer is unavailable. Native My Lab also needs a verified writable rescue Flash Tool. On first installation, the supported UART bootstrap can install that rescue before writing the ROM. **Continue Writing** can use an older tool when the interrupted write and prepared ROM match the recovery token on the connected device.

**Quick Read ROM** compares the connected flash with the original 16 MB ROM open in Workspace. It transfers only differing 4 KiB sectors and saves a complete `.bin` backup, including the device's current saves. Paradise editions can share a base. Native My Lab and My Lab on Paradise each require their own matching firmware family.

On Paradise, **Fast UART transfer** can group eligible ROM asset writes into 64 KiB batches with Flash Tool v2.2.8 or later. A batch requires at least 11 changed sectors in one aligned 64 KiB asset block. The write confirmation lists the batch count when applicable. Web progress advances by 16 units per verified batch. Use **Flash Tool Update** if the connected device has an older Flash Tool.

If a Paradise write is interrupted, **Continue Writing** appears when ParaLab can match the saved write to the connected device. When it cannot match the recovery data, open the correct ROM or backup and review the write again.

> [!IMPORTANT]
> For UART ROM or save operations, check the adapter pins before connecting. Back up your ROM and saves before writing, and keep the device powered throughout the write.

### Remote Connection

1. Connect each device to its own computer through a USB–UART adapter. Keep both devices in the game and open **Remote Connection** from the top navigation in desktop Chrome.
2. One player selects **Create Room**, completes the verification if prompted, and copies the pairing code or invitation link to share it. The other player opens the invitation or enters the code, then selects **Join Room** to connect their USB–UART adapter. Joining with a code may also ask for verification. Chrome opens the adapter picker when a port has not already been selected.
3. Wait for both players to be ready and follow the prompts for the connection activity on each device. For Special Food, open **Get Food** on Paradise and **Send Food** on My Lab. Use **Leave Room** to release the adapter when finished.

The pairing code and invitation expire after 10 minutes. A full room accepts two players. After pairing, the room closes when either player disconnects. If you reload while waiting, choose **Create Room** to restore the room in the same tab. The page shows the next reset time when the relay reaches its daily usage budget. Remote Connection requires a web build with a relay address. Local device tools remain available when the relay is unavailable.

### Send a Gift

Choose a gift for your Paradise edition. Gift Details lists the Shop Code and purchase information for supported items. Select **Send Gift** and choose your USB–UART adapter. On Paradise, open **Connect → Gift** and press **B** to connect. Choose and confirm the gift from your device, then press **B** at the final connection prompt to complete the exchange.

### Edit or Send a Lab Item

See the [Lab Item guide](LAB_ITEM_GUIDE.md) for editing prices and artwork, sending items, and installing items in a ROM or on a device.

## ParaLink

Open **ParaLink** next to **Guide** for the H717 touchscreen and K191 two-button models. Both can send gifts and Playdate visitors, look up Lab Codes, and act as a USB–UART bridge for Paradise. The USB port name and the title bar show the last four hexadecimal digits of the board’s MAC.

With ParaLink v0.1.16 or later, Chrome can show a notification when you plug in the device. Click the notification to open [Device](https://x43x61x69.github.io/ParaLab/#device), then use the page’s USB connection controls.

The Web Serial updater in desktop Chrome or Edge shows the installed and target versions, write progress and validation. Choose **USB OTA** for firmware updates on compatible ParaLink installations, or use a ROM update to replace the asset pack. **First installation or recovery** writes the full image for the selected hardware.

The firmware and build instructions are in the [ParaLink repository](https://github.com/x43x61x69/ParaLab-Link).
