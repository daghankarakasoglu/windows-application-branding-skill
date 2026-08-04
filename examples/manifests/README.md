# Example manifests by app type

These are starting points, not prescriptions — adjust `targets` and
`options` to what your app actually needs.

- **[`desktop-app.json`](desktop-app.json)** — a traditional Win32/.NET
  desktop app. Only needs a `.ico` for the executable icon; no Store
  presence, so no padding (desktop icons are typically edge-to-edge).

- **[`uwp-app.json`](uwp-app.json)** — a UWP/MSIX-packaged app. Needs
  both `.ico` (taskbar/window) and Store tiles (Store listing,
  Start menu tile). Windows Store tile guidance recommends a small
  amount of padding so the logo doesn't touch the tile edge, hence
  `padding: 0.1`. Once
  [v0.3's `appx-manifest` target](../../ROADMAP.md) ships, add it here
  to also generate the `Package.appxmanifest` `<VisualElements>`
  fragment.

- **[`pwa-app.json`](pwa-app.json)** — a Progressive Web App. Needs a
  favicon set (browser tab, bookmarks, PWA install icon). A white
  background is used instead of transparency since PWA icons are
  often composited on a solid tile by the OS.

Run any of them from the repo root:

```bash
python scripts/branding_gen.py examples/manifests/uwp-app.json examples/output/uwp
```
