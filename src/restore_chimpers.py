import os
import sys
import multiprocessing
from pathlib import Path
import numpy as np
from PIL import Image
from tqdm import tqdm
from concurrent.futures import ProcessPoolExecutor, as_completed

SEG = 48  # 目标输出尺寸（48x48）
IN_EXTS = {".png", ".jpg", ".jpeg", ".webp"}  # 你的源可能混合，先都支持

# ---------- 边缘锁定网格搜索（完整版：两阶段精确搜索） ----------
def find_best_grid_params(projection: np.ndarray, num_cells: int):
    """
    通过边缘投影寻找最佳的 (start, step)。
    使用两阶段搜索：先粗搜索找到大致区域，再细搜索精确位置。
    projection: 1D 数组，表示某一维度的边缘强度（梯度和）。
    num_cells: 目标格数 (48)
    """
    length = len(projection)
    theory_step = length / num_cells
    
    # 第一阶段：粗搜索（步长 0.05，快速定位最佳区域）
    coarse_step = 0.05
    step_search_min = theory_step - 0.2
    step_search_max = theory_step + 0.2
    step_candidates_coarse = np.arange(step_search_min, step_search_max, coarse_step)
    
    best_score = -1
    best_start = 0.0
    best_step = theory_step
    
    # 粗搜索
    for step in step_candidates_coarse:
        # start 搜索步长也放宽到 1.0
        for start in np.arange(0, step, 1.0):
            grid_lines = start + np.arange(num_cells + 1) * step
            valid_lines = grid_lines[(grid_lines >= 0) & (grid_lines < length)].astype(int)
            
            if len(valid_lines) < num_cells:
                continue
                
            score = np.sum(projection[valid_lines])
            if score > best_score:
                best_score = score
                best_start = start
                best_step = step
    
    # 第二阶段：细搜索（在最佳区域周围精确搜索，步长 0.001）
    fine_step = 0.001
    step_range = 0.05  # 在最佳 step 周围 ±0.05 范围内细搜
    start_range = 1.0   # 在最佳 start 周围 ±1.0 范围内细搜
    
    step_candidates_fine = np.arange(
        max(step_search_min, best_step - step_range),
        min(step_search_max, best_step + step_range),
        fine_step
    )
    
    for step in step_candidates_fine:
        start_min = max(0, best_start - start_range)
        start_max = min(step, best_start + start_range)
        for start in np.arange(start_min, start_max, 0.1):
            grid_lines = start + np.arange(num_cells + 1) * step
            valid_lines = grid_lines[(grid_lines >= 0) & (grid_lines < length)].astype(int)
            
            if len(valid_lines) < num_cells:
                continue
                
            score = np.sum(projection[valid_lines])
            if score > best_score:
                best_score = score
                best_start = start
                best_step = step
                
    return best_start, best_step

def get_project_root():
    """获取项目根目录（Chimpers-Utils）"""
    # 获取当前脚本所在目录
    script_dir = Path(__file__).parent.resolve()
    # 如果脚本在 src/ 目录下，项目根目录是上一级
    if script_dir.name == "src":
        return script_dir.parent
    # 否则返回脚本所在目录
    return script_dir

def resolve_path(path_str: str, base_dir: Path) -> Path:
    """解析路径：如果是相对路径，基于base_dir；如果是绝对路径，直接使用"""
    path = Path(path_str)
    if path.is_absolute():
        return path
    return base_dir / path

