import {byId, data, errorMessage, integer, node} from './site.js';

function distribution(id, rows, color = 'green') {
  const parent = byId(id);
  const max = Math.max(...rows.map((row) => row.tasks));
  rows.forEach((row) => {
    const wrap = node('div', 'stat-bar');
    const label = node('div', 'bar-label');
    const colorName = row.id >= 'E' ? 'warm' : color;
    label.append(node('span', '', row.name), node('strong', '', integer.format(row.tasks)));
    const track = node('div', 'bar-track');
    track.setAttribute('aria-hidden', 'true');
    const fill = node('span', colorName);
    fill.style.setProperty('--bar-width', row.tasks / max * 100 + '%');
    track.append(fill);
    wrap.append(label, track);
    parent.append(wrap);
  });
}

function renderTaxonomy(result) {
  const query = byId('scenario-search').value.trim().toLowerCase();
  const mode = byId('scenario-mode').value;
  const target = byId('scenario-groups');
  const initiallyOpen = new Set([...target.querySelectorAll('details[open]')].map((item) => item.dataset.id));
  const firstRender = target.children.length === 0;
  const groups = [];
  result.categories.forEach((category) => {
    const type = category.id < 'E' ? 'routine' : 'timed';
    if (mode && mode !== type) return;
    const matches = result.scenarios.filter((item) =>
      item.id.startsWith(category.id) &&
      [item.id, item.name, item.description, category.name].join(' ').toLowerCase().includes(query)
    );
    if (!matches.length) return;
    const group = node('details', 'scenario-group');
    group.dataset.id = category.id;
    group.open = Boolean(query) || initiallyOpen.has(category.id) || firstRender && groups.length === 0;
    const summary = node('summary', '', category.name);
    summary.append(node('small', '', matches.length + (matches.length === 1 ? ' scenario' : ' scenarios')));
    const list = node('ul', 'scenario-list');
    matches.forEach((item) => {
      const row = node('li');
      const info = node('div');
      info.append(node('strong', '', item.name), node('p', '', item.description));
      row.append(node('span', '', item.id), info, node('strong', '', integer.format(item.tasks)));
      list.append(row);
    });
    group.append(summary, list);
    groups.push(group);
  });
  target.replaceChildren(...(groups.length ? groups : [node('p', 'empty', 'No scenarios match these filters.')]));
}

try {
  const result = await data('benchmark');
  distribution('category-bars', result.categories);
  distribution('domain-bars', result.domains, 'blue');
  distribution('platform-bars', result.platforms, 'blue');
  distribution('language-bars', result.languages);
  renderTaxonomy(result);
  byId('scenario-search').addEventListener('input', () => renderTaxonomy(result));
  byId('scenario-mode').addEventListener('change', () => renderTaxonomy(result));
} catch (error) {
  console.error(error);
  errorMessage(byId('scenario-groups'), 'Benchmark statistics could not be loaded.');
}
