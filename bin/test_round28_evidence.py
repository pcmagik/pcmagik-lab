"""Publication fixtures with excerpts from the measurement repository."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import build_site as site
import package_site

FIXTURES = Path(__file__).parent / 'fixtures/round28'


class EpisodeFixture(unittest.TestCase):
    def setUp(self):
        temporary_root = site.ROOT / '.tmp'
        temporary_root.mkdir(exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=temporary_root)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = json.loads((FIXTURES / f'{self.slug}.json').read_text())
        self.episode = dict(slug=self.slug, kind='zmienna', title=self.slug, opis='',
                            task='', youtube='', measurements=[], runs=[], cohorts=[])
        self.feed = dict(schema_version=2, generated='2026-12-05', episodes=[self.episode])
        root_patch = patch.object(site, 'ROOT', self.root)
        root_patch.start()
        self.addCleanup(root_patch.stop)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def write_json(self, name, content):
        return self.write(name, json.dumps(content))

    def load(self):
        self.write_json('data/episodes.json', self.feed)
        return site.load()

    def add_run(self, source, code, label, color):
        raw = source['metrics']
        path = f'episodes/{self.slug}/{source["bieg"]}'
        run = dict(bieg=source['bieg'], source_run=source['source_run'], grupa=code,
                   etykieta=label, kolor=color, model=raw['model'], wariant=raw['variant'],
                   harness=raw['harness'], sekundy=raw['seconds'], linie=raw['html_lines'],
                   model_przeladowany=raw.get('model_reloaded'),
                   effort_zadany=raw.get('effort_zadany') or raw.get('effort'),
                   metrics=f'{path}/metrics.json', prompt=f'{path}/prompt.txt')
        run.update(strona=f'{path}/index.html', zrzut=f'{path}/screenshot-1920.png')
        self.write_json(run['metrics'], raw)
        for key in ['prompt', 'strona', 'zrzut']:
            self.write(run[key], 'Fixture asset')
        self.episode['measurements'].append(run)
        return run

    def add_group(self, runs):
        representative = runs[0]
        code, label, color = (representative[k] for k in ['grupa', 'etykieta', 'kolor'])
        self.episode['cohorts'].append(dict(kod=code, etykieta=label, kolor=color,
                                           model=representative['model'], wariant=representative['wariant'],
                                           n=len(runs), reprezentant=representative['bieg']))
        self.episode['runs'].append(representative)
        return dict(klucz=code, etykieta=label, kolor=color)


class ProxyTokensTest(EpisodeFixture):
    slug = '20-k3-harnessy'

    def setUp(self):
        super().setUp()
        runs = []
        for source in self.source:
            run = self.add_run(source, 'qwen-nanocoder', 'QWEN NANOCODER', '#a78bfa')
            proxy = source['metrics']['usage_proxy']
            total, thinking = proxy['completion_tokens'], proxy['reasoning_tokens']
            grader = source['grader']
            evidence = run['metrics'].replace('metrics.json', 'pixel-check.json')
            self.write_json(evidence, grader)
            run.update(tokeny=total, tokeny_myslenia=thinking, myslenie_pct=round(100 * thinking / total, 2),
                       tok_s=proxy['gen_tok_s'], checks=dict(passed=grader['score'], total=grader['total'],
                                                            plik=evidence))
            runs.append(run)
        summary = self.add_group(runs)
        summary['zakres'] = dict(min=24, max=26, n=3, mean=24.7)
        self.episode['thesis'] = dict(metric='checks', total=29, claim='', models=[],
                                      kohorty=[summary], **{'class': 'jeden-wariant'})
        self.run_row, self.raw = runs[0], self.source[0]['metrics']

    def test_proxy_counts_are_validated_and_rendered(self):
        self.load()
        body = site.episode_body(self.episode, self.feed)
        self.assertIn('61,722', body)
        self.assertIn('59.9%', body)
        self.assertIn('37.0</strong><span>tok/s', body)
        self.assertNotIn('not measured yet', body.split('class="episode-results', 1)[1])

    def test_zero_export_is_rejected_when_proxy_has_counts(self):
        self.run_row.update(tokeny=0, tokeny_myslenia=0, myslenie_pct=None, tok_s=None)
        with self.assertRaisesRegex(ValueError, 'qwen-nanocoder_r1: tokeny differs from metrics.json'):
            self.load()

    def test_nonzero_direct_usage_takes_precedence(self):
        self.raw['usage'].update(completion_tokens=100, completion_tokens_details=dict(reasoning_tokens=25))
        self.raw['tokens_per_second'] = 8.0
        self.write_json(self.run_row['metrics'], self.raw)
        with self.assertRaisesRegex(ValueError, 'qwen-nanocoder_r1: tokeny differs from metrics.json'):
            self.load()
        self.run_row.update(tokeny=100, tokeny_myslenia=25, myslenie_pct=25.0, tok_s=8.0)
        self.load()

    def test_missing_direct_count_uses_proxy_and_prefers_direct_speed(self):
        self.raw.pop('usage')
        self.raw['tokens_per_second'] = 42.0
        self.write_json(self.run_row['metrics'], self.raw)
        self.run_row['tok_s'] = 42.0
        self.load()


class RunDefectTest(EpisodeFixture):
    slug = '27-lokalny-kontra-chmura-w-uzyciu'

    def setUp(self):
        super().setUp()
        summaries = []
        for code, label, color, confirmed, incomplete in [
                ('qwen', 'Qwen3.8 27B', '#a78bfa', 2, 0), ('sonnet', 'Sonnet 5.5', '#34d399', 1, 1)]:
            runs = []
            for source in self.source:
                if not source['bieg'].startswith(code + '_'):
                    continue
                run = self.add_run(source, code, label, color)
                raw = source['metrics']
                usage = raw.get('usage') or {}
                total = usage.get('completion_tokens')
                thinking = (usage.get('completion_tokens_details') or {}).get('reasoning_tokens')
                result = dict(miara='run defect', defect_confirmed=source['defect_confirmed'],
                              defect_kind=source['defect_kind'], plik=run['metrics'].replace('metrics.json', 'sonda.json'))
                self.write_json(result['plik'], source['probe'])
                run.update(tokeny=total, tokeny_myslenia=thinking, tok_s=raw.get('tokens_per_second'),
                           myslenie_pct=round(100 * thinking / total, 2) if total and thinking is not None else None,
                           effort_otrzymany=raw.get('effort_otrzymany'), wynik=result)
                runs.append(run)
            summaries.append(dict(self.add_group(runs), defects=dict(confirmed=confirmed, incomplete=incomplete, n=3)))
        self.episode['thesis'] = dict(metric='run defect', claim='', kohorty=summaries)
        self.result = self.episode['measurements'][0]['wynik']

    def test_three_outcomes_and_cohort_counts_are_rendered(self):
        self.load()
        body = site.episode_body(self.episode, self.feed)
        self.assertIn('2 of 3 runs with a confirmed defect · 0 incomplete checks', body)
        self.assertIn('1 of 3 runs with a confirmed defect · 1 incomplete check', body)
        for label in ['Confirmed defect', 'No defect observed', 'Check incomplete', 'notepad menu clipped']:
            self.assertIn(label, body)
        for run in self.episode['measurements']:
            self.assertIn(f'href="/{run["wynik"]["plik"]}"', body)
        self.assertNotIn('Repeated ranges', body)
        self.assertNotIn('output tokens', body)
        self.assertNotIn('runs with a confirmed defect', site.episode_teaser(self.episode, self.feed))

    def test_unknown_or_missing_state_is_rejected(self):
        for state in ['unknown', 0, 1]:
            with self.subTest(state=state):
                self.result['defect_confirmed'] = state
                with self.assertRaisesRegex(ValueError, 'invalid run defect result'):
                    self.load()
        del self.result['defect_confirmed']
        with self.assertRaisesRegex(ValueError, 'invalid run defect result'):
            self.load()

    def test_confirmed_defect_requires_a_kind(self):
        self.result['defect_kind'] = None
        with self.assertRaisesRegex(ValueError, 'invalid run defect result'):
            self.load()

    def test_incomplete_check_cannot_be_counted_as_a_pass(self):
        self.episode['thesis']['kohorty'][1]['defects']['incomplete'] = 0
        with self.assertRaisesRegex(ValueError, 'invalid variable cohort or range'):
            self.load()

    def test_probe_must_be_present_and_belong_to_the_run(self):
        self.write_json(self.result['plik'], self.source[1]['probe'])
        with self.assertRaisesRegex(ValueError, 'probe evidence does not match the run'):
            self.load()
        (self.root / self.result['plik']).unlink()
        with self.assertRaisesRegex(ValueError, 'missing or unsafe artifact'):
            self.load()

    def test_public_package_includes_each_run_probe(self):
        shutil.copytree(FIXTURES.parents[1] / 'templates', self.root / 'bin/templates')
        for path in ['CNAME', '.nojekyll', 'README.md', 'LICENSE']:
            self.write(path, 'Fixture asset')
        self.load()
        shutil.copyfile(FIXTURES.parent / 'round29/ranking-minimal.json', self.root / 'data/ranking-deepswe-mini.json')
        site.build()
        destination = self.root / '.tmp/public'
        with patch.object(package_site, 'ROOT', self.root):
            package_site.package(destination)
        for run in self.episode['measurements']:
            path = Path(run['wynik']['plik'])
            self.assertEqual((destination / path).read_bytes(), (self.root / path).read_bytes())


if __name__ == '__main__':
    unittest.main()
