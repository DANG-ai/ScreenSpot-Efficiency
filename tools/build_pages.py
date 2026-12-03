"""Write the five standalone GitHub Pages routes."""

import json
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'docs'
NAME = 'ScreenSpot-Efficiency'
SITE_URL = 'https://dang-ai.github.io/ScreenSpot-Efficiency/'
SITE_REVISION = '?v=t08-p95-gap'
FILM_REVISION = '?v=t06-wide'
BENCHMARK_LEAD = (
    'ScreenSpot-Efficiency (SS-E) is a GUI grounding efficiency benchmark of 9,160 tasks '
    'from real screen recordings, spanning 36 scenario types across diverse devices.'
)
PROJECT_RESOURCES = {
    'Paper': ('arxiv', 'https://arxiv.org/abs/2611.41659v1'),
    'Code': ('github', 'https://github.com/DANG-ai/ScreenSpot-Efficiency-Code'),
    'Hugging Face': ('huggingface', 'https://huggingface.co/datasets/DDAI-D/ScreenSpot-Efficiency'),
}
NAV = (
    ('benchmark', 'Benchmark', 'Task taxonomy, application domains, platforms, and UI languages.'),
    ('leaderboard', 'Leaderboard', 'H-GATE, Acc@Human, and latency on ScreenSpot-Efficiency and four other benchmarks.'),
    ('analysis', 'Analysis', 'How reasoning, zooming, visual-token budgets, and hardware change efficiency.'),
    ('samples', 'Samples', 'Screen recordings with their instructions and valid action windows.'),
)
COMPARISON_BENCHMARKS = (
    ('screenspot-pro', 'ScreenSpot-Pro'),
    ('screenspot-v2', 'ScreenSpot-v2'),
    ('osworld-g', 'OSWorld-G'),
    ('visualwebbench', 'VisualWebBench'),
)


CONTACT_EMAIL = 'dangchenhao@pjlab.org.cn'
INSTITUTIONS = (
    ('opendatalab', 'OpenDataLab'), ('sjtu', 'Shanghai Jiao Tong University'),
    ('tsinghua', 'Tsinghua University'),
)


def project_resource_buttons():
    buttons = []
    for label, (brand, url) in PROJECT_RESOURCES.items():
        content = (
            '<svg width="20" height="20" aria-hidden="true">'
            f'<use href="assets/logos/resource-marks.svg#{brand}"/></svg>{label}'
        )
        if url:
            buttons.append(f'<a class="resource-button resource-{brand}" href="{escape(url, quote=True)}">{content}</a>')
        else:
            buttons.append(
                f'<button type="button" class="resource-button" title="Coming soon" '
                f'aria-disabled="true" disabled>{content}</button>'
            )
    return '\n      '.join(buttons)


def hgate_comparison():
    board = json.loads((SITE / 'data/leaderboard.json').read_text())
    human = board['human']
    leaders = sorted(
        (row for row in board['results'] if row['gpu'] == 'H200'),
        key=lambda row: (-row['hgate'], row['model'].casefold()),
    )[:8]
    rows = []
    for row in [{'model': 'Human experts', 'hgate': human['hgate']}, *leaders]:
        name = escape(row['model'])
        score = row['hgate']
        mode = row.get('mode')
        detail = ''
        if mode and mode != 'Default':
            detail = f'<small>{escape(mode)}</small>'
        style = ' score-human' if row['model'] == 'Human experts' else ''
        rows.append(
            f'<div class="score-row{style}"><dt>{name}{detail}</dt><dd style="--score:{score}%">'
            f'<span class="score-fill" aria-hidden="true"></span><span class="score-label">{score:.1f}</span></dd></div>'
        )
    ticks = ''.join(f'<span style="--tick-position:{tick}%">{tick}</span>' for tick in (0, 25, 50, 75, 100))
    return f'''<figure class="score-figure reading" aria-labelledby="score-heading">
    <figcaption>
      <h3 id="score-heading">H-GATE on ScreenSpot-Efficiency</h3>
      <p>Human experts and the eight most efficient model configurations on an H200 GPU</p>
    </figcaption>
    <div class="score-comparison">
      <dl class="score-chart">{"".join(rows)}</dl>
      <div class="score-axis" aria-hidden="true">{ticks}</div>
    </div>
    <a class="full-leaderboard" href="leaderboard/">Full leaderboard →</a>
  </figure>'''


