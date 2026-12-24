document.documentElement.classList.add('js');
const menu = document.querySelector('.menu'), links = document.getElementById('links');
menu.addEventListener('click', () => menu.setAttribute('aria-expanded', links.classList.toggle('open')));
links.addEventListener('click', () => { links.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); });
document.querySelectorAll('.wipe input').forEach(r =>
  r.addEventListener('input', () => r.parentElement.style.setProperty('--pos', r.value + '%')));

// Booking estimate (display only: the server recalculates the total).
const priceData = document.getElementById('prices');
if (priceData) {
  const prices = JSON.parse(priceData.textContent);
  const option = document.getElementById('id_option');
  const qty = document.getElementById('id_quantity');
  const out = document.getElementById('estimate');
  const update = () => {
    const item = prices[option.value];
    const length = document.getElementById('id_length');
    const width = document.getElementById('id_width');
    if (length) length.closest('p').hidden = width.closest('p').hidden = !(item && item.sqm);
    const area = item && item.sqm ? Math.round(Number(length.value) * Number(width.value) * 100) / 100 : 1;
    const total = item ? Math.round(item.price * area * Number(qty.value)) : 0;
    out.textContent = total > 0 ? `KSh ${total.toLocaleString('en-KE')}` : 'Choose an option to see your price.';
  };
  option.addEventListener('change', update);
  document.getElementById('id_quantity').form.addEventListener('input', update);
  update();
}

// Highlight the current staff section and bring it into view on narrow screens.
const tabs = document.querySelector('.tabs.staff');
if (tabs) {
  const here = [...tabs.querySelectorAll('a')]
    .filter(a => a.pathname !== '/staff/' ? location.pathname.startsWith(a.pathname) : location.pathname === a.pathname)
    .sort((a, b) => b.pathname.length - a.pathname.length)[0];
  if (here) {
    here.setAttribute('aria-current', 'page');
    tabs.scrollLeft = here.offsetLeft - tabs.offsetLeft - 16;
  }
}