def convert_one(in_path: Path, out_path: Path):
    """
    转换单张图片（使用完整版边缘锁定网格恢复算法）
    支持任意尺寸的像素图恢复为 48x48
    """
    img = Image.open(in_path).convert("RGBA")
    arr = np.array(img)
    H, W, _ = arr.shape

    # 检查尺寸是否合理（至少是目标尺寸）
    if W < SEG or H < SEG:
        raise ValueError(f"{in_path.name}: input size {W}x{H} is smaller than target {SEG}x{SEG}")

    # --- 1. 计算边缘强度 (使用RGB差异而非灰度) ---
    # 使用RGB差异能更好地检测颜色边界，对像素图更准确
    rgb_arr = arr[..., :3].astype(np.int32)  # 转为int32避免溢出
    
    # 列方向差异（垂直边缘）
    diff_col_rgb = np.abs(np.diff(rgb_arr, axis=1, prepend=rgb_arr[:, :1, :]))
    # 使用L1距离（曼哈顿距离）计算RGB差异
    diff_col = np.sum(diff_col_rgb, axis=2)
    
    # 行方向差异（水平边缘）
    diff_row_rgb = np.abs(np.diff(rgb_arr, axis=0, prepend=rgb_arr[:1, :, :]))
    diff_row = np.sum(diff_row_rgb, axis=2)
    
    # --- 2. 投影边缘 (Projection) ---
    proj_x = np.sum(diff_col, axis=0)
    proj_y = np.sum(diff_row, axis=1)
    
    # --- 3. 锁定最佳网格参数 ---
    start_x, step_x = find_best_grid_params(proj_x, SEG)
    start_y, step_y = find_best_grid_params(proj_y, SEG)
    
    # --- 4. 采样（使用小区域众数抗噪点） ---
    out = np.zeros((SEG, SEG, 4), dtype=np.uint8)
    
    # 使用2x2小区域的众数，既抗噪点又保持清晰度
    sample_radius = 1  # 2x2区域
    
    for y in range(SEG):
        cy_float = start_y + (y + 0.5) * step_y
        cy = int(round(cy_float))
        cy = min(max(0, cy), H - 1)
        
        # 计算采样区域
        y0 = max(0, cy - sample_radius)
        y1 = min(H, cy + sample_radius + 1)
        
        for x in range(SEG):
            cx_float = start_x + (x + 0.5) * step_x
            cx = int(round(cx_float))
            cx = min(max(0, cx), W - 1)
            
            # 计算采样区域
            x0 = max(0, cx - sample_radius)
            x1 = min(W, cx + sample_radius + 1)
            
            # 提取小区域
            region = arr[y0:y1, x0:x1]
            
            if region.size == 0:
                out[y, x] = arr[cy, cx]
                continue
            
            # 将RGBA打包为uint32以便统计众数
            region_flat = region.reshape(-1, 4)
            region_packed = (region_flat[:, 0].astype(np.uint32) << 24) | \
                           (region_flat[:, 1].astype(np.uint32) << 16) | \
                           (region_flat[:, 2].astype(np.uint32) << 8) | \
                           region_flat[:, 3].astype(np.uint32)
            
            # 统计众数
            vals, counts = np.unique(region_packed, return_counts=True)
            mode_color = vals[np.argmax(counts)]
            
            # 解包
            out[y, x] = [
                (mode_color >> 24) & 255,
                (mode_color >> 16) & 255,
                (mode_color >> 8) & 255,
                mode_color & 255
            ]

    Image.fromarray(out, "RGBA").save(out_path)

def process_file_wrapper(args):
    """包装函数，用于多进程处理（需要将Path转换为字符串）"""
    in_path_str, out_path_str = args
    in_path = Path(in_path_str)
    out_path = Path(out_path_str)
    try:
        convert_one(in_path, out_path)
        return True, in_path.name, None
    except Exception as e:
        return False, in_path.name, str(e)

