# ScreenSpot-Efficiency

Project website for *Time to Ground: Can GUI Grounding Match Human Efficiency?* The homepage introduces the research and links to the Benchmark, Leaderboard, Analysis and Samples pages.

- [Live website](https://dang-ai.github.io/ScreenSpot-Efficiency/)
- [Design specification](DESIGN.md)

GitHub Pages serves `docs/` from `main`. The site has no front-end build dependencies.

## Leaderboards

The main leaderboard shows ScreenSpot-Efficiency. Its Other benchmarks section links to ScreenSpot-Pro, ScreenSpot-v2, OSWorld-G, and VisualWebBench. All five rank models by H-GATE by default and report Acc@Human, mean latency, and P95. The four comparison boards use Appendix D results. ScreenSpot-Efficiency also includes the reported zoom and visual-token budget configurations.

## Preview and regeneration

Serve `docs/` with a local static server that supports byte ranges for seeking. Run `python3 tools/build_pages.py` to regenerate the five HTML pages.

The Python scripts in `tools/` also extract benchmark data from the paper and prepare recordings from SSEB. Use `--help` for input paths. Media generation requires Python 3.10 or newer, NumPy, Pillow with WebP support, FontTools with WOFF2 support, and FFmpeg. Use `prepare_media.py --social-only` with the dataset and staging paths to regenerate the share image.

## Project links

Set the arXiv Paper, GitHub Code and Hugging Face URLs in `PROJECT_RESOURCES` in `tools/build_pages.py`, then regenerate the HTML.
