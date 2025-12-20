from PIL import Image
import os, glob, math, sys

def dist(c1, c2):
    return math.sqrt(sum((a-b)*(a-b) for a,b in zip(c1, c2)))

def most_common_border_color(img):
    px = img.load()
    w, h = img.size
    colors = {}
    for x in range(w):
        for y in (0, h-1):
            c = px[x, y][:3]
            colors[c] = colors.get(c, 0) + 1
    for y in range(h):
        for x in (0, w-1):
            c = px[x, y][:3]
            colors[c] = colors.get(c, 0) + 1
    return max(colors.items(), key=lambda kv: kv[1])[0]

def remove_bg(in_path, out_path, threshold=18):
    img = Image.open(in_path).convert("RGBA")
    bg = most_common_border_color(img)
    data = img.getdata()

    new_data = []
    for r,g,b,a in data:
        if dist((r,g,b), bg) <= threshold:
            new_data.append((r,g,b,0))
        else:
            new_data.append((r,g,b,a))

    img.putdata(new_data)
    img.save(out_path)

def main():
    if len(sys.argv) < 3:
        print("用法: python3 remove_bg.py <输入目录> <输出目录> [threshold]")
        sys.exit(1)

    input_dir  = sys.argv[1]
    output_dir = sys.argv[2]
    threshold  = int(sys.argv[3]) if len(sys.argv) > 3 else 18

    os.makedirs(output_dir, exist_ok=True)

    files = []
    for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
        files.extend(glob.glob(os.path.join(input_dir, ext)))

    files.sort()

    print(f"共找到 {len(files)} 张图片，threshold={threshold}")

    for i, f in enumerate(files, 1):
        name = os.path.splitext(os.path.basename(f))[0]
        out  = os.path.join(output_dir, name + ".png")
        remove_bg(f, out, threshold)
        if i % 200 == 0 or i == len(files):
            print(f"进度 {i}/{len(files)}")

    print("完成 ✅")

if __name__ == "__main__":
    main()