def home():
    benchmark_data = json.loads((SITE / 'data/benchmark.json').read_text())
    stats = (
        (f"{sum(item['tasks'] for item in benchmark_data['scenarios']):,}", 'Grounding tasks'),
        (len(benchmark_data['scenarios']), 'Scenario types'),
        (len(benchmark_data['platforms']), 'Platforms'),
        (11, 'Human experts'),
    )
    numbers = ''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for value, label in stats)
    module_index = '\n    '.join(
        f'<a class="explore-link" href="{slug}/">'
        f'<img src="assets/previews/{slug}.webp{SITE_REVISION}" width="800" height="500" loading="lazy" alt="">'
        f'<span class="explore-name">{name}</span><span class="explore-description">{description}</span></a>'
        for slug, name, description in NAV
    )
    return f'''<section class="paper-heading shell" aria-labelledby="paper-title">
  <h1 id="paper-title">Time to Ground: <span>Can GUI Grounding Match Human Efficiency?</span></h1>
  <div class="resource-links" role="group" aria-label="Project resources">
      {project_resource_buttons()}
  </div>
</section>
<div class="shell film-stage">
  <figure class="film" aria-label="ScreenSpot-Efficiency recordings and credits">
    <video id="intro-media" width="1920" height="800" autoplay muted loop playsinline preload="auto"
           poster="assets/media/intro-motion-2x-cover.webp{FILM_REVISION}" aria-hidden="true">
      <source media="(max-width: 767px) and (prefers-reduced-motion: no-preference)" src="assets/media/intro-motion-2x-narrow.mp4{FILM_REVISION}" type="video/mp4">
      <source media="(prefers-reduced-motion: no-preference)" src="assets/media/intro-motion-2x.mp4{FILM_REVISION}" type="video/mp4">
    </video>
    <picture id="intro-poster">
      <source media="(max-width: 767px) and (prefers-reduced-motion: reduce)" srcset="assets/media/intro-motion-2x-narrow-title.webp{FILM_REVISION}">
      <source media="(prefers-reduced-motion: reduce)" srcset="assets/media/intro-motion-2x-title.webp{FILM_REVISION}">
      <source media="(max-width: 767px)" srcset="assets/media/intro-motion-2x-narrow-cover.webp{FILM_REVISION}">
      <img width="1920" height="800" src="assets/media/intro-motion-2x-cover.webp{FILM_REVISION}" fetchpriority="high"
           alt="ScreenSpot-Efficiency recordings widen into a mosaic of benchmark interfaces. The closing frame credits OpenDataLab, Shanghai Jiao Tong University and Tsinghua University.">
    </picture>
    <button class="film-toggle" id="intro-toggle" type="button" aria-controls="intro-media"
            aria-label="Play benchmark film" hidden>
      <svg class="play-icon" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3v10l8-5z"/></svg>
      <svg class="pause-icon" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 3h3v10H4zm5 0h3v10H9z"/></svg>
    </button>
  </figure>
</div>
<div class="paper-intro shell">
  <section class="intro-section" aria-labelledby="motivation">
    <h2 id="motivation">Motivation</h2>
    <p class="reading">GUI tasks require repeated visual grounding, whose efficiency is key to completion time. Efficiency relative to humans therefore matters for agents’ practical value and adoption. High-performing agents often pursue accuracy through extended reasoning, zooming, and cropping at substantial latency costs, yet this trade-off lacks systematic human-referenced evaluation.</p>
  </section>
  <section class="intro-section" aria-labelledby="benchmark-summary">
    <h2 id="benchmark-summary">ScreenSpot-Efficiency</h2>
    <p class="reading">{BENCHMARK_LEAD} Its tasks cover routine grounding for fast localization in common operations and time-sensitive grounding for timely responses to interface changes and other participants’ actions. Every task is annotated with the mean completion time of 11 human experts.</p>
    <dl class="headline-numbers">{numbers}</dl>
    <figure class="paper-figure">
      <img src="assets/figures/benchmark_overview.webp" width="2320" height="1312" loading="lazy"
           alt="Eight example tasks illustrate four routine operations and four time-sensitive scenarios, with screen crops, targets, and valid action intervals.">
      <figcaption><strong>Overview of ScreenSpot-Efficiency.</strong> (a) Routine grounding covers common operations that humans can complete quickly without strict timing constraints. (b) Time-sensitive grounding requires responses to interface changes and other participants’ actions within valid action windows.</figcaption>
    </figure>
  </section>
  <section class="intro-section" aria-labelledby="metric">
    <h2 id="metric">H-GATE</h2>
    <p class="reading">Human-referenced Grounding Accuracy–Time Efficiency (H-GATE) jointly scores correctness and latency against per-task human references and averages over the full task set, including failures. On its 0–100 scale, 66.67 corresponds to completing every task correctly in its annotated time, and 33.33 is the point where credit for correct completions offsets failed-attempt time penalties.</p>
    <div class="reading">
      <div class="equations">
        <math display="block">
          <msub><mi mathvariant="normal">u</mi><mi mathvariant="normal">i</mi></msub><mo>=</mo><msub><mi mathvariant="normal">c</mi><mi mathvariant="normal">i</mi></msub><mo>+</mo><msub><mi mathvariant="normal">B</mi><mi mathvariant="normal">i</mi></msub>
          <mo>=</mo><msub><mi mathvariant="normal">c</mi><mi mathvariant="normal">i</mi></msub><mo>+</mo><mfrac>
            <mrow><msub><mi mathvariant="normal">c</mi><mi mathvariant="normal">i</mi></msub><msub><mi mathvariant="normal">h</mi><mi mathvariant="normal">i</mi></msub><mo>−</mo><msub><mi mathvariant="normal">t</mi><mi mathvariant="normal">i</mi></msub></mrow>
            <mrow><msub><mi mathvariant="normal">h</mi><mi mathvariant="normal">i</mi></msub><mo>+</mo><msub><mi mathvariant="normal">t</mi><mi mathvariant="normal">i</mi></msub></mrow>
          </mfrac>
        </math>
        <math display="block">
          <mtext>H-GATE</mtext><mo>=</mo><mfrac><mn>100</mn><mrow><mn>3</mn><mi mathvariant="normal">N</mi></mrow></mfrac>
          <munderover>
            <mo>∑</mo>
            <mrow><mspace height="3px"/><mi mathvariant="normal">i</mi><mo>=</mo><mn>1</mn></mrow>
            <mrow><mi mathvariant="normal">N</mi><mspace depth="3px"/></mrow>
          </munderover>
          <mo>(</mo><msub><mi mathvariant="normal">u</mi><mi mathvariant="normal">i</mi></msub><mo>+</mo><mn>1</mn><mo>)</mo>
        </math>
      </div>
      <p class="equation-key"><span><var>c</var><sub>i</sub> correctness ·</span> <span><var>t</var><sub>i</sub> model latency ·</span> <span><var>h</var><sub>i</sub> expert reference time ·</span> <span><var>N</var> tasks</span></p>
    </div>
    {hgate_comparison()}
  </section>
</div>
<section class="explore shell" aria-labelledby="explore-title">
  <h2 id="explore-title">Explore</h2>
  <nav class="explore-grid" aria-label="Benchmark sections">
    {module_index}
  </nav>
</section>'''


