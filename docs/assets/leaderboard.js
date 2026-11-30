import {byId, data, errorMessage, integer, node, second, selectOptions} from './site.js';

const columns = [
  {key: 'rank', label: '#', style: 'rank-cell'},
  {key: 'model', label: 'Model', style: 'model-cell', sort: 'asc'},
  {key: 'hgate', label: 'H-GATE', sort: 'desc', format: 'points'},
  {key: 'acc', label: 'Acc', sort: 'desc', format: '%'},
  {key: 'accS', label: 'Acc-S', sort: 'desc', format: '%'},
  {key: 'accHuman', label: 'Acc@Human', sort: 'desc', format: '%'},
  {key: 'time', label: 'Mean (s)', sort: 'asc', format: 's'},
  {key: 'p95', label: 'P95 (s)', sort: 'asc', format: 's'},
  {key: 'gpu', label: 'GPU', style: 'setting-cell'},
  {key: 'mode', label: 'Inference mode', style: 'setting-cell'},
];

const state = {key: 'hgate', direction: 'desc', page: 1};
const search = byId('model-search');
const gpu = byId('gpu');
const family = byId('family');
const mode = byId('mode');
const pageSize = byId('page-size');
const previous = byId('previous');
const next = byId('next');
const download = byId('export');
const sortHeaders = new Map();
let source = [];
let filtered = [];

function display(value, format, row) {
  if (value === null || value === undefined) return '—';
  if (format === 's') return Number(value).toFixed(2);
  const fixed = row.source === 'Appendix F.2' ? 2 : 1;
  return Number(value).toFixed(fixed) + (format === '%' ? '%' : '');
}

function selectRows() {
  const query = search.value.trim().toLowerCase();
  return source.filter((row) =>
    (!gpu.value || row.gpu === gpu.value) &&
    (!family.value || row.family === family.value) &&
    (!mode.value || row.mode === mode.value) &&
    [row.model, row.family, row.mode, row.setting].join(' ').toLowerCase().includes(query)
  ).sort((a, b) => {
    const left = a[state.key];
    const right = b[state.key];
    if (left == null) return right == null ? 0 : 1;
    if (right == null) return -1;
    const comparison = typeof left === 'number'
      ? left - right
      : String(left).localeCompare(right, 'en', {numeric: true, sensitivity: 'base'});
    const direction = state.direction === 'asc' ? 1 : -1;
    return direction * comparison || b.hgate - a.hgate || a.model.localeCompare(b.model);
  });
}

function renderHeaders() {
  columns.forEach((column) => {
    const th = node('th', column.style);
    th.scope = 'col';
    if (column.sort) {
      const button = node('button', '', column.label);
      button.type = 'button';
      const arrows = node('span', 'order-arrows');
      arrows.setAttribute('aria-hidden', 'true');
      arrows.append(node('i', 'order-up'), node('i', 'order-down'));
      button.append(arrows);
      button.addEventListener('click', () => {
        state.direction = state.key === column.key
          ? state.direction === 'desc' ? 'asc' : 'desc'
          : column.sort;
        state.key = column.key;
        state.page = 1;
        render();
      });
      th.append(button);
      sortHeaders.set(column.key, th);
    } else {
      th.textContent = column.label;
    }
    byId('board-head').append(th);
  });
}

function resultRow(row, index) {
  const tr = node('tr');
  columns.forEach((column) => {
    const {key, format, style} = column;
    const td = node('td', style);
    if (key === 'rank') {
      td.textContent = index;
    } else if (key === 'mode') {
      td.textContent = row.mode;
      if (row.setting) td.append(node('span', 'mode-pill', row.setting));
    } else if (format) {
      td.classList.add('numeric', key);
      td.textContent = display(row[key], format, row);
    } else {
      td.textContent = row[key];
    }
    td.classList.toggle('sorted', key === state.key);
    tr.append(td);
  });
  return tr;
}

function render() {
  filtered = selectRows();
  const number = Number(pageSize.value);
  const pages = Math.max(1, Math.ceil(filtered.length / number));
  state.page = Math.min(pages, state.page);
  const start = (state.page - 1) * number;
  const rows = filtered.slice(start, start + number).map((row, index) => resultRow(row, index + start + 1));
  sortHeaders.forEach((th, key) => {
    if (key === state.key) th.setAttribute('aria-sort', state.direction === 'asc' ? 'ascending' : 'descending');
    else th.removeAttribute('aria-sort');
  });
  if (!rows.length) {
    const row = node('tr');
    const cell = node('td', 'no-results', 'No models match these filters.');
    cell.colSpan = columns.length;
    row.append(cell);
    rows.push(row);
  }
  byId('board-body').replaceChildren(...rows);
  byId('board-summary').textContent = integer.format(filtered.length) +
    (filtered.length === 1 ? ' result' : ' results') + ' · ' + (gpu.value || 'All GPUs');
  byId('page-position').textContent = state.page + ' / ' + pages;
  previous.disabled = state.page <= 1;
  next.disabled = state.page >= pages;
  download.disabled = !filtered.length;
}

function reset() {
  search.value = '';
  gpu.value = 'H200';
  family.value = '';
  mode.value = '';
  pageSize.value = '15';
  Object.assign(state, {key: 'hgate', direction: 'desc', page: 1});
  render();
}

function exportCSV() {
  const escape = (value) => '"' + String(value ?? '').replaceAll('"', '""') + '"';
  const header = ['Model', 'Family', 'GPU', 'Inference mode', 'Setting', 'H-GATE',
    'Acc (%)', 'Acc-S (%)', 'Acc@Human (%)', 'Mean (s)', 'P95 (s)', 'Source'];
  const rows = filtered.map((r) => [r.model, r.family, r.gpu, r.mode, r.setting,
    r.hgate, r.acc, r.accS, r.accHuman, r.time, r.p95, r.source]);
  const csv = [header, ...rows].map((row) => row.map(escape).join(',')).join('\r\n');
  const url = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8;'}));
  const link = node('a');
  link.href = url;
  link.download = 'screenspot-efficiency-results.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

try {
  const result = await data('leaderboard');
  source = result.results;
  byId('human-hgate').textContent = result.human.hgate.toFixed(1);
  byId('human-acc').textContent = result.human.acc.toFixed(1) + '%';
  byId('human-time').textContent = second(result.human.time);
  selectOptions(gpu, result.gpus, 'All GPUs');
  selectOptions(family, [...new Set(source.map((row) => row.family))].sort(), 'All families');
  selectOptions(mode, [...new Set(source.map((row) => row.mode))], 'All modes');
  renderHeaders();
  reset();
  [search, gpu, family, mode, pageSize].forEach((control) => {
    control.addEventListener(control === search ? 'input' : 'change', () => {
      state.page = 1;
      render();
    });
  });
  byId('board-filters').addEventListener('submit', (event) => event.preventDefault());
  byId('board-filters').addEventListener('reset', (event) => {
    event.preventDefault();
    reset();
  });
  previous.addEventListener('click', () => { state.page -= 1; render(); });
  next.addEventListener('click', () => { state.page += 1; render(); });
  download.addEventListener('click', exportCSV);
} catch (error) {
  console.error(error);
  errorMessage(byId('board-summary').parentElement, 'Leaderboard results could not be loaded.');
}
