const DEFAULTS = { sites: [], allow: [], blockRedirects: true, closePopups: true };
const $ = (id) => document.getElementById(id);

const cleanDomain = (s) => s.trim().toLowerCase().replace(/^https?:\/\//, '').replace(/\/.*$/, '').replace(/^www\./, '');
const validDomain = (d) => /^[a-z0-9.-]+$/.test(d) && d.includes('.') || d === 'localhost';
const matches = (host, d) => host === d || host.endsWith('.' + d);

function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

async function main() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  let host = '';
  try { host = new URL(tab.url).hostname.toLowerCase(); } catch {}
  const cfg = await chrome.storage.local.get(DEFAULTS);
  const domain = cleanDomain(host);
  const protectedBy = cfg.sites.find((d) => matches(host, d));

  $('site').textContent = host || '(not a web page)';

  // On/off button for this site
  const btn = $('toggle');
  if (!host || !validDomain(domain)) {
    btn.textContent = 'Not available on this page';
    btn.disabled = true;
  } else if (protectedBy) {
    btn.textContent = 'Protection ON - click to turn off';
    btn.className = 'danger';
    btn.onclick = async () => {
      await chrome.storage.local.set({ sites: cfg.sites.filter((d) => d !== protectedBy) });
      chrome.tabs.reload(tab.id);
      window.close();
    };
  } else {
    btn.textContent = 'Protect this site';
    btn.className = 'primary';
    btn.onclick = async () => {
      await chrome.storage.local.set({ sites: [...new Set([...cfg.sites, domain])] });
      setTimeout(() => { chrome.tabs.reload(tab.id); window.close(); }, 300); // let scripts register
    };
  }

  // Download links found by the content script
  if (protectedBy) {
    const links = await chrome.tabs.sendMessage(tab.id, { type: 'getLinks' }, { frameId: 0 }).catch(() => null);
    const ul = $('links');
    ul.textContent = '';
    if (!links || !links.length) ul.append(el('li', 'No download links found yet (try after the countdown / Continue step).', 'muted'));
    for (const l of links || []) {
      const li = el('li');
      const label = el('span', (l.isFile ? '📄 ' : '🔗 ') + l.text);
      label.title = l.href;
      const dl = el('button', 'Download', 'small primary');
      dl.onclick = () => chrome.downloads.download({ url: l.href }).catch(() => chrome.tabs.create({ url: l.href }));
      li.append(label, dl);
      ul.append(li);
    }
  }

  // Blocked log, with an "Allow" button in case it was the real download
  const { log = [] } = await chrome.storage.session.get('log');
  const logUl = $('log');
  if (log.length) logUl.textContent = '';
  for (const item of log.slice(0, 15)) {
    const li = el('li');
    const label = el('span', `${item.how}: ${item.host || item.url || '(blank)'}`);
    label.title = item.url;
    li.append(label);
    const d = cleanDomain(item.host || '');
    if (d && validDomain(d) && !cfg.allow.includes(d)) {
      const allowBtn = el('button', 'Allow', 'small');
      allowBtn.onclick = async () => {
        const fresh = await chrome.storage.local.get(DEFAULTS);
        await chrome.storage.local.set({ allow: [...new Set([...fresh.allow, d])] });
        allowBtn.replaceWith(el('span', 'allowed', 'muted'));
      };
      li.append(allowBtn);
    }
    logUl.append(li);
  }

  // Settings
  for (const key of ['closePopups', 'blockRedirects']) {
    $(key).checked = cfg[key];
    $(key).onchange = () => chrome.storage.local.set({ [key]: $(key).checked });
  }
  $('allow').value = cfg.allow.join('\n');
  $('saveAllow').onclick = async () => {
    const allow = [...new Set($('allow').value.split('\n').map(cleanDomain).filter(validDomain))];
    await chrome.storage.local.set({ allow });
    $('allow').value = allow.join('\n');
    $('saveAllow').textContent = 'Saved ✓';
  };
}

main();
