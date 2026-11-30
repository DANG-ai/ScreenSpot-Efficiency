"""Write the five standalone GitHub Pages routes."""

import json
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'docs'
NAME = 'ScreenSpot-Efficiency'
REPO = 'https://github.com/DANG-ai/ScreenSpot-Efficiency'
SITE_REVISION = '?v=t01-review1'
FILM_REVISION = '?v=t01-live'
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
    timing = ', '.join(f'{start:g} to {end:g}' for start, end in sample['windows'])
    start, end = sample['windows'][0]
    window_label = 'No time limit' if start == 0 and end == duration else f'Valid {start:g}–{end:g} s'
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
          <text class="timeline-label" x="0" y="54">0 s</text>
          <text class="timeline-label timeline-window-label" x="{window_center:.4%}" y="54" text-anchor="middle">{window_label}</text>
          <text class="timeline-label" x="100%" y="54" text-anchor="end">{duration:g} s</text>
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
      <p class="lead">ScreenSpot-Efficiency (SS-E) is a GUI grounding efficiency benchmark of 9,160 tasks from real screen recordings, spanning 36 scenario types across diverse devices.</p>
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


def intro(section, title, description):
    modifier = " leaderboard-heading" if section == "Leaderboard" else ""
    return f'''<section class="page-heading shell{modifier}">
  <p class="eyebrow"><a href="../">SS-E</a> <span aria-hidden="true">/</span> {section}</p>
  <h1>{title}</h1>
  <p class="page-subtitle">{description}</p>
</section>'''


def benchmark():
    return intro('Benchmark', 'Benchmark statistics', '9,160 grounding tasks from real screen recordings, spanning 36 scenario types across everyday activities.') + '''
<section class="shell section-stack">
  <section class="panel mode-panel" aria-labelledby="mode-label">
    <div class="section-head"><div><h2 id="mode-label">Two grounding modes</h2><p>Target location and timing are evaluated together when an action window applies.</p></div>
      <span class="paper-reference">Paper §3</span></div>
    <div class="mode-bar" aria-label="Routine 56.21 percent, time-sensitive 43.79 percent"><span></span><span></span></div>
    <div class="mode-columns">
      <section><div class="mode-title"><span class="chart-key"></span><h3>Routine</h3><strong>5,149 <small>56.21%</small></strong></div><p>Localize a control, region, or ordered series of targets in a common operation. 13 scenario types.</p></section>
      <section><div class="mode-title"><span class="chart-key warm"></span><h3>Time-sensitive</h3><strong>4,011 <small>43.79%</small></strong></div><p>Respond inside the valid interval as interface events, collaborators, or gameplay change the target. 23 scenario types.</p></section>
    </div>
  </section>
  <div class="panel-grid">
    <section class="panel" aria-labelledby="category-label"><h2 id="category-label">Task categories</h2><p>Seven categories across routine and time-sensitive grounding.</p><div class="bars" id="category-bars"></div></section>
    <section class="panel" aria-labelledby="domain-label"><h2 id="domain-label">Application domains</h2><p>The number of tasks in each of the seven application domains.</p><div class="bars" id="domain-bars"></div></section>
    <section class="panel" aria-labelledby="platform-label"><h2 id="platform-label">Platforms</h2><div class="bars" id="platform-bars"></div></section>
    <section class="panel" aria-labelledby="language-label"><h2 id="language-label">UI languages</h2><div class="bars" id="language-bars"></div></section>
  </div>
  <section id="taxonomy" aria-labelledby="taxonomy-title">
    <div class="section-head"><div><h2 id="taxonomy-title">Scenario taxonomy</h2><p>Explore the 36 scenario definitions and the number of tasks in each.</p></div></div>
    <div class="filterbar taxonomy-controls">
      <label>Search scenarios <input id="scenario-search" type="search" placeholder="Search title or definition"></label>
      <label>Grounding mode <select id="scenario-mode"><option value="">All modes</option><option value="routine">Routine</option><option value="timed">Time-sensitive</option></select></label>
    </div>
    <div id="scenario-groups" class="scenario-groups" aria-live="polite"></div>
  </section>
</section>'''