def benchmark():
    return '''<section class="page-heading shell">
  <h1>Benchmark</h1>
  <p class="page-subtitle">9,160 grounding tasks from real screen recordings, spanning 36 scenario types across everyday activities.</p>
</section>
<section class="shell benchmark-page">
  <figure class="paper-figure benchmark-stats">
    <img src="../assets/figures/benchmark_stats.svg" width="588" height="638"
         alt="A sunburst shows 9,160 tasks divided into two grounding modes, seven categories, and 36 scenario types. The legend gives the mode and category totals.">
    <figcaption>Task distribution in ScreenSpot-Efficiency. From inner to outer, the rings represent two grounding modes, seven task categories, and 36 scenario types.</figcaption>
  </figure>
  <section class="benchmark-construction" aria-labelledby="construction-title">
    <h2 id="construction-title">Construction</h2>
    <figure class="paper-figure">
      <img src="../assets/figures/human_annotation.webp" width="2320" height="998" loading="lazy"
           alt="Five panels illustrate scenario design, screen recording, spatiotemporal annotation, peer review, and revision supported by AI checks.">
      <figcaption><strong>Construction and annotation of ScreenSpot-Efficiency</strong>. (A–C) We design scenarios, collect screen recordings, and annotate instructions, spatial targets, and valid time intervals. (D–E) Peer review and revision, supported by AI checks, produce a final set of 9,160 tasks, each verified by human reviewers.</figcaption>
    </figure>
  </section>
  <section class="benchmark-taxonomy" aria-labelledby="taxonomy-title">
    <h2 id="taxonomy-title">Scenario taxonomy</h2>
    <table class="taxonomy-table">
      <thead><tr><th scope="col" class="taxonomy-id">ID</th><th scope="col">Scenario</th><th scope="col">Definition</th><th scope="col"><span class="taxonomy-task-label">Tasks</span></th></tr></thead>
    </table>
  </section>
  <div class="benchmark-distributions">
    <section><h2>Application domains</h2><ul id="domain-distribution"></ul></section>
    <section><h2>Platforms</h2><ul id="platform-distribution"></ul></section>
    <section><h2>UI languages</h2><ul id="language-distribution"></ul></section>
  </div>
</section>'''


