import {byId, data} from './site.js';

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const speed = 2;
const svgNamespace = 'http://www.w3.org/2000/svg';

function setUpFilm() {
  const video = byId('intro-media');
  const poster = byId('intro-poster');
  const toggle = byId('intro-toggle');

  function reflectPlayback() {
    toggle.dataset.playing = String(!video.paused);
    toggle.setAttribute('aria-label', (video.paused ? 'Play' : 'Pause') + ' benchmark film');
  }

  function play() {
    if (reducedMotion.matches && !video.currentSrc) {
      const source = matchMedia('(max-width: 767px)').matches ? video.firstElementChild : video.lastElementChild;
      video.src = source.src;
    } else if (video.networkState === HTMLMediaElement.NETWORK_NO_SOURCE) {
      video.load();
    }
    video.play().catch(reflectPlayback);
  }

  video.addEventListener('play', reflectPlayback);
  video.addEventListener('pause', reflectPlayback);
  video.addEventListener('playing', () => poster.classList.add('film-poster-covered'));
  video.addEventListener('error', () => {
    poster.classList.remove('film-poster-covered');
    reflectPlayback();
  });
  toggle.addEventListener('click', () => {
    if (video.paused) play();
    else video.pause();
  });
  video.closest('.film').addEventListener('pointerup', (event) => {
    if (event.pointerType === 'touch' && !toggle.contains(event.target)) toggle.focus();
  });
  function applyMotionPreference() {
    video.autoplay = !reducedMotion.matches;
    if (reducedMotion.matches) {
      video.pause();
      poster.classList.remove('film-poster-covered');
    } else {
      play();
    }
  }
  reducedMotion.addEventListener('change', applyMotionPreference);
  toggle.hidden = false;
  applyMotionPreference();
}

function setUpExcerpts() {
  for (const video of document.querySelectorAll('.sample-recording video')) {
    const head = video.closest('figure').querySelector('.timeline-head');
    let visible = false;
    let pendingFrame;
    function updateHead() {
      const ratio = video.duration > 0 ? video.currentTime / video.duration : 0;
      const position = Math.min(99.9, Math.max(.1, ratio * 100)) + '%';
      head.setAttribute('x1', position);
      head.setAttribute('x2', position);
    }
    function animateHead() {
      updateHead();
      pendingFrame = video.requestVideoFrameCallback(animateHead);
    }
    function updatePlayback() {
      if (visible && !video.poster) video.poster = video.dataset.poster;
      if (!visible || reducedMotion.matches) {
        video.pause();
        return;
      }
      if (!video.hasAttribute('src')) video.src = video.dataset.src;
      video.playbackRate = speed;
      video.play().catch(() => {});
    }
    if ('requestVideoFrameCallback' in video) {
      video.addEventListener('play', () => {
        pendingFrame = video.requestVideoFrameCallback(animateHead);
      });
      video.addEventListener('pause', () => video.cancelVideoFrameCallback(pendingFrame));
    } else {
      video.addEventListener('timeupdate', updateHead);
    }
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      updatePlayback();
    }).observe(video);
    reducedMotion.addEventListener('change', updatePlayback);
  }
}

function svg(tag, attrs, text) {
  const element = document.createElementNS(svgNamespace, tag);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
}

function line(x1, y1, x2, y2, className) {
  return svg('line', {x1, y1, x2, y2, class: className});
}

