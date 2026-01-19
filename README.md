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

### 2. Canonical 47×47 Pixel Reconstructions (Core Assets)

Resource files:
- chimpers_47x47_canonical_reconstruction.zip
- chimpers_47x47_canonical_reconstruction_transparent.zip

Description:
- True 47×47 pixel images reconstructed from the official PNGs
- Pixels are strictly aligned to the grid, with no interpolation or smoothing
- Both opaque and transparent-background variants are provided
- These images serve as the **single canonical source** for all derived images and pixel datasets

---

### 3. Integer-Scaled High-Resolution Images (Pixel-Perfect)

Resource files:
- chimpers_3995_integer_scaled.zip
- chimpers_3995_integer_scaled_transparent.zip

Description:
- Generated from the 47×47 canonical pixel sources using nearest-neighbor integer scaling (47 × 85 = 3995)
- No smoothing or resampling is applied
- Pixel boundaries remain crisp and exact
- Suitable for creative remixing, design work, presentation, and video assets

---

### 4. 47×47 RGBA Pixel Dataset

Resource file:
- chimpers_pixels_47x47_rgba.zip

Contents:
- Provided in both CSV and TXT formats
- **5,555 rows**, one row per Chimpers
- Each row contains **47×47 = 2,209 pixels**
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
- Uses Excel cells as a 47×47 pixel grid
- Renders Chimpers images directly inside Microsoft Excel
- Includes VBA macros
- Performs no network access and makes no external calls

---

### 6. Chimpers Metadata (JSON)

Resource file:
- chimpers_metadata.zip

Description:
- Contains JSON metadata files for all Chimpers
- A total of **5,555** JSON files, one per Chimpers
- File naming: `1.json` through `5555.json`
- Data source: Chimpers official API

---

## examples Directory

The `examples` directory in this repository is provided **for structural and derivation illustration only** and is not a complete dataset.

It contains a small number of representative samples demonstrating the following pipeline:

Official PNG → 47×47 canonical pixel source → 3995 scaled images

For full datasets, please refer to the ZIP files provided in the Releases.

---

## src Directory (For Maintenance and Research Only)

The `src` directory contains scripts used to build and process the datasets, including:
- fetch_images.py: generic image downloader (supports custom URL templates, ID ranges, concurrent downloads, default config for Chimpers)
- fetch_json.py: generic JSON downloader (supports custom URL templates, ID ranges, concurrent downloads)
- restore_images.py: generic image resizer (uses NEAREST algorithm to resize to specified dimensions, default config for Chimpers 47×47)
- remove_bg.py: generate transparent-background variants
- build_scale.py: generate 3995 scaled images
- get_pixels.py: export RGBA pixel data
- compress_png_oxipng.py: lossless PNG compression using oxipng
- build_dist_archives.py: build ZIP archives for Releases
- build_examples.py: generate example directories

Most users do **not** need to run these scripts.

### fetch_json.py Usage

Generic JSON download script that supports batch downloading JSON metadata files from APIs.

**Basic usage:**
```bash
# Download Chimpers JSON metadata (default config)
python3 src/fetch_json.py

# Custom URL and ID range
python3 src/fetch_json.py -u "https://api.example.com/v1/{id}" -s 1 -e 100

# Custom output directory and concurrency
python3 src/fetch_json.py -o data/json/custom -w 50
```

**Parameters:**
- `-u, --url-template`: URL template using `{id}` as placeholder
- `-o, --output-dir`: Output directory (default: `data/json/chimpers_metadata`)
- `-s, --start-id`: Start ID (default: 1)
- `-e, --end-id`: End ID (default: 5555)
- `-w, --workers`: Max concurrency (default: 20)
- `-f, --filename-template`: Filename template (default: `{id}.json`)

**Default config:**
- URL: `https://chimper-main-api-o6op5yav6q-uc.a.run.app/v1/{id}`
- Output directory: `data/json/chimpers_metadata`
- ID range: 1-5555
- Concurrency: 20

### fetch_images.py Usage

Generic image download script that supports batch downloading images from URLs.

**Basic usage:**
```bash
# Download Chimpers images (default config)
python3 src/fetch_images.py

# Use preset config
python3 src/fetch_images.py --preset chimpers

# Custom URL and ID range
python3 src/fetch_images.py -u "https://api.example.com/images/{id}.jpg" -s 1 -e 100

# Custom output directory and concurrency
python3 src/fetch_images.py -o data/images/custom -w 50
```

**Parameters:**
- `-u, --url-template`: URL template using `{id}` as placeholder
- `-o, --output-dir`: Output directory (default: `data/images/official_png`)
- `-s, --start-id`: Start ID (default: 1)
- `-e, --end-id`: End ID (default: 5555)
- `-w, --workers`: Max concurrency (default: 20)
- `-f, --filename-template`: Filename template (default: `{id}.png`)
- `--preset`: Preset configuration (currently supports: `chimpers`)

**Default config (Chimpers):**
- URL: `https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png`
- Output directory: `data/images/official_png`
- ID range: 1-5555
- Concurrency: 20
- Filename: `{id}.png`

### restore_images.py Usage

Generic image resizer that uses NEAREST algorithm to resize images to specified dimensions.

**Basic usage:**
```bash
# Use default config (Chimpers: 47×47)
python3 src/restore_images.py

# Use preset config
python3 src/restore_images.py --preset chimpers

# Specify input and output directories
python3 src/restore_images.py -i _sources/images/official_png -o _sources/images/canonical_47

# Specify target size
python3 src/restore_images.py --target-size 48

# Full customization
python3 src/restore_images.py -i input_dir -o output_dir --target-size 32
```

**Parameters:**
- `-i, --input-dir`: Input image directory (default: `_sources/images/official_png`)
- `-o, --output-dir`: Output directory (default: `_sources/images/canonical_47`)
- `-s, --target-size`: Target size (default: 47, i.e., 47×47)
- `--preset`: Preset configuration (currently supports: `chimpers`)

**Default config (Chimpers):**
- Input directory: `_sources/images/official_png`
- Output directory: `_sources/images/canonical_47`
- Target size: 47×47
- Algorithm: NEAREST (nearest-neighbor, preserves pixel art style)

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

