# -*- coding: utf-8 -*-
'''
@Description: 计算方法的合集，只做调用
@Author: QiLan Gao
@Date: 2025-07-03 10:28:46
@LastEditTime: 2025-10-13 16:08:12
@LastEditors: QiLan Gao
'''
import numpy as np
import pandas as pd


import pandas as pd
import numpy as np

def calc_dxdy_std_gnss_allpoint(data1, data2, on='station', col_name="dx", col_name2="dy",
                        sigma_e_col='dVe', sigma_n_col='dVn'):

    """
    计算两个 GNSS 数据集逐点的 dx/dy 差值及对应误差。
    返回 DataFrame，仅包含逐点结果。
    """

    # 只保留必要列
    cols = ['lon', 'lat', col_name, col_name2, 'station']
    d1 = data1[cols].copy()
    d2 = data2[cols].copy()

    # 合并
    if on == 'station':
        merged = pd.merge(d1, d2, on='station', suffixes=('_1', '_2'))
    elif on == 'lonlat':
        merged = pd.merge(d1, d2, on=['lon', 'lat'], suffixes=('_1', '_2'))
    else:
        raise ValueError("on 参数只能是 'station' 或 'lonlat'")

    # 差值
    dx_diff = merged[f"{col_name}_1"] - merged[f"{col_name}_2"]
    dy_diff = merged[f"{col_name2}_1"] - merged[f"{col_name2}_2"]

    # 误差
    se = merged.get(f"{sigma_e_col}_1", np.ones(len(merged)))
    sn = merged.get(f"{sigma_n_col}_1", np.ones(len(merged)))

    # χ²项
    chi2_point = (dx_diff / se) ** 2 + (dy_diff / sn) ** 2

    # 逐点结果 DataFrame
    df_out = pd.DataFrame({
        'station': merged.get('station', np.nan),
        'lon': merged['lon_1'] if 'lon_1' in merged.columns else merged['lon'],
        'lat': merged['lat_1'] if 'lat_1' in merged.columns else merged['lat'],
        'dx_diff': dx_diff,
        'dy_diff': dy_diff,
        'dx_abs': np.abs(dx_diff),
        'dy_abs': np.abs(dy_diff),
        'chi2_point': chi2_point,
        'sigma_e': se,
        'sigma_n': sn
    })

    return df_out



'''
@description: 计算两个gnss速度场数据（data1, data2）对齐后 dx, dy 的标准差、RMES、χ²，以station对其
@Author: QiLan Gao
@Date: 2025-09-20 11:23:37
@return {dx_std, dy_std,dx_rmse,dy_rmse,chi2_red}
    param data1: DataFrame，包含 'lon','lat','dx','dy','station'
    param data2: DataFrame，包含 'lon','lat','dx','dy','station'
    param on: 对齐方式，'station' 或 ['lon','lat']
    return: dx_diff_std, dy_diff_std
'''
def calc_dxdy_std_gnss(data1, data2, on='station',col_name="dx",col_name2="dy",
                       sigma_e_col='dVe',sigma_n_col='dVn',n_params=2):
    # 只保留必要列
    cols = ['lon', 'lat', col_name, col_name2, 'station']
    d1 = data1[cols].copy()
    d2 = data2[cols].copy()

    # 合并
    if on == 'station':
        merged = pd.merge(d1, d2, on='station', suffixes=('_1', '_2'))
    elif on == 'lonlat':
        merged = pd.merge(d1, d2, on=['lon', 'lat'], suffixes=('_1', '_2'))

    # 计算差值
    col_name11 = col_name+'_1'
    col_name12 = col_name+'_2'
    col_name21 = col_name2+'_1'
    col_name22 = col_name2+'_2'
    dx_diff = merged[col_name11] - merged[col_name12]
    dy_diff = merged[col_name21] - merged[col_name22]

    # 计算标准差
    dx_std = dx_diff.std()
    dy_std = dy_diff.std()
    dx_rmse = np.sqrt(np.mean(dx_diff**2))
    dy_rmse = np.sqrt(np.mean(dy_diff**2))
    d_rmse = np.sqrt(dx_rmse**2 + dy_rmse**2)

    # 观测不确定度（若未提供则按 1 处理）
    # # 若两侧同名，仅取一侧
    if sigma_e_col:
        se = merged.get(sigma_e_col + '_1', merged.get(sigma_e_col))  
        if se is None:
            se = 1.0
    else:
        se = 1.0

    if sigma_n_col:
        sn = merged.get(sigma_n_col + '_1', merged.get(sigma_n_col))
        if sn is None:
            sn = 1.0
    else:
        sn = 1.0

    # 转为数组（支持标量或列向量）
    se = np.asarray(se, dtype=float)
    sn = np.asarray(sn, dtype=float)
    if se.size == 1: se = np.full_like(dx_diff, float(se))
    if sn.size == 1: sn = np.full_like(dy_diff, float(sn))

    # χ² 与 reduced χ²
    # chi2 = Σ[(de/se)^2 + (dn/sn)^2]
    chi2 = np.sum((dx_diff / se) ** 2 + (dy_diff / sn) ** 2)
    dof = 2 * len(merged) - int(n_params)
    if dof <= 0:
        raise ValueError("自由度 <= 0，请检查 n_params 或数据量。")
    chi2_red = chi2 / dof



    return dx_std, dy_std,dx_rmse,dy_rmse, d_rmse, chi2_red

