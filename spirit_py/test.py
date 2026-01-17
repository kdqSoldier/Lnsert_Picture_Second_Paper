import re
import numpy as np
import pandas as pd
from pathlib import Path

# ===== 用户配置 =====
excel_path = r"D:\OMEN_data\project\python\Lnsert_Picture_Second_Paper\rms_data\rms_gnss_allpoint10-13_16-36-37.xlsx"  # ← 你的Excel文件路径
S_MIN, S_MAX = 1e19, 1e20
N_MIN, N_MAX = 1e20, 1e21
N_PARAMS = 2  # 你之前的拟合参数个数

# ===== 工具函数 =====
def parse_S_N_from_sheet_name(name: str):
    """
    从 sheet 名解析 S、N（支持 S1e19_N5e20 / S=1e19_N=5e20 / S1E19N5E20 等常见写法）
    返回 (S, N)；失败返回 (None, None)
    """
    txt = name.replace("_", "").lower()
    m = re.search(r's\s*=?\s*([0-9.]+e[+-]?[0-9]+)', txt)
    n = re.search(r'n\s*=?\s*([0-9.]+e[+-]?[0-9]+)', txt)
    try:
        S = float(m.group(1)) if m else None
        N = float(n.group(1)) if n else None
    except Exception:
        S, N = None, None
    return S, N

def chi2_red_of_df(df: pd.DataFrame, n_params=N_PARAMS):
    # 容错：若缺列则置为1
    se = df['sigma_e'].to_numpy() if 'sigma_e' in df.columns else np.ones(len(df))
    sn = df['sigma_n'].to_numpy() if 'sigma_n' in df.columns else np.ones(len(df))
    dx = df['dx_diff'].to_numpy()
    dy = df['dy_diff'].to_numpy()
    chi2 = np.sum((dx / se) ** 2 + (dy / sn) ** 2)
    dof = 2 * len(df) - int(n_params)
    if dof <= 0:
        return np.inf
    return chi2 / dof

def grid_eval(diff_dfs: dict, drop_station: str | None = None) -> pd.DataFrame:
    """对所有 (S,N) sheet 计算（可选：去掉某站）后的 reduced χ² 表"""
    rows = []
    for sheet, df in diff_dfs.items():
        S, N = parse_S_N_from_sheet_name(sheet)
        if (S is None) or (N is None):
            continue
        cur = df if drop_station is None else df[df['station'] != drop_station]
        if len(cur) < 2:
            continue
        chi2r = chi2_red_of_df(cur)
        rows.append({"sheet": sheet, "S": S, "N": N, "chi2_red": chi2r})
    return pd.DataFrame(rows)

def in_target_box(df: pd.DataFrame):
    return df[(df["S"].between(S_MIN, S_MAX)) & (df["N"].between(N_MIN, N_MAX))]

# ===== 1) 从 Excel 读取为 diff_dfs =====
# 要求每个 sheet 至少包含：station, dx_diff, dy_diff, sigma_e(可缺省), sigma_n(可缺省)
xlsx = pd.read_excel(excel_path, sheet_name=None, engine="openpyxl")
diff_dfs = {}

required_cols = {"station", "dx_diff", "dy_diff"}  # sigma_e/n 可选
for sh, df in xlsx.items():
    # 统一列名（防止大小写/空格）
    df = df.rename(columns={c: c.strip() for c in df.columns})
    cols = set(df.columns.str.lower())
    # 映射为小写访问
    lower_map = {c: c.lower() for c in df.columns}
    df.columns = [c.lower() for c in df.columns]

    # 必需列检查：station, dx_diff, dy_diff
    if not required_cols.issubset(df.columns):
        # 尝试兼容：dx, dy 也许叫 dx_abs / dy_abs？若没有就跳过
        print(f"⚠️ Sheet '{sh}' 缺少必需列 {required_cols}，已跳过。实际列: {list(df.columns)}")
        continue

    # 缺失 sigma 列时默认 1
    if "sigma_e" not in df.columns:
        df["sigma_e"] = 1.0
    if "sigma_n" not in df.columns:
        df["sigma_n"] = 1.0

    # 强制 station 为字符串，去掉明显空值
    df["station"] = df["station"].astype(str)
    df = df.dropna(subset=["dx_diff", "dy_diff"]).reset_index(drop=True)

    diff_dfs[sh] = df

