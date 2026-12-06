# My Lab updates and recovery

### 1. Prepare the UART update

Open a supported stock My Lab ROM, a dump with a supported writable UART bootstrap, or a compatible ParaLab menu ROM and go to **Update File**. Enter the device key as eight hexadecimal digits, load a text `.key` file, or choose **Find Key Automatically** to search the loaded ROM. Both update workflows share the key field.

- **Loaded ROM** creates an update from the ROM. Automatic key search runs locally in the browser.
- **Existing update file** opens a stock `MLTUPD.BIN`. Use **Patch Update with Key** to use the key already in the field, or **Choose Key and Patch Update…** to load a key and patch in one step. ParaLab authenticates the update against the loaded ROM before adding the writable UART Flash Tool.

Copy the resulting `MLTUPD.BIN` to the root of the microSD card and use the stock Settings update flow. The package installs the writable UART bootstrap bundled with the ParaLab build that created it. It leaves the rescue area available for recovery.

### 2. Install the full Menu and rescue region

1. Use **Device Console → UART → ROM Transfer → Read ROM** to back up the device and open the dump in Workspace.
2. Install the My Lab Menu using the matching device key, then export a fresh full image.
3. Open the exported image in Workspace and choose **Review and Write…** in Device Console. ParaLab verifies the image’s writable rescue region on-device before changing the main boot table. Images with the older read-only rescue are rejected.

Before a full UART write, ParaLab compares the ROM’s primary boot area with the connected My Lab and checks the rescue program, its boot table, and the SD driver copy for Menu images. If a check detects a boot or recovery risk, ParaLab shows the cause and requires manual confirmation after a ten-second countdown.

For supported My Lab v1.0.00 dumps that already have the temporary **UART** entry, installing the full Menu replaces that entry with **ParaLab** in the Computer menu and preserves the saves in the dump. These dumps can also be used as the source for the experimental Paradise port.

> [!WARNING]
> The stock My Lab Settings update flow with `MLTUPD.BIN` and the full Menu and rescue-region install have been verified on hardware. Keep a working recovery card and a ROM backup.

### Update the installed Flash Tool and rescue

Use **Flash Tool Update** from the UART console. On native My Lab, first reopen the updated tool from **Computer → ParaLab → Flash Tool** and reconnect. ParaLab checks the separate startup path before offering **Update Rescue Flash Tool**. The device copies the verified tool and writes its rescue boot table after checking the copied program. Older menus that use the original launch marker receive the compatible marker.

On My Lab on Paradise, install the current ParaLab Menu first. Flash Tool Update stages and verifies a separate bootable copy before replacing the rescue tool. The menu can open that copy if a rescue update is interrupted. On Paradise, the updater keeps the game boot and Download entry available and verifies the new rescue program before publishing its boot table.

### Flash a full ROM from microSD

After installing the full Menu and rescue region, place a compatible **16 MiB** My Lab ROM in the root of a **FAT16 or FAT32** card.

1. Open **Flash Tool**. Press **A** on its ready screen before starting UART communication.
2. Select the BIN with **B**. Use **A** to move between options and **B** to toggle them.
3. Review the write options, then select **Continue** and confirm. Leave the microSD card inserted throughout the update.

| Option | On by default | When turned off |
| --- | --- | --- |
| **Keep Saves** | Preserves the device’s saves. | Replaces them with the saves in the ROM. |
| **Only Write Changes** | Programs eligible sectors that differ. | Rewrites every eligible sector. |

The updater checks the ROM and the installed rescue region, then verifies each sector it programs. Packaged `MLTUPD.BIN` updates use the stock Settings update flow.

### Back up saves to microSD

**Save backup to SD** shows separate progress bars for reading the save, writing the card, and verifying the card. Flash Tool reads each batch back before publishing the file in the card root.

The filename uses the device clock, for example `ML0-YYYYMMDD-HHMMSS-00.sav`. The digit after `ML` identifies the active game (`0`) or save slot (`1` or `2`). The last two digits distinguish backups made in the same second. Flash Tool uses a shorter numbered filename when the clock is unavailable. Older My Lab backups can be imported under their original filenames.
