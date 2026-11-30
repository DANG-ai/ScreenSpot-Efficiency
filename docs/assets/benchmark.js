import {byId, data, errorMessage, integer, node} from './site.js';
import {line, svg} from './svg.js?v=2';

const chart = byId('taxonomy-chart');
const plot = byId('taxonomy-plot');
const targets = byId('taxonomy-targets');
const caption = byId('taxonomy-caption');
const tierHeights = [56, 48, 40];
const tierTops = [0, 56, 104];

function taxonomy(data) {
  const firstTimed = 'E';
  const modes = [
    {name:'Routine grounding', short:'Routine', description:'Locate the target in a common operation.', timed:false},
    {name:'Time-sensitive grounding', short:'Time-sensitive', description:'Locate the target and respond within its valid action window.', timed:true},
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

function swatch(timed) {
  const key = svg('svg', {width:12,height:12,viewBox:'0 0 12 12',class:'taxonomy-swatch','aria-hidden':'true'});
  key.append(svg('rect',{x:.5,y:.5,width:11,height:11,class:timed?'swatch-timed':'swatch-routine'}));
  return key;
}

function showTaxonomy(result) {
  const {tiers, total} = taxonomy(result);
  const segments = tiers.flatMap((tier, level) => tier.map((item) => ({...item, level})));
  const [routine, timed] = tiers[0];
  const summaries = [routine, timed].map(({name,tasks}) =>
    name + ' ' + integer.format(tasks) + ' tasks · ' + (tasks / total * 100).toFixed(2) + '%');
  const summary = summaries.join('. ');
  caption.style.setProperty('--routine-share', routine.tasks / total * 100 + '%');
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
    const top = tierTops[segment.level];
    const height = tierHeights[segment.level];
    const rect = svg('rect', {y:top + 1.5,height:height - 3,class:'taxonomy-segment'});
    const backing = svg('rect', {class:'taxonomy-label-paper'});
    const label = svg('text', {y:top + height / 2 + 4,'text-anchor':'middle'});
    g.append(rect,backing,label);
    plot.append(g);
    return {g,rect,backing,label};
  });

  function highlight() {
    const active = hovered ?? focused;
    const selected = segments[active];
    marks.forEach(({g}, index) => g.classList.toggle('is-muted', Boolean(selected) && index !== active));
    caption.replaceChildren();
    caption.classList.toggle('taxonomy-overview', !selected);
    if (!selected) {
      caption.append(...summaries.map((text,index)=>{
        const item = node('span','taxonomy-mode-summary');
        item.append(swatch(index===1),node('span','',text));
        return item;
      }));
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
    segments.forEach(({offset,tasks,level,name,id,short,timed},index)=>{
      const left = offset / total * width;
      const span = tasks / total * width;
      const {label,rect,backing} = marks[index];
      const gap = Math.min(2,span*.5);
      const stroke = timed ? Math.min(1,(span-gap)/2) : 0;
      const widthInside = span-gap-stroke;
      rect.setAttribute('x',left+(gap+stroke)/2);
      rect.setAttribute('width',widthInside);
      rect.setAttribute('stroke-width',stroke);
      label.setAttribute('x',left+span/2);
      label.textContent = name;
      const padding = timed ? 16 : 8;
      if (label.getComputedTextLength()+padding>widthInside) label.textContent = id || short || '';
      const labelWidth = label.getComputedTextLength();
      const visible = Boolean(label.textContent) && (labelWidth+padding<=widthInside || id==='G');
      if (id==='G' && labelWidth+padding>widthInside) {
        label.setAttribute('x',width-labelWidth/2-8);
      }
      label.style.visibility = visible?'visible':'hidden';
      backing.style.visibility = timed&&visible?'visible':'hidden';
      if (timed&&visible) {
        const bounds = label.getBBox();
        backing.setAttribute('x',bounds.x-8);
        backing.setAttribute('y',bounds.y-3);
        backing.setAttribute('width',bounds.width+16);
        backing.setAttribute('height',bounds.height+6);
      }
      Object.assign(buttons[index].style,{left:left+'px',top:tierTops[level]+'px',width:span+'px',height:tierHeights[level]+'px'});
    });
  }

  layout();
  document.fonts.ready.then(layout);
  new ResizeObserver(layout).observe(chart);
}

function renderTable({categories,scenarios}) {
  const table = document.querySelector('.taxonomy-table');
  const maximum = Math.max(...scenarios.map(({tasks}) => tasks));
  for (const category of categories) {
    const timed = category.id >= 'E';
    const body = node('tbody');
    const heading = node('tr','taxonomy-group');
    const label = node('th');
    label.scope = 'rowgroup';
    label.colSpan = 4;
    label.append(swatch(timed),node('strong','',category.name),node('span','taxonomy-group-count',integer.format(category.tasks) + ' tasks'));
    heading.append(label);
    body.append(heading);
    for (const row of scenarios.filter(({id}) => id.startsWith(category.id))) {
      const tr = node('tr');
      const name = node('th','',row.name);
      name.scope = 'row';
      const count = node('td','taxonomy-count');
      const countValue = node('span','taxonomy-task-value');
      const barAnchor = node('span','taxonomy-task-bar-anchor');
      const bar = svg('svg',{height:2,'aria-hidden':'true',class:'taxonomy-task-bar'+(timed?' timed':'')});
      bar.append(line((1-row.tasks/maximum)*100+'%',1,'100%',1,'taxonomy-task-fill'));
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
