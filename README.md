# ScreenSpot-Efficiency

Project website for *Time to Ground: Can GUI Grounding Match Human Efficiency?*

- [Live website](https://dang-ai.github.io/ScreenSpot-Efficiency/)
- [Design and evidence review](DESIGN.md)
- The site is served from the main branch's docs directory. It runs without installing front-end dependencies.

## Preview and regeneration

From the repository root, serve the docs directory with a static server that supports byte ranges for media seeking.

The Python scripts in tools regenerate the pages, extract benchmark data from the paper and create representative media from SSEB. The tracked website can be served directly. Run each script with --help for its input paths. Media generation needs Python 3.10 or newer, NumPy, Pillow with WebP support, FontTools with WOFF2 support, and FFmpeg.

## Project links

Set the arXiv, Code and Hugging Face URLs in PROJECT_RESOURCES in tools/build_pages.py. Run python3 tools/build_pages.py to regenerate the pages.