def leaderboard():
    return intro('Leaderboard', 'ScreenSpot-Efficiency Leaderboard', 'Compare model results by human-referenced efficiency, accuracy, and response time.') + '''
<section class="shell board">
  <div class="human-card">
    <div><p class="eyebrow"><span class="status-dot"></span> Measured human reference</p><h2>11 expert annotators</h2></div>
    <dl><div><dt>H-GATE</dt><dd id="human-hgate"></dd></div><div><dt>Accuracy</dt><dd id="human-acc"></dd></div><div><dt>Mean latency</dt><dd id="human-time"></dd></div></dl>
  </div>
  <section class="board-frame" aria-label="ScreenSpot-Efficiency model results">
    <form class="filterbar board-filters" id="board-filters">
      <label>Search models <input type="search" id="model-search" placeholder="Model name"></label>
      <label>GPU <select id="gpu"></select></label>
      <label>Model family <select id="family"></select></label>
      <label>Inference mode <select id="mode"></select></label>
    </form>
    <div class="board-toolbar">
      <p id="board-summary" aria-live="polite"></p>
      <div class="board-actions"><button class="button quiet" id="reset" form="board-filters" type="reset">Reset</button>
      <button class="button quiet" id="export" type="button">Export CSV</button></div>
    </div>
    <div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable results table">
      <table class="results"><caption class="sr-only">ScreenSpot-Efficiency results by model, GPU and inference setting</caption>
        <thead><tr id="board-head"></tr></thead><tbody id="board-body"></tbody>
      </table>
    </div>
    <div class="paging">
      <label for="page-size">Rows <select id="page-size"><option>15</option><option>30</option><option>50</option></select></label>
      <div class="paging-controls"><button class="button outline" id="previous" type="button">Previous</button>
        <span id="page-position" aria-live="polite"></span><button class="button outline" id="next" type="button">Next</button></div>
    </div>
  </section>
  <section class="board-notes" aria-labelledby="board-note-title">
    <h2 id="board-note-title">How to read the metrics</h2>
    <dl class="metric-definitions">
      <div><dt>H-GATE</dt><dd>Efficiency on a 0–100 scale. Combines correctness and latency relative to each task’s expert time, including failed attempts.</dd></div>
      <div><dt>Acc / Acc-S</dt><dd>Full spatiotemporal accuracy / accuracy based on spatial localization alone, in percent.</dd></div>
      <div><dt>Acc@Human</dt><dd>Percentage of all tasks completed correctly within their expert reference time.</dd></div>
      <div><dt>Mean / P95</dt><dd>Mean and 95th-percentile grounding latency in seconds over all attempts.</dd></div>
    </dl>
    <p>Each row is a reported model, GPU, and inference setting. The measured human H-GATE is 66.2. A score of 66.67 corresponds to completing every task correctly in its annotated time. Use the GPU filter to compare timing under the same deployment. See Appendix D, Appendix F and Appendix G for the reported results.</p>
  </section>
</section>'''


def bars(items, maximum, fmt):
    return '<ul class="evidence-bars">' + ''.join(
        f'<li><div class="bar-label"><span>{name}</span><strong>{fmt.format(value)}</strong></div>'
        f'<div class="bar-track"><span class="{color}" style="--bar-width:{value / maximum * 100:.4f}%"></span></div></li>'
        for name, value, color in items
    ) + '</ul>'


def paper_figure(name, alt, caption):
    source = f'../assets/figures/{name}.png'
    return f'''<figure class="paper-figure"><a href="{source}" target="_blank" rel="noopener"><img loading="lazy" src="{source}" alt="{alt}"></a><figcaption>{caption}</figcaption></figure>'''


