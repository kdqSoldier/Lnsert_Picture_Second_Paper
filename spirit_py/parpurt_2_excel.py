import os
import re
import pandas as pd
import numpy as np  # 计算 Vzong 用

def rename_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    修改列名:
      vx -> Ve
      vy -> Vn
      Vzong = sqrt(vx^2 + vy^2)
      保留 x,y,z
    """
    df_new = df.copy()
    df_new["x"] = df_new["x"]/1000
    df_new["y"] = df_new["y"]/1000
    df_new["z"] = df_new["z"]/1000
    if {"vx", "vy"}.issubset(df_new.columns):
        df_new["Ve"] = df_new["vx"]
        df_new["Vn"] = df_new["vy"]
        df_new["Vzong"] = np.sqrt(df_new["vx"]**2 + df_new["vy"]**2)

        # 只保留需要的列
        keep_cols = ["x", "y", "z", "Ve", "Vn", "Vzong"]
        df_new = df_new[keep_cols]

    return df_new

def get_pair_from_dir(dirname: str) -> str:
    """
    从目录名里提取 'S...N...' 作为对名，例如：
    'lowercrust_maxS1e19N1e21_endT662p0I1p0' -> 'S1e19N1e21'
    """
    m = re.search(r'_max(S[^_]+?N[^_]+?)_', dirname)
    if not m:
        # 兜底：找以 S 开头、包含 N 的片段
        m = re.search(r'(S[^_]+?N[^_]+)', dirname)
    return m.group(1) if m else dirname

def find_last_time(df: pd.DataFrame):
    """
    返回 (mask, last_hi, last_lo)：
    - mask：选出“最后一时刻”的布尔索引
    - last_hi/last_lo：用于 sheet 命名
    规则：
      1) 若有 'time' 列：按最大 time 过滤
      2) 否则若有 'time_hi'：按 (time_hi, time_lo) 排序取最大
      3) 否则：用最后一行
    """
    if 'time' in df.columns:
        tmax = df['time'].max()
        mask = df['time'] == tmax
        # 兼容没有 hi/lo 的情况
        last_hi = float(df.loc[mask, 'time_hi'].iloc[0]) if 'time_hi' in df.columns and mask.any() else float(tmax)
        last_lo = float(df.loc[mask, 'time_lo'].iloc[0]) if 'time_lo' in df.columns and mask.any() else 0.0
        return mask, last_hi, last_lo

    elif 'time_hi' in df.columns:
        # 缺失时当 0 处理
        hi = df['time_hi'].astype(float)
        lo = df['time_lo'].astype(float) if 'time_lo' in df.columns else pd.Series(0.0, index=df.index)
        order = df.assign(__hi=hi, __lo=lo).sort_values(['__hi', '__lo'])
        last_hi = float(order['__hi'].iloc[-1])
        last_lo = float(order['__lo'].iloc[-1])
        mask = (hi == last_hi) & (lo == last_lo)
        return mask, last_hi, last_lo

    else:
        # 只有索引：取最后一行
        mask = pd.Series(False, index=df.index)
        mask.iloc[-1] = True
        return mask, 0.0, 0.0

def safe_sheet_name(base: str, used: set) -> str:
    """
    处理 Excel sheet 名限制；必要时截断到 31 字符并避免重名
    """
    # Excel 禁止: : \ / ? * [ ]
    base = re.sub(r'[:\\/\?\*\[\]]', '_', base)
    name = base[:31] if len(base) > 31 else base
    if name in used:
        k = 1
        while True:
            suffix = f"_{k}"
            name_try = (base[:31-len(suffix)] + suffix) if len(base) + len(suffix) > 31 else base + suffix
            if name_try not in used:
                name = name_try
                break
            k += 1
    used.add(name)
    return name

def export_last_times_to_excel(base_dir: str,
                               parquet_filename: str = "ground_pred.parquet",
                               out_xlsx: str = "last_times.xlsx",
                               folder_glob_prefix: str = "lowercrust_maxS"):
    folder_list = [d for d in os.listdir(base_dir)
                   if os.path.isdir(os.path.join(base_dir, d)) and d.startswith(folder_glob_prefix)]
    folder_list.sort()
    sheet_used = set()

    with pd.ExcelWriter(os.path.join(base_dir, out_xlsx), engine="xlsxwriter") as writer:
        for d in folder_list:
            folder_path = os.path.join(base_dir, d)
            pq_path = os.path.join(folder_path, parquet_filename)
            if not os.path.exists(pq_path):
                print(f"[skip] {pq_path} 不存在")
                continue

            try:
                df = pd.read_parquet(pq_path)
            except Exception as e:
                print(f"[error] 读取失败 {pq_path}: {e}")
                continue

            # 取最后时间的数据
            mask, last_hi, last_lo = find_last_time(df)
            df_last = df.loc[mask].copy()

            # === 改列名 ===
            df_last = rename_columns(df_last)

            # sheet 命名
            pair = get_pair_from_dir(d)
            sheet_base = f"{pair}_{last_hi}_{last_lo}"
            sheet_name = safe_sheet_name(sheet_base, sheet_used)

            # 写入 Excel
            df_last.to_excel(writer, index=False, sheet_name=sheet_name)
            print(f"[ok] {d} -> sheet: {sheet_name} (rows={len(df_last)})")

    print(f"完成：{os.path.join(base_dir, out_xlsx)}")


# ================== 新增：沿用“汇总成一个Excel”的旧逻辑，但允许指定输出目录 ==================
def export_last_times_to_excel_into(base_dir: str,
                                    out_dir: str,
                                    parquet_filename: str = "ground_pred.parquet",
                                    out_xlsx: str = "last_times.xlsx",
                                    folder_glob_prefix: str = "lowercrust_maxS"):
    """
    不修改你原有的 export_last_times_to_excel，只是提供一个“外壳”，
    让生成的 xlsx 放到 out_dir 下。
    """
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)
    # 复用你原来的函数：只把输出路径改成 out_dir/out_xlsx
    export_last_times_to_excel(
        base_dir=base_dir,
        parquet_filename=parquet_filename,
        out_xlsx=os.path.join(out_dir, out_xlsx),
        folder_glob_prefix=folder_glob_prefix,
    )

# ---------------- 使用示例 ----------------
base_dir = r"Z:\second_article_upeer"
out_dir  = r"D:\OMEN_data\project\python\Lnsert_Picture_Second_Paper"
export_last_times_to_excel_into(base_dir,out_dir,
                           parquet_filename="ground_pred.parquet",
                           out_xlsx="ground_last_times.xlsx",
                           folder_glob_prefix="lowercrust_maxS")
