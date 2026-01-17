'''
@Description: 绘制GNSS速度场图，包含断层、背景地形、子图等
             是draw_velocity_everydata.py子方法，函数标注见draw_velocity_everydata.py
@Author: QiLan Gao
@Date: 2025-06-17 11:31:24
@LastEditTime: 2025-07-01 21:50:36
@LastEditors: QiLan Gao
'''
# -*- coding: utf-8 -*-
import numpy as np
import pygmt
import pandas as pd
import os
import read_file
os.environ["GMT_VERBOSE"] = "d"

def read_data(file_path):
    """
    读取数据文件，返回 DataFrame
    """
    df = pd.read_csv(file_path, sep=r"\s+")
    return df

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
            verbose=True
        )

        # 添加文字
        fig.text(x=90, y=33, text="Tibetan Plateau", font="10p,Times-Roman,black", fill="white",
                 verbose=True)
        # 红框区域
        region = region2
        rectangle = [[region2[0], region2[2], region2[1], region2[3]]]
        # 添加红框
        fig.plot(
            data=[[region2[0], region2[2], region2[1], region2[3]]] , 
            style="r+s", 
            pen="2p,red", 
            close=True,
            verbose=True
        )


def data_class(df,vn_name="v_east(mm/yr)", ve_name="v_north(mm/yr)"):
    # ep_data_name = r"epc\VENall.csv"
    data = pd.DataFrame()  
    data["lon"] = df["lon"]
    data["lat"] = df["lat"]
    data["dx"] = df[vn_name]
    data["dy"] = df[ve_name]
    data["station"] = df["station"]

    return data


def draw_pygmt():

    # # 速度场数据
    datadf =read_file.read_gnss_pd(r"数据汇总\GPS数据20250520\GNSS0520.txt")
    data = data_class(datadf)
    velo_size =0.3

    # 区域与投影设置
    # region = [min(data["lon"])-1,max(data["lon"])+0.5 ,min(data["lat"])-1 ,max(data["lat"])+0.5 ]
    # 大区域
    region =[99.5,110,30.5,40.5]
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
        verbose=True
    )


    #============================================
    # 断层线
    #============================================
    fig.plot(data="fault_all_china.dat", pen="0.8p,GRAY60",verbose=True)


    #============================================
    # 海原断层
    #============================================
    # 显示图形
    fig.plot(
        data=r"Gmt_my_fault_HAIYU.gmt",
        pen="2.2p,#BF1D2D",
        verbose=True
    )

    #============================================
    # 加文字标注（站点名）
    #============================================
    font_size = 4
    text_data = data
    fig.text(
        x=text_data["lon"],
        y=text_data["lat"],
        text=text_data["station"],
        font=f"{font_size}p,Times-Roman,black",
        offset="0.0c/0.0c",
        fill = "white",
        verbose=True,
        transparency=20
    )

    #============================================
    # GNSS 速度场 
    #============================================
    vector_size = 0.15  # 矢量大小
    pen_size = 0.4
    velo_data = data
    fig.velo(
        data=velo_data,
        spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
        vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
        pen=f"{pen_size}p,58/95/205",
        fill="58/95/205",
        verbose=True,
        transparency=50
    )
    
    # df = read_file.read_get_gnss_diff_simulation(r"model_gnss_all_station.gnssdat")
    # velo_data_model = data_class(df,vn_name="Ve_model", ve_name="Vn_model")
    # fig.velo(
    #     data=velo_data_model,
    #     spec=f"e{velo_size}c/0.95/0",  # Se0.15c/0.95/0
    #     vector=f"{vector_size}c+e+h0+n",  # -A0.1c+e+h0+n
    #     pen=f"{pen_size}p,red",
    #     fill="red",
    #     verbose=True,
    #     transparency=50
    # )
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
    fig.savefig("gps_velocity_map2.png")



if __name__ == "__main__":
    # GNSS_data_name=r"数据汇总\GPS数据20250520\GNSS0520.txt"
    # ep_data_name = r"epc\VENall.csv"
    # # draw_matplotlib()  # 使用 Matplotlib 绘图
    # draw_pygmt(ep_data_name)  # 使用 PyGMT 绘图
    draw_pygmt()