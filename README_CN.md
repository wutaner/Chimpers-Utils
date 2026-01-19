# Chimpers Utils

Chimpers Utils 是一个非官方的 Chimpers 资源与工具仓库。

本项目对 Chimpers 官方图像进行系统整理与再加工，提供结构清晰、可复用的数据资产与工具，适用于研究、分析、二创以及算法或 on-chain 相关实验。

本项目为社区作品，不代表 Chimpers 官方立场。

---

## 如何使用（推荐方式）

如果你只是想下载和使用资源，请直接前往 GitHub Releases 页面：

https://github.com/wutaner/Chimpers-Utils/releases

所有完整数据集均已打包为 ZIP 文件并随 Release 发布，无需自行运行脚本。

---

## Releases 中包含的资源

### 1. 官方 Chimpers PNG 原图

资源文件：
- chimpers_official_png_1080_2209.zip

说明：
- 共 5,555 张官方 Chimpers PNG
- 每张图片的原始分辨率为 1080×1080 或 2209×2209（两者之一）
- 文件命名：1.png 至 5555.png
- 图像来源：https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/

---

### 2. 47×47 像素真还原图（核心资源）

资源文件：
- chimpers_47x47_canonical_reconstruction.zip
- chimpers_47x47_canonical_reconstruction_transparent.zip

说明：
- 从官方 PNG 还原出的真实 47×47 像素图
- 像素严格对齐网格，不含插值或模糊
- 提供普通背景版与透明背景版
- 是所有像素数据与高清放大图的唯一真源

---

### 3. 高清整数倍放大图（保持像素风格）

资源文件：
- chimpers_3995_integer_scaled.zip
- chimpers_3995_integer_scaled_transparent.zip

说明：
- 基于 47×47 像素真源进行最近邻整数倍放大（47 × 85 = 3995）
- 不进行任何平滑或插值处理
- 像素边界清晰，完整保留像素风格
- 适合二创、设计、展示及视频素材等用途

---

### 4. 47×47 RGBA 像素数据集

资源文件：
- chimpers_pixels_47x47_rgba.zip

内容说明：
- 包含 CSV 与 TXT 两种格式
- 共 5,555 行，每行对应一张 Chimpers
- 每行包含 47×47 = 2,209 个像素
- 每个像素以 16 进制 RGBA 表示（RRGGBBAA）
- 像素顺序为按行排列（从左到右、从上到下）

该数据集适用于：
- 数据分析
- 工具或脚本开发
- 生成艺术实验
- on-chain 或算法相关研究

---

### 5. ExcelChimpers（实验性工具）

资源文件：
- excelchimpers_toolkit.zip

说明：
- 使用 Excel 单元格作为 47×47 像素网格
- 在 Excel 中直接绘制 Chimpers 图像
- 包含 VBA 宏，不进行任何网络访问或外部调用

---

### 6. Chimpers 元数据（JSON）

资源文件：
- chimpers_metadata.zip

说明：
- 包含所有 Chimpers 的 JSON 元数据文件
- 共 5,555 个 JSON 文件，每个文件对应一张 Chimpers
- 文件命名：1.json 至 5555.json
- 数据来源：Chimpers 官方 API

---

## examples 目录说明

仓库中的 examples 目录仅用于结构与派生关系示意，不作为完整数据集发布。

其中包含少量示例，用于展示以下关系：

官方 PNG → 47×47 像素真源 → 3995 放大图

完整数据请以 Releases 中的 ZIP 文件为准。

---

## src 目录说明（仅供维护与研究）

src 目录包含用于构建与处理数据的脚本，例如：
- fetch_images.py：通用图片下载器（支持自定义 URL 模板、ID 范围、并发下载，默认配置为 Chimpers）
- fetch_json.py：通用 JSON 下载器（支持自定义 URL 模板、ID 范围、并发下载）
- restore_images.py：通用图片缩小工具（使用 NEAREST 算法缩小到指定尺寸，默认配置为 Chimpers 47×47）
- remove_bg.py：生成透明背景版本
- build_scale.py：生成 3995 放大图
- get_pixels.py：导出 RGBA 像素数据
- compress_png_oxipng.py：使用 oxipng 无损压缩 PNG
- build_dist_archives.py：构建 Release 用 ZIP
- build_examples.py：生成 examples 示例目录

