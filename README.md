# Chimpers Utils

This is an unofficial Chimpers resource and tool library. It includes the original 5,555 Chimpers PNG images, pixel data for each image, and more.

## Chimpers Resources

### 1. Original Images (5555 PNG)
- Resources located at: `data/images/Chimpers_images.zip` (extract to `data/images/Chimpers_images/`)
- Image names: `1.png, 2.png, 3.png, ... 5555.png`
- Original size: 1080×1080 pixels
- Images downloaded from https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/
- Obtained using `fetch_chimpers.py` from the official website

### 2. Restored Images (48×48 PNG)
- Resources located at: `data/images/Chimpers_images_48x48/` or `data/images/Chimpers_images_48x48.zip`
- Image names: `1.png, 2.png, 3.png, ... 5555.png`
- Restored size: 48×48 pixels
- Restored using `restore_chimpers.py` with edge-locked grid restoration algorithm (highest accuracy)

### 3. Pixel Data
- Resources located at: `data/pixels_data/Chimpers_pixels_data/` or `data/pixels_data/Chimpers_pixels_data.zip`
- Available in both CSV and TXT formats
- There are 5,555 rows total, each row corresponding to one image's pixel values (48×48 = 2,304 pixels)
- Each pixel value is a hexadecimal RGBA color code in the format `RRGGBBAA`
- Pixel data extracted using `get_pixels.py` from the 48×48 PNG images

### 4. Excel Tools
- Excel file: `excel/ExcelChimpers.xlsm`
- VBA macro: `src/draw_nft.bas`
- Allows viewing Chimpers images directly in Excel with a 48×48 pixel grid


## Usage

### 1. Downloading Images from the Official Site:

```bash
python src/fetch_chimpers.py
```

- Downloads all Chimpers images (5555 total) into the `data/images/Chimpers_images/` directory
- Displays a progress bar during download
- Any failed downloads will automatically retry once
- Image download URL: https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png

### 2. Restoring Images to 48×48:

```bash
python src/restore_chimpers.py
```

- Restores all Chimpers images from 1080×1080 to 48×48 using edge-locked grid restoration algorithm
- Input: `data/images/Chimpers_images/`
- Output: `data/images/Chimpers_images_48x48/`
- Uses multi-process parallel processing for faster performance
- Algorithm: Two-stage precise search (0.001 pixel accuracy) with 2×2 region mode sampling

### 3. Extracting Pixel Data:

```bash
python src/get_pixels.py data/images/Chimpers_images_48x48 data/pixels_data/Chimpers_pixels_data Chimpers_pixels_data
```

- Processes all images in the specified directory
- Generates both CSV and TXT formats in one step
- CSV format: `Chimpers_pixels_data.csv` (with file_id column)
- TXT format: `Chimpers_pixels_data.txt` (compact format, one line per image)
- Displays progress and statistics

**Usage:**
```bash
# With parameters (recommended)
python src/get_pixels.py <image_dir> <output_dir> <output_name>

# Examples:
python src/get_pixels.py data/images/Chimpers_images_48x48 data/pixels_data/Chimpers_pixels_data Chimpers_pixels_data
python src/get_pixels.py  # Uses default: images directory, current directory output
```

### 4. Excel Tools:

- Open `excel/ExcelChimpers.xlsm` in Microsoft Excel
- Ensure macros are enabled
- Import pixel data from `Chimpers_pixels_data.txt` into the "Data" worksheet (column 2)
- Use named ranges: `CHIMPER_NUMBER` and `CHIMPER_START_NUM`
- The VBA macro will draw the Chimpers image in a 48×48 cell grid

## Requirements

### Python Dependencies
- Python 3.6+
- requests
- numpy
- pandas
- Pillow
- tqdm

### Other Requirements
- Sufficient disk space (approximately 500MB-1GB needed for image storage)
- Stable internet connection

## Installation

1. Clone the repository:

```bash
git clone https://github.com/yourusername/chimpers-utils.git
cd chimpers-utils
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Notes

- Downloading 5555 images may take some time, please keep your network connection stable
- Opening `Chimpers_pixels_data.csv` may require substantial memory (approximately 110MB)
- The restoration algorithm uses the highest accuracy edge-locked grid method (tested and verified)
- Processing 5555 images with `restore_chimpers.py` takes approximately 1.5-2 minutes with multi-process parallel processing
- The `get_pixels.py` script combines both extraction and formatting in one step for convenience

## License

MIT License

## Contributions

Issues and Pull Requests are welcome!