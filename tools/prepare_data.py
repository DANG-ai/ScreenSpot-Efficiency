"""Export ScreenSpot-Efficiency results and taxonomy from the arXiv LaTeX sources."""

import argparse
import collections
import json
import re
from pathlib import Path

GPUS = {
    'h200': 'H200',
    'a100': 'A100',
    '5090': 'RTX 5090',
    '4090': 'RTX 4090',
    '3090': 'RTX 3090',
    '910c': 'Ascend 910C',
    'c550': 'MetaX C550',
}
NUMERIC_FIELDS = ('accS', 'acc', 'accHuman', 'time', 'p95', 'hgate')


def clean(text):
    text = text.strip().replace(r'\&', '&').replace(r'\%', '%').replace('~', ' ')
    text = text.replace(r'\textemdash', '—')
    text = re.sub(r'\\cellcolor\{[^}]*\}', '', text)
    text = re.sub(r'\\(?:textbf|textit|underline|ensuremath|emph)\{([^{}]*)\}', r'\1', text)
    text = re.sub(r'\\multirow\{[^}]+\}\{[^}]+\}\{([^{}]+)\}', r'\1', text)
    return text.strip()


def table_rows(path):
    for line in path.read_text().splitlines():
        line = line.strip()
        if line.endswith(r'\\'):
            yield [clean(value) for value in re.split(r'(?<!\\)&', line[:-2])]


def number(value):
    if value in ('', '—', '--', '-'):
        return None
    return float(value.replace(',', '').removesuffix('%'))


def values(cells):
    return dict(zip(NUMERIC_FIELDS, map(number, cells), strict=True))


def leaderboard(tables):
    results = []
    human = None
    base_families = {}
    for key, gpu in GPUS.items():
        file = tables / f'tab_D_{key}_screenspot.tex'
        for row in table_rows(file):
            if len(row) != 18 or not re.fullmatch(r'(?:\d[\d.,]*|—|--|-)', row[2]):
                continue
            family_text, variant = row[:2]
            if family_text == 'Human':
                reference = values(row[2:8])
                assert human is None or human == reference
                human = reference
                continue
            if family_text:
                family = family_text
            name = f'{family}-{variant}'
            assert not any(r['gpu'] == gpu and r['model'] == name for r in results), name
            base_families[name] = family
            results.append({
                'gpu': gpu, 'family': family, 'model': name,
                'mode': 'Thinking / reasoned action' if variant.endswith('-T') else 'Default',
                'setting': '', 'source': 'Appendix D', **values(row[2:8]),
            })

    for filename, mode, mode_column, metric_start in [
        ('tab_F2_zoom.tex', 'Zoom-in', 1, 2),
        ('tab_G_budget.tex', 'Visual-token budget', 1, 3),
    ]:
        for row in table_rows(tables / filename):
            if len(row) != 10 or not re.fullmatch(r'\d+(?:\.\d+)?', row[metric_start]):
                continue
            if row[0]:
                name = row[0]
            setting = row[mode_column]
            if setting in ('Default', '1'):
                continue
            if mode == 'Visual-token budget':
                setting = f'{float(setting):.1%}'.replace('.0%', '%') + ' of default'
            else:
                assert setting == mode
                setting = ''
            results.append({
                'gpu': 'H200', 'family': base_families[name], 'model': name,
                'mode': mode, 'setting': setting,
                'source': 'Appendix F.2' if mode == 'Zoom-in' else 'Appendix G',
                **values(row[metric_start:metric_start + 6]),
            })
    assert human and human['hgate'] == 66.2
    assert {row['gpu'] for row in results} == set(GPUS.values())
    main = [r for r in results if r['gpu'] == 'H200' and r['source'] == 'Appendix D']
    assert len(main) == 53, len(main)
    top = max(main, key=lambda row: row['hgate'])
    assert top['model'] == 'Qwen3.5-397B-A17B' and top['hgate'] == 43
    assert all(r['hgate'] is not None for r in results)
    return {'gpus': list(GPUS.values()), 'human': human, 'results': results}


