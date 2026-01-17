# -*- coding: utf-8 -*-
'''
@Description: 欧拉极计算与拟合，包含迭代剔除异常点功能，数据使用insar数据
                具体步骤：点集1计算欧拉极参数->计算点集1的模型速度->点集2扣除模型速度->
                计算点集2与模型速度的差异->计算差异的标准差和RMS->绘图->保存实验记录
@Author: QiLan Gao
@Date: 2025-06-28 11:31:41
@LastEditTime: 2025-09-30 08:53:50
@LastEditors: QiLan Gao
'''
import numpy as np
from math import radians, degrees, sin, cos, atan2, sqrt
from scipy.optimize import least_squares
import compte_ways , draw_velocity_insar , read_file
import os , sys , datetime 
import get_GnssDiffSimulation as get_model_v


'''
@description: docx 实验记录保存
@Author: QiLan Gao
@Date: 2025-09-20 12:05:44
@return {*}
'''
def save_log_docx(
        out_file_png='insar_velocity_map2.png', 
        params =None , 
        params_norm =[],
        std = [],
        df_result = None,
        insar_file = None,
        insar_all_file =None,
        model_data_all =None,
        out_insar_euler =None,
        out_model_insar_euler =None,
        ):
        # ...existing code...
    docx_path = f"实验记录docxANDdata\\insar_experiment_record_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    read_file.save_experiment_record(
        docx_path=docx_path,
        img_path=out_file_png,
        params=params,
        params_norm=(params_norm[0],params_norm[1],params_norm[2]),
        dx_std=std[0], dy_std=std[1], dx_rmse=std[2], dy_rmse=std[3],
        df_final=df_result,
        insar_file=insar_file,
        insar_all_file=insar_all_file,
        model_data_all=model_data_all[['station', 'lat', 'lon','Ve_model' ,'Vn_model']]
    )
    read_file.save_experiment_folder(
        img_path=out_file_png,
        docx_path=docx_path,
        insar_file=insar_file,
        insar_all_file=insar_all_file,
        csv_files=[
            out_insar_euler,
            out_model_insar_euler
        ]
    )
        # ...existing code...
    summary_docx = r"实验记录docxANDdata\insar_experiment_summary.docx"
    read_file.append_experiment_summary(
        docx_path=summary_docx,
        img_path=out_file_png,
        threshold=threshold,
        dx_std=std[0], dy_std=std[1], dx_rmse=std[2], dy_rmse=std[3],
        params=params,
        lat_norm=params_norm[0], lon_norm=params_norm[1], rate_norm=params_norm[2]
    )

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

    # 提取经纬度和速度数据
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

    # 复制初始数据以避免修改原始 DataFrame
    df_working = df_init.copy()
    for i in range(max_iter):
        if verbose:
            print(f"\n====== 第 {i+1} 次拟合 ======")
        params, df_out = fit_euler_pole_from_gnss(df_working, verbose=False, return_residuals=True)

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

'''
@description: 初始化日志系统，所有print输出同时写入控制台和日志文件。日志文件名为：脚本名_时间.log
@Author: QiLan Gao
@Date: 2025-09-20 12:08:30
@return {*} 返回日志文件名
'''
def init_logger():

    script_name = os.path.splitext(os.path.basename(__file__))[0]
    now_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"log\\{script_name}_{now_str}.log"
    log_file = open(log_filename, "w", encoding="utf-8")

    class Logger(object):
        def __init__(self, *files):
            self.files = files
        def write(self, message):
            for f in self.files:
                f.write(message)
                f.flush()
        def flush(self):
            for f in self.files:
                f.flush()

    sys.stdout = Logger(sys.__stdout__, log_file)
    sys.stderr = Logger(sys.__stderr__, log_file)
    return log_filename

