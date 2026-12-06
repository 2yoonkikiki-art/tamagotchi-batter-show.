# tamagotchi-batter-show.

This project adds a small battery overlay to compatible 16 MiB Tamagotchi Paradise / Neon Planets ROMs.

## Battery Overlay Patcher

The Windows GUI lets you choose voltage, percentage, and a tiny battery icon independently. You can also choose automatic battery-level colors or a fixed palette color, and set the overlay position. It saves a new patched BIN and leaves the selected input ROM unchanged.

Open [`BatteryOverlayPatcher/README_KO.md`](BatteryOverlayPatcher/README_KO.md) for setup and usage. The patcher needs Python 3, Tkinter, and Keystone (`py -3 -m pip install -r BatteryOverlayPatcher/requirements.txt`). Run `BatteryOverlayPatcher/run_battery_patcher.bat` to launch it.

The patcher checks the ROM size, text hook, font layout, and free patch area before writing. It only supports compatible ROM builds with those exact structures. Emulator/device display behavior should be verified after patching.
