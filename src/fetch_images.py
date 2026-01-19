#!/usr/bin/env python3
"""
通用图片下载脚本
支持自定义URL模板、ID范围、并发下载等
"""

import requests
import os
import sys
from tqdm import tqdm
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional


def download_image(
    item_id: int,
    url_template: str,
    output_dir: str,
    filename_template: Optional[str] = None,
    timeout: int = 30,
    retry_count: int = 3,
    retry_delay: float = 1.0
) -> tuple[bool, str, Optional[str]]:
    """
    下载单个图片文件
    
    参数:
        item_id: 项目ID（会替换URL模板中的{id}）
        url_template: URL模板，例如 "https://example.com/images/{id}.png"
        output_dir: 输出目录
        filename_template: 文件名模板，例如 "{id}.png"，如果为None则从URL提取
        timeout: 请求超时时间（秒）
        retry_count: 重试次数
        retry_delay: 重试延迟（秒）
    
    返回:
        (成功标志, 文件名, 错误信息)
    """
    # 构建URL
    url = url_template.format(id=item_id)
    
    # 构建文件名
    if filename_template:
        filename = filename_template.format(id=item_id)
    else:
        # 从URL提取文件名，如果没有扩展名则使用.png
        filename = url.split('/')[-1]
        if '.' not in filename:
            filename = f"{item_id}.png"
    
    filepath = os.path.join(output_dir, filename)
    
    # 如果文件已存在，跳过
    if os.path.exists(filepath):
        return (True, filename, None)
    
    # 重试机制
    last_error = None
    for attempt in range(retry_count):
        try:
            response = requests.get(url, stream=True, timeout=timeout)
            response.raise_for_status()
            
            # 保存文件
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return (True, filename, None)
            
        except requests.exceptions.RequestException as e:
            last_error = str(e)
            if attempt < retry_count - 1:
                time.sleep(retry_delay * (attempt + 1))  # 指数退避
            else:
                return (False, filename, last_error)
        except Exception as e:
            return (False, filename, f"未知错误: {str(e)}")
    
    return (False, filename, last_error)


def download_batch(
    url_template: str,
    output_dir: str,
    start_id: int = 1,
    end_id: int = 5555,
    max_workers: int = 20,
    filename_template: Optional[str] = None,
    timeout: int = 30,
    retry_count: int = 3
) -> dict:
    """
    批量下载图片文件
    
    参数:
        url_template: URL模板
        output_dir: 输出目录
        start_id: 起始ID
        end_id: 结束ID（包含）
        max_workers: 最大并发数
        filename_template: 文件名模板
        timeout: 请求超时时间
        retry_count: 重试次数
    
    返回:
        统计信息字典
    """
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 统计信息
    stats = {
        'total': end_id - start_id + 1,
        'success': 0,
        'failed': 0,
        'skipped': 0,
        'errors': []
    }
    
    # 创建进度条
    pbar = tqdm(total=stats['total'], desc="下载进度")
    
    try:
        # 使用线程池进行并发下载
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 创建所有下载任务
            future_to_id = {
                executor.submit(
                    download_image,
                    item_id,
                    url_template,
                    output_dir,
                    filename_template,
                    timeout,
                    retry_count
                ): item_id
                for item_id in range(start_id, end_id + 1)
            }
            
            # 处理完成的任务
            for future in as_completed(future_to_id):
                item_id = future_to_id[future]
                try:
                    success, filename, error = future.result()
                    
                    if success:
                        # 检查是否是新下载的还是已存在的
                        filepath = os.path.join(output_dir, filename)
                        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                            # 检查文件修改时间，如果很旧可能是之前就存在的
                            file_mtime = os.path.getmtime(filepath)
                            if file_mtime < time.time() - 60:  # 1分钟前
                                stats['skipped'] += 1
                            else:
                                stats['success'] += 1
                        else:
                            stats['success'] += 1
                    else:
                        stats['failed'] += 1
                        stats['errors'].append(f"{filename}: {error}")
                    
                except Exception as e:
                    stats['failed'] += 1
                    error_msg = f"处理 {item_id} 时出错: {str(e)}"
                    stats['errors'].append(error_msg)
                
                finally:
                    pbar.update(1)
                    pbar.set_postfix({
                        "成功": stats['success'],
                        "失败": stats['failed'],
                        "跳过": stats['skipped']
                    })
    
    finally:
        pbar.close()
    
    return stats


