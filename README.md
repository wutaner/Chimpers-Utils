# Chimpers Utils

**Chimpers Utils** is a non-official community-maintained repository of Chimpers resources and tools.

This project systematically organizes and reprocesses official Chimpers images, providing well-structured and reusable data assets and utilities for research, analysis, creative remixing, and algorithmic or on-chain related experiments.

> This is a community-created project and is not affiliated with or endorsed by the official Chimpers team.

---

## How to Use (Recommended)

If you only want to download and use the datasets, please go directly to the **GitHub Releases** page:

https://github.com/wutaner/Chimpers-Utils/releases

All complete datasets are packaged as ZIP files and published with each release. **No scripts need to be run manually.**

---

## Resources Included in Releases

### 1. Official Chimpers PNG Images

Resource file:
- chimpers_official_png_1080_2209.zip

Description:
- A total of **5,555** official Chimpers PNG images
- Each image is originally provided in **either 1080×1080 or 2209×2209 resolution**
- File naming: `1.png` through `5555.png`
- Image source:
  https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/

---

### 2. Canonical 48×48 Pixel Reconstructions (Core Assets)

Resource files:
- chimpers_48x48_canonical_reconstruction.zip
- chimpers_48x48_canonical_reconstruction_transparent.zip

Description:
- True 48×48 pixel images reconstructed from the official PNGs
- Pixels are strictly aligned to the grid, with no interpolation or smoothing
- Both opaque and transparent-background variants are provided
- These images serve as the **single canonical source** for all derived images and pixel datasets

---

### 3. Integer-Scaled High-Resolution Images (Pixel-Perfect)

Resource files:
- chimpers_1920_integer_scaled.zip
- chimpers_1920_integer_scaled_transparent.zip
- chimpers_3840_integer_scaled.zip
- chimpers_3840_integer_scaled_transparent.zip

Description:
- Generated from the 48×48 canonical pixel sources using nearest-neighbor integer scaling
- No smoothing or resampling is applied
- Pixel boundaries remain crisp and exact
- Suitable for creative remixing, design work, presentation, and video assets

---

### 4. 48×48 RGBA Pixel Dataset

Resource file:
- chimpers_pixels_48x48_rgba.zip

Contents:
- Provided in both CSV and TXT formats
- **5,555 rows**, one row per Chimpers
- Each row contains **48×48 = 2,304 pixels**
- Each pixel is encoded as a hexadecimal RGBA value (`RRGGBBAA`)
- Pixel order is row-major: left to right, top to bottom

This dataset is suitable for:
- Data analysis
- Tool or script development
- Generative art experiments
- On-chain or algorithmic research

---

### 5. ExcelChimpers (Experimental Tool)

Resource file:
- excelchimpers_toolkit.zip

Description:
- Uses Excel cells as a 48×48 pixel grid
- Renders Chimpers images directly inside Microsoft Excel
- Includes VBA macros
- Performs no network access and makes no external calls

---

## examples Directory

The `examples` directory in this repository is provided **for structural and derivation illustration only** and is not a complete dataset.

It contains a small number of representative samples demonstrating the following pipeline:

Official PNG → 48×48 canonical pixel source → 1920 / 3840 scaled images

For full datasets, please refer to the ZIP files provided in the Releases.

---

## src Directory (For Maintenance and Research Only)

The `src` directory contains scripts used to build and process the datasets, including:
- fetch_chimpers.py: download official PNG images
- restore_chimpers.py: generate 48×48 canonical pixel sources
- remove_bg.py: generate transparent-background variants
- build_scale.py: generate 1920 / 3840 scaled images
- get_pixels.py: export RGBA pixel data
- build_dist_archives.py: build ZIP archives for Releases
- build_examples.py: generate example directories

Most users do **not** need to run these scripts.

---

## Requirements (Only if Running Scripts)

- Python 3.8 or later
- Pillow
- numpy
- pandas
- requests
- tqdm

---

## Notes

- The datasets are relatively large; please ensure sufficient disk space
- Opening large CSV files may require substantial memory
- The automatically generated **Source code (zip)** on GitHub contains source files only and does not include the datasets

---

## License

MIT License

---

## Contributing

Issues and Pull Requests are welcome. If you have ideas for new tools, analyses, or creative applications, feel free to share them.

