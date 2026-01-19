#!/usr/bin/env python3
"""
通用图片缩小脚本
使用NEAREST算法将图片缩小到指定尺寸
"""

import os
import argparse
from pathlib import Path
from PIL import Image
from tqdm import tqdm
import time


def get_project_root():
    """获取项目根目录"""
    script_dir = Path(__file__).parent.resolve()
    if script_dir.name == "src":
        return script_dir.parent
    return script_dir


def convert_one_simple(in_path: Path, out_path: Path, target_size: int):
    """
    使用NEAREST算法缩小图片到指定尺寸
    
    Args:
        in_path: 输入图片路径
        out_path: 输出图片路径
        target_size: 目标尺寸（例如47表示47x47）
    """
    # 读取原图
    img = Image.open(in_path).convert("RGBA")
    
    # 使用NEAREST算法缩小到目标尺寸
    img_resized = img.resize((target_size, target_size), resample=Image.Resampling.NEAREST)
    
    # 保存输出
    img_resized.save(out_path)


def main():
    """主函数：通用图片缩小工具"""
    parser = argparse.ArgumentParser(
        description="使用NEAREST算法将图片缩小到指定尺寸",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用默认配置（Chimpers: 47x47）
  python restore_images.py

  # 指定输入和输出目录
  python restore_images.py -i _sources/images/official_png -o _sources/images/canonical_47

  # 指定目标尺寸
  python restore_images.py --target-size 48

  # 完整自定义
  python restore_images.py -i input_dir -o output_dir --target-size 32
        """
    )
    
    project_root = get_project_root()
    
    # 默认配置（Chimpers）
    default_input = project_root / "_sources" / "images" / "official_png"
    default_output = project_root / "_sources" / "images" / "canonical_47"
    default_size = 47
    
    parser.add_argument(
        "-i", "--input-dir",
        type=str,
        default=str(default_input),
        help=f"输入图片目录（默认: {default_input.name}）"
    )
    
    parser.add_argument(
        "-o", "--output-dir",
        type=str,
        default=str(default_output),
        help=f"输出目录（默认: {default_output.name}）"
    )
    
    parser.add_argument(
        "-s", "--target-size",
        type=int,
        default=default_size,
        help=f"目标尺寸（默认: {default_size}，即{default_size}×{default_size}）"
    )
    
    parser.add_argument(
        "--preset",
        type=str,
        choices=['chimpers'],
        help="预设配置（chimpers: 47x47）"
    )
    
    args = parser.parse_args()
    
    # 如果使用预设，覆盖默认值
    if args.preset == 'chimpers':
        args.target_size = 47
        if args.input_dir == str(default_input):
            args.input_dir = str(default_input)
        if args.output_dir == str(default_output):
            args.output_dir = str(default_output)
    
    # 解析路径
    input_dir = Path(args.input_dir)
    if not input_dir.is_absolute():
        input_dir = project_root / args.input_dir
    
    output_dir = Path(args.output_dir)
    if not output_dir.is_absolute():
        output_dir = project_root / args.output_dir
    
    target_size = args.target_size
    
    # 创建输出目录
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 检查输入目录是否存在
    if not input_dir.exists():
        print(f"错误：找不到输入目录: {input_dir}")
        return
    
    # 获取所有PNG文件
    files = sorted([
        f for f in input_dir.glob("*.png")
    ])
    
    if not files:
        print(f"错误：在 {input_dir} 中未找到PNG文件")
        return
    
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print(f"目标尺寸: {target_size}×{target_size}")
    print(f"找到 {len(files)} 个文件需要处理\n")
    
    # 处理每个文件
    success_count = 0
    error_count = 0
    start_time = time.time()
    
    for file_path in tqdm(files, desc="处理进度", unit="张"):
        try:
            out_path = output_dir / file_path.name
            convert_one_simple(file_path, out_path, target_size)
            success_count += 1
        except Exception as e:
            print(f"\n错误处理 {file_path.name}: {e}")
            error_count += 1
    
    elapsed = time.time() - start_time
    
    print(f"\n{'='*60}")
    print(f"处理完成！")
    print(f"{'='*60}")
    print(f"成功: {success_count} 个")
    print(f"失败: {error_count} 个")
    print(f"总耗时: {elapsed:.2f} 秒")
    if success_count > 0:
        print(f"平均速度: {success_count/elapsed:.2f} 张/秒")
    print(f"输出目录: {output_dir}")


if __name__ == "__main__":
    main()
