# -*- coding: utf-8 -*-
'''
@Description: 计算和扣除欧拉极，都使用同一组数据。最终保存为：gnss_residuals.csv
@Author: QiLan Gao
@Date: 2025-06-26 20:20:30
@LastEditTime: 2025-09-20 12:19:26
@LastEditors: QiLan Gao
'''
import numpy as np
import pandas as pd

# ----------- 1. 读取 GNSS 数据（单位：m/yr） ------------
# gnss_file = 'datanewsmall.neu'  # GNSS点文件
# df = pd.read_csv(gnss_file, sep='\t', header=None,
#                  names=["Station", "lat", "lon", "Vn", "Ve", "dVn", "dVe", "flag"])
gnss_file = 'GNSS_LXKT.DAT'  # GNSS点文件
df = pd.read_csv(gnss_file, sep='\t',header=None,skiprows=1,
                 names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn", "dVe", "dVn", "flag","Station", "TEST", "ytest2"])
df = df[["Station", "lat", "lon", "Ve", "Vn"]].copy()  # 只保留需要的列
df2 = df.copy()  # 复制数据框以便后续使用
# # ----------- 2. 从 poles 文件提取 ORDS→LXKT 相对欧拉矢量 ------------
# poles_file = 'xwx0.poles'
# with open(poles_file, 'r') as f:
#     lines = f.readlines()

# # 提取 ORDS → LXKT 的 Wx Wy Wz
# for line in lines:
#     if line.strip().startswith("ORDS") and "LXKT" in line:
#         fields = line.strip().split()
#         wx, wy, wz = float(fields[-9]), float(fields[-8]), float(fields[-7])
#         # wx, wy, wz = -wx, -wy, -wz
#         print(wx, wy, wz)
#         break

# omega_deg_per_Myr = np.array([wx, wy, wz])
# omega_rad_per_yr = omega_deg_per_Myr * (np.pi / 180) / 1e6

# ----------- 2. 直接输入新的欧拉矢量参数（EPC结果） ------------
lat_pole_deg = -35.0006
lon_pole_deg = -74.2991
omega_deg_per_Myr = 1.3643

# 转为弧度
lat_rad = np.deg2rad(lat_pole_deg)
lon_rad = np.deg2rad(lon_pole_deg)

# 计算三分量
wx = omega_deg_per_Myr * np.cos(lat_rad) * np.cos(lon_rad)
wy = omega_deg_per_Myr * np.cos(lat_rad) * np.sin(lon_rad)
wz = omega_deg_per_Myr * np.sin(lat_rad)

# 转换为 rad/yr 单位
omega_deg_vector = np.array([wx, wy, wz])
omega_rad_per_yr = omega_deg_vector * (np.pi / 180.0) / 1e6


# ----------- 3. 经纬度 → 球心坐标 (单位：m) ------------
R_earth = 6371e3
deg2rad = np.pi / 180.0
lat_rad = df["lat"].values * deg2rad
lon_rad = df["lon"].values * deg2rad
x = R_earth * np.cos(lat_rad) * np.cos(lon_rad)
y = R_earth * np.cos(lat_rad) * np.sin(lon_rad)
z = R_earth * np.sin(lat_rad)
r = np.stack([x, y, z], axis=1)

# ----------- 4. 定义 EN 单位向量 ------------
e_east = np.stack([-np.sin(lon_rad), np.cos(lon_rad), np.zeros_like(lat_rad)], axis=1)
e_north = np.stack([
    -np.sin(lat_rad) * np.cos(lon_rad),
    -np.sin(lat_rad) * np.sin(lon_rad),
    np.cos(lat_rad)
], axis=1)

# ----------- 5. 块体刚体速度：v = ω × r （单位 m/yr） ------------
v_block = np.cross(np.tile(omega_rad_per_yr, (r.shape[0], 1)), r)

v_east_model = np.sum(v_block * e_east, axis=1)
v_north_model = np.sum(v_block * e_north, axis=1)

# ----------- 6. 残差计算 ------------
v_east_obs = df["Ve"].values
v_north_obs = df["Vn"].values
df["v_east_model"] = v_east_model*1000
df["v_north_model"] = v_north_model*1000
df["Ve_res"] = v_east_obs - v_east_model*1000
df["Vn_res"] = v_north_obs - v_north_model*1000
# 2.5 3.5
# df["Ve_res"] =  (df2["Ve"] - 2.9/1000)
# df["Vn_res"] =  (df2["Vn"] - 5.0/1000)

# ----------- 7. 输出 ------------
df["Ve"]= df["Ve"]   # 转换为 mm/yr
df["Vn"]= df["Vn"]   # 转换为 mm/yr
df["Ve_res"] = df["Ve_res"]   # 转换为 mm/yr
df["Vn_res"] = df["Vn_res"]   #
df[["Station", "lat", "lon", "Ve", "Vn", "Ve_res", "Vn_res"]].to_csv("gnss_residuals.csv", index=False)

print(df)
print("✅ 残差速度已保存为 gnss_residuals.csv")







