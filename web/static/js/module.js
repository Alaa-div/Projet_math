/* CryptoLab: generic controller for the nine mathematics modules.
 * Reads the module description from the page, sends the values to /api/modules/<slug> and renders the report.
 */
(function () {
  'use strict';
  const { $, api, toast, withBusy, showError, clearError } = window.CryptoLab;
  const config = JSON.parse($('#module-config').textContent);
  const form = $('#module-form');
  const results = $('#results');
  const errorBox = $('#error');
  const select = $('#example-select');
  const runButton = $('#run-btn');
  const inputs = Object.fromEntries(config.fields.map((f) => [f.name, $('#f-' + f.name)]));

  function readValues() {
    return Object.fromEntries(Object.entries(inputs).map(([name, input]) => [name, input.value.trim()]));
  }

  function markMissing() {
    let missing = false;
    config.fields.forEach((field) => {
      const empty = !field.optional && inputs[field.name].value.trim() === '';
      inputs[field.name].classList.toggle('is-invalid', empty);
      missing = missing || empty;
    });
    return missing;
  }

  async function run() {
    clearError(errorBox);
    if (markMissing()) {
      showError(errorBox, 'Please fill in the highlighted fields.');
      return;
    }
    await withBusy(runButton, errorBox, async () => {
      const data = await api(`/api/modules/${config.slug}`, readValues());
      results.replaceChildren(window.CryptoReport.render(data.report));
      results.hidden = false;
      if (results.scrollIntoView) results.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    if (!errorBox.hidden) results.hidden = true;
  }

  function reset() {
    Object.values(inputs).forEach((input) => { input.value = ''; input.classList.remove('is-invalid'); });
    results.replaceChildren();
    results.hidden = true;
    clearError(errorBox);
    if (select) select.value = '';
  }

  form.addEventListener('submit', (event) => { event.preventDefault(); run(); });
  $('#reset-btn').addEventListener('click', reset);
  Object.values(inputs).forEach((input) => input.addEventListener('input', () => input.classList.remove('is-invalid')));

  if (select) {
    select.addEventListener('change', () => {
      if (select.value === '') return;
      const example = config.examples[Number(select.value)];
      config.fields.forEach((field) => { inputs[field.name].value = example.values[field.name] || ''; });
      toast(`Example loaded: ${example.label}`);
      run();
    });
  }
})();
