import {byId, data, errorMessage, integer, node} from './site.js';
import {line, svg} from './svg.js?v=2';

const chart = byId('taxonomy-chart');
const plot = byId('taxonomy-plot');
const targets = byId('taxonomy-targets');
const caption = byId('taxonomy-caption');
const tierHeight = 48;

function taxonomy(data) {
  const firstTimed = 'E';
  const modes = [
    {name:'Routine grounding', description:'Locate the target in a common operation.', timed:false},
    {name:'Time-sensitive grounding', description:'Locate the target and respond within its valid action window.', timed:true},
  ];
  const tiers = [[], [], []];
  let offset = 0;
  for (const mode of modes) {
    const categories = data.categories.filter(({id}) => (id >= firstTimed) === mode.timed);
    const tasks = categories.reduce((sum, category) => sum + category.tasks, 0);
    tiers[0].push({...mode, offset, tasks});
    for (const category of categories) {
      tiers[1].push({...category, offset, timed:mode.timed});
      for (const scenario of data.scenarios.filter(({id}) => id.startsWith(category.id))) {
        tiers[2].push({...scenario, offset, timed:mode.timed});
        offset += scenario.tasks;
      }
    }
  }
  return {tiers, total:offset};
}

function showTaxonomy(result) {
  const {tiers, total} = taxonomy(result);
  const segments = tiers.flatMap((tier, level) => tier.map((item) => ({...item, level})));
  const [routine, timed] = tiers[0];
  const summary = [routine, timed].map(({name,tasks}) => name + ' ' + integer.format(tasks) + ' tasks').join(' · ');
  plot.setAttribute('aria-label', summary + '. Widths show task counts for modes, categories and scenarios.');
  let hovered;
  let focused;

  const pattern = svg('pattern', {id:'timed-pattern', width:6, height:6, patternUnits:'userSpaceOnUse', patternTransform:'rotate(45)'});
  pattern.append(svg('rect', {width:6,height:6,fill:'var(--paper)'}),
    line(.5, 0, .5, 6, 'taxonomy-stripe'));
  const defs = svg('defs', {});
  defs.append(pattern);
  plot.append(defs);

  const marks = segments.map((segment) => {
    const g = svg('g', {class:'taxonomy-mark' + (segment.timed ? ' taxonomy-timed' : '')});
    const rect = svg('rect', {y:segment.level * tierHeight + 1,height:tierHeight - 2,class:'taxonomy-segment'});
    const label = svg('text', {y:(segment.level + .5) * tierHeight + 5,'text-anchor':'middle'}, segment.level === 2 ? segment.id : segment.name);
    g.append(rect,label);
    plot.append(g);
    return {g,rect,label};
  });

  function highlight() {
    const active = hovered ?? focused;
    const selected = segments[active];
    marks.forEach(({g}, index) => g.classList.toggle('is-muted', Boolean(selected) && index !== active));
    caption.replaceChildren();
    if (!selected) {
      caption.textContent = summary;
      return;
    }
    caption.append(node('strong','',selected.name),node('span','',selected.description),
      node('span','taxonomy-count',integer.format(selected.tasks) + ' tasks'));
  }

  function setFocus(index) {
    buttons.forEach((button,i) => {button.tabIndex = i === index ? 0 : -1;});
  }

  const buttons = segments.map((item,index) => {
    const button = node('button');
    button.type = 'button';
    button.setAttribute('aria-label',item.name + ', ' + integer.format(item.tasks) + ' tasks');
    button.addEventListener('pointerenter',()=>{hovered=index;highlight();});
    button.addEventListener('pointerleave',()=>{hovered=undefined;highlight();});
    button.addEventListener('focus',()=>{focused=index;setFocus(index);highlight();});
    button.addEventListener('blur',()=>{focused=undefined;highlight();});
    button.addEventListener('click',()=>{button.focus();});
    button.addEventListener('keydown',(event)=>{
      if (!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'].includes(event.key)) return;
      event.preventDefault();
      hovered = undefined;
      let next = {ArrowLeft:index-1, ArrowRight:index+1, Home:0, End:segments.length-1}[event.key];
      if (next === undefined) {
        const level = item.level + (event.key === 'ArrowUp' ? -1 : 1);
        const middle = item.offset + item.tasks / 2;
        next = segments.findIndex((segment)=>segment.level === level && segment.offset <= middle && middle < segment.offset + segment.tasks);
        if (next === -1) return;
      }
      buttons[Math.max(0,Math.min(segments.length-1,next))].focus();
    });
    return button;
  });
  targets.append(...buttons);
  setFocus(0);
  highlight();

  function layout() {
    const width = chart.clientWidth;
    segments.forEach(({offset,tasks,level},index)=>{
      const left = offset / total * width;
      const span = tasks / total * width;
      const {label,rect} = marks[index];
      rect.setAttribute('x',left + .5);
      rect.setAttribute('width',Math.max(.5,span - 1));
      label.setAttribute('x',left + span / 2);
      label.style.visibility = span >= label.getComputedTextLength() + 12 ? 'visible' : 'hidden';
      Object.assign(buttons[index].style,{left:left+'px',top:level*tierHeight+'px',width:span+'px',height:tierHeight+'px'});
    });
  }
  layout();
  document.fonts.ready.then(layout);
  new ResizeObserver(layout).observe(chart);
}

function renderTable({categories,scenarios}) {
  const table = document.querySelector('.taxonomy-table');
  for (const category of categories) {
    const body = node('tbody');
    const heading = node('tr','taxonomy-group');
    const label = node('th');
    label.scope = 'rowgroup';
    label.colSpan = 3;
    label.append(node('strong','',category.name),node('span','',integer.format(category.tasks) + ' tasks'));
    heading.append(label);
    body.append(heading);
    for (const row of scenarios.filter(({id}) => id.startsWith(category.id))) {
      const tr = node('tr');
      const name = node('th','',row.name);
      name.scope = 'row';
      tr.append(name,node('td','',row.description),node('td','taxonomy-count',integer.format(row.tasks)));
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
    const plot = svg('svg',{width:'100%',height:2,role:'img','aria-label':name + ', ' + integer.format(tasks) + ' tasks'});
    plot.append(line(0,1,'100%',1,'distribution-track'),line(0,1,tasks/maximum*100+'%',1,'distribution-value'));
    item.append(text,plot);
    return item;
  }));
}

try {
  const result = await data('benchmark');
  showTaxonomy(result);
  renderTable(result);
  distribution('domain-distribution',result.domains);
  distribution('platform-distribution',result.platforms);
  distribution('language-distribution',result.languages);
} catch (error) {
  console.error(error);
  errorMessage(caption,'Benchmark statistics could not be loaded.');
}