def comparison_description(name):
    return f'Human-referenced efficiency results on {name}, using the expert completion times annotated in this work.'


def other_benchmarks():
    cards = []
    for slug, name in COMPARISON_BENCHMARKS:
        board = json.loads((SITE / f'data/leaderboard-{slug}.json').read_text())
        best = min((row for row in board['results'] if row['gpu'] == 'H200'),
                   key=lambda row: (-row['hgate'], row['model'].casefold()))
        comparison = []
        for label, score, kind in [('Human experts', board['human']['hgate'], 'human'),
                                   ('Best model', best['hgate'], 'model')]:
            comparison.append(
                f'<span class="benchmark-score-label">{label}</span>'
                f'<span class="benchmark-score-track" aria-hidden="true">'
                f'<span class="benchmark-score-fill {kind}" style="--score:{score}%"></span></span>'
                f'<span class="benchmark-score-value {kind}">{score:.1f}</span>'
            )
        cards.append(f'''<a class="benchmark-ranking-card" href="{slug}/">
      <h3>{name}</h3>
      <div class="benchmark-score-comparison" role="group" aria-label="H-GATE on H200, from 0 to 100">
        {''.join(comparison)}
      </div>
      <p class="benchmark-best-model">{escape(best['model'])}</p>
      <span class="benchmark-ranking-link">View leaderboard →</span>
    </a>''')
    card_links = '\n    '.join(cards)
    return f'''<section class="shell other-benchmarks" id="other-benchmarks" aria-labelledby="other-benchmarks-heading">
  <h2 id="other-benchmarks-heading">Other benchmarks</h2>
  <p>Every task in these four benchmarks is also annotated with human expert completion times, so the same metrics apply.</p>
  <div class="other-benchmarks-grid">
    {card_links}
  </div>
</section>'''


def leaderboard(name=NAME, slug=''):
    board = f'leaderboard-{slug}' if slug else 'leaderboard'
    filename = f'{slug or "screenspot-efficiency"}-results.csv'
    intro = 'Ranked by H-GATE. Latency depends on hardware, so compare configurations within one GPU.'
    top_link = ''
    below_subtitle = '<p class="ranking-section-link"><a href="#other-benchmarks">Results on four other benchmarks ↓</a></p>'
    if slug:
        intro = comparison_description(name)
        top_link = f'  <p class="ranking-back"><a href="../">← {NAME} Leaderboard</a></p>\n'
        links = []
        for option, label in COMPARISON_BENCHMARKS:
            current = ' aria-current="page"' if option == slug else ''
            links.append(f'<a href="../{option}/"{current}>{label}</a>')
        below_subtitle = f'<nav class="ranking-benchmark-nav" aria-label="Other benchmarks">{"".join(links)}</nav>'
    return f'''<section class="page-heading shell">
{top_link}  <h1>{name} Leaderboard</h1>
  <p class="page-subtitle">{intro}</p>
  {below_subtitle}
</section>
<section class="shell results-board" data-board="{board}" aria-label="{name} results">
  <form id="board-filters" class="ranking-filters">
    <div id="gpu-switch" class="text-switch" role="group" aria-label="GPU"></div>
    <div class="ranking-filter-row">
      <label class="ranking-search"><span class="sr-only">Search models</span><input type="search" id="model-search" placeholder="Search models"></label>
      <div class="ranking-selectors">
        <label class="ranking-select"><span class="sr-only">Model family</span><select id="family"></select><span class="ranking-select-width" aria-hidden="true"></span></label>
        <label class="ranking-select"><span class="sr-only">Inference mode</span><select id="mode"></select><span class="ranking-select-width" aria-hidden="true"></span></label>
      </div>
      <div class="ranking-tools"><p id="board-summary" aria-live="polite"></p>
        <button class="text-control" id="reset" type="reset" hidden>Reset</button>
        <a id="export" download="{filename}">Download CSV</a>
      </div>
    </div>
  </form>
  <div class="ranking-table-scroll" tabindex="0" role="region" aria-label="Scrollable leaderboard">
    <table class="ranking-table">
      <caption class="sr-only">{name} results by model, GPU and inference setting</caption>
      <thead id="board-header"><tr id="board-head"></tr></thead>
      <tbody id="board-body"></tbody>
    </table>
  </div>
  <div class="ranking-paging">
    <label>Rows <select id="page-size"><option>25</option><option selected>50</option><option>100</option><option value="all">All</option></select></label>
    <div><button class="text-control" id="previous" type="button">Previous</button>
      <span id="page-position" aria-live="polite"></span>
      <button class="text-control" id="next" type="button">Next</button></div>
  </div>
  <section class="ranking-definitions" aria-label="Metric definitions">
    <dl>
      <div><dt>H-GATE</dt><dd>Efficiency on a 0–100 scale. Combines correctness and latency relative to each task’s expert time, including failed attempts.</dd></div>
      <div><dt>Acc@Human</dt><dd>Percentage of all tasks completed correctly within their expert reference time.</dd></div>
      <div><dt>Mean / P95</dt><dd>Mean and 95th-percentile grounding latency in seconds over all attempts.</dd></div>
    </dl>
  </section>
</section>{other_benchmarks() if not slug else ''}'''


