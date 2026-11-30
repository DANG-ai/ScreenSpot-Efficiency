import {byId, data, errorMessage, node, second} from './site.js';
import {line, svg} from './svg.js?v=2';

const feature = byId('sample-feature');
const player = byId('sample-player');
const gallery = byId('sample-gallery');
const timeline = byId('sample-player-timeline');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const modeOf = (sample) => sample.scenario[0] >= 'E' ? 'timed' : 'routine';
const asset = (id,ext) => new URL('media/'+id+'.'+ext, import.meta.url).href;
const formatTime = new Intl.NumberFormat('en-US',{maximumFractionDigits:3});
const shortTime = (value) => formatTime.format(value);
const speed = 2;
const filters = {mode:'',platform:''};
let samples, scenarios;
let selected;
let available = [];
let seek;
let head;
let pendingFrame;

function updatePlayhead() {
  if (!selected || !seek) return;
  const time=Math.min(selected.duration,player.currentTime);
  const percent=Math.min(99.9,Math.max(.1,time/selected.duration*100))+'%';
  head.setAttribute('x1',percent);
  head.setAttribute('x2',percent);
  seek.value=time;
  seek.setAttribute('aria-valuetext',second(time)+' of '+shortTime(selected.duration)+' s');
}

function renderTimeline(sample) {
  const {windows,duration,expert} = sample;
  const timing=windows.map(([start,end])=>shortTime(start)+'–'+shortTime(end)).join(', ');
  const windowLabel = modeOf(sample)==='routine'?'No time limit':'Valid '+timing+' s';
  const plot=svg('svg',{class:'home-timeline',width:'100%',height:60,role:'img',
    'aria-label':windowLabel+'. Expert mean completion time '+second(expert)+'. Total duration '+shortTime(duration)+' seconds.'});
  const pct = (value)=>value/duration*100+'%';
  const positionedText=(position,y,text,className,anchor='middle')=>svg('text',
    {x:position,y,class:className,'text-anchor':anchor},text);
  const expertLabel=positionedText(pct(expert),16,'Expert '+second(expert),'');
  const windowText=positionedText('50%',54,windowLabel,'timeline-label');
  const startText=positionedText(0,54,'0 s','timeline-label','start');
  const endText=positionedText('100%',54,shortTime(duration)+' s','timeline-label','end');
  head=line(.5,26,.5,37,'timeline-head');
  plot.append(svg('rect',{class:'timeline-track',y:29,width:'100%',height:6}),
    ...windows.map(([start,end])=>svg('rect',{class:'valid-window',x:pct(start),y:29,width:pct(end-start),height:6})),
    line(pct(expert),23,pct(expert),37,'timeline-expert'),expertLabel,head,startText,windowText,endText);

  seek=node('input','sample-seek');
  seek.type='range';
  seek.min=0;
  seek.max=duration;
  seek.step='any';
  seek.value=0;
  seek.setAttribute('aria-label','Seek sample recording');
  seek.addEventListener('input', () => {
    const position=Number(seek.value);
    player.currentTime=Number.isFinite(player.duration)?Math.min(position,player.duration):position;
    updatePlayhead();
  });
  timeline.replaceChildren(plot,seek);
  placeTimelineLabels(plot,sample);
  document.fonts.ready.then(()=>{if (selected===sample) placeTimelineLabels(plot,sample);});
}

function placeTimelineLabels(plot,sample) {
  const width=plot.clientWidth;
  const [expertLabel,startLabel,windowLabel,endLabel]=plot.querySelectorAll('text');
  const duration=sample.duration;
  const desired = sample.windows.length===1? sample.windows[0].reduce((a,b)=>a+b)/2/duration*width : width/2;
  const expertHalf=expertLabel.getComputedTextLength()/2;
  const windowHalf=windowLabel.getComputedTextLength()/2;
  const leftEdge=startLabel.getComputedTextLength()+windowHalf+8;
  const rightEdge=width-endLabel.getComputedTextLength()-windowHalf-8;
  const hasRoom=leftEdge<=rightEdge;
  windowLabel.setAttribute('x',hasRoom?Math.max(leftEdge,Math.min(rightEdge,desired)):width/2);
  windowLabel.setAttribute('y',hasRoom?54:74);
  plot.setAttribute('height',hasRoom?'60':'80');
  expertLabel.setAttribute('x',Math.max(expertHalf,Math.min(width-expertHalf,sample.expert/duration*width)));
}