'''
@description: 程序入口
@Author: QiLan Gao
@Date: 2025-09-20 12:08:52
@return {*}
'''
if __name__ == "__main__":
    
    
    out_file_png=r'insar_velocity_map2.png'
    model_name_path = r"Z:\second_article\poumian_all_excel\auto_small_vertical_08-27_12-54-01.xlsx"
    out_insar_euler =r"insar_residuals_eulor.csv"
    out_model_insar_euler =r'model_insar_residuals_eulor.csv'
    sorn = 'n' # 'n' or 's'

    parquet_name_path = r"Z:\second_article\auto_small_vertical_09-28_02-57-54_readme_changeslip_smooth\ground_pred.parquet"
    parquet_sheet_num = None # None表示使用最大时间点
    
    log_filename = init_logger()
    # dfin = draw_velocity.ep_input_data()
    insar_euler_file_all = {'n':r'arcgis_insar_n.insatdat','s':r'arcgis_insar.insatdat'}
    insar_euler_file = insar_euler_file_all[sorn]
    dfin = read_file.read_arcgis_insar(insar_euler_file)
    df =dfin
    df.rename(columns={'OBJECTID':'Station'}, inplace=True)

    dataaa = []
    for i in np.arange(0.22,1.0,5):
        # 过滤系数
        threshold = 0.22

        # 拟合欧拉参数-最小二乘
        params, df_out = fit_euler_pole_from_gnss(df,verbose=False)


        # 数据过滤，去掉误差大的点：误差定义为欧垃模型与实际速率的差值
        params, df_final = iterative_fit_euler_pole(df, threshold=threshold, max_iter=10,verbose=True)


        # === 读取 GNSS 原始数据 ===
        insar_black_file_all = {'n':r'arcgis_insar_all_n.insatdat','s':r'arcgis_insar_all.insatdat'}
        insar_black_file = insar_black_file_all[sorn]
        # gnss_file = r'GNSS_ALS.DAT'
        dfin_black = read_file.read_arcgis_insar(insar_black_file)
        df2 = dfin_black.copy()

        # params = [-34.817, -74.269, 1.3413]

        # === 应用上一步拟合好的欧拉极参数进行预测 ===
        # 确保你已经有了变量 params = [lat, lon, rate]
        ve_pred, vn_pred = compute_ve_vn(params, df2['lat'].values, df2['lon'].values)

        # === 计算残差（扣除块体运动）===
        df2['Ve_pred'] = ve_pred
        df2['Vn_pred'] = vn_pred
        df2['Ve_res'] = df2['Ve'] - df2['Ve_pred']
        df2['Vn_res'] = df2['Vn'] - df2['Vn_pred']
        df2['Res_mm_per_yr'] = np.sqrt(df2['Ve_res']**2 + df2['Vn_res']**2)

        # print("\nGNSS 扣除块体运动后的残差速度（前10个）：")
        # print(df2[['Station', 'lat', 'lon', 'Ve_res', 'Vn_res', 'Res_mm_per_yr']].head(100))
        # === 读取模拟结果计算残差 ===
        # model_file = "model_gnss_all_station.gnssdat"
        # model_data = read_file.read_gnssmodel_gnssdat(model_file)    
        df2.rename(columns={'OBJECTID':'Station'}, inplace=True)    
        data = df2.copy()    
        data.rename(columns={'Station':'station'}, inplace=True)
        ##===========================================
        # model_data_all = get_model_v.main(gnss_file=None, df = data[["station", "Shape", "lon","lat" ]],model_name=model_name_path)
        model_data_all = get_model_v.main_parquet(gnss_file=None, df = data[["station", "lon","lat" ]],parquet_name=parquet_name_path, parquet_sheet_num=parquet_sheet_num)
        model_data = model_data_all.copy()
        ##===========================================
        model_data.rename(columns={'Ve_model': 'Ve', 'Vn_model': 'Vn'}, inplace=True)
        print(data.columns.to_list())
        data_rms = data[['station','lon','lat','Ve_res','Vn_res']].rename(columns={'Ve_res':'Ve','Vn_res':'Vn'})
        dx_std, dy_std,dx_rmse,dy_rmse,chix2 = compte_ways.calc_dxdy_std_insar(data_rms, model_data, on='lonlat',col_name="Ve",col_name2="Vn")
        std =[dx_std, dy_std,dx_rmse,dy_rmse,chix2]
        # 模型和扣除运动后的差异
        df2['diff_ve'] = df2['Ve_res'] - model_data['Ve']
        df2['diff_vn'] = df2['Vn_res'] - model_data['Vn']
        # print("dx标准差:", dx_std, "dy标准差:", dy_std,"合成标准差:", math.sqrt(dx_std**2 + dy_std**2))
        # print("dxRMS:", dx_rmse, "dyRMS:", dy_rmse)
        # print(df2[['Station', 'lat', 'lon', 'Ve_res', 'Vn_res', 'Res_mm_per_yr','diff_ve','diff_vn']].head(100))
        df2_all = df2[['Station', 'lat', 'lon', 'Ve_pred','Vn_pred','Ve_res', 'Vn_res', 'Res_mm_per_yr','diff_ve','diff_vn']]
        df2_all.to_csv(out_insar_euler, index=False,sep=',')

        model_data_all[['station', 'lat', 'lon','Ve_model' ,'Vn_model']].to_csv(out_model_insar_euler, index=False,sep=',')
        # 绘图
        out_file_png = out_file_png.replace(".png", f"_{sorn}.png")
        # draw_velocity_insar.draw_pygmt(out_insar_euler,out_model_insar_euler,out_file_png,parquet_name_path=parquet_name_path)

        print("\n最终拟合欧拉极参数：")
        print(f"纬度 = {params[0]:.3f}°, 经度 = {params[1]:.3f}°, 速率 = {params[2]:.4f} deg/Myr")
            # 应用统一方向
        lat_norm, lon_norm, rate_norm = normalize_euler_pole(*params)
        params_norm = [lat_norm, lon_norm, rate_norm]
        print(f"标准化欧拉极：纬度 = {lat_norm:.3f}°, 经度 = {lon_norm:.3f}°, 速率 = {rate_norm:.4f} deg/Myr")

        print("\n保留的站点与最终残差：")
        print(df_final[['Station', 'lat', 'lon', 'Ve_res', 'Vn_res', 'Res_mm_per_yr']])

        print("\nGNSS 扣除块体运动后的残差速度（前10个）：")
        print(df2[['Station', 'lat', 'lon', 'Ve_res', 'Vn_res', 'Res_mm_per_yr']].head(100))

        print(df2[['Station', 'lat', 'lon', 'Ve_res', 'Vn_res', 'Res_mm_per_yr','diff_ve','diff_vn']].head(100))

        print("dx标准差:", dx_std, "dy标准差:", dy_std,"合成标准差:", sqrt(dx_std**2 + dy_std**2))
        print("dxRMS:", dx_rmse, "dyRMS:", dy_rmse)
        print("χ² :", chix2)
        print("欧拉极阈值： ",threshold,'\n')


        # 实验记录
        # save_log_docx(out_file_png,params,params_norm,std,df2,insar_euler_file,insar_black_file,model_data_all,out_insar_euler,out_model_insar_euler)
        dataaa.append([threshold,dx_rmse,dy_rmse,chix2])
    
    print(np.array(dataaa))

