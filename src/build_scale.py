from PIL import Image
import os

# SRC_DIR = "../_sources/images/canonical_48"
# OUT_1920 = "../_sources/images/scaled_1920"
# OUT_3840 = "../_sources/images/scaled_3840"

SRC_DIR = "../_sources/images/canonical_48_bg0"
OUT_1920 = "../_sources/images/scaled_1920_bg0"
# OUT_3840 = "../_sources/images/scaled_3840_bg0"

SCALE_1920 = 40   # 48 * 40 = 1920
# SCALE_3840 = 80   # 48 * 80 = 3840

def ensure_dirs():
    os.makedirs(OUT_1920, exist_ok=True)
    # os.makedirs(OUT_3840, exist_ok=True)

def scale_image(img, scale):
    return img.resize(
        (img.width * scale, img.height * scale),
        resample=Image.Resampling.NEAREST
    )

def main():
    ensure_dirs()

    files = sorted([
        f for f in os.listdir(SRC_DIR)
        if f.lower().endswith(".png")
    ])

    print(f"Found {len(files)} images")

    for i, name in enumerate(files, 1):
        src_path = os.path.join(SRC_DIR, name)

        img = Image.open(src_path).convert("RGBA")

        # 安全检查：确保真的是 48x48
        if img.size != (48, 48):
            raise ValueError(f"{name} is not 48x48, got {img.size}")

        img_1920 = scale_image(img, SCALE_1920)
        # img_3840 = scale_image(img, SCALE_3840)

        img_1920.save(os.path.join(OUT_1920, name))
        # img_3840.save(os.path.join(OUT_3840, name))

        if i % 500 == 0 or i == len(files):
            print(f"Processed {i}/{len(files)}")

    print("Done ✅")

if __name__ == "__main__":
    main()