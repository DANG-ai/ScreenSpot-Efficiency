const svgNamespace = 'http://www.w3.org/2000/svg';

export function svg(tag, attrs, text) {
  const element = document.createElementNS(svgNamespace, tag);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  if (text !== undefined) element.textContent = text;
  return element;
}

export function line(x1, y1, x2, y2, className) {
  return svg('line', {x1, y1, x2, y2, class: className});
}