def analysis():
    def comparison_row(model, *values):
        cells = []
        for value in values:
            whole, fraction = value.split('.')
            cells.append(
                f'<td aria-label="{value}"><span class="decimal-value" aria-hidden="true">'
                f'<span>{whole}</span><span>.{fraction}</span></span></td>'
            )
        return f'<tr><th scope="row">{model}</th>{"".join(cells)}</tr>'

    return f'''<section class="page-heading shell">
  <h1>Analysis</h1>
  <p class="page-subtitle">What ScreenSpot-Efficiency reveals about temporal validity, inference strategies, and the choice of hardware.</p>
</section>
<div class="analysis-layout shell">
  <nav class="analysis-nav" aria-label="On this page">
    <a href="#human">Human comparison</a>
    <a href="#inference">Inference strategies</a>
    <a href="#metric">H-GATE diagnostics</a>
    <a href="#hardware">Hardware</a>
  </nav>
  <article class="analysis-article">
    <section class="research-section" id="human">
      <div class="research-prose">
        <h2>Accuracy drops when timing counts.</h2>
        <p>The strongest H200 result reported for ScreenSpot-Efficiency reaches 42.2% accuracy and 43.0 H-GATE. The human reference is 99.0% accuracy and 66.2 H-GATE.</p>
        <p>For every model configuration shown in the main results table, imposing the valid action window reduces spatial accuracy by 5.5–14.3 percentage points.</p>
      </div>
      <figure class="research-figure" id="accuracy-plot">
        <h3>Accuracy and mean latency on H200</h3>
      </figure>
      <figure class="research-figure" id="temporal-plot">
        <h3>Spatial localization and full accuracy</h3>
        <figcaption>Configurations are from the main results table.</figcaption>
      </figure>
    </section>
    <section class="research-section" id="inference">
      <div class="research-prose">
        <h2>Extra computation can miss the window.</h2>
        <p>Extended reasoning usually lowered efficiency. Zooming improved full accuracy in all nine H200 comparisons, while H-GATE fell by 1.23–5.52 points.</p>
        <p>Moderate visual-token reductions improved H-GATE in two of the four complete sweeps. In some settings, lower budgets increased latency, and aggressive reductions lowered accuracy sharply.</p>
      </div>
      <figure class="research-figure" id="zoom-plot">
        <h3>H-GATE changes from default to zoom-in</h3>
        <figcaption>Each arrow starts at the default configuration and ends at the zoom-in result on H200.</figcaption>
      </figure>
      <div class="research-figure" aria-labelledby="budget-heading">
        <h3 id="budget-heading">H-GATE across visual-token budgets</h3>
        <div class="research-multiples budget-multiples" id="budget-plots"></div>
      </div>
    </section>
    <section class="research-section" id="metric">
      <div class="research-prose">
        <h2>Similar means can hide different outcomes.</h2>
        <p>Holo2-4B-T and OpenCUA-72B both score near 18% accuracy and average roughly 3.2 seconds. They correctly complete 16.38% and 2.45% of tasks within expert time, respectively.</p>
        <p>Across 51 H200 configurations, replacing the per-task reference with its benchmark mean reverses 18 of 1,275 pairwise orderings. Omitting time spent on failures reverses 128.</p>
      </div>
      <div class="research-figure">
        <h3>Two configurations with similar overall accuracy</h3>
        <table class="research-table">
          <thead><tr><th scope="col">Model</th><th scope="col">Acc (%)</th><th scope="col">Mean (s)</th><th scope="col">Acc@Human (%)</th><th scope="col">H-GATE</th></tr></thead>
          <tbody>
            {comparison_row('Holo2-4B-T', '18.0', '3.32', '16.38', '33.5')}
            {comparison_row('OpenCUA-72B', '18.2', '3.14', '2.45', '23.3')}
          </tbody>
        </table>
      </div>
    </section>
    <section class="research-section" id="hardware">
      <div class="research-prose">
        <h2>The best configuration depends on the GPU.</h2>
        <p>UI-Venus-1.5-8B has nearly unchanged spatial accuracy across three RTX generations, while mean latency falls from 6.44 to 1.37 seconds and H-GATE rises from 21.2 to 36.0.</p>
        <p>On the tested H200 deployment, Qwen3.5-397B-A17B reaches greater efficiency than the dense 27B variant, with 43.0 vs. 35.1 H-GATE and 1.45 vs. 1.86 seconds mean latency.</p>
      </div>
      <div class="research-figure" aria-labelledby="gpu-heading">
        <h3 id="gpu-heading">UI-Venus-1.5-8B across three RTX generations</h3>
        <div class="research-multiples gpu-multiples" id="hardware-plots"></div>
      </div>
    </section>
    <section class="research-notes" aria-labelledby="further-title">
      <h2 id="further-title">Additional findings</h2>
      <div>
        <section><h3>Observation and waiting</h3><p>On 80 send-after-upload tasks, explicit waiting raises UI-Venus-2-9B accuracy from 0% to 48.8% and H-GATE from 30.2 to 46.3. On 390 tasks with valid windows of at most three seconds that begin at clip onset, enabling waiting changes accuracy by at most 0.7 points.</p></section>
        <section><h3>Specialized post-training</h3><p>On H200, UI-Venus-2-9B improves ScreenSpot-Efficiency accuracy by 11.6 points and H-GATE by 5.1 points over its Qwen3.5-9B initialization. On some simpler benchmarks, higher accuracy coincides with lower H-GATE.</p></section>
        <section><h3>Human preference and metric choice</h3><p>On 200 random comparisons, H-GATE agrees with the majority judgment in 84.0% of cases, compared with 77.0% for mean latency and 60.75% for accuracy. These figures apply to the sampled judgments and configurations.</p></section>
      </div>
    </section>
  </article>
</div>'''


