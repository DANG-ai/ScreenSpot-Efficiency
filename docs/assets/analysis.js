import {byId, data, errorMessage, integer, node} from './site.js';
import {line, svg} from './svg.js?v=2';

const mid = (a,b) => (a+b)/2;
const linear = (start,end,min,max) => value => start + (value-min)/(max-min)*(end-start);
const label = (x,y,text,className='chart-tick',anchor='middle') =>
  svg('text',{x,y,class:className,'text-anchor':anchor},text);
const point = (x,y,radius,className='chart-point') => svg('circle',{cx:x,cy:y,r:radius,class:className});

function plotFigure(figure, height, description, draw) {
  const canvas = node('div','research-canvas');
  const graphic = svg('svg',{width:'100%',height,role:'img','aria-label':description});
  const targets = node('div','research-targets');
  targets.setAttribute('role','group');
  targets.setAttribute('aria-label','Data points. Use arrow keys to move between points.');
  const output = node('output','research-detail');
  output.setAttribute('aria-hidden','true');
  output.hidden = true;
  canvas.append(graphic,targets);
  const caption = figure.querySelector('figcaption');
  figure.insertBefore(canvas,caption);
  figure.insertBefore(output,caption);
  let buttons = [];
  let active;
  let hovered;
  let focused;
  let positions = [];

  function updateSelection() {
    const index = hovered ?? focused;
    if (active !== undefined) positions[active]?.mark?.classList.remove('chart-highlight');
    active = index;
    output.hidden = index === undefined;
    if (index !== undefined) {
      output.textContent = positions[index].description;
      positions[index].mark?.classList.add('chart-highlight');
    }
  }

  function createButtons() {
    buttons = positions.map((entry,index)=>{
      const button = node('button');
      button.type = 'button';
      button.tabIndex = index === 0 ? 0 : -1;
      button.setAttribute('aria-label',entry.description);
      button.addEventListener('pointerenter',()=>{hovered=index;updateSelection();});
      button.addEventListener('pointerleave',()=>{hovered=undefined;updateSelection();});
      button.addEventListener('focus',()=>{
        focused=index;
        buttons.forEach((target,i)=>{target.tabIndex=i===index?0:-1;});
        updateSelection();
      });
      button.addEventListener('blur',()=>{focused=undefined;updateSelection();});
      button.addEventListener('click',()=>button.focus());
      button.addEventListener('keydown',event=>{
        const moves={ArrowLeft:index-1,ArrowUp:index-1,ArrowRight:index+1,ArrowDown:index+1,Home:0,End:positions.length-1};
        if (!(event.key in moves)) return;
        event.preventDefault();
        hovered=undefined;
        buttons[Math.max(0,Math.min(positions.length-1,moves[event.key]))].focus();
      });
      return button;
    });
    targets.replaceChildren(...buttons);
  }

  function render() {
    const width = canvas.clientWidth;
    graphic.replaceChildren();
    positions = draw(graphic,width,height);
    if (!buttons.length) createButtons();
    positions.forEach(({x,y,hit},index)=>{
      const size=hit??16;
      Object.assign(buttons[index].style,{left:(x-size/2)+'px',top:(y-size/2)+'px',width:size+'px',height:size+'px'});
    });
    updateSelection();
  }
  render();
  new ResizeObserver(render).observe(canvas);
}

function axes(graphic,{left,right,top,bottom,x,y,xticks,yticks,xTitle='',yTitle='',formatX=String,formatY=String}) {
  graphic.append(line(left,bottom,right,bottom,'chart-axis'));
  if (y) {
    graphic.append(line(left,top,left,bottom,'chart-axis'));
    for (const value of yticks) {
      const py=y(value);
      graphic.append(line(left-4,py,left,py,'chart-axis'),label(left-8,py+4,formatY(value),'chart-tick','end'));
    }
  }
  for (const value of xticks) {
    const px=x(value);
    graphic.append(line(px,bottom,px,bottom+4,'chart-axis'),label(px,bottom+20,formatX(value)));
  }
  if (xTitle) graphic.append(label(mid(left,right),bottom+43,xTitle,'chart-axis-label'));
  if (yTitle) graphic.append(label(left,top-13,yTitle,'chart-axis-label','start'));
}

