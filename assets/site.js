const menuButton = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.navigation');
menuButton?.addEventListener('click', () => {
  const isOpen = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(isOpen));
  navigation.classList.toggle('open', isOpen);
});
navigation?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  menuButton?.setAttribute('aria-expanded', 'false');
  navigation.classList.remove('open');
}));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menuButton?.getAttribute('aria-expanded') === 'true') {
    menuButton.setAttribute('aria-expanded', 'false');
    navigation.classList.remove('open');
    menuButton.focus();
  }
});
document.querySelector('[data-print]')?.addEventListener('click', () => window.print());
const search = document.querySelector('#archive-search');
const year = document.querySelector('#archive-year');
const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
if (search && year) {
  const cards = [...document.querySelectorAll('.archive-card')];
  const update = () => {
    const words = normalize(search.value).trim().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      const matches = words.every(word => normalize(card.dataset.search).includes(word)) && (!year.value || card.dataset.year === year.value);
      card.hidden = !matches;
      if (matches) count++;
    }
    document.querySelector('#result-count').textContent = `${count} ${count === 1 ? 'artículo' : 'artículos'}`;
    document.querySelector('#empty-results').hidden = count !== 0;
  };
  search.addEventListener('input', update);
  year.addEventListener('change', update);
}