普通使用者无需运行这些脚本。

### fetch_json.py 使用说明

通用 JSON 下载脚本，支持从 API 批量下载 JSON 元数据文件。

**基本用法：**
```bash
# 下载 Chimpers JSON 元数据（默认配置）
python3 src/fetch_json.py

# 自定义 URL 和 ID 范围
python3 src/fetch_json.py -u "https://api.example.com/v1/{id}" -s 1 -e 100

# 自定义输出目录和并发数
python3 src/fetch_json.py -o data/json/custom -w 50
```

**参数说明：**
- `-u, --url-template`：URL 模板，使用 `{id}` 作为占位符
- `-o, --output-dir`：输出目录（默认：`data/json/chimpers_metadata`）
- `-s, --start-id`：起始 ID（默认：1）
- `-e, --end-id`：结束 ID（默认：5555）
- `-w, --workers`：最大并发数（默认：20）
- `-f, --filename-template`：文件名模板（默认：`{id}.json`）

**默认配置：**
- URL：`https://chimper-main-api-o6op5yav6q-uc.a.run.app/v1/{id}`
- 输出目录：`data/json/chimpers_metadata`
- ID 范围：1-5555
- 并发数：20

### fetch_images.py 使用说明

通用图片下载脚本，支持从 URL 批量下载图片文件。

**基本用法：**
```bash
# 下载 Chimpers 图片（默认配置）
python3 src/fetch_images.py

# 使用预设配置
python3 src/fetch_images.py --preset chimpers

# 自定义 URL 和 ID 范围
python3 src/fetch_images.py -u "https://api.example.com/images/{id}.jpg" -s 1 -e 100

# 自定义输出目录和并发数
python3 src/fetch_images.py -o data/images/custom -w 50
```

**参数说明：**
- `-u, --url-template`：URL 模板，使用 `{id}` 作为占位符
- `-o, --output-dir`：输出目录（默认：`data/images/official_png`）
- `-s, --start-id`：起始 ID（默认：1）
- `-e, --end-id`：结束 ID（默认：5555）
- `-w, --workers`：最大并发数（默认：20）
- `-f, --filename-template`：文件名模板（默认：`{id}.png`）
- `--preset`：预设配置（目前支持：`chimpers`）

**默认配置（Chimpers）：**
- URL：`https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png`
- 输出目录：`data/images/official_png`
- ID 范围：1-5555
- 并发数：20
- 文件名：`{id}.png`

### restore_images.py 使用说明

通用图片缩小工具，使用 NEAREST 算法将图片缩小到指定尺寸。

**基本用法：**
```bash
# 使用默认配置（Chimpers: 47×47）
python3 src/restore_images.py

# 使用预设配置
python3 src/restore_images.py --preset chimpers

# 指定输入和输出目录
python3 src/restore_images.py -i _sources/images/official_png -o _sources/images/canonical_47

# 指定目标尺寸
python3 src/restore_images.py --target-size 48

# 完整自定义
python3 src/restore_images.py -i input_dir -o output_dir --target-size 32
```

**参数说明：**
- `-i, --input-dir`：输入图片目录（默认：`_sources/images/official_png`）
- `-o, --output-dir`：输出目录（默认：`_sources/images/canonical_47`）
- `-s, --target-size`：目标尺寸（默认：47，即 47×47）
- `--preset`：预设配置（目前支持：`chimpers`）

**默认配置（Chimpers）：**
- 输入目录：`_sources/images/official_png`
- 输出目录：`_sources/images/canonical_47`
- 目标尺寸：47×47
- 算法：NEAREST（最近邻，保持像素风格）

---

## 环境要求（仅当需要运行脚本）

- Python 3.8 及以上
- Pillow
- numpy
- pandas
- requests
- tqdm

---

## 注意事项

- 数据集体量较大，请预留足够磁盘空间
- CSV 文件在部分表格软件中打开可能需要较高内存
- GitHub 自动生成的 Source code (zip) 仅包含源码，不包含数据集

---

## License

MIT License

---

## 贡献

欢迎提交 Issue 和 Pull Request。如有新的工具、分析方法或二创思路，也欢迎交流。

