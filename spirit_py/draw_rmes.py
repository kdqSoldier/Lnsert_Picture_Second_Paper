import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.interpolate import griddata
from matplotlib.ticker import LogLocator, LogFormatter, FuncFormatter
import read_file 
from scipy.interpolate import Rbf


plt.rcParams['mathtext.fontset'] = 'custom'
plt.rcParams['mathtext.rm'] = 'Times New Roman'
plt.rcParams['font.sans-serif'] = ['Times New Roman']
plt.rcParams['axes.unicode_minus'] = False

# 解析你的文本文件
def parse_result_file(path):
    pat = re.compile(
        r"模型:\s*S(?P<S>\d+e\d+)N(?P<N>\d+e\d+).*?chix2:\s*(?P<chi>[-+]?\d*\.?\d+)",
        re.IGNORECASE
    )
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            m = pat.search(line.replace("＝","=").replace("：",":"))
            if m:
                rows.append({
                    "S": float(m.group("S")),
                    "N": float(m.group("N")),
                    "chix2": float(m.group("chi"))
                })
    if not rows:
        raise ValueError("没有匹配到任何模型行，请检查文本格式。")
    df = pd.DataFrame(rows)
    # 如果有重复(S,N)，先取平均，避免插值器数值抖动
    df = df.groupby(["S","N"], as_index=False)["chix2"].mean()
    return df


def idw_kNN(xs, ys, z, GX, GY, k=8, power=2.0, max_radius=None):
    # xs, ys, z 为 1D；GX,GY 为网格（与 A 相同接口）
    pts = np.c_[xs, ys].astype(float)
    grid = np.c_[GX.ravel(), GY.ravel()].astype(float)
    Z = np.empty(grid.shape[0], dtype=float)

    for i, g in enumerate(grid):
        d2 = np.sum((pts - g)**2, axis=1)
        idx = np.argpartition(d2, k)[:k]          # 取最近 k 个
        d = np.sqrt(d2[idx])
        if max_radius is not None and np.min(d) > max_radius:
            Z[i] = np.nan                        # 太远则不外推（可留白/遮罩）
            continue
        w = 1.0 / np.maximum(d, 1e-12)**power    # IDW 权重
        Z[i] = np.sum(w * z[idx]) / np.sum(w)

    return Z.reshape(GX.shape)

# 可选：IDW插值（当griddata效果不理想时用）
def idw_interpolate(x, y, z, X, Y, power=2):
    # x,y,z 为 1D；X,Y 为网格
    dist2 = (X[..., None] - x[None, None, :])**2 + (Y[..., None] - y[None, None, :])**2
    # 避免除零
    dist2[dist2 == 0] = 1e-20
    w = 1.0 / (dist2 ** (power/2))
    Z = np.sum(w * z[None, None, :], axis=2) / np.sum(w, axis=2)
    return Z

# def plot_SN_chi_interp(df, save_png=None, cmap="inferno", levels=40, vmin=None, vmax=None, col_name = "chix2"):
#     S, N, chi = df["S"].values, df["N"].values, df[col_name].values

#     xs = np.log10(S)
#     ys = np.log10(N)

#     gx = np.linspace(xs.min(), xs.max(), 500)
#     gy = np.linspace(ys.min(), ys.max(), 500)
#     GX, GY = np.meshgrid(gx, gy)

#     Z_lin = griddata((xs, ys), chi, (GX, GY), method="linear")
#     Z_nn  = griddata((xs, ys), chi, (GX, GY), method="nearest")
#     Z = idw_kNN(xs, ys, chi, GX, GY, k=12, power=2.0, max_radius=None)

#     # Z = np.where(np.isnan(Z_lin), Z_nn, Z_lin)

#     Xp = 10**GX
#     Yp = 10**GY

#     plt.figure(figsize=(7,6))
#     cs = plt.contourf(Xp, Yp, Z, levels=levels, cmap=cmap, vmin=vmin, vmax=vmax)
#     plt.contour(Xp, Yp, Z, levels=levels, colors="k", linewidths=0.4, alpha=0.5)

#     sc = plt.scatter(S, N, c=chi, cmap=cmap, edgecolor="red", facecolor="white",
#                      s=60, zorder=10, vmin=vmin, vmax=vmax)

#     # ===== 五角星标记最小 chi² 点 =====
#     idx_min = chi.argmin()
#     best_S, best_N, best_chi = S[idx_min], N[idx_min], chi[idx_min]
#     plt.scatter(best_S, best_N, marker="*", s=250, color="cyan",
#                 edgecolor="k", linewidth=1.2, zorder=20)

