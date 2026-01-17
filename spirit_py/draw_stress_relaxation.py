'''
@Description: 
@Author: QiLan Gao
@Date: 2025-09-22 17:51:36
@LastEditTime: 2025-10-12 13:26:35
@LastEditors: QiLan Gao
'''
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import read_file
from matplotlib.ticker import MultipleLocator


def compute_von_mises(df: pd.DataFrame) -> pd.Series:
    """根据单元柯西应力计算 von Mises 等效应力"""
    # 体积应力
    p = (df["s_xx"] + df["s_yy"] + df["s_zz"]) / 3.0
    
    # 偏应力分量
    s_xx_p = df["s_xx"] - p
    s_yy_p = df["s_yy"] - p
    s_zz_p = df["s_zz"] - p
    
    # 第二不变量 J2
    J2 = 0.5 * (
        s_xx_p**2 + s_yy_p**2 + s_zz_p**2
        + 2 * (df["s_xy"]**2 + df["s_yz"]**2 + df["s_xz"]**2)
    )
    
    # von Mises 应力
    sigma_vm = np.sqrt(3 * J2)
    return sigma_vm

def stress_relaxation_curve(path_path, depth_range=None, x_interval=None,max_time=None):
    # 读取 parquet 数据
    df = read_file.read_cellpoint_parquet(path_path)
    
    # 选深度范围（可选）
    if depth_range is not None:
        zmin, zmax = depth_range
        df = df[(df["cz"] >= zmin) & (df["cz"] <= zmax)]
    
    # 计算 von Mises 应力
    df["sigma_vm"] = compute_von_mises(df)
    
    # 按时间聚合（取平均或中位数）
    stress_time = df.groupby("time")["sigma_vm"].median().reset_index()
    
    # 单位换算：Pa → MPa
    stress_time["sigma_vm"] /= 1e6
    
    # ✅ 筛选前 max_time 年
    if max_time is not None:
        stress_time = stress_time[stress_time["time"] <= max_time]

    # 绘图
    plt.figure(figsize=(10,6))
    plt.plot(stress_time["time"], stress_time["sigma_vm"], "-o", lw=1.5)
    plt.xlabel("Time (years)")
    plt.ylabel("Von Mises stress (MPa)")
    plt.title("Stress relaxation curve")
    plt.grid(True, ls="--", alpha=0.5)

    # === X轴刻度间距设置 ===
    if x_interval is not None:
        ax = plt.gca()
        ax.xaxis.set_major_locator(MultipleLocator(x_interval))
        plt.xticks(fontsize=10)

    plt.tight_layout()
    
    plt.savefig("stress_relaxation_curve_18.png", dpi=300)
    os.startfile("stress_relaxation_curve_18.png")
    return stress_time

# 用法示例
path = r"data4000year\snv24\LowerCrust_Northern_cell.parquet"
result = stress_relaxation_curve(path, depth_range=(-500, 0),x_interval=500,max_time=None)  # 选15-30 km 下地壳
