import shutil
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

SRC_IMAGES = BASE_DIR / "_sources" / "images"
EXAMPLES = BASE_DIR / "examples"

# 你要展示的样例 NFT
TOKENS = [1, 420, 1337]

# 官方原图目录（假设里面是 1.png / 420.png 这种）
# 如果你用的是 1080 或 2209，任选一个即可
OFFICIAL_DIR = SRC_IMAGES / "official_png" 

# 来源目录 -> examples 里的目标文件名
MAP = [
    ("canonical_47", "47x47.png"),
    ("canonical_47_bg0", "47x47_transparent.png"),
    ("scaled_3995", "3995.png"),
    ("scaled_3995_bg0", "3995_transparent.png"),
]

def token_filename(token_id: int) -> str:
    # 你的源文件名格式：1.png / 420.png / 1337.png
    return f"{token_id}.png"

def main():
    EXAMPLES.mkdir(parents=True, exist_ok=True)

    for tid in TOKENS:
        folder = EXAMPLES / f"chimpers-{tid:04d}"
        folder.mkdir(parents=True, exist_ok=True)

        src_name = token_filename(tid)

        print(f"\n==> Chimpers #{tid} -> {folder.name}")

        # 1️⃣ 拷贝官方原图（示意用）
        official_src = OFFICIAL_DIR / src_name
        official_dst = folder / "official.png"

        if official_src.exists():
            shutil.copy2(official_src, official_dst)
            print("  [OK] official.png")
        else:
            print(f"  [SKIP] Missing official image: {official_src}")

        # 2️⃣ 拷贝像素与派生版本
        for src_dir_name, out_name in MAP:
            src_path = SRC_IMAGES / src_dir_name / src_name
            out_path = folder / out_name

            if not src_path.exists():
                print(f"  [SKIP] Missing: {src_path}")
                continue

            shutil.copy2(src_path, out_path)
            print(f"  [OK] {out_name}")

    print("\nDone ✅ examples generated")

if __name__ == "__main__":
    main()