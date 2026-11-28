# Download Guard (Chrome / Edge / Brave extension)

Stops download sites from throwing you onto ad pages every time you click **Continue** / **Download**.

## What it does (only on sites you switch it on for)
- **Blocks pop-up ads**: disables `window.open` for ad domains, and closes any new tab the site opens to another domain.
- **Undoes ad redirects**: if the page sends the same tab to an ad domain, it goes **Back** for you automatically.
- **Removes invisible "click anywhere" overlays** that turn your first click into an ad.
- **Lists the real download links** (zip, rar, exe, pdf, mp4, kmz…) in the popup with a direct **Download** button.

Real file downloads are not affected: a file download never loads as a page, so the guard never closes it.

## Install (2 minutes)
1. Copy the `download-guard-extension` folder to your PC.
2. Open `chrome://extensions` (Edge: `edge://extensions`).
3. Turn on **Developer mode** (top-right toggle).
4. Click **Load unpacked** and select the `download-guard-extension` folder.
5. Pin the extension (puzzle icon → pin).

## Use
1. Open the download website.
2. Click the extension icon → **Protect this site** (the page reloads).
3. Click Continue / Download as normal. The badge number shows how many ads were blocked.
4. Open the popup to see **Download links found** and download directly.

## If the real download gets blocked
Some sites send the real file from a different domain (e.g. `files.example-cdn.com`).
Open the popup → **Recently blocked** → click **Allow** next to that domain (or add it under *Extra allowed domains*), then click Download again.

## Files
- `manifest.json`: extension definition (Manifest V3)
- `background.js`: closes ad tabs and undoes redirects
- `content-main.js`: replaces `window.open` inside the page
- `content.js`: overlay remover and download-link finder
- `popup.html` / `popup.js`: on/off switch, links, blocked log, settings