'''
@description: 计算两个速度场insar数据（data1, data2）对齐后 dx, dy 的标准、RMES、χ²，以经纬度对齐
@Author: QiLan Gao
@Date: 2025-09-20 11:25:17
@return {dx_std, dy_std, dx_rmse, dy_rmse , chi2_red}
    param data1: DataFrame，包含 'lon','lat','dx','dy','station'
    param data2: DataFrame，包含 'lon','lat','dx','dy','station'
    param on: 匹配方式：'station' 或 'lonlat'
    param col_name: dx列名（默认为'dx'）
    param col_name2: dy列名（默认为'dy'）
'''
def calc_dxdy_std_insar(data1, data2, on='lonlat', col_name="dx", col_name2="dy",
                        sigma_e_col='dVe',sigma_n_col='dVn',n_params=2):
    # 只保留需要的列
    cols = ['lon', 'lat', col_name, col_name2, 'station']
    d1 = data1[cols].copy()
    d2 = data2[cols].copy()

    # 合并方式
    if on == 'station':
        merged = pd.merge(d1, d2, on='station', suffixes=('_1', '_2'))
    elif on == 'lonlat':
        merged = pd.merge(d1, d2, on=['lon', 'lat'], suffixes=('_1', '_2'))
    else:
        raise ValueError("参数 'on' 只能是 'station' 或 'lonlat'")

    # 计算差值
    dx_diff = merged[f"{col_name}_1"] - merged[f"{col_name}_2"]
    dy_diff = merged[f"{col_name2}_1"] - merged[f"{col_name2}_2"]

    # 计算标准差和RMSE
    dx_std = dx_diff.std()
    dy_std = dy_diff.std()
    dx_rmse = np.sqrt(np.mean(dx_diff ** 2))
    dy_rmse = np.sqrt(np.mean(dy_diff ** 2))

        # 观测不确定度（若未提供则按 1 处理）
    if sigma_e_col:
        se = merged.get(sigma_e_col + '_1', merged.get(sigma_e_col))
        if se is None:
            se = 1.0
    else:
        se = 1.0

    if sigma_n_col:
        sn = merged.get(sigma_n_col + '_1', merged.get(sigma_n_col))
        if sn is None:
            sn = 1.0
    else:
        sn = 1.0

    # 转为数组（支持标量或列向量）
    se = np.asarray(se, dtype=float)
    sn = np.asarray(sn, dtype=float)
    if se.size == 1: se = np.full_like(dx_diff, float(se))
    if sn.size == 1: sn = np.full_like(dy_diff, float(sn))

    # χ² 与 reduced χ²
    # chi2 = Σ[(de/se)^2 + (dn/sn)^2]
    chi2 = np.sum((dx_diff / se) ** 2 + (dy_diff / sn) ** 2)
    dof = 2 * len(merged) - int(n_params)
    if dof <= 0:
        raise ValueError("自由度 <= 0，请检查 n_params 或数据量。")
    chi2_red = chi2 / dof

    return dx_std, dy_std, dx_rmse, dy_rmse , chi2_red