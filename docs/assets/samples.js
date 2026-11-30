import {byId, data, errorMessage, node, second, selectOptions} from './site.js';

const gallery = byId('sample-gallery');
const query = byId('sample-search');
const mode = byId('sample-mode');
const platform = byId('sample-platform');
const asset = (id, extension) => new URL('media/' + id + '.' + extension, import.meta.url).href;

function metric(label, value) {
  const item = node('div');
  item.append(node('dt', '', label), node('dd', '', value));
  return item;
}

function card(sample, scenario) {
  const timed = sample.scenario[0] >= 'E';
  const tag = timed ? 'Time-sensitive' : 'Routine';
  const article = node('article', 'sample');
  const screen = node('div', 'sample-screen');
  const poster = node('img');
  poster.loading = 'lazy';
  poster.src = asset(sample.id, 'jpg');
  poster.alt = 'Screen recording still for ' + sample.title;
  const play = node('button', '', '▶');
  play.type = 'button';
  play.setAttribute('aria-label', 'Play ' + sample.title);
  screen.append(poster, play);

  const heading = node('header', 'sample-title');
  const body = node('div', 'sample-body');
  const tags = node('div', 'sample-tags');
  tags.append(node('span', timed ? 'timed' : 'routine', tag),
    node('span', '', sample.platform), node('span', '', scenario.name));
  const stats = node('dl', 'sample-metrics');
  stats.append(metric('Expert mean', second(sample.expert)), metric('Geometry', sample.geometry),
    metric('Clip duration', second(sample.duration)));
  heading.append(tags, node('h2', '', sample.title));
  body.append(node('p', 'sample-instruction', sample.instruction), stats);

  const timing = node('div', 'sample-timing');
  const label = node('p', '', sample.windows.length > 1 ? 'Valid intervals' : 'Valid interval');
  const track = node('div', 'sample-timeline');
  track.setAttribute('aria-hidden', 'true');
  const timeButtons = node('div', 'sample-window-buttons');
  const playhead = node('span', 'playhead');
  playhead.hidden = true;
  let player;

  function loadPlayer() {
    if (player) return player;
    player = node('video');
    player.controls = true;
    player.playsInline = true;
    player.preload = 'metadata';
    player.poster = poster.src;
    player.src = asset(sample.id, 'mp4');
    player.setAttribute('aria-label', sample.title + ' recording');
    player.addEventListener('play', () => {
      gallery.querySelectorAll('video').forEach((other) => {
        if (other !== player) other.pause();
      });
    });
    player.addEventListener('timeupdate', () => {
      playhead.hidden = false;
      playhead.style.left = Math.min(100, player.currentTime / sample.duration * 100) + '%';
    });
    screen.replaceChildren(player);
    return player;
  }

  play.addEventListener('click', () => {
    const video = loadPlayer();
    video.focus();
    video.play().catch(() => {});
  });

  sample.windows.forEach(([start, end]) => {
    const segment = node('span');
    segment.style.left = start / sample.duration * 100 + '%';
    segment.style.width = Math.min(sample.duration - start, end - start) / sample.duration * 100 + '%';
    track.append(segment);
    const windowButton = node('button', '', start.toFixed(2) + '–' + end.toFixed(2) + ' s');
    windowButton.type = 'button';
    windowButton.setAttribute('aria-label', 'Seek ' + sample.title + ' to ' + second(start));
    windowButton.addEventListener('click', () => {
      const video = loadPlayer();
      const seek = () => { video.currentTime = Math.min(start, video.duration); };
      if (video.readyState >= HTMLMediaElement.HAVE_FUTURE_DATA) seek();
      else video.addEventListener('canplay', seek, {once: true});
    });
    timeButtons.append(windowButton);
  });
  track.append(playhead);
  timing.append(label, track, timeButtons);
  body.append(timing);
  article.append(heading, screen, body);
  return article;
}

try {
  const [samples, benchmark] = await Promise.all([data('samples'), data('benchmark')]);
  const scenarios = new Map(benchmark.scenarios.map((scenario) => [scenario.id, scenario]));
  selectOptions(platform, [...new Set(samples.map((sample) => sample.platform))].sort());

  function render() {
    const search = query.value.trim().toLowerCase();
    const matches = samples.filter((sample) =>
      (!platform.value || sample.platform === platform.value) &&
      (!mode.value || mode.value === (sample.scenario[0] >= 'E' ? 'timed' : 'routine')) &&
      [sample.id, sample.title, sample.instruction, sample.platform, sample.language,
        scenarios.get(sample.scenario).name].join(' ').toLowerCase().includes(search)
    );
    byId('sample-count').textContent = matches.length + (matches.length === 1 ? ' sample' : ' samples');
    gallery.querySelectorAll('video').forEach((video) => video.pause());
    gallery.replaceChildren(...(matches.length
      ? matches.map((sample) => card(sample, scenarios.get(sample.scenario)))
      : [node('p', 'empty', 'No samples match these filters.')]));
  }

  query.addEventListener('input', render);
  [mode, platform].forEach((control) => control.addEventListener('change', render));
  render();
} catch (error) {
  console.error(error);
  errorMessage(gallery, 'The sample gallery could not be loaded.');
}
