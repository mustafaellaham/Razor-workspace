// Download Guard - background service worker.
// Watches tabs that belong to "protected" sites and:
//   1. closes new tabs/pop-ups they open to non-allowed domains
//   2. sends the tab back when it is redirected to a non-allowed domain
// Real file downloads never "commit" as a page navigation, so they are not affected.

const DEFAULTS = { sites: [], allow: [], blockRedirects: true, closePopups: true };

// Navigations the user started on purpose (typed URL, bookmark, reload, back/forward).
const USER_TRANSITIONS = new Set(['typed', 'auto_bookmark', 'generated', 'keyword', 'keyword_generated', 'reload', 'start_page']);

const getCfg = () => chrome.storage.local.get(DEFAULTS);

function hostOf(url) {
  try {
    const u = new URL(url);
    return /^https?:$/.test(u.protocol) ? u.hostname.toLowerCase() : '';
  } catch {
    return '';
  }
}

const matchesDomain = (host, domain) => host === domain || host.endsWith('.' + domain);
const inList = (host, list) => !!host && list.some((d) => matchesDomain(host, d));

// ---- per-tab state (kept in session storage because the service worker sleeps) ----
async function getLastUrl(tabId) {
  const key = 'last_' + tabId;
  return (await chrome.storage.session.get(key))[key];
}
const setLastUrl = (tabId, url) => chrome.storage.session.set({ ['last_' + tabId]: url });

async function recordBlock(tabId, url, how) {
  const { log = [] } = await chrome.storage.session.get('log');
  log.unshift({ url, host: hostOf(url), how, time: Date.now() });
  const countKey = 'count_' + tabId;
  const count = ((await chrome.storage.session.get(countKey))[countKey] || 0) + 1;
  await chrome.storage.session.set({ log: log.slice(0, 30), [countKey]: count });
  if (tabId >= 0) chrome.action.setBadgeText({ tabId, text: String(count) }).catch(() => {});
}

// ---- content scripts are registered only for the sites you protect ----
async function syncScripts() {
  const { sites } = await getCfg();
  const existing = await chrome.scripting.getRegisteredContentScripts();
  if (existing.length) await chrome.scripting.unregisterContentScripts({ ids: existing.map((s) => s.id) });
  if (!sites.length) return;
  const matches = sites.flatMap((d) => [`*://${d}/*`, `*://*.${d}/*`]);
  await chrome.scripting.registerContentScripts([
    { id: 'dg-main', js: ['content-main.js'], matches, runAt: 'document_start', world: 'MAIN', allFrames: true, matchOriginAsFallback: true },
    { id: 'dg-iso', js: ['content.js'], matches, runAt: 'document_start', allFrames: true },
  ]);
}

chrome.runtime.onInstalled.addListener(syncScripts);
chrome.runtime.onStartup.addListener(syncScripts);
chrome.storage.onChanged.addListener((changes, area) => {
  if (area === 'local' && changes.sites) syncScripts();
});

// ---- main logic ----
chrome.webNavigation.onCommitted.addListener(async (d) => {
  if (d.frameId !== 0) return;
  const cfg = await getCfg();
  const newHost = hostOf(d.url);
  const prevUrl = await getLastUrl(d.tabId);
  const prevHost = hostOf(prevUrl || '');
  const allowed = (h) => inList(h, cfg.sites) || inList(h, cfg.allow);

  // Case 1: brand-new tab/pop-up opened by a protected site.
  if (!prevHost && newHost && cfg.closePopups && !allowed(newHost)) {
    const tab = await chrome.tabs.get(d.tabId).catch(() => null);
    if (tab && tab.openerTabId !== undefined) {
      const opener = await chrome.tabs.get(tab.openerTabId).catch(() => null);
      const openerHost = hostOf(opener?.url || (await getLastUrl(tab.openerTabId)) || '');
      if (inList(openerHost, cfg.sites)) {
        await recordBlock(tab.openerTabId, d.url, 'pop-up tab closed');
        await chrome.tabs.remove(d.tabId).catch(() => {});
        chrome.tabs.update(tab.openerTabId, { active: true }).catch(() => {});
        return;
      }
    }
  }

  // Case 2: a protected page redirected itself (same tab) to an ad domain.
  const userAction =
    USER_TRANSITIONS.has(d.transitionType) ||
    d.transitionQualifiers.includes('forward_back') ||
    d.transitionQualifiers.includes('from_address_bar');
  if (cfg.blockRedirects && inList(prevHost, cfg.sites) && newHost && !allowed(newHost) && !userAction) {
    await recordBlock(d.tabId, d.url, 'redirect undone');
    try {
      await chrome.tabs.goBack(d.tabId);
    } catch {
      chrome.tabs.update(d.tabId, { url: prevUrl }).catch(() => {});
    }
    return; // keep lastUrl pointing at the protected page
  }

  if (newHost) await setLastUrl(d.tabId, d.url);
});

chrome.tabs.onRemoved.addListener((tabId) => {
  chrome.storage.session.remove(['last_' + tabId, 'count_' + tabId]);
});

// Messages from the content script (blocked window.open calls, removed overlays).
chrome.runtime.onMessage.addListener((msg, sender) => {
  if (msg?.type === 'blocked' && sender.tab) recordBlock(sender.tab.id, String(msg.url || ''), msg.how || 'blocked');
});
