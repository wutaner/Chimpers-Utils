#!/usr/bin/env python3
"""
使用颜色表方法压缩像素数据
将每个图片的像素数据压缩为二进制 .dat 文件
"""

import os
import sys
import struct
from pathlib import Path
from tqdm import tqdm

def compress_pixels_with_palette(pixel_hex_string):
    """
    使用颜色表压缩像素数据
    
    参数:
        pixel_hex_string: 字符串，每8个字符代表一个RGBA像素值（RRGGBBAA格式）
    
    返回:
        bytes: 压缩后的二进制数据
    """
    # 解析像素数据：每8个字符为一个像素
    pixel_count = len(pixel_hex_string) // 8
    pixels = []
    
    for i in range(pixel_count):
        hex_str = pixel_hex_string[i*8:(i+1)*8]
        rgba_value = int(hex_str, 16)
        pixels.append(rgba_value)
    
    # 提取唯一颜色并创建颜色表
    unique_colors = list(set(pixels))
    palette_size = len(unique_colors)
    
    # 创建颜色到索引的映射
    color_to_index = {color: idx for idx, color in enumerate(unique_colors)}
    
    # 确定索引大小
    if palette_size <= 256:
        index_size = 1  # 1字节索引
        index_format = 'B'  # unsigned char
    elif palette_size <= 65536:
        index_size = 2  # 2字节索引
        index_format = 'H'  # unsigned short
    else:
        # 如果颜色数超过65536，使用4字节索引（理论上不会发生，但为了安全）
        index_size = 4
        index_format = 'I'  # unsigned int
    
    # 构建二进制数据
    data = bytearray()
    
    # 文件头：
    # 1. 索引大小（1字节）：1=1字节索引, 2=2字节索引, 4=4字节索引
    data.append(index_size)
    
    # 2. 颜色表大小（根据索引大小决定）
    if index_size == 1:
        data.append(palette_size)  # 1字节表示颜色数（最多255）
    elif index_size == 2:
        data.extend(struct.pack('<H', palette_size))  # 2字节表示颜色数
    else:
        data.extend(struct.pack('<I', palette_size))  # 4字节表示颜色数
    
    # 3. 颜色表数据：每个颜色4字节（RGBA）
    for color in unique_colors:
        r = (color >> 24) & 0xFF
        g = (color >> 16) & 0xFF
        b = (color >> 8) & 0xFF
        a = color & 0xFF
        data.extend(struct.pack('BBBB', r, g, b, a))
    
    # 4. 像素索引数据
    for pixel in pixels:
        index = color_to_index[pixel]
        data.extend(struct.pack(f'<{index_format}', index))
    
    return bytes(data), palette_size, index_size


def decompress_pixels_from_dat(dat_file_path):
    """
    从.dat文件解压像素数据（用于验证）
    
    返回:
        list: RGBA像素值列表
    """
    with open(dat_file_path, 'rb') as f:
        # 读取索引大小
        index_size = struct.unpack('B', f.read(1))[0]
        
        # 读取颜色表大小
        if index_size == 1:
            palette_size = struct.unpack('B', f.read(1))[0]
        elif index_size == 2:
            palette_size = struct.unpack('<H', f.read(2))[0]
        else:
            palette_size = struct.unpack('<I', f.read(4))[0]
        
        # 读取颜色表
        palette = []
        for _ in range(palette_size):
            r, g, b, a = struct.unpack('BBBB', f.read(4))
            rgba = (r << 24) | (g << 16) | (b << 8) | a
            palette.append(rgba)
        
        # 读取像素索引
        pixels = []
        if index_size == 1:
            index_format = 'B'
        elif index_size == 2:
            index_format = 'H'
        else:
            index_format = 'I'
        
        pixel_count = 47 * 47  # 已知是47x47
        for _ in range(pixel_count):
            if index_size == 1:
                index = struct.unpack('B', f.read(1))[0]
            elif index_size == 2:
                index = struct.unpack('<H', f.read(2))[0]
            else:
                index = struct.unpack('<I', f.read(4))[0]
            pixels.append(palette[index])
        
        return pixels


def main():
    """主函数"""
    # 解析命令行参数
    if len(sys.argv) >= 2:
        input_file = sys.argv[1]
    else:
        input_file = 'data/pixels_data/Chimpers_pixels_data_transparent/Chimpers_pixels_data_transparent.txt'
    
    if len(sys.argv) >= 3:
        output_dir = sys.argv[2]
    else:
        output_dir = 'data/pixels_data/compressed'
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 读取输入文件
    print(f"读取像素数据文件: {input_file}")
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    total_files = len(lines)
    print(f"找到 {total_files} 个图片的像素数据")
    
    # 统计信息
    total_original_size = 0
    total_compressed_size = 0
    palette_sizes = []
    index_sizes = []
    
    # 处理每个图片
    print(f"\n开始压缩，输出目录: {output_dir}")
    for idx, line in enumerate(tqdm(lines, desc="压缩进度")):
        line = line.strip()
        if not line:
            continue
        
        # 压缩像素数据
        compressed_data, palette_size, index_size = compress_pixels_with_palette(line)
        
        # 保存为.dat文件
        output_file = os.path.join(output_dir, f"{idx+1}.dat")
        with open(output_file, 'wb') as f:
            f.write(compressed_data)
        
        # 统计
        original_size = len(line)  # 原始文本大小（字节）
        compressed_size = len(compressed_data)
        total_original_size += original_size
        total_compressed_size += compressed_size
        palette_sizes.append(palette_size)
        index_sizes.append(index_size)
    
    # 输出统计信息
    print(f"\n压缩完成！")
    print(f"=" * 60)
    print(f"处理文件数: {total_files}")
    print(f"原始总大小: {total_original_size:,} 字节 ({total_original_size/1024/1024:.2f} MB)")
    print(f"压缩总大小: {total_compressed_size:,} 字节 ({total_compressed_size/1024/1024:.2f} MB)")
    print(f"压缩率: {total_compressed_size/total_original_size*100:.2f}%")
    print(f"平均文件大小: {total_compressed_size/total_files:.1f} 字节")
    print(f"平均颜色数: {sum(palette_sizes)/len(palette_sizes):.1f}")
    print(f"使用1字节索引: {index_sizes.count(1)} 个文件")
    print(f"使用2字节索引: {index_sizes.count(2)} 个文件")
    if 4 in index_sizes:
        print(f"使用4字节索引: {index_sizes.count(4)} 个文件")
    print(f"=" * 60)
    
    # 显示一些示例文件的详细信息
    print(f"\n示例文件详情（前5个）:")
    for i in range(min(5, total_files)):
        dat_file = os.path.join(output_dir, f"{i+1}.dat")
        if os.path.exists(dat_file):
            file_size = os.path.getsize(dat_file)
            print(f"  {i+1}.dat: {file_size} 字节, {palette_sizes[i]} 种颜色, "
                  f"{'1字节' if index_sizes[i] == 1 else '2字节' if index_sizes[i] == 2 else '4字节'}索引")


if __name__ == "__main__":
    main()
