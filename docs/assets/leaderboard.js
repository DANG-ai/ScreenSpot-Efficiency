import {byId, data, errorMessage, integer, node, selectOptions} from './site.js';
import {mountRuler} from './ruler.js?v=2';
import {line, svg} from './svg.js?v=2';

const columns = [
  {key: 'rank', label: '#'},
  {key: 'model', label: 'Model', sort: 'asc'},
  {key: 'hgate', label: 'H-GATE', sort: 'desc', format: 'points'},
  {key: 'acc', label: 'Acc (%)', sort: 'desc', format: '%'},
  {key: 'accS', label: 'Acc-S (%)', sort: 'desc', format: '%'},
  {key: 'accHuman', label: 'Acc@Human (%)', sort: 'desc', format: '%'},
  {key: 'time', label: 'Mean (s)', sort: 'asc', format: 's'},
  {key: 'p95', label: 'P95 (s)', sort: 'asc', format: 's'},
  {key: 'gpu', label: 'GPU'},
  {key: 'mode', label: 'Inference mode'},
];

const initial = {gpu: 'H200', key: 'hgate', direction: 'desc', page: 1};
const state = {...initial};
const search = byId('model-search');
const family = byId('family');
const mode = byId('mode');
const pageSize = byId('page-size');
const previous = byId('previous');
const next = byId('next');
const download = byId('export');
const chart = byId('gap-chart');
const head = byId('board-head');
const body = byId('board-body');
const tableScroll = body.closest('.ranking-table-scroll');
let source, human, filtered, filteredColumns;
let stopRuler;
let headerGPU;
let selectedRow;
let csvURL;
let sortHeaders = new Map();
const gpuControls = new Map();
let rowElements = new Map();

function display(value, format, row) {
  if (value == null) return '—';
  const fixed = format === 's' || row.source === 'Appendix F.2' ? 2 : 1;
  return Number(value).toFixed(fixed);
}

function selectRows() {
  const query = search.value.trim().toLowerCase();
  return source.filter((row) =>
    (!state.gpu || row.gpu === state.gpu) &&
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
    return (state.direction === 'asc' ? 1 : -1) * comparison || b.hgate - a.hgate || a.model.localeCompare(b.model);
  });
}

function renderHeaders() {
  if (headerGPU === state.gpu) return;
  headerGPU = state.gpu;
  sortHeaders = new Map();
  filteredColumns = state.gpu ? columns.filter(({key}) => key !== 'gpu') : columns;
  head.replaceChildren(...filteredColumns.map(({key, label, sort, format}) => {
    const th = node('th', format ? 'numeric' : 'column-' + key);
    th.scope = 'col';
    th.classList.toggle('hgate-header', key === 'hgate');
    if (!sort) {
      th.textContent = label;
      return th;
    }
    const button = node('button', '', label);
    button.type = 'button';
    const arrows = node('span', 'order-arrows');
    arrows.setAttribute('aria-hidden', 'true');
    arrows.append(node('i', 'order-up'), node('i', 'order-down'));
    button.append(arrows);
    button.addEventListener('click', () => {
      state.direction = state.key === key ? (state.direction === 'desc' ? 'asc' : 'desc') : sort;
      state.key = key;
      state.page = 1;
      render({updateRuler: false});
    });
    th.append(button);
    sortHeaders.set(key, th);
    return th;
  }));
}

function scoreBar(score) {
  const bar = svg('svg', {viewBox: '0 0 200 12', width: 200, height: 12, 'aria-hidden': 'true', class: 'table-score'});
  const position = (value) => value * 2;
  bar.append(line(0, 6.5, 200, 6.5, 'table-score-track'),
    line(0, 6.5, position(score), 6.5, 'table-score-model'),
    line(position(human.hgate), 1.5, position(human.hgate), 11.5, 'table-score-human'));
  return bar;
}

function resultRow(row, rank, isHuman = false) {
  const tr = node('tr', isHuman ? 'human-reference' : '');
  tr.classList.toggle('ruler-linked', row === selectedRow);
  for (const {key, format} of filteredColumns) {
    const td = node('td', format ? 'numeric' : 'column-' + key);
    if (key === 'rank') td.textContent = isHuman ? '—' : rank;
    else if (key === 'model') td.textContent = isHuman ? 'Human experts' : row.model;
    else if (key === 'mode') {
      if (row.setting) {
        const label = node('span', 'ranking-mode-with-setting', row.mode + ' ');
        label.append(node('small', 'ranking-setting', row.setting));
        td.append(label);
      } else td.textContent = row.mode || '—';
    } else if (format) {
      const formatted = display(row[key], format, row);
      const [whole, fraction] = formatted.split('.');
      const decimal = node('span', 'decimal-value');
      td.setAttribute('aria-label', formatted);
      decimal.setAttribute('aria-hidden', 'true');
      decimal.append(node('span', '', whole), node('span', '', fraction === undefined ? '' : '.' + fraction));
      if (key === 'hgate') {
        const group = node('span', 'ranking-score');
        group.append(decimal, scoreBar(row.hgate));
        td.append(group);
      } else td.append(decimal);
    } else td.textContent = row[key] || '—';
    tr.append(td);
  }
  rowElements.set(row, tr);
  return tr;
}

function rowsPerPage() {
  return pageSize.value === 'all' ? Math.max(1, filtered.length) : Number(pageSize.value);
}

