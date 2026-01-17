import numpy as np
import pandas as pd

    # [2.0e20, 2.0e20],  # 左下角
    # [2.0e21, 2.0e20],  # 右下角
    # [2.0e21, 2.0e21],  # 右上角
    # [2.0e20, 2.0e21],  # 左上角
# ===== 1) 轴对齐矩形范围（真实值；不是 log）=====
S_min, S_max = 3.0e20, 2.0e21    # 横轴 S
N_min, N_max = 2.0e20, 2.0e21    # 纵轴 N

# 可调间隔系数：1.0 表示 1eX、2eX、…，0.5 表示 0.5eX、1.0eX、1.5eX…
S_interval_factor = 2.0
N_interval_factor = 2.0

# ===== 2) 按数量级生成序列（每十倍范围内按 k×10^d 取点）=====
def make_series_by_decade(start, end, interval_factor=1.0):
    start = float(start); end = float(end)
    assert end >= start > 0
    s_exp = int(np.floor(np.log10(start)))
    e_exp = int(np.floor(np.log10(end)))
    vals = []

    for exp in range(s_exp, e_exp + 1):
        base = 10.0 ** exp                 # 10^exp
        step = base * interval_factor      # 例如 2e20

        # 本 decade 的有效范围：[dec_lo, dec_hi]
        dec_lo = max(start, base)          # 不早于 1e^exp
        dec_hi = min(end, 10.0 * base)     # 不跨到下一 decade

        if dec_hi <= dec_lo:
            continue

        # 从 >= dec_lo 的“第一个合法倍数”开始
        first = np.ceil(dec_lo / step) * step
        # 末端也对齐到合法倍数
        last  = np.floor((dec_hi - 1e-12) / step) * step

        if last < first:
            continue

        seq = np.arange(first, last + 0.5 * step, step)
        vals.extend(seq.tolist())

    # 去重 & 排序（带少量数值稳健处理）
    vals = np.array(sorted(set(np.round(vals, 12))))
    return vals


def excel_rows_to_one_line_txt(
    excel_path: str,
    out_txt: str = "out.txt",
    sheet=0,
    a_col_idx: int = 0,           # A列=0
    first_yellow_col_idx: int = 2,# C列=2
    repeat_each: int = 4
):
    from pathlib import Path

    df = pd.read_excel(excel_path, sheet_name=sheet, header=None)

    def fmt(x: float) -> str:
        return f"{x:.2e}"

    lines = []
    for i in range(df.shape[0]):
        if pd.isna(df.iat[i, a_col_idx]):
            continue
        a_val = float(df.iat[i, a_col_idx])

        tokens = []
        # 先加 A 这一组：0.00e+00 + A*4
        tokens.append(fmt(0.0))
        tokens.extend([fmt(a_val)] * repeat_each)

        # 再把该行从 C 列起的每个“黄色值”各自追加：0.00e+00 + v*4
        row_vals = df.iloc[i, first_yellow_col_idx:].dropna()
        for v in row_vals.astype(float):
            tokens.append(fmt(0.0))
            tokens.extend([fmt(v)] * repeat_each)

        # 用 \t 连接
        lines.append("\t".join(tokens))

    Path(out_txt).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"已写出：{out_txt}")


if __name__ == "__main__":
    excel_path = r"pylith_db_data.xlsx"
    excel_rows_to_one_line_txt(excel_path)

    # S_vals = make_series_by_decade(S_min, S_max, S_interval_factor)
    # N_vals = make_series_by_decade(N_min, N_max, N_interval_factor)

    # print(f"S 采样点数: {len(S_vals)}, 范围: [{S_vals[0]:.1e}, {S_vals[-1]:.1e}]")
    # print(f"N 采样点数: {len(N_vals)}, 范围: [{N_vals[0]:.1e}, {N_vals[-1]:.1e}]")

    # # ===== 3) 笛卡尔积 + 输出为 10 列格式（前5列 S，后5列 N）=====
    # def fmt(v): return f"{v:.1e}"

    # rows = []
    # for s in S_vals:
    #     for n in N_vals:
    #         row = [0.0, s, s, s, s, 0.0, n, n, n, n]
    #         rows.append([fmt(x) for x in row])

    # out_file = "grid_SN_rect_full.txt"
    # pd.DataFrame(rows).to_csv(out_file, sep="\t", index=False, header=False, encoding="utf-8")

    # print(f"共生成 {len(rows)} 行 → {out_file}")
    # print("预览前 8 行：")
    # print("\n".join("\t".join(r) for r in rows[:8]))
