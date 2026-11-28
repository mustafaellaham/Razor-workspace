// Runs in the extension's isolated world on protected sites.
//  - forwards blocked window.open calls to the background (for the counter/log)
//  - removes invisible "click anywhere" overlays that trigger ads
//  - finds real download links so the popup can list them
(() => {
  if (window.__downloadGuardIso) return;
  window.__downloadGuardIso = true;

  const FILE_RE = /\.(zip|rar|7z|tar|gz|exe|msi|apk|dmg|iso|pdf|docx?|xlsx?|pptx?|csv|mp3|mp4|mkv|avi|kmz|kml|dwg)(\?|#|$)/i;
  const send = (msg) => chrome.runtime.sendMessage(msg).catch(() => {});

  window.addEventListener('message', (e) => {
    if (e.source === window && e.data?.__downloadGuard === 'blocked-open') {
      send({ type: 'blocked', url: e.data.url, how: 'pop-up blocked' });
    }
  });

  // ---------- overlay traps ----------
  const isForeign = (url) => {
    try { return new URL(url, location.href).hostname !== location.hostname; } catch { return false; }
  };

  function isTrap(el) {
    if (!el || el === document.documentElement || el === document.body) return false;
    const s = getComputedStyle(el);
    if (s.position !== 'fixed' && s.position !== 'absolute') return false;
    const r = el.getBoundingClientRect();
    const covered = (Math.max(0, r.width) * Math.max(0, r.height)) / (innerWidth * innerHeight);
    if (covered < 0.5) return false;
    const invisible = parseFloat(s.opacity) < 0.1;
    const foreignLink = el.tagName === 'A' && isForeign(el.href);
    const foreignFrame = el.tagName === 'IFRAME' && el.src && isForeign(el.src);
    const emptyOnTop = (parseInt(s.zIndex, 10) || 0) >= 1000 && (el.innerText || '').trim().length < 3 && !el.querySelector('img,video,canvas,input,button');
    return invisible || foreignLink || foreignFrame || emptyOnTop;
  }

  function findTrap(el) {
    for (let n = el; n && n !== document.body; n = n.parentElement) if (isTrap(n)) return n;
    return null;
  }

  // Before any click reaches the page: if it lands on a trap, remove the trap and swallow the click.
  const guard = (e) => {
    const trap = findTrap(e.target);
    if (!trap) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    trap.remove();
    send({ type: 'blocked', url: trap.href || trap.src || location.href, how: 'invisible overlay removed' });
  };
  ['pointerdown', 'mousedown', 'click'].forEach((t) => window.addEventListener(t, guard, true));

  // Also sweep a few points of the screen every couple of seconds.
  setInterval(() => {
    if (!document.body) return;
    for (const [x, y] of [[0.5, 0.5], [0.25, 0.25], [0.75, 0.75]]) {
      const trap = findTrap(document.elementFromPoint(innerWidth * x, innerHeight * y));
      if (trap) trap.remove();
    }
  }, 2000);

  // ---------- real download links ----------
  function findLinks() {
    const seen = new Set();
    const out = [];
    for (const a of document.querySelectorAll('a[href]')) {
      const href = a.href;
      if (!/^https?:/i.test(href) || seen.has(href)) continue;
      let path = '';
      try { path = new URL(href).pathname; } catch { continue; }
      const isFile = FILE_RE.test(path);
      const saysDownload = /download|descargar|t[ée]l[ée]charger|تحميل|تنزيل/i.test((a.innerText || '') + ' ' + (a.title || ''));
      if (!isFile && !saysDownload) continue;
      seen.add(href);
      if (isFile && window === top) a.style.outline = '3px solid #16a34a';
      out.push({ href, text: (a.innerText || a.title || path.split('/').pop() || href).trim().slice(0, 80), isFile });
      if (out.length >= 30) break;
    }
    return out.sort((a, b) => b.isFile - a.isFile);
  }

  if (window === top) {
    chrome.runtime.onMessage.addListener((msg, _sender, reply) => {
      if (msg?.type === 'getLinks') reply(findLinks());
    });
  }
})();