#     # 标注 S, N, chi² 的值
#     label_text = f"S={best_S:.1e}\nN={best_N:.1e}\n{col_name}={best_chi:.3f}"
#     plt.text(best_S, best_N, label_text,
#              color="cyan", fontsize=16, weight="bold",
#              ha="left", va="bottom")

#     # 对数坐标与刻度
#     plt.xscale("log"); plt.yscale("log")
#     ax = plt.gca()
#     # 打开网格线（主、次刻度都显示），适用于对数坐标
#     ax.minorticks_on()
#     ax.grid(which='major', linestyle='--', linewidth=0.6, alpha=0.7)
#     ax.grid(which='minor', linestyle=':', linewidth=0.4, alpha=0.5)
    
#     ax.xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,5.0)))
#     ax.yaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0,5.0)))
#     ax.xaxis.set_major_formatter(LogFormatter(base=10.0, labelOnlyBase=False))
#     ax.yaxis.set_major_formatter(LogFormatter(base=10.0, labelOnlyBase=False))

#     cbar = plt.colorbar(cs)
#     cbar.set_label("chi²")

#     plt.xlabel("S (Pa·s)")
#     plt.ylabel("N (Pa·s)")
#     plt.title("S-N 参数插值等值图（最小值五角星标注）")
#     plt.tight_layout()
#     if save_png:
#         plt.savefig(save_png, dpi=300)
#     plt.show()

# 可选 "interp"（插值面，默认）或 "raw"（原始点）
def plot_SN_chi_interp(df, save_png=None, cmap="turbo", levels=100, 
                       vmin=None, vmax=None, col_name="chix2", min_from="interp"):
    fontsize = 16
    lablefontsize = fontsize+4
    lable = {"chix2": "χ² (mm/yr)",
             "chix2_": "χ² ",
             "d_rmseE2N8": "Rmes-E2N8 (mm/yr)",
             "d_rmseE5N5": "Rmes-E5N5 (mm/yr)",
             "d_rmseE8N2": "Rmes-E8N2 (mm/yr)",
             "d_rmseE6N4": "Rmes-E6N4 (mm/yr)",
             "dall_rmse": "综合误差 (mm/yr)"}
    S, N, chi = df["S"].values, df["N"].values, df[col_name].values

    xs = np.log10(S)
    ys = np.log10(N)

    gx = np.linspace(xs.min(), xs.max(), 500)
    gy = np.linspace(ys.min(), ys.max(), 500)
    GX, GY = np.meshgrid(gx, gy)

    # 你当前使用的 IDW-kNN 插值
    Z = idw_kNN(xs, ys, chi, GX, GY, k=12, power=2.0, max_radius=None)
    # 如果想用线性或最近邻，保留你的两行以便切换：
    # Z_lin = griddata((xs, ys), chi, (GX, GY), method="linear")
    # Z_nn  = griddata((xs, ys), chi, (GX, GY), method="nearest")
    # Z = np.where(np.isnan(Z_lin), Z_nn, Z_lin)

    Xp = 10**GX  # 栅格上的 S
    Yp = 10**GY  # 栅格上的 N

    plt.figure(figsize=(13,10))
    cs = plt.contourf(Xp, Yp, Z, levels=levels, cmap=cmap, vmin=vmin, vmax=vmax)
    plt.contour(Xp, Yp, Z, levels=levels, colors="k", linewidths=0.4, alpha=0.5)

    # # 原始采样点（可留作参考）
    # plt.scatter(S, N, c=chi, cmap=cmap, edgecolor="red", facecolor="white",
    #             s=60, zorder=10, vmin=vmin, vmax=vmax)

    # ===== 最小值来源：插值面 或 原始点 =====
    if min_from == "interp":
        # 在插值栅格上找全局最小
        if np.all(np.isnan(Z)):
            raise ValueError("插值结果全为 NaN，无法在栅格上寻找最小值。")
        idx_min = np.nanargmin(Z)                 # 栅格最小值索引（按行优先展开）
        iy, ix = np.unravel_index(idx_min, Z.shape)
        best_S, best_N, best_chi = Xp[iy, ix], Yp[iy, ix], Z[iy, ix]
        star_color = "lime"
        # star_color = "black"
        label_text = (
            "(interp)\n"
            r"$\eta_{\mathrm{LLC}}$ = " + f"{best_S:.1e}\n"
            r"$\eta_{\mathrm{ALC}}$ = " + f"{best_N:.1e}\n"
            f"{lable[col_name+"_"]} = {best_chi:.3f}"
        )
        label_text = (
            r"$\eta_{\mathrm{LLC}}$ = " + f"{best_S:.1e}Pa·s\n"
            r"$\eta_{\mathrm{ALC}}$ = " + f"{best_N:.1e}Pa·s\n"
        )
    else:
        # 回退到原始点最小
        idx_min = chi.argmin()
        best_S, best_N, best_chi = S[idx_min], N[idx_min], chi[idx_min]
        # star_color = "cyan"
        star_color = "red"
        # label_text = (
        #     "(raw)\n"
        #     r"$\eta_{\mathrm{LLC}}$ = " + f"{best_S:.1e}\n"
        #     r"$\eta_{\mathrm{ALC}}$ = " + f"{best_N:.1e}\n"
        #     f"{lable[col_name+"_"]} = {best_chi:.3f}" 
        # )       
        label_text = (
            r"$\eta_{\mathrm{LLC}}$ = " + f"{best_S:.1e}Pa·s\n"
            r"$\eta_{\mathrm{ALC}}$ = " + f"{best_N:.1e}Pa·s\n"
        )

    # 五角星标注
    plt.scatter(best_S, best_N, marker="*", s=600, color='red',
                edgecolor="k", linewidth=1.2, zorder=50)
    # 对数坐标下用“比例”偏移
    text_x = best_S * 1.2
    text_y = best_N * 0.8
    plt.text(text_x, text_y, label_text, color=star_color, fontsize=lablefontsize+10,
             ha="left", va="bottom",zorder=50)

    # 对数坐标 & 网格 & 刻度
    plt.xscale("log"); plt.yscale("log")
    ax = plt.gca()

    ax.set_ylim(top=1e23)   #限制 Y 轴最大为 10^23 Pa·s

    ax.minorticks_on()
    ax.grid(which='major', linestyle='--', linewidth=1.5, alpha=0.7 , color ="black" )
    ax.grid(which='minor', linestyle=':', linewidth=1.0, alpha=0.5 ,  color ="black" )
    
    # 自定义刻度：显示 10^-1, 10^-2, ..., 10^3
    ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=10))
    
    # 自定义格式化器显示为 10^n 的形式
    def log_formatter_1e21(x, pos):
        exp = np.log10(x) - 21
        return f'$10^{{{int(round(exp))}}}$'

    formatter = FuncFormatter(log_formatter_1e21)
    ax.xaxis.set_major_formatter(formatter)
    ax.yaxis.set_major_formatter(formatter)

    cbar = plt.colorbar(cs, format="%.3f")
    cbar.set_label(lable[col_name], fontsize=lablefontsize)
    cbar.ax.tick_params(labelsize=fontsize+4)
    
    plt.xticks(fontsize=fontsize+6)
    plt.yticks(fontsize=fontsize+6)    
    plt.xlabel(r"$\eta_{\mathrm{LLC}}$ ($10^{21}$ Pa·s)", fontsize=lablefontsize+2)
    plt.ylabel(r"$\eta_{\mathrm{ALC}}$ ($10^{21}$ Pa·s)", fontsize=lablefontsize+2)
    # plt.xlabel("ηLLC (Pa·s)",fontsize=lablefontsize)
    # plt.ylabel("ηALC (Pa·s)",fontsize=lablefontsize)
    plt.title("Misfit between observed and modeled surface deformation",fontsize=lablefontsize+5,pad=15)
    plt.tight_layout()
    if save_png:
        plt.savefig(save_png, dpi=300)
    # plt.show()