function accuracyScatter({results,human}) {
  const models=results.filter(row=>row.gpu==='H200'&&row.time>0&&row.acc!=null);
  const leaders=models.toSorted((a,b)=>b.hgate-a.hgate).slice(0,3);
  const expert={...human,model:'Human experts',isHuman:true};
  const entries=[...models,expert];
  plotFigure(byId('accuracy-plot'),466,'Accuracy versus mean latency for H200 configurations. The leading model has 42.2% accuracy at 1.45 seconds. Human experts achieve 99.0% at 2.35 seconds.',(g,w,h)=>{
    const left=48,right=w-23,top=32,bottom=h-54;
    const logs=entries.map(row=>Math.log2(row.time));
    const min=Math.floor(Math.min(...logs)),max=Math.ceil(Math.max(...logs));
    const scale=linear(left,right,min,max);
    const x=v=>scale(Math.log2(v)), y=linear(bottom,top,0,100);
    const steps=Array.from({length:max-min+1},(_,i)=>2**(min+i));
    axes(g,{left,right,top,bottom,x,y,xticks:w<540?steps.filter((_,i)=>i%2===0):steps,
      yticks:[0,25,50,75,100],xTitle:'Mean latency (s, log scale)',yTitle:'Accuracy (%)'});
    const positions=entries.map(row=>{
      const px=x(row.time),py=y(row.acc);
      const mark=point(px,py,row.isHuman?5:3.5,row.isHuman?'chart-point chart-human':'chart-point chart-muted-point');
      g.append(mark);
      const detail=[row.model,row.mode,row.acc.toFixed(1)+'% accuracy',row.time.toFixed(2)+' s mean latency'].filter(Boolean).join(' · ');
      return {x:px,y:py,mark,description:detail};
    });
    const directlyLabeled=matchMedia('(max-width: 767px)').matches?leaders.slice(0,1):leaders;
    const labelBoxes=[];
    for (const row of [...directlyLabeled,expert]) {
      const {x:px,y:py}=positions[entries.indexOf(row)];
      const text=label(0,0,row.model,row.isHuman?'chart-direct chart-human-label':'chart-direct','start');
      g.append(text);
      const {x:offsetX,y:offsetY,width,height}=text.getBBox();
      const directions=[[1,-1],[-1,-1],[1,1],[-1,1]];
      const candidates=[8,14,20,28,38,50].flatMap(gap=>directions.map(([horizontal,vertical])=>{
        const x=horizontal>0?px+gap:px-gap-width;
        const y=vertical>0?py+gap:py-gap-height;
        return {x,y,right:x+width,bottom:y+height,gap,horizontal,vertical};
      }));
      const box=candidates.find(candidate=>candidate.x>=left && candidate.right<=w-8 &&
        candidate.y>=top-2 && candidate.bottom<=bottom &&
        positions.every(p=>p.x+7<candidate.x || p.x-7>candidate.right ||
          p.y+7<candidate.y || p.y-7>candidate.bottom) &&
        labelBoxes.every(other=>other.right+4<candidate.x || other.x-4>candidate.right ||
          other.bottom+4<candidate.y || other.y-4>candidate.bottom));
      if (!box) {
        text.remove();
        continue;
      }
      text.setAttribute('x',box.x-offsetX);
      text.setAttribute('y',box.y-offsetY);
      if (box.gap!==8 || box.horizontal!==1 || box.vertical!==-1) {
        const radius=row.isHuman?5:3.5;
        const inset=(radius+1)/Math.SQRT2;
        const endX=box.horizontal>0?box.x-2:box.right+2;
        const endY=box.vertical>0?box.y-2:box.bottom+2;
        g.insertBefore(line(px+box.horizontal*inset,py+box.vertical*inset,endX,endY,'chart-label-leader'),text);
      }
      labelBoxes.push(box);
    }
    return positions;
  });
}

function pairedPlot(figure, rows, zoom=false) {
  const rowHeight=zoom?30:22;
  const height=rows.length*rowHeight+(zoom?70:94);
  const description=zoom
    ? 'For every paired H200 comparison, H-GATE is lower after zooming in.'
    : 'Full accuracy is lower than spatial accuracy for every configuration in the paper’s main results table.';
  plotFigure(figure,height,description,(g,w,h)=>{
    const left=w<500?135:193,right=w-20,top=zoom?12:36,bottom=h-53;
    const x=linear(left,right,zoom?10:0,zoom?45:60);
    const ticks=zoom?(w<500?[10,20,30,45]:[10,15,20,25,30,35,40,45]):(w<500?[0,20,40,60]:[0,10,20,30,40,50,60]);
    axes(g,{left,right,top,bottom,x,xticks:ticks,
      xTitle:zoom?'H-GATE':'Accuracy (%)'});
    g.append(line(left,top,left,bottom,'chart-axis'));
    return rows.map(({model,start,end},index)=>{
      const py=top+index*rowHeight+rowHeight/2;
      const startX=x(start),endX=x(end);
      const mark=svg('g',{class:'chart-pair'});
      const suffix=zoom?'':'%';
      const open=point(startX,py,3.5,'chart-point chart-open');
      mark.append(line(endX,py,startX,py,'chart-pair-line'),open);
      if (zoom) {
        mark.append(svg('path',{d:'M '+endX+' '+py+' l 6 -3.5 v 7 z',class:'chart-point'}));
      } else {
        mark.append(point(endX,py,3.5));
      }
      g.append(label(left-9,py+4,model,'chart-tick','end'),mark);
      if (zoom && w>=640) {
        g.append(label(endX-8,py+4,end.toFixed(2),'chart-tick','end'),
          label(startX+8,py+4,start.toFixed(2),'chart-tick','start'));
      } else if (!zoom && index===0) {
        g.append(label(endX-3,py-9,'Acc','chart-direct','end'),
          label(startX+3,py-9,'Acc-S','chart-direct','start'));
      }
      const detail=zoom
        ? model+' · Default '+start.toFixed(2)+' · Zoom-in '+end.toFixed(2)+' H-GATE'
        : model+' · Acc-S '+start.toFixed(1)+suffix+' · Acc '+end.toFixed(1)+suffix;
      return {x:mid(startX,endX),y:py,mark,description:detail};
    });
  });
}

