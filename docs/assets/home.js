import {byId} from './site.js';

const replay = byId('replay');
const image = byId('intro-image');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const duration = 8200;
let timeout;

function finishAfterPlayback() {
  clearTimeout(timeout);
  if (motion.matches) {
    replay.hidden = false;
    return;
  }
  timeout = setTimeout(() => {
    replay.hidden = false;
  }, duration);
}

image.addEventListener('load', finishAfterPlayback);
if (image.complete) finishAfterPlayback();
motion.addEventListener('change', finishAfterPlayback);

replay.addEventListener('click', () => {
  // Bypass the reduced-motion poster only when a visitor explicitly starts playback.
  const source = byId('intro-media').querySelector('source');
  source.media = 'not all';
  if (document.activeElement === replay) image.focus({preventScroll: true});
  replay.hidden = true;
  clearTimeout(timeout);
  image.src = 'assets/media/intro.webp?replay=' + Date.now();
  timeout = setTimeout(() => { replay.hidden = false; }, duration);
});
