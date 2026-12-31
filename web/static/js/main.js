/* CryptoLab: shared helpers (loaded on every page).
 * The browser performs no mathematics: it sends values to the Flask API and displays the reports it returns.
 */
(function () {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  /** Create an element. Text is inserted as text (never as HTML), so no input can inject markup. */
  function h(tag, attrs = {}, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs)) {
      if (value === null || value === undefined || value === false) continue;
      if (key === 'class') el.className = value;
      else if (key === 'text') el.textContent = value;
      else el.setAttribute(key, value === true ? '' : value);
    }
    for (const child of children.flat()) {
      if (child === null || child === undefined || child === false) continue;
      el.append(child.nodeType ? child : document.createTextNode(String(child)));
    }
    return el;
  }

  /** A small SVG icon from the page sprite (static markup only). */
  function icon(name) {
    const span = document.createElement('span');
    span.innerHTML = `<svg class="icon"><use href="#i-${name}"/></svg>`;
    return span.firstChild;
  }

  /** POST JSON to the API. Resolves with the parsed response; throws an Error with a readable message otherwise. */
  async function api(path, payload = {}) {
    let response;
    try {
      response = await fetch(path, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
    } catch (networkError) {
      throw new Error('Cannot reach the CryptoLab server. Is Flask still running?');
    }
    let data;
    try {
      data = await response.json();
    } catch (parseError) {
      throw new Error('The server sent an unexpected response.');
    }
    if (!response.ok || !data.ok) throw new Error(data.error || 'The request failed.');
    return data;
  }

  function toast(message, type = 'success') {
    const container = $('#toasts');
    if (!container) return;
    const el = h('div', { class: `toast toast--${type}`, role: type === 'error' ? 'alert' : 'status' },
      icon(type === 'error' ? 'alert' : 'check'), h('span', { text: message }));
    container.append(el);
    setTimeout(() => el.remove(), 2800);
  }

  function showError(box, message) {
    if (!box) return;
    box.replaceChildren(icon('alert'), h('span', { text: message }));
    box.hidden = false;
  }

  function clearError(box) {
    if (!box) return;
    box.replaceChildren();
    box.hidden = true;
  }

  function setBusy(button, busy) {
    if (!button) return;
    button.disabled = busy;
    button.classList.toggle('is-loading', busy);
  }

  /** Run an async action with a loading state on `button`; errors are displayed in `errorBox`. */
  async function withBusy(button, errorBox, action) {
    if (button && button.disabled) return;
    setBusy(button, true);
    try {
      await action();
    } catch (error) {
      if (errorBox) showError(errorBox, error.message);
      else toast(error.message, 'error');
    } finally {
      setBusy(button, false);
    }
  }

  /** Mark empty required inputs; returns true if all are filled. */
  function requireFilled(inputs, errorBox) {
    let complete = true;
    inputs.forEach((input) => {
      const empty = input.value.trim() === '';
      input.classList.toggle('is-invalid', empty);
      if (empty) complete = false;
    });
    if (!complete) showError(errorBox, 'Please fill in the highlighted fields.');
    return complete;
  }

  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  // Responsive navigation
  const navToggle = $('#nav-toggle');
  const navLinks = $('#nav-links');
  if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
      const open = navLinks.classList.toggle('is-open');
      navToggle.setAttribute('aria-expanded', String(open));
    });
  }

  // Theme toggle (the initial theme is applied by an inline script in <head>)
  const themeToggle = $('#theme-toggle');
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('cryptolab-theme', next); } catch (storageError) { /* ignore */ }
    });
  }

  window.CryptoLab = { $, $$, h, icon, api, toast, showError, clearError, setBusy, withBusy, requireFilled, sleep };
})();
