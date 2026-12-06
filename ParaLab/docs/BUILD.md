# Build ParaLab

## Browser builds

Run `node build.js` from the repository root to create the standalone app at `dist/ParaLab.html`.

```sh
node build.js --web
```

Serve the entire `dist/web/` directory, including the content-addressed catalog. To choose a different destination, run `node build.js --web _site/index.html`. The build places the catalog alongside the HTML. Serve the site over HTTPS or localhost for Web Serial.

## Source layout

| Path | Contents |
| --- | --- |
| [`src/`](../src/) | Browser interface and ROM modules |
| [`src/mylab/`](../src/mylab/) | My Lab Menu installer and screen adaptations |
| [`src/translation/`](../src/translation/) | Chinese ROM conversion, dictionaries, and glyphs |
| [`device/menu/`](../device/menu/) | On-device ParaLab Menu |
| [`device/flash-tool/`](../device/flash-tool/) | Flash Tool and UART entry |
| [`device/rom-patches/`](../device/rom-patches/) | Paradise field and My Lab helper code |
| [`device/shared/`](../device/shared/) | Shared firmware headers |

After editing firmware sources, rebuild the on-device binaries before running `node build.js`. The build scripts are in [`device/menu/src/feld/`](../device/menu/src/feld/) and [`device/flash-tool/src/`](../device/flash-tool/src/) and require Clang, LLD, and LLVM objcopy.
