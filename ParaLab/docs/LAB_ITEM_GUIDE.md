# Edit or Send a Lab Item

Choose a catalog card, open a 16 KiB `.ARC`, a legacy `.ARC2`, or an ARC-format `.bin`, or load a folder of items. Edit the nine device-language names and the prices individually or apply **Buy 0 / Sell 9999**. To change the artwork, select a frame and choose **Export PNG** or **Replace PNG…**. Use the original dimensions and fully opaque or transparent pixels. **Download ARC Copy** exports the edited item with its updated checksum.

To send the item, open **Connect → Download → Download** on Paradise. Review the preview and prices in ParaLab, then select **Send Lab Item**.

To install several built-in items through Flash Tool, open **Device Console → UART → Downloaded Lab Items → Add from Lab Item Catalog…**. Select the items and choose **Write with Flash Tool**. For an item ID already installed, choose whether to overwrite its original slot or skip it. New items go into empty download slots in the active save. Restart the device when the write finishes.

For a ROM file, use **Workspace → Lab Items → Add from Lab Item Catalog…**, then choose **Save ROM**. The installed items are part of the ROM's save data. If you write with **Keep saves**, use **Downloaded Lab Items** to add the same items to the live save.

<details>
<summary>How the built-in catalogs are loaded</summary>

Built-in Lab Items live in [assets/lab-items](../assets/lab-items/). Use `node tools/lab_items_sync.js --import item.ARC` to add an archive and its timestamp to [catalog.json](../assets/lab-items/catalog.json). Both builds sort by the item ID stored in the ARC archive, highest first. Identical archives appear once.

The gift and item tabs load their catalogs and thumbnail atlas when opened. Selecting a Lab Item loads its full ARC for the sprite gallery and price editor. The standalone build reads it from its embedded catalog. The static build fetches it as a separate file.

</details>