def samples():
    return '''<section class="page-heading shell">
  <h1>Samples</h1>
  <p class="page-subtitle">Watch representative ScreenSpot-Efficiency recordings and inspect when each target is valid.</p>
</section>
<section class="shell samples-page" aria-label="ScreenSpot-Efficiency samples">
  <div id="sample-feature" class="sample-feature grid" hidden>
    <div class="sample-feature-media">
      <video id="sample-player" playsinline muted preload="metadata" aria-hidden="true"></video>
      <button class="sample-play-surface" id="sample-play-toggle" type="button" aria-controls="sample-player" aria-label="Play sample recording">
        <span class="sample-play-icon" aria-hidden="true"><svg viewBox="0 0 56 56" width="56" height="56"><circle cx="28" cy="28" r="27.25" stroke="currentColor" stroke-width="1.5" fill="none"/><path d="M24 21l11 7-11 7z" fill="currentColor"/></svg></span>
      </button>
    </div>
    <div id="sample-player-timeline" class="sample-explorer-timeline"></div>
    <div class="sample-feature-info">
      <div class="sample-feature-details">
        <p class="sample-feature-instruction" id="sample-instruction" aria-live="polite"></p>
        <dl class="sample-feature-metadata">
          <div><dt>Scenario</dt><dd id="sample-scenario"></dd></div>
          <div><dt>Platform</dt><dd id="sample-platform"></dd></div>
          <div><dt>UI language</dt><dd id="sample-language"></dd></div>
          <div><dt>Expert mean</dt><dd id="sample-expert"></dd></div>
          <div><dt>Grounding mode</dt><dd id="sample-grounding"></dd></div>
          <div><dt>Valid window</dt><dd id="sample-valid"></dd></div>
          <div><dt>Clip length</dt><dd id="sample-length"></dd></div>
        </dl>
      </div>
      <nav class="sample-neighbors" aria-label="Adjacent samples">
        <a id="sample-previous">← Previous</a><a id="sample-next">Next →</a>
      </nav>
    </div>
  </div>
  <div class="sample-filter-switches">
    <div id="sample-modes" class="text-switch" role="group" aria-label="Grounding mode"></div>
    <div id="sample-platforms" class="text-switch" role="group" aria-label="Platform"></div>
  </div>
  <p id="sample-count" class="sr-only" aria-live="polite"></p>
  <div id="sample-gallery" class="sample-gallery"></div>
</section>'''


