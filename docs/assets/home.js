import {byId} from './site.js';

const button = byId('intro-toggle');
const video = byId('intro-media');
const poster = byId('intro-poster');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

function updateButton() {
  const action = video.paused ? 'Play' : 'Pause';
  button.textContent = action;
  button.setAttribute('aria-label', action + ' sample mosaic');
}

function play() {
  if (!video.getAttribute('src')) video.src = video.dataset.src;
  video.play().catch(updateButton);
}

video.addEventListener('play', updateButton);
video.addEventListener('pause', updateButton);
video.addEventListener('playing', () => { poster.hidden = !video.paused; });
video.addEventListener('error', () => {
  poster.hidden = false;
  updateButton();
});

button.addEventListener('click', () => {
  if (video.paused) play();
  else video.pause();
});

reducedMotion.addEventListener('change', (event) => {
  if (event.matches) {
    video.pause();
    poster.hidden = false;
  } else {
    play();
  }
});

button.hidden = false;
if (!reducedMotion.matches) play();
