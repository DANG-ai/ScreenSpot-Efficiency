"""Write the five standalone GitHub Pages routes."""

from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / 'docs'
NAME = 'ScreenSpot-Efficiency'
REPO = 'https://github.com/DANG-ai/ScreenSpot-Efficiency'
PROJECT_RESOURCES = (
    ('Paper', 'arxiv', 'assets/time-to-ground.pdf'),
    ('Code', 'github', None),
    ('Hugging Face', 'hugging-face', None),
)
NAV = (
    ('benchmark', 'Benchmark'), ('leaderboard', 'Leaderboard'),
    ('analysis', 'Analysis'), ('samples', 'Samples'),
)


def project_resource_buttons():
    buttons = []
    for label, brand, url in PROJECT_RESOURCES:
        icon = f'<img src="assets/logos/{brand}.png" alt="" width="19" height="19">'
        content = f'{icon}<span>{escape(label)}</span>'
        classes = 'button outline resource-button'
        if url:
            buttons.append(f'<a class="{classes}" href="{escape(url, quote=True)}">{content}</a>')
        else:
            pending = f'{escape(label)} (coming soon)'
            buttons.append(
                f'<button type="button" class="{classes}" title="{pending}" '
                f'aria-label="{pending}" disabled>{content}</button>'
            )
    return '\n      '.join(buttons)


