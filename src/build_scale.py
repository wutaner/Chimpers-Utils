#!/usr/bin/env python3
"""
通用的图片放大脚本：将小图按整数倍放大
使用NEAREST算法，保持像素风格
"""

from PIL import Image
import os
import argparse
from pathlib import Path
from tqdm import tqdm
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def scale_image(img, scale):
    """使用NEAREST算法放大图片"""
    return img.resize(
        (img.width * scale, img.height * scale),
        resample=Image.Resampling.NEAREST
    )

def get_project_root():
    """获取项目根目录"""
    script_dir = Path(__file__).parent.resolve()
    if script_dir.name == "src":
        return script_dir.parent
    return script_dir

def main():
    parser = argparse.ArgumentParser(
        description="将图片按整数倍放大（使用NEAREST算法）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用默认值（47×47 -> 3995×3995）
  python build_scale.py

  # 指定源目录和输出目录
  python build_scale.py -s canonical_47 -o scaled_3995

  # 指定源尺寸和缩放比例
  python build_scale.py --source-size 47 --scale 85

  # 指定源尺寸和目标尺寸
  python build_scale.py --source-size 47 --target-size 3995
        """
    )
    
    project_root = get_project_root()
    default_src = project_root / "_sources" / "images" / "canonical_47"
    default_out = project_root / "_sources" / "images" / "scaled_3995"
    
    parser.add_argument(
        "-s", "--src-dir",
        type=str,
        default=str(default_src),
        help=f"源图片目录（默认: {default_src.name}）"
    )
    
    parser.add_argument(
        "-o", "--out-dir",
        type=str,
        default=str(default_out),
        help=f"输出目录（默认: {default_out.name}）"
    )
    
    parser.add_argument(
        "--source-size",
        type=int,
        default=47,
        help="源图片尺寸（默认: 47，即47×47）"
    )
    
    scale_group = parser.add_mutually_exclusive_group()
    scale_group.add_argument(
        "--scale",
        type=int,
        help="缩放比例（例如：85，表示放大85倍）"
    )
    scale_group.add_argument(
        "--target-size",
        type=int,
        help="目标尺寸（例如：3995，表示放大到3995×3995）"
    )
    
    parser.add_argument(
        "-w", "--workers",
        type=int,
        default=4,
        help="并发线程数（默认: 4）"
    )
    
    args = parser.parse_args()
    
    # 确定缩放比例
    source_size = args.source_size
    if args.scale:
        scale = args.scale
    elif args.target_size:
        scale = args.target_size // source_size
        if args.target_size % source_size != 0:
            print(f"警告: 目标尺寸 {args.target_size} 不是源尺寸 {source_size} 的整数倍")
            print(f"将使用缩放比例 {scale}，实际输出尺寸: {source_size * scale}")
    else:
        # 默认：47 -> 3995 (47 * 85 = 3995)
        scale = 85
    
    target_size = source_size * scale
    
    # 解析路径
    src_dir = Path(args.src_dir)
    if not src_dir.is_absolute():
        src_dir = project_root / args.src_dir
    
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = project_root / args.out_dir
    
    # 创建输出目录
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # 检查源目录
    if not src_dir.exists():
        print(f"错误: 源目录不存在: {src_dir}")
        return
    
    # 获取所有PNG文件
    files = sorted([
        f for f in src_dir.glob("*.png")
    ])
    
    if not files:
        print(f"错误: 在 {src_dir} 中未找到PNG文件")
        return
    
    print(f"源目录: {src_dir}")
    print(f"输出目录: {out_dir}")
    print(f"源尺寸: {source_size}×{source_size}")
    print(f"缩放比例: {scale}x")
    print(f"目标尺寸: {target_size}×{target_size}")
    print(f"并发线程数: {args.workers}")
    print(f"找到 {len(files)} 张图片\n")
    
    # 处理图片的函数
    def process_one(file_path):
        """处理单个图片"""
        try:
            img = Image.open(file_path).convert("RGBA")
            
            # 安全检查
            if img.size != (source_size, source_size):
                raise ValueError(f"{file_path.name} 不是 {source_size}×{source_size}，实际尺寸: {img.size}")
            
            img_scaled = scale_image(img, scale)
            out_path = out_dir / file_path.name
            # 使用 compress_level=1 加快保存速度
            img_scaled.save(out_path, compress_level=1)
            return ('success', file_path.name, None)
        except Exception as e:
            return ('failed', file_path.name, str(e))
    
    # 统计信息
    success_count = 0
    error_count = 0
    
    # 使用线程池并发处理
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        # 提交所有任务
        future_to_file = {
            executor.submit(process_one, file_path): file_path
            for file_path in files
        }
        
        # 处理完成的任务
        with tqdm(total=len(files), desc="处理进度") as pbar:
            for future in as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    status, filename, error = future.result()
                    
                    if status == 'success':
                        success_count += 1
                    else:
                        error_count += 1
                        print(f"\n错误处理 {filename}: {error}")
                        
                except Exception as e:
                    error_count += 1
                    print(f"\n处理 {file_path.name} 时出错: {str(e)}")
                
                finally:
                    pbar.update(1)
                    pbar.set_postfix({
                        "成功": success_count,
                        "失败": error_count
                    })
    
    print(f"\n{'='*60}")
    print(f"处理完成！")
    print(f"{'='*60}")
    print(f"成功: {success_count} 张")
    print(f"失败: {error_count} 张")
    print(f"输出目录: {out_dir}")

if __name__ == "__main__":
    main()