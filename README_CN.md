# Chimpers Utils

这是一个非官方的 Chimpers 资源和工具库，包括原始 5555 个 Chimpers 的 PNG 图片，每个图片的像素数据等

## Chimpers资源

### 1. 原始图像 (5555 PNG)
- 资源位于 `data/images/Chimpers_images.zip`（解压到 `data/images/Chimpers_images/`）
- 图片名称：1.png, 2.png, 3.png, ... 5555.png
- 原始尺寸：1080×1080 像素
- 图片从 https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/ 下载
- 使用 `fetch_chimpers.py` 从官网下载

### 2. 还原图像 (48×48 PNG)
- 资源位于 `data/images/Chimpers_images_48x48/` 或 `data/images/Chimpers_images_48x48.zip`
- 图片名称：1.png, 2.png, 3.png, ... 5555.png
- 还原尺寸：48×48 像素
- 使用 `restore_chimpers.py` 通过边缘锁定网格恢复算法还原（精度最高）

### 3. 像素数据
- 资源位于 `data/pixels_data/Chimpers_pixels_data/` 或 `data/pixels_data/Chimpers_pixels_data.zip`
- 有 CSV 和 TXT 两种格式
- 共 5555 行，每行是一张图片的像素值（48×48 = 2304 个像素）
- 每个像素值是16进制表示的RGBA颜色值，RRGGBBAA
- 该像素数据是用 `get_pixels.py` 从 48×48 PNG 图片中提取的

### 4. Excel 工具
- Excel 文件：`excel/ExcelChimpers.xlsm`
- VBA 宏代码：`src/draw_nft.bas`
- 可在 Excel 中直接查看 Chimpers 图片，使用 48×48 像素网格显示


## 使用方法

### 1. 从官网下载图片：

```bash
python src/fetch_chimpers.py
```
- 将在 data/images/Chimpers_images/ 目录下下载所有 Chimpers 图片（共5555个）
- 下载过程中显示进度条
- 失败的下载会自动重试一次
- 图片下载地址：https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png

### 2. 提取像素数据：

```bash
python src/extract_chimpers_pixels.py
```
- 处理 data/images/Chimpers_images/ 目录下的所有图片
- 生成 Chimpers_pixels_data.csv 文件
- 显示处理进度和统计信息

### 3. 格式化数据：

```bash
python src/format_chimpers_pixels.py
```
- 读取 Chimpers_pixels_data.csv
- 生成 Chimpers_pixels_data.txt
- 显示处理结果统计



## 环境要求

### Python 依赖
- Python 3.6+
- requests
- numpy
- pandas
- Pillow
- tqdm

### 其他要求
- 足够的磁盘空间（约需要 500MB-1GB 用于存储图片）
- 稳定的网络连接

## 安装

1. 克隆仓库：

```bash
git clone https://github.com/yourusername/chimpers-utils.git
cd chimpers-utils
```

2. 安装依赖：

```bash
pip install -r requirements.txt
```

## 注意事项

- 下载5555个图片需要一些时间，请保持网络连接稳定
- 打开Chimpers_pixels_data.csv时需要较大内存

## License

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