def home():
    return '''<section class="hero shell">
  <div class="hero-copy">
    <p class="eyebrow"><span class="status-dot"></span> ScreenSpot-Efficiency</p>
    <h1>Time to<br class="hero-break"> Ground<span>.</span></h1>
    <p class="hero-question">Can GUI grounding match human efficiency?</p>
    <p class="hero-description">ScreenSpot-Efficiency evaluates whether GUI agents can find the right target and respond in time on real interfaces, using per-task timings from 11 human experts.</p>
    <div class="actions">
      <a class="button primary" href="leaderboard/">View leaderboard</a>
    </div>
    <div class="resource-links" role="group" aria-label="Project resources">
      ''' + project_resource_buttons() + '''
    </div>
  </div>
  <figure class="intro">
    <div class="intro-art">
      <video id="intro-media" width="1200" height="750" muted playsinline loop preload="none" aria-hidden="true"
             data-src="assets/media/intro-motion-2x.mp4"></video>
      <picture id="intro-poster">
        <source media="(prefers-reduced-motion: reduce)" srcset="assets/media/intro-motion-2x-title.webp">
        <img width="1200" height="750" src="assets/media/intro-motion-2x-cover.webp" fetchpriority="high"
             alt="Four benchmark interfaces widen into a mosaic of 576 task recordings. The final card credits OpenDataLab, Shanghai Jiao Tong University and Tsinghua University.">
      </picture>
      <button class="intro-toggle" id="intro-toggle" type="button" aria-controls="intro-media" aria-label="Play sample mosaic" hidden>Play</button>
    </div>
    <figcaption><span>Representative SS-E recordings</span><span>576 sample videos</span></figcaption>
  </figure>
</section>
<section class="shell" aria-label="Benchmark headline statistics">
  <dl class="stat-strip">
    <div><dt>Grounding tasks</dt><dd>9,160</dd></div>
    <div><dt>Scenario types</dt><dd>36</dd></div>
    <div><dt>Platforms</dt><dd>6</dd></div>
    <div><dt>Human experts</dt><dd>11</dd></div>
  </dl>
</section>
<section class="shell home-motivation">
  <div>
    <p class="eyebrow">Research motivation</p>
    <h2>Finding the target is only half the task.</h2>
  </div>
  <div>
    <p>GUI agents repeatedly turn an instruction into a location on screen. Extra reasoning or zooming can improve localization while adding enough delay to miss an action window. A control can disappear or move before the agent responds.</p>
    <p>ScreenSpot-Efficiency tests routine and time-sensitive grounding. <strong>H-GATE</strong> scores correctness together with latency relative to the time experts take on the same task.</p>
  </div>
</section>
<section class="shell home-modules" aria-labelledby="explore-title">
  <h2 id="explore-title">Explore the benchmark</h2>
  <div class="module-grid">
    <a class="module" href="benchmark/"><i class="module-symbol taxonomy-icon" aria-hidden="true"></i><h3>Benchmark statistics</h3><p>Task taxonomy, applications, platforms, and languages.</p></a>
    <a class="module emphasis" href="leaderboard/"><i class="module-symbol ranking-icon" aria-hidden="true"></i><h3>Leaderboard</h3><p>Compare H-GATE, accuracy, and latency across seven GPU types.</p></a>
    <a class="module" href="analysis/"><i class="module-symbol analysis-icon" aria-hidden="true"></i><h3>Analysis</h3><p>See where accuracy, timing, and inference settings change the results.</p></a>
    <a class="module" href="samples/"><i class="module-symbol samples-icon" aria-hidden="true"></i><h3>Samples</h3><p>Play representative recordings and inspect their valid action windows.</p></a>
  </div>
</section>
<section class="shell authors" aria-labelledby="paper-title">
  <h2 id="paper-title">Time to Ground: Can GUI Grounding Match Human Efficiency?</h2>
  <p>Chenhao Dang, Jiahe Song, Tonghan Wang, Xiaoce Wang, Li Meng, Chuang Wang, Hengrui Kang, Zhutao Lv, Junyan Ye, Conghui He, and Weijia Li</p>
  <ul class="institution-list" aria-label="Featured institutions">
    <li><img src="assets/logos/opendatalab.png" alt="OpenDataLab" width="151" height="29"></li>
    <li><img src="assets/logos/sjtu.png" alt="" width="37" height="37"> Shanghai Jiao Tong University</li>
    <li><img src="assets/logos/tsinghua.png" alt="" width="37" height="37"> Tsinghua University</li>
  </ul>
</section>'''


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
      <a class="text-link" href="../assets/time-to-ground.pdf#page=4">Paper §3</a></div>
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
    <p>Each row is a reported model, GPU, and inference setting. The measured human H-GATE is 66.2. A score of 66.67 corresponds to completing every task correctly in its annotated time. Use the GPU filter to compare timing under the same deployment. See <a href="../assets/time-to-ground.pdf#page=25">Appendix D</a>, <a href="../assets/time-to-ground.pdf#page=53">Appendix F</a> and <a href="../assets/time-to-ground.pdf#page=55">Appendix G</a> for the reported results.</p>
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
      <a class="text-link" href="../assets/time-to-ground.pdf#page=6">Paper §4.2</a>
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
      <a class="text-link" href="../assets/time-to-ground.pdf#page=8">Paper §4.3</a>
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
      <a class="text-link" href="../assets/time-to-ground.pdf#page=8">Paper §4.4</a>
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
      <a class="text-link" href="../assets/time-to-ground.pdf#page=9">Paper §4.5</a>
    </div>
    <div class="panel chart-panel"><h3>The same model on three GPUs</h3><p>Mean latency in seconds for UI-Venus-1.5-8B</p>
    ''' + bars([('RTX 3090', 6.44, 'warm'), ('RTX 4090', 1.99, 'blue'), ('RTX 5090', 1.37, 'green')], 7, '{:.2f} s') + '''
    </div>
  </section>
  <section class="panel further-analysis" aria-labelledby="further-title">
    <h2 id="further-title">Additional findings</h2>
    <details><summary>Observation and waiting</summary><p>On 80 send-after-upload tasks, explicit waiting raises UI-Venus-2-9B accuracy from 0% to 48.8% and H-GATE from 30.2 to 46.3. On 390 tasks with valid windows of at most three seconds that begin at clip onset, enabling waiting changes accuracy by at most 0.7 points. <a href="../assets/time-to-ground.pdf#page=34">Appendix E</a></p></details>
    <details><summary>Specialized post-training</summary><p>On H200, UI-Venus-2-9B improves ScreenSpot-Efficiency accuracy by 11.6 points and H-GATE by 5.1 points over its Qwen3.5-9B initialization. On some simpler benchmarks, higher accuracy coincides with lower H-GATE. <a href="../assets/time-to-ground.pdf#page=34">Appendix E</a></p></details>
    <details><summary>Human preference and metric choice</summary><p>On 200 random comparisons, H-GATE agrees with the majority judgment in 84.0% of cases, compared with 77.0% for mean latency and 60.75% for accuracy. These figures apply to the sampled judgments and configurations. <a href="../assets/time-to-ground.pdf#page=8">Paper §4.4</a></p></details>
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
        for slug, label in NAV
    )
    script = {
        '': 'home.js', 'benchmark': 'benchmark.js', 'leaderboard': 'leaderboard.js', 'samples': 'samples.js',
    }.get(route)
    asset_version = '?v=resources' if route == '' else ''
    javascript = f'  <script type="module" src="{root}assets/{script}{asset_version}"></script>\n' if script else ''
    full_title = f'{title} · {NAME}' if route else f'Time to Ground · {NAME}'
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{description}">
  <meta name="theme-color" content="#f6f8fa">
  <title>{full_title}</title>
  <link rel="icon" href="{root}assets/favicon.png" type="image/png">
  <link rel="stylesheet" href="{root}assets/site.css{asset_version}">
{javascript}</head>
<body>
<a href="#main" class="skip-link">Skip to content</a>
<header class="site-header">
  <div class="shell header-inner">
    <a class="wordmark" href="{root}" aria-label="ScreenSpot-Efficiency home"><span class="brand-mark" aria-hidden="true"><i></i></span>{NAME}</a>
    <nav class="main-nav" aria-label="Main navigation">{links}</nav>
    <a class="repo-link" href="{REPO}" aria-label="GitHub website repository">GitHub</a>
  </div>
</header>
<main id="main">{content}</main>
<footer class="site-footer">
  <div class="shell footer-inner">
    <div><a class="wordmark" href="{root}"><span class="brand-mark" aria-hidden="true"><i></i></span>{NAME}</a><p>A human-referenced GUI grounding benchmark</p></div>
    <div class="footer-links"><a href="{root}assets/time-to-ground.pdf">Paper</a><a href="{REPO}">GitHub</a></div>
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