def main(in_dir: str = None, out_dir: str = None):
    """主函数：将Chimpers图片还原为48x48（使用完整版边缘锁定网格恢复算法）
    
    Args:
        in_dir: 输入目录，如果为None则使用默认路径
        out_dir: 输出目录，如果为None则使用默认路径
    """
    project_root = get_project_root()
    
    # 如果没有提供路径，使用默认路径（与其他脚本一致）
    if in_dir is None:
        in_dir = project_root / "data" / "images" / "Chimpers_images"
    else:
        in_dir = resolve_path(in_dir, project_root)
    
    if out_dir is None:
        out_dir = project_root / "data" / "images" / "Chimpers_images_48x48"
    else:
        out_dir = resolve_path(out_dir, project_root)
    
    # 检查输入目录是否存在
    if not in_dir.exists():
        print(f"错误：找不到输入目录: {in_dir}")
        print(f"请确保目录存在，或提供正确的输入路径")
        raise SystemExit(1)
    
    # 创建输出目录
    if not out_dir.exists():
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"创建输出目录: {out_dir}")
    
    print(f"输入目录: {in_dir.absolute()}")
    print(f"输出目录: {out_dir.absolute()}")
    
    # 获取所有图片文件（支持递归查找）
    print("正在扫描图片文件...")
    files = [p for p in in_dir.rglob("*") if p.suffix.lower() in IN_EXTS and p.is_file()]
    files.sort()
    
    if not files:
        print(f"错误：在 {in_dir} 中没有找到任何图片文件")
        print(f"支持的格式: {', '.join(IN_EXTS)}")
        raise SystemExit(1)
    
    # 检查已存在的文件
    existing_count = 0
    files_to_process = []
    for p in files:
        out_path = out_dir / p.name
        if out_path.exists():
            existing_count += 1
        else:
            files_to_process.append((str(p), str(out_path)))
    
    print(f"找到 {len(files)} 个图片文件")
    if existing_count > 0:
        print(f"已存在 {existing_count} 个输出文件，将跳过")
        print(f"需要处理 {len(files_to_process)} 个文件")
    print(f"开始将Chimpers图片还原为 48x48（使用完整版边缘锁定网格恢复算法）...")
    
    # 确定并行进程数（使用CPU核心数，但不超过文件数）
    max_workers = min(multiprocessing.cpu_count(), len(files_to_process))
    if max_workers == 0:
        max_workers = 1
    
    print(f"使用 {max_workers} 个进程并行处理")
    print()
    
    ok = existing_count  # 已存在的文件也算成功
    bad = 0
    skipped = existing_count
    
    # 使用多进程并行处理
    with tqdm(total=len(files), desc="转换进度", unit="张") as pbar:
        if files_to_process:
            # 准备参数（需要将Path转换为字符串，因为多进程无法序列化Path对象）
            tasks = [(in_path, out_path) for in_path, out_path in files_to_process]
            
            with ProcessPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有任务
                future_to_file = {executor.submit(process_file_wrapper, task): task[0] 
                                 for task in tasks}
                
                # 处理完成的任务
                for future in as_completed(future_to_file):
                    try:
                        success, filename, error = future.result()
                        if success:
                            ok += 1
                        else:
                            bad += 1
                            pbar.write(f"[FAIL] {filename}: {error}")
                        # 更新进度条
                        pbar.set_postfix({"成功": ok, "失败": bad, "跳过": skipped})
                    except Exception as e:
                        bad += 1
                        filename = Path(future_to_file[future]).name
                        pbar.write(f"[FAIL] {filename}: {e}")
                        pbar.set_postfix({"成功": ok, "失败": bad, "跳过": skipped})
                    finally:
                        pbar.update(1)
        else:
            # 所有文件都已存在
            pbar.update(len(files))
            pbar.set_postfix({"成功": ok, "失败": bad, "跳过": skipped})
    
    print(f"\n处理完成！")
    print(f"成功: {ok} 个（包含已存在的 {existing_count} 个）")
    print(f"失败: {bad} 个")
    print(f"输出目录: {out_dir.absolute()}")

if __name__ == "__main__":
    # 支持两种使用方式：
    # 1. 无参数：使用默认路径（与其他脚本一致）
    # 2. 提供参数：使用指定的输入和输出目录
    if len(sys.argv) == 1:
        # 无参数，使用默认路径
        main()
    elif len(sys.argv) == 2:
        # 只提供输入目录，输出目录使用默认
        main(in_dir=sys.argv[1])
    elif len(sys.argv) == 3:
        # 提供输入和输出目录
        main(in_dir=sys.argv[1], out_dir=sys.argv[2])
    else:
        print("Usage:")
        print("  python restore_chimpers.py                    # 使用默认路径")
        print("  python restore_chimpers.py <input_folder>     # 指定输入目录，使用默认输出目录")
        print("  python restore_chimpers.py <input_folder> <output_folder>  # 指定输入和输出目录")
        print("\n默认路径:")
        print("  输入: data/images/Chimpers_images")
        print("  输出: data/images/Chimpers_images_48x48")
        raise SystemExit(1)