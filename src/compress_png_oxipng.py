#!/usr/bin/env python3
"""
使用 Oxipng 对 PNG 图片进行无损压缩
保持原文件不动，压缩后的文件保存到新目录
"""

import os
import subprocess
import sys
from pathlib import Path
from tqdm import tqdm
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed

def get_file_size(filepath):
    """获取文件大小（字节）"""
    return os.path.getsize(filepath)

def compress_png_oxipng(input_file, output_file, optimization_level=6):
    """
    使用 oxipng 压缩 PNG 文件
    
    参数:
        input_file: 输入文件路径
        output_file: 输出文件路径
        optimization_level: 优化级别 (0-6, 默认6，最高压缩)
    
    返回:
        (成功标志, 原始大小, 压缩后大小, 压缩率)
    """
    try:
        # 先复制文件到输出位置
        output_dir = os.path.dirname(output_file)
        if output_dir:  # 确保目录路径不为空
            os.makedirs(output_dir, exist_ok=True)
        shutil.copy2(input_file, output_file)
        
        # 使用 oxipng 压缩（原地压缩输出文件）
        # -o 优化级别 (0-6)
        # --strip safe 移除安全可移除的元数据
        # --alpha 优化 alpha 通道
        result = subprocess.run(
            [
                'oxipng',
                '-o', str(optimization_level),
                '--strip', 'safe',
                '--alpha',
                output_file
            ],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            original_size = get_file_size(input_file)
            compressed_size = get_file_size(output_file)
            compression_ratio = (1 - compressed_size / original_size) * 100 if original_size > 0 else 0
            return (True, original_size, compressed_size, compression_ratio)
        else:
            # 如果压缩失败，删除输出文件
            if os.path.exists(output_file):
                os.remove(output_file)
            return (False, 0, 0, 0)
            
    except subprocess.TimeoutExpired:
        if os.path.exists(output_file):
            os.remove(output_file)
        return (False, 0, 0, 0)
    except Exception as e:
        if os.path.exists(output_file):
            os.remove(output_file)
        return (False, 0, 0, 0)

def process_file(png_file, source_dir, output_dir, optimization_level):
    """处理单个文件的辅助函数（用于并发）"""
    input_path = str(png_file)
    output_path = os.path.join(output_dir, png_file.name)
    
    # 检查输出文件是否已存在
    if os.path.exists(output_path):
        return ('skipped', get_file_size(input_path), get_file_size(output_path), 0)
    
    # 压缩文件
    success, orig_size, comp_size, ratio = compress_png_oxipng(
        input_path,
        output_path,
        optimization_level
    )
    
    if success:
        return ('success', orig_size, comp_size, ratio)
    else:
        return ('failed', 0, 0, 0)

def main():
    """主函数"""
    # 默认配置
    source_dir = '_sources/images/official_png'
    output_dir = '_sources/images/official_png_compressed'
    optimization_level = 6  # 最高压缩级别
    max_workers = 4  # 并发线程数（oxipng 是 CPU 密集型，不要设置太高）
    
    # 解析命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] in ['-h', '--help']:
            print("""
用法: python3 compress_png_oxipng.py [选项]

选项:
  -s, --source DIR       源目录（默认: _sources/images/official_png）
  -o, --output DIR       输出目录（默认: 源目录名_compressed）
  -l, --level NUM        优化级别 0-6（默认: 6，最高压缩）
  -w, --workers NUM      并发线程数（默认: 4）

示例:
  # 压缩 official_png（默认）
  python3 compress_png_oxipng.py
  
  # 压缩 scaled_3840，使用级别2
  python3 compress_png_oxipng.py -s _sources/images/scaled_3840 -l 2
            """)
            return
        
        # 解析参数
        i = 1
        while i < len(sys.argv):
            arg = sys.argv[i]
            if arg in ['-s', '--source'] and i + 1 < len(sys.argv):
                source_dir = sys.argv[i + 1]
                i += 2
            elif arg in ['-o', '--output'] and i + 1 < len(sys.argv):
                output_dir = sys.argv[i + 1]
                i += 2
            elif arg in ['-l', '--level'] and i + 1 < len(sys.argv):
                optimization_level = int(sys.argv[i + 1])
                i += 2
            elif arg in ['-w', '--workers'] and i + 1 < len(sys.argv):
                max_workers = int(sys.argv[i + 1])
                i += 2
            else:
                i += 1
    
    # 如果没有指定输出目录，使用默认命名
    if output_dir == '_sources/images/official_png_compressed' and source_dir != '_sources/images/official_png':
        # 从源目录名生成输出目录名
        output_dir = source_dir + '_compressed'
    
    # 检查源目录
    if not os.path.exists(source_dir):
        print(f"❌ 源目录不存在: {source_dir}")
        sys.exit(1)
    
    # 获取所有 PNG 文件
    png_files = sorted(Path(source_dir).glob('*.png'))
    
    if not png_files:
        print(f"❌ 在 {source_dir} 中未找到 PNG 文件")
        sys.exit(1)
    
    print(f"📁 源目录: {source_dir}")
    print(f"📁 输出目录: {output_dir}")
    level_desc = "最高压缩" if optimization_level == 6 else f"级别 {optimization_level}"
    print(f"🔧 优化级别: {optimization_level} ({level_desc})")
    print(f"⚡ 并发数: {max_workers}")
    print(f"📊 找到 {len(png_files)} 个 PNG 文件")
    print(f"\n开始压缩...\n")
    
    # 统计信息
    total_original_size = 0
    total_compressed_size = 0
    success_count = 0
    failed_count = 0
    skipped_count = 0
    
    # 使用线程池并发处理
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        future_to_file = {
            executor.submit(process_file, png_file, source_dir, output_dir, optimization_level): png_file
            for png_file in png_files
        }
        
        # 处理完成的任务
        with tqdm(total=len(png_files), desc="压缩进度") as pbar:
            for future in as_completed(future_to_file):
                png_file = future_to_file[future]
                try:
                    status, orig_size, comp_size, ratio = future.result()
                    
                    if status == 'success':
                        success_count += 1
                        total_original_size += orig_size
                        total_compressed_size += comp_size
                    elif status == 'skipped':
                        skipped_count += 1
                        total_original_size += orig_size
                        total_compressed_size += comp_size
                    else:
                        failed_count += 1
                        
                except Exception as e:
                    failed_count += 1
                    print(f"\n处理 {png_file.name} 时出错: {str(e)}")
                
                finally:
                    pbar.update(1)
                    pbar.set_postfix({
                        "成功": success_count,
                        "失败": failed_count,
                        "跳过": skipped_count
                    })
    
    # 输出统计信息
    print(f"\n{'='*60}")
    print(f"✅ 压缩完成！")
    print(f"{'='*60}")
    print(f"总文件数: {len(png_files)}")
    print(f"成功: {success_count} 个")
    print(f"失败: {failed_count} 个")
    print(f"跳过: {skipped_count} 个（已存在）")
    print(f"\n文件大小统计:")
    print(f"原始总大小: {total_original_size:,} 字节 ({total_original_size/1024/1024:.2f} MB)")
    print(f"压缩总大小: {total_compressed_size:,} 字节 ({total_compressed_size/1024/1024:.2f} MB)")
    
    if total_original_size > 0:
        total_ratio = (1 - total_compressed_size / total_original_size) * 100
        saved = total_original_size - total_compressed_size
        print(f"压缩率: {total_ratio:.2f}%")
        print(f"节省空间: {saved:,} 字节 ({saved/1024/1024:.2f} MB)")
    
    print(f"\n输出目录: {os.path.abspath(output_dir)}")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
