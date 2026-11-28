// Runs inside the page itself (MAIN world), before the site's own scripts.
// Replaces window.open so ad scripts cannot open pop-up tabs.
// Same-site pop-ups and direct file links are still allowed through.
(() => {
  if (window.__downloadGuardMain) return;
  window.__downloadGuardMain = true;

  const FILE_RE = /\.(zip|rar|7z|tar|gz|exe|msi|apk|dmg|iso|pdf|docx?|xlsx?|pptx?|csv|mp3|mp4|mkv|avi|kmz|kml|dwg)(\?|#|$)/i;
  const realOpen = window.open;

  const fakeWindow = () => ({
    closed: false, opener: null, location: { href: '' },
    close() {}, focus() {}, blur() {}, postMessage() {},
    document: { write() {}, writeln() {}, open() {}, close() {} },
  });

  window.open = function (url, ...rest) {
    try {
      const u = new URL(url, location.href);
      if (u.hostname === location.hostname || FILE_RE.test(u.pathname)) {
        return realOpen.call(window, url, ...rest);
      }
    } catch { /* invalid or empty URL - treat as an ad */ }
    window.postMessage({ __downloadGuard: 'blocked-open', url: String(url || '') }, '*');
    return fakeWindow();
  };
})();
