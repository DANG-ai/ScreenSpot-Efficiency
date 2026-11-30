"""Write the five standalone GitHub Pages routes."""

import json
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'docs'
NAME = 'ScreenSpot-Efficiency'
REPO = 'https://github.com/DANG-ai/ScreenSpot-Efficiency'
SITE_URL = 'https://dang-ai.github.io/ScreenSpot-Efficiency/'
SITE_REVISION = '?v=t04-final'
FILM_REVISION = '?v=t03-endcard'
BENCHMARK_LEAD = (
    'ScreenSpot-Efficiency (SS-E) is a GUI grounding efficiency benchmark of 9,160 tasks '
    'from real screen recordings, spanning 36 scenario types across diverse devices.'
)
PROJECT_RESOURCES = {
    'Paper': ('arxiv', None),
    'Code': ('github', None),
    'Hugging Face': ('huggingface', None),
}
NAV = (
    ('benchmark', 'Benchmark', 'Task taxonomy, application domains, platforms, and UI languages.'),
    ('leaderboard', 'Leaderboard', 'H-GATE, accuracy, and latency on ScreenSpot-Efficiency across seven GPU types.'),
    ('analysis', 'Analysis', 'How reasoning, zooming, visual-token budgets, and hardware change efficiency.'),
    ('samples', 'Samples', 'Screen recordings with their instructions and valid action windows.'),
)


# Source: cvpr/arxiv_latex/frontpage.tex. Keep author order and affiliation marks.
AUTHORS = (
    ('Chenhao Dang', '1,2'), ('Jiahe Song', '1,2'), ('Tonghan Wang', '3'),
    ('Xiaoce Wang', '3,*'), ('Li Meng', '4,*'), ('Chuang Wang', '1,2'),
    ('Hengrui Kang', '1,2'), ('Zhutao Lv', '5'), ('Junyan Ye', '5'),
    ('Conghui He', '2,†'), ('Weijia Li', '3,2,†'),
)
AFFILIATIONS = (
    'Shanghai Jiao Tong University', 'Shanghai Artificial Intelligence Laboratory',
    'Tsinghua University', 'Sichuan Agricultural University', 'Sun Yat-sen University',
)
CONTACTS = ('dangchenhao@pjlab.org.cn', 'liweijia@sz.tsinghua.edu.cn')
INSTITUTIONS = (
    ('opendatalab', 'OpenDataLab'), ('sjtu', 'Shanghai Jiao Tong University'),
    ('tsinghua', 'Tsinghua University'),
)


def project_resource_buttons():
    buttons = []
    for label, (brand, url) in PROJECT_RESOURCES.items():
        content = (
            '<svg width="16" height="16" aria-hidden="true">'
            f'<use href="assets/logos/resources.svg#{brand}"/></svg>{label}'
        )
        if url:
            buttons.append(f'<a class="resource-button" href="{escape(url, quote=True)}">{content}</a>')
        else:
            buttons.append(
                f'<button type="button" class="resource-button" title="Coming soon" '
                f'aria-disabled="true" disabled>{content}</button>'
            )
    return '\n      '.join(buttons)


def paper_metadata():
    authors = ' '.join(f'<span>{name}<sup>{mark}</sup></span>' for name, mark in AUTHORS)
    affiliations = ' '.join(
        f'<span><sup>{number}</sup>{name}</span>' for number, name in enumerate(AFFILIATIONS, 1)
    )
    return f'''<div class="paper-metadata">
      <p class="paper-authors">{authors}</p>
      <p class="paper-affiliations">{affiliations}</p>
      <p class="paper-notes"><span><sup>*</sup>Equal contribution</span> <span><sup>†</sup>Corresponding authors</span></p>
      <div class="resource-links" role="group" aria-label="Project resources">
        {project_resource_buttons()}
      </div>
    </div>'''


