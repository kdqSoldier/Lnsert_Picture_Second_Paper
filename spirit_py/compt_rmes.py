# -*- coding: utf-8 -*-
'''
@Description: 
@Author: QiLan Gao
@Date: 2025-06-28 11:31:41
@LastEditTime: 2026-01-16 20:14:55
@LastEditors: QiLan Gao
'''
import datetime
import re , os
import numpy as np
from math import radians, degrees, sin, cos, atan2, sqrt
from scipy.optimize import least_squares
import pandas as pd
import read_file
import math
import compte_ways
import get_GnssDiffSimulation as get_model_v
import draw_rmes


# 用正则解析 S/N
_SN_REGEX = re.compile(r"S(?P<S>\d+(?:\.\d+)?e[+\-]?\d+)N(?P<N>\d+(?:\.\d+)?e[+\-]?\d+)", re.IGNORECASE)

def parse_S_N_from_sheet_name(sheet_name: str):
    """
    从类似 'S1e21N1e19_6604.0_6600.0' 中提取 '1e21', '1e19'。
    """
    m = _SN_REGEX.search(sheet_name)
    if not m:
        return None, None
    return m.group("S"), m.group("N")

'''
@description: 欧拉极类，包含计算速度的方法
@Author: QiLan Gao
@Date: 2025-09-20 12:06:08
@return {*}
'''
class EulerPole:
    def __init__(self, lat, lon, rate):
        self.lat = lat
        self.lon = lon
        self.rate = rate

    def velocity(self, lat, lon):
        lat1 = radians(lat)
        lon1 = radians(lon)
        lat2 = radians(self.lat)
        lon2 = radians(self.lon)

        R = 6.378137 * 1e9  # mm
        # R = 6371e3 * 1000

        omega = radians(self.rate) / 1e6  # deg/Myr -> rad/yr

        r = np.array([
            cos(lat1) * cos(lon1),
            cos(lat1) * sin(lon1),
            sin(lat1)
        ])

        w = omega * np.array([
            cos(lat2) * cos(lon2),
            cos(lat2) * sin(lon2),
            sin(lat2)
        ])

        v = np.cross(w, r) * R

        east = -sin(lon1) * v[0] + cos(lon1) * v[1]
        north = -sin(lat1) * cos(lon1) * v[0] - sin(lat1) * sin(lon1) * v[1] + cos(lat1) * v[2]

        speed = sqrt(east**2 + north**2)
        azimuth = degrees(atan2(east, north)) % 360

        return azimuth, speed

'''
@description: 计算经纬度点列表的 VE/VN 速度，使用欧拉参数计算模型速率
@Author: QiLan Gao
@Date: 2025-09-20 12:06:17
@return {*}
@param {*} pole_params
@param {*} lat_list
@param {*} lon_list
'''
def compute_ve_vn(pole_params, lat_list, lon_list):
    pole = EulerPole(*pole_params)
    VE, VN = [], []
    for lat, lon in zip(lat_list, lon_list):
        az, speed = pole.velocity(lat, lon)
        az_rad = np.radians(az)
        ve = speed * np.sin(az_rad)
        vn = speed * np.cos(az_rad)
        VE.append(ve)
        VN.append(vn)
    return np.array(VE), np.array(VN)

'''
@description: 使用 insar 数据拟合欧拉极参数
@Author: QiLan Gao
@Date: 2025-09-20 12:06:50
@return {*}
@param {*} df 包含列 'Lat', 'Lon', 'Ve', 'Vn' 的 DataFrame
@param {*} verbose 是否打印每次迭代的 RMS 信息
@param {*} return_residuals 最优欧拉极参数 [lat, lon, rate]
'''
def fit_euler_pole_from_gnss(df, verbose=True,return_residuals=True):
    """
    使用 GNSS Ve/Vn 数据拟合欧拉极参数
    参数：
        df: 包含列 'Lat', 'Lon', 'Ve', 'Vn' 的 DataFrame
        verbose: 是否打印每次迭代的 RMS 信息
    返回：
        最优欧拉极参数 [lat, lon, rate]
    """

    lat_list = df['lat'].values
    lon_list = df['lon'].values
    ve_obs = df['Ve'].values
    vn_obs = df['Vn'].values

    def residuals(pole_params):
        ve_pred, vn_pred = compute_ve_vn(pole_params, lat_list, lon_list)
        res = np.concatenate([(ve_obs - ve_pred), (vn_obs - vn_pred)])
        rms = np.sqrt(np.mean(res**2))
        if verbose:
            print(f"  Try lat={pole_params[0]:.2f}, lon={pole_params[1]:.2f}, \
                  rate={pole_params[2]:.4f} → RMS = {rms:.3f} mm/yr")
        return res

    x0 = [60.0, 120.0, 0.2]  # 初始猜测
    result = least_squares(residuals, x0, verbose=2,xtol=1e-10)

    best_params = result.x
    if return_residuals:
        # 计算残差
        ve_pred, vn_pred = compute_ve_vn(best_params, lat_list, lon_list)
        df['Ve_pred'] = ve_pred
        df['Vn_pred'] = vn_pred
        df['Ve_res'] = df['Ve'] - df['Ve_pred']
        df['Vn_res'] = df['Vn'] - df['Vn_pred']
        df['Res_mm_per_yr'] = np.sqrt(df['Ve_res']**2 + df['Vn_res']**2)

    return best_params, df