async function setUpRuler() {
  const {results, human} = await data('leaderboard');
  const models = results.filter((entry) => entry.gpu === 'H200').sort((a, b) => a.hgate - b.hgate);
  const leader = models.at(-1);
  const scores = [...models, {...human, model: 'Human experts'}];
  const chart = byId('gap-chart');
  const plot = byId('gap-plot');
  const targets = byId('gap-targets');
  const detail = byId('gap-detail');
  let focused;
  let hovered;
  let active;
  let coordinates = [];
  let markers = [];

  function showSelection() {
    if (active !== undefined) markers[active]?.classList.remove('ruler-selected');
    active = hovered ?? focused;
    detail.hidden = active === undefined;
    if (active === undefined || !markers[active]) return;
    markers[active].classList.add('ruler-selected');
    const score = scores[active];
    detail.textContent = score.mode
      ? [score.model, score.mode, score.hgate.toFixed(1)].join(' · ')
      : score.model + ' ' + score.hgate.toFixed(1);
    const half = detail.offsetWidth / 2;
    detail.style.left = Math.max(half, Math.min(chart.clientWidth - half, coordinates[active])) + 'px';
  }

  function setTabStop(index) {
    for (const [i, button] of buttons.entries()) button.tabIndex = i === index ? 0 : -1;
  }

  const buttons = scores.map((score, index) => {
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('aria-label', [score.model, score.mode, score.setting, score.hgate.toFixed(1)].filter(Boolean).join(', '));
    button.addEventListener('pointerenter', () => {
      hovered = index;
      showSelection();
    });
    button.addEventListener('pointerleave', () => {
      hovered = undefined;
      showSelection();
    });
    button.addEventListener('focus', () => {
      focused = index;
      setTabStop(index);
      showSelection();
    });
    button.addEventListener('blur', () => {
      focused = undefined;
      showSelection();
    });
    button.addEventListener('keydown', (event) => {
      const moves = {ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: scores.length - 1};
      if (!(event.key in moves)) return;
      event.preventDefault();
      hovered = undefined;
      buttons[Math.max(0, Math.min(scores.length - 1, moves[event.key]))].focus();
    });
    return button;
  });
  targets.append(...buttons);
  setTabStop(models.length - 1);

  function render() {
    const width = chart.clientWidth;
    const margin = 14;
    const x = (score) => margin + score / 100 * (width - 2 * margin);
    coordinates = scores.map((score) => x(score.hgate));

    const label = (score, className) => svg('text', {
      y: 13, 'text-anchor': 'middle', class: className,
    }, score.model + ' ' + score.hgate.toFixed(1));
    const modelLabel = label(leader, 'ruler-label');
    const humanLabel = label(scores.at(-1), 'ruler-label ruler-human');
    plot.replaceChildren(modelLabel, humanLabel);
    const modelHalf = modelLabel.getComputedTextLength() / 2;
    const humanHalf = humanLabel.getComputedTextLength() / 2;
    const modelX = x(leader.hgate);
    const humanX = x(human.hgate);
    const labelGap = 8;
    const twoRows = window.matchMedia('(max-width: 767px)').matches ||
      width < 2 * (modelHalf + humanHalf) + labelGap;
    const baseline = twoRows ? 94 : 72;
    const split = Math.max(2 * modelHalf + labelGap / 2,
      Math.min(width - 2 * humanHalf - labelGap / 2, (modelX + humanX) / 2));
    const modelEnd = twoRows ? width : split - labelGap / 2;
    const humanStart = twoRows ? 0 : split + labelGap / 2;
    modelLabel.setAttribute('x', Math.max(modelHalf, Math.min(modelX, modelEnd - modelHalf)));
    modelLabel.setAttribute('y', twoRows ? 36 : 13);
    humanLabel.setAttribute('x', Math.min(width - humanHalf, Math.max(humanX, humanStart + humanHalf)));

    const axis = [line(x(0), baseline + .5, x(100), baseline + .5, 'ruler-axis')];
    for (let value = 0; value <= 100; value += 10) {
      const position = x(value);
      axis.push(line(position, baseline, position, baseline + 6, 'ruler-axis'));
      if (value % 20 === 0) {
        axis.push(svg('text', {x: position, y: baseline + 25, 'text-anchor': 'middle', class: 'ruler-tick'}, value));
      }
    }

    markers = scores.map((score, i) => {
      const isHuman = i === models.length;
      const height = isHuman ? 52 : score === leader ? 36 : 28;
      const className = isHuman ? 'ruler-mark ruler-human' : score === leader ? 'ruler-mark ruler-best' : 'ruler-mark';
      return line(coordinates[i], baseline - height, coordinates[i], baseline, className);
    });

    plot.setAttribute('height', baseline + 27);
    plot.prepend(...axis, ...markers);

    // Split dense marks into vertically stacked hit areas. Keep the score geometry
    // exact, including ties, while giving each configuration its own pointer target.
    const hitGroups = new Map();
    coordinates.forEach((position, index) => {
      const bucket = Math.round(position / 5);
      if (!hitGroups.has(bucket)) hitGroups.set(bucket, []);
      hitGroups.get(bucket).push(index);
    });
    for (const [bucket, indices] of hitGroups) {
      const bottom = baseline;
      const height = indices[0] >= models.length - 1 ? (indices[0] === models.length ? 52 : 36) : 28;
      const slice = height / indices.length;
      indices.forEach((index, row) => {
        Object.assign(buttons[index].style, {
          left: (bucket * 5 - 2.5) + 'px',
          width: '5px',
          top: (bottom - height + row * slice) + 'px',
          height: slice + 'px',
        });
      });
    }
    detail.style.top = (baseline + 31) + 'px';
    showSelection();
  }
  render();
  document.fonts.ready.then(render);
  new ResizeObserver(render).observe(chart);
}

setUpFilm();
setUpExcerpts();
setUpRuler().catch(console.error);
