// The catalogue, definitions and opposite links are static HTML.
(() => {
  'use strict';
  const form = document.querySelector('.objects-filters');
  const status = document.querySelector('.objects-count');
  const search = form.elements.q;
  const filters = Array.from(form.querySelectorAll('select'));
  const normalize = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const entries = Array.from(document.querySelectorAll('.objects [data-search]'), node => ({
    node,
    name: normalize(node.querySelector('h2').textContent.trim()),
    text: normalize(node.dataset.search + ' ' + node.textContent),
    values: filters.map(({name}) => {
      const value = node.dataset[name];
      return ['format', 'type'].includes(name) ? JSON.parse(value) : [value];
    })
  }));

  const originalPosition = document.createComment('alphabetical position');
  let promoted;
  function filter() {
    const query = normalize(search.value).trim();
    const terms = query.split(/\s+/);
    let count = 0;
    for (const {node, text, values} of entries) {
      node.hidden = !terms.every(term => text.includes(term)) ||
        filters.some(({value}, i) => value && !values[i].includes(value));
      if (!node.hidden) count++;
    }
    // Put exact names first, even for types like "file" found in many descriptions.
    const exact = entries.find(entry => entry.name === query && !entry.node.hidden);
    if (exact !== promoted) {
      if (promoted) originalPosition.replaceWith(promoted.node);
      if (exact) {
        exact.node.before(originalPosition);
        entries[0].node.before(exact.node);
      }
      promoted = exact;
    }
    const unit = status.dataset.unit;
    status.textContent = count ? `${count} of ${entries.length} ${unit}` :
      `No matching ${unit}. Try another search or reset the filters.`;
  }

  function update() {
    filter();
    const url = new URL(location.href);
    url.hash = '';
    for (const {name, value} of [search, ...filters]) {
      if (value) url.searchParams.set(name, value);
      else url.searchParams.delete(name);
    }
    history.replaceState(null, '', url);
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    for (const control of [search, ...filters]) control.value = params.get(control.name) || '';
    filter();
  }

  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('reset', event => {
    event.preventDefault();
    for (const control of [search, ...filters]) control.value = '';
    update();
    search.focus();
  });
  const top = document.querySelector('.objects-top');
  new IntersectionObserver(([entry]) => {
    top.hidden = entry.isIntersecting;
  }).observe(form);
  window.addEventListener('pageshow', restore);
  window.addEventListener('popstate', restore);
  restore();
  form.hidden = false;
})();