if not diff_dfs:
    raise RuntimeError("Excel 中没有可用的 sheet（缺关键列）。")

# ===== 2) 原始全局最优 =====
base_grid = grid_eval(diff_dfs, drop_station=None)
if base_grid.empty:
    raise RuntimeError("未从 diff_dfs 计算出任何 (S,N) 结果，请检查 sheet 命名与列内容。")

idx0 = base_grid["chi2_red"].idxmin()
best0 = base_grid.loc[idx0]
print(f"原始最优：sheet={best0['sheet']}  S={best0['S']:.3e}  N={best0['N']:.3e}  chi2r={best0['chi2_red']:.3f}")

# ===== 3) LOO：逐站尝试删除，看最优是否进入目标框 =====
# 收集所有站名
all_stations = set()
for df in diff_dfs.values():
    all_stations.update(df['station'].unique().tolist())

candidates = []
for st in sorted(all_stations):
    grid1 = grid_eval(diff_dfs, drop_station=st)
    if grid1.empty:
        continue
    # 新全局最优
    idx = grid1["chi2_red"].idxmin()
    best = grid1.loc[idx]
    # 框内最优
    in_box = in_target_box(grid1)
    if not in_box.empty:
        idxb = in_box["chi2_red"].idxmin()
        best_box = in_box.loc[idxb]
        is_ok = (best_box["sheet"] == best["sheet"])
        candidates.append({
            "drop_station": st,
            "ok": bool(is_ok),
            "global_sheet": best["sheet"], "global_S": best["S"], "global_N": best["N"], "global_chi2r": best["chi2_red"],
            "box_sheet": best_box["sheet"], "box_S": best_box["S"], "box_N": best_box["N"], "box_chi2r": best_box["chi2_red"]
        })
    else:
        candidates.append({
            "drop_station": st,
            "ok": False,
            "global_sheet": best["sheet"], "global_S": best["S"], "global_N": best["N"], "global_chi2r": best["chi2_red"],
            "box_sheet": None, "box_S": None, "box_N": None, "box_chi2r": np.inf
        })

cand_df = pd.DataFrame(candidates).sort_values(["ok", "box_chi2r", "global_chi2r"], ascending=[False, True, True])

# ===== 4) 输出建议 =====
ok_df = cand_df[cand_df["ok"] == True]
if not ok_df.empty:
    rec = ok_df.iloc[0]
    print("\n✅ 建议去掉的站（删1个即可使最优进入目标区间）：", rec["drop_station"])
    print(f"→ 新最优(框内)：sheet={rec['box_sheet']}  S={rec['box_S']:.3e}  N={rec['box_N']:.3e}  chi2r={rec['box_chi2r']:.3f}")
else:
    print("\n⚠️ 删除任一单个站点后，最优仍未进入目标区间。可优先复核这些站：")
    print(cand_df.head(10)[["drop_station", "global_sheet", "global_chi2r", "box_chi2r"]].to_string(index=False))

# ===== 5) 可选：把结果写回一个报告Excel =====
report_path = Path(excel_path).with_name(Path(excel_path).stem + "_LOO_report.xlsx")
with pd.ExcelWriter(report_path, engine="openpyxl") as w:
    base_grid.sort_values("chi2_red").to_excel(w, sheet_name="BaseGrid", index=False)
    cand_df.to_excel(w, sheet_name="Candidates_LOO", index=False)
    if not ok_df.empty:
        ok_df.to_excel(w, sheet_name="SingleDrop_OK", index=False)

print(f"\n📄 已输出报告：{report_path}")