def get_rms_from_csv(filepath: str , col_name = "chix2"):

    read_df =read_file.read_csv(filepath , sep=",")
    df_new = read_df[["S","N", col_name]].copy()
    return df_new

def main(in_file_ , draw_type = "all" , draw_rms_name = None,levels=30,png_name="SN_chix2_interp.png"):
    in_file = in_file_  # ← 替换成你的文件
    if  draw_type == "one":
        df = parse_result_file(in_file)
    elif draw_type == "all":
        df = get_rms_from_csv(in_file , col_name = draw_rms_name)
        pass
    # plot_SN_chi_interp(df, save_png="SN_chix2_interp.png", col_name = draw_rms_name)
    plot_SN_chi_interp(df, save_png=png_name, col_name=draw_rms_name, min_from="raw",levels=levels)  # "interp" or "raw"

# === 3) 使用示例 ===
if __name__ == "__main__":
    in_file = r"rms_data\rms_maxwell_all_01-16_18-39-10.csv"   # ← 替换成你的文件
    # in_file = r"rmes.txt"   # ← 替换成你的文件
    draw_type = "all"  # "one"(txt, only one data)  # "all"(csv,  all data)
    main(in_file_ = in_file , draw_type = draw_type , draw_rms_name = "chix2",levels=30)  
    # chix2 d_rmseE2N8  d_rmseE5N5  d_rmseE8N2 dall_rmse