def sample_excerpt(sample, label):
    sample_id = sample['id']
    duration = sample['duration']
    expert = sample['expert']
    instruction = escape(sample['instruction'])
    action_windows = ''.join(
        f'<rect class="valid-window" x="{start / duration:.4%}" y="29" '
        f'width="{(end - start) / duration:.4%}" height="6"/>'
        for start, end in sample['windows']
    )
    timing = ', '.join(f'{start:.2f} to {end:.2f}' for start, end in sample['windows'])
    start, end = sample['windows'][0]
    window_label = 'No time limit' if start == 0 and end == duration else f'Valid {start:.2f}–{end:.2f} s'
    window_center = (start + end) / (2 * duration)
    return f'''<figure class="home-sample">
      <p class="sample-kind">{label}</p>
      <div class="sample-recording">
        <video muted loop playsinline preload="none" data-poster="assets/media/{sample_id}.jpg"
               data-src="assets/media/{sample_id}.mp4" aria-label="{label} screen recording"></video>
      </div>
      <figcaption>
        <p>{instruction}</p>
        <svg class="home-timeline" height="60" role="img"
             aria-label="Valid action window: {timing} seconds. Expert mean completion time: {expert:.2f} seconds.">
          <rect class="timeline-track" y="29" width="100%" height="6"/>
          {action_windows}
          <line class="timeline-expert" x1="{expert / duration:.4%}" y1="23" x2="{expert / duration:.4%}" y2="37"/>
          <text x="{expert / duration:.4%}" y="16" text-anchor="middle">Expert {expert:.2f} s</text>
          <line class="timeline-head" x1="0.5" y1="26" x2="0.5" y2="37"/>
          <text class="timeline-label" x="0" y="54">0.0 s</text>
          <text class="timeline-label" x="{window_center:.4%}" y="54" text-anchor="middle" data-center="{window_center:.6f}">{window_label}</text>
          <text class="timeline-label" x="100%" y="54" text-anchor="end">{duration:.1f} s</text>
        </svg>
      </figcaption>
    </figure>'''


