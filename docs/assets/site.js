export const byId = (id) => document.getElementById(id);
export const integer = new Intl.NumberFormat('en-US');
export const second = (value) => Number(value).toFixed(2) + ' s';

export async function data(name) {
  const response = await fetch(new URL('../data/' + name + '.json', import.meta.url));
  if (!response.ok) throw new Error('Could not load ' + name);
  return response.json();
}

export function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

export function selectOptions(control, options, allLabel) {
  if (allLabel) control.add(new Option(allLabel, ''));
  options.forEach((value) => control.add(new Option(value, value)));
}

export function errorMessage(parent, description) {
  const error = node('p', 'error', description);
  error.setAttribute('role', 'alert');
  parent.append(error);
}