def main():
    """主函数 - 通用图片下载器"""
    # 默认配置（Chimpers）
    url_template = "https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png"
    output_dir = "data/images/official_png"
    start_id = 1
    end_id = 5555
    max_workers = 20
    filename_template = "{id}.png"
    
    # 解析命令行参数
    if len(sys.argv) > 1:
        if sys.argv[1] in ['-h', '--help']:
            print("""
用法: python3 fetch_images.py [选项]

选项:
  -u, --url-template URL     URL模板，使用 {id} 作为占位符
                             默认: https://chimp.lon1.cdn.digitaloceanspaces.com/assets/chimpers/pfp-pixel/{id}.png
  
  -o, --output-dir DIR       输出目录
                             默认: data/images/official_png
  
  -s, --start-id ID          起始ID（默认: 1）
  
  -e, --end-id ID            结束ID（默认: 5555）
  
  -w, --workers NUM          最大并发数（默认: 20）
  
  -f, --filename-template    文件名模板，使用 {id} 作为占位符
                             默认: {id}.png

预设配置:
  --preset chimpers          使用 Chimpers 默认配置（等同于不传参数）

示例:
  # 下载 Chimpers 图片（默认）
  python3 fetch_images.py
  
  # 使用预设配置
  python3 fetch_images.py --preset chimpers
  
  # 自定义URL和范围
  python3 fetch_images.py -u "https://api.example.com/images/{id}.jpg" -s 1 -e 100
  
  # 自定义输出目录和并发数
  python3 fetch_images.py -o data/images/custom -w 50
            """)
            return
        
        # 解析参数
        i = 1
        while i < len(sys.argv):
            arg = sys.argv[i]
            if arg in ['-u', '--url-template'] and i + 1 < len(sys.argv):
                url_template = sys.argv[i + 1]
                i += 2
            elif arg in ['-o', '--output-dir'] and i + 1 < len(sys.argv):
                output_dir = sys.argv[i + 1]
                i += 2
            elif arg in ['-s', '--start-id'] and i + 1 < len(sys.argv):
                start_id = int(sys.argv[i + 1])
                i += 2
            elif arg in ['-e', '--end-id'] and i + 1 < len(sys.argv):
                end_id = int(sys.argv[i + 1])
                i += 2
            elif arg in ['-w', '--workers'] and i + 1 < len(sys.argv):
                max_workers = int(sys.argv[i + 1])
                i += 2
            elif arg in ['-f', '--filename-template'] and i + 1 < len(sys.argv):
                filename_template = sys.argv[i + 1]
                i += 2
            elif arg == '--preset' and i + 1 < len(sys.argv):
                preset = sys.argv[i + 1]
                if preset == 'chimpers':
                    # 使用默认配置（已经是 chimpers）
                    pass
                else:
                    print(f"未知的预设配置: {preset}")
                    print("可用的预设: chimpers")
                    return
                i += 2
            else:
                i += 1
    
    print(f"开始下载图片...")
    print(f"URL模板: {url_template}")
    print(f"输出目录: {output_dir}")
    print(f"ID范围: {start_id} - {end_id}")
    print(f"并发数: {max_workers}")
    print()
    
    # 执行下载
    stats = download_batch(
        url_template=url_template,
        output_dir=output_dir,
        start_id=start_id,
        end_id=end_id,
        max_workers=max_workers,
        filename_template=filename_template
    )
    
    # 输出结果
    print(f"\n下载完成！")
    print(f"=" * 60)
    print(f"总计: {stats['total']} 个文件")
    print(f"成功: {stats['success']} 个")
    print(f"失败: {stats['failed']} 个")
    print(f"跳过: {stats['skipped']} 个（已存在）")
    print(f"输出目录: {os.path.abspath(output_dir)}")
    
    if stats['errors']:
        print(f"\n错误列表（前10个）:")
        for error in stats['errors'][:10]:
            print(f"  - {error}")
        if len(stats['errors']) > 10:
            print(f"  ... 还有 {len(stats['errors']) - 10} 个错误")


if __name__ == "__main__":
    main()
