# ScreenSpot-Efficiency site design

## Principles

1. Center the academic masthead and section headings. Use normal-width Mona Sans and sizes up to 36 px.
2. Keep the entire widescreen film above the fold at 1470 × 760 and 1280 × 640. Use the 16∶10 edit on mobile.
3. Use direct labels, familiar charts and the paper’s own diagrams. Carry the paper’s category colors only where they encode task categories.

## Tokens

- Layout — 1,160 px content column, 780 px reading column and 40 px outer margins, reduced to 20 px on mobile. Section gap 88 px or 56 px on mobile.
- Type — Self-hosted Mona Sans at 100% width. Titles 36/26 px, section headings 26/22 px, figure headings 18 px, text 16.5/16 px, captions 14 px, and table text 14.5 px. Proportional figures and aligned decimal points.
- Color — Paper `#FFFFFF`, heading ink `#002060`, body text `#1F2A44`, secondary ink `#4D5D77`, muted ink `#6B757E`, accent `#395A75`, human reference `#C00000`, rule `#E4E3EC`, wash `#F5F4F8`. Category colors follow Figure 4, with `#EFEAF4` for routine and `#DAF0F8` for time-sensitive grounding.
- Surfaces — 10 px media corners, pill resource buttons, thin rules, and white page backgrounds.

## Pages

| Page | Structure |
| --- | --- |
| Home | Centered paper title and resource buttons, wide looping film, motivation, benchmark with Figure 2, metric with an H-GATE bar chart, and four linked content previews. |
| Benchmark | Figures 4 and 3, scenario taxonomy, and domain, platform and language distributions. |
| Leaderboard | Centered 1,000 px board with GPU switch, search, filters, sortable H-GATE, Acc@Human, mean latency, and P95, plus a fixed human reference, CSV export, and metric definitions. Four comparison cards below the main board lead to separate leaderboards with the same table layout. |
| Analysis | Section navigation, research findings, scatter, paired plots, diagnostics and hardware charts. |
| Samples | 2× screen recording player, valid-action timeline, sample information and filterable gallery. |
