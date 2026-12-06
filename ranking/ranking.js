(() => {
  const overview = document.querySelector('#ranking-list');
  const detail = document.querySelector('#ranking-detail');
  const content = document.querySelector('#ranking-detail-content');
  const back = detail.querySelector('.ranking-back');
  const tbody = document.querySelector('#ranking-rows');
  const entries = Array.from(tbody.rows);
  const localOnly = document.querySelector('#ranking-local');
  const lab = document.querySelector('#ranking-lab');
  const sort = document.querySelector('#ranking-sort');
  const filterCount = document.querySelector('#ranking-count');
  const empty = document.querySelector('#ranking-empty');
  const templates = new Map(Array.from(document.querySelectorAll('template[data-model-detail]'),
    template => [template.dataset.modelDetail, template]));
  let activeModel;
  let openedFromRanking;
  let clickedCard;

  function reorder(rows, column, descending) {
    const direction = descending ? -1 : 1;
    return rows.slice().sort((a, b) => {
      const first = a.cells[column].dataset.value;
      const second = b.cells[column].dataset.value;
      if (first === '' || second === '') return Number(first === '') - Number(second === '');
      const numeric = Number.isFinite(Number(first)) && Number.isFinite(Number(second));
      const order = numeric ? Number(first) - Number(second) : first.localeCompare(second, 'en');
      return direction * order;
    });
  }

  function updateRanking() {
    const columns = ['place', 'model', 'lab', 'mini', 'full', 'move'];
    const column = columns.indexOf(sort.value);
    const rows = reorder(entries, column, sort.value === 'mini' || sort.value === 'full');
    let shown = 0;
    for (const row of rows) {
      row.hidden = lab.value !== 'all' && row.dataset.lab !== lab.value;
      if (!row.hidden) shown++;
      tbody.append(row);
    }
    filterCount.textContent = `${shown} of ${entries.length} configurations`;
    empty.hidden = shown !== 0;
  }

  function modelFrom(hash) {
    return new URLSearchParams(hash.slice(1)).get('model');
  }

  function showView(focusHeading) {
    const template = templates.get(modelFrom(location.hash));
    if (template) {
      activeModel = template.dataset.modelDetail;
      openedFromRanking = history.state?.fromRanking;
      overview.hidden = true;
      content.replaceChildren(document.importNode(template.content, true));
      detail.hidden = false;
      window.scrollTo({ top: 0, behavior: 'instant' });
      if (focusHeading) content.querySelector('h1').focus({ preventScroll: true });
    } else if (activeModel) {
      const card = openedFromRanking === 'card' && overview.querySelector(`[data-local-card="${activeModel}"] a`);
      const row = openedFromRanking && entries.find(row => row.dataset.rankingId === activeModel && !row.hidden);
      detail.hidden = true;
      content.replaceChildren();
      overview.hidden = false;
      if (card) card.focus();
      else (row?.querySelector('a') || document.querySelector('#ranking-title')).focus({ preventScroll: true });
      activeModel = null;
    }
  }

  tbody.addEventListener('click', event => {
    const row = event.target.closest('tr[data-ranking-id]');
    if (!row || event.target.closest('a') || window.getSelection().toString()) return;
    row.querySelector('a').click();
  });

  overview.addEventListener('click', event => {
    const cardLink = event.target.closest('[data-local-card] a');
    if (cardLink && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
      clickedCard = modelFrom(cardLink.hash);
    }
  });
  window.addEventListener('hashchange', event => {
    const model = modelFrom(location.hash);
    if (model && !modelFrom(new URL(event.oldURL).hash) && !history.state?.fromRanking) {
      history.replaceState({ fromRanking: clickedCard === model ? 'card' : true }, '');
    }
    clickedCard = null;
    showView(true);
  });
  back.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (history.state?.fromRanking) history.back();
    else location.replace(back.hash);
  });

  function selectAttempt(task, button) {
    const panel = document.getElementById(button.getAttribute('aria-controls'));
    const open = button.getAttribute('aria-expanded') === 'false';
    const attempt = button.dataset.attempt;
    for (const control of task.querySelectorAll('button[aria-controls]')) {
      control.setAttribute('aria-expanded', String(open && control === button));
    }
    for (const card of panel.querySelectorAll('[data-attempt-card]')) {
      card.hidden = Boolean(attempt && card.dataset.attemptCard !== attempt);
    }
    panel.hidden = !open;
  }

  content.addEventListener('click', event => {
    const taskLine = event.target.closest('.ranking-task-line');
    if (taskLine) {
      const disclosure = event.target.closest('button') || taskLine.querySelector('.ranking-task-toggle');
      if (!disclosure.disabled) selectAttempt(taskLine.closest('.ranking-task'), disclosure);
    }
    const sortButton = event.target.closest('[data-sort-column]');
    if (sortButton) {
      const head = sortButton.closest('th');
      const table = head.closest('table');
      const descending = head.getAttribute('aria-sort') === 'ascending';
      table.querySelector('[aria-sort]')?.removeAttribute('aria-sort');
      head.setAttribute('aria-sort', descending ? 'descending' : 'ascending');
      table.tBodies[0].append(...reorder(Array.from(table.tBodies[0].rows),
        Number(sortButton.dataset.sortColumn), descending));
    }
  });

  lab.addEventListener('change', () => {
    localOnly.checked = lab.value === 'local';
    updateRanking();
  });
  localOnly.addEventListener('change', () => {
    lab.value = localOnly.checked ? 'local' : 'all';
    updateRanking();
  });
  sort.addEventListener('change', updateRanking);
  updateRanking();
  document.querySelector('.ranking-controls').hidden = false;
  showView(false);
})();
