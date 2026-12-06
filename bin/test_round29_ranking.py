"""Ranking publication contract, exercised against the real export and an updated feed."""
import copy
from html.parser import HTMLParser
import json
import re
import shutil
from statistics import median
import subprocess
import unittest

import test_publication as publication


def fragment(html, pattern):
    match = re.search(pattern, html, re.S)
    assert match, pattern
    return match.group()


def visible_numbers(markup):
    class Text(HTMLParser):
        def handle_data(self, data):
            output.extend(re.findall(r'\d+(?:[,.]\d+)*', data))

    output = []
    Text().feed(markup)
    return set(output)


def source_numbers(feed):
    """Include source facts and the unit conversions and aggregates displayed by the UI."""
    numbers = [feed['stan'], len(feed['tasks']), len(feed['official']) + len(feed['local']),
               sum(len(model['runs']) for model in feed['local']), 113, 1, 0]
    numbers.extend(range(1, len(feed['official']) + len(feed['local']) + 1))
    for row in feed['official']:
        numbers.extend((row['model'], row['lab'], row['effort'], f'{row["mini"]:.2%}', f'{row["full"]:.2%}', row['move']))
    for task in feed['tasks']:
        numbers.extend((task['task'], task['lang'], f'{task["official_pass_rate"]:.2%}'))
    for model in feed['local']:
        runs = model['runs']
        passed = sum(run['reward'] for run in runs)
        numbers.extend((model['model'], model['agent'], model['hw'], model['attempts_per_task'],
                        len(runs), passed, f'{passed / len(runs):.2%}',
                        len({run['task'] for run in runs if run['reward']})))
        for field in ('overflow', 'verifier_timeout'):
            numbers.append(sum(run[field] is True for run in runs))
        window = re.search(r'(?:okno|context window) ([\d\s,]+)', model['hw'])
        if window:
            numbers.append(f'{int(re.sub(r"\D", "", window[1])):,}')
        by_task = {}
        for run in runs:
            for key, value in run.items():
                if type(value) is int:
                    numbers.extend((value, f'{value:,}'))
                elif isinstance(value, str):
                    numbers.append(value)
            if run['agent_seconds'] is not None:
                by_task.setdefault(run['task'], []).append(run['agent_seconds'])
                numbers.append(f'{run["agent_seconds"] / 60:,.2f}')
        for times in ([t for values in by_task.values() for t in values], *by_task.values()):
            if times:
                numbers.append(f'{median(times) / 60:,.2f}')
    return set(re.findall(r'\d+(?:[,.]\d+)*', ' '.join(map(str, numbers))))