'''
@description: 迭代拟合欧拉极并剔除高残差站点
@Author: QiLan Gao
@Date: 2025-09-20 12:07:31
@return {*} 最终欧拉极参数、最终数据 DataFrame（含残差列）
@param {*} df_init 初始 GNSS 数据 DataFrame，包含 lat, lon, Ve, Vn
@param {*} threshold 剔除阈值，单位 mm/yr（默认 2）
@param {*} max_iter 最大迭代次数
@param {*} verbose 是否打印每次迭代信息
'''
def iterative_fit_euler_pole(df_init, threshold=2.0, max_iter=100, verbose=True):
    """
    迭代拟合欧拉极并剔除高残差站点
    参数：
        df_init: 初始 GNSS 数据 DataFrame，包含 lat, lon, Ve, Vn
        threshold: 剔除阈值，单位 mm/yr（默认 2）
        max_iter: 最大迭代次数
        verbose: 是否打印每次迭代信息
    返回：
        最终欧拉极参数、最终数据 DataFrame（含残差列）
    """
    df_working = df_init.copy()
    for i in range(max_iter):
        if verbose:
            print(f"\n====== 第 {i+1} 次拟合 ======")
        params, df_out = fit_euler_pole_from_gnss(df_working, verbose=verbose, return_residuals=True)

        # 剔除高残差站点
        initial_count = len(df_working)
        df_filtered = df_out[df_out['Res_mm_per_yr'] <= threshold].copy()
        filtered_count = len(df_filtered)

        if verbose:
            removed = initial_count - filtered_count
            print(f"  剔除残差超过 {threshold} mm/yr 的站点数: {removed}")
            print(f"  保留站点数: {filtered_count}")

        # 判断是否继续迭代
        if removed == 0:
            if verbose:
                print("  无需进一步剔除，迭代终止。")
            return params, df_filtered

        df_working = df_filtered

    print("达到最大迭代次数，返回最后结果。")
    return params, df_working

'''
@description: 欧拉参数标准化
@Author: QiLan Gao
@Date: 2025-09-20 12:08:08
@return {*}
@param {*} lat
@param {*} lon
@param {*} omega
'''
def normalize_euler_pole(lat, lon, omega):
    if omega < 0:
        lat = -lat
        lon = (lon + 180) % 360
        if lon > 180:
            lon -= 360
        omega = -omega
    return lat, lon, omega

import pandas as pd

def proportion_rmse(dx_rmse, dy_rmse, proportion_x=0.8, proportion_y=0.2):
    """
    按比例计算综合 RMSE
    """
    return math.sqrt((dx_rmse**2)*proportion_x + (dy_rmse**2)*proportion_y)

def gnss_choice_f(gnss_choice_file,dfin_black,gnss_choice=False):
    gnss_choice_stations = None
    if gnss_choice:
        gnss_choice_stations = pd.read_csv(gnss_choice_file, header=None,skiprows=1, names=['Station'])
        dfin_black_choice = dfin_black[ dfin_black['station'].isin(gnss_choice_stations['Station']) ].copy()
        print(f"筛选后 GNSS 站点数: {len(dfin_black_choice)+1}")
        print(dfin_black_choice)
    else:
        dfin_black_choice = dfin_black.copy()
        print(f"未筛选 GNSS 站点数: {len(dfin_black_choice)}")

    return dfin_black_choice,gnss_choice_stations

