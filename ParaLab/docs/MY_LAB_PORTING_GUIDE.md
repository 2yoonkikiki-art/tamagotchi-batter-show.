# My Lab on Paradise

The experimental port adapts My Lab firmware to Tamagotchi Paradise hardware. It displays the center 128 × 128 pixels of the My Lab game screen and maps the Paradise wheel to supported My Lab menus.

1. In **Workspace**, open a supported My Lab v1.0.00 ROM and go to **Experimental → Porting**. If the port needs a My Lab device key, enter it in hexadecimal, load a matching `.key`, or use **Find Key Automatically** on the loaded My Lab ROM. The key is shared with **Menu** and the update tools.
2. Enable **Include Port in Write and Export**. Use **Save ROM** to export the port. You can optionally select an existing Paradise ROM backup to pair it with the export.
3. To install, open **Device Console → UART → ROM Transfer → Review and Write…**. On the first installation, the default **Back Up ROM** option reads the connected Paradise and pairs the download with the installation. Download and keep the backup before approving the write. **Skip Backup** installs the port and overwrites the current Paradise firmware and saves without creating a backup.

To update an existing v0.1.89 port, open its exported ROM in ParaLab v0.2.1 or later. Workspace recognizes **My Lab on Paradise**, reuses the Paradise backup pairing stored in the ROM, and prepares the update for writing over UART. When updating an installed port, **Keep saves** and **Only write changes** are enabled by default. **Keep saves** preserves the live game, Garden, and save slots.

> [!NOTE]
> This port has been tested on Paradise hardware, in an emulator, and in host-side write simulations. Keep the original ROM backup for recovery. Hold **C** while pressing the rear **Reset** button to enter ParaLab recovery.