def analysis_tables(tables):
    appendix = tables / 'appendix'
    main = []
    for row in table_rows(tables / 'hgate_main.tex'):
        if len(row) != 18 or not re.fullmatch(r'\d+(?:\.\d+)?', row[2]):
            continue
        if row[0]:
            family = clean(re.sub(r'\\cite\{[^}]+\}', '', row[0]))
        main.append({'model': f'{family}-{row[1]}', 'accS': number(row[2]), 'acc': number(row[3])})

    zoom = collections.defaultdict(dict)
    for row in table_rows(appendix / 'tab_F2_zoom.tex'):
        if len(row) != 10 or row[1] not in ('Default', 'Zoom-in'):
            continue
        if row[0]:
            model = row[0]
        zoom[model][row[1]] = values(row[2:8])

    budgets = collections.defaultdict(list)
    for row in table_rows(appendix / 'tab_G_budget.tex'):
        if len(row) != 10 or not re.fullmatch(r'\d+(?:\.\d+)?', row[1]):
            continue
        if row[0]:
            model = row[0]
        budgets[model].append({'ratio': number(row[1]), 'tokens': int(number(row[2])), **values(row[3:9])})

    assert main and all(row['accS'] >= row['acc'] for row in main)
    assert len(zoom) == 9 and all(set(pair) == {'Default', 'Zoom-in'} for pair in zoom.values())
    assert len(budgets) == 4 and all(len(rows) == 6 for rows in budgets.values())
    return {'main': main, 'zoom': dict(zoom), 'budgets': dict(budgets)}


def taxonomy(tables, dataset):
    categories = []
    for row in table_rows(tables / 'tab_B1_levels.tex'):
        if len(row) == 6 and re.match(r'^[A-G]\. ', row[1]):
            name = row[1][3:]
            categories.append({'id': row[1][0], 'name': name, 'description': row[2],
                               'tasks': int(number(row[4])), 'share': number(row[5])})
    scenarios = [
        {'id': row[0], 'name': row[1], 'description': row[2], 'tasks': int(number(row[3]))}
        for row in table_rows(tables / 'tab_B2_scenarios.tex')
        if len(row) == 5 and re.fullmatch(r'[A-G]\d+', row[0])
    ]
    domains = [
        {'name': row[1], 'tasks': int(number(row[3]))}
        for row in table_rows(tables / 'tab_B3_domains.tex')
        if len(row) == 5 and re.fullmatch(r'[A-Z]', row[0])
    ]
    platforms = {'win': 'Windows', 'mac': 'macOS', 'ubuntu': 'Ubuntu',
                 'ios': 'iOS', 'ipadOS': 'iPadOS', 'android': 'Android'}
    languages = {'zh': 'Chinese', 'en': 'English', 'ja': 'Japanese', 'de': 'German', 'fr': 'French'}
    records = [json.loads(path.read_text()) for path in (dataset / 'annotations').glob('*.json')]
    def distribution(key, names):
        counts = collections.Counter(record[key] for record in records)
        return [{'name': names[name], 'tasks': count} for name, count in counts.most_common()]
    assert len(records) == 9160
    assert len(categories) == 7 and len(scenarios) == 36 and len(domains) == 7
    assert all(sum(item['tasks'] for item in group) == len(records) for group in (categories, scenarios, domains))
    return {'categories': categories, 'scenarios': scenarios, 'domains': domains,
            'platforms': distribution('platform', platforms), 'languages': distribution('language', languages)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paper', type=Path)
    parser.add_argument('dataset', type=Path)
    args = parser.parse_args()
    output = Path(__file__).resolve().parents[1] / 'docs/data'
    tables = args.paper / 'tab/appendix'
    board = leaderboard(tables)
    data = {'leaderboard': board, 'benchmark': taxonomy(tables, args.dataset),
            'analysis': analysis_tables(tables.parent)}
    for name, content in data.items():
        (output / f'{name}.json').write_text(json.dumps(content, ensure_ascii=False, indent=2) + '\n')
    print('Exported ranking rows by GPU:', dict(collections.Counter(row['gpu'] for row in board['results'])))
    print('Rows by source:', dict(collections.Counter(row['source'] for row in board['results'])))


if __name__ == '__main__':
    main()