'''
@description: 初始化日志系统，所有print输出同时写入控制台和日志文件。日志文件名为：脚本名_时间.log
@Author: QiLan Gao
@Date: 2025-09-20 12:08:30
@return {*} 返回日志文件名
'''
if __name__ == "__main__":
    
    out_path = r"D:\OMEN_data\project\python\Lnsert_Picture_Second_Paper\rms_data"
    out_model_gnss_euler =r'model_gnss_residuals_eulor.csv'
    # out_png_name = r"SN_chix2_interp_lower.png"
    out_png_name = r"SN_chix2_interp_upeer.png"
    # model_name_path = r"new_data\Gmt_groung_two.xlsx"
    # dfin = draw_velocity.ep_input_data()
    draw_type = "all"  # "all"(csv,  all data)  "one"(txt, only one data)
    # True 则选择筛选GNSS数据点
    gnss_choice = True
    gnss_choice_file=r"gnss_choice_stations_small.txt"

    # 包含所有点的误差文件
    current_time =  datetime.datetime.now().strftime("%m-%d_%H-%M-%S")
    out_excel = os.path.join(out_path,f"rms_gnss_allpoint{current_time}.xlsx")

    out_file = os.path.join(out_path,f"rmes_{current_time}.txt")
    out_maxwell_rms = os.path.join(out_path,f"rms_maxwell_all_{current_time}.csv")
    
    # excel_model_name = r"ground_last_times_allupper.xlsx"
    excel_model_name = r"ground_last_times_alllower.xlsx"
    xls = pd.ExcelFile(excel_model_name)
    sheet_names = xls.sheet_names
    draw_file ={"all": out_maxwell_rms, "one": out_file}
    # parquet_name_path = r"new_data\ground_pred.parquet"
    # read_cellpoint_parquet = read_file.read_cellpoint_parquet(parquet_name_path)
    # parquet_sheet_=read_cellpoint_parquet["time_hi"].unique()
    # parquet_sheet_num = len(read_cellpoint_parquet["time_hi"].unique())

    # xls = pd.ExcelFile(model_name_path)
    # sheet_names = xls.sheet_names



    # === 读取 GNSS 原始数据 ===
    # gnss_black_file = r'gnss_residuals_eulor_all_s.csv'  # GNSS点文件
    gnss_black_file = r'gnss_residuals_eulor_all_sandn.csv'
    # gnss_file = r'GNSS_ALS.DAT'
    # dfin_black = read_file.read_arcgis_data(gnss_black_file)
    dfin_black = read_file.read_gnss_nobulk_geteulerpy(gnss_black_file)
    
    # 是否自己选择GNSS点
    dfin_black_choice , gnss_choice_stations = gnss_choice_f(gnss_choice_file,dfin_black, gnss_choice=gnss_choice)

    data = dfin_black_choice.copy()
    data.rename(columns={'Station':'station','Ve_res':'Ve','Vn_res':'Vn'}, inplace=True)
    results_all_snmaxwel = []
    diff_dfs = {}
    for model_sheet_name in sheet_names:

        ##===========================================
        model_data_all = get_model_v.main(gnss_file=None, df = data[["station", "lon","lat" ]],model_name=excel_model_name,model_sheet_name=model_sheet_name)
        # model_data_all = get_model_v.main_parquet(gnss_file=None, df = data[["station", "lon","lat" ]],parquet_name=parquet_name_path, parquet_sheet_num=parquet_sheet_num)
        model_data = model_data_all.copy()
        ##===========================================
        # data.rename(columns={'Ve': 'Ve_gnss', 'Vn': 'Vn_gnss','Ve_res': 'Ve', 'Vn_res': 'Vn'}, inplace=True)
        model_data.rename(columns={'Ve_model': 'Ve', 'Vn_model': 'Vn'}, inplace=True)
        # print(data.columns.to_list())
        dx_std, dy_std,dx_rmse,dy_rmse, d_rmse, chix2 = compte_ways.calc_dxdy_std_gnss(data, model_data, on='station',col_name="Ve",col_name2="Vn",)
        df_diff = compte_ways.calc_dxdy_std_gnss_allpoint(data, model_data,  on='station',col_name="Ve",col_name2="Vn",)
        # 保存当前模型的误差DataFrame到字典
        diff_dfs[model_sheet_name] = df_diff

        # 解析 S/N
        s_str, n_str = parse_S_N_from_sheet_name(model_sheet_name)
        results_all_snmaxwel.append({"S": s_str,"N": n_str,"dx_std": dx_std,"dy_std": dy_std,
                                     "dx_rmse": dx_rmse,"dy_rmse": dy_rmse,"dall_rmse": d_rmse,
                                     "d_rmseE2N8": proportion_rmse(dx_rmse,dy_rmse,0.2,0.8),
                                     "d_rmseE5N5": proportion_rmse(dx_rmse,dy_rmse,0.5,0.5),
                                     "d_rmseE8N2": proportion_rmse(dx_rmse,dy_rmse,0.8,0.2),
                                     "d_rmseE6N4": proportion_rmse(dx_rmse,dy_rmse,0.6,0.4),
                                     "chix2": chix2})

        # 配比 NS/EA 8:2
        d_rmse_proportion = proportion_rmse(dx_rmse=dx_rmse ,dy_rmse=dy_rmse, proportion_x=0.8,proportion_y=0.2)

        print(f"\n=== 模型: {model_sheet_name} ===    chix2:  {chix2:.6f}")
        with open(out_file, "a", encoding="utf-8") as f:
            f.write(f"\n=== 模型: {model_sheet_name} ===    chix2:  {chix2:.6f}")

    # 保存所有点的误差值
    with pd.ExcelWriter(out_excel, engine='openpyxl') as writer:
        for name, df in diff_dfs.items():
            safe_name = str(name)[:31] 
            df.to_excel(writer, sheet_name=safe_name, index=False)
    print(f"\n✅ 已保存所有 df_diff 至 {out_excel}")

    # 保存整体误差项
    pd.DataFrame(results_all_snmaxwel).to_csv(out_maxwell_rms, index=False)

    # draw_type = "one"(txt, only one data)  # "all"(csv,  all data)     
    # draw_type = "all"(csv,  all data) 时draw_rms_name参数才有效
    draw_rmes.main(in_file_=draw_file[draw_type] , draw_type = draw_type ,draw_rms_name = "chix2",png_name=out_png_name)  # d_rmseE2N8  d_rmseE5N5  d_rmseE8N2 dall_rmse

        




