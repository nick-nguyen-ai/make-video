# Licences

What this bundle ships, and under which licence. "Check before use" means no licence file was found
with the item, so its terms must be confirmed by your licensing or legal team before use.

## The plugins

| Item | Licence | Where |
|---|---|---|
| governed-teaching plugin | MIT | `plugins/governed-teaching/LICENSE` |
| system-lessons plugin | MIT | `plugins/system-lessons/LICENSE` |
| The kit's components, colours and drawings (`plugins/governed-teaching/kit/`, without `fonts/`) | Ships inside the governed-teaching plugin, so under its MIT licence; the kit has no licence file of its own, so confirm this with the kit's owner | `plugins/governed-teaching/LICENSE` |

## Fonts

| Font | Files | Licence | Licence file |
|---|---|---|---|
| Instrument Sans | `kit/fonts/InstrumentSans-Regular.ttf`, `-Bold.ttf`, `-Italic.ttf`; the same Regular and Bold in `system-lessons/.../video/template/assets/fonts/` | SIL Open Font License 1.1 | `kit/fonts/InstrumentSans-OFL.txt`, and a copy beside the video fonts |
| JetBrains Mono | `kit/fonts/JetBrainsMono-Regular.ttf`, `-Bold.ttf`; the same in the video template's `assets/fonts/` | SIL Open Font License 1.1 | `kit/fonts/JetBrainsMono-OFL.txt`, and a copy beside the video fonts |
| IBM Plex Mono | `system-lessons/.../video/template/assets/fonts/IBMPlexMono-500.woff2`, `IBMPlexMono-600.woff2` | Check before use: no licence file ships with these two files. The family is published by IBM under the SIL Open Font License 1.1; add its licence text beside the files before you redistribute them | none |

The engine's generated `kit.css` embeds the kit's fonts, and so does every built lesson page (including
`samples/*/page/page.html`). The OFL lets fonts be embedded and redistributed with software, with the
licence text kept, and not sold on their own.

## Bundled third-party code

| Item | Version | Licence | Where |
|---|---|---|---|
| GSAP | 3.15.0 | GreenSock "standard license", not an open source licence. The file's own header says: copyright 2026 GreenSock, all rights reserved, subject to the terms at gsap.com/standard-license. Check those terms before use | `plugins/system-lessons/skills/system-lessons/video/template/assets/vendor/gsap.min.js` (used only by the video template) |

## Not bundled: installed separately

These are not in the bundle. Each is installed from your internal mirror (see `INSTALL.md`), and its
licence comes with it.

| Item | Used for | Licence |
|---|---|---|
| Kokoro voice model (`kokoro-v1.0.onnx`, `voices-v1.0.bin`) | the local voice | Check before use: no licence file was found with the model files on the build machine |
| kokoro-onnx, onnxruntime, soundfile, espeakng-loader (Python) | running the voice | Check before use; note that espeakng-loader ships espeak-ng, which is GPL licensed |
| HyperFrames CLI (npm package `hyperframes`) and chrome-headless-shell | video rendering | Check before use |
| Python, PyYAML, Node.js, Chrome or Edge, ffmpeg | the toolchain | their own licences |
