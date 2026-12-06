"""Validate the measurement export and render its static ranking and model details."""
from collections import defaultdict
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
from statistics import median

DATA = 'data/ranking-deepswe-mini.json'
# The export's "full" column is score_full_113 from the source leaderboard CSV.
FULL_TASKS = 113
PLACE_COMPARISON = f'Official place change ({FULL_TASKS} tasks)'
PRELIMINARY_NOTE = 'one attempt per task is not a result yet'
CLOUD_LABS = ('OpenAI', 'Anthropic', 'Google')
RUN_METRICS = ('agent_seconds', 'steps', 'output_tokens', 'peak_context', 'compactions')
RUN_FLAGS = ('overflow', 'verifier_timeout')
MISSING = 'not measured yet'
DASH = '–'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def string(value):
    return isinstance(value, str) and bool(value.strip())


def count(value):
    return type(value) is int and value >= 0


def score(value):
    return type(value) in (float, int) and 0 <= value <= 1


def official_id(row):
    # The published position may change over time, but the configuration is the same.
    return 'official-' + '-'.join(re.sub(r'[^a-z0-9]+', '-', row[key].lower()).strip('-')
                                 or 'unspecified' for key in ('lab', 'model', 'effort'))


def validate_run(run, task_ids, attempts):
    require(run['task'] in task_ids, 'unknown task in local run')
    require(count(run['k']) and 1 <= run['k'] <= attempts, 'invalid attempt number')
    require(count(run['reward']) and run['reward'] <= 1, 'reward must be binary')
    require(all(run[key] is None or type(run[key]) is bool for key in RUN_FLAGS), 'invalid run flag')
    require(not any(run[key] for key in RUN_FLAGS) or run['reward'] == 0, 'flagged run must fail')
    require(all(run[key] is None or count(run[key]) for key in (*RUN_METRICS[1:], 'f2p_passed', 'f2p_total')),
            'invalid run count')
    seconds = run['agent_seconds']
    require(seconds is None or (type(seconds) in (int, float) and 0 <= seconds < float('inf')),
            'invalid agent time')
    passed, total = run['f2p_passed'], run['f2p_total']
    require(passed is None or (total is not None and passed <= total), 'invalid hidden test counts')
    require(run['exit_status'] is None or string(run['exit_status']), 'invalid exit status')