function smallSeries(container,title,rows,options) {
  const item=node('figure','research-series');
  item.append(node('h4','',title));
  container.append(item);
  const {min,max,ticks,start,end,xticks,formatX,formatY,xTitle,description}=options;
  plotFigure(item,212,description,(g,w,h)=>{
    const left=40,right=w-23,top=30,bottom=h-55;
    const x=linear(left,right,start,end),y=linear(bottom,top,min,max);
    axes(g,{left,right,top,bottom,x,y,xticks:w<270&&xticks.length>3?[xticks[0],xticks[2],xticks.at(-1)]:xticks,
      yticks:ticks,xTitle,formatX,formatY});
    g.append(svg('polyline',{points:rows.map(row=>x(row.x)+','+y(row.y)).join(' '),class:'chart-series-line'}));
    return rows.map(row=>{
      const px=x(row.x),py=y(row.y);
      const mark=point(px,py,3.5,row.open?'chart-point chart-open':'chart-point');
      g.append(mark);
      if(row.direct) g.append(label(px,py-8,row.direct,'chart-direct series-point-label'));
      return {x:px,y:py,mark,description:row.detail};
    });
  });
}

function budgetPlots(budgets) {
  for(const [index, [name, rows]] of Object.entries(budgets).entries()) {
    smallSeries(byId('budget-plots'),name,[...rows].reverse().map(row=>({
      x:row.ratio,y:row.hgate,open:row.ratio===1,
      direct:index===0&&row.ratio===1?'Default':undefined,
      detail:integer.format(row.tokens)+' mean input tokens · '+row.hgate.toFixed(1)+' H-GATE · '+row.acc.toFixed(1)+'% accuracy · '+row.time.toFixed(2)+' s'
    })),{min:28,max:38,ticks:[28,30,32,34,36,38],start:.125,end:1,xticks:[.125,.25,.5,.75,1],
      formatX:v=>v*100+'%',xTitle:'Token budget (% of default)',description:name+' H-GATE at each visual-token budget on H200.'});
  }
}

function hardwarePlots(results) {
  const gpus=['RTX 3090','RTX 4090','RTX 5090'];
  const rows=gpus.map(gpu=>results.find(row=>row.gpu===gpu&&row.model==='UI-Venus-1.5-8B'&&row.mode==='Default'));
  for (const {key,title,min,max,ticks,unit,fixed} of [
    {key:'accS',title:'Spatial accuracy',min:0,max:50,ticks:[0,10,20,30,40,50],unit:'%',fixed:1},
    {key:'time',title:'Mean latency',min:0,max:8,ticks:[0,2,4,6,8],unit:' s',fixed:2},
    {key:'hgate',title:'H-GATE',min:0,max:50,ticks:[0,10,20,30,40,50],unit:'',fixed:1},
  ]) {
    const points=rows.map((row,index)=>{
      const value=row[key].toFixed(fixed)+unit;
      return {x:index,y:row[key],direct:value,detail:row.gpu+' · '+value};
    });
    smallSeries(byId('hardware-plots'),title,points,{min,max,ticks,start:0,end:2,xticks:[0,1,2],
      formatX:i=>gpus[i].replace('RTX ',''),xTitle:'RTX GPU',description:title+' for UI-Venus-1.5-8B on '+points.map((row,i)=>gpus[i]+' '+row.direct).join(', ')+'.'});
  }
}

function setUpNavigation() {
  const links=[...document.querySelectorAll('.analysis-nav a')];
  const sections=links.map(link=>document.querySelector(link.hash));
  function synchronize() {
    const index = Math.max(0,sections.findLastIndex(section=>section.getBoundingClientRect().top<=120));
    links.forEach((link,i)=>{
      if(i===index) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  }
  synchronize();
  addEventListener('scroll',synchronize,{passive:true});
}

try {
  const [board,paper]=await Promise.all([data('leaderboard'),data('analysis'),document.fonts.ready]);
  accuracyScatter(board);
  pairedPlot(byId('temporal-plot'),paper.main.toSorted((a,b)=>b.acc-a.acc).map(row=>({model:row.model,start:row.accS,end:row.acc})));
  pairedPlot(byId('zoom-plot'),Object.entries(paper.zoom).sort((a,b)=>b[1].Default.hgate-a[1].Default.hgate).map(([model,pair])=>({model,start:pair.Default.hgate,end:pair['Zoom-in'].hgate})),true);
  budgetPlots(paper.budgets);
  hardwarePlots(board.results);
  setUpNavigation();
} catch (error) {
  console.error(error);
  errorMessage(byId('accuracy-plot'),'Analysis data could not be loaded.');
}
