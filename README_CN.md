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

### 2. 48×48 像素真还原图（核心资源）

资源文件：
- chimpers_48x48_canonical_reconstruction.zip
- chimpers_48x48_canonical_reconstruction_transparent.zip

说明：
- 从官方 PNG 还原出的真实 48×48 像素图
- 像素严格对齐网格，不含插值或模糊
- 提供普通背景版与透明背景版
- 是所有像素数据与高清放大图的唯一真源

---

### 3. 高清整数倍放大图（保持像素风格）

资源文件：
- chimpers_1920_integer_scaled.zip
- chimpers_1920_integer_scaled_transparent.zip
- chimpers_3840_integer_scaled.zip
- chimpers_3840_integer_scaled_transparent.zip

说明：
- 基于 48×48 像素真源进行最近邻整数倍放大
- 不进行任何平滑或插值处理
- 像素边界清晰，完整保留像素风格
- 适合二创、设计、展示及视频素材等用途

---

### 4. 48×48 RGBA 像素数据集

资源文件：
- chimpers_pixels_48x48_rgba.zip

内容说明：
- 包含 CSV 与 TXT 两种格式
- 共 5,555 行，每行对应一张 Chimpers
- 每行包含 48×48 = 2,304 个像素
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
- 使用 Excel 单元格作为 48×48 像素网格
- 在 Excel 中直接绘制 Chimpers 图像
- 包含 VBA 宏，不进行任何网络访问或外部调用

---

## examples 目录说明

仓库中的 examples 目录仅用于结构与派生关系示意，不作为完整数据集发布。

其中包含少量示例，用于展示以下关系：

官方 PNG → 48×48 像素真源 → 1920 / 3840 放大图

完整数据请以 Releases 中的 ZIP 文件为准。

---

## src 目录说明（仅供维护与研究）

src 目录包含用于构建与处理数据的脚本，例如：
- fetch_chimpers.py：下载官方 PNG
- restore_chimpers.py：生成 48×48 像素真源
- remove_bg.py：生成透明背景版本
- build_scale.py：生成 1920 / 3840 放大图
- get_pixels.py：导出 RGBA 像素数据
- build_dist_archives.py：构建 Release 用 ZIP
- build_examples.py：生成 examples 示例目录

普通使用者无需运行这些脚本。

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

