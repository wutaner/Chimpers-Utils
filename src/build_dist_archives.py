import shutil
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

SRC_IMAGES = BASE_DIR / "_sources" / "images"
DIST_DIR = BASE_DIR / "dist"

# 源目录 -> 发布数据集名称
DATASETS = {
    "official_png": "chimpers_official_png_1080_2209",

    "canonical_48": "chimpers_48x48_canonical_reconstruction",
    "canonical_48_bg0": "chimpers_48x48_canonical_reconstruction_transparent",
    "scaled_1920": "chimpers_1920_integer_scaled",
    "scaled_1920_bg0": "chimpers_1920_integer_scaled_transparent",
    "scaled_3840": "chimpers_3840_integer_scaled",
    "scaled_3840_bg0": "chimpers_3840_integer_scaled_transparent",
}

def build_dataset(src_dir: Path, dataset_name: str):
    """
    从 _sources/images/src_dir
    -> dist/dataset_name/
    -> dist/dataset_name.zip
    """
    print(f"\n==> Building {dataset_name}")

    tmp_dir = DIST_DIR / dataset_name
    zip_path = DIST_DIR / f"{dataset_name}.zip"

    # 清理旧产物
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    if zip_path.exists():
        zip_path.unlink()

    tmp_dir.mkdir(parents=True)

    src_path = SRC_IMAGES / src_dir
    if not src_path.exists():
        print(f"  [SKIP] Source not found: {src_path}")
        return

    # 拷贝 PNG
    png_files = list(src_path.glob("*.png"))
    if not png_files:
        print(f"  [WARN] No PNG files in {src_path}")
        return

    for f in png_files:
        shutil.copy2(f, tmp_dir / f.name)

    print(f"  Copied {len(png_files)} PNG files")

    # 打 zip（zip 里会包含顶层目录）
    shutil.make_archive(
        base_name=str(DIST_DIR / dataset_name),
        format="zip",
        root_dir=DIST_DIR,
        base_dir=dataset_name
    )

    # 删除临时目录，只留下 zip
    shutil.rmtree(tmp_dir)

    print(f"  Created {zip_path.name}")

def main():
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    for src_name, dataset_name in DATASETS.items():
        build_dataset(src_name, dataset_name)

    print("\nAll datasets built successfully ✅")

if __name__ == "__main__":
    main()