class RankingTest(unittest.TestCase):
    setUp = publication.PublicationTest.setUp
    publish = publication.PublicationTest.publish

    def read_export(self):
        self.path = self.root / 'data/ranking-deepswe-mini.json'
        shutil.copyfile(publication.ROOT / 'data/ranking-deepswe-mini.json', self.path)
        self.data = json.loads(self.path.read_text())
        self.page = self.root / 'ranking/index.html'

    def render(self):
        result = self.publish()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.page.is_file())
        return self.page.read_text()

    def test_build_uses_export_and_shared_shell(self):
        self.read_export()
        html = self.render()
        home = (self.root / 'index.html').read_text()
        self.assertEqual(html.count('<tr data-ranking-id='),
                         len(self.data['official']) + len(self.data['local']))
        self.assertIn(self.data['stan'], html)
        self.assertIn('href="/ranking/"', home)
        for tag in ['header', 'footer']:
            normalize = lambda s: s.replace('href="./"', 'href="/"').replace('href="#episodes"', 'href="/#episodes"').replace('href="/ranking/" aria-current="page"', 'href="/ranking/"')
            self.assertEqual(normalize(fragment(home, rf'<{tag}>.*?</{tag}>')),
                             normalize(fragment(html, rf'<{tag}>.*?</{tag}>')))
        self.assertEqual(self.path.read_bytes(), (publication.ROOT / 'data/ranking-deepswe-mini.json').read_bytes())

    def test_official_place_change_footnote(self):
        self.read_export()
        notes = fragment(self.render(), r'<div class="ranking-notes study-note">.*?</div>')
        self.assertIn('The arrow shows the change in the official ranking position published by the authors from the full set to the mini set. The official ranking excludes our local setups, so its mini-set position can differ by one or two places from the Place shown in this table.', notes)

    def test_our_results_cards_link_to_local_details_and_match_table(self):
        self.read_export()
        html = self.render()
        strip = fragment(html, r'<section class="ranking-our-results".*?</section>')
        self.assertLess(html.index(strip), html.index('<table'))
        self.assertEqual(strip.count('<article '), len(self.data['local']))
        for model in self.data['local']:
            ident = model['id']
            card = fragment(strip, rf'<article [^>]*data-local-card="{ident}".*?</article>')
            row = fragment(html, rf'<tr data-ranking-id="{ident}".*?</tr>')
            place = fragment(row, r'<td [^>]*data-label="Place"[^>]*>.*?</td>')
            passed = len({run['task'] for run in model['runs'] if run['reward']})
            self.assertIn(f'{passed} of {len(self.data["tasks"])}', card)
            self.assertIn(place.split('>')[1].split('<')[0], card)
            self.assertIn(f'href="#model={ident}"', card)
            self.assertIn('Details →', card)
            self.assertIn(model['model'], card)
            self.assertIn(model['agent'], card)
            self.assertEqual(f'n={model["attempts_per_task"]} preliminary' in card, model['preliminary'])

    def test_task_results_explain_numbered_runs(self):
        self.read_export()
        html = self.render()
        for model in self.data['local']:
            with self.subTest(model=model['id']):
                detail = fragment(html, rf'<template data-model-detail="{model["id"]}".*?</template>')
                section = fragment(detail, r'<h2 id="ranking-tasks-title">Task results</h2>.*?</section>')
                count = model['attempts_per_task']
                frequency = 'once' if count == 1 else f'{count} times'
                examples = 'Run 1' if count == 1 else 'Run 1, Run 2 …'
                self.assertIn(f'Each task was run {frequency} from scratch ({examples}).', section)
                legend = fragment(section, r'<ul class="ranking-legend".*?</ul>')
                self.assertEqual(re.findall(r'<li.*?<strong>(.*?)</strong> (.*?)</li>', legend), [
                    ('Passed', 'all hidden tests passed'), ('Failed a/b', 'a of b hidden tests passed'),
                    ('Window', 'context window exceeded'), ('Timeout', 'checker timed out'),
                ])
                headers = fragment(section, r'<div class="ranking-task-head".*?</div>')
                self.assertEqual(list(map(int, re.findall(r'<span>Run (\d+)</span>', headers))),
                                 list(range(1, count + 1)))
                expected = sorted(run['k'] for run in model['runs'])
                for pattern in (r'aria-label="Run (\d+),', r'<h4>Run (\d+) ·'):
                    self.assertEqual(sorted(map(int, re.findall(pattern, section))), expected)
                self.assertIn('data-sort-column="1">Run</button>', detail)
                self.assertIn('few runs per task', detail)

    def test_preliminary_labels_and_official_privacy(self):
        self.read_export()
        html = self.render()
        for model in self.data['local']:
            if model['preliminary']:
                row = fragment(html, rf'<tr data-ranking-id="{model["id"]}".*?</tr>')
                detail = fragment(html, rf'<template data-model-detail="{model["id"]}".*?</template>')
                for view in (row, detail):
                    self.assertIn(f'Preliminary, n={model["attempts_per_task"]}', view)
                    if model['attempts_per_task'] == 1:
                        self.assertIn('one attempt per task is not a result yet', view)
                if model['attempts_per_task'] == 1 and len(model['runs']) == len(self.data['tasks']):
                    self.assertIn(f'{sum(r["reward"] for r in model["runs"])} of {len(self.data["tasks"])}</span>', row)
        official = re.findall(r'<template data-model-detail="official-.*?</template>', html, re.S)
        self.assertEqual(len(official), len(self.data['official']))
        for detail in official:
            self.assertNotIn('data-task', detail)
            self.assertNotIn('data-run', detail)
            self.assertIn('The authors do not publish per-task results for this configuration.', detail)
            self.assertEqual(detail.count('<div class="ranking-stat glass">'), 2)

    def test_stale_or_invented_metric_fails_build_check(self):
        self.read_export()
        html = self.render()
        self.page.write_text(html.replace('Agent time', 'Agent time 987654321', 1))
        result = subprocess.run(['python3', str(self.root / 'bin/build_site.py'), '--check'],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Generated file differs: ranking/index.html', result.stderr)

    def test_numeric_content_is_backed_by_export(self):
        self.read_export()
        markup = fragment(self.render(), r'<main .*?</main>')
        self.assertEqual(visible_numbers(markup) - source_numbers(self.data), set())
        tampered = markup.replace('Agent time', 'Agent time 987654321', 1)
        self.assertEqual(visible_numbers(tampered) - source_numbers(self.data), {'987654321'})

    def test_future_exports_drive_new_models_attempts_and_updated_values(self):
        self.read_export()
        new = copy.deepcopy(self.data['local'][0])
        new.update(id='another-setup', model='Another <model>', agent='Another agent')
        new['runs'][0]['output_tokens'] = 987654
        new['attempts_per_task'] += 1
        new['runs'].append(dict(new['runs'][0], k=new['attempts_per_task']))
        self.data['local'].append(new)
        self.path.write_text(json.dumps(self.data))
        html = self.render()
        self.assertIn('Another &lt;model&gt;', html)
        section = fragment(html, r'<template data-model-detail="another-setup".*?</template>')
        self.assertIn('987,654', section)
        self.assertEqual(section.count('<tr data-run='), len(new['runs']))
        attempts = new['attempts_per_task']
        self.assertIn(f'<span>Run {attempts}</span>', section)
        self.assertEqual(section.count('class="ranking-run-missing"'), len(self.data['tasks']) * attempts - len(new['runs']))

    def test_invalid_export_stops_before_publishing(self):
        self.read_export()
        original = self.render()
        for field in ('schema', 'reward', 'duplicate', 'task', 'preliminary'):
            with self.subTest(field=field):
                bad = copy.deepcopy(self.data)
                model = bad['local'][0]
                if field == 'schema':
                    bad['schema_version'] += 1
                elif field == 'reward':
                    model['runs'][0]['reward'] = 2
                elif field == 'duplicate':
                    model['runs'].append(model['runs'][0])
                elif field == 'task':
                    model['runs'][0]['task'] = 'unknown-task'
                elif field == 'preliminary':
                    model.update(preliminary=False, attempts_per_task=1)
                    model['runs'] = [run for run in model['runs'] if run['k'] == 1]
                self.path.write_text(json.dumps(bad))
                result = self.publish()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('ranking-deepswe-mini.json', result.stderr)
                self.assertEqual(self.page.read_text(), original)