def analysis():
    return intro('Analysis', 'Where grounding loses time', 'What ScreenSpot-Efficiency reveals about temporal validity, inference strategies, and the choice of hardware.') + '''
<div class="shell section-stack analysis-content">
  <nav class="section-nav" aria-label="On this page"><a href="#human">Human comparison</a><a href="#inference">Inference strategies</a><a href="#metric">H-GATE diagnostics</a><a href="#hardware">Hardware</a></nav>
  <section class="finding" id="human">
    <div class="finding-copy">
      <p class="eyebrow">Human comparison</p>
      <h2>Accuracy drops when timing counts.</h2>
      <p>The strongest H200 result reported for ScreenSpot-Efficiency reaches 42.2% accuracy and 43.0 H-GATE. The human reference is 99.0% accuracy and 66.2 H-GATE.</p>
      <p>For every model configuration shown in the main results table, imposing the valid action window reduces spatial accuracy by 5.5–14.3 percentage points.</p>
      <span class="paper-reference">Paper §4.2</span>
    </div>
    <div class="panel chart-panel"><h3>SS-E accuracy on H200</h3><p>Qwen3.5-397B-A17B and the measured human reference</p>
    ''' + bars([('Model · spatial', 50.8, 'blue'), ('Model · full', 42.2, 'warm'), ('Human · full', 99.0, 'green')], 100, '{:.1f}%') + '''
    </div>
  </section>
  <section class="finding" id="inference">
    <div class="finding-copy">
      <p class="eyebrow">Inference strategies</p>
      <h2>Extra computation can miss the window.</h2>
      <p>Extended reasoning usually lowered efficiency. Zooming improved full accuracy in all nine H200 comparisons, while H-GATE fell by 1.23–5.52 points.</p>
      <p>Moderate visual-token reductions improved H-GATE in two of the four complete sweeps. In some settings, lower budgets increased latency, and aggressive reductions lowered accuracy sharply.</p>
      <span class="paper-reference">Paper §4.3</span>
    </div>
    <div class="panel chart-panel"><h3>UI-Venus-1.5-8B on H200</h3><p>Default and zoom-in, Appendix F.2</p>
    ''' + bars([('Default · H-GATE', 38.06, 'green'), ('Zoom-in · H-GATE', 34.17, 'warm')], 100, '{:.2f}') + '''
      <div class="pair-details"><p><strong>26.30% → 30.18%</strong><span>Full accuracy</span></p><p><strong>0.93 s → 2.04 s</strong><span>Mean latency</span></p></div>
    </div>
    ''' + paper_figure('figure6_visual_budget', 'Accuracy, mean latency and H-GATE across visual-token budgets, and cumulative completion with and without zoom-in.', 'Paper Figure 5. The budget sweeps show why token count alone cannot predict latency or efficiency.') + '''
  </section>
  <section class="finding" id="metric">
    <div class="finding-copy">
      <p class="eyebrow">Metric diagnostics</p>
      <h2>Similar means can hide different outcomes.</h2>
      <p>Holo2-4B-T and OpenCUA-72B both score near 18% accuracy and average roughly 3.2 seconds. They correctly complete 16.38% and 2.45% of tasks within expert time, respectively.</p>
      <p>Across 51 H200 configurations, replacing the per-task reference with its benchmark mean reverses 18 of 1,275 pairwise orderings. Omitting time spent on failures reverses 128.</p>
      <span class="paper-reference">Paper §4.4</span>
    </div>
    <div class="panel chart-panel"><h3>Correct within expert time</h3><p>Percentage of all SS-E tasks on H200</p>
    ''' + bars([('Holo2-4B-T', 16.38, 'green'), ('OpenCUA-72B', 2.45, 'blue')], 20, '{:.2f}%') + '''
      <div class="pair-details"><p><strong>18 / 1,275</strong><span>Reversals with mean reference</span></p><p><strong>128 / 1,275</strong><span>Reversals without failure cost</span></p></div>
    </div>
  </section>
  <section class="finding" id="hardware">
    <div class="finding-copy">
      <p class="eyebrow">Hardware and architecture</p>
      <h2>The best configuration depends on the GPU.</h2>
      <p>UI-Venus-1.5-8B has nearly unchanged spatial accuracy across three RTX generations, while mean latency falls from 6.44 to 1.37 seconds and H-GATE rises from 21.2 to 36.0.</p>
      <p>On the tested H200 deployment, Qwen3.5-397B-A17B reaches greater efficiency than the dense 27B variant, with 43.0 vs. 35.1 H-GATE and 1.45 vs. 1.86 seconds mean latency.</p>
      <span class="paper-reference">Paper §4.5</span>
    </div>
    <div class="panel chart-panel"><h3>The same model on three GPUs</h3><p>Mean latency in seconds for UI-Venus-1.5-8B</p>
    ''' + bars([('RTX 3090', 6.44, 'warm'), ('RTX 4090', 1.99, 'blue'), ('RTX 5090', 1.37, 'green')], 7, '{:.2f} s') + '''
    </div>
  </section>
  <section class="panel further-analysis" aria-labelledby="further-title">
    <h2 id="further-title">Additional findings</h2>
    <details><summary>Observation and waiting</summary><p>On 80 send-after-upload tasks, explicit waiting raises UI-Venus-2-9B accuracy from 0% to 48.8% and H-GATE from 30.2 to 46.3. On 390 tasks with valid windows of at most three seconds that begin at clip onset, enabling waiting changes accuracy by at most 0.7 points. Appendix E</p></details>
    <details><summary>Specialized post-training</summary><p>On H200, UI-Venus-2-9B improves ScreenSpot-Efficiency accuracy by 11.6 points and H-GATE by 5.1 points over its Qwen3.5-9B initialization. On some simpler benchmarks, higher accuracy coincides with lower H-GATE. Appendix E</p></details>
    <details><summary>Human preference and metric choice</summary><p>On 200 random comparisons, H-GATE agrees with the majority judgment in 84.0% of cases, compared with 77.0% for mean latency and 60.75% for accuracy. These figures apply to the sampled judgments and configurations. Paper §4.4</p></details>
  </section>
</div>'''


