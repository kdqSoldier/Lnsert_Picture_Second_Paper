'''
@Description: 绘制地表速度，使用模拟数据。热力图形式。
@Author: QiLan Gao
@Date: 2025-04-06 21:22:34
@LastEditTime: 2025-09-20 11:32:40
@LastEditors: QiLan Gao
'''
import numpy as np
from scipy import interpolate
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter
from matplotlib.colors import LightSource
import os
import sys
import cartopy.mpl.ticker as cticker
sys.path.append(r"draw_output")  # 添加路径到搜索列表
import way_gmt_strain
import matplotlib.colors as mcolors
import read_file
import pandas as pd


colors = [(1, 1, 1), (0.3,0.3,0.3)]  # 白 -> 灰
cmap_name = 'white_to_gray'
white_to_gray = mcolors.LinearSegmentedColormap.from_list(cmap_name, colors)

    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
'''
@description: 入口main函数
@Author: QiLan Gao
@Date: 2025-09-20 11:31:11
@return {*}
@param {*} user_data_type 数据类型，具体对应在data_type字典中
'''
def main_gmt_strain(user_data_type):
    plt.rcParams['mathtext.fontset'] = 'custom'
    plt.rcParams['mathtext.rm'] = 'Times New Roman'
    plt.rcParams['font.sans-serif'] = ['Times New Roman']
    # plt.rcParams['font.sans-serif'] = ['SimSun']
    plt.rcParams['axes.unicode_minus'] = False
    fontzise = 12
    plt.rcParams['font.size'] = fontzise

    user_data_type=user_data_type


    # plt.title("North-South Velocity Field (Elastic Model)",fontsize=fontzise+1)
    # plt.title("North-South Velocity Field (Viscoelastic Model)",fontsize=fontzise+1)
    # plt.title("East-West Velocity Field (Viscoelastic Model)",fontsize=fontzise+1)
    # plt.title("East-West Velocity Difference",fontsize=fontzise+1)
    # ax.set_title("North-South Velocity Difference",fontsize=fontzise+1)
    # plt.title("Surface Velocity Field (North-South)")

    '''
    @description数据列  数据1   数据2（两个数据统一colorbar作对比，只绘制data1）    输出文件    图形title   是否是差值运算  colorbar间隔
    '''    
    data_type = {
                'maxwell_sn':[3,r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",r"ground_all_diffFault.xlsx",
                            r"velocity_maxwell_sn.png","North-South Velocity Field (Viscoelastic Model)",False,0.5,'Lock10_500.0_498.0','S1e19N1e21_500.0_498.0'],
                'maxwell_sn2':[3,r"ground_all_diffFault.xlsx",r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",
                            r"velocity_maxwell_sn2.png","North-South Velocity Field (Viscoelastic Model)",False,0.5,'S1e19N1e21_500.0_498.0','Lock10_500.0_498.0'],  
                'diff_maxwell_sn':[3,r"ground_all_diffFault.xlsx",r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",
                            r"velocity_maxwell_sn_diff.png","North-South Velocity Difference",True,0.9,'S1e19N1e21_500.0_498.0','Lock10_500.0_498.0'],  
                'maxwell_ew':[2,r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",r"ground_all_diffFault.xlsx",
                            r"velocity_maxwell_ew.png","East-West Velocity Field (Viscoelastic Model)",False,1,'Lock10_500.0_498.0','S1e19N1e21_500.0_498.0'],
                'maxwell_ew2':[2,r"ground_all_diffFault.xlsx",r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",
                            r"velocity_maxwell_ew2.png","East-West Velocity Field (Viscoelastic Model)",False,1,'S1e19N1e21_500.0_498.0','Lock10_500.0_498.0'],
                'diff_maxwell_ew':[2,r"ground_all_diffFault.xlsx",r"数据汇总\PoumianAndGorund_lock_maxwell\ground_all_1921.xlsx",
                            r"velocity_maxwell_ew_diff.png","East-West Velocity Difference",True,0.9,'S1e19N1e21_500.0_498.0','Lock10_500.0_498.0'],
                'all_ew':[2,r"ground_all_diffFault.xlsx",r"ground_all.xlsx",
                            r"velocity_maxwell_all_test.png","East-West Velocity Difference",True,0.9,'S1e19N1e21_500.0_498.0','S5e19N5e21_500.0_498.0'],
                'all_sn':[3,r"ground_all_diffFault.xlsx",r"ground_all.xlsx",
                            r"velocity_maxwell_all_test.png","North-South Velocity Difference",True,0.9,'S1e19N1e21_500.0_498.0','S5e19N5e21_500.0_498.0'],
                }
    out_png = os.path.join(r"spirit_py\output_result", data_type[user_data_type][3])
    print(out_png)
    #strain_rate_plots\velocity_diff_maxwellAndet.txt
    #strain_rate_plots\maxwell_ground_new_py.txt
    # strain_rate_plots\et_ground_new_py.txt
    # data = np.loadtxt(data_type[user_data_type][1])
    # data1 = np.loadtxt(data_type[user_data_type][2])
    
    # 原始模型数据
    model_file_pylith = data_type[user_data_type][1]  # 模型数据
    model_file_pylith1 = data_type[user_data_type][2]  # 模型数据
    # 读取 pylith 模型数据 默认单位为 mm/yr
    df_model_pylith_math ,df_model_pylith_gs84  = read_file.read_pylith_ground_xlsx(model_file_pylith, sheet_name=data_type[user_data_type][7],multiple=1)
    df_model_pylith_math1 ,df_model_pylith_gs841  = read_file.read_pylith_ground_xlsx(model_file_pylith1, sheet_name=data_type[user_data_type][8],multiple=1)
    data = df_model_pylith_gs84.to_numpy()  # 转换为 numpy 数组
    data1 = df_model_pylith_gs841.to_numpy()  # 转换为 numpy

    fault_path_cubit = r"HaiYuan_model_cubit_ground_cu.csv"
    fault_data_math,fault_data_GS84 = way_gmt_strain.red_fault_cubit(fault_path_cubit)


    # 水平/垂直速率
    lon, lat, velocity_snew = data[:, 0], data[:, 1], data[:, data_type[user_data_type][0]]
    lon1, lat1, velocity_snew1 = data1[:, 0], data1[:, 1], data1[:, data_type[user_data_type][0]]
    print(f"velocity_snew 的最小值: {velocity_snew.min()}, 最大值: {velocity_snew.max()}")

    # 总速率
    # lon, lat, velocity_sn, velocity_ew = data[:, 0], data[:, 1], data[:, 2], data[:, 3]


    # 设置裁剪范围
    lon_min, lon_max = 101.5, 107.5
    lat_min, lat_max = 34, 39.5

    # lon_min, lon_max = 102.5, 106.5
    # lat_min, lat_max = 35.5, 37.5

    lon_min_, lon_max_ = lon_min-0.5, lon_max+0.5
    lat_min_, lat_max_ = lat_min-0.5, lat_max+0.5

    # 输出裁剪后 velocity_snew 的最小值和最大值
    v_min = np.nanmin(velocity_snew)
    v_max = np.nanmax(velocity_snew)
    print(f"剪裁前 velocity_snew 的最小值: {v_min}, 最大值: {v_max}")

    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~数据裁剪~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 数据裁剪 & 数据放大
    velocity_snew_factor = 1
    mask = (lon >= lon_min_) & (lon <= lon_max_) & (lat >= lat_min_) & (lat <= lat_max_)
    lon, lat, velocity_snew = lon[mask], lat[mask], velocity_snew[mask]*velocity_snew_factor
    mask1 = (lon1 >= lon_min_) & (lon1 <= lon_max_) & (lat1 >= lat_min_) & (lat1 <= lat_max_)
    lon1, lat1, velocity_snew1 = lon1[mask1], lat1[mask1], velocity_snew1[mask1]*velocity_snew_factor

    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~绘制差值~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 计算位移差值
    if data_type[user_data_type][5]:
        # diff_velocity_snew = abs(velocity_snew-velocity_snew1)
        # velocity_snew=diff_velocity_snew
        df0 = pd.DataFrame({'lon': lon, 'lat': lat, 'velocity_snew': velocity_snew})
        df1 = pd.DataFrame({'lon': lon1, 'lat': lat1, 'velocity_snew1': velocity_snew1})
        df_merged = pd.merge(df0, df1, on=['lon', 'lat'], how='inner')
        diff_velocity_snew = np.abs(df_merged['velocity_snew'] - df_merged['velocity_snew1'])
        lon, lat, velocity_snew = df_merged['lon'].values, df_merged['lat'].values, diff_velocity_snew

    # 输出裁剪后 velocity_snew 的最小值和最大值
    v_min = np.nanmin(velocity_snew)
    v_max = np.nanmax(velocity_snew)
    print(f"剪裁后 velocity_snew 的最小值: {v_min}, 最大值: {v_max}")
    # 数据缓存
    way_gmt_strain.save_mask(lon, lat, velocity_snew, r"spirit_py\output_result\mask_temp")

    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~构造网格~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 构造网格
    grid_x, grid_y = np.meshgrid(np.linspace(lon_min_, lon_max_, 700), np.linspace(lat_min_, lat_max_, 700))
    grid_z = griddata((lon, lat), velocity_snew, (grid_x, grid_y), method='cubic')
    grid_z1 = griddata((lon1, lat1), velocity_snew1, (grid_x, grid_y), method='cubic')
    color_vmin = min(np.nanmin(grid_z), np.nanmin(grid_z1))
    color_vmax = max(np.nanmax(grid_z), np.nanmax(grid_z1))
    print(f"网格差值后 colorbar 的最小值: {color_vmin}, 最大值: {color_vmax}")
    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~图形~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 绘图
    # fig, ax = plt.subplots(figsize=(8, 5), subplot_kw={'projection': ccrs.PlateCarree()})
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw={'projection': ccrs.PlateCarree()})
    ax.set_extent([lon_min, lon_max, lat_min, lat_max])
    ax.set_aspect('equal')
    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~DEM~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 读取 DEM (earth_relief_15s.grd)
    dem_path = r"earth_relief_15s.grd"  
    dem_data = xr.open_dataset(dem_path)
    dem_subset = dem_data.sel(lon=slice(lon_min, lon_max), lat=slice(lat_min, lat_max))
    # 生成光照阴影 光源方向：西北方向（315°），仰角 45°
    ls = LightSource(azdeg=315, altdeg=30)
    # 计算阴影效果
    hillshade = ls.hillshade(dem_subset.z.values, vert_exag=3)
    # 叠加黑白 DEM + 光照阴影
    ax.pcolormesh(dem_subset.lon, dem_subset.lat, hillshade, cmap=white_to_gray, shading='auto', alpha=1, zorder=1)
    # ax.pcolormesh(dem_subset.lon, dem_subset.lat, hillshade, color="white", shading='auto', alpha=0.8)


    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~底图断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    fault_files = [ r"数据汇总\fault_red.dat", r"数据汇总\fault_blue.dat",r"数据汇总\fault_orange.dat"]
    # 用于存储所有筛选后的断层结果
    all_faults = []
    for file in fault_files:
        faults = way_gmt_strain.read_fault_data(file, lon_range=(lon_min, lon_max), lat_range=(lat_min, lat_max))
        all_faults.extend(faults)  # 合并结果
    # 绘制断层 (在DEM图层之后，应变图层之前)
    for fault in all_faults:
        coords = np.array(fault['coords'])
        ax.plot(coords[:, 0], coords[:, 1], 
                color='black',
                linewidth=0.9,
                linestyle='-',
                transform=ccrs.PlateCarree(),
                zorder=2)  # 确保在DEM之上但在应变图层之下


    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~地理要素~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 叠加地理要素
    ax.add_feature(cfeature.BORDERS, linestyle='-', edgecolor='black', linewidth=1)
    ax.add_feature(cfeature.COASTLINE, edgecolor='black', linewidth=1)
    ax.add_feature(cfeature.LAND, facecolor='none', edgecolor='black')

    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~剪切应变~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 叠加剪切应变数据
    # grid_z_smooth = grid_z.copy()
    print(f"网格差值后 velocity_snew 的最小值: {np.nanmin(grid_z)}, 最大值: {np.nanmax(grid_z)}")
    grid_z_smooth = gaussian_filter(grid_z, sigma=0)
    if data_type[user_data_type][5]:
        grid_z_smooth = (grid_z_smooth - np.nanmin(grid_z_smooth)) / (np.nanmax(grid_z_smooth) - np.nanmin(grid_z_smooth))
        grid_z_smooth = grid_z_smooth * (np.nanmax(grid_z) - np.nanmin(grid_z)) + np.nanmin(grid_z)
        grid_z_smooth = grid_z_smooth+abs(np.nanmin(grid_z_smooth))
    color_vmin_ = np.nanmin(grid_z_smooth)
    color_vmax_ = np.nanmax(grid_z_smooth)
    print(f"平滑后 velocity_snew 的最小值: {np.nanmin(grid_z_smooth)}, 最大值: {np.nanmax(grid_z_smooth)}")
    # colorbar 数据范围
    # color_vmin = -5
    # color_vmax = 3
    # 前4
    # cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap="RdYlBu_r", shading='auto', transform=ccrs.PlateCarree(), 
    #                 alpha=0.7,zorder=3,vmin=color_vmin, vmax=color_vmax)
    # 后4
    cs = ax.pcolormesh(grid_x, grid_y, grid_z_smooth, cmap="RdYlBu_r", shading='auto', transform=ccrs.PlateCarree(), 
                    alpha=0.7,zorder=3,vmin=color_vmin_, vmax=color_vmax_)
    # cs = ax.contourf(grid_x, grid_y, grid_z_smooth, levels=30, cmap="RdYlBu_r",extend='both', transform=ccrs.PlateCarree(),  alpha=0.8,zorder=3)

    # #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~坐标标注~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    ax.set_xticks(np.arange(lon_min, lon_max + 1, 1.0), crs=ccrs.PlateCarree())
    ax.set_yticks(np.arange(lat_min, lat_max + 0.5, 0.5), crs=ccrs.PlateCarree())
    ax.yaxis.set_tick_params(right=True)  # 显示右侧刻度线
    # 显示东经/西经
    ax.xaxis.set_major_formatter(cticker.LongitudeFormatter(zero_direction_label=True)) 
    ax.yaxis.set_major_formatter(cticker.LatitudeFormatter())
    # 字体大小、旋转、间距
    ax.tick_params(labelsize=fontzise-2, rotation=0, pad=5)
    ax.set_zorder(10)


    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~模拟断层~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 断层插值成曲线 样条插值（Cubic Spline Interpolation）
    fault_x = [point[0] for point in fault_data_GS84]
    fault_y = [point[1] for point in fault_data_GS84]
    tck = interpolate.splrep(fault_x, fault_y, s=0)
    xnew = np.linspace(min(fault_x), max(fault_x), 500)
    ynew = interpolate.splev(xnew, tck, der=0)
    ax.plot(xnew, ynew, linestyle='-', linewidth=1.8, color='mediumorchid', label='HaiYuan Fault', zorder=0)



    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~colorbar~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # 打印 colorbar 使用的数据最小值和最大值
    vmin = np.nanmin(grid_z_smooth)
    vmax = np.nanmax(grid_z_smooth)
    print(f"Colorbar 最小值: {vmin}, 最大值: {vmax}")
    
    # 设置 colorbar 的范围(位移范围)-Viscoelastic Model
    # 后4
    colorbar_different = data_type[user_data_type][6]  # 设置 colorbar 的间隔
    # colorbar_different = (round(int(color_vmax_*10)/10,1) + 0.1-colorbar_different)/7.4
    colorbar_ticks=np.arange(round(int(color_vmin_*10)/10,1), round(int(color_vmax_*10)/10,1) + 0.1, colorbar_different)

    # 设定你想要的 colorbar 刻度个数（含首尾）
    n_ticks = 10  # 你可以自定义
    # 自动计算 colorbar 刻度
    colorbar_ticks = np.linspace(vmin+0.3, vmax-0.3, n_ticks)

    # 调整 colorbar 大小并将 label 放在顶部
    cbar = plt.colorbar(cs, ax=ax, orientation='horizontal', extendrect=False, ticks=colorbar_ticks,
                        spacing='proportional', shrink=0.7, aspect=30, extend='both', format='%.1f', pad=0.13)
    # 将 label 放在 colorbar 顶部
    cbar.ax.xaxis.set_label_position('top')  # 设置标签位置为顶部
    cbar.ax.tick_params(labelsize=fontzise)
    cbar.set_label("Velocity (mm/yr)", labelpad=4, fontsize=fontzise, loc='center')
    # ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~title~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # plt.title("East-West Velocity Field (Elastic Model)",fontsize=fontzise+1)
    # plt.title("North-South Velocity Field (Elastic Model)",fontsize=fontzise+1)
    # plt.title("North-South Velocity Field (Viscoelastic Model)",fontsize=fontzise+1)
    # plt.title("East-West Velocity Field (Viscoelastic Model)",fontsize=fontzise+1)
    # plt.title("East-West Velocity Difference",fontsize=fontzise+1)
    # ax.set_title("North-South Velocity Difference",fontsize=fontzise+1)
    # plt.title("Surface Velocity Field (North-South)")
    # 添加文本1（经纬度坐标）
    plt.title(data_type[user_data_type][4],fontsize=fontzise)

    bbox={
            'boxstyle': 'round',
            'facecolor': 'lavender',
            'alpha': 0.7,
            'pad': 0.5,
            'linewidth': 0
        }   
    ax.text(102.7, 35.5, "Northeastern Tibet", transform=ccrs.PlateCarree(), color='black',bbox=bbox,fontsize=fontzise+1,zorder=10)
    ax.text(104, 38.0,  "Alashan Block", transform=ccrs.PlateCarree(), color='black',  bbox=bbox,fontsize=fontzise+1, zorder=10)

    ax.legend(loc='lower right',fontsize=fontzise-1,bbox_to_anchor=(1.012, -0.015), handletextpad=0.4,facecolor='white',framealpha=0.99)
    #~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~save~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    # plt.show()
    plt.savefig(out_png, dpi=900)
    os.startfile(out_png)


if __name__ == "__main__":
    # user_data_type = 'et_sn'
    # user_data_type = 'maxwell_sn'
    # user_data_type = 'et_ew'
    # user_data_type = 'maxwell_ew'
    # user_data_type = 'diff_ew'
    # user_data_type = 'diff_sn'
    # type=['et_sn','maxwell_sn','et_ew','maxwell_ew','diff_ew','diff_sn']
    # for i in type:
    #     main_gmt_strain(i)
    #     print(f"完成 {i} 的绘图\n\n")
    main_gmt_strain("all_ew")
    
