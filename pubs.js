/* Publication search and year filter. The list itself is static HTML written by scripts/build.py. */
(function () {
  'use strict';
  const items = Array.from(document.querySelectorAll('.jsc-pubs li'));
  const search = document.getElementById('pubSearch');
  const year = document.getElementById('pubYear');
  const count = document.getElementById('pubCount');
  if (!items.length || !search || !year) return;

  // Year options, newest first, from the data-year attributes.
  [...new Set(items.map((li) => li.dataset.year))].sort((a, b) => b - a).forEach((y) => {
    year.add(new Option(y, y));
  });
  // Lowercased text once, for fast matching.
  items.forEach((li) => { li._text = li.textContent.toLowerCase(); });

  function apply() {
    const words = search.value.toLowerCase().split(/\s+/).filter(Boolean);
    const y = year.value;
    let shown = 0;
    items.forEach((li) => {
      const ok = (!y || li.dataset.year === y) && words.every((w) => li._text.includes(w));
      li.hidden = !ok;
      if (ok) shown += 1;
    });
    count.textContent = shown === items.length ? '' : `${shown} of ${items.length} shown`;
  }
  search.addEventListener('input', apply);
  year.addEventListener('change', apply);
})();