def samples():
    return intro('Samples', 'Explore real grounding tasks', 'Watch representative ScreenSpot-Efficiency recordings and inspect when each target is valid.') + '''
<section class="shell sample-section" aria-label="Interactive sample gallery">
  <div class="filterbar sample-controls">
    <label>Search samples <input type="search" id="sample-search" placeholder="Search task or application"></label>
    <label>Grounding mode <select id="sample-mode"><option value="">All modes</option><option value="routine">Routine</option><option value="timed">Time-sensitive</option></select></label>
    <label>Platform <select id="sample-platform"><option value="">All platforms</option></select></label>
  </div>
  <p class="result-count" id="sample-count" aria-live="polite"></p>
  <div id="sample-gallery" class="gallery"></div>
</section>'''


def page(route, title, description, content):
    root = './' if route == '' else '../'
    current_page = ' aria-current="page"'
    links = ''.join(
        f'<a href="{root}{slug}/"{current_page if slug == route else ""}>{label}</a>'
        for slug, label, _ in NAV
    )
    script = {
        '': 'home.js', 'benchmark': 'benchmark.js', 'leaderboard': 'leaderboard.js', 'samples': 'samples.js',
    }.get(route)
    asset_version = SITE_REVISION
    javascript = f'  <script type="module" src="{root}assets/{script}{asset_version}"></script>\n' if script else ''
    full_title = f'{title} · {NAME}' if route else f'Time to Ground · {NAME}'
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
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#ffffff">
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
        ('', 'Time to Ground', 'ScreenSpot-Efficiency evaluates GUI grounding accuracy and latency against human experts.', home),
        ('benchmark', 'Benchmark statistics', 'ScreenSpot-Efficiency task taxonomy, domains, languages and platform statistics.', benchmark),
        ('leaderboard', 'Leaderboard', 'ScreenSpot-Efficiency model results sortable by H-GATE, accuracy and latency across seven GPU types.', leaderboard),
        ('analysis', 'Analysis', 'Research findings on GUI grounding efficiency and comparison to human experts.', analysis),
        ('samples', 'Samples', 'Play representative ScreenSpot-Efficiency recordings and explore their action windows.', samples),
    ]
    for route, title, description, content in entries:
        (SITE / route).mkdir(parents=True, exist_ok=True)
        (SITE / route / 'index.html').write_text(page(route, title, description, content()), encoding='utf-8')
    (SITE / '.nojekyll').touch()


if __name__ == '__main__':
    main()
