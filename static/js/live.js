// Near real-time updates: ask the server every few seconds for new notifications,
// show them, and refresh the parts of the page marked data-live.
(() => {
  const root = document.getElementById('live');
  if (!root) return;
  const badge = document.getElementById('unread');
  const toasts = document.getElementById('toasts');
  let last = Number(root.dataset.last);
  let timer, busy = false, edited = false, stale = false;
  document.addEventListener('input', e => { if (e.target.closest('[data-live]')) edited = true; });

  const toast = (text, url, label) => {
    const link = document.createElement('a');
    link.className = 'toast';
    link.href = url;
    link.textContent = text;
    if (label) link.append(Object.assign(document.createElement('small'), { textContent: label }));
    toasts.append(link);
    while (toasts.children.length > 3) toasts.firstChild.remove();
    setTimeout(() => link.remove(), 9000);
  };

  async function refresh() {
    const current = document.querySelectorAll('[data-live]');
    if (!current.length) return;
    // Never wipe something the person is in the middle of filling in.
    if (edited || document.activeElement?.closest('[data-live] form')) {
      toast('This page has new updates.', location.href, 'Tap to reload');
      return;
    }
    const response = await fetch(location.href, { headers: { 'X-Live-Refresh': '1' } });
    if (response.redirected) return;
    if (!response.ok) throw new Error(response.status);
    const next = new DOMParser().parseFromString(await response.text(), 'text/html')
      .querySelectorAll('[data-live]');
    if (next.length === current.length) current.forEach((el, i) => el.replaceWith(next[i]));
  }

  async function poll() {
    clearTimeout(timer);
    if (busy || document.hidden) return;
    busy = true;
    let delay = 5000;
    try {
      const response = await fetch(`${root.dataset.feed}?after=${last}`, { cache: 'no-store' });
      if (response.status === 403) return; // logged out: stop asking
      if (!response.ok) throw new Error(response.status);
      const data = await response.json();
      badge.textContent = data.unread;
      badge.hidden = !data.unread;
      if (data.items.length) {
        last = data.last;
        data.items.slice().reverse().forEach(n => toast(n.text, n.url));
        stale = true;
      }
      if (stale) {
        await refresh(); // if this fails, the next poll tries again
        stale = false;
      }
    } catch {
      delay = 20000; // offline or server restarting
    }
    busy = false;
    timer = setTimeout(poll, delay);
  }

  document.addEventListener('visibilitychange', () => { if (!document.hidden) poll(); });
  timer = setTimeout(poll, 5000);
})();
