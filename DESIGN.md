# ScreenSpot-Efficiency website design

## Reference review

| Site | Observed visual treatment | Application to this site |
|---|---|---|
| [OSWorld 2.0](https://osworld-v2.xlang.ai/) | A few readable interfaces pull back into a dense recording mosaic. The last frame keeps the mosaic faintly visible behind the project identity. | Use only this motion sequence. Build it with SS-E stills and a three-institution end card. |
| [Steel](https://leaderboard.steel.dev/) | Dark analysis panels group the chart, unit labels and filters. Bar patterns differentiate series. | Use a dark opening panel for the mosaic and keep controls adjacent to the results they change. |
| [ARC Prize](https://arcprize.org/leaderboard) | The trade-off chart and score table occupy distinct sections. Model variants can be explored without losing the main ranking. | Give the analysis charts and the sortable table independent routes. Label the human reference separately from ranked rows. |
| [Terminal-Bench](https://www.tbench.ai/) | A concise header leaves room for the leaderboard. Table tools and sorting indicators sit together. | Put GPU, model family and mode filters over the table. Use paired triangles and tabular numerals. |
| [Intelligence / DesignArena](https://www.designarena.ai/leaderboard) | Gray-green controls and thin separators establish tiers without heavy boxes. | Use low-chroma surfaces and distinguish active filters. |
| [MathArena](https://matharena.ai/) | Color behind numbers supports scanning while preserving readable values. | Highlight the active sort column and distinguish the measured human comparison. |
| [LiveCodeBench](https://livecodebench.github.io/leaderboard.html) | The time range and current task count are presented together before the table. | Report the current result count next to the controls. Display sample-window timing near the player. |
| [LLM Stats](https://llm-stats.com/) | The overview presents compact measures and then a wider layout for the data table. | Keep headline statistics concise and let the leaderboard expand to the full content width. |
| [Epoch AI · FrontierMath](https://epoch.ai/benchmarks/frontiermath-tier-4-v2) | Large values introduce the benchmark. The next level gives charts and leaderboard separate treatment. | Use direct metric labels and disclose the scope of each chart nearby. |
| [Humanity’s Last Exam](https://lastexam.ai/) | A quiet masthead, explicit research links and generous spacing provide a clear reading order. | Give the paper and GitHub links recognizable positions. |
| [Editable Design](https://yejy53.github.io/Editable-Design/en/blog/genclaw-next/) | Typographic contrast, repeated spacings and a sparingly used accent color unify text, charts and figures. | Use a shared grid, display type and a single primary color. |

## Dimensions and type

- Desktop frame is 1440 × 900. Content maxes out at 1280 px, with 48 px gutters and 24 px grid gaps. Tablet uses 32 px gutters at 768–1099 px. Mobile uses 20 px gutters down to 360 px. The header is 72 px high on desktop with a compact two-row navigation on narrow screens.
- Display text uses Georgia. Body and controls use system sans-serif. Numeric data and compact labels use system monospace with tabular figures. Home display is 82 px at full width, line-height .95, letter spacing −.065 em. Internal titles are 42–66 px, line-height 1.02 and spacing −.055 em. Section titles use 32–40 px. Body is 16–18 px at 1.55–1.65. Data and interactive labels use 14 px.
- Spacing uses a 4 px base, with 12, 16, 24, 32, 48, 64 and 88 px steps. Buttons are at least 44 px high. Compact inline badges are 28 px. Cards share a 16 px radius and 1 px rule. The introductory split uses roughly five columns for text and seven for imagery, stacking below 1000 px.
- Palette values are ink #14263b, secondary ink #47596d, paper #f6f8fa, surface #ffffff, divider #d9e3eb, primary #125b52, primary tint #e3f1eb, blue #397d9b, warm comparison #b95d39, midnight #102438, and gold #f8c774. Charts and controls encode values and states with labels as well as color.

## Pages and assets

| Page | Layout and content |
|---|---|
| Home | Global header, left-aligned research question, compact actions and a 16:10 animation. Four headline numbers sit in a statistic strip. Below, a concise motivation and four linked module cards. |
| Benchmark | A full-width 56.21% / 43.79% mode split, two-column distribution cards and a searchable taxonomy for all 36 scenarios. Separate language and platform coverage. |
| Leaderboard | 44 px filter controls, a pinned comparison against the measured human baseline, 46–50 px table rows and a 110 px primary metric column. At narrow widths the table scrolls inside its frame. Include search, GPU/family/mode filtering, clickable numeric columns, pagination and filtered CSV export. Default to H200 and H-GATE descending for a same-deployment comparison. |
| Analysis | Four groups cover human efficiency and temporal validity, inference strategy, H-GATE diagnostics, and hardware adaptation. Use comparable paired bars and paper figures with readable captions and source locations. |
| Samples | Task instructions, platform, expert mean, geometry and valid time windows accompany real recordings. Use a two-column desktop gallery, 16:10 media frames and a single column on mobile. |

The opening motion uses continuous frames from 576 distinct SSEB recordings composited into a silent, looping H.264 MP4. The recordings advance at 1.2×. The single stream is 1200 × 750 px at 24 fps, with metadata at the front of the file for progressive playback. It starts on a readable 2 × 2 group, passes through the original 8 × 8 group, and reaches a moving 24 × 24 mosaic covering all six platforms. The motion holds on the ScreenSpot-Efficiency end card, which credits OpenDataLab, Shanghai Jiao Tong University and Tsinghua University, then fades back to the close-up. Viewers can pause the stream. Reduced-motion mode shows the static end card and starts playback only on request.

## Evidence and scope

Home motivation follows the introduction. Counts follow Section 3 and Appendix B. The leaderboard uses the ScreenSpot-Efficiency columns of Appendix D and the reported inference interventions in Appendices F and G, with experimental settings retained per row. The findings page cites Section 4 and the corresponding appendices. Demonstration assets use current SSEB numbering, including examples matched to Appendix I by instruction. Local clips and public metadata are selected individually. The measured 66.2 H-GATE is distinct from 66.67, the idealized score for correct responses at the annotated time on every task.
