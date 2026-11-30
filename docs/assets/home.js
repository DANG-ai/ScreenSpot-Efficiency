import {byId, data} from './site.js';
import {mountRuler} from './ruler.js?v=2';

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const speed = 2;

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
    const plot = video.closest('figure').querySelector('.home-timeline');
    const head = plot.querySelector('.timeline-head');
    const [,startLabel,windowLabel,endLabel] = plot.querySelectorAll('text');
    function positionWindowLabel() {
      const width = plot.clientWidth;
      const half = windowLabel.getComputedTextLength() / 2;
      const left = startLabel.getComputedTextLength() + half + 8;
      const right = width - endLabel.getComputedTextLength() - half - 8;
      const desired = Number(windowLabel.dataset.center) * width;
      const fits = left <= right;
      windowLabel.setAttribute('x', fits ? Math.max(left, Math.min(right, desired)) : width / 2);
      windowLabel.setAttribute('y', fits ? 54 : 74);
      plot.setAttribute('height', fits ? 60 : 80);
    }
    new ResizeObserver(positionWindowLabel).observe(plot);
    document.fonts.ready.then(positionWindowLabel);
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

async function setUpRuler() {
  const {results, human} = await data('leaderboard');
  mountRuler(byId('gap-chart'), results.filter((entry) => entry.gpu === 'H200'), human);
}

setUpFilm();
setUpExcerpts();
setUpRuler().catch(console.error);
