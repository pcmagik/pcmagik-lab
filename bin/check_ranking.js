// Open a headless Chromium session at the local preview URL, then run:
// playwright-cli -s=ranking --raw run-code --filename=bin/check_ranking.js | jq -e '.status == "PASS"'
async page => {
  const origin = page.url().split('/').slice(0, 3).join('/');
  const base = origin + '/ranking/';
  const response = await page.request.get(origin + '/data/ranking-deepswe-mini.json');
  if (!response.ok()) throw new Error('Ranking feed HTTP ' + response.status());
  const feed = await response.json();
  const errors = [];
  const layoutIssues = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.setViewportSize({ width: 1536, height: 900 });
  await page.emulateMedia({ reducedMotion: 'reduce' });

  function assert(condition, message) {
    if (!condition) throw new Error(message);
  }

  const list = page.locator('#ranking-list');
  const detail = page.locator('#ranking-detail');
  const rows = page.locator('#ranking-rows tr');
  const ourResults = list.getByRole('region', { name: 'Our results' });
  const total = feed.official.length + feed.local.length;
  const preliminary = feed.local.filter(model => model.preliminary);

  await page.goto(base, { waitUntil: 'domcontentloaded' });
  await page.locator('.ranking-controls').waitFor();
  assert(await rows.count() === total, 'Missing configurations');
  assert(await ourResults.locator('[data-local-card]').count() === feed.local.length, 'Missing featured setups');
  assert(await list.getByText('Only our setups have per-task details. Commercial setups show the two published scores.').isVisible(),
    'Missing details availability note');
  const placements = await rows.evaluateAll(items => items.map(row => [
    Number(row.cells[0].dataset.value), Number(row.cells[3].dataset.value)
  ]));
  for (let i = 1; i < placements.length; i++) {
    const [place, score] = placements[i];
    const [previousPlace, previousScore] = placements[i - 1];
    assert(score <= previousScore && place === (score === previousScore ? previousPlace : i + 1), 'Incorrect place or tie');
  }

  for (const lab of ['OpenAI', 'Anthropic', 'Google', 'local', 'other']) {
    await page.selectOption('#ranking-lab', lab);
    const expected = lab === 'local' ? feed.local.length : feed.official.filter(row =>
      lab === 'other' ? !['OpenAI', 'Anthropic', 'Google'].includes(row.lab) : row.lab === lab).length;
    assert(await rows.filter({ visible: true }).count() === expected, 'Wrong filter: ' + lab);
  }
  await page.locator('#ranking-local').check();
  assert(await rows.filter({ visible: true }).count() === feed.local.length, 'Local-only count');
  await page.locator('#ranking-local').uncheck();
  await page.selectOption('#ranking-sort', 'full');
  const full = await rows.evaluateAll(items => items.map(row => row.cells[4].dataset.value));
  assert(full[0] !== '' && full.every((value, i) => !value || i === 0 || Number(value) <= Number(full[i - 1])), 'Full score sort');

  const placeHeader = list.getByRole('columnheader', { name: 'Official place change (113 tasks)', exact: true });
  assert(await placeHeader.count() === 1, 'Missing place comparison heading');
  await page.selectOption('#ranking-sort', 'move');
  const moves = await rows.evaluateAll(items => items.filter(row => row.dataset.lab !== 'local')
    .map(row => [row.cells[5].textContent, row.cells[5].querySelector('[title]')?.title]));
  const expectedMoves = feed.official.map(row => row.move).sort((a, b) => a - b);
  assert(moves.every(([label, tooltip], i) => {
    const move = expectedMoves[i];
    return tooltip && label === (move ? (move < 0 ? '▲ ' : '▼ ') + Math.abs(move) : '–');
  }), 'Wrong place comparison label, tooltip or sort order');

  for (const model of preliminary) {
    const row = rows.locator(`xpath=self::tr[@data-ranking-id="${model.id}"]`);
    const score = row.locator('td').nth(3);
    assert((await score.locator('.ranking-badge').innerText()).includes(`Preliminary, n=${model.attempts_per_task}`), 'Missing score badge');
    assert(await score.locator('.ranking-bar').evaluate(bar => Number(getComputedStyle(bar).opacity) < 1), 'Preliminary score bar is not dimmed');
    assert((await row.locator('td').first().innerText()).startsWith('('), 'Preliminary place without parentheses');
    await page.goto('about:blank');
    await page.goto(base + '#model=' + model.id);
    await detail.locator('h1').waitFor();
    assert(await detail.locator('h1').innerText() === model.model, 'Hash opened another model');
    assert((await detail.locator('.ranking-meta').innerText()).includes(model.agent), 'Hash opened another agent');
    assert((await detail.locator('.ranking-badge').innerText()).includes(`n=${model.attempts_per_task}`), 'Missing detail badge');
    assert(!await list.isVisible(), 'Ranking is visible in detail mode');
    assert(await detail.locator('[data-run]').count() === model.runs.length, 'Run table incomplete');
    const attempts = model.attempts_per_task;
    const frequency = attempts === 1 ? 'once' : `${attempts} times`;
    const examples = attempts === 1 ? 'Run 1' : 'Run 1, Run 2 …';
    const cadence = model.runs.length < feed.tasks.length * attempts ? 'is scheduled to run' : 'was run';
    assert(await detail.getByText(`Each task ${cadence} ${frequency} from scratch (${examples}).`, { exact: true }).isVisible(),
      'Missing run cadence');
    const missing = await detail.locator('.ranking-run-table td[data-value=""]').allTextContents();
    const missingCount = model.runs.reduce((count, run) => count + [
      'agent_seconds', 'steps', 'output_tokens', 'peak_context', 'f2p_passed', 'f2p_total',
      'overflow', 'verifier_timeout', 'compactions', 'exit_status'
    ].filter(key => run[key] === null).length, 0);
    assert(missing.length === missingCount && missing.every(value => value === '–'),
      'Missing measurements should use an en dash');
    assert(await detail.getByText('– = not measured yet', { exact: true }).count() === 1, 'Missing run table legend');
    await detail.locator('.ranking-back').click();
    await list.waitFor();
  }

  const officialRow = rows.locator('a[href^="#model=official-"]').first();
  await officialRow.locator('xpath=ancestor::tr/td[1]').click();
  await detail.locator('h1').waitFor();
  assert(await detail.getByText('The authors do not publish per-task results for this configuration.').isVisible(),
    'Official score caveat missing');
  assert(await detail.locator('[data-task], [data-run], [data-chart]').count() === 0, 'Official detail contains per-task data');
  assert(await detail.locator('.ranking-stat').count() === 2, 'Official detail must show the two published scores');

  const localModels = ['mini', 'pi'].map(id => {
    const model = feed.local.find(item => item.id === id);
    assert(model, 'Missing local model: ' + id);
    return model;
  });
  const pi = localModels[1];
  const piUrl = base + '#model=pi';
  await page.goto('about:blank');
  await page.goto(piUrl);
  const heading = detail.locator('h1');
  await heading.waitFor();
  assert(page.url() === piUrl && await heading.innerText() === pi.model, 'Direct pi deep link');
  assert((await detail.locator('.ranking-meta').innerText()).includes(pi.agent), 'Deep link opened another agent');
  const back = detail.getByRole('link', { name: 'Back to ranking' });
  await back.click();
  await list.waitFor();
  assert(page.url() === base + '#ranking-title', 'Back link from direct pi deep link');
  const visibleFocus = await page.locator('#ranking-title').evaluate(title => {
    const rect = title.getBoundingClientRect();
    return document.activeElement === title && rect.bottom > 0 && rect.top < innerHeight;
  });
  if (!visibleFocus) layoutIssues.push('Back link from direct pi deep link did not focus the visible ranking title');

  const number = new Intl.NumberFormat('en-US');
  const minutes = new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const easiest = feed.tasks.slice().sort((a, b) =>
    b.official_pass_rate - a.official_pass_rate || a.task.localeCompare(b.task, 'en'))[0];

  async function checkAttempts(model, context) {
    const windowSize = Number(model.hw.match(/(?:okno|context window) ([\d ,\u00a0\u202f]+\d|\d)/i)?.[1].replace(/\D/g, ''));
    const run = model.runs.find(item => [item.agent_seconds, item.steps, item.output_tokens, item.peak_context,
      item.exit_status].every(value => value != null && value !== ''));
    assert(windowSize > 0 && run, context + ': no run with complete metrics in feed');
    const task = detail.locator(`[data-task="${run.task}"]`);
    const panel = task.locator('.ranking-task-panel');
    const card = panel.locator(`[data-attempt-card="${run.k}"]`);
    const pill = task.locator(`button[data-attempt="${run.k}"]`);
    const runLabel = `Run ${run.k}`;
    assert((await pill.getAttribute('aria-label')).startsWith(runLabel + ', '), context + ': wrong accessible run label');
    assert(!await panel.isVisible(), context + ': attempt panel starts open');
    await pill.click();
    await card.waitFor();
    assert((await card.locator('h4').innerText()).startsWith(runLabel + ' · '), context + ': wrong run detail heading');
    assert(await pill.getAttribute('aria-expanded') === 'true', context + ': pill expansion state');
    assert(await panel.locator('[data-attempt-card]:visible').count() === 1, context + ': pill did not isolate the run');

    const metrics = await card.locator('.ranking-stat').evaluateAll(tiles =>
      Object.fromEntries(tiles.map(tile => [tile.querySelector('dt').textContent, tile.querySelector('dd').innerText])));
    const expected = {
      'Agent time': minutes.format(run.agent_seconds / 60) + ' min',
      'Steps': number.format(run.steps),
      'Output tokens': number.format(run.output_tokens),
      'Peak context': number.format(run.peak_context) + ' / ' + number.format(windowSize),
      'Exit status': run.exit_status
    };
    for (const [label, value] of Object.entries(expected)) {
      assert(metrics[label] === value, context + ': wrong ' + label + ' (' + metrics[label] + ')');
    }
    const bar = card.locator('.ranking-bar');
    assert(await bar.isVisible(), context + ': peak context bar is missing');
    const fill = await bar.locator('span').evaluate(span => parseFloat(span.style.width));
    assert(Math.abs(fill - Math.min(100, 100 * run.peak_context / windowSize)) < 0.0001,
      context + ': wrong peak context bar fill');
    await pill.click();
    assert(!await panel.isVisible(), context + ': pill did not collapse');

    const toggle = task.locator('.ranking-task-toggle');
    await toggle.press('Enter');
    await panel.waitFor();
    assert(await toggle.getAttribute('aria-expanded') === 'true', context + ': task toggle expansion state');
    assert(await panel.locator('[data-attempt-card]:visible').count() === model.runs.filter(item => item.task === run.task).length,
      context + ': keyboard toggle did not open every attempt');
  }

  async function checkRunSort(model, context) {
    const sortButton = detail.getByRole('button', { name: /^Agent time/ });
    const header = sortButton.locator('..');
    const allRuns = detail.locator('[data-run]');
    const order = () => allRuns.evaluateAll(items => items.map(row => row.dataset.run));
    const times = new Map(model.runs.map(run => [`${run.task}-k${run.k}`, run.agent_seconds]));
    let previous = await order();
    assert(previous.length === times.size && new Set(previous).size === times.size && previous.every(id => times.has(id)),
      context + ': all-runs table differs from feed');
    for (const direction of ['ascending', 'descending']) {
      if (direction === 'ascending') await sortButton.click();
      else await sortButton.press('Enter');
      const sorted = await order();
      const values = sorted.map(id => times.get(id));
      const expected = [...values].sort((a, b) => {
        if (a == null || b == null) return Number(a == null) - Number(b == null);
        return direction === 'ascending' ? a - b : b - a;
      });
      assert(await header.getAttribute('aria-sort') === direction, context + ': missing ' + direction + ' sort state');
      assert(values.every((value, i) => value === expected[i]), context + ': incorrect ' + direction + ' order');
      assert(sorted.some((id, i) => id !== previous[i]), context + ': ' + direction + ' sort did not move rows');
      previous = sorted;
    }
  }

  const widths = [];
  async function checkWidth(width, view) {
    const layout = await page.evaluate(() => ({
      viewport: innerWidth,
      page: document.documentElement.scrollWidth,
      runs: document.querySelector('.ranking-run-scroll')?.scrollWidth,
      runsContainer: document.querySelector('.ranking-run-scroll')?.clientWidth
    }));
    assert(layout.viewport === width && layout.page === width, view + ': horizontal page overflow at ' + width);
    if (view !== 'ranking' && width === 360) {
      assert(layout.runs > layout.runsContainer, 'Runs must scroll inside their container');
      const visibleHeadings = await detail.locator('.ranking-run-scroll').evaluate(scroller => {
        const right = scroller.getBoundingClientRect().left + scroller.clientLeft + scroller.clientWidth;
        return Array.from(scroller.querySelectorAll('th'))
          .filter(cell => cell.getBoundingClientRect().right <= right).map(cell => cell.textContent);
      });
      assert(visibleHeadings.slice(0, 4).join(', ') === 'Task, Run, Passed, Agent time',
        view + ': only these run columns fit at 360 px: ' + visibleHeadings.join(', '));
    }
    widths.push({ view, ...layout });
  }

  async function checkTaskGrid(model, context) {
    const legend = await detail.getByRole('list', { name: 'Run status legend' }).locator('li').allTextContents();
    assert(legend.join('|') === 'Passed all hidden tests passed|Failed a/b a of b hidden tests passed|' +
      'Window context window exceeded|Timeout checker timed out', context + ': incorrect status legend');
    const grid = await detail.locator('.ranking-tasks').evaluate(tasks => {
      const head = tasks.querySelector('.ranking-task-head');
      const rect = element => element.getBoundingClientRect();
      const columns = [...head.children].map(cell => ({ label: cell.textContent, left: rect(cell).left, right: rect(cell).right }));
      const lines = [...tasks.querySelectorAll('.ranking-task-line')].map(line => ({
        task: line.parentElement.dataset.task,
        cells: [...line.children].map(cell => ({
          left: rect(cell).left, right: rect(cell).right, run: Number(cell.dataset.attempt),
          width: rect(cell).width, height: rect(cell).height
        }))
      }));
      return { columns, lines };
    });
    const headers = ['Task', ...Array.from({ length: model.attempts_per_task }, (_, i) => `Run ${i + 1}`)];
    assert(grid.columns.map(col => col.label).join('|') === headers.join('|'), context + ': incorrect run headers');
    assert(grid.lines.length === feed.tasks.length, context + ': missing task rows');
    const runWidth = grid.columns[1].right - grid.columns[1].left;
    for (const { task, cells } of grid.lines) {
      assert(cells.length === headers.length, context + ': wrong cell count for ' + task);
      for (const [index, cell] of cells.entries()) {
        const col = grid.columns[index];
        assert(Math.abs(cell.left - col.left) <= 1 && cell.right <= col.right + 1,
          context + ': misaligned ' + col.label + ' on ' + task);
        if (index === 0) continue;
        assert(Math.abs(col.right - col.left - runWidth) <= 1, context + ': run columns have unequal widths');
        const run = model.runs.find(item => item.task === task && item.k === index);
        assert(run ? cell.run === index && cell.width >= 44 && cell.height >= 44 : !cell.run,
          context + ': wrong run slot or small touch target on ' + task);
      }
    }
  }

  for (const width of [1536, 360]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto(base);
    await list.waitFor();
    await checkWidth(width, 'ranking');
    const tableTop = (await list.locator('.ranking-table-frame').boundingBox()).y;
    const strip = await ourResults.boundingBox();
    assert(strip.y + strip.height <= tableTop, 'Our results must precede the table at ' + width);
    const neutral = await rows.locator('xpath=self::tr[@data-lab!="local"]').first().evaluate(row =>
      getComputedStyle(row).backgroundColor);
    for (const model of localModels) {
      const context = model.id + ' at ' + width + ' px';
      const card = ourResults.locator(`[data-local-card="${model.id}"]`);
      const cardLink = card.getByRole('link', { name: /^Details for / });
      const passed = new Set(model.runs.filter(run => run.reward).map(run => run.task)).size;
      const row = rows.locator(`xpath=self::tr[@data-ranking-id="${model.id}"]`);
      assert(await card.getByText(`${passed} of ${feed.tasks.length}`, { exact: true }).isVisible(), context + ': incorrect card score');
      assert(await card.getByText('Place ' + await row.locator('td').first().innerText(), { exact: true }).isVisible(),
        context + ': card place differs from table');
      assert(await card.locator('.ranking-badge').count() === Number(model.preliminary), context + ': incorrect card badge');
      assert(await row.evaluate((local, neutralColor) => {
        const mark = getComputedStyle(local.querySelector('.ranking-local-mark'));
        const name = getComputedStyle(local.querySelector('.ranking-model-link strong'));
        return getComputedStyle(local).backgroundColor !== neutralColor &&
          mark.color === name.color && parseFloat(mark.fontSize) >= 14 && Number(name.fontWeight) >= 700 &&
          (parseFloat(getComputedStyle(local).borderLeftWidth) >= 4 || getComputedStyle(local.cells[0]).boxShadow !== 'none');
      }, neutral), context + ': missing local row accent');
      assert((await cardLink.boundingBox()).height >= 44, context + ': Details touch target too small');
      await cardLink.click();
      await heading.waitFor();
      assert(page.url() === base + '#model=' + model.id &&
        await detail.locator('.ranking-meta').getByText(model.agent, { exact: true }).isVisible(),
        context + ': card opened the wrong detail');
      await back.click();
      await list.waitFor();
      assert(await cardLink.evaluate(element => element === document.activeElement), context + ': card did not regain focus');

      const link = rows.locator(`a[href="#model=${model.id}"]`);
      await link.press('Enter');
      await heading.waitFor();
      assert(page.url() === base + '#model=' + model.id && await heading.innerText() === model.model,
        context + ': Enter opened the wrong detail');
      assert(await detail.locator('.ranking-task').first().getAttribute('data-task') === easiest.task,
        context + ': task order differs from reference difficulty');
      await checkTaskGrid(model, context);

      const summary = detail.locator('.ranking-stats-detail');
      const rowGaps = await summary.evaluate(list => {
        const rowEdges = new Map();
        for (const tile of list.children) {
          const { top, right } = tile.getBoundingClientRect();
          rowEdges.set(top, right);
        }
        return Array.from(rowEdges.values(), right => list.getBoundingClientRect().right - right);
      });
      if (rowGaps.some(gap => Math.abs(gap) > 1)) layoutIssues.push(context + ': empty summary row space ' + rowGaps);

      await checkAttempts(model, context);
      await checkWidth(width, model.id);
      const toggle = detail.locator('.ranking-task-toggle[aria-expanded="true"]');
      const panel = detail.locator('.ranking-task-panel:visible');
      await toggle.press('Enter');
      assert(await panel.count() === 0, context + ': Enter did not collapse the task');
      await checkRunSort(model, context);

      if (model.id === 'mini') await page.goBack();
      else await back.click();
      await list.waitFor();
      assert(page.url() === base && !await detail.isVisible(), context + ': did not return to ranking');
      assert(await link.evaluate(element => element === document.activeElement), context + ': ranking link did not regain focus');
    }
  }
  assert(!layoutIssues.length, layoutIssues.join('\n'));
  assert(!errors.length, errors.join('\n'));
  return { status: 'PASS', configurations: total, localRuns: feed.local.reduce((n, m) => n + m.runs.length, 0), widths };
}