def page(route, title, content, description=BENCHMARK_LEAD):
    root = '../' * (route.count('/') + 1) if route else './'
    section = route.split('/')[0]
    description = escape(description, quote=True)
    current_page = ' aria-current="page"'
    links = ''.join(
        f'<a href="{root}{slug}/"{current_page if slug == section else ""}>{label}</a>'
        for slug, label, _ in NAV
    )
    script = {
        '': 'home.js', 'benchmark': 'benchmark.js', 'leaderboard': 'leaderboard.js', 'analysis': 'analysis.js', 'samples': 'samples.js',
    }.get(section)
    style_version = SITE_REVISION if route else "?v=resource-colors"
    asset_version = SITE_REVISION
    javascript = f'  <script type="module" src="{root}assets/{script}{asset_version}"></script>\n' if script else ''
    full_title = f'{title} · {NAME}'
    page_url = SITE_URL + (f'{route}/' if route else '')
    preload = (
        f'  <link rel="preload" href="{root}assets/fonts/mona-sans.woff2" '
        'as="font" type="font/woff2" crossorigin>\n'
    ) if not route else ''
    logos = ''.join(
        f'<span class="footer-institution"><img src="{root}assets/logos/{key}.png" alt="{name if key == "opendatalab" else ""}">'
        f'{name if key != "opendatalab" else ""}</span>'
        for key, name in INSTITUTIONS
    )
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{description}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{page_url}">
  <meta property="og:image" content="{SITE_URL}assets/social-preview.png{FILM_REVISION}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <title>{full_title}</title>
  <link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
{preload}  <link rel="stylesheet" href="{root}assets/site.css{style_version}">
{javascript}</head>
<body>
<a href="#main" class="skip-link">Skip to content</a>
<header class="site-header">
  <div class="shell header-inner">
    <a class="wordmark" href="{root}" aria-label="ScreenSpot-Efficiency home">{NAME}</a>
    <nav class="main-nav" aria-label="Main navigation">{links}</nav>
  </div>
</header>
<main id="main" tabindex="-1">{content}</main>
<footer class="site-footer">
  <div class="shell footer-inner">
    <div class="footer-institutions">{logos}</div>
    <p class="footer-contact">Contact us: <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
  </div>
</footer>
</body>
</html>
'''


def main():
    entries = [
        ('', 'Time to Ground', home),
        ('benchmark', 'Benchmark', benchmark),
        ('leaderboard', 'Leaderboard', leaderboard),
        ('analysis', 'Analysis', analysis),
        ('samples', 'Samples', samples),
    ]
    for route, title, content in entries:
        (SITE / route).mkdir(parents=True, exist_ok=True)
        (SITE / route / 'index.html').write_text(page(route, title, content()), encoding='utf-8')
    for slug, name in COMPARISON_BENCHMARKS:
        route = f'leaderboard/{slug}'
        (SITE / route).mkdir(parents=True, exist_ok=True)
        markup = page(route, f'{name} Leaderboard', leaderboard(name, slug), comparison_description(name))
        (SITE / route / 'index.html').write_text(markup, encoding='utf-8')
    (SITE / '.nojekyll').touch()


if __name__ == '__main__':
    main()