function renderTable() {
  const size = rowsPerPage();
  const pages = Math.max(1, Math.ceil(filtered.length / size));
  state.page = Math.min(pages, state.page);
  const start = (state.page - 1) * size;
  rowElements = new Map();
  const rows = filtered.slice(start, start + size).map((row, index) => resultRow(row, index + start + 1));
  if (!rows.length) {
    const row = node('tr');
    const cell = node('td', 'empty', 'No models match these filters.');
    cell.colSpan = filteredColumns.length;
    row.append(cell);
    rows.push(row);
  }
  const reference = resultRow(human, 0, true);
  const existingReference = byId('board-header').querySelector('.human-reference');
  if (existingReference) existingReference.replaceWith(reference);
  else head.after(reference);
  body.replaceChildren(...rows);
  byId('page-position').textContent = state.page + ' / ' + pages;
  previous.disabled = state.page <= 1;
  next.disabled = state.page >= pages;
}

function highlight(row) {
  rowElements.get(selectedRow)?.classList.remove('ruler-linked');
  selectedRow = row && !row.mode ? human : row;
  const index = filtered.indexOf(selectedRow);
  if (index >= 0 && !rowElements.has(selectedRow)) {
    state.page = Math.floor(index / rowsPerPage()) + 1;
    tableScroll.scrollTop = 0;
    renderTable();
  }
  rowElements.get(selectedRow)?.classList.add('ruler-linked');
}

function render({updateRuler = true} = {}) {
  filtered = selectRows();
  for (const select of [family,mode]) {
    select.nextElementSibling.textContent = select.selectedOptions[0].textContent;
  }
  renderHeaders();
  for (const [key, th] of sortHeaders) {
    if (key === state.key) th.setAttribute('aria-sort', state.direction === 'asc' ? 'ascending' : 'descending');
    else th.removeAttribute('aria-sort');
  }
  for (const [value, control] of gpuControls) control.setAttribute('aria-pressed', String(value === state.gpu));
  byId('reset').hidden = state.gpu === initial.gpu && !search.value.trim() && !family.value && !mode.value;
  const count = integer.format(filtered.length) + (filtered.length === 1 ? ' result' : ' results');
  byId('board-summary').textContent = count;
  download.setAttribute('aria-disabled', String(filtered.length === 0));
  if (filtered.length) download.href = '#board-summary';
  else download.removeAttribute('href');
  renderTable();
  if (!updateRuler) return;
  const configurations = filtered.length === 1 ? ' model configuration' : ' model configurations';
  byId('gap-context').textContent = integer.format(filtered.length) + configurations + (state.gpu ? ' on ' + state.gpu : ' across all GPUs');
  const best = filtered.reduce((top, row) => Math.max(top, row.hgate), 0);
  byId('gap-plot').setAttribute('aria-label', filtered.length
    ? 'The leading filtered model reaches ' + best.toFixed(1) + ' H-GATE compared with ' + human.hgate.toFixed(1) + ' for human experts.'
    : 'The human reference is ' + human.hgate.toFixed(1) + ' H-GATE. No models match the selected filters.');
  stopRuler?.();
  stopRuler = mountRuler(chart, filtered, human, highlight);
}

function reset() {
  search.value = '';
  family.value = '';
  mode.value = '';
  pageSize.value = '50';
  Object.assign(state, initial);
  render();
}

function exportCSV(event) {
  if (!filtered.length) return;
  const escape = (value) => '"' + String(value ?? '').replaceAll('"', '""') + '"';
  const fields = ['model', 'family', 'gpu', 'mode', 'setting', 'hgate', 'acc', 'accS', 'accHuman', 'time', 'p95', 'source'];
  const header = ['Model', 'Family', 'GPU', 'Inference mode', 'Setting', 'H-GATE',
    'Acc (%)', 'Acc-S (%)', 'Acc@Human (%)', 'Mean (s)', 'P95 (s)', 'Source'];
  const rows = filtered.map((row) => fields.map((key) => row[key]));
  const csv = [header, ...rows].map((row) => row.map(escape).join(',')).join('\r\n');
  if (csvURL) URL.revokeObjectURL(csvURL);
  csvURL = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8;'}));
  event.currentTarget.href = csvURL;
}

try {
  const result = await data('leaderboard');
  source = result.results;
  human = result.human;
  for (const value of [...result.gpus, '']) {
    const button = node('button', 'text-control', value || 'All');
    button.type = 'button';
    button.addEventListener('click', () => {
      state.gpu = value;
      state.page = 1;
      render();
    });
    byId('gpu-switch').append(button);
    gpuControls.set(value, button);
  }
  selectOptions(family, [...new Set(source.map((row) => row.family))].sort(), 'All model families');
  selectOptions(mode, [...new Set(source.map((row) => row.mode))], 'All inference modes');
  reset();
  for (const control of [search, family, mode]) {
    control.addEventListener(control === search ? 'input' : 'change', () => { state.page = 1; render(); });
  }
  pageSize.addEventListener('change', () => { state.page = 1; renderTable(); });
  byId('board-filters').addEventListener('submit', (event) => event.preventDefault());
  byId('board-filters').addEventListener('reset', (event) => { event.preventDefault(); reset(); });
  previous.addEventListener('click', () => { state.page -= 1; renderTable(); });
  next.addEventListener('click', () => { state.page += 1; renderTable(); });
  download.addEventListener('click', exportCSV);
} catch (error) {
  console.error(error);
  errorMessage(byId('board-summary').parentElement, 'Leaderboard results could not be loaded.');
}
