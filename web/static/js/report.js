/* CryptoLab: renders a Report (answer, steps, tables, grids, checks, warnings) returned by the API.
 * Every value shown was computed by the Python code; this file only lays it out.
 */
(function () {
  'use strict';
  const { h, icon } = window.CryptoLab;

  function button(label, onClick) {
    const el = h('button', { type: 'button', class: 'btn btn--sm', text: label });
    el.addEventListener('click', onClick);
    return el;
  }

  /** "Step through" controls: reveal the rows of a table one at a time, go back, or restart. */
  function stepperControls(rows) {
    const total = rows.length;
    let visible = total;
    const count = h('span', { class: 'count' });
    const prev = button('Previous', () => { visible = Math.max(1, visible - 1); update(); });
    const next = button('Next', () => { visible = Math.min(total, visible + 1); update(); });
    const start = button('Step through', () => { visible = 1; update(); });
    const all = button('Show all', () => { visible = total; update(); });
    function update() {
      rows.forEach((row, i) => { row.hidden = i >= visible; });
      const stepping = visible < total;
      prev.disabled = visible <= 1;
      next.disabled = visible >= total;
      count.textContent = stepping ? `Showing ${visible} of ${total}` : `All ${total} shown`;
    }
    update();
    return h('div', { class: 'stepper' }, start, prev, next, all, count);
  }

  function renderTable(table) {
    const marked = new Set(table.highlight.map(([r, c]) => `${Number(r)},${Number(c)}`));
    const body = h('tbody', {}, ...table.rows.map((row, i) => h('tr', {},
      ...row.map((cell, j) => h('td', { class: marked.has(`${i},${j}`) ? 'is-hl' : null, text: cell })))));
    const wrap = h('div', { class: 'table-wrap' }, h('table', { class: 'table' },
      h('thead', {}, h('tr', {}, ...table.columns.map((c) => h('th', { text: c })))), body));
    const parts = [];
    if (table.stepper && table.rows.length > 1) parts.push(stepperControls(Array.from(body.children)));
    parts.push(wrap);
    if (table.caption) parts.push(h('p', { class: 'tablebox__caption', text: table.caption }));
    if (table.collapsed) {
      return h('details', { class: 'tablebox' }, h('summary', { text: `${table.title} (show the table)` }), ...parts);
    }
    return h('div', { class: 'tablebox' }, h('p', { class: 'tablebox__title', text: table.title }), ...parts);
  }

  function renderGrid(grid) {
    const chips = grid.items.map((item) => h('span', { class: item.mark ? 'chip chip--mark' : 'chip' },
      h('span', { text: item.label }), item.note ? h('small', { text: item.note }) : null));
    return h('div', { class: 'tablebox' },
      h('p', { class: 'tablebox__title', text: grid.title }),
      h('div', { class: 'chips' }, ...chips),
      h('div', { class: 'chips__legend' },
        h('span', {}, h('span', { class: 'chip chip--mark', text: '■' }), ' ' + grid.legend_marked),
        h('span', {}, h('span', { class: 'chip', text: '■' }), ' ' + grid.legend_other)));
  }

  function renderStep(step) {
    const li = h('li', { class: 'step', 'data-visibility': step.visibility || null, 'data-owner': step.owner || null },
      h('h3', { text: step.title }));
    if (step.formula) li.append(h('div', { class: 'step__formula', text: step.formula }));
    if (step.result) li.append(h('p', { class: 'step__result', text: step.result }));
    if (step.explanation) li.append(h('p', { class: 'step__text', text: step.explanation }));
    if (step.table) li.append(renderTable(step.table));
    if (step.grid) li.append(renderGrid(step.grid));
    return li;
  }

  /** Build the DOM for a complete report. */
  function render(report) {
    const root = h('div', { class: 'report' });
    root.append(h('section', { class: 'report__answer' },
      h('h2', { text: report.title }),
      h('dl', { class: 'answer-list' }, ...report.answer.flatMap(([label, value]) => [
        h('dt', { text: label }), h('dd', { text: value })]))));
    if (report.warnings.length) {
      root.append(h('div', { class: 'report__warnings' }, ...report.warnings.map((text) =>
        h('div', { class: 'alert alert--warning', role: 'note' }, icon('alert'), h('span', { text })))));
    }
    if (report.steps.length) {
      root.append(h('h3', { class: 'report__title', text: 'Step by step' }),
        h('ol', { class: 'steps' }, ...report.steps.map(renderStep)));
    }
    if (report.checks.length) {
      root.append(h('h3', { class: 'report__title', text: 'Verification' }),
        h('ul', { class: 'checks' }, ...report.checks.map((check) =>
          h('li', { class: check.holds ? 'is-ok' : 'is-bad' }, icon(check.holds ? 'check' : 'x'),
            h('span', { text: check.statement })))));
    }
    return root;
  }

  window.CryptoReport = { render };
})();
