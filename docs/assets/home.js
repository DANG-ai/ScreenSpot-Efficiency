import {byId} from './site.js';

const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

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

setUpFilm();
