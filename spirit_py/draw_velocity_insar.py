'''
@Description: 绘制GNSS速度场图，包含断层、背景地形、子图等，也用于eulerPole_insar.py的绘图
                是draw_velocity_everydata.py子方法，函数标注见draw_velocity_everydata.py
@Author: QiLan Gao
@Date: 2025-06-17 11:31:24
@LastEditTime: 2025-09-28 15:22:20
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np
import pygmt
import pandas as pd
import os
import compte_ways
import read_file
# os.environ["GMT_VERBOSE"] = "d"

def read_data(file_path):
    """
    读取数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

def calc_dxdy_std(data1, data2, on='station'):
    """
    计算两个速度场数据（data1, data2）对齐后 dx, dy 的标准差
    :param data1: DataFrame，包含 'lon','lat','dx','dy','station'
    :param data2: DataFrame，包含 'lon','lat','dx','dy','station'
    :param on: 对齐方式，'station' 或 ['lon','lat']
    :return: dx_diff_std, dy_diff_std
    """
    # 只保留必要列
    cols = ['lon', 'lat', 'dx', 'dy', 'station']
    d1 = data1[cols].copy()
    d2 = data2[cols].copy()
    # 合并
    if on == 'station':
        merged = pd.merge(d1, d2, on='station', suffixes=('_1', '_2'))
    else:
        merged = pd.merge(d1, d2, on=['lon', 'lat'], suffixes=('_1', '_2'))
    # 计算差值
    dx_diff = merged['dx_1'] - merged['dx_2']
    dy_diff = merged['dy_1'] - merged['dy_2']
    # 计算标准差
    dx_std = dx_diff.std()
    dy_std = dy_diff.std()
    dx_rmse = np.sqrt(np.mean(dx_diff**2))
    dy_rmse = np.sqrt(np.mean(dy_diff**2))
    return dx_std, dy_std,dx_rmse,dy_rmse

def draw_inset(fig, region1, region2):
    """
    在主图中添加 inset 图
    region1: 主图区域
    region2: 研究区域
    """
    with fig.inset(
        position="jTR+w7.00c/4.0c+o-0.24c/0.015c",
        margin=0
    ):

        pygmt.config(
            MAP_FRAME_TYPE="inside",
            FONT_TAG="2p",
            FONT_ANNOT_PRIMARY="8p,Times-Roman",
            MAP_ANNOT_OFFSET_PRIMARY ="2P" 
        )
        # inset 图内容
        fig.grdimage(
            grid="earth_relief_01m.grd",
            region=region1,
            projection="M?", 
            shading=True,
            cmap="elevation",
            frame=["a10,4", "WSlb"],
            transparency=40,
            # verbose=True
        )

        # 添加文字
        fig.text(x=90, y=33, text="Tibetan Plateau", font="10p,Times-Roman,black", fill="white")
        # 红框区域
        region = region2
        rectangle = [[region2[0], region2[2], region2[1], region2[3]]]
        # 添加红框
        fig.plot(
            data=[[region2[0], region2[2], region2[1], region2[3]]] , 
            style="r+s", 
            pen="2p,red", 
            close=True,
            # verbose=True
        )

def read_no_epdata(file_path):
    """
    读取没有 Euler Pole 数据的情况
    """
    # 读取前两行注释，提取数据名和列名
    with open(file_path, 'r', encoding='utf-8') as f:
        header_lines = [next(f).strip() for _ in range(2)]

    # 数据集名称
    data_name = header_lines[0].lstrip("#").strip()

    # 列名
    column_line = header_lines[1].lstrip("# Format:").strip()
    column_names = [col.strip() for col in column_line.split(",")]

    # 读取数据本体
    df = pd.read_csv(file_path, skiprows=2, header=None, names=column_names)

    # 设置 DataFrame 
    df.name = data_name

    # 第三步：展示前几行（可选）
    print(f"DataFrame 名称: {df.name}")
    print(df.head())

    return df

def data_class(df,isven=True):
    GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    df = pd.read_csv(GNSS_data_name)
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df["v_east(mm/yr)"]
    data["dy"] = df["v_north(mm/yr)"]
    data["station"] = df["station_code"]

    return data

def ep_nobl_ep():
    # ep_data_name = r"epc\VENall.csv"
    # ep_data_name = r"epc\陇西-组会数据.csv"
    ep_data_name = r"epc\2425424545.csv"
    dfn = pd.read_csv(ep_data_name,skiprows=1)
    data = pd.DataFrame()
    print(dfn.columns.tolist())
    
    data["lon"] = dfn[" Long(deg)"]
    data["lat"] = dfn[" Lat(deg)"]
    data["dx"] = dfn[" dVe(m/yr)"]*1000
    data["dy"] = dfn[" dVn(m/yr)"]*1000
    data["station"] = dfn["# Format: Station"]
    return data

def insar_onbl_py(GNSS_path=None):
    # GNSS_path=r"gnss_residuals.csv"
    if GNSS_path == None:
        GNSS_path = r"insar_residuals_eulor.csv"
    else:
        GNSS_path = GNSS_path
    dfn = pd.read_csv(GNSS_path,sep=',')
    # 准备数据
    datan = pd.DataFrame()
    datan["lon"] = dfn["lon"]
    datan["lat"] = dfn["lat"]
    datan["dx"] = dfn["Ve_res"]
    datan["dy"] = dfn["Vn_res"]
    # datan["dx"] = dfn["Ve"]
    # datan["dy"] = dfn["Vn"]
    datan["station"] = dfn["Station"].to_string()
    return datan

def model_velocity():
    # model velocity data
    df2 = pd.read_csv("gps_simulation_results2.0.csv")
    # 准备数据
    data2 = pd.DataFrame()
    data2["lon"] = df2["Long(deg)"]
    data2["lat"] = df2["Lat(deg)"]
    data2["dx"] = df2["interp_dVe"]
    data2["dy"] = df2["interp_dVn"]
    data2["station"] = df2["station"]

    return data2

def gnss_data():
    df2 = read_data("GNSS0520.dat")
    # 准备数据
    data2 = pd.DataFrame()
    data2["lon"] = df2["lon"]
    data2["lat"] = df2["lat"]
    data2["dx"] = df2["v_east(mm/yr)"]
    data2["dy"] = df2["v_north(mm/yr)"]
    data2["station"] = df2["station_code"]
    return data2

def ep_input_data():
    gnss_file = r'D:\ProJect\MATLAB\epc\new062701.neu' 
    df2 = pd.read_csv(gnss_file, sep='\t', header=None,
                     names=["Station", "lat", "lon", "Vn", "Ve", "dVn", "dVe", "flag"])
        # 准备数据
    data2 = pd.DataFrame()
    data2["lon"] = df2["lon"]
    data2["lat"] = df2["lat"]
    data2["dx"] = df2["Ve"]*1000
    data2["dy"] = df2["Vn"]*1000
    data2["station"] = df2["Station"]
    return data2

def arcgis_data():
    gnss_file = r'test_arcgis.dat'
    # gnss_file = r'GNSS_ALS.DAT' 
    # gnss_file = r'D:\ProJect\MATLAB\epc\2425424545.csv'
    df = pd.read_csv(gnss_file, sep='\t',header=None,skiprows=1,
                    names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn", "dVe", "dVn", "flag","Station", "TEST", "ytest2"])
    df2 = df[["Station", "lat", "lon", "Ve", "Vn"]].copy()  # 只保留需要的列
    data2 = pd.DataFrame()
    data2["lon"] = df2["lon"]
    data2["lat"] = df2["lat"]
    data2["dx"] = df2["Ve"]
    data2["dy"] = df2["Vn"]
    data2["station"] = df2["Station"]
    return data2


def data_class_model(model_file=None,vn_name="Ve_model", ve_name="Vn_model"):
    # ep_data_name = r"epc\VENall.csv"
    if model_file == None:
        model_file = r"model_gnss_all_station.gnssdat"
    else:
        model_file = model_file
    df = pd.read_csv(model_file,sep=',')
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    data["station"] = df["station"].to_string()

    return data

def filtering_data(data,filtering):
    # 判断 filtering 是 DataFrame 还是 Series
    if isinstance(filtering, pd.DataFrame):
        station_list = filtering.iloc[:, 0].tolist()
    elif isinstance(filtering, pd.Series):
        station_list = filtering.tolist()
    else:
        raise TypeError("filtering 参数应为 DataFrame 或 Series 类型")
    
    # 使用 isin() 过滤
    filtered_data = data[data['station'].isin(station_list)]
    return filtered_data

def thin_data(df, lon_step=0.2, lat_step=0.2):
    """
    对速度场数据按经纬度网格抽稀，默认每0.2度保留一个点
    """
    df_thin = df.copy()
    df_thin["lon_bin"] = (df_thin["lon"] / lon_step).round(0)
    df_thin["lat_bin"] = (df_thin["lat"] / lat_step).round(0)
    # 每个网格只保留第一个点
    df_thin = df_thin.drop_duplicates(subset=["lon_bin", "lat_bin"])
    # 去掉临时列
    df_thin = df_thin.drop(columns=["lon_bin", "lat_bin"])
    return df_thin

def draw_pygmt(gnss_file=None , insra_file=None , out_file = None, parquet_name_path="none"):
# def draw_pygmt():

    # # 速度场数据
    # df = read_data(Gnss_name)
    # data =data_class(df,isven=True)
    # 去块体旋转数据
    
    # gnss_file =r"insar_residuals_eulor_all.csv"
    # insra_file =r'model_insar_residuals_eulor_all.csv'
    data = insar_onbl_py(gnss_file)
    # data=gnss_data()
    # data= arcgis_data()
    # data = ep_nobl_ep()
    # data2= model_velocity()
    data2 = data_class_model(insra_file)
    # data2= GNSS_onbl_py()
    # data2= ep_input_data()
    # data2= arcgis_data()
    if out_file == None:
        out_file = r"insar_velocity_map2.png"
    # === 抽稀处理 ===
    lon_step = 0.15
    lat_step = 0.1
    data = thin_data(data, lon_step=lon_step, lat_step=lat_step)
    data2 = thin_data(data2, lon_step=lon_step, lat_step=lat_step)

    # dx_std, dy_std,dx_rmse,dy_rmse = compte_ways.calc_dxdy_std_insar(data, data2, on='lonlat')
    # print("dx标准差:", dx_std, "dy标准差:", dy_std)
    # print("dxRMS:", dx_rmse, "dyRMS:", dy_rmse)

    velo_size = 1
    # 是否过滤标注
    text_filtering = False
    text_station = pd.read_csv("text_station_mark.txt", sep=r"\s+",header=None)
    # text_station = data2["station"]
    # 是否过滤速度场    
    velo_filtering = False
    # 绘制第二速度场
    velo_data2 = True
    # 是否过滤速度场
    velo_filtering2 = False


    # 区域与投影设置
    region = [min(min(data["lon"]),min(data2["lon"]))-0.5,
              max(max(data["lon"]),max(data2["lon"]))+0.5,
              min(min(data["lat"]),min(data2["lat"]))-0.5,
              max(max(data["lat"]),max(data2["lat"]))+0.5
              ]
    # 大区域
    # region =[99.5,110,30.5,40.5]
    # region =[102.8,107.5,34.2,37.5]
    # region =[101.5,108.5,34,38.5]
    projection = "M20c"
    # gmt makecpt -Celevation -T-0/6000/10
    # 创建色标，规定色标范围
    myelevation = pygmt.makecpt(
        cmap="elevation", 
        series=[0, 6000, 10], 
        continuous=True
    )

    #============================================
    # 创建图形对象
    #============================================
    fig = pygmt.Figure()
    # 配置全局字体、边框样式
    pygmt.config(
        MAP_FRAME_TYPE="fancy",
        FONT_TAG="12p,Times-Roman",
        FONT_ANNOT_PRIMARY="12p,Times-Roman,black",
    )

    #============================================
    # 地形背景图 + 光照
    #============================================
    fig.grdimage(
        grid="earth_relief_15s.grd",  # 本地文件或 @earth_relief_15s
        region=region,
        projection=projection,
        shading="+a-45+nt0.2+m0",  # 模拟 I+a-45+nt0.2+m0
        cmap=myelevation,
        frame=["a0.4f0.1", "WseN"],
        transparency=0,
        # verbose=True
    )


    #============================================
    # 断层线
    #============================================
    fig.plot(data="fault_all_china.dat", pen="0.8p,GRAY60")



    #============================================
    # 断层分段
    #============================================
    x_values = [102.8882199,103.5705881,104.0947029,104.5991496,105.0810144,105.6148958,106.0516417]
    # 在每个 X 值画一条南北向直线
    # 方法：用 "plot" 画两点（固定 X，经度相同，纬度用 region 范围的 S/N）
    for x in x_values:
        fig.plot(x=[x, x], y=[region[2], region[3]], pen="1p,red,-")  # 红色虚线

    # 也可以标注经度值
    fig.text(x=x_values, y=[region[3] + 0.1] * len(x_values),
            text=[f"{x:.2f}" for x in x_values], font="10p,black")

    #============================================
    # 加文字标注（站点名）
    #============================================
    font_size = 12
    if text_filtering:
    # 数据过滤
        text_data =  filtering_data(data, text_station)
    else:
        text_data = data
    # fig.text(
    #     x=text_data["lon"],
    #     y=text_data["lat"],
    #     text=text_data["station"].to_string()+"S",
    #     font=f"{font_size}p,Times-Roman,black",
    #     offset="0.0c/0.0c",
    #     fill = "white",
    #     # verbose=True,
    #     transparency=50
    # )

    #============================================
    # GNSS 速度场 
    #============================================
    vector_size = 0.35 # 矢量大小
    pen_size = .8
    if velo_filtering:
        velo_data = filtering_data(data, text_station)
    else:
        velo_data = data
    fig.velo(
        data=velo_data,
        spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,58/95/205",
        fill="58/95/205",
        # verbose=True
    )
    if velo_data2:
    #============================================
        if velo_filtering2:
            velo_data2 = filtering_data(data2, text_station)
        else:
            velo_data2 = data2
        fig.velo(
            data=velo_data2,
            spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
            vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
            pen=f"{pen_size}p,red",
            fill="red",
            # verbose=True,
            transparency=50
        )
    # dx_std2, dy_std2,dx_rmse2,dy_rmse2 = compte_ways.calc_dxdy_std_insar(velo_data, velo_data2, on='lonlat')
    #============================================
    # 右上角子图
    #============================================
    # 添加 inset 图（右上角）
    draw_inset(fig, region1=[71, 115, 24, 46],region2=[100, 110, 33, 40])


    #============================================
    # 图例
    #============================================
    fig.legend(
        spec="legend.txt",
        position="jBR+w4.0c+o0.1c/0.1c",
        box="16p,4+p1p+gwhite",
    )

    # df2=pd.read_csv("range_border_small.txt", sep=r"\s+")
    #============================================
    # 研究区虚线框
    #============================================
    # fig.plot(
    #     data=read_data("range_border_small.txt"), 
    #     pen="2.2p,255/2/147,- -A", 
    #     close=True,
    #     verbose=True
    # )

    # d=read_data("poumian_line.txt")
    # print(d)
    #============================================
    # 剖面线
    #============================================
    # fig.plot(
    #     data=read_data("poumian_line.txt"), 
    #     pen="2p,black,- -A", 
    #     verbose=True
    # )
    # with pygmt.config(FONT_ANNOT_PRIMARY="14p,Times-Roman"):
    #     fig.colorbar(
    #         frame="xa1000f500",
    #         position="x0.3c/0.5c+w5.5c/0.3c+h",
    #         cmap=myelevation,
    #         verbose=True
    #     )
    fig.text(x=region[0]+1, y=region[3]-0.1, text=parquet_name_path, font="10p,Times-Roman,black", fill="white")
    #============================================
    # 海原断层
    #============================================
    # 显示图形
    fault_path_cubit = r"HaiYuan_model_cubit_ground_cu.csv"
    fault_data_math,fault_data_GS84 = read_file.red_fault_cubit(fault_path_cubit)
    fig.plot(
        data=fault_data_GS84,
        pen="2.2p,#BF1D2D",
        # verbose=True
    )
    
    # 可选保存
    fig.savefig(out_file)
    os.startfile(out_file)
    import math
    # print("dx标准差:", dx_std, "dy标准差:", dy_std,"合成标准差:", math.sqrt(dx_std**2 + dy_std**2))
    # print("dxRMS:", dx_rmse, "dyRMS:", dy_rmse)
    # print("dx标准差:", dx_std2, "dy标准差:", dy_std2,"合成标准差:", math.sqrt(dx_std2**2 + dy_std2**2))
    # print("dxRMS:", dx_rmse2, "dyRMS:", dy_rmse2)
    abnormal = velo_data[(velo_data["dx"].abs() > 20) | (velo_data["dy"].abs() > 20)]
    print("⚠️ 检测到以下速度异常点：")
    print(abnormal[["station", "lon", "lat", "dx", "dy"]])
    


if __name__ == "__main__":
    # GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    # ep_data_name = r"epc\VENall.csv"
    # # draw_matplotlib()  # 使用 Matplotlib 绘图
    # draw_pygmt(ep_data_name)  # 使用 PyGMT 绘图
    draw_pygmt()