function setSelection(sample,play=false) {
  if (selected===sample) {
    if (play && !reducedMotion.matches) player.play().catch(()=>{});
    return;
  }
  player.pause();
  selected=sample;
  feature.hidden=!sample;
  if (!sample) {
    player.removeAttribute('src');
    player.load();
    return;
  }
  byId('sample-instruction').textContent=sample.instruction;
  byId('sample-scenario').textContent=scenarios.get(sample.scenario).name;
  byId('sample-platform').textContent=sample.platform;
  byId('sample-language').textContent=sample.language;
  byId('sample-expert').textContent=second(sample.expert);
  player.setAttribute('aria-label',sample.instruction);
  player.poster=asset(sample.id,'jpg');
  player.src=asset(sample.id,'mp4');
  player.playbackRate=speed;
  renderTimeline(sample);
  for (const tile of gallery.querySelectorAll('.sample-tile')) {
    tile.setAttribute('aria-pressed',String(tile.dataset.sample===sample.id));
  }
  if (play && !reducedMotion.matches) player.play().catch(()=>{});
}

function tile(sample) {
  const button=node('button','sample-tile');
  button.type='button';
  button.dataset.sample=sample.id;
  button.setAttribute('aria-label',sample.instruction);
  button.setAttribute('aria-pressed',String(selected===sample));
  const image=node('img');
  image.loading='lazy';
  image.src=asset(sample.id,'jpg');
  image.alt='';
  const instruction=node('span','sample-tile-instruction',sample.instruction);
  const metadata=node('span','sample-tile-meta',sample.platform+' · '+scenarios.get(sample.scenario).name);
  button.append(image,instruction,metadata);
  button.addEventListener('click',()=>{
    setSelection(sample,true);
    feature.scrollIntoView({block:'start'});
    player.focus({preventScroll:true});
  });
  return button;
}

function render() {
  available=samples.filter(sample=>(!filters.mode||modeOf(sample)===filters.mode) &&
    (!filters.platform||sample.platform===filters.platform));
  setSelection(available.includes(selected)?selected:available[0]);
  byId('sample-count').textContent=available.length+(available.length===1?' sample':' samples');
  gallery.replaceChildren(...(available.length?available.map(tile):[node('p','empty','No samples match these filters.')]));
}

function setUpFilter(group,key,options) {
  const controls=new Map();
  for(const [value,label] of options) {
    const control=node('button','text-control',label);
    control.type='button';
    control.setAttribute('aria-pressed',String(filters[key]===value));
    control.addEventListener('click',()=>{
      filters[key]=value;
      for(const [option,button] of controls) button.setAttribute('aria-pressed',String(option===value));
      render();
    });
    controls.set(value,control);
    group.append(control);
  }
}

player.addEventListener('loadedmetadata',()=>{player.playbackRate=speed;updatePlayhead();});
player.addEventListener('seeking',updatePlayhead);
player.addEventListener('timeupdate',updatePlayhead);
if ('requestVideoFrameCallback' in player) {
  const tick=()=>{updatePlayhead();pendingFrame=player.requestVideoFrameCallback(tick);};
  player.addEventListener('play',()=>{pendingFrame=player.requestVideoFrameCallback(tick);});
  player.addEventListener('pause',()=>player.cancelVideoFrameCallback(pendingFrame));
}
new ResizeObserver(()=>{
  if(selected && timeline.firstElementChild) placeTimelineLabels(timeline.firstElementChild,selected);
}).observe(feature);

try {
  const [clips,benchmark] = await Promise.all([data('samples'),data('benchmark')]);
  samples=clips;
  scenarios=new Map(benchmark.scenarios.map(scenario=>[scenario.id,scenario]));
  setUpFilter(byId('sample-modes'),'mode',[['','All'],['routine','Routine'],['timed','Time-sensitive']]);
  const platforms=Array.from(new Set(samples.map(sample=>sample.platform))).sort();
  setUpFilter(byId('sample-platforms'),'platform',[['','All platforms'],...platforms.map(platform=>[platform,platform])]);
  render();
} catch(error) {
  console.error(error);
  errorMessage(gallery,'The sample gallery could not be loaded.');
}
