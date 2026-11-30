import {byId} from './site.js';

const button = byId('intro-toggle');
const poster = byId('intro-media').querySelector('source');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
let playing = !reducedMotion.matches;

function showMotion() {
  poster.media = playing ? 'not all' : 'all';
  button.textContent = playing ? 'Pause' : 'Play';
  button.setAttribute('aria-label', button.textContent + ' animation');
}

button.addEventListener('click', () => {
  playing = !playing;
  showMotion();
});
reducedMotion.addEventListener('change', (event) => {
  playing = !event.matches;
  showMotion();
});
showMotion();
button.hidden = false;
