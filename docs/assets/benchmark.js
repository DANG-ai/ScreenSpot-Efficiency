import {byId, data, errorMessage, integer, node} from './site.js';
import {line, svg} from './svg.js?v=2';

function renderTable({categories,scenarios}) {
  const table = document.querySelector('.taxonomy-table');
  const maximum = Math.max(...scenarios.map(({tasks}) => tasks));
  for (const category of categories) {
    const body = node('tbody');
    body.dataset.category = category.id;
    const heading = node('tr','taxonomy-group');
    const label = node('th');
    label.scope = 'rowgroup';
    label.colSpan = 4;
    const swatch = node('span','taxonomy-swatch');
    swatch.setAttribute('aria-hidden','true');
    label.append(swatch,node('strong','',category.name),node('span','taxonomy-group-count',integer.format(category.tasks) + ' tasks'));
    heading.append(label);
    body.append(heading);
    for (const row of scenarios.filter(({id}) => id.startsWith(category.id))) {
      const tr = node('tr');
      const name = node('th','',row.name);
      name.scope = 'row';
      const count = node('td','taxonomy-count');
      const countValue = node('span','taxonomy-task-value');
      const barAnchor = node('span','taxonomy-task-bar-anchor');
      const bar = svg('svg',{height:4,'aria-hidden':'true',class:'taxonomy-task-bar'});
      bar.append(line((1-row.tasks/maximum)*100+'%',2,'100%',2,'taxonomy-task-fill'));
      barAnchor.append(bar);
      countValue.append(barAnchor,node('span','taxonomy-task-number',integer.format(row.tasks)));
      count.append(countValue);
      tr.append(node('td','taxonomy-id',row.id),name,node('td','taxonomy-definition',row.description),count);
      body.append(tr);
    }
    table.append(body);
  }
}

function distribution(id,rows) {
  const maximum = Math.max(...rows.map(({tasks}) => tasks));
  byId(id).append(...rows.toSorted((a,b)=>b.tasks-a.tasks).map(({name,tasks}) => {
    const item = node('li');
    const text = node('div');
    text.append(node('span','',name),node('span','',integer.format(tasks)));
    const plot = svg('svg',{width:'100%',height:4,role:'img','aria-label':name + ', ' + integer.format(tasks) + ' tasks'});
    plot.append(line(0,2,'100%',2,'distribution-track'),line(0,2,tasks/maximum*100+'%',2,'distribution-value'));
    item.append(text,plot);
    return item;
  }));
}

try {
  const result = await data('benchmark');
  renderTable(result);
  distribution('domain-distribution',result.domains);
  distribution('platform-distribution',result.platforms);
  distribution('language-distribution',result.languages);
} catch (error) {
  console.error(error);
  errorMessage(document.querySelector('.benchmark-taxonomy'),'Task data could not be loaded.');
}
