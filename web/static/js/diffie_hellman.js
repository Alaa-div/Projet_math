/* CryptoLab: Diffie–Hellman laboratory. All values come from the Python implementation;
 * the browser only reveals them progressively. Only p, g, A and B are ever shown "on the channel".
 */
(function () {
  'use strict';
  const { $, $$, h, icon, api, toast, withBusy, showError, clearError, requireFilled, sleep } = window.CryptoLab;

  const field = (id) => $('#' + id);
  const p = field('dh-p'), g = field('dh-g'), a = field('dh-a'), b = field('dh-b');
  const errorBox = field('dh-error');
  const verdict = field('verdict');
  const report = field('dh-report');
  const animate = field('dh-animate');
  const stage = field('dh-stage');
  const EXAMPLE = { p: '23', g: '5', a: '6', b: '15' };
  const BLANK = '·';
  let runId = 0;                  // a newer action cancels an animation in progress

  const stepNodes = (step) => $$(`[data-step="${step}"]`, document);

  function clearStage() {
    $$('.is-visible, .is-animating', document).forEach((node) => node.classList.remove('is-visible', 'is-animating'));
    ['out-p', 'out-g', 'out-a', 'out-A', 'out-Sa', 'out-b', 'out-B', 'out-Sb', 'chan-A', 'chan-B']
      .forEach((id) => { field(id).textContent = BLANK; });
    field('eve-values').textContent = 'p, g, A, B';
    verdict.hidden = true;
    report.hidden = true;
    report.replaceChildren();
  }

  function fill(data) {
    const set = (id, value) => { field(id).textContent = value; };
    set('out-p', data.p); set('out-g', data.g);
    set('out-a', data.a); set('out-b', data.b);
    set('out-A', data.A); set('out-B', data.B);
    set('out-Sa', data.secret_alice); set('out-Sb', data.secret_bob);
    set('chan-A', data.A); set('chan-B', data.B);
    const open = data.public_channel;        // what travels on the public channel: never a or b
    set('eve-values', `p = ${open.p},  g = ${open.g},  A = ${open.A},  B = ${open.B}`);
    const match = data.match === true;
    verdict.className = `verdict ${match ? 'verdict--ok' : 'verdict--bad'}`;
    verdict.replaceChildren(icon(match ? 'shield' : 'alert'), h('div', {},
      match ? `Both secrets are identical: S = ${data.secret_alice}` : 'The shared secrets differ',
      h('small', { text: match
        ? 'Alice and Bob derived the same number independently. It was never transmitted.'
        : 'This should never happen: please report it.' })));
  }

  function reveal(step) {
    stepNodes(step).forEach((node) => {
      node.hidden = false;
      node.classList.add('is-visible');
      if (node.classList.contains('channel__line')) {
        node.classList.remove('is-animating');
        void node.offsetWidth;               // restart the CSS animation
        node.classList.add('is-animating');
      }
    });
  }

  async function run(button) {
    clearError(errorBox);
    if (!requireFilled([p, g, a, b], errorBox)) return;
    const mine = ++runId;
    await withBusy(button, errorBox, async () => {
      const data = await api('/api/modules/diffie-hellman', { p: p.value, g: g.value, a: a.value, b: b.value });
      if (mine !== runId) return;
      clearStage();
      fill(data.report.data);
      const fast = !animate.checked;
      for (let step = 1; step <= 9; step += 1) {
        if (mine !== runId) return;
        reveal(step);
        if (!fast && step < 9) await sleep(step === 6 ? 1300 : 650);
      }
      report.replaceChildren(window.CryptoReport.render(data.report));
      report.hidden = false;
      const ok = data.report.data.match === true;
      toast(ok ? 'Both parties derived the same shared secret' : 'The shared secrets differ', ok ? 'success' : 'error');
    });
  }

  async function suggest(button) {
    clearError(errorBox);
    await withBusy(button, errorBox, async () => {
      const data = await api('/api/suggest');
      const s = data.suggestions.diffie_hellman;
      p.value = s.p; g.value = s.g; a.value = s.a; b.value = s.b;
      [p, g, a, b].forEach((input) => input.classList.remove('is-invalid'));
      toast('Parameters suggested: p is prime and g is a primitive root');
    });
  }

  function reset() {
    runId += 1;
    [p, g, a, b].forEach((input) => { input.value = ''; input.classList.remove('is-invalid'); });
    clearError(errorBox);
    clearStage();
  }

  field('dh-form').addEventListener('submit', (event) => { event.preventDefault(); run(field('dh-btn')); });
  field('suggest-btn').addEventListener('click', (event) => suggest(event.currentTarget));
  field('example-btn').addEventListener('click', () => {
    p.value = EXAMPLE.p; g.value = EXAMPLE.g; a.value = EXAMPLE.a; b.value = EXAMPLE.b;
    run(field('dh-btn'));
  });
  field('reset-btn').addEventListener('click', reset);
  [p, g, a, b].forEach((input) => input.addEventListener('input', () => input.classList.remove('is-invalid')));
  clearStage();
})();
