/* CryptoLab: RSA laboratory. Every number shown is computed by the Python implementation;
 * integers travel as strings so that JavaScript never loses precision.
 */
(function () {
  'use strict';
  const { $, $$, api, toast, withBusy, showError, clearError, requireFilled } = window.CryptoLab;

  const field = (id) => $('#' + id);
  const p = field('rsa-p'), q = field('rsa-q'), e = field('rsa-e');
  const encM = field('enc-m'), encE = field('enc-e'), encN = field('enc-n');
  const decC = field('dec-c'), decD = field('dec-d'), decN = field('dec-n');
  const keysError = field('keys-error'), encError = field('enc-error'), decError = field('dec-error');
  const keysResult = field('keys-result'), keysReport = field('keys-report'), opResult = field('op-result');
  const flowItems = $$('#rsa-flow li');
  const EXAMPLE = { p: '61', q: '53', e: '17', message: '65' };

  const post = (slug, values) => api(`/api/modules/${slug}`, values).then((data) => data.report);

  function markFlow(from, to) {
    flowItems.forEach((li) => {
      const step = Number(li.dataset.step);
      if (step >= from && step <= to) li.classList.add('is-done');
    });
  }

  function showOperation(report) {
    opResult.replaceChildren(window.CryptoReport.render(report));
    opResult.hidden = false;
    if (opResult.scrollIntoView) opResult.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function fillKeys(data) {
    const set = (id, value) => { field(id).textContent = value; };
    set('key-p', data.p); set('key-q', data.q); set('key-n', data.n); set('key-phi', data.phi);
    set('key-e', data.e); set('key-d', data.d);
    set('key-public', `(${data.public_key.e}, ${data.public_key.n})`);
    set('key-private', `(${data.private_key.d}, ${data.private_key.n})`);
    // Pre-fill the encryption and decryption forms with the new key pair.
    encE.value = data.public_key.e; encN.value = data.public_key.n;
    decD.value = data.private_key.d; decN.value = data.private_key.n;
  }

  async function generate(button) {
    clearError(keysError);
    if (!requireFilled([p, q], keysError)) return;
    await withBusy(button, keysError, async () => {
      const report = await post('rsa-keys', { p: p.value, q: q.value, e: e.value });
      fillKeys(report.data);
      if (!e.value.trim()) e.value = report.data.e;
      keysReport.replaceChildren(window.CryptoReport.render(report));
      keysResult.hidden = false;
      flowItems.forEach((li) => li.classList.remove('is-done'));
      markFlow(1, 6);
      toast('RSA keys generated');
    });
  }

  async function encrypt(button) {
    clearError(encError);
    if (!requireFilled([encM, encE, encN], encError)) return;
    await withBusy(button, encError, async () => {
      const report = await post('rsa-encrypt', { message: encM.value, e: encE.value, n: encN.value });
      decC.value = report.data.output;                 // ready to be decrypted
      showOperation(report);
      markFlow(7, 7);
      toast('Message encrypted');
    });
  }

  async function decrypt(button) {
    clearError(decError);
    if (!requireFilled([decC, decD, decN], decError)) return;
    await withBusy(button, decError, async () => {
      const report = await post('rsa-decrypt', { ciphertext: decC.value, d: decD.value, n: decN.value });
      showOperation(report);
      markFlow(8, 8);
      toast('Ciphertext decrypted');
    });
  }

  async function verify(button) {
    clearError(decError);
    if (!requireFilled([encM, encE, decD, encN], decError)) return;
    await withBusy(button, decError, async () => {
      const report = await post('rsa-roundtrip', { message: encM.value, e: encE.value, d: decD.value, n: encN.value });
      decC.value = report.data.ciphertext;
      showOperation(report);
      markFlow(7, 8);
      const ok = report.data.verified === true;
      toast(ok ? 'The original message was recovered' : 'The message was NOT recovered', ok ? 'success' : 'error');
    });
  }

  function reset() {
    [p, q, e, encM, encE, encN, decC, decD, decN].forEach((input) => { input.value = ''; input.classList.remove('is-invalid'); });
    [keysError, encError, decError].forEach(clearError);
    keysResult.hidden = true;
    keysReport.replaceChildren();
    opResult.hidden = true;
    opResult.replaceChildren();
    flowItems.forEach((li) => li.classList.remove('is-done'));
  }

  async function suggest(button) {
    clearError(keysError);
    await withBusy(button, keysError, async () => {
      const data = await api('/api/suggest');
      p.value = data.suggestions.rsa.p;
      q.value = data.suggestions.rsa.q;
      e.value = '';
      [p, q].forEach((input) => input.classList.remove('is-invalid'));
      toast('Two primes suggested: press "Generate keys"');
    });
  }

  async function loadExample() {
    reset();
    p.value = EXAMPLE.p; q.value = EXAMPLE.q; e.value = EXAMPLE.e;
    await generate($('#keys-btn'));
    if (keysResult.hidden) return;                     // generation failed: the error is already displayed
    encM.value = EXAMPLE.message;
    await encrypt($('#enc-btn'));
  }

  field('keys-form').addEventListener('submit', (event) => { event.preventDefault(); generate($('#keys-btn')); });
  field('enc-form').addEventListener('submit', (event) => { event.preventDefault(); encrypt($('#enc-btn')); });
  field('dec-form').addEventListener('submit', (event) => { event.preventDefault(); decrypt($('#dec-btn')); });
  field('verify-btn').addEventListener('click', (event) => verify(event.currentTarget));
  field('suggest-btn').addEventListener('click', (event) => suggest(event.currentTarget));
  field('example-btn').addEventListener('click', loadExample);
  field('reset-btn').addEventListener('click', reset);
  [p, q, e, encM, encE, encN, decC, decD, decN].forEach((input) =>
    input.addEventListener('input', () => input.classList.remove('is-invalid')));
})();
