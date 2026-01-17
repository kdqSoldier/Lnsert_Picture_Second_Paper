'''
@Description: model地表数据文件差值指定位置的速度场
@Author: QiLan Gao
@Date: 2025-07-02 18:21:12
@LastEditTime: 2025-09-30 10:14:35
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import Rbf
import read_file
from scipy.interpolate import griddata

'''
@description: 对插值结果与GNSS观测进行误差分析，包括残差计算、统计量输出和可视化。(未使用)
@Author: QiLan Gao
@Date: 2025-09-20 12:11:38
@return {*}        
    df_gnss: 添加了误差列的 DataFrame
    metrics: dict 格式返回的 RMSE / MAE 等评估指标
@param {*}
    df_gnss: DataFrame，包含模型插值列和观测列
    ve_col_model: 模型Ve列名（默认 'Ve_model'）
    vn_col_model: 模型Vn列名（默认 'Vn_model'）
    ve_col_obs: 观测Ve列名（默认 'Ve_obs'）
    vn_col_obs: 观测Vn列名（默认 'Vn_obs'）
    plot: 是否绘图（默认 True）
'''
def evaluate_velocity_errors(df_gnss, ve_col_model='Ve_model', vn_col_model='Vn_model',
                              ve_col_obs='Ve_obs', vn_col_obs='Vn_obs', plot=True):


    # 计算误差
    df_gnss['Ve_error'] = df_gnss[ve_col_model] - df_gnss[ve_col_obs]
    df_gnss['Vn_error'] = df_gnss[vn_col_model] - df_gnss[vn_col_obs]
    df_gnss['V_total_error'] = np.sqrt(df_gnss['Ve_error']**2 + df_gnss['Vn_error']**2)

    # 计算指标
    ve_rmse = np.sqrt(np.mean(df_gnss['Ve_error']**2))
    vn_rmse = np.sqrt(np.mean(df_gnss['Vn_error']**2))
    vt_rmse = np.sqrt(np.mean(df_gnss['V_total_error']**2))

    ve_mae = np.mean(np.abs(df_gnss['Ve_error']))
    vn_mae = np.mean(np.abs(df_gnss['Vn_error']))
    vt_mae = np.mean(np.abs(df_gnss['V_total_error']))

    metrics = {
        'RMSE_Ve': ve_rmse,
        'RMSE_Vn': vn_rmse,
        'RMSE_Total': vt_rmse,
        'MAE_Ve': ve_mae,
        'MAE_Vn': vn_mae,
        'MAE_Total': vt_mae
    }

    # 打印统计信息
    print("=== 插值误差评估结果 ===")
    for k, v in metrics.items():
        print(f"{k}: {v:.4f} mm/yr")

    # 绘图
    if plot:
        ve_obs = df_gnss[ve_col_obs].values
        ve_model = df_gnss[ve_col_model].values
        vn_obs = df_gnss[vn_col_obs].values
        vn_model = df_gnss[vn_col_model].values

        fig, axes = plt.subplots(1, 2, figsize=(12, 6), constrained_layout=True)

        # Ve图
        axes[0].scatter(ve_obs, ve_model, c='blue', alpha=0.7)
        axes[0].plot([-5, 5], [-5, 5], 'k--')
        axes[0].set_xlabel('Observed Ve (mm/yr)')
        axes[0].set_ylabel('Interpolated Ve (mm/yr)')
        axes[0].set_title('Ve: Observed vs Interpolated')
        axes[0].grid(True)
        axes[0].axis('equal')

        # Vn图
        axes[1].scatter(vn_obs, vn_model, c='green', alpha=0.7)
        axes[1].plot([-5, 5], [-5, 5], 'k--')
        axes[1].set_xlabel('Observed Vn (mm/yr)')
        axes[1].set_ylabel('Interpolated Vn (mm/yr)')
        axes[1].set_title('Vn: Observed vs Interpolated')
        axes[1].grid(True)
        axes[1].axis('equal')

        plt.suptitle('Observed vs Interpolated Velocities')
        plt.show()

    return df_gnss, metrics

'''
@description:  使用 RBF 插值，将模型速度场插值到指定 GNSS 点
@Author: QiLan Gao
@Date: 2025-09-20 12:13:09
@return {*} 插值后速度场数据 'Ve_model_rbf', 'Vn_model_rbf'
@param {*} df_model DataFrame，包含 'Lon', 'Lat', 'Ve', 'Vn'
@param {*} df_gnss DataFrame，包含 'Lon', 'Lat'
@param {*} method RBF 核函数类型，可选：'multiquadric', 'inverse', 'gaussian', 'linear', 'cubic', 'quintic', 'thin_plate'
'''
def interpolate_velocity_to_gnss_rbf(df_model, df_gnss, method='multiquadric'):

    # 模型点
    model_lon = df_model['lon'].values
    model_lat = df_model['lat'].values
    model_Ve = df_model['Ve'].values
    model_Vn = df_model['Vn'].values

    # GNSS点
    gnss_lon = df_gnss['lon'].values
    gnss_lat = df_gnss['lat'].values

    # RBF插值器
    rbf_ve = Rbf(model_lon, model_lat, model_Ve, function='thin_plate')
    rbf_vn = Rbf(model_lon, model_lat, model_Vn, function='thin_plate')

    # 插值
    df_gnss['Ve_model'] = rbf_ve(gnss_lon, gnss_lat)
    df_gnss['Vn_model'] = rbf_vn(gnss_lon, gnss_lat)

    # df_gnss, metrics = evaluate_velocity_errors(df_gnss)
    return df_gnss

'''
@description: 根据指定范围或公共范围裁剪两个数据集。
@Author: QiLan Gao
@Date: 2025-09-20 12:14:04
@return {*} df1_clip, df2_clip: 裁剪后的两个 DataFrame
@param {*} df1 pandas.DataFrame，必须包含 'Lon' 和 'Lat' 列
@param {*} df2 pandas.DataFrame，必须包含 'Lon' 和 'Lat' 列
@param {*} extent list, 格式为 [lon_min, lon_max, lat_min, lat_max]，如果为空，则自动计算交集范围
@param {*} buffer float, 如果 extent 为空，则用于扩大交集范围的缓冲（单位：度）
'''
def clip_datasets_by_extent(df1, df2, extent=None, buffer=0.0):

    if extent==None:  # extent为空，自动求交集范围
        lon_min = max(df1['lon'].min(), df2['lon'].min()) - buffer
        lon_max = min(df1['lon'].max(), df2['lon'].max()) + buffer
        lat_min = max(df1['lat'].min(), df2['lat'].min()) - buffer
        lat_max = min(df1['lat'].max(), df2['lat'].max()) + buffer
    else:  # 使用用户提供的范围
        lon_min, lon_max, lat_min, lat_max = extent

    # 裁剪
    df1_clip = df1[
        (df1['lon'] >= lon_min) & (df1['lon'] <= lon_max) &
        (df1['lat'] >= lat_min) & (df1['lat'] <= lat_max)
    ].copy()

    df2_clip = df2[
        (df2['lon'] >= lon_min) & (df2['lon'] <= lon_max) &
        (df2['lat'] >= lat_min) & (df2['lat'] <= lat_max)
    ].copy()

    return df1_clip, df2_clip

'''
@description: 使用 scipy 的 griddata 方法将模型速度场插值到指定 GNSS 点
@Author: QiLan Gao
@Date: 2025-09-20 12:14:51
@return {*} df_gnss:  Ve_model 和 Vn_model 列的数据
@param {*} df_model 包含 'Lon', 'Lat', 'Ve', 'Vn'
@param {*} df_gnss 包含 'Lon', 'Lat'
@param {*} method 插值方法（'linear', 'nearest', 'cubic'）
'''
def interpolate_velocity_griddata(df_model, df_gnss, method='linear'):

    # 模型点位置和值
    model_points = df_model[['lon', 'lat']].values
    values_Ve = df_model['Ve'].values
    values_Vn = df_model['Vn'].values

    # GNSS插值目标点
    gnss_points = df_gnss[['lon', 'lat']].values

    # 插值
    ve_interp = griddata(model_points, values_Ve, gnss_points, method=method)
    vn_interp = griddata(model_points, values_Vn, gnss_points, method=method)

    # 写入结果
    df_gnss['Ve_model'] = ve_interp
    df_gnss['Vn_model'] = vn_interp

    return df_gnss

'''
@description: 如果数据是Excel文件使用这个方法，读取Excel。数据为地表形变数据
@Author: QiLan Gao
@Date: 2025-09-20 12:15:34
@return {*}
@param {*} gnss_file : 要插值的数据点，GNSS数据点
@param {*} model_name : 模型数据文件Excel
@param {*} model_sheet_name : 模型数据文件Excel的sheet名
@param {*} df : 和gnss_file二选一，如果传入gnss_file则df无效。但注意数据格式和gnss_file一致
'''
def main(gnss_file = None ,model_name = r"ground_all_diffFault.xlsx", model_sheet_name = 'S1e19N1e21_500.0_498.0' , df = None,ground_datatype='xlsx'):
    # 读取 GNSS 数据
    if gnss_file == None:
        gnss_file = r'数据汇总\GPS数据20250520\GNSS0520.txt'  # GNSS点
    else:
        gnss_file = gnss_file
    if df is None:
        df_gnss =read_file.read_gnss_pd(gnss_file)
    else :
        df_gnss = df

    out_file_gs84_ground = r"model_pylith_gs84_groundgrid_temp.gnssdat"
    out_file_velocity = r"model_gnss_all_station_temp.gnssdat"
    # # 模型数据
    # model_file = r"maxwell_ground_new_py.txt"  # 模型数据
    # df_model = read_file.read_model_pd(model_file)

    # 原始模型数据'Lock10_500.0_498.0','S5e19N5e21_500.0_498.0'
    # model_file_pylith = [r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",'Lock10_500.0_498.0']  # 模型数据]
    # model_file_pylith = [r"ground_all.xlsx",'S5e19N5e21_500.0_498.0']  # 模型数据  ground_all_diffFault.xlsx
    model_file_pylith = [model_name, model_sheet_name]
    # 读取 pylith 模型数据 默认单位为 mm/yr
    df_model_pylith_math ,df_model_pylith_gs84  = read_file.read_pylith_ground_xlsx(model_file_pylith[0], sheet_name=model_file_pylith[1],multiple=1,row_name=None)
    # df_model_pylith_math ,df_model_pylith_gs84  = read_file.read_pylith_ground(model_file_pylith[0], sheet_name=model_file_pylith[1],multiple=1,  = ground_datatype)

    read_file.save_csv(df_model_pylith_gs84, out_file_gs84_ground, index=False,sep=' ')

    df_model_pylith_gs84_small, df_gnss_small=clip_datasets_by_extent(df_model_pylith_gs84,df_gnss, extent=None, buffer=1)

    df_gnss_model = interpolate_velocity_griddata(df_model_pylith_gs84_small, df_gnss_small,  method='cubic')

    read_file.save_csv(df_gnss_model, out_file_velocity, index=False,sep=' ')
    # print(df_gnss_model[['lon', 'lat', 'Ve_model', 'Vn_model']].head(100))

    return df_gnss_model
    # get_data_gps_simulation("maxwell_ground_new_py.txt", ven_df)

'''
@description: 如果数据是parquet文件使用这个方法，读取parquet。数据为地表形变数据
@Author: QiLan Gao
@Date: 2025-09-20 12:16:00
@return {*}
@param {*} gnss_file : 要插值的数据点，GNSS数据点
@param {*} model_name : 模型数据文件parquet
@param {*} model_sheet_name : 模型数据文件parquet的time列要筛选的数据，即要提取那一年份的数据
@param {*} df : 和gnss_file二选一，如果传入gnss_file则df无效。但注意数据格式和gnss_file一致
'''
def main_parquet(gnss_file = None ,parquet_name = r"new_data\ground_pred.parquet", parquet_sheet_num = 500 , df = None):
    # 读取 GNSS 数据
    if gnss_file == None:
        gnss_file = r'数据汇总\GPS数据20250520\GNSS0520.txt'  # GNSS点
    else:
        gnss_file = gnss_file
    if df is None:
        df_gnss =read_file.read_gnss_pd(gnss_file)
    else :
        df_gnss = df



    out_file_gs84_ground = r"model_pylith_gs84_groundgrid_temp.gnssdat"
    out_file_velocity = r"model_gnss_all_station_temp.gnssdat"
    # # 模型数据
    # model_file = r"maxwell_ground_new_py.txt"  # 模型数据
    # df_model = read_file.read_model_pd(model_file)

    # 原始模型数据'Lock10_500.0_498.0','S5e19N5e21_500.0_498.0'
    # model_file_pylith = [r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",'Lock10_500.0_498.0']  # 模型数据]
    # model_file_pylith = [r"ground_all.xlsx",'S5e19N5e21_500.0_498.0']  # 模型数据  ground_all_diffFault.xlsx
    model_file_pylith = [parquet_name, parquet_sheet_num]
    # 读取 pylith 模型数据 默认单位为 mm/yr
    df_model_pylith_gs84_all  = read_file.read_ground_parquet(model_file_pylith[0])
    if parquet_sheet_num==None:
        parquet_sheet_num = df_model_pylith_gs84_all['time_hi'].max()
    df_model_pylith_gs84  = df_model_pylith_gs84_all[df_model_pylith_gs84_all["time_hi"] == parquet_sheet_num]
    read_file.save_csv(df_model_pylith_gs84, out_file_gs84_ground, index=False,sep=' ')

    df_model_pylith_gs84_small, df_gnss_small=clip_datasets_by_extent(df_model_pylith_gs84,df_gnss, extent=None, buffer=1)

    df_gnss_model = interpolate_velocity_griddata(df_model_pylith_gs84_small, df_gnss_small,  method='cubic')

    read_file.save_csv(df_gnss_model, out_file_velocity, index=False,sep=' ')
    # print(df_gnss_model[['lon', 'lat', 'Ve_model', 'Vn_model']].head(100))

    return df_gnss_model
    # get_data_gps_simulation("maxwell_ground_new_py.txt", ven_df)

if __name__ == "__main__":
    # main(gnss_file=None,df =None)
    main_parquet(gnss_file=r"数据汇总\GPS数据20250520\GNSS0520.txt",df =None)