def home():
    benchmark_data = json.loads((SITE / 'data/benchmark.json').read_text())
    samples = {item['id']: item for item in json.loads((SITE / 'data/samples.json').read_text())}
    leaderboard_data = json.loads((SITE / 'data/leaderboard.json').read_text())
    configuration_count = sum(row['gpu'] == 'H200' for row in leaderboard_data['results'])
    stats = (
        (f"{sum(item['tasks'] for item in benchmark_data['scenarios']):,}", 'Grounding tasks'),
        (len(benchmark_data['scenarios']), 'Scenario types'),
        (len(benchmark_data['platforms']), 'Platforms'),
        (11, 'Human experts'),
    )
    numbers = ''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for value, label in stats)
    sample_pair = sample_excerpt(samples['1995'], 'Routine grounding') + sample_excerpt(
        samples['0283'], 'Time-sensitive grounding'
    )
    module_index = '\n  '.join(
        f'<a class="index-row grid" href="{slug}/"><span class="index-name">{name}</span>'
        f'<span class="index-summary">{description}</span><span class="index-arrow" aria-hidden="true">→</span></a>'
        for slug, name, description in NAV
    )
    return f'''<section class="paper-heading shell grid" aria-labelledby="paper-title">
  <div class="paper-heading-text">
    <h1 id="paper-title">Time to Ground</h1>
    <p>Can GUI Grounding Match Human Efficiency?</p>
  </div>
  {paper_metadata()}
</section>
<section class="film-stage" aria-label="ScreenSpot-Efficiency recordings and results">
  <div class="shell">
    <figure class="film">
      <video id="intro-media" width="1920" height="1200" autoplay muted loop playsinline preload="auto"
             poster="assets/media/intro-motion-2x-cover.webp{FILM_REVISION}" aria-hidden="true">
        <source media="(max-width: 767px) and (prefers-reduced-motion: no-preference)" src="assets/media/intro-motion-2x-narrow.mp4{FILM_REVISION}" type="video/mp4">
        <source media="(prefers-reduced-motion: no-preference)" src="assets/media/intro-motion-2x.mp4{FILM_REVISION}" type="video/mp4">
      </video>
      <picture id="intro-poster">
        <source media="(prefers-reduced-motion: reduce)" srcset="assets/media/intro-motion-2x-title.webp{FILM_REVISION}">
        <img width="1920" height="1200" src="assets/media/intro-motion-2x-cover.webp{FILM_REVISION}" fetchpriority="high"
             alt="Four ScreenSpot-Efficiency recordings widen into a mosaic of benchmark interfaces. The closing frame credits OpenDataLab, Shanghai Jiao Tong University and Tsinghua University.">
      </picture>
      <button class="film-toggle" id="intro-toggle" type="button" aria-controls="intro-media"
              aria-label="Play benchmark film" hidden>
        <svg class="play-icon" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3v10l8-5z"/></svg>
        <svg class="pause-icon" width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M4 3h3v10H4zm5 0h3v10H9z"/></svg>
      </button>
    </figure>
    <div class="gap-ruler grid">
      <div class="ruler-caption">
        <h2>H-GATE on ScreenSpot-Efficiency</h2>
        <p>{configuration_count} model configurations on H200</p>
      </div>
      <div class="ruler-chart" id="gap-chart">
        <svg id="gap-plot" width="100%" role="img" aria-label="On H200, the leading model reaches {max(row['hgate'] for row in leaderboard_data['results'] if row['gpu'] == 'H200'):.1f} H-GATE compared with {leaderboard_data['human']['hgate']:.1f} for human experts."></svg>
        <div id="gap-targets" class="ruler-targets" role="group" aria-label="H-GATE scores. Use arrow keys to move between scores."></div>
        <output id="gap-detail" class="ruler-detail" aria-hidden="true" hidden></output>
      </div>
    </div>
  </div>
</section>
<div class="paper-intro shell">
  <section class="intro-row grid" aria-labelledby="motivation">
    <h2 id="motivation">Motivation</h2>
    <div class="intro-prose">
      <p class="lead">GUI tasks require repeated visual grounding, whose efficiency is key to completion time. Efficiency relative to humans therefore matters for agents’ practical value and adoption.</p>
      <p>High-performing agents often pursue accuracy through extended reasoning, zooming, and cropping at substantial latency costs, yet this trade-off lacks systematic human-referenced evaluation.</p>
    </div>
  </section>
  <section class="intro-row grid" aria-labelledby="benchmark-summary">
    <h2 id="benchmark-summary">Benchmark</h2>
    <div class="intro-prose">
      <p class="lead">{BENCHMARK_LEAD}</p>
      <p>Its tasks cover routine grounding for fast localization in common operations and time-sensitive grounding for timely responses to interface changes and other participants’ actions. Every task is annotated with the mean completion time of 11 human experts.</p>
      <dl class="headline-numbers">{numbers}</dl>
      <div class="sample-pair">{sample_pair}</div>
    </div>
  </section>
  <section class="intro-row grid" aria-labelledby="metric">
    <h2 id="metric">Metric</h2>
    <div class="intro-prose">
      <p class="lead">Human-referenced Grounding Accuracy–Time Efficiency (H-GATE) jointly scores correctness and latency against per-task human references and averages over the full task set, including failures.</p>
      <p>On its 0–100 scale, 66.67 corresponds to completing every task correctly in its annotated time, and 33.33 is the point where credit for correct completions offsets failed-attempt time penalties.</p>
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
  </section>
</div>
<nav class="module-index shell" aria-label="Benchmark sections">
  {module_index}
</nav>'''