def load(root: Path):
    try:
        feed = json.loads((root / DATA).read_text(encoding='utf-8'))
        require(count(feed['schema_version']) and feed['schema_version'] == 1, 'unsupported schema')
        datetime.strptime(feed['stan'], '%Y-%m-%d %H:%M')
        for key in ('tasks', 'official', 'local'):
            require(isinstance(feed[key], list), f'{key} must be a list')
        task_ids = set()
        for task in feed['tasks']:
            require(string(task['task']) and string(task['lang']) and score(task['official_pass_rate']), 'invalid task')
            require(task['task'] not in task_ids, 'duplicate task')
            task_ids.add(task['task'])
        require(task_ids, 'no tasks')
        ids = set()
        for row in feed['official']:
            require(all(string(row[key]) for key in ('model', 'lab', 'effort')), 'invalid official configuration')
            require(score(row['mini']) and score(row['full']), 'invalid official score')
            require(count(row['rank_full']) and row['rank_full'] > 0 and type(row['move']) is int,
                    'invalid official position or change')
            ident = official_id(row)
            require(ident not in ids, 'duplicate official configuration')
            ids.add(ident)
        for model in feed['local']:
            ident = model['id']
            require(isinstance(ident, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*', ident)
                    and ident not in ids, 'invalid or duplicate local id')
            ids.add(ident)
            require(all(string(model[key]) for key in ('model', 'agent', 'hw')), 'invalid local setup')
            attempts = model['attempts_per_task']
            require(count(attempts) and attempts > 0, 'invalid attempts per task')
            require(type(model['preliminary']) is bool and (attempts != 1 or model['preliminary']),
                    'single attempts per task must be preliminary')
            require(isinstance(model['runs'], list) and model['runs'], 'local setup needs runs')
            seen = set()
            for run in model['runs']:
                validate_run(run, task_ids, attempts)
                key = (run['task'], run['k'])
                require(key not in seen, 'duplicate local attempt')
                seen.add(key)
        return feed
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise ValueError(f'{DATA}: {error}') from error


def fmt(value):
    return MISSING if value is None else f'{value:,}'


def minutes(seconds):
    return MISSING if seconds is None else f'{seconds / 60:,.2f} min'


def pct(ratio):
    return f'{ratio:.2%}'


def bar(ratio, *, thin=False):
    fill = max(0, min(1, ratio))
    style = ' ranking-bar-thin' if thin else ''
    return f'<span class="ranking-bar{style}" aria-hidden="true"><span style="width:{fill:.4%}"></span></span>'


def stats(items):
    return ''.join(f'<div class="ranking-stat glass"><dt>{label}</dt><dd>{value}</dd></div>'
                   for label, value in items)


def badge(model, *, sample_first=False):
    if model['preliminary']:
        attempts = model['attempts_per_task']
        title = PRELIMINARY_NOTE if attempts == 1 else 'The export marks this setup as preliminary.'
        label = f'n={attempts} preliminary' if sample_first else f'Preliminary, n={attempts}'
        return f'<span class="ranking-badge" title="{title}">{label}</span>'
    if model['in_progress']:
        return '<span class="ranking-badge">In progress</span>'
    return ''


def place_label(row):
    place = f'#{row["place"]}'
    return f'({place})' if row['provisional'] else place


def ranked(feed):
    official = [dict(row, id=official_id(row), local=False, provisional=False) for row in feed['official']]
    local = []
    for model in feed['local']:
        runs = model['runs']
        passed = sum(run['reward'] for run in runs)
        in_progress = len(runs) < len(feed['tasks']) * model['attempts_per_task']
        passed_tasks = len({run['task'] for run in runs if run['reward']})
        local.append(dict(model, local=True, lab='local', full=None, move=None, passed=passed,
                          passed_tasks=passed_tasks, in_progress=in_progress,
                          provisional=model['preliminary'] or in_progress, mini=round(passed / len(runs), 4)))
    rows = sorted(official + local, key=lambda row: (-row['mini'], row['model'].casefold(), row['id']))
    previous = None
    for i, row in enumerate(rows, 1):
        row['place'] = previous['place'] if previous and row['mini'] == previous['mini'] else i
        previous = row
    return rows


def cell(value, label, sort=''):
    return f'<td role="cell" data-label="{label}" data-value="{escape(str(sort), quote=True)}">{value}</td>'


def move_label(value):
    if value == 0:
        label = DASH
        description = 'No change in official place'
    else:
        places = abs(value)
        direction, arrow = ('Climbed', '▲') if value < 0 else ('Dropped', '▼')
        label = f'{arrow} {places}'
        unit = 'place' if places == 1 else 'places'
        description = f'{direction} {places} {unit} in the official ranking'
    title = (f'{description} from the {FULL_TASKS}-task set to the mini set, using the official positions published by the authors. '
             'The official ranking excludes our local setups, so its mini-set position can differ by one or two places from the Place shown in this table.')
    return f'<span class="ranking-move" role="img" aria-label="{title}" title="{title}">{label}</span>'


def ranking_row(row, task_count):
    ident = row['id']
    name = escape(row['model'])
    effort = row.get('effort')
    qualifier = escape(row['agent']) if row['local'] else (f'{escape(effort)} effort' if effort != '-' else '')
    if qualifier:
        qualifier = f'<span class="ranking-qualifier">{qualifier}</span>'
    more = '<span class="ranking-detail-link">Details →</span>' if row['local'] else ''
    link = f'<a class="ranking-model-link" href="#model={ident}"><strong>{name}</strong>{qualifier}{more}</a>'
    if row['local'] and not row['preliminary']:
        link += badge(row)
    result = f'<strong>{pct(row["mini"])}</strong>'
    if row['local']:
        runs = len(row['runs'])
        attempts = row['attempts_per_task']
        sample = (f'{row["passed"]} of {task_count}'
                  if attempts == 1 and not row['in_progress'] else f'{row["passed"]} of {runs} runs')
        result += f' <span class="ranking-sample">{sample}</span>'
        if row['preliminary']:
            result += f' {badge(row)}'
    result += bar(row['mini'])
    full = DASH if row['local'] else f'<strong>{pct(row["full"])}</strong>{bar(row["full"], thin=True)}'
    move = DASH if row['local'] else move_label(row['move'])
    lab = '<span class="ranking-local-mark">Local</span>' if row['local'] else escape(row['lab'])
    group = row['lab'] if row['local'] or row['lab'] in CLOUD_LABS else 'other'
    cells = [
        cell(place_label(row), 'Place', row['place']), cell(link, 'Model', row['model']),
        cell(lab, 'Lab', row['lab']), cell(result, f'{task_count} tasks', row['mini']),
        cell(full, f'{FULL_TASKS} tasks', '' if row['local'] else row['full']),
        cell(move, PLACE_COMPARISON, '' if row['local'] else row['move']),
    ]
    return (f'<tr data-ranking-id="{ident}" role="row" data-lab="{group}">'
            + ''.join(cells) + '</tr>\n')


def local_card(row, task_count):
    ident = row['id']
    return f'''<article class="ranking-local-card" data-local-card="{ident}">
      <div class="ranking-card-meta"><span>Place {place_label(row)}</span>{badge(row, sample_first=True)}</div>
      <h3>{escape(row['model'])}</h3>
      <p class="ranking-card-agent">{escape(row['agent'])}</p>
      <p class="ranking-card-score"><strong>{row['passed_tasks']} of {task_count}</strong><span>Tasks passed at least once</span></p>
      <a class="button" href="#model={ident}" aria-label="Details for {escape(row['model'], quote=True)} with {escape(row['agent'], quote=True)}">Details →</a>
    </article>'''


def run_status(run):
    if run['overflow']:
        return 'window', 'Window'
    if run['verifier_timeout']:
        return 'timeout', 'Timeout'
    if run['reward']:
        return 'pass', 'Passed'
    f2p = (f' · {run["f2p_passed"]}/{run["f2p_total"]}' if run['f2p_passed'] is not None else '')
    return 'fail', 'Failed' + f2p


def context_value(peak, window):
    value = fmt(peak)
    if peak is None or window is None:
        return value
    return f'{value} / {fmt(window)}{bar(peak / window, thin=True)}'


def setup_parts(hw):
    # The generator stores hardware, engine and context window together in "hw".
    hardware, _, rest = hw.partition(', ')
    engine, _, settings = rest.partition(', ')
    match = re.search(r'(?:okno|context window) ([0-9][0-9 ,\u00a0\u202f]*[0-9]|[0-9])', hw, re.I)
    window = int(re.sub(r'\D', '', match[1])) if match else None
    if match:
        settings = hw[match.end():].lstrip(', ')
    engine = ' · '.join(part for part in (engine, settings) if part)
    return hardware, engine or MISSING, window or None


def task_row(task, runs, window, index, attempts):
    name = escape(task['task'])
    lang = escape(task['lang'])
    panel = f'ranking-task-{index}'
    disabled = '' if runs else ' disabled'
    pills = {}
    cards = []
    for run in runs:
        k = run['k']
        state, label = run_status(run)
        short_label = label.replace('Failed · ', '') if state == 'fail' else label
        pills[k] = (f'<button type="button" class="ranking-pill" data-state="{state}" data-attempt="{k}" '
                    f'aria-expanded="false" aria-controls="{panel}" aria-label="Run {k}, {label}">'
                    f'<span class="ranking-pill-label">{label}</span>'
                    f'<span class="ranking-pill-short">{short_label}</span></button>')
        metrics = [
            ('Agent time', minutes(run['agent_seconds'])), ('Steps', fmt(run['steps'])),
            ('Output tokens', fmt(run['output_tokens'])), ('Peak context', context_value(run['peak_context'], window)),
            ('Exit status', escape(run['exit_status'] or MISSING)),
        ]
        cards.append(f'<div class="ranking-attempt" data-attempt-card="{k}"><h4>Run {k} · {label}</h4>'
                     f'<dl class="ranking-stats ranking-attempt-stats">{stats(metrics)}</dl></div>')
    cells = ''.join(pills.get(k, '<span class="ranking-run-missing" title="Not measured yet">–</span>')
                    for k in range(1, attempts + 1))
    return f'''<div class="ranking-task glass" data-task="{name}">
      <div class="ranking-task-line">
        <button type="button" class="ranking-task-toggle" aria-expanded="false" aria-controls="{panel}"{disabled}>
          <strong>{name}</strong><span>{lang} · {pct(task['official_pass_rate'])} official pass rate</span>
        </button>
        {cells}
      </div>
      <div class="ranking-task-panel" id="{panel}" hidden>{"".join(cards)}</div>
    </div>'''


def measured(runs, key):
    return [run[key] for run in runs if run[key] is not None]


def chart(items, key, label, units, scale=None):
    if scale is None:
        scale = max((value for _, value in items if value is not None), default=0)
    rows = []
    for name, value in items:
        meter = bar(value / scale) if value is not None and scale else ''
        rows.append(f'<li><span>{escape(name)}</span><strong>{units(value)}</strong>{meter}</li>')
    return (f'<figure class="ranking-chart glass" data-chart="{key}"><figcaption>{label}</figcaption>'
            f'<ul>{"".join(rows)}</ul></figure>')


def run_table(ordered_tasks, runs_by_task):
    headings = [('task', 'Task'), ('k', 'Run'), ('reward', 'Passed'),
                ('agent_seconds', 'Agent time'), ('steps', 'Steps'), ('output_tokens', 'Output tokens'),
                ('peak_context', 'Peak context'), ('f2p_passed', 'Hidden tests passed'),
                ('f2p_total', 'Hidden tests total'), ('overflow', 'Window overflow'),
                ('verifier_timeout', 'Verifier timeout'), ('compactions', 'Compactions'), ('exit_status', 'Exit status')]
    headers = ''.join(f'<th scope="col"><button type="button" data-sort-column="{i}">{label}</button></th>'
                      for i, (_, label) in enumerate(headings))
    rows = []
    for task in ordered_tasks:
        name = task['task']
        for run in runs_by_task[name]:
            values = []
            for key, label in headings:
                value = run[key]
                if value is None:
                    display = DASH
                elif key == 'agent_seconds':
                    display = minutes(value)
                elif key in ('task', 'exit_status'):
                    display = value
                elif type(value) is bool or key == 'reward':
                    display = 'Yes' if value else 'No'
                    value = int(value)
                else:
                    display = fmt(value)
                content = escape(display)
                if key == 'task':
                    content = f'<span class="ranking-run-task" title="{content}">{content}</span>'
                values.append(cell(content, label, '' if value is None else value))
            rows.append(f'<tr data-run="{escape(name)}-k{run["k"]}">{"".join(values)}</tr>')
    return f'<table class="ranking-run-table" aria-labelledby="ranking-runs-title"><thead><tr>{headers}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def local_detail(model, feed, render):
    hardware, engine, window = setup_parts(model['hw'])
    runs_by_task = defaultdict(list)
    runs = model['runs']
    for run in sorted(runs, key=lambda item: item['k']):
        runs_by_task[run['task']].append(run)
    tasks = sorted(feed['tasks'], key=lambda task: (-task['official_pass_rate'], task['task']))
    times = measured(runs, 'agent_seconds')
    peak = max(measured(runs, 'peak_context'), default=None)
    summary = stats([
        ('Runs passed', f'{model["passed"]} of {len(runs)}'),
        ('Tasks passed at least once', f'{model["passed_tasks"]} of {len(tasks)}'),
        ('Median agent time', minutes(median(times) if times else None)),
        ('Longest agent time', minutes(max(times, default=None))),
        ('Largest peak context', context_value(peak, window)),
        ('Window overflows', f'{sum(run["overflow"] is True for run in runs)}'),
        ('Verifier timeouts', f'{sum(run["verifier_timeout"] is True for run in runs)}'),
    ])
    durations, peaks = [], []
    for task in tasks:
        name = task['task']
        times = measured(runs_by_task[name], 'agent_seconds')
        durations.append((name, median(times) if times else None))
        peaks.append((name, max(measured(runs_by_task[name], 'peak_context'), default=None)))
    context_label = f'Peak context · {fmt(window)} token window' if window else 'Peak context · tokens'
    charts = chart(durations, 'time', 'Median agent time per task', minutes)
    charts += chart(peaks, 'context', context_label, fmt, window)
    attempts = model['attempts_per_task']
    run_headers = ''.join(f'<span>Run {k}</span>' for k in range(1, attempts + 1))
    frequency = 'once' if attempts == 1 else f'{attempts} times'
    examples = 'Run 1' if attempts == 1 else 'Run 1, Run 2 …'
    cadence = 'is scheduled to run' if model['in_progress'] else 'was run'
    return render('ranking-local.html', dict(
        model=escape(model['model']), agent=escape(model['agent']), hardware=escape(hardware), engine=escape(engine),
        attempts=str(attempts), planned=' (planned)' if model['in_progress'] else '',
        run_cadence=f'Each task {cadence} {frequency} from scratch', run_examples=examples,
        badge=badge(model), summary=summary, run_headers=run_headers,
        tasks=''.join(task_row(task, runs_by_task[task['task']], window, i, attempts)
                                                          for i, task in enumerate(tasks)),
        charts=charts, run_table=run_table(tasks, runs_by_task), task_count=str(len(tasks)),
        datetime=feed['stan'].replace(' ', 'T'), stan=feed['stan']))


def official_detail(row, task_count):
    effort = f' · {escape(row["effort"])} effort' if row['effort'] != '-' else ''
    summary = stats([(f'{task_count} tasks', pct(row['mini']) + bar(row['mini'])),
                     (f'{FULL_TASKS} tasks', pct(row['full']) + bar(row['full'], thin=True))])
    return f'''<div class="ranking-intro">
      <p class="eyebrow">{escape(row['lab'])}{effort}</p>
      <h1 class="page-title" tabindex="-1">{escape(row['model'])}</h1>
    </div>
    <dl class="ranking-stats ranking-stats-official">{summary}</dl>
    <p class="study-note">The authors do not publish per-task results for this configuration.</p>'''


def page_values(root, render):
    feed = load(root)
    task_count = len(feed['tasks'])
    rows = ranked(feed)
    local = [row for row in rows if row['local']]
    models = len({row['model'] for row in rows})
    model_count = f'{models}<span class="ranking-stat-unit"> across {len(rows)} configurations</span>'
    cards = stats([('Distinct models', model_count),
                   ('Local runs', str(sum(len(row['runs']) for row in local))),
                   ('Data as of', f'<time datetime="{feed["stan"].replace(" ", "T")}">{feed["stan"]}</time>')])
    details = []
    for row in rows:
        body = local_detail(row, feed, render) if row['local'] else official_detail(row, task_count)
        details.append(f'<template data-model-detail="{row["id"]}">{body}</template>\n')
    hardware = ', '.join(dict.fromkeys(setup_parts(row['hw'])[0] for row in local)) or 'the hardware recorded in the export'
    local_cards = ''.join(local_card(row, task_count) for row in local)
    return dict(task_count=str(task_count), full_count=str(FULL_TASKS), rig=escape(hardware), stats=cards,
                local_cards=local_cards, local_hidden='' if local_cards else ' hidden',
                place_comparison=PLACE_COMPARISON,
                preliminary_note=f'<strong>Preliminary, n=1</strong> means {PRELIMINARY_NOTE}.',
                rows=''.join(ranking_row(row, task_count) for row in rows), details=''.join(details))
