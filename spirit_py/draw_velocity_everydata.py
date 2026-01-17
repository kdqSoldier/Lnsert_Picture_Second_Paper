'''
@Description: 绘制速度场图，包含GNSS和InSAR数据。使用PyGMT库进行绘图
@Author: QiLan Gao
@Date: 2025-06-17 11:31:24
@LastEditTime: 2025-07-11 11:03:49
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np
import pygmt
import pandas as pd
import os
import read_file
os.environ["GMT_VERBOSE"] = "d"

'''
@description: 读取CSV数据文件，返回 DataFrame
@Author: QiLan Gao
@Date: 2025-09-20 11:54:45
@return {*}
@param {*} file_path
'''
def read_data(file_path):
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

'''
@description: 绘制子图
@Author: QiLan Gao
@Date: 2025-09-20 11:54:55
@return {*}
@param {*} fig
@param {*} region1 主图区域
@param {*} region2 研究区域
'''
def draw_inset(fig, region1, region2):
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

'''
@description: 从DataFrame中读取需要的数据列
@Author: QiLan Gao
@Date: 2025-09-20 11:55:19
@return {*}
@param {*} df
@param {*} vn_name : dx列名
@param {*} ve_name : dy列名
'''
def data_class(df,vn_name="v_east(mm/yr)", ve_name="v_north(mm/yr)"):
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    data["station"] = df["station"]

    return data

'''
@description: data_class()的变体，专门用于GNSS数据
@Author: QiLan Gao
@Date: 2025-09-20 11:56:02
@return {*}
'''
def data_class_gnss(df,ve_name="Vn", vn_name="Ve"):
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    data["station"] = df["Station"]

    return data

'''
@description: data_class()的变体，专门用于InSAR数据
@Author: QiLan Gao
@Date: 2025-09-20 11:56:46
@return {*}
@param {*} dfn
'''
def data_class_insar(dfn=None):
    # names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn"])
    # 准备数据
    datan = pd.DataFrame()
    datan["lon"] = dfn["lon"]
    datan["lat"] = dfn["lat"]
    datan["dx"] = dfn["Ve"]
    datan["dy"] = dfn["Vn"]
    # datan["dx"] = dfn["Ve"]
    # datan["dy"] = dfn["Vn"]
    datan["station"] = dfn["OBJECTID"].to_string()
    return datan

'''
@description: data_class()的变体，专门用于欧拉极计算后的数据,数据来自eulerPole.py和eulerPole_insar.py
@Author: QiLan Gao
@Date: 2025-09-20 11:57:07
@return {*}
@param {*} dfn
'''
def data_class_euler(dfn=None):
    # names=["OBJECTID", "Shape", "lon","lat" ,"Ve", "Vn"])
    # 准备数据
    datan = pd.DataFrame()
    datan["lon"] = dfn["lon"]
    datan["lat"] = dfn["lat"]
    datan["dx"] = dfn["Ve_pred"]
    datan["dy"] = dfn["Vn_pred"]
    # datan["dx"] = dfn["Ve"]
    # datan["dy"] = dfn["Vn"]
    datan["station"] = dfn["Station"].to_string()
    return datan

'''
@description: 速度场数据按经纬度网格抽稀，默认每lat_step、lon_step度保留一个点。主要用于insar数据
@Author: QiLan Gao
@Date: 2025-09-20 11:58:02
@return {*}
@param {*} df
@param {*} lon_step: 经度步长
@param {*} lat_step: 纬度步长
'''
def thin_data(df, lon_step=0.2, lat_step=0.2):

    df_thin = df.copy()
    df_thin["lon_bin"] = (df_thin["lon"] / lon_step).round(0)
    df_thin["lat_bin"] = (df_thin["lat"] / lat_step).round(0)
    # 每个网格只保留第一个点
    df_thin = df_thin.drop_duplicates(subset=["lon_bin", "lat_bin"])
    # 去掉临时列
    df_thin = df_thin.drop(columns=["lon_bin", "lat_bin"])
    return df_thin

'''
@description: 绘图
@Author: QiLan Gao
@Date: 2025-09-20 11:58:58
@return {*}
'''
def draw_pygmt():

    # # 速度场数据
    # datadf =read_file.read_arcgis_data(r"arcgis_gnss.gmssdat")
    # data = data_class_gnss(datadf)

    # datadf_2 =read_file.read_arcgis_data(r"arcgis_gnss_all.gmssdat")
    # velo_data_model = data_class_gnss(datadf_2)

    # datadf_2 =read_file.read_csv(r"gnss_residuals_eulor.csv")
    # velo_data_model = data_class_euler(datadf_2)

    # # insar数据
    datadf =read_file.read_arcgis_insar(r"arcgis_insar_all_n.insatdat")
    data = data_class_insar(datadf)

    datadf_2 =read_file.read_arcgis_insar(r"arcgis_insar_n.insatdat")
    velo_data_model = data_class_insar(datadf_2)

    # datadf_2 =read_file.read_csv(r"insar_residuals_eulor.csv")
    # velo_data_model = data_class_euler(datadf_2)

        # === 抽稀处理 ===
    lon_step = 0.2
    lat_step = 0.1
    data = thin_data(data, lon_step=lon_step, lat_step=lat_step)
    velo_data_model = thin_data(velo_data_model, lon_step=lon_step, lat_step=lat_step)


    velo_size =0.4

    # 区域与投影设置
    region = [min(min(data["lon"]),min(datadf_2["lon"]))-0.5,
              max(max(data["lon"]),max(datadf_2["lon"]))+0.5,
              min(min(data["lat"]),min(datadf_2["lat"]))-0.2,
              max(max(data["lat"]),max(datadf_2["lat"]))+0.5
              ]
    # 大区域
    # region =[99.5,110,30.5,40.5]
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
        frame=["a1f1", "WseN"],
        transparency=0,
        # verbose=True
    )


    #============================================
    # 断层线
    #============================================
    fig.plot(data="fault_all_china.dat", pen="0.8p,GRAY60")


    #============================================
    # 海原断层
    #============================================
    # 显示图形
    fig.plot(
        data=r"Gmt_my_fault_HAIYU.gmt",
        pen="2.2p,#BF1D2D",
        # verbose=True
    )

    #============================================
    # 加文字标注（站点名）
    #============================================
    font_size = 12
    text_data = data
    # fig.text(
    #     x=text_data["lon"],
    #     y=text_data["lat"],
    #     text=text_data["station"],
    #     font=f"{font_size}p,Times-Roman,black",
    #     offset="0.0c/0.0c",
    #     fill = "white",
    #     # verbose=True,
    #     transparency=20
    # )

    #============================================
    # GNSS 速度场 
    #============================================
    vector_size = 0.5  # 矢量大小
    pen_size = 1.5
    velo_data = data
    fig.velo(
        data=velo_data_model,
        spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,58/95/205",
        fill="58/95/205",
        # verbose=True,
        transparency=0
    )
    
    fig.velo(
        data=velo_data,
        spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,red",
        fill="red",
        # verbose=True,
        transparency=0
    )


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

    # #============================================
    # # 海原断层
    # #============================================
    # # 显示图形
    # fig.plot(
    #     data=r"Gmt_my_fault_HAIYU.gmt",
    #     pen="2.2p,#BF1D2D",
    #     verbose=True
    # )
    # 可选保存
    fig.savefig("gps_velocity_map_every.png")
    # os.startfile("gps_velocity_map_every.png")



if __name__ == "__main__":
    # GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    # ep_data_name = r"epc\VENall.csv"
    # # draw_matplotlib()  # 使用 Matplotlib 绘图
    # draw_pygmt(ep_data_name)  # 使用 PyGMT 绘图
    draw_pygmt()