def benchmark():
    return '''<section class="page-heading shell">
  <h1>Benchmark</h1>
  <p class="page-subtitle">9,160 grounding tasks from real screen recordings, spanning 36 scenario types across everyday activities.</p>
</section>
<section class="shell benchmark-page">
  <figure class="taxonomy-figure">
    <div class="taxonomy-chart" id="taxonomy-chart">
      <svg id="taxonomy-plot" width="100%" height="144" role="img"></svg>
      <div id="taxonomy-targets" class="taxonomy-targets" role="group" aria-label="Task taxonomy. Use arrow keys to move between segments."></div>
    </div>
    <figcaption id="taxonomy-caption" aria-live="polite"></figcaption>
  </figure>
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


def leaderboard():
    return '''<section class="page-heading shell">
  <h1>ScreenSpot-Efficiency Leaderboard</h1>
  <p class="page-subtitle">Ranked by H-GATE. Latency depends on hardware, so compare configurations within one GPU.</p>
</section>
<section class="shell results-board" aria-label="ScreenSpot-Efficiency results">
  <div class="gap-ruler ruler-light grid">
    <div class="ruler-caption">
      <h2>H-GATE on ScreenSpot-Efficiency</h2>
      <p id="gap-context"></p>
    </div>
    <div class="ruler-chart" id="gap-chart">
      <svg width="100%" role="img" id="gap-plot"></svg>
      <div class="ruler-targets" role="group" aria-label="H-GATE scores. Use arrow keys to move between scores."></div>
      <output class="ruler-detail" aria-hidden="true" hidden></output>
    </div>
  </div>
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
        <a id="export" download="screenspot-efficiency-results.csv">Download CSV</a>
      </div>
    </div>
  </form>
  <div class="ranking-table-scroll" tabindex="0" role="region" aria-label="Scrollable leaderboard">
    <table class="ranking-table">
      <caption class="sr-only">ScreenSpot-Efficiency results by model, GPU and inference setting</caption>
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
      <div><dt>Acc / Acc-S</dt><dd>Full spatiotemporal accuracy / accuracy based on spatial localization alone, in percent.</dd></div>
      <div><dt>Acc@Human</dt><dd>Percentage of all tasks completed correctly within their expert reference time.</dd></div>
      <div><dt>Mean / P95</dt><dd>Mean and 95th-percentile grounding latency in seconds over all attempts.</dd></div>
    </dl>
  </section>
</section>'''


def analysis():
    return '''<section class="page-heading shell">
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
            <tr><th scope="row">Holo2-4B-T</th><td><span class="decimal-value"><span>18</span><span>.0</span></span></td><td><span class="decimal-value"><span>3</span><span>.32</span></span></td><td><span class="decimal-value"><span>16</span><span>.38</span></span></td><td><span class="decimal-value"><span>33</span><span>.5</span></span></td></tr>
            <tr><th scope="row">OpenCUA-72B</th><td><span class="decimal-value"><span>18</span><span>.2</span></span></td><td><span class="decimal-value"><span>3</span><span>.14</span></span></td><td><span class="decimal-value"><span>2</span><span>.45</span></span></td><td><span class="decimal-value"><span>23</span><span>.3</span></span></td></tr>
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


def page(route, title, content):
    root = './' if route == '' else '../'
    current_page = ' aria-current="page"'
    links = ''.join(
        f'<a href="{root}{slug}/"{current_page if slug == route else ""}>{label}</a>'
        for slug, label, _ in NAV
    )
    script = {
        '': 'home.js', 'benchmark': 'benchmark.js', 'leaderboard': 'leaderboard.js', 'analysis': 'analysis.js', 'samples': 'samples.js',
    }.get(route)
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
    contacts = ''.join(f'<a href="mailto:{email}">{email}</a>' for email in CONTACTS)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{BENCHMARK_LEAD}">
  <meta name="theme-color" content="#ffffff">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{BENCHMARK_LEAD}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{page_url}">
  <meta property="og:image" content="{SITE_URL}assets/social-preview.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <title>{full_title}</title>
  <link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
{preload}  <link rel="stylesheet" href="{root}assets/site.css{asset_version}">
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
    <div class="footer-links"><a href="{REPO}" aria-label="GitHub website repository">GitHub</a>{contacts}</div>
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
    (SITE / '.nojekyll').touch()


if __name__ == '__main__':
